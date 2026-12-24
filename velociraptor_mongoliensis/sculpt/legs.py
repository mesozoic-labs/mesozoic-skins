"""Thighs, shanks and feet."""

from functools import cache

import numpy as np

from adult import FOOT, PELVIS, SHANK, SPEC, THIGH, TOES, along, number
from body import rounded
from claws import cuff
from sculptkit.field import Field


def add(f):
    """Everything below the knee. The thighs are part of the body: see animal.trunk()."""
    shank_and_ankle(f)
    for toe in TOES:
        flesh(f, toe)
    fold(f)
    cleft(f)


def shank_and_ankle(f):
    shank(f)
    ankle(f)
    metatarsus(f)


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
    # Taken here as one broad sheet, a choice: the muscles that bend the knee, from the rear end of the hip blade and
    # from the ischium to the back of the shin. Over them the thigh flows into the side of the hips.
    upper = [(-60, 38, 478), (-30, 56, 462), (4, 68, 416), (45, 69, 358), (82, 58, 308)]
    middle = [(-78, 42, 438), (-46, 58, 419), (-8, 65, 387), (36, 64, 342), (80, 56, 302)]
    lower = [(-96, 35, 395), (-63, 45, 382), (-22, 50, 362), (28, 55, 330), (78, 54, 296)]
    thick = [[12, 18, 19, 14, 9], [13, 20, 19, 14, 9], [13, 20, 19, 14, 9]]
    f.sheet(np.array([upper, middle, lower], float), thick, blend=14)
    # Over the hip joint, from the rim of the ilium down the outside: here the thigh stands out farthest from the hips.
    f.tube([PELVIS([22, 31, 27]), THIGH(0.07, 5, 37), THIGH(0.22, 1, 35), THIGH(0.46, 0, 26)],
           [18, 42, 44, 34], blend=17, flat=[8, 21.5, 18.5, 11], flat_axis=THIGH.out)  # fmt: skip


def shank(f):
    table = number("flesh", "shank").T
    # One more section just above the ankle is squarer than the others, over the two knobs at the end of the bone.
    t = np.sort(np.append(table[0], 0.955))
    front, back, half, out = (np.interp(t, table[0], c) for c in table[1:])
    # The last section is drawn in, so that the ankle's own shape shows and not the end of a tube. Above, the muscles
    # below fill the sections up to their full size.
    front, back, half = (
        np.interp(t, [0, 0.45, 0.6, 0.955, 1], [first, 0.95, 1, last, 0.80]) * c
        for c, first, last in ((front, 0.98, 1.05), (back, 0.93, 0.96), (half, 0.94, 1.0))
    )
    size = np.column_stack([half, front, -back, np.interp(t, [0.8, 0.955, 1], [2.0, 2.8, 2.3])])
    f.sweep(*rounded(SHANK(t, 0, out), size, end=14), blend=12, sideways=SHANK.out)
    # The two heads of the calf and the long muscle on the shin.
    f.tube([SHANK(0.03, -16, 11), SHANK(0.20, -23, 12), SHANK(0.46, -13, 8)], [12, 14, 6], blend=12)
    f.tube([SHANK(0.03, -16, -8), SHANK(0.18, -23, -9), SHANK(0.42, -13, 0)], [12, 13.5, 6], blend=12)
    f.tube([SHANK(0.03, 12, 5), SHANK(0.22, 9, 10), SHANK(0.56, 4, 11)], [11, 11.5, 6], blend=10)


def ankle(f):
    # The roller of the shin with its two knobs, and the heel tendon that runs over it to the back of the foot.
    middle = SHANK(1.0)
    f.tube([SHANK(1.0, 1.0, -9.8), SHANK(1.0, 1.0, 9.6)], [11.2, 11.2], blend=5)
    for out in (13.4, -13.4):
        f.ellipsoid(SHANK(0.985, -0.5, out), (7.4, 6.2, 9.0), blend=4)
    # A soft cushion rounds out the back of the heel, where shin and foot meet at an angle.
    f.ellipsoid(middle - 2.0 * FOOT.front + (0, 0, 1.0), (12.4, 18.6, 13.5), blend=6)
    f.tube([SHANK(0.52, -18.5), SHANK(0.74, -10.2), SHANK(0.93, -8.8), middle - 10.4 * FOOT.front, FOOT(0.16, -9.4),
            FOOT(0.40, -9.0)], [5.8, 4.4, 4.2, 4.3, 4.3, 4.0], blend=6, flat=[6, 5.2, 5.8, 7.0, 6.6, 5.8],
           flat_axis=SHANK.out)  # fmt: skip


def metatarsus(f):
    t, front, back, half, out = number("flesh", "metatarsus").T
    # A little slimmer than asked for, because the tendons add to it.
    front, back, half = (
        np.where(t < 0.05, 0.84, share) * c for c, share in ((front, 0.90), (back, 0.92), (half, 0.96))
    )
    size = np.column_stack([half, front, -back, np.full(len(t), 2.3)])
    f.sweep(*rounded(FOOT(t, 0, out), size, start=14, end=9), blend=7, sideways=FOOT.out)
    # The first metatarsal is a splint on the inner side that carries the small first toe.
    base = TOES[1][0]
    f.tube(
        [base - 36 * FOOT.axis + 13 * FOOT.out, base - 16 * FOOT.axis + 6.5 * FOOT.out, base], [3.0, 4.4, 4.8], blend=9
    )
    # The tendons that lift the toes, on the front of the foot, and the shallow furrows between the three bones.
    f.tube([FOOT(0.10, 8.0, 1), FOOT(0.55, 6.6, 0), FOOT(0.98, 8.6, 0)], [3.0, 2.7, 3.0], blend=5)
    for out in (-7.6, 7.8):
        line = FOOT(np.linspace(0.16, 0.90, 7), 20, np.linspace(0.75, 1.15, 7) * out)
        f.crease(f.trace(line, FOOT.front, reach=40), 2.6, np.array([0.1, 0.7, 1.0, 1.0, 1.0, 0.8, 0.2]))


def fold(f):
    """The fold of skin where the first two bones of the raised second toe meet. All flesh has to be there already."""
    base, middle, end = TOES[2][:3]
    half = along(middle, base) + along(middle, end)
    line = middle + np.linspace(6, 25, 9)[:, None] * half / np.linalg.norm(half)
    deep = 2.5 * np.array([0.1, 0.5, 0.8, 1, 1, 1, 1, 0.9, 0.8])
    for side in (1, -1):
        f.crease(f.trace(line, (0, side, 0), reach=20), 2.0, deep, sharp=0.5)


def cleft(f):
    """A narrow cut from the front between the second and the third toe."""
    x, z, y = between()
    line = np.stack(np.broadcast_arrays(x[:, None], y, z), -1)
    f.sheet(line, number("foot", "cleft"), blend=1.0, cut=True, smooth=False)


@cache
def between():
    """Halfway between the flesh of the second and of the third toe: x, z, and y for each pair of them."""
    x, z = np.arange(58.0, 95.0, 4.0), np.arange(9.0, 28.0, 3.0)
    second, third = Field(grain=1.0), Field(grain=1.0)
    flesh(second, 2), flesh(third, 3)
    y = np.linspace(14, 48, 341)
    p = np.stack(np.meshgrid(x, z, y, indexing="ij"), -1)[..., [0, 2, 1]]
    nearer = (second(p.reshape(-1, 3)) - third(p.reshape(-1, 3))).reshape(p.shape[:3]) < 0
    turns = nearer[..., :-1] & ~nearer[..., 1:]
    middle = np.where(turns.any(2), y[np.argmax(turns, 2)], np.nan)
    for row in middle.T:  # Where only one of them is near, the cut runs on from the places before.
        known = np.isfinite(row)
        row[~known] = np.interp(x[~known], x[known], row[known]) if known.any() else 30.0
    return x, z, middle


def flesh(f, toe):
    """One toe: skin over its bones, thicker at the joints, and pads below them that the ground presses flat."""
    places, name = TOES[toe], {1: "toe_1", 2: "sickle", 3: "toe_3", 4: "toe_4"}[toe]
    joints = places[:-1]
    deep = np.array(SPEC["foot"]["bone_depth"]["value"][toe - 1], float) / 2
    wide = np.array(SPEC["foot"]["flesh_width"]["value"][toe - 1], float) / 2
    turn = np.deg2rad(number("foot", "yaws")[toe - 1])
    side = np.array([-np.sin(turn), np.cos(turn), 0.0])
    # Each bone is slimmer between its ends.
    # The small first toe has less flesh on its bones than the others.
    lean = 1.0 if toe == 1 else 0.0
    path, high, half = [joints[0]], [deep[0] + 1.7 - lean], [wide[0]]
    for i in range(len(joints) - 1):
        path += [0.5 * (joints[i] + joints[i + 1]), joints[i + 1]]
        high += [0.5 * (deep[i] + deep[i + 1]) * 0.90 + 1.4 - 0.5 * lean, deep[i + 1] + 1.6 - lean]
        half += [0.5 * (wide[i] + wide[i + 1]) * (0.91 if toe == 2 else 0.98), wide[i + 1]]
    if toe in (3, 4):
        half = np.array(half) * np.interp(np.arange(len(half)), [0, len(half) - 2, len(half) - 1], [0.95, 0.86, 0.74])
        high[-1] -= 0.9  # Thin skin lies over the root of the claw.
    if toe == 2:
        # The bone that is folded back keeps to itself. A narrow cleft parts it from the foot.
        f.tube(path[:3], high[:3], blend=5, flat=half[:3], flat_axis=side)
        ahead = np.cross(side, along(path[2], path[4]))
        away = np.array([0, 1.4, 2.4])[:, None] * ahead * np.sign(ahead[0])
        f.tube(path[2:] + away, [high[2], high[3] - 0.6, high[4] - 1.2], blend=1.5, flat=half[2:], flat_axis=side)
    else:
        f.tube(path, high, blend=6, flat=half, flat_axis=side)
    if toe in (3, 4):
        # One sole runs under the whole toe. Its pads lie below the joints, no two alike, with shallow creases between.
        reach = np.linalg.norm(np.diff(places, axis=0), axis=1)
        level = np.array([[j[0], j[1], 0.42 * j[2]] for j in joints])
        slim = np.interp(np.arange(1, len(joints)), [len(joints) - 2, len(joints) - 1], [0.86, 0.76])
        # It begins under the first bone.
        sole = np.vstack([0.45 * level[0] + 0.55 * level[1], level[1:] + (0, 0, 1.2)])
        thick, half = 0.30 * joints[1:, 2], 0.90 * slim * wide[1:]
        f.tube(sole, np.append(0.8 * thick[0], thick), blend=4, flat=np.append(half[0], half), flat_axis=side)
        for i, (long, thick, shift) in enumerate(number("foot", f"pads_{toe}"), start=1):
            room = long * 0.5 * min(reach[i - 1], reach[i] if i < len(joints) - 1 else 0.62 * reach[i - 1])
            ahead = shift * (joints[i] - joints[i - 1]) / reach[i - 1] * (1, 1, 0)
            f.ellipsoid(
                level[i] + ahead,
                (max(room, 8.8), wide[i] * thick * slim[i - 1], 0.42 * joints[i][2] + 2.2),
                blend=5,
                yaw=np.rad2deg(turn),
            )
    elif toe == 2:
        # The pad that the claw's joint rests on when the toe is down, below the end of the first bone.
        f.ellipsoid(joints[1] + (1.0, 0, -4.5), (10.5, 7.8, 7.5), blend=6, pitch=-10)
        # A small web joins its root to the third toe.
        f.tube([joints[0] + (7.0, 3.6, -8.0), joints[1] + (-2.5, 5.6, -5.5)], [5.0, 3.6], blend=5)
    else:
        f.ellipsoid(joints[1] + (0.3, 0.4, -2.0), (5.6, 4.6, 4.4), blend=4, pitch=-50)
    if toe == 3:
        # The round pad under the roots of the toes carries most of the weight.
        root = np.mean([TOES[k][0] for k in (2, 3, 4)], axis=0)
        f.ellipsoid((root[0] + 2.0, root[1] + 3.0, 7.0), (13.5, 16.0, 9.0), blend=8)
        f.ellipsoid((TOES[4][0][0] + 2, TOES[4][0][1], 9.0), (11.5, 8.6, 10.5), blend=6)
        # Skin rounds out the corner between this pad and the root of the raised toe.
        f.ellipsoid(TOES[2][0] + (1.5, 4.0, -17.0), (13, 9.6, 11), blend=7)
    cuff(f, name, *{1: (1.1, 2.5), 2: (1.5, 5)}.get(toe, (0.8, 2.0)))
