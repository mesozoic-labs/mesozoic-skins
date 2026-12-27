"""The horny beak, upper and lower, in the frame of the head: a sheath over the toothless bone in front of both jaws.

The skin ends on it along a line that is chosen: see beak in adult.json. There it swells to a low soft edge and dives
under the horn. The upper beak overhangs the lower one like a shallow trough, so that the closed mouth shows one edge.
"""

from functools import cache

import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates
from skimage.measure import points_in_poly

import bones
from adult import SPEC, head_frame
from sculptkit import mesh, surface
from sculptkit.field import Field
from sculptkit.surface import step

#: The boxes of the two beaks in the frame of the head, wide enough for horn 12 mm thick, and the spacing in mm of the
#: grids of their bones.
BOX, SPACING = {"upper": ((-84, 0, -36), (16, 50, 60)), "lower": ((-88, 0, -62), (12, 48, 12))}, 2.0
#: How the two outlines of the edge of the skin are closed in front, far outside the head.
AROUND = {"upper": [(-50, 90), (90, 90), (90, -20)], "lower": [(-58, -90), (90, -90), (90, -12)]}


def beside(name, x, z):
    """How far in mm places seen from the side lie from the part of the head that wears this beak. Negative inside."""
    line = np.vstack([SPEC["beak"][name]["skin_ends"], AROUND[name]]).astype(float)
    x, z = np.broadcast_arrays(x, z)
    p = np.column_stack([x.ravel(), z.ravel()])
    away = surface.from_segments(p, line, np.roll(line, -1, 0))[0].min(1)
    return np.where(points_in_poly(p, line), -away, away).reshape(x.shape)


def covered(name, x, y, z):
    """The same for the points of a grid with these axes, given as from np.meshgrid with sparse=True.

    On the ridge of the snout the skin runs forward as a round tongue between the two horns of the beak.
    """
    flat = beside(name, x[:, 0], z[:, 0])
    if name == "lower":
        return flat[:, None]
    long, round_ = SPEC["beak"]["tongue"]
    apart = x[1, 0, 0] - x[0, 0, 0]
    shift = long * (1 - np.exp(-((y / round_) ** 2))) * step(z, 22, 32) / apart
    i, j, k = np.meshgrid(*(np.arange(a.size) for a in (x, y, z)), indexing="ij")
    return map_coordinates(flat, [i + shift, k], order=1, mode="nearest")


@cache
def _bone(name):
    """The bone of this beak as a stored grid of distances, with its pits and gaps closed."""
    c, (low, high) = SPEC["beak"]["skin"], BOX[name]
    v, f = bones.straight({"upper": "skull", "lower": "jaw"}[name], head_frame())
    p = bones.points(v, f, SPACING)
    p = p[(p[:, 0] > low[0] - 40) & (p[:, 2] < 75)]
    skin, bone = bones.wrapped(p, low, high, SPACING, c["reach"], c["blur"])
    axes = [a + SPACING * np.arange(n) for a, n in zip(low, skin.shape)]
    return np.minimum(skin, bone + 1.4), np.meshgrid(*axes, indexing="ij", sparse=True)


def _shell(h, name):
    """The horn over the bone. Behind the edge of the skin it thins out and ends inside the flesh."""
    c = SPEC["beak"][name]
    solid, (x, y, z) = _bone(name)
    edge = covered(name, x, y, z)
    layer = c["side"] + (c["front"] - c["side"]) * step(x, -24, -2) * np.exp(-((y / 15) ** 2))
    if "chin" in c:  # The horn is thicker below and runs on into the skin of the throat without a step.
        more, high, long = c["chin"]
        layer = layer + more * step(-z, *high) * step(-x, *long)
    soft = gaussian_filter(solid - layer, SPEC["beak"]["skin"]["rounds"] / SPACING, mode="mirror")
    out = np.maximum(np.minimum(soft, solid - 0.45 * layer) + 6 * step(edge, 0.5, 9), edge - 9)
    if name == "upper":  # Nothing of it shows in the nostril.
        own, slope = SPEC["nostril"], np.deg2rad(SPEC["nostril"]["slope"])
        far, high = x - own["center"][0], z - own["center"][2]
        far, high = far * np.cos(slope) + high * np.sin(slope), high * np.cos(slope) - far * np.sin(slope)
        long, wide = np.array(own["opening"]) / 2 + 5.5
        out = np.maximum(out, wide * (1 - np.hypot(far / long, high / wide)))
    if "top" in c:  # The upper edge of the lower beak, rounded over 3 mm.
        over = z - np.interp(x, *np.array(c["top"], float).T)
        out = np.maximum(out, over) + np.maximum(3 - np.abs(out - over), 0) ** 2 / 12
    h.volume(
        {"distance": out.astype(np.float32), "origin": BOX[name][0], "spacing": SPACING, "half": True}, 1.5, blend=0
    )


def _rim(h, c):
    """The cutting edge of the upper beak: a blade that runs on past the bone, worn a little uneven, thin at its end.

    Its upper rows lean back into the shell, so that the front of the beak is a curve and no wall.
    """
    edge = np.array(c["edge"], float)  # The outer face at the cutting edge, from the front to the rear.
    along = np.gradient(edge[:, :2], axis=0)
    inward = np.column_stack([-along[:, 1], along[:, 0], 0 * along[:, 0]])
    inward /= np.linalg.norm(inward, axis=1, keepdims=True)
    worn = np.random.default_rng(c["seed"]).normal(0, c["worn"], len(edge)) * (edge[:, 1] > 8)
    rows = []
    for rise, thick, back in zip(c["rise"], c["thick"], c["leans"]):
        rows.append(edge + (back + 0.5 * thick) * inward)
        rows[-1][:, 2] += rise + worn * (rise < 5)
    h.sheet(np.array(rows), np.array(c["thick"], float)[:, None], blend=c["blend"])


def field(name, frame):
    """The field of one beak, laid in the frame of the head, and the corners of the box round it."""
    f = Field(0.8)
    h, c = frame.on(f), SPEC["beak"][name]
    _shell(h, name)
    if "rim" in c:
        _rim(h, c["rim"])
    if "filled" in c:  # The floor of the trough, which runs on under the tongue.
        h.sweep(*c["filled"], blend=5)
    low, high = np.array(BOX[name], float)
    low[1] = -high[1]
    corners = frame(low + (high - low) * np.array(np.meshgrid([0, 1], [0, 1], [0, 1], indexing="ij")).reshape(3, -1).T)
    return f, corners.min(0), corners.max(0)


def meshes(size=3.3):
    """Both beaks as closed meshes: {name: (vertices, triangles)}. size is the length of their edges in mm."""
    made = {}
    for name in BOX:
        f, low, high = field(name, head_frame())
        made[f"{name}_beak"] = mesh.carve(
            f, [(low, high, 2.0)], lambda p: np.full(len(p), size), lambda p: np.full(len(p), 0.1), 1.0
        )
    return made
