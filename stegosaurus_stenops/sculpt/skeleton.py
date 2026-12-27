"""The skeleton: the scanned bones in their living pose, and the bodies and joints that will move the skin.

The bones are those of the mounted skeleton NHMUK PV R36730, "Sophie", with its replicas. Maidment, Brassey and Barrett
published the scan in 2015. What is a replica and how the bones stand here is told under about in adult.json.

The training model of the main project has fewer bodies. Each of them stands for several of these:

    torso                    trunk, back_1 to back_5, both scapulae, caudals_1 and caudals_2
    neck                     cervicals_1 to cervicals_6, skull and dentary
    tail_1                   caudals_3 to caudals_5
    tail_2                   caudals_6 to caudals_8
    tail_3                   caudals_9 and caudals_10
    tail_4                   caudals_11 to caudals_14
    lf_upper, lower, foot    left_fore_upper, left_fore_lower, left_manus with left_fingers; rf_ is the right side
    lh_upper, lower, foot    left_hind_upper, left_hind_lower, left_pes with left_toes; rh_ is the right side

Its x is smaller by 0.62 m. Seen from the side, the joints that both have lie within 6 mm of each other. Its legs are
flat, so knee, ankle, elbow and wrist lie up to 41 mm closer to the midline or farther from it than here.
"""

import numpy as np

import bones
from adult import SPEC, joint
from sculptkit.joints import joints
from sculptkit.rig import Bone, ordered

standing = bones.standing
SIDES = (1, "left"), (-1, "right")


def _at(place):
    """Where a body turns, in meters: a joint of adult.json or a place of its own."""
    return joint(place) / 1000 if isinstance(place, str) else np.array(place, float)


def bodies():
    """The bodies of the rig, in meters. Limits are in degrees from the standing pose, down and back positive.

    The backbone has 25 bodies where the animal had 71 joints. Each takes the sum of the joints that it stands for. The
    pieces of the back also roll by a little, because hips and shoulders do not roll at the same time in the walk.
    rigging.py adds the masses.
    """
    c, limits = SPEC["skeleton"], SPEC["movement"]["limits"] | {"dentary": {"open": (0, SPEC["mouth"]["opens"])}}
    made = {"trunk": Bone(None, tuple(joint("hip") * (1, 0, 1) / 1000))}
    for name, parent, place in c["middle"]:
        made[name] = Bone(parent, tuple(_at(place) * (1, 0, 1)), joints(name, limits[name]))
    for sign, side in SIDES:
        for kind, parent, place in c["limbs"]:
            name, parent = f"{side}_{kind}", parent if parent in made else f"{side}_{parent}"
            made[name] = Bone(parent, tuple(_at(place) * (1, sign, 1)), joints(name, limits[kind], sign < 0))
    return ordered(made)


def carriers():
    """The body that carries each plate and each pair of spikes. They turn only with the vertebra under their foot."""
    plates = {f"plate_{row['number']:02d}": row["body"] for row in SPEC["plates"]["rows"]}
    return plates | {f"spikes_{row['name']}": row["body"] for row in SPEC["spikes"]["rows"]}
