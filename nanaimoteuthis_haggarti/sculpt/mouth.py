"""The mouth in the middle of the arms: the round mass of muscle, the lips and the opening for the beak."""

import numpy as np

import adult
import skeleton

MOUTH = skeleton.MOUTH
FOLDS = 22
#: The space inside the ring of arms: half its height, in mm, at distances behind the mouth. The arms bulge into it. Like the head
#: it is wider than high.
CAVITY = np.array([[-40, 60], [25, 115], [180, 180], [420, 212], [700, 232], [1000, 260], [1350, 290]], float)
WIDER = 1.18


def cavity(back):
    """Half the width and half the height of that space."""
    high = np.interp(back, CAVITY[:, 0], CAVITY[:, 1])
    return np.stack([WIDER * high, high], -1)


def hollow(f):
    """Clear that space inside the head. Do it before the arms are added."""
    wide, high = cavity(CAVITY[:, 0]).T
    f.sweep(skeleton.axis(CAVITY[:, 0]), np.column_stack([wide, high, high, 0 * high + 2]), blend=60, cut=True)


def add(f):
    """The end of the mouth mass with its ring of lips, just inside the ring of arms."""
    ring, mass, hole = (adult.mm("mouth", n) / 2 for n in ("lip_ring", "mass", "hole"))
    f.tube(MOUTH - np.array([[-5, 0, 0], [70, 0, 0], [190, 0, 0]]), (110, 124, 70), blend=45, cut=True)
    f.ellipsoid(MOUTH + (118, 0, 0), (118, mass, mass), blend=30)
    # The ring of lips is a little uneven, and drawn into folds that run in toward the opening.
    turn = np.linspace(0, 2 * np.pi, 41)
    thick = 0.25 * ring
    r = (ring - thick) * (1 + 0.03 * np.sin(2 * turn + 0.6) + 0.02 * np.sin(5 * turn))
    lip = np.column_stack([MOUTH[0] + 17 - 4 * np.sin(3 * turn + 1), r * np.cos(turn), r * np.sin(turn)])
    f.tube(lip, thick, blend=34, side=1)
    f.ellipsoid(MOUTH - (4, 0, 0), (75, hole + 6, hole + 2), blend=16, cut=True)
    for i in range(FOLDS):
        a = 2 * np.pi * (i + 0.22 * np.sin(2.7 * i)) / FOLDS
        depth = np.array([1.0, 7.0, 9.0, 5.5, 0.0]) * (0.55 + 0.45 * np.sin(4.1 * i) ** 2)
        r = np.array([hole - 4, hole + 5, ring - thick, ring - 8, ring + 6])
        x = MOUTH[0] + np.array([20, 1, -8, 4, 22])
        f.crease(np.column_stack([x, r * np.cos(a), r * np.sin(a)]), 7.0, depth, side=1)
