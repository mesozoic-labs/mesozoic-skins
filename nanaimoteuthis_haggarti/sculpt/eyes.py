"""The eyeballs. Only a dark glossy disc shows in the oval opening of the skin: the lens behind its clear cover."""

import numpy as np

import adult
import skeleton
from sculptkit import parts

AROUND = 44


def _profile():
    """From the middle of the disc outward and back into the head: distance from the line of sight and height along it."""
    ball, disc, lens = (adult.mm("eye", n) / 2 for n in ("ball", "disc", "lens"))
    # The lens lifts the clear cover over it a little. A fine groove ends the disc, and the pale ring lies round it.
    r = np.array([0.1, 0.25, 0.42, 0.6, 0.8, 0.93, 1.0])
    rows = [(x * lens, np.sqrt(ball**2 - (x * lens) ** 2) + 9 * (1 - x**2) ** 0.8) for x in r]
    for x, down in (
        (lens + 0.5 * (disc - lens), 0.5),
        (disc - 3, 0.8),
        (disc, 3.0),
        (disc + 4, 1.0),
        (disc + 13, 0),
        (disc + 26, 0),
        (disc + 40, 0),
        (0.965 * ball, 0),
    ):
        rows.append((x, np.sqrt(ball**2 - x**2) - down))
    rows += [(0.99 * ball, 0.0), (0.7 * ball, -0.35 * ball)]
    return np.array(rows)


def place(side):
    """The middle of an eyeball and the way it looks: to the side and a little toward the arms and down."""
    look = np.array([-0.05, side, -0.03])
    return skeleton.EYE * (1, side, 1) - look / np.linalg.norm(look) * (0.5 * adult.mm("eye", "ball") - 5), look


def both():
    """Both eyes as one mesh, and for each vertex its row in the profile: up to 8 is the dark disc."""
    vertices, faces, rows = [], [], []
    for side in (1, -1):
        center, look = place(side)
        v, f, row, _ = parts.lathe(_profile(), center, look, around=AROUND)
        faces.append(f + sum(map(len, vertices)))
        vertices.append(v), rows.append(row)
    return np.vstack(vertices), np.vstack(faces), np.concatenate(rows)
