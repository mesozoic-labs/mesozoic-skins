"""Hands and feet, each in its own level frame. Pads, toes and hooves are the same on both sides, the skin on them is not.

x runs forward along the middle toe with 0 at the front of its hoof, y outward and z up from the ground, all in mm.
"""

import numpy as np

from sculptkit import limbs
from spec import SPEC


def hind(h):
    """The hind foot: four hoofed toes in front of one thick round pad that carries the weight."""
    c = SPEC["hind_foot"]
    limbs.column(h, c["column"])
    # The pad stands back from the first toe, whose hoof would vanish in it.
    h.ellipsoid(**c["hollow"], cut=True)
    for digit in c["digits"].values():
        limbs.toe(h, digit, blend=32)
    for side in (1, -1):
        rng = np.random.default_rng(40 + side)
        limbs.slack(h, rng, side, **c["heel"])  # The heel bulges over its edge under the load.
        for place in ((-470, 214, 40), (-300, 236, 36), (-430, -196, 38)):
            limbs.slack(h, rng, side, place, (90, 44, 34), 5)
    limbs.ankle(h, c["column"], c["folds"].values(), 7)


def hand(h):
    """The hand: a steep arch of five fingers. The inner three have hooves, the outer two end in small knobs."""
    c = SPEC["hand"]
    limbs.column(h, c["column"])
    h.ellipsoid(*c["web"], blend=60)  # Flesh fills the arch of the hand bones and joins the fingers.
    h.ellipsoid(**c["hollow"], cut=True)  # The thumb stands apart from the next finger.
    for digit in c["digits"].values():
        limbs.toe(h, digit, blend=30)
    h.ellipsoid(*c["outer_edge"], blend=70)  # Between the wrist and the fifth finger.
    for path, radii in c["knobs"].values():
        h.tube(path, radii, blend=48)
    for side in (1, -1):
        rng = np.random.default_rng(60 + side)
        for place in ((-400, -40, 40), (-330, 120, 44), (-370, -150, 38)):
            limbs.slack(h, rng, side, place, (60, 60, 34), 5)
    limbs.ankle(h, c["column"], c["folds"].values(), 11)


def hooves(frame, part):
    return {name: limbs.hoof(frame, digit) for name, digit in SPEC[part]["digits"].items()}
