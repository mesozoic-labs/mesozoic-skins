"""The mouth of this animal: its cut runs from the beak to the corner of the mouth, and the cheek horns hold the skin.

How a mouth opens and closes is in jaws.py of the kit. Everything here is in the skull frame, the heights of the roof
and the floor of the mouth too: see about.skull_frame in adult.json.
"""

from functools import cache

import numpy as np
from scipy.ndimage import map_coordinates

import face
import horn
from sculptkit.frames import Frame
from sculptkit.jaws import Mouth, Opened
from sculptkit.surface import step
from spec import SPEC, head_frame, hinge

#: Outside this box the jaw moves nothing, whether the mouth is open or closed.
BOX = (-1250, -480, -620), (80, 480, 420)
#: Half the width in mm of the slit between the closed lips, and how round their edges are.
SLIT, ROUND = 0.4, 9.0
#: The cheek horn holds the skin round its foot: how far from the horn in mm the skin begins to move, and where it is free.
HELD = 4.0, 90.0


@cache
def _held():
    """A map of the places round the left cheek horn: its corner and spacing in mm, and how free the skin is there."""
    field, low, high = horn.sheath("cheek_horn", Frame((0, 0, 0)))
    low, high, spacing = low - HELD[1], high + HELD[1], 5.0
    count = np.ceil((high - low) / spacing).astype(int) + 1
    free = step(field(low + spacing * np.indices(count).reshape(3, -1).T), *HELD)
    return low, spacing, free.reshape(count).astype(np.float32)


def _free(points):
    """0 where the cheek horn holds the skin, 1 where the skin can follow the jaw."""
    low, spacing, free = _held()
    at = [
        (points[:, 0] - low[0]) / spacing,
        (np.abs(points[:, 1]) - low[1]) / spacing,
        (points[:, 2] - low[2]) / spacing,
    ]
    return map_coordinates(free, at, order=1, cval=1.0)


@cache
def mouth():
    maps = {"start": (-1300.0, 0.0), "spacing": (5.0, 2.5), "count": (280, 200)}
    return Mouth(SPEC["mouth"], face.LIP, hinge(), slit=SLIT, free=_free, **maps)


def opened(field):
    """The field of the animal with its mouth as wide open as it goes."""
    return Opened(field, mouth(), head_frame(), SPEC["mouth"]["opens"], BOX, ROUND)


def rim(points, moved):
    """How far in mm the skin of the face runs in over the cut between the lips. moved is the share in the jaw.

    Over the upper beak no lower lip hides the cut, so the skin goes farther in. Beside the lower beak it ends at once.
    """
    p = head_frame().back(points)
    inward = np.interp(p[:, 0], face.LIP[::-1, 0], face.LIP[::-1, 1]) - np.abs(p[:, 1])
    return 6 + 16 * step(p[:, 0], -285, -250) * (1 - moved) - 5.5 * step(inward, 8, 16) * moved
