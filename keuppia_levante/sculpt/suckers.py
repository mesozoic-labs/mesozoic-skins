"""The suckers: two rows on every arm, each of them a cup on a short stalk. This file knows where they stand and how
they are shaped, and sets them on the finished skin."""

from types import SimpleNamespace

import numpy as np
from scipy.spatial import cKDTree

import adult
import skeleton
from sculptkit import cups

#: How much single suckers differ from the even curve of the evidence, in shares of their diameter: in size, along the
#: arm and across it. Enough that no two pairs are alike, and less than the room between them.
LOOSE = 0.03, 0.035, 0.025
#: How far each of them leans by itself, toward the mouth and across the arm, and how oval it is.
ALIVE = 0.07, 0.05, 0.035
#: Neighbors keep this much room between their rims, in diameters. The first two of each arm, up to so many mm from the
#: mouth, stand one behind the other and need more, because the arm bends inward there when the animal closes its crown.
#: Up to where suckers stand close to those of the next arm too.
APART, FIRST, CROWDED = (0.07, 0.17), 15, 32
#: How far the collar goes into the skin, in mm and in diameters, and how much of the slope of the skin below it each
#: row of the section follows.
SUNK, FOLLOW = (0.02, 0.03), {6: 0.1, 7: 0.35, 8: 0.85}
#: It goes in at so many degrees at least. Flatter, on the round sides of the arm, its edge would be a ragged line.
STEEP = 42
#: From which diameter in mm on a sucker has so many sides and which rows of its section.
FINE = (
    (3.5, 24, (0, 1, 2, 3, 4, 5, 6, 7, 8, 9)),
    (2.0, 14, (0, 1, 2, 3, 4, 5, 7, 8, 9)),
    (1.15, 10, (0, 1, 3, 4, 7, 9)),
    (0.0, 8, (1, 3, 4, 9)),
)


def rows(name):
    """All suckers of one arm in the order of their distance from the mouth: s, size, how far the stalk and the rim lie
    beside the middle of the arm toward its side, the row (1 toward the back of the animal, 2 toward its belly) and the
    number in the row."""
    table = adult.value("suckers", "places")
    row, s, size, stalk, rim = table[np.argsort(table[:, 1], kind="stable")].T
    scale, rng = skeleton.arms()[name].length / skeleton.USUAL, np.random.default_rng(40 + skeleton.ARMS.index(name))
    loose = rng.uniform(-1, 1, (3, len(s))) * np.array(LOOSE)[:, None]
    size, s = size * scale * (1 + loose[0]), scale * (s + loose[1] * size)
    # The evidence counts from the middle of the arm toward the back of the animal.
    way = -skeleton.belly(name)
    number = np.zeros(len(s), int)
    for k in (1, 2):
        number[row == k] = np.arange((row == k).sum())
    aside = loose[2] * size
    return SimpleNamespace(
        s=s, size=size, stalk=way * scale * stalk + aside, rim=way * scale * rim + aside, row=row.astype(int),
        number=number,
    )  # fmt: skip


def section(size):
    """Half the section of a sucker: ten rows of radius and height above the skin beside it in mm. They go from the
    floor of its hole over the dish and the round lip (row 3 its top, row 4 its widest place) down the soft waist to the
    collar in the skin of the arm, which runs up onto the stalk."""
    high, small, from_ = adult.value("suckers", "stand")
    high = np.interp(size, (0.8 * from_, 1.2 * from_), (small, high))
    dish, hole, rim = (adult.value("suckers", name) for name in ("dish", "hole", "rim"))
    waist, down = adult.value("suckers", "waist")
    half = 0.5
    # The smallest ones have too few rows for a skirt.
    skirt = np.interp(size, (1.0, 2.0), (0.47, 0.62))
    shape = np.array([
        (0.8 * hole * half, high - 0.52), (hole * half, high - 0.30), (0.31, high - 0.13),
        (dish * half + 0.3 * rim, high), (half, high - 0.045), (half - 0.5 * rim, high - 0.11),
        (0.5 * (waist * half + 0.47), high - 0.22),
        (waist * half, high - down - 0.04), (0.455, 0.13), (skirt, -0.03),
    ])  # fmt: skip
    # On the tallest stalks the hole does not go down to the skin.
    shape[0, 1] = max(shape[0, 1], 0.08)
    return shape * size


def ground(skin):
    """The skin on which suckers may stand: the sides of the arms and of the head that look to the mouth."""
    return cups.Skin(skin.v, skin.f, skin.inside, 7, 0.04)


def _falls(base, spot, face, along, size):
    """How much lower than under its middle the skin lies round a sucker. Arms are round, and what shows is the height
    beside it."""
    turn = np.linspace(0, 2 * np.pi, 16, endpoint=False)
    ring = np.cos(turn)[:, None] * along + np.sin(turn)[:, None] * np.cross(face, along)
    return max(base.gap(spot + 0.55 * size * ring, k=24)[0].mean(), 0)


def _divided(v, which, rows_, spots, sizes, part):
    """Where two suckers stand so close that their feet would overlap, each foot ends half way between them. This
    changes v."""
    for i, j in cKDTree(spots).query_pairs(1.3 * sizes.max()):
        way = spots[j] - spots[i]
        apart = np.linalg.norm(way)
        if part[i] != part[j] or apart > 0.62 * (sizes[i] + sizes[j]):
            continue
        for one, toward in ((i, way / apart), (j, -way / apart)):
            some = np.flatnonzero((which == one) & (rows_ >= 8))
            limit = apart * sizes[one] / (sizes[i] + sizes[j])
            beyond = np.maximum((v[some] - spots[one]) @ toward - limit, 0)
            v[some] -= beyond[:, None] * toward


def _steep(base, v, collar, size):
    """End the collars in the skin: each vertex of their last ring goes just below it, and not further out from the
    vertex above it than STEEP allows. This changes v."""
    first = np.flatnonzero(np.diff(collar, prepend=-9) != 1)
    sides = np.diff(np.append(first, len(collar)))
    above = v[collar - np.repeat(sides, sides)]
    high, _ = base.gap(above, k=24)
    deep = SUNK[0] + SUNK[1] * size
    for turn in range(6):
        gap, up = base.gap(v[collar], k=24)
        out = v[collar] - (gap + deep)[:, None] * up - above
        if turn < 4:
            level = out - (out * up).sum(1)[:, None] * up
            length = np.maximum(np.linalg.norm(level, axis=1), 1e-9)
            longest = (high + deep) / np.tan(np.deg2rad(STEEP))
            out -= np.maximum(1 - longest / length, 0)[:, None] * level
        v[collar] = above + out


def standing(skin):
    """All suckers on the finished skin: their vertices and triangles, and for each vertex the number of its arm, the
    number of its sucker on it, counted from the mouth, and its row in section()."""
    base, rng = ground(skin), np.random.default_rng(11)
    arms_ = []
    for name, arm in skeleton.arms().items():
        own, row = [], rows(name)
        spots = cups.places(base, arm, row.s, 0.3, row.stalk)
        for i, (spot, face, along) in enumerate(zip(*spots)):
            size, loose = row.size[i], rng.uniform(-1, 1, 3) * ALIVE
            fall = _falls(base, spot, face, along, size)
            shape = section(size) * (1, rng.uniform(0.96, 1.05))
            # The floor of the hole stays above the skin in the middle.
            shape[:2, 1] = np.maximum(shape[:2, 1], fall + np.array([0.06, 0.1]) * size)
            spot = spot - fall * face
            aside = (row.rim[i] - row.stalk[i]) / shape[3, 1]
            own.append(
                cups.Cup(
                    shape, spot, face, along, np.array([loose[0], aside + loose[1]]), loose[2], rng.uniform(0, np.pi)
                )
            )
        room = np.where(row.s < FIRST, *APART[::-1]) * row.size
        cups.make_room(own, np.column_stack([-row.s, row.stalk]), room, ahead=4)
        arms_.append((own, row))
    for k, (own, row) in enumerate(arms_):
        # The side of an arm looks to the next one, which so lies "across" for both.
        other, beyond = arms_[(k + 1) % 8]
        for i in np.flatnonzero((row.s < CROWDED) & (row.stalk > 0)):
            for j in np.flatnonzero((beyond.s < CROWDED) & (beyond.stalk < 0)):
                cups.make_room(
                    [own[i], other[j]], np.array([(0, 0), (0, 1)]), 2 * APART[0] * min(row.size[i], beyond.size[j])
                )
    everyone, around, labels, part, number = [], [], [], [], []
    for k, (own, row) in enumerate(arms_):
        for cup, size in zip(own, row.size):
            _, sides, kept = next(kind for kind in FINE if size >= kind[0])
            cup.profile = cup.profile[list(kept)]
            around.append(sides), labels.append(kept)
        everyone += own
        part += [k] * len(own)
        number += range(len(own))
    v, f, which, row = cups.meshed(everyone, around)
    rows_ = np.array([np.pad(kept, (0, 10 - len(kept))) for kept in labels])[which, row]
    sizes = np.array([size for _, row in arms_ for size in row.size])
    size = sizes[which]
    _divided(v, which, rows_, np.array([cup.spot for cup in everyone]), sizes, part)
    collar = np.flatnonzero(rows_ == 9)
    gap, _ = base.gap(v[collar], k=24)
    for i in np.unique(which):
        # The arm falls away on both sides of its middle: a tilt and a bend of the foot, without the bumps of the skin.
        own = collar[which[collar] == i]
        turn = np.linspace(0, 2 * np.pi, len(own), endpoint=False)
        wave = np.column_stack([np.ones(len(own)), *(form(k * turn) for k in (1, 2) for form in (np.cos, np.sin))])
        drop = wave @ (np.linalg.pinv(wave) @ gap[which[collar] == i])
        for row, share in FOLLOW.items():
            some = np.flatnonzero((which == i) & (rows_ == row))
            if len(some):
                v[some] -= share * drop[:, None] * everyone[i].face
        v[own] -= drop[:, None] * everyone[i].face
    _steep(base, v, collar, size[collar])
    return v, f, np.array(part)[which], np.array(number)[which], rows_
