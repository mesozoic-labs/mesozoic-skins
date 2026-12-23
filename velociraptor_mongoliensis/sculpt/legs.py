"""Thighs, shanks and feet."""

import numpy as np

from adult import FOOT, PELVIS, SHANK, SPEC, THIGH, TOES, number
from body import rounded
from claws import cuff


def add(f):
    """Everything below the knee. The thighs are part of the body: see animal.trunk()."""
    shank(f)
    foot(f)


def thigh(f):
    t, deep, wide, out = number("flesh", "thigh").T
    # Drawn in a little, because the muscles below fill it out again.
    size = np.column_stack([wide / 2 * 0.88, deep / 2 * 0.88, deep / 2 * 0.86, np.full(len(t), 2.1)])
    size[0] *= (0.86, 0.80, 0.80, 1)
    f.sweep(*rounded(THIGH(t, 0, out - 1.5), size, start=28), blend=20, sideways=THIGH.out)
    # In front: from the ilium over the femur, which bows forward, to the kneecap.
    f.tube([PELVIS([52, 34, 10]), THIGH(0.30, 30, 14), THIGH(0.64, 25, 9), THIGH(0.96, 11, 1)], [20, 23, 17.5, 11],
           blend=17, flat=[11, 20, 18, 14.5])  # fmt: skip
    # Behind: from the back of the ilium and the ischium to the sides of the shank.
    f.tube([PELVIS([-52, 32, 6]), THIGH(0.42, -26, 15), THIGH(0.82, -19, 8), SHANK(0.14, -16, 8)], [21, 23, 12.5, 8.5],
           blend=17, flat=[11, 18, 13.5, 9.5])  # fmt: skip
    f.tube(
        [PELVIS([-70, 18, -40]), THIGH(0.55, -28, -2), SHANK(0.16, -17, -7)], [17, 17.5, 8], blend=17, flat=[11, 14, 8]
    )
    # Over the hip joint.
    f.ellipsoid(PELVIS([10, 35, 10]), (44, 14, 22), blend=18, pitch=4)


def shank(f):
    t, front, back, half, out = number("flesh", "shank").T
    # The last section is drawn in, so that the ankle's own shape shows and not the end of a tube. Above, the muscles
    # below fill the sections up to their full size.
    front, back, half = (np.interp(t, [0, 0.45, 0.6, 0.96, 1], [first, 0.95, 1, 1, 0.80]) * c
                         for c, first in ((front, 0.98), (back, 0.93), (half, 0.94)))  # fmt: skip
    f.sweep(SHANK(t, 0, out), np.column_stack([half, front, -back, np.full(len(t), 2.0)]), blend=12, sideways=SHANK.out)
    # The two heads of the calf and the long muscle on the shin.
    f.tube([SHANK(0.03, -16, 11), SHANK(0.20, -23, 12), SHANK(0.46, -13, 8)], [12, 14, 6], blend=12)
    f.tube([SHANK(0.03, -16, -8), SHANK(0.18, -23, -9), SHANK(0.42, -13, 0)], [12, 13.5, 6], blend=12)
    f.tube([SHANK(0.03, 12, 5), SHANK(0.22, 9, 10), SHANK(0.56, 4, 11)], [11, 11.5, 6], blend=10)


def foot(f):
    ankle(f)
    metatarsus(f)
    for toe in TOES:
        flesh(f, toe)


def ankle(f):
    # The roller of the shin with its two knobs, and the heel tendon that runs over it to the back of the foot.
    middle = SHANK(1.0)
    f.tube([SHANK(1.0, 1.6, -11.6), SHANK(1.0, 1.6, 11.2)], [13.2, 13.2], blend=7)
    f.ellipsoid(SHANK(0.985, 0, 15.2), (7.6, 4.6, 8.2), blend=5)
    f.ellipsoid(SHANK(0.985, 0, -15.2), (7.6, 4.4, 8.2), blend=5)
    f.tube([SHANK(0.52, -18.5), SHANK(0.74, -10.2), SHANK(0.93, -10.6), middle - 13.4 * FOOT.front, FOOT(0.16, -11.2), FOOT(0.40, -9.4)],
           [5.8, 4.4, 4.5, 4.9, 4.8, 4.2], blend=7, flat=[6, 5.2, 6.0, 7.4, 7.0, 5.8], flat_axis=SHANK.out)  # fmt: skip


def metatarsus(f):
    t, front, back, half, out = number("flesh", "metatarsus").T
    # A little slimmer than asked for, because the tendons add to it.
    front, back, half = (
        np.where(t < 0.05, 0.84, share) * c for c, share in ((front, 0.90), (back, 0.92), (half, 0.96))
    )
    f.sweep(FOOT(t, 0, out), np.column_stack([half, front, -back, np.full(len(t), 2.3)]), blend=7, sideways=FOOT.out)
    # The first metatarsal is a splint on the inner side that carries the small first toe.
    base = TOES[1][0]
    f.tube(
        [base - 30 * FOOT.axis + 9 * FOOT.out, base - 13 * FOOT.axis + 3.5 * FOOT.out, base], [4.6, 5.4, 6.0], blend=9
    )
    # The tendons that lift the toes, on the front of the foot, and the shallow furrows between the three bones.
    f.tube([FOOT(0.10, 8.0, 1), FOOT(0.55, 6.6, 0), FOOT(0.98, 8.6, 0)], [3.0, 2.7, 3.0], blend=5)
    for out in (-7.6, 7.8):
        line = FOOT(np.linspace(0.16, 0.90, 7), 20, np.linspace(0.75, 1.15, 7) * out)
        f.crease(f.trace(line, FOOT.front, reach=40), 2.6, np.array([0.1, 0.7, 1.0, 1.0, 1.0, 0.8, 0.2]))


def flesh(f, toe):
    """One toe: skin over its bones, thicker at the joints, and pads below them that the ground presses flat."""
    places, name = TOES[toe], {1: "toe_1", 2: "sickle", 3: "toe_3", 4: "toe_4"}[toe]
    joints = places[:-1]
    deep = np.array(SPEC["foot"]["bone_depth"]["value"][toe - 1], float) / 2
    wide = np.array(SPEC["foot"]["flesh_width"]["value"][toe - 1], float) / 2
    turn = np.deg2rad(number("foot", "yaws")[toe - 1])
    side = np.array([-np.sin(turn), np.cos(turn), 0.0])
    # Each bone is slimmer between its ends.
    path, high, half = [joints[0]], [deep[0] + 1.7], [wide[0]]
    for i in range(len(joints) - 1):
        path += [0.5 * (joints[i] + joints[i + 1]), joints[i + 1]]
        high += [0.5 * (deep[i] + deep[i + 1]) * 0.93 + 1.5, deep[i + 1] + 1.5]
        half += [0.5 * (wide[i] + wide[i + 1]) * (0.94 if toe in (3, 4) else 0.91), wide[i + 1]]
    f.tube(path, high, blend=6 if toe != 2 else 5, flat=half, flat_axis=side)
    if toe in (3, 4):
        # One sole runs under the whole toe. The pads in it lie below the joints, no two alike, with shallow creases between.
        reach = np.linalg.norm(np.diff(places, axis=0), axis=1)
        level = np.array([[j[0], j[1], 0.42 * j[2]] for j in joints])
        f.tube(level[1:] + (0, 0, 1.2), 0.30 * joints[1:, 2], blend=4, flat=0.84 * wide[1:], flat_axis=side)
        for i, (long, thick, shift) in enumerate(number("foot", f"pads_{toe}"), start=1):
            room = long * 0.5 * min(reach[i - 1], reach[i] if i < len(joints) - 1 else 0.62 * reach[i - 1])
            ahead = shift * (joints[i] - joints[i - 1]) / reach[i - 1] * (1, 1, 0)
            f.ellipsoid(
                level[i] + ahead,
                (max(room, 8.8), wide[i] * thick, 0.42 * joints[i][2] + 1.6),
                blend=5,
                yaw=np.rad2deg(turn),
            )
    elif toe == 2:
        # The pad that the claw's joint rests on, below the first bone, and skin in the fold of the raised toe.
        f.ellipsoid(joints[1] + (1.0, 0, -4.5), (10.5, 7.8, 7.5), blend=6, pitch=-10)
        f.ellipsoid(0.5 * (joints[0] + joints[2]) + (4.0, 0, 6.5), (7.5, 5.0, 8.5), blend=7, pitch=40)
        # Folded back, the toe rests against the foot. Soft skin fills the gap, and a groove around it shows where they meet.
        back = joints[2] - (12.6, -1.9, -3.5)
        f.tube([back - (9.8, -1.2, 18.5), back - (6.3, -0.7, 11.5), back - (1.8, -0.2, 5.5), back], [4.4, 4.4, 4.2, 3.4], blend=8,
               flat=[8.4, 8.6, 8.2, 6.6], flat_axis=side)  # fmt: skip
        # A small web joins its root to the third toe.
        f.tube([joints[0] + (7.0, 3.6, -8.0), joints[1] + (-2.5, 5.6, -5.5)], [5.0, 3.6], blend=5)
    else:
        f.ellipsoid(joints[1] + (0.5, 0.4, -3.0), (6.4, 5.2, 5.0), blend=5, pitch=-50)
    if toe == 3:
        # The round pad under the roots of the toes carries most of the weight.
        root = np.mean([TOES[k][0] for k in (2, 3, 4)], axis=0)
        f.ellipsoid((root[0] + 2.0, root[1] + 3.0, 7.0), (13.5, 16.0, 9.0), blend=8)
        f.ellipsoid((TOES[4][0][0] + 2, TOES[4][0][1], 9.0), (11.5, 8.6, 10.5), blend=6)
    cuff(f, name)
