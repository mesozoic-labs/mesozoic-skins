"""Second faces for feathers that are seen from behind.

A feather is a sheet, and MuJoCo and the website draw a sheet only from its front. Where the end of one stands out
toward someone behind or below the animal, they would look through it.
"""

from itertools import chain, product

import numpy as np
from numba import njit

from adult import number
from sculptkit import surface

#: How many triangles the animal may have in all. What the rest of it leaves is for these faces.
MOST = int(number("mesh", "triangles"))
#: Where viewers stand, in degrees: how high above the animal, and around it.
HEIGHTS, TURNS = (-45, -25, -10, 0, 12, 25, 40), range(0, 360, 30)
#: Where they stand to see how much of each feather shows.
AROUND = tuple(chain(product((5, 45), range(0, 360, 30)), product((-25,), (90, 180, 270)), ((89, 0),)))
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


def views(out, places, spacing):
    """Draw the whole animal for viewers around it: how near the closest front and back are in each pixel, which
    triangles they belong to, and where in the picture each point lies. The triangles and the points are counted through
    all MESHES. places are heights and turns."""
    first = np.cumsum([0] + [len(out[f"{k}_v"]) for k in MESHES])
    v = np.vstack([out[f"{k}_v"] for k in MESHES])
    f = np.vstack([out[f"{k}_f"] + n for k, n in zip(MESHES, first)])
    for place in places:
        up, around = np.deg2rad(place)
        toward = np.array([np.cos(around) * np.cos(up), np.sin(around) * np.cos(up), np.sin(up)])
        right = np.array([-np.sin(around), np.cos(around), 0.0])
        p = np.column_stack([v @ right, v @ np.cross(toward, right), v @ toward]) / spacing
        p[:, :2] -= p[:, :2].min(0)
        size = np.ceil(p[:, [1, 0]].max(0)).astype(int) + 1
        front, back = np.full((2, *size), -1e9)
        face, sheet = np.full((2, *size), -1)
        _draw(p, f, front, face, back, sheet)
        yield front, face, back, sheet, p[:, :2]


def gaps(out, spacing=1.0):
    """How much one would see through each triangle of the coat, in square millimeters, from all viewers together."""
    count, coat = sum(len(out[f"{k}_f"]) for k in MESHES), len(out["plumage_f"])
    # Another feather behind it is not half as bad as the background or the plain body under the coat.
    harm = np.full(count + 1, 0.25)
    harm[coat:][: len(out["hide_f"])][out["hide_part"][out["hide_f"][:, 0]] == "under"] = 1.0
    harm[-1] = 1.0
    seen = np.zeros(count)
    for front, face, back, sheet, _ in views(out, product(HEIGHTS, TURNS), spacing):
        through = back > front + 0.05
        seen += np.bincount(sheet[through], harm[face[through]], count) * spacing**2
    return seen[:coat]


def shown(out, whole, spacing=1.0, parts=50, hidden=0.6):
    """What viewers see of each feather: the most that any of them sees, in square millimeters, and how far along it the
    lowest place lies that shows, from 0 at the root to 1 at the tip.

    whole says which triangles of the coat are the feathers themselves and not their single barbs or second faces. Of
    what shows, the lowest fiftieth does not count. hidden stands for feathers that nobody sees.
    """
    f, count = out["plumage_f"], len(out["feather_length"])
    most, where = np.zeros(count), np.zeros((count, parts))
    for _, face, _, _, p in views(out, AROUND, spacing):
        y, x = np.nonzero((face >= 0) & np.append(whole, np.zeros(face.max() + 2, bool))[face])
        corner = f[face[y, x]]
        (ax, ay), (bx, by), (cx, cy) = (p[corner[:, k]].T for k in range(3))
        area = (bx - ax) * (cy - ay) - (by - ay) * (cx - ax)
        u, w = ((bx - x) * (cy - y) - (by - y) * (cx - x)) / area, ((cx - x) * (ay - y) - (cy - y) * (ax - x)) / area
        along = (np.column_stack([u, w, 1 - u - w]) * out["plumage_along"][corner]).sum(1)
        owner = out["plumage_owner"][corner[:, 0]]
        most = np.maximum(most, np.bincount(owner, minlength=count) * spacing**2)
        np.add.at(where, (owner, np.clip((along * parts).astype(int), 0, parts - 1)), 1)
    total = where.sum(1, keepdims=True)
    lowest = (np.cumsum(where, 1) > 0.02 * total).argmax(1) / parts
    return most, np.where(total[:, 0] > 0, lowest, hidden)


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
