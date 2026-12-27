"""The head: skin drawn tight over the scanned skull and lower jaw, with the soft parts that bone does not keep.

The scan holds replicas of both: see about in adult.json. Everything here is in the frame of the head: see
adult.head_frame(). Reptiles have hardly any flesh on the face, so the skin follows the bones and closes their openings.
Only the jaw muscles behind the eye, the throat and the nape are full.
"""

from functools import cache

import numpy as np

import beak
import bones
import face
from adult import SPEC, head_frame
from sculptkit.surface import step


@cache
def _drawn():
    """The skin drawn over the bones and the bones themselves as grids of distances, and the places of their points."""
    c = SPEC["head"]["skin"]
    p = np.vstack([bones.points(*bones.straight(name, head_frame()), c["spacing"]) for name in ("skull", "jaw")])
    p = p[(p[:, 0] > -350) | (p[:, 2] > 0)]  # Behind the ear a thin splinter stands out of the scanned skull.
    skin, bone = bones.wrapped(p, c["from"], c["to"], c["spacing"], c["reach"], c["blur"])
    axes = [a + c["spacing"] * np.arange(n) for a, n in zip(c["from"], skin.shape)]
    return skin, bone, np.meshgrid(*axes, indexing="ij", sparse=True)


def skin():
    """The skin of the head as a stored grid. Where the beaks are it dives under their horn."""
    c = SPEC["head"]["skin"]
    drawn, bone, (x, y, z) = _drawn()
    edge = np.minimum(*(beak.covered(name, x, y, z) for name in ("upper", "lower")))
    free = step(edge, -3.5, 1.5)
    thick = np.interp(x, *np.array(c["thick"], float)[::-1].T) * (0.62 + 0.38 * step(edge, 0, 30))
    thick = c["under_horn"] + (thick - c["under_horn"]) * free + c["roll"] * np.exp(-(((edge - 4.5) / 4) ** 2))
    least = c["under_horn"] + (c["least"] - c["under_horn"]) * free
    a, b, soft = drawn - thick, bone - least, 5.0
    out = np.minimum(a, b) - np.maximum(soft - np.abs(a - b), 0) ** 2 / (4 * soft)
    return {"distance": out.astype(np.float32), "origin": c["from"], "spacing": c["spacing"], "half": True}


def add(f):
    c, h = SPEC["head"], head_frame().on(f)
    h.volume(skin(), c["skin"]["spacing"], blend=c["blend"])
    rows = np.array(c["inside"], float)  # x, half width, bottom and top of what fills the head between the bones.
    middle = (rows[:, 2] + rows[:, 3]) / 2
    path, half = np.column_stack([rows[:, 0], 0 * middle, middle]), (rows[:, 3] - rows[:, 2]) / 2
    h.sweep(path, np.column_stack([rows[:, 1], half, half, np.full(len(rows), 2.6)]), blend=4)
    for pillow in c["pillows"]:  # Each lies so deep that its outer face runs through the places given.
        grid = np.array(pillow["grid"], float) - (0, pillow["thick"] / 2, 0)
        h.sheet(grid, pillow["thick"], blend=pillow["blend"])
    for path, radii, blend in c["cords"]:
        h.tube(path, radii, blend=blend)
    rows = np.array(c["throat"], float)  # x, z of the lowest place, half width, and how high it reaches into the head.
    path = np.column_stack([rows[:, 0], 0 * rows[:, 0], rows[:, 1] + rows[:, 3] / 2])
    h.sweep(
        path,
        np.column_stack([rows[:, 2], rows[:, 3] / 2, rows[:, 3] / 2, np.full(len(rows), 2.2)]),
        blend=c["throat_blend"],
    )
    face.add(h)
