"""The rig's skeleton: where every joint lies, how far it turns, and which flesh moves with it. In meters.

Bodies that the training model in mesozoic-labs also has keep its names, and most of their joints lie in the same
places. Three in the tail lie 25 to 38 mm farther forward here, and the feet stand 40 mm closer together. The chest, the
two upper joints of the neck, the outer parts of the toes, the thumb and the fingers are extra.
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
#: The moving parts of the toes, each with the joint of the toe that it hangs on, counted from the base. A toe with more
#: joints than parts bends at the first one and at its claw.
TOE_BONES = {
    2: (("toe_d2", 0), ("tip_d2", 1), ("toe_claw", 2)),
    3: (("toe_d3", 0), ("tip_d3", 1), ("claw_d3", 3)),
    4: (("toe_d4", 0), ("tip_d4", 1), ("claw_d4", 4)),
}
#: Joints that take their limits from an entry of another name in adult.json.
SHARED_LIMITS = {
    "toe_d2_joint": "second_toe_base", "tip_d2_joint": "second_toe_middle", "toe_claw_joint": "second_toe_claw",
    "toe_d3_joint": "toes_base", "tip_d3_joint": "toes_middle", "claw_d3_joint": "toes_claw",
    "toe_d4_joint": "toes_base", "tip_d4_joint": "toes_middle", "claw_d4_joint": "toes_claw",
    "toe_d2_spread": "toes_spread", "toe_d4_spread": "toes_spread", "quills_2": "quills",
}  # fmt: skip


def _limits(name):
    """How far a joint turns in degrees, or one row for each of several joints, from movement in adult.json."""
    return number("movement", name).tolist()


def _mm(v):
    return tuple(np.round(np.asarray(v, float) / 1000, 5).tolist())


def _line(points, radii):
    """Cylinders along a line of places in millimeters."""
    return tuple((_mm(a), _mm(b), round(float(r) / 1000, 5)) for a, b, r in zip(points[:-1], points[1:], radii))


def bodies():
    """The rig as {name: Bone}, every bone after its parent. The right limbs mirror the left."""
    neck, trunk, tail = (SPINE.joints[k] for k in ("neck", "trunk", "tail"))
    at = {k: [(x, 0.0, z) for x, z in v] for k, v in (("neck", neck), ("trunk", trunk), ("tail", tail))}
    out = {
        "pelvis": Bone(None, _mm(PELVIS.origin),
                       flesh=_line([(-190, 0, 425), (-60, 0, 412), at["trunk"][CHEST]], (62, 100))),
        "chest": Bone("pelvis", _mm(at["trunk"][CHEST]),
                      (("chest_pitch", "y", *_limits("chest_pitch")), ("chest_yaw", "z", *_limits("chest_yaw"))),
                      _line([at["trunk"][CHEST], (262, 0, 430), at["neck"][0]], (104, 100))),
    }  # fmt: skip
    # The neck in three parts. at["neck"] runs from the back up to the head.
    parent = "chest"
    for i, name in enumerate(("neck", "neck_2", "neck_3")):
        a = NECK[i]
        b = NECK[i + 1] if i < 2 else 9
        joints = tuple(
            (f"{name}_{way}", axis, *_limits(f"neck_{way}")[i]) for way, axis in (("pitch", "y"), ("yaw", "z"))
        )
        middle = [
            np.array(p) + SPINE(SPINE.at(p[0]), -5) - SPINE(SPINE.at(p[0])) for p in (at["neck"][a], at["neck"][b])
        ]
        out[name] = Bone(parent, _mm(at["neck"][a]), joints, _line(middle, ((56, 40, 34)[i],)))
        parent = name
    joints = tuple(
        (f"head_{way}", axis, *_limits(f"head_{way}")) for way, axis in (("pitch", "y"), ("yaw", "z"), ("roll", "x"))
    )
    out["skull"] = Bone("neck_3", _mm(JOINTS["head"]), joints, _line([JOINTS["head"], JOINTS["snout"]], (52,)))
    # The tail bends mostly at its root. Bony rods stiffen the rest, though it still swings sideways.
    parent = "pelvis"
    for i in range(5):
        a, b = TAIL[i], TAIL[i + 1] if i < 4 else -1
        joints = tuple(
            (f"tail_{i + 1}_{way}", axis, *_limits(f"tail_{way}")[i]) for way, axis in (("pitch", "y"), ("yaw", "z"))
        )
        out[f"tail_{i + 1}"] = Bone(
            parent, _mm(at["tail"][a]), joints, _line([at["tail"][a], at["tail"][b]], ((58, 36, 24, 18, 14)[i],))
        )
        parent = f"tail_{i + 1}"
    for side, sign in (("l", 1), ("r", -1)):
        out |= _limbs(side, np.array([1, sign, 1.0]))
    masses = number("movement", "masses")
    for name, bone in out.items():
        paired, sign = name[:2] in ("l_", "r_"), -1 if name[:2] == "r_" else 1
        bone.mass, middle, size = masses[name[2:] if paired else name]
        bone.middle, bone.size = _mm(np.multiply(middle, (1, sign, 1))), _mm(size)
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
            tuple((f"{side}_{n}", _axis(a, flip), *_limits(SHARED_LIMITS.get(n, n))) for n, a in joints),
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
                              (("hip_pitch", "y"), ("hip_roll", "x"), ("hip_yaw", "z")),
                              [THIGH(-0.12, 0, 22), THIGH(0.5, 0, 10), knee], (66, 46)),
        f"{side}_tibia": limb(f"{side}_thigh", knee, (("knee", "y"),),
                              [SHANK(0.0, -8), SHANK(0.45, -5), ankle], (38, 24)),
        f"{side}_metatarsus": limb(f"{side}_tibia", ankle, (("ankle", "y"), ("ankle_roll", "x")),
                                   [ankle, FOOT(0.96)], (24,)),
    }  # fmt: skip
    for toe, bones in TOE_BONES.items():
        parent = f"{side}_metatarsus"
        ends = [first for _, first in bones[1:]] + [len(TOES[toe]) - 1]
        for (name, first), last in zip(bones, ends):
            line = list(TOES[toe][first : last + 1])
            joints = ((f"{name}_joint", "y"),)
            if first == 0 and toe != 3:
                joints += ((f"{name}_spread", "z"),)
            out[f"{side}_{name}"] = limb(parent, line[0], joints, line, (11,) * (len(line) - 1))
            parent = f"{side}_{name}"
    # The elbow bends about the axis across both arm bones. The wrist only folds the hand sideways, toward the ulna.
    elbow = np.cross(UPPER_ARM.axis, FOREARM.axis)
    wrist = np.cross(FOREARM.axis, HAND.along)
    shoulder = (("shoulder_pitch", "y"), ("shoulder_roll", "x"), ("shoulder_yaw", "z"))
    out[f"{side}_arm"] = limb("chest", JOINTS["shoulder"], shoulder, [JOINTS["shoulder"], JOINTS["elbow"]], (24,))
    out[f"{side}_forearm"] = limb(
        f"{side}_arm", JOINTS["elbow"], (("elbow", elbow),), [JOINTS["elbow"], JOINTS["wrist"]], (22,)
    )
    knuckle = HAND(FINGERS[2][1])
    # The flight feathers of the forearm turn half as far as the hand when the wing opens. Two bodies that always turn
    # by the same angle carry them, one from the elbow and one from the wrist: between them each feather keeps its root.
    for name, place in (("quills", "elbow"), ("quills_2", "wrist")):
        out[f"{side}_{name}"] = limb(f"{side}_forearm", JOINTS[place], ((name, wrist),), [JOINTS[place]] * 2, ())
    out[f"{side}_hand"] = limb(
        f"{side}_forearm", JOINTS["wrist"], (("wrist", wrist),), [JOINTS["wrist"], knuckle], (19,)
    )
    curl = np.cross(HAND.along, HAND.palm)
    thumb = [HAND(p) for p in FINGERS[1][1:]]
    fingers = [HAND(p) for p in FINGERS[2][1:]]
    out[f"{side}_thumb"] = limb(f"{side}_hand", thumb[0], (("thumb", curl),), thumb, (10,) * (len(thumb) - 1))
    out[f"{side}_fingers"] = limb(f"{side}_hand", fingers[0], (("fingers", curl),), fingers, (14,) * (len(fingers) - 1))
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
