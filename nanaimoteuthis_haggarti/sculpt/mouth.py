"""The mouth in the middle of the arms: the round mass of muscle, the lips and the opening for the beak."""

import numpy as np

import adult
import beak
import skeleton

MOUTH = skeleton.MOUTH
FOLDS = 23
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
    """The end of the mouth mass with its ring of lips, just inside the ring of arms, drawn up close round the jaws."""
    ring, mass, hole = (adult.mm("mouth", n) / 2 for n in ("lip_ring", "mass", "hole"))
    f.tube(MOUTH - np.array([[-5, 0, 0], [70, 0, 0], [190, 0, 0]]), (110, 124, 70), blend=45, cut=True)
    f.ellipsoid(MOUTH + (118, 0, 0), (118, mass, mass), blend=30)
    # The ring of lips is a little uneven. On both sides it swells over the wings of the lower jaw.
    turn = np.linspace(0, 2 * np.pi, 41)
    thick = 0.25 * ring
    r = (ring - thick) * (1 + 0.035 * np.sin(2 * turn + 0.6) + 0.03 * np.sin(5 * turn))
    swell = sum(np.exp(-(((turn - at) / 0.5) ** 2)) for at in (0.93, np.pi - 0.93))
    lip = np.column_stack([MOUTH[0] + 24 - 9 * swell - 1.5 * np.sin(3 * turn + 1), r * np.cos(turn), r * np.sin(turn)])
    f.tube(lip, thick, blend=34, side=1)
    # The furrow round them gets a soft bottom.
    a, r = np.linspace(0, 2 * np.pi, 49)[:, None], np.linspace(90, 126, 13)
    place = np.stack([0 * a * r - 150, r * np.cos(a), r * np.sin(a)], -1)
    wall = f.trace(place.reshape(-1, 3), (-1, 0, 0), reach=120).reshape(place.shape)
    f.tube(wall[np.arange(len(a)), wall[..., 0].argmax(1)] + (4, 0, 0), 6, blend=14, side=1)
    # The lips turn in and close round the jaws. Only their points and biting edges stand out, with a dark gap between them.
    f.ellipsoid(MOUTH + (-10, 0, 3), (50, hole + 14, hole + 12), blend=20, cut=True)
    f.ellipsoid(MOUTH + (34, 0, 11), (23, 21, 10), blend=8, cut=True)
    grid, thick, (line, wide, high) = beak.gape()
    f.sheet(grid, thick, blend=4, cut=True, side=1, smooth=False)
    along = line[-1] - line[0]
    f.tube(line, wide, flat=high, flat_axis=(-along[2], 0, along[0]), blend=7, cut=True)
    f.tube(
        MOUTH + np.array([[45, 0, 0], [80, 0, 4], [130, 0, 8]]),
        (15, 11, 5),
        flat=(10, 7, 4),
        flat_axis=(0, 0, 1),
        blend=8,
        cut=True,
    )
    # Folds run in over the lips toward the opening, some short and some long.
    for i in range(FOLDS):
        a = 2 * np.pi * (i + 0.28 * np.sin(2.7 * i)) / FOLDS
        long, deep = np.sin(1.9 * i) ** 2, 0.4 + 0.6 * np.sin(4.1 * i) ** 2
        r = np.array([26 + 14 * long, 40 + 6 * long, 52, 65, 80 - 4 * long, 95 - 10 * long])
        turned = a + 0.10 * np.sin(5.3 * i) * np.linspace(-1, 1, len(r))
        path = np.column_stack([0 * r - 150, r * np.cos(turned), 3 + r * np.sin(turned)])
        depth = np.array([0, 4.5, 8.5, 11.0, 8.0, 0]) * deep
        f.crease(f.trace(path, (-1, 0, 0), reach=120), 6.5 + 2.5 * deep, depth, side=1)
