"""The eyeballs. Only a dark glossy disc shows in the oval opening of the skin: the lens behind the clear front of the ball."""

import numpy as np

import adult
import skeleton
from sculptkit import parts

AROUND = 44


#: The way the left eye looks: to the side, and square to the skin round it.
LOOK = np.array([0.0, 1.0, 0.05])
#: How deep the front of each ball lies behind the place where adult.json has the eye, left and right, in mm.
DEEP = {1: 0.5, -1: 2.0}


def front(r):
    """How far before its middle the ball ends at a distance r from the line of sight. As in the drawing of a Cirrothauma eye its
    front is nearly flat, so that it lies flush in the skin. Under the lid it falls away."""
    r = np.asarray(r)
    return 0.5 * adult.mm("eye", "ball") - r**2 / 800 - 0.05 * np.maximum(r - 84, 0) ** 2


def _profile():
    """From the middle of the disc outward and back into the head: distance from the line of sight and height along it."""
    ball, disc, lens = (adult.mm("eye", n) / 2 for n in ("ball", "disc", "lens"))
    # The lens lifts the clear front of the ball a little. A fine groove ends the disc, and the pale ring lies round it.
    r = np.array([0.1, 0.25, 0.42, 0.6, 0.8, 0.93, 1.0])
    rows = [(x * lens, front(x * lens) + 3 * (1 - x**2) ** 0.8) for x in r]
    for x, down in (
        (lens + 0.5 * (disc - lens), 0.3),
        (disc - 3, 0.6),
        (disc, 2.0),
        (disc + 4, 0.7),
        (disc + 13, 0),
        (disc + 26, 0),
        (disc + 36, 0),
        (disc + 46, 0),
    ):
        rows.append((x, front(x) - down))
    rows += [(0.99 * ball, 0.4 * ball), (0.7 * ball, -0.35 * ball)]
    return np.array(rows)


def place(side):
    """The middle of an eyeball and the way it looks."""
    look = LOOK * (1, side, 1) / np.linalg.norm(LOOK)
    return skeleton.EYE * (1, side, 1) - look * (front(0) + DEEP[side]), look


def both():
    """Both eyes as one mesh, and for each vertex its row in the profile: up to 8 is the dark disc."""
    vertices, faces, rows = [], [], []
    for side in (1, -1):
        center, look = place(side)
        v, f, row, _ = parts.lathe(_profile(), center, look, around=AROUND)
        faces.append(f + sum(map(len, vertices)))
        vertices.append(v), rows.append(row)
    return np.vstack(vertices), np.vstack(faces), np.concatenate(rows)
