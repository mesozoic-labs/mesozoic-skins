"""The bodies of the rig and the joints between them, in meters.

The backbone turns in 20 places where the animal had 76 joints. Each place stands at one of them and takes the sum of
those that it stands for. A leg has seven joints: the hip turns about three axes, and so does the ankle. Without the
twist of the ankle the knee would cut into the keel of the belly, or the foot would point outward. The small first toe
goes with the foot, and the shoulder blade with the front of the back.

Seen from the side and from above, the joints are those of the training model of the main project. Do not move one of
them alone. Its bodies are fewer, and each stands for these:

    pelvis              trunk, back_1 to back_3 and both arms
    neck                neck_1 to neck_5, it turns where neck_1 does
    head                skull and jaw
    tail_base           tail_1 to tail_4
    tail_distal         tail_5 to tail_11, it turns where tail_5 does
    left_thigh          left_thigh
    left_shin           left_shin
    left_metatarsus     left_foot, with the small first toe
    left_foot           the toes: left_toe_2 to left_toe_4 and their tips left_tip_2 to left_tip_4

and the right leg the same. So a pose of the training model fits this rig when the pieces share a turn among them.
"""

import numpy as np

import arms
from adult import SIDES, SPEC, joint
from sculptkit.joints import joints
from sculptkit.rig import Bone, ordered


def place(name):
    """Where a body of the left side turns, in meters: "knee" is a joint, "toes III 1" the first place of that toe."""
    if " " not in name:
        return joint(name) / 1000
    part, digit, number = name.split()
    return np.array(SPEC[part][digit]["joints"][int(number) - 1], float) / 1000


def _curl(body, name, limits, sign):
    """The joint of a finger. It bends about the finger's own axis, and a positive turn closes the hand."""
    digit = np.array(SPEC["fingers"][name.split()[1]]["joints"], float)
    axis = arms.frames(digit)[1]
    # A mirror turns the parts of an axis round that lie in it.
    return ((f"{body}_curl", tuple(np.round(axis * (sign, 1, sign), 5).tolist()), *limits),)


def bodies():
    """The bodies of the rig by name. Limits are in degrees from the standing pose, down and back positive.

    What each body weighs is not known here: the rig works it out from the flesh.
    """
    c, limits = SPEC["skeleton"], SPEC["movement"]["limits"]
    made = {"trunk": Bone(None, tuple(joint("hip") * (1, 0, 1) / 1000))}
    for name, parent, at in c["middle"]:
        made[name] = Bone(parent, tuple(at), joints(name, limits[name]))
    for sign, side in SIDES:
        for kind, parent, at in c["limbs"]:
            name, parent = f"{side}_{kind}", parent if parent in made else f"{side}_{parent}"
            if "curl" in limits[kind]:
                turns = _curl(name, at, limits[kind]["curl"], sign)
            else:
                turns = joints(name, limits[kind], sign < 0)
            made[name] = Bone(parent, tuple(place(at) * (1, sign, 1)), turns)
    return ordered(made)


if __name__ == "__main__":
    for name, bone in bodies().items():
        turns = ", ".join(f"{turn[0].removeprefix(name)[1:]} {turn[2]:g} to {turn[3]:g}" for turn in bone.joints)
        print(f"{name:16} {bone.parent or '-':16} {np.round(bone.at, 3)}  {turns}")
