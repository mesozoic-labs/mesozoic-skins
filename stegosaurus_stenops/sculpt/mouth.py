"""The mouth: its cut runs from the beak to the corner of the mouth, far in front of the joint of the jaw.

How a mouth opens and closes is in jaws.py of the kit. All numbers are in the frame of the head. The lower row of teeth
stands inside the upper one, as in the scan: closed, the jaws fit into each other like a box and its lid.
"""

from functools import cache

import numpy as np

from adult import SPEC, head_frame, hinge
from sculptkit.jaws import Mouth, Opened
from sculptkit.surface import step

#: Outside this box the jaw moves nothing, whether the mouth is open or closed. Its mm are those of the head.
BOX = (-432, -130, -170), (22, 130, 112)
#: Half the width in mm of the slit between the closed lips, and how round their edges are.
SLIT, ROUND = 0.15, 2.0
#: The lips can be seen behind this x of the head. In front of it horn covers them.
LIPS = -52.0
#: The mesh is laid with the mouth open by so many degrees, however far the joint opens. With most other angles from 5 to
#: 25 the lining passed through itself.
LAID = 20
#: The rings of vertices round a tooth from its root upward: height, half width, half thickness, and share of the bend of
#: its root. Its tip is one vertex more.
RINGS, ROUND_A_TOOTH = ((-0.9, 0.5, 0.7, 1.0), (0.0, 0.62, 1.0, 0.45), (0.4, 1.0, 0.8, 0.0), (0.7, 0.72, 0.5, 0.0)), 8


@cache
def mouth():
    (rear, *_), (front, wide, _) = BOX
    # The maps reach a little beyond the box, at 2 mm along the head and 1 mm across.
    maps = {"start": (rear - 4.0, 0.0), "spacing": (2.0, 1.0), "count": ((front - rear) // 2 + 3, wide + 10)}
    return Mouth(SPEC["mouth"], SPEC["mouth"]["lip"], hinge(), slit=SLIT, **maps)


def opened(field):
    """The field of the animal with its mouth wide open. The mesh is laid on it."""
    return Opened(field, mouth(), head_frame(), LAID, BOX, ROUND)


def rim(points, moved):
    """How many mm the hide runs in over the edges of the lips before the lining of the mouth begins."""
    x = head_frame().back(points)[:, 0]
    return 1.5 + step(-x, 50, 62) * (2.0 + 4.0 * moved)


def _tooth(c, into):
    """One small tooth that stands on its root: a flat leaf that is widest in its middle and ends in one point.

    Its root bends outward into the jaw by so many mm. The wall of the upper jaw stands upright beside the row.
    """
    wide, high, thick, count = c["wide"] / 2, c["high"], c["thick"] / 2, ROUND_A_TOOTH
    turn = np.linspace(0, 2 * np.pi, count, endpoint=False)
    v = [
        np.column_stack([w * wide * np.cos(turn), t * thick * np.sin(turn) - b * into, np.full(count, z * high)])
        for z, w, t, b in RINGS
    ]
    v = np.vstack([*v, [(0, 0, high)]])
    f, n = [], np.arange(count)
    for i in range(len(RINGS)):
        a, b = i * count + n, i * count + (n + 1) % count
        if i < len(RINGS) - 1:
            f += [np.column_stack([a, b, b + count]), np.column_stack([a, b + count, a + count])]
    f.append(np.column_stack([a, b, np.full(count, len(v) - 1)]))
    f.append(np.column_stack([n[2:] * 0, n[1:-1] + 1, n[1:-1]]))
    return v, np.vstack(f)


def teeth(part):
    """The teeth of the upper or the lower jaw, both sides, in the animal's axes. They are seen in a wide open mouth only."""
    c = SPEC["mouth"]["teeth"]
    row = np.array(c[part], float)
    way = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(row, axis=0), axis=1))])
    rng, v0, f0 = np.random.default_rng(c["seed"]), *_tooth(c, c["into"][part])
    vertices, triangles, up = [], [], 1 if part == "lower" else -1
    for side in (1, -1):
        for at in np.arange(0.5 * c["apart"], way[-1], c["apart"]):
            at = min(at + rng.normal(0, 0.05 * c["apart"]), way[-1] - 1)
            p, q = (np.array([np.interp(a, way, row[:, k]) for k in range(3)]) for a in (at, at + 1))
            along = (q - p) / np.linalg.norm(q - p)
            size = rng.uniform(0.85, 1.1) * (0.8 + 0.2 * np.sin(np.pi * at / way[-1]))
            local = v0 * (size, size, up * size * rng.uniform(0.75, 1.0))  # Worn to different heights.
            q = p + local[:, :1] * along + local[:, 1:2] * np.array((-along[1], along[0], 0)) + local[:, 2:] * (0, 0, 1)
            triangles.append((f0 if up * side > 0 else f0[:, ::-1]) + sum(len(x) for x in vertices))
            vertices.append(q * (1, side, 1))
    return head_frame()(np.vstack(vertices)), np.vstack(triangles)
