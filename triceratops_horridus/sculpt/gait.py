"""The walk of the adult, and the poses in which it stands and grazes: what walk.py of the kit wants to know for them.

The numbers are in the section "movement" of adult.json.
"""

import numpy as np

from rigging import FORE_LEG, HIND_LEG
from sculptkit import walk
from spec import SPEC

WALK = SPEC["movement"]["walk"]
#: How far the whole walk goes, in meters.
WAY = WALK["stride"] * WALK["strides"]
#: What it costs to change the speed of the joints of a leg in the air. Thigh and upper arm are the heaviest.
EFFORT = (2, 2, 2, 1, 0.7, 1, 0.6)
NAMES = walk.Names(
    legs={
        kind: walk.Leg(bones, (*(f"{bones[0]}_{way}" for way in ("swing", "spread", "turn")), *lower), EFFORT)
        for kind, bones, lower in (
            ("hind", HIND_LEG, ("hind_lower_knee", "pes_ankle", "pes_tilt")),
            ("fore", FORE_LEG, ("fore_lower_elbow", "manus_wrist", "manus_tilt")),
        )
    },
    neck=("cervicals",),
    tail=("caudals_1", "caudals_2", "caudals_3"),
    head="skull",
    blade="scapula_swing",
)
#: Where the left foot and the left hand of the sculpture stand: the lower and the upper corner of a box round each.
#: What lies below SOLE there can touch the ground.
BOX, SOLE = {"hind": ((-0.5, 0, -1), (0.8, 1, 0.30)), "fore": ((1.2, 0, -1), (2.3, 1, 0.28))}, 0.12
#: The hands carry a share of the weight between these.
HANDS = 0.2, 0.8


def walking(model, bones, made, say=print):
    """One pose for each frame of the walk. made holds the meshes of the finished animal in meters."""
    v = np.vstack([made["hide"][0], made["claws"][0]])
    soles = {kind: v[((v > low) & (v < high)).all(1)] for kind, (low, high) in BOX.items()}
    return walk.Walk(model, bones, NAMES, WALK, soles, SOLE)(HANDS, say=say)


def still(model, bones, name):
    """A pose at rest, "standing" or "grazing"."""
    return walk.still(model, bones, NAMES, SPEC["movement"][name])
