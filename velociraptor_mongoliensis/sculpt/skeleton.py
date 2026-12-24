"""The rig's skeleton: where every joint lies, how far it turns, and which flesh moves with it. In metres.

Bodies that the training model in mesozoic-labs also has keep its names. The chest, the two upper joints of the neck,
the outer halves of the toes, the thumb and the fingers are extra.
"""

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))

from adult import (  # noqa: E402
    FINGERS,
    FOOT,
    FOREARM,
    HAND,
    JOINTS,
    PELVIS,
    SHANK,
    SPINE,
    THIGH,
    TOES,
    UPPER_ARM,
    number,
)
from sculptkit.rig import Bone, ordered  # noqa: E402

#: Vertebrae at the joints of the rig, counted from the front of the neck and of the tail.
NECK, TAIL = (0, 3, 6), (0, 4, 9, 16, 25)
CHEST = 6  # The trunk bends a little behind this many back vertebrae.


def _mm(v):
    return tuple(np.round(np.asarray(v, float) / 1000, 5).tolist())


def _line(points, radii):
    """Cylinders along a line of places in millimetres."""
    return tuple((_mm(a), _mm(b), round(float(r) / 1000, 5)) for a, b, r in zip(points[:-1], points[1:], radii))


def bodies():
    """The rig as {name: Bone}, every bone after its parent. The right limbs mirror the left."""
    neck, trunk, tail = (SPINE.joints[k] for k in ("neck", "trunk", "tail"))
    at = {k: [(x, 0.0, z) for x, z in v] for k, v in (("neck", neck), ("trunk", trunk), ("tail", tail))}
    out = {
        "pelvis": Bone(None, _mm(PELVIS.origin),
                       flesh=_line([(-190, 0, 425), (-60, 0, 412), at["trunk"][CHEST]], (62, 100))),
        "chest": Bone("pelvis", _mm(at["trunk"][CHEST]), (("chest_pitch", "y", -6, 6), ("chest_yaw", "z", -6, 6)),
                      _line([at["trunk"][CHEST], (262, 0, 430), at["neck"][0]], (104, 100))),
    }  # fmt: skip
    # The neck in three parts. at["neck"] runs from the back up to the head.
    parent = "chest"
    for i, name in enumerate(("neck", "neck_2", "neck_3")):
        a = NECK[i]
        b = NECK[i + 1] if i < 2 else 9
        limits = ((-22, 24), (-24, 26), (-26, 30))[i]
        joints = ((f"{name}_pitch", "y", *limits), (f"{name}_yaw", "z", -24, 24))
        middle = [
            np.array(p) + SPINE(SPINE.at(p[0]), -5) - SPINE(SPINE.at(p[0])) for p in (at["neck"][a], at["neck"][b])
        ]
        out[name] = Bone(parent, _mm(at["neck"][a]), joints, _line(middle, ((56, 40, 34)[i],)))
        parent = name
    joints = (("head_pitch", "y", -32, 38), ("head_yaw", "z", -35, 35), ("head_roll", "x", -25, 25))
    out["skull"] = Bone("neck_3", _mm(JOINTS["head"]), joints, _line([JOINTS["head"], JOINTS["snout"]], (52,)))
    # The tail bends mostly at its root. Bony rods stiffen the rest, though it still swings sideways.
    parent = "pelvis"
    for i in range(5):
        a, b = TAIL[i], TAIL[i + 1] if i < 4 else -1
        pitch, yaw = ((-16, 20), (-6, 6), (-3, 3), (-2, 2), (-2, 2))[i], (18, 14, 12, 12, 12)[i]
        joints = ((f"tail_{i + 1}_pitch", "y", *pitch), (f"tail_{i + 1}_yaw", "z", -yaw, yaw))
        out[f"tail_{i + 1}"] = Bone(
            parent, _mm(at["tail"][a]), joints, _line([at["tail"][a], at["tail"][b]], ((58, 36, 24, 18, 14)[i],))
        )
        parent = f"tail_{i + 1}"
    for side, sign in (("l", 1), ("r", -1)):
        out |= _limbs(side, np.array([1, sign, 1.0]))
    return ordered(out)


def _limbs(side, flip):
    """One leg and one arm. Angles have the same sense on both sides.

    A positive angle swings the thigh down and back, bends the knee, opens the ankle and curls the toes down, but it
    unfolds the second toe. It lifts the elbow, folds the elbow and the wrist, and closes the fingers. Rolls and spreads
    turn outward, and so does the yaw of the hip, while that of the shoulder turns inward.
    """
    outward = flip[1]

    def limb(parent, at, joints, line, radii):
        return Bone(
            parent,
            _mm(at * flip),
            tuple((f"{side}_{n}", _axis(a, flip), *r) for n, a, *r in joints),
            _line([p * flip for p in line], radii),
        )

    def _axis(axis, flip):
        """An axis given for the left side. Mirroring a turn flips the parts of its axis that lie in the mirror."""
        if isinstance(axis, str):
            axis = {"x": (1, 0, 0), "y": (0, 1, 0), "z": (0, 0, 1)}[axis]
        x, y, z = np.asarray(axis, float)
        return tuple(np.round((x * outward, y, z * outward), 5).tolist())

    hip, knee, ankle, toes = (JOINTS[k] for k in ("hip", "knee", "ankle", "toes"))
    out = {
        f"{side}_thigh": limb("pelvis", hip,
                              (("hip_pitch", "y", -40, 45), ("hip_roll", "x", -12, 14), ("hip_yaw", "z", -12, 12)),
                              [THIGH(-0.12, 0, 22), THIGH(0.5, 0, 10), knee], (66, 46)),
        f"{side}_tibia": limb(f"{side}_thigh", knee, (("knee", "y", -45, 62),),
                              [SHANK(0.0, -8), SHANK(0.45, -5), ankle], (38, 24)),
        f"{side}_metatarsus": limb(f"{side}_tibia", ankle, (("ankle", "y", -62, 34), ("ankle_roll", "x", -10, 10)),
                                   [ankle, FOOT(0.96)], (24,)),
    }  # fmt: skip
    names = {2: ("toe_d2", "tip_d2", "toe_claw"), 3: ("toe_d3", "tip_d3"), 4: ("toe_d4", "tip_d4")}
    limits = {2: ((-60, 65), (-14, 164), (-70, 30)), 3: ((-70, 40), (-45, 35)), 4: ((-70, 40), (-45, 35))}
    for toe, bones in names.items():
        places = TOES[toe]
        parent = f"{side}_metatarsus"
        for i, (name, (low, high)) in enumerate(zip(bones, limits[toe])):
            line = places[i : i + 2] if i + 1 < len(bones) else places[i:]
            joints = ((f"{name}_joint", "y", low, high),)
            if i == 0 and toe != 3:
                joints += ((f"{name}_spread", "z", -10, 12),)
            out[f"{side}_{name}"] = limb(parent, places[i], joints, list(line), (11,) * (len(line) - 1))
            parent = f"{side}_{name}"
    # The elbow bends about the axis across both arm bones. The wrist only folds the hand sideways, toward the ulna.
    elbow = np.cross(UPPER_ARM.axis, FOREARM.axis)
    wrist = np.cross(FOREARM.axis, HAND.along)
    shoulder = (("shoulder_pitch", "y", -45, 60), ("shoulder_roll", "x", -10, 65), ("shoulder_yaw", "z", -35, 0))
    out[f"{side}_arm"] = limb("chest", JOINTS["shoulder"], shoulder, [JOINTS["shoulder"], JOINTS["elbow"]], (24,))
    out[f"{side}_forearm"] = limb(
        f"{side}_arm", JOINTS["elbow"], (("elbow", elbow, -85, 5),), [JOINTS["elbow"], JOINTS["wrist"]], (22,)
    )
    knuckle = HAND(FINGERS[2][1])
    out[f"{side}_hand"] = limb(
        f"{side}_forearm", JOINTS["wrist"], (("wrist", wrist, -80, 5),), [JOINTS["wrist"], knuckle], (19,)
    )
    curl = np.cross(HAND.along, HAND.palm)
    thumb = [HAND(p) for p in FINGERS[1][1:]]
    fingers = [HAND(p) for p in FINGERS[2][1:]]
    out[f"{side}_thumb"] = limb(f"{side}_hand", thumb[0], (("thumb", curl, -40, 50),), thumb, (10,) * (len(thumb) - 1))
    out[f"{side}_fingers"] = limb(
        f"{side}_hand", fingers[0], (("fingers", curl, -35, 55),), fingers, (14,) * (len(fingers) - 1)
    )
    return out


def lengths():
    """Distances between joints that the evidence also gives, in mm: (name, value in the model, value asked for)."""
    j = {k: np.array(b.at) * 1000 for k, b in bodies().items()}

    def gap(a, b):
        return float(np.linalg.norm(j[a] - j[b]))

    spine = SPINE
    return [
        ("hip to knee", gap("l_thigh", "l_tibia"), number("leg", "hip_to_knee")),
        ("knee to ankle", gap("l_tibia", "l_metatarsus"), number("leg", "knee_to_ankle")),
        ("ankle to toe III", gap("l_metatarsus", "l_toe_d3"), number("leg", "ankle_to_toes")),
        ("shoulder to elbow", gap("l_arm", "l_forearm"), number("arm", "humerus")),
        ("elbow to wrist", gap("l_forearm", "l_hand"), number("arm", "radius")),
        ("neck, along its curve", spine.head - spine.neck_base, 250.0),
        ("tail, along its curve", spine.tail_base - spine.tail_tip, 766.0),
    ]


if __name__ == "__main__":
    for name, bone in bodies().items():
        joints = ", ".join(j[0] for j in bone.joints)
        print(f"{name:14s} {bone.parent or '-':14s} {np.round(np.array(bone.at) * 1000, 1)}  {joints}")
