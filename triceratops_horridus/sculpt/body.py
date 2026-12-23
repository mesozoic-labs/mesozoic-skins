"""Neck, trunk and tail, in millimetres of the animal: x forward from the hips, y to the left, z up from the ground."""

import numpy as np

from spec import SPEC

TRUNK, NECK, TAIL = (np.array(sorted(SPEC[part]["stations"]), float) for part in ("trunk", "neck", "tail"))


def _along(f, points, sections, blend, tilt=0.0):
    """A long muscle or a part of the body, given from either end: half width, height above, depth below, squareness.

    tilt lowers its outer side, in degrees.
    """
    points, sections = np.asarray(points, float), np.asarray(sections, float)
    if points[0, 0] > points[-1, 0]:  # The kit takes up as up only for a line that runs forward.
        points, sections = points[::-1], sections[::-1]
    a = np.deg2rad(tilt)
    f.sweep(points, sections, blend=blend, sideways=(0, np.cos(a), -np.sin(a)))


def _level(f, rows, blend):
    """A part on the midline: x and z of its center line, half width, height above, depth below, squareness."""
    _along(f, np.column_stack([rows[:, 0], 0 * rows[:, 0], rows[:, 1]]), rows[:, 2:], blend)


def _trunk(f):
    # x, half width, belly, back, height of the widest place, squareness.
    f.loft(TRUNK, blend=0)
    # The row of spines stands a little out of the muscles beside it.
    x = np.linspace(-900, 1800, 16)
    top = np.interp(x, TRUNK[:, 0], TRUNK[:, 3])
    f.tube(np.column_stack([x, 0 * x, top - 44]), np.interp(x, [-900, -500, 800, 1800], [40, 58, 60, 40]), blend=70)


def _rump(f):
    """The plates of the two ilia make a broad flat rump."""
    c = SPEC["rump"]
    _along(f, c["path"], [(*row, c["squareness"]) for row in c["sections"]], 110, c["tilt"])
    # The forward prong of the pubis flares outward over the last ribs and fills the flank in front of the thigh.
    f.ellipsoid((590, 490, 1950), (330, 196, 230), blend=140)


def add(f):
    _trunk(f)
    _level(f, NECK, blend=110)
    _level(f, TAIL, blend=90)
    _rump(f)
