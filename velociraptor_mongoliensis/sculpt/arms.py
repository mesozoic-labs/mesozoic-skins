"""Shoulders, arms and hands under the feathers."""

import numpy as np

from adult import ANGLES, FINGERS, FOREARM, HAND, JOINTS, SPEC, UPPER_ARM, along, number, way
from claws import claw, cuff


def add(f):
    upper(f)
    forearm(f)
    hand(f)


def blade(t, up=0.0, out=0.0):
    """Places on the shoulder blade: a share of its length from the joint, shifted across it and out."""
    line = way(ANGLES["blade"])
    across = way(ANGLES["blade"] - 90)
    lean = np.array([0, -6.0, 0]) * t  # The rear end lies closer to the backbone.
    return JOINTS["shoulder"] + t * number("arm", "scapula") * line + up * across + lean + np.array([0, out, 0])


def shoulder(f):
    # The shoulder blade under its muscles, and the deltoid down to the crest of the humerus.
    f.tube([blade(0.0, 6), blade(0.40, 4, 4), blade(0.92, 0, 3)], [17, 14, 9], blend=16, flat=[12, 9, 6.5])
    f.tube([blade(0.22, 0, 3), blade(0.02, 0, 5), UPPER_ARM(0.36, -3, 2)], [13.5, 17, 12.5], blend=14)
    f.tube(
        [JOINTS["shoulder"] + (-10, -20, -24), JOINTS["shoulder"] + (0, -2, -8), UPPER_ARM(0.34, -6, -2)],
        [23, 19, 12],
        blend=18,
    )


def _limb(f, part, name, blend):
    t, deep, wide = number("flesh", name).T
    # Where the two parts of the arm meet at the elbow they fill each other out.
    slim = np.interp(np.linalg.norm(part(t) - JOINTS["elbow"], axis=1), [0, 40], [0.86, 1.0])
    f.tube([part(a) for a in t], slim * deep / 2, blend=blend, flat=slim * wide / 2, flat_axis=part.out)


def upper(f):
    """Shoulder and upper arm, which the coat of the body covers."""
    shoulder(f)
    _limb(f, UPPER_ARM, "upper_arm", 16)


def forearm(f):
    _limb(f, FOREARM, "forearm", 12)
    # The skin that spans the bent elbow in front, from the shoulder to the wrist.
    s = np.linspace(0, 1, 5)[:, None]
    reach = number("flesh", "skin_fold")
    ahead, below = UPPER_ARM(1 - s[:, 0] * 0.62), FOREARM(s[:, 0] * 0.80)
    between = np.linspace(0, 1, 5)
    web = ahead[:, None] * (1 - between[None, :, None]) + below[:, None] * between[None, :, None]
    inside = JOINTS["elbow"] + 0.5 * reach * (UPPER_ARM(0.5) + FOREARM(0.5) - 2 * JOINTS["elbow"]) / 60
    web += (inside - web) * (0.35 * np.sin(np.pi * between) * s)[..., None]  # Its free edge is drawn in.
    f.sheet(web, 3.2, blend=6)
    # And the fold behind the forearm that the wing feathers grow from.
    t, back = number("hand", "wing_fold").T
    f.tube(
        [FOREARM(a, -0.62 * b, 1.0) for a, b in zip(t, back)],
        0.42 * back + 0.8,
        blend=6,
        flat=[3.6] * len(t),
        flat_axis=FOREARM.out,
    )


def end(finger):
    """The last joint of a finger, the way back along the bone before it, and the way out on the back of the finger."""
    joint, c = HAND(FINGERS[finger][-2]), claw(f"finger_{finger}")
    back = along(joint, HAND(FINGERS[finger][-3]))
    up = c.up - (c.up @ back) * back
    return joint, back, up / np.linalg.norm(up)


def folds(f):
    """Where the last joints bend, the skin of the palm side lies in two folds. All flesh has to be there already."""
    turn = np.deg2rad(np.linspace(-74, 74, 13))[:, None]
    for finger in FINGERS:
        joint, back, up = end(finger)
        ways = -np.cos(turn) * up + np.sin(turn) * claw(f"finger_{finger}").side
        for behind, deep in ((9.5, 0.75), (15.5, 0.55)):
            # They run around the finger in a shallow curve.
            places = joint + (behind + 1.6 * np.sin(turn) ** 2) * back
            f.crease(f.trace(places, ways, reach=17), 1.2, deep * np.cos(turn[:, 0]) ** 0.6, sharp=0.3)


def fingertip(f, finger):
    """The end of a finger, from 28 mm behind its last joint to where the skin ends on the claw.

    The root of the claw is much deeper than the bone before it. The finger gets there bit by bit: below runs a long low
    pad that is flat on the palm side, and above lies the knuckle.
    """
    name = f"finger_{finger}"
    c, h = claw(name), number("claws", name)[2]
    joint, back, up = end(finger)

    def cord(behind, face, thick, wide):
        """A flattened cord below or above the bone, behind the joint. Its outer side lies face mm off the axis."""
        middle = h * (np.array(face) - np.sign(face) * np.array(thick))
        f.tube(joint + np.array(behind)[:, None] * back + middle[:, None] * up, h * np.array(thick), blend=5,
               flat=wide, flat_axis=c.side)  # fmt: skip

    cord([28, 17, 6, -3.5], [-0.35, -0.55, -0.71, -0.64], [0.22, 0.27, 0.27, 0.20], [5.2, 5.8, 6.1, 5.6])
    cord([24, 11, 2], [0.38, 0.44, 0.51], [0.28, 0.30, 0.28], [5.2, 5.6, 5.6])
    cuff(f, name, skin=1.0, blend=2.5)


def hand(f):
    palm = [HAND([-4, 0, 1]), HAND([14, 1.5, 1.5]), HAND([34, -1.5, 1.0]), HAND([54, -3, 0.5])]
    f.tube(palm, [11, 14.5, 13.5, 12], blend=7, flat=[8.6, 8.4, 7.8, 7.4], flat_axis=HAND.palm)
    for finger, places in FINGERS.items():
        joints = places[:-1]
        thick = np.array(SPEC["hand"]["flesh"]["value"][finger - 1], float)
        path, radii = [joints[0]], [thick[0]]
        for i in range(len(joints) - 1):
            path += [0.5 * (joints[i] + joints[i + 1]), joints[i + 1]]
            radii += [0.5 * (thick[i] + thick[i + 1]) * 0.84, thick[i + 1]]
        f.tube(HAND(path), radii, blend=5, flat=0.88 * np.array(radii), flat_axis=HAND.front)
        fingertip(f, finger)
    # Fingers two and three lie in one skin up to the last joint of the third, whose claw is free. Behind them runs the
    # fold with the wing feathers, along the backs of the bones.
    rows = []
    for x in number("hand", "web"):
        two, three = (np.array([x, *(np.interp(x, joints[:, 0], joints[:, i]) for i in (1, 2))])
                      for joints in (np.array(FINGERS[2]), np.array(FINGERS[3])))  # fmt: skip
        rows.append(HAND([two, 0.5 * (two + three), three]))
    f.sheet(np.stack(rows), 8.5, blend=5)
    # Between the pad of the third finger and the second one the skin rounds out. Otherwise a deep slit would remain.
    f.ellipsoid(HAND([101, -5.5, 6.5]), (9, 5.5, 5), blend=6)
    fold = [[-6, -11, -0.5], [30, -15, -0.5], [70, -14, 1.0], [98, -10, 1.5], [120, -4, 5.0]]
    f.tube(HAND(fold), [6.6, 7.0, 6.4, 5.0, 3.6], blend=6, flat=[3.8, 3.8, 3.7, 3.2, 2.7], flat_axis=HAND.palm)
    folds(f)
