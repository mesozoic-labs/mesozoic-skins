"""The mouth: its cut runs from the beak to the corner of the mouth, far in front of the joint of the jaw.

How a mouth opens and closes is in jaws.py of the kit. All numbers are in the frame of the head. The lower row of teeth
stands inside the upper one, as in the scan: closed, the jaws fit into each other like a box and its lid.
"""

from functools import cache

import numpy as np

from adult import SPEC, head_frame, hinge
from sculptkit.jaws import Mouth, Opened
from sculptkit.surface import step

#: Outside this box the jaw moves nothing, whether the mouth is open or closed.
BOX = (-432, -130, -170), (22, 130, 112)
#: Half the width in mm of the slit between the closed lips, and how round their edges are.
SLIT, ROUND = 0.15, 2.0


@cache
def mouth():
    maps = {"start": (-436.0, 0.0), "spacing": (2.0, 1.0), "count": (230, 140)}
    return Mouth(SPEC["mouth"], SPEC["mouth"]["lip"], hinge(), slit=SLIT, **maps)


def opened(field, angle=None):
    """The field of the animal with its mouth as wide open as it goes. The mesh is laid on it."""
    return Opened(field, mouth(), head_frame(), SPEC["mouth"]["opens"] if angle is None else angle, BOX, ROUND)


def rim(points, moved):
    """How many mm the hide runs in over the edges of the lips before the lining of the mouth begins."""
    x = head_frame().back(points)[:, 0]
    return 1.5 + step(-x, 60, 75) * (2.0 + 4.0 * moved)


def _tooth(c):
    """One small tooth that stands on its root: a flat leaf with a few low points on its edge."""
    wide, high, thick = c["wide"] / 2, c["high"], c["thick"] / 2
    turn = np.linspace(0, 2 * np.pi, 8, endpoint=False)
    rings = [
        (-0.55, 0.55, 0.8),
        (0.0, 0.62, 1.0),
        (0.4, 1.0, 0.8),
        (0.7, 0.72, 0.5),
    ]  # Height, half width, half thickness.
    v = [
        np.column_stack([w * wide * np.cos(turn), t * thick * np.sin(turn), np.full(8, z * high)]) for z, w, t in rings
    ]
    v = np.vstack([*v, [(0, 0, high)]])
    f, n = [], np.arange(8)
    for i in range(len(rings) - 1):
        a, b = i * 8 + n, i * 8 + (n + 1) % 8
        f += [np.column_stack([a, b, b + 8]), np.column_stack([a, b + 8, a + 8])]
    a, b = 8 * (len(rings) - 1) + n, 8 * (len(rings) - 1) + (n + 1) % 8
    f.append(np.column_stack([a, b, np.full(8, len(v) - 1)]))
    f.append(np.column_stack([n[2:] * 0, n[1:-1] + 1, n[1:-1]]))
    return v, np.vstack(f)


def teeth(part):
    """The teeth of the upper or the lower jaw, both sides, in the animal's axes. They are seen in a wide open mouth only."""
    c = SPEC["mouth"]["teeth"]
    row = np.array(c[part], float)
    way = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(row, axis=0), axis=1))])
    rng, v0, f0 = np.random.default_rng(c["seed"]), *_tooth(c)
    vertices, triangles, up = [], [], 1 if part == "lower" else -1
    for side in (1, -1):
        for at in np.arange(0.5 * c["apart"], way[-1], c["apart"]):
            at = at + rng.normal(0, 0.05 * c["apart"])
            p, q = (np.array([np.interp(a, way, row[:, k]) for k in range(3)]) for a in (at, at + 1))
            along = (q - p) / np.linalg.norm(q - p)
            size = rng.uniform(0.85, 1.1) * (0.8 + 0.2 * np.sin(np.pi * at / way[-1]))
            local = v0 * (size, size, up * size * rng.uniform(0.75, 1.0))  # Worn to different heights.
            q = p + local[:, :1] * along + local[:, 1:2] * np.array((-along[1], along[0], 0)) + local[:, 2:] * (0, 0, 1)
            triangles.append((f0 if up * side > 0 else f0[:, ::-1]) + sum(len(x) for x in vertices))
            vertices.append(q * (1, side, 1))
    return head_frame()(np.vstack(vertices)), np.vstack(triangles)
