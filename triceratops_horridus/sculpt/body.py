"""Neck, trunk and tail, in millimetres of the animal: x forward from the hips, y to the left, z up from the ground."""

import numpy as np

from spec import SPEC

#: Upright sections of trunk and tail: x, half width, belly, back, height of the widest place, squareness.
TRUNK = np.array(sorted(SPEC["trunk"]["stations"] + SPEC["tail"]["stations"]), float)
#: Sections square to the line of the neck: x and z of the line, half width, height above, depth below, squareness.
NECK = np.array(sorted(SPEC["neck"]["stations"]), float)


def _along(f, points, sections, blend, tilt=0.0):
    """A long muscle or a part of the body, given from either end: half width, height above, depth below, squareness.

    tilt lowers its outer side, in degrees.
    """
    points, sections = np.asarray(points, float), np.asarray(sections, float)
    if points[0, 0] > points[-1, 0]:  # The kit takes up as up only for a line that runs forward.
        points, sections = points[::-1], sections[::-1]
    a = np.deg2rad(tilt)
    f.sweep(points, sections, blend=blend, sideways=(0, np.cos(a), -np.sin(a)))


def _trunk(f):
    """Trunk and tail in one piece, from the shoulders to the tip, so that no step shows where the tail begins."""
    f.loft(TRUNK, blend=0)
    # The row of spines stands a little out of the muscles beside it, and sinks into the tail.
    x = np.linspace(-1950, 1800, 24)
    under = np.interp(x, TRUNK[:, 0], TRUNK[:, 3]) - np.interp(x, [-1950, -1450], [104, 44])
    radius = np.interp(x, [-1950, -1500, -900, -500, 800, 1800], [10, 24, 40, 58, 60, 40])
    f.tube(np.column_stack([x, 0 * x, under]), radius, blend=70)


def _rump(f):
    """The plates of the two ilia make a broad flat rump."""
    c = SPEC["rump"]
    _along(f, c["path"], [(*row, c["squareness"]) for row in c["sections"]], 110, c["tilt"])
    # The forward prong of the pubis flares outward over the last ribs and fills the flank in front of the thigh.
    f.ellipsoid(c["pubis"][0], c["pubis"][1], blend=170)


def add(f):
    _trunk(f)
    _along(f, np.column_stack([NECK[:, 0], 0 * NECK[:, 0], NECK[:, 1]]), NECK[:, 2:], 110)
    _rump(f)
