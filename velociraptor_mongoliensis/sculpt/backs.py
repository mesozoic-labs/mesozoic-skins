"""Second faces for feathers that are seen from behind.

A feather is a sheet, and MuJoCo and the website draw a sheet only from its front. Where the end of one stands out
toward someone behind or below the animal, they would look through it.
"""

import numpy as np
from numba import njit

from adult import number
from sculptkit import surface

#: How many triangles the animal may have in all. What the rest of it leaves is for these faces.
MOST = int(number("mesh", "triangles"))
#: Where viewers stand, in degrees: how high above the animal, and around it.
HEIGHTS, TURNS = (-45, -25, -10, 0, 12, 25, 40), range(0, 360, 30)
#: The meshes that hide something behind them. The coat is the first.
MESHES = ("plumage", "hide", "quills", "claws", "eyes")


@njit(cache=True)
def _draw(p, f, front, face, back, sheet):
    """Draw triangles as seen against the third axis: into front and face how near the nearest one is that faces the
    viewer, and which it is; into back and sheet the same for those that show their back."""
    high, wide = front.shape
    for t in range(len(f)):
        a, b, c = p[f[t, 0]], p[f[t, 1]], p[f[t, 2]]
        area = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        if abs(area) < 1e-9:
            continue
        for y in range(int(np.ceil(min(a[1], b[1], c[1]))), min(int(max(a[1], b[1], c[1])), high - 1) + 1):
            for x in range(int(np.ceil(min(a[0], b[0], c[0]))), min(int(max(a[0], b[0], c[0])), wide - 1) + 1):
                u = ((b[0] - x) * (c[1] - y) - (b[1] - y) * (c[0] - x)) / area
                w = ((c[0] - x) * (a[1] - y) - (c[1] - y) * (a[0] - x)) / area
                if u < 0 or w < 0 or u + w > 1:
                    continue
                z = u * a[2] + w * b[2] + (1 - u - w) * c[2]
                if area > 0 and z > front[y, x]:
                    front[y, x], face[y, x] = z, t
                elif area < 0 and z > back[y, x]:
                    back[y, x], sheet[y, x] = z, t


def _views(out, heights, turns, spacing):
    """Draw the whole animal for viewers all around it: how near the closest front and back are in each pixel, and which
    triangles they belong to. The triangles are counted through all MESHES."""
    first = np.cumsum([0] + [len(out[f"{k}_v"]) for k in MESHES])
    v = np.vstack([out[f"{k}_v"] for k in MESHES])
    f = np.vstack([out[f"{k}_f"] + n for k, n in zip(MESHES, first)])
    for height in heights:
        for turn in turns:
            up, around = np.deg2rad([height, turn])
            toward = np.array([np.cos(around) * np.cos(up), np.sin(around) * np.cos(up), np.sin(up)])
            right = np.array([-np.sin(around), np.cos(around), 0.0])
            p = np.column_stack([v @ right, v @ np.cross(toward, right), v @ toward]) / spacing
            p[:, :2] -= p[:, :2].min(0)
            size = np.ceil(p[:, [1, 0]].max(0)).astype(int) + 1
            front, back = np.full((2, *size), -1e9)
            face, sheet = np.full((2, *size), -1)
            _draw(p, f, front, face, back, sheet)
            yield front, face, back, sheet


def gaps(out, spacing=1.0):
    """How much one would see through each triangle of the coat, in square millimeters, from all viewers together."""
    count, coat = sum(len(out[f"{k}_f"]) for k in MESHES), len(out["plumage_f"])
    # Another feather behind it is not half as bad as the background or the plain body under the coat.
    harm = np.full(count + 1, 0.25)
    harm[coat:][: len(out["hide_f"])][out["hide_part"][out["hide_f"][:, 0]] == "under"] = 1.0
    harm[-1] = 1.0
    seen = np.zeros(count)
    for front, face, back, sheet in _views(out, HEIGHTS, TURNS, spacing):
        through = back > front + 0.05
        seen += np.bincount(sheet[through], harm[face[through]], count) * spacing**2
    return seen[:coat]


def shown(out, whole, spacing=1.0):
    """The most that any viewer sees of each feather, in square millimeters. whole says which triangles of the coat are
    the feathers themselves and not their single barbs or second faces."""
    count = len(out["feather_length"])
    owner = np.where(whole, out["plumage_owner"][out["plumage_f"][:, 0]], count)
    most = np.zeros(count + 1)
    for _, face, _, _ in _views(out, (-30, 0, 30), range(0, 360, 45), spacing):
        here = owner[face[(face >= 0) & (face < len(owner))]]
        most = np.maximum(most, np.bincount(here, minlength=count + 1) * spacing**2)
    return most[:count]


def add(out, away=0.05):
    """Give the triangles that open the most a second face right below them, until there are as many as allowed.

    out["plumage_back"] tells for each new point, at the end of the list, which one it lies under. Returns how many
    faces are new and which share of the gaps they close.
    """
    v, f, gap = out["plumage_v"], out["plumage_f"], gaps(out)
    chosen = np.argsort(-gap)[: max(MOST - sum(len(out[f"{k}_f"]) for k in MESHES), 0)]
    chosen = np.sort(chosen[gap[chosen] > 0])
    points, places = np.unique(f[chosen], return_inverse=True)
    out["plumage_v"] = np.vstack([v, v[points] - away * surface.normals(v, f)[points]])
    out["plumage_f"] = np.vstack([f, len(v) + places.reshape(-1, 3)[:, ::-1]])
    for name in ("owner", "across", "along"):
        out[f"plumage_{name}"] = np.concatenate([out[f"plumage_{name}"], out[f"plumage_{name}"][points]])
    out["plumage_back"] = points
    return len(chosen), gap[chosen].sum() / max(gap.sum(), 1e-9)
