"""The skeleton: the scanned bones in their living pose, and the bodies and joints that will move the skin.

The bones are those of NHMUK PV R36730, "Sophie", scanned and published by Maidment, Brassey and Barrett in 2015. They
stand as adult.json tells: see bones.standing().
"""

import numpy as np

import bones
from adult import SPEC, joint
from sculptkit.joints import joints
from sculptkit.rig import Bone, ordered

standing = bones.standing
SIDES = ("left", 1), ("right", -1)


def _at(place):
    """Where a body turns, in meters: a joint of adult.json or a place of its own."""
    return joint(place) / 1000 if isinstance(place, str) else np.array(place, float)


def bodies():
    """The bodies of the rig, in meters. Limits are in degrees from the standing pose, down and back positive.

    The backbone has 25 bodies where the animal had 71 joints. Each takes the sum of the joints that it stands for, and
    none turns under the middle of a plate. rigging.py adds the masses.
    """
    c, limits = SPEC["skeleton"], SPEC["movement"]["limits"]
    made = {"trunk": Bone(None, tuple(joint("hip") * (1, 0, 1) / 1000))}
    for name, parent, place in c["middle"]:
        made[name] = Bone(parent, tuple(_at(place) * (1, 0, 1)), joints(name, limits[name]))
    for side, sign in SIDES:
        for kind, parent, place in c["limbs"]:
            name, parent = f"{side}_{kind}", parent if parent in made else f"{side}_{parent}"
            made[name] = Bone(parent, tuple(_at(place) * (1, sign, 1)), joints(name, limits[kind], sign < 0))
    return ordered(made)


def carriers():
    """The body that carries each plate and each pair of spikes. They turn only with the vertebra under their foot."""
    plates = {f"plate_{row['number']:02d}": row["body"] for row in SPEC["plates"]["rows"]}
    return plates | {f"spikes_{row['name']}": row["body"] for row in SPEC["spikes"]["rows"]}
