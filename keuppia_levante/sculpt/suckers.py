"""The suckers: two rows on every arm, each of them a cup on a short stalk. This file knows where they stand and how
they are shaped, and sets them on the finished skin."""

from types import SimpleNamespace

import numpy as np
from scipy.spatial import cKDTree

import adult
import lathe
import skeleton
from sculptkit import cups

#: How much single suckers differ from the even curve of the evidence, in shares of their diameter: in size, along the
#: arm and across it. Enough that no two pairs are alike, and less than the room between them.
LOOSE = 0.03, 0.035, 0.025
#: How far each of them leans by itself, toward the mouth and across the arm, and how oval it is.
ALIVE = 0.07, 0.05, 0.035
#: Neighbors lean alike, because the skin of an arm pulls at them together: so far they swing in a slow drift along the
#: arm, on top of that, and over how many suckers it changes.
DRIFT, SLOW = np.array([0.17, 0.10, 0.0]), 3.0
#: Neighbors keep this much room between their rims, in diameters. The first two of each arm, up to so many mm from the
#: mouth, stand one behind the other and need more, because the arm bends inward there when the animal closes its crown.
#: Up to where suckers stand close to those of the next arm too.
APART, FIRST, CROWDED = (0.07, 0.17), 15, 32
#: The rows of points of a sucker, from the floor of its pit through the hole and over the dish, round the bead of the
#: lip (its inner side, its top, its widest place, its lower side) and down to the waist of the stalk. The others follow
#: the skin: the round corner with which the stalk runs into it (where it begins, two places in it, where it ends) and a
#: rim that lies on the skin and ends just below it.
ROWS = (
    "floor", "pit", "hole", "dish", "bead", "lip", "rim", "under", "neck", "waist",
    "stalk", "bend", "fillet", "edge", "foot",
)  # fmt: skip
#: From which diameter in mm on a sucker has which of these rows, and how many corners each has. What one sees is the
#: outline of the lip. The first fifteen of each row get more than half of all triangles.
FINE = (
    (3.5, (1, 12, 12, 18, 36, 36, 36, 18, 18, 18, 18, 18, 18, 18, 18)),
    (2.45, (1, 8, 8, 16, 0, 32, 32, 16, 16, 16, 16, 0, 16, 16, 16)),
    (2.0, (1, 0, 8, 0, 0, 22, 22, 11, 0, 11, 0, 0, 11, 11, 11)),
    (1.5, (1, 0, 6, 0, 0, 14, 14, 0, 0, 12, 0, 0, 12, 0, 12)),
    (1.15, (1, 0, 5, 0, 0, 12, 12, 0, 0, 10, 0, 0, 0, 0, 10)),
    (0.7, (1, 0, 4, 0, 0, 8, 8, 0, 0, 0, 0, 0, 0, 0, 8)),
    (0.0, (1, 0, 3, 0, 0, 6, 6, 0, 0, 0, 0, 0, 0, 0, 6)),
)
#: How far the round corner reaches up the stalk and out over the skin where there is room, and between close neighbors,
#: and how much farther the rim of the foot goes, in diameters.
CORNER, FLAT = (0.16, 0.02), 0.045
#: That rim begins at least so many mm above the skin and ends so many mm below it.
OVER, SUNK = 0.014, 0.025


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
    """Half the section of a sucker as far as its waist: the radius and the height above the skin beside it for each of
    the first ROWS, in mm."""
    high, small, from_ = adult.value("suckers", "stand")
    high = np.interp(size, (0.8 * from_, 1.2 * from_), (small, high))
    dish, hole, rim = (0.5 * adult.value("suckers", name) for name in ("dish", "hole", "rim"))
    waist, down = adult.value("suckers", "waist")
    shape = np.array([
        (0, high - 0.5), (0.95 * hole, high - 0.34), (1.05 * hole, high - 0.3), (0.29, high - 0.16),
        (dish + 0.1 * rim, high - 0.018), (dish + 1.1 * rim, high), (0.5, high - 0.045),
        (0.5 - 0.95 * rim, high - 0.108), (0.45, high - 0.18), (0.5 * waist, high - down - 0.03),
    ])  # fmt: skip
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


def _borders(spots, sizes, part):
    """Which suckers have another one close by on the same arm, the way to it, and how far they may reach that way:
    their feet end between the two."""
    i, j = cKDTree(spots).query_pairs(1.3 * sizes.max(), output_type="ndarray").T
    i, j = np.append(i, j), np.append(j, i)
    way = spots[j] - spots[i]
    apart = np.linalg.norm(way, axis=1)
    near = (part[i] == part[j]) & (apart < 0.75 * (sizes[i] + sizes[j]))
    share = sizes[i] / (sizes[i] + sizes[j])
    return i[near], (way / apart[:, None])[near], (share * apart)[near]


def _ways(profile):
    """The way the outside of a turned body faces at each point of half its section, as shares outward and up."""
    step = np.diff(profile, axis=0)
    turned = np.column_stack([-step[:, 1], step[:, 0]])
    ways = np.vstack([(0, 1), turned[:-1] + turned[1:], turned[-1]])
    return ways / np.linalg.norm(ways, axis=1, keepdims=True)


def _smooth(base, p):
    """The way the skin faces near some places on it, evenly from one of its triangles to the next."""
    far, near = cKDTree(base.v).query(p, k=5)
    out = (base.normal[near] / np.maximum(far, 1e-4)[..., None]).sum(-2)
    return out / np.linalg.norm(out, axis=-1, keepdims=True)


class Feet:
    """How the stalks of some suckers, all with corners in the same directions, run into the skin."""

    def __init__(self, base, cups_, turn, sizes):
        self.base, self.cups, self.turn, self.size = base, cups_, turn, sizes[:, None]
        self.ring = np.column_stack([np.cos(turn), np.sin(turn)])
        self.out = np.array([self.ring @ np.array([cup.along, np.cross(cup.face, cup.along)]) for cup in cups_])
        self.wide = np.array([cup.profile[-1, 0] for cup in cups_])[:, None]

    def wall(self, high):
        """The places at some height on the walls of the stalks, which go straight on below as if there were no skin.
        high has one number for each sucker and direction, and maybe several of them."""
        ring = np.broadcast_to(self.ring, (*high.shape, 2)) * self.wide.reshape(-1, *[1] * high.ndim)
        p = np.concatenate([ring, high[..., None]], -1).reshape(len(high), -1, 3)
        return np.array([cup.set_down(own) for cup, own in zip(self.cups, p)]).reshape(*high.shape, 3)

    def gap(self, p):
        high, way = self.base.gap(p.reshape(-1, 3), k=24)
        return high.reshape(p.shape[:-1]), way.reshape(p.shape)

    def meets(self):
        """At which height every wall goes through the skin: down to the first place below it, then ever closer."""
        ladder = np.linspace(0.3, -0.8, 16)[:, None] * self.size[..., None] * np.ones(len(self.turn))
        high, _ = self.gap(self.wall(ladder))
        if (high[:, 0] < 0).any() or not (high < 0).any(1).all():
            raise RuntimeError("The stalk of a sucker misses its arm")
        first = (high < 0).argmax(1)[:, None]
        above, over = (np.take_along_axis(x, first - 1, 1)[:, 0] for x in (ladder, high))
        below, under = (np.take_along_axis(x, first, 1)[:, 0] for x in (ladder, high))
        for _ in range(3):
            at = above + (below - above) * over / (over - under)
            off, _ = self.gap(self.wall(at))
            above, over = np.where(off > 0, (at, off), (above, over))
            below, under = np.where(off > 0, (below, under), (at, np.minimum(off, -1e-9)))
        return at

    def room(self, most, borders, soft=8):
        """How far the round corner reaches in every direction: most diameters, or what the neighbors leave of that."""
        far = np.repeat((self.wide + most * self.size) ** -soft, len(self.turn), 1)
        for i, toward, limit in zip(*borders):
            far[i] += (np.maximum(self.out[i] @ toward, 0) / (limit - FLAT * self.size[i])) ** soft
        return np.maximum(far ** (-1 / soft) - self.wide, CORNER[1] * self.size)

    def laid(self, p, high):
        """Places near the skin, moved to so many mm above it."""
        for _ in range(3):
            off, way = self.gap(p)
            p = p - (off - high)[..., None] * way
        return p

    def clear(self, above, low, up):
        """The lower one of two rows, lifted until the skin comes through nowhere between them. The edges from corner to
        corner would cut into the round arm, and the light would show where."""
        for _ in range(6):
            next_, beside = np.roll(above, -1, 1), np.roll(low, -1, 1)
            off, _ = self.gap(np.stack([low + beside, above + low, above + beside, next_ + low]) / 2)
            lack = np.maximum(OVER - off, 0).max(0)
            low = low + np.maximum(lack, np.roll(lack, 1, 1))[..., None] * up
        return low

    def rows(self, most, borders, between):
        """The last ROWS from the stalk on, with the way each of their points faces. The round corner is a curve that
        touches the wall and the skin, and between says where on it its middle rows lie."""
        at, room = self.meets(), self.room(most, borders)
        corner, stalk = self.wall(at), self.wall(at + np.minimum(room, 0.2 * self.size))
        up, room = _smooth(self.base, corner), room[..., None]
        level = self.out - (self.out * up).sum(-1, keepdims=True) * up
        level /= np.maximum(np.linalg.norm(level, axis=-1, keepdims=True), 1e-9)
        edge = self.laid(corner + room * level, OVER)
        foot = self.laid(corner + (room + FLAT * self.size[..., None]) * level, -SUNK)
        side, rows, ways = np.cross(self.out, up), [stalk], [np.cross(np.cross(self.out, up), corner - stalk)]
        for t in between:
            row = (1 - t) ** 2 * stalk + 2 * t * (1 - t) * corner + t**2 * edge
            rows.append(self.clear(rows[-1], row, up))
            ways.append(np.cross(side, (1 - t) * (corner - stalk) + t * (edge - corner)))
        ways = [way / np.linalg.norm(way, axis=-1, keepdims=True) for way in ways]
        flat, end = _smooth(self.base, edge), _smooth(self.base, foot)
        return [*rows, self.clear(rows[-1], edge, flat), foot], [*ways, flat, end]


def _kind(base, counts, cups_, sizes, borders):
    """All suckers with the same rows of points: vertices, the way each of them faces, triangles, and for each vertex
    its row in ROWS and its direction from the middle. The first axis of the first two counts the suckers."""
    shown, waist = np.flatnonzero(counts), ROWS.index("waist")
    shifts = [0.0]
    for before, i in zip(shown[:-1], shown[1:]):
        # Rows of equal fineness lie like bricks. Only on the stalk they stand below each other.
        shifts.append(0.5 - shifts[-1] if counts[i] == counts[before] and i < waist else 0.0)
    turn = [lathe.turns(counts[i], shift) for i, shift in zip(shown, shifts)]
    f = lathe.triangles([(counts[i], shift) for i, shift in zip(shown, shifts)])
    row, around = np.repeat(shown, [counts[i] for i in shown]), np.concatenate(turn)
    v, light = np.zeros((2, len(cups_), len(row), 3))
    cup_rows = shown[shown <= waist]
    some = row <= waist
    ring = np.column_stack([np.cos(around), np.sin(around)])[some]
    for i, cup in enumerate(cups_):
        # The wall below the waist also decides how the last row above it faces.
        line = np.vstack([cup.profile[np.union1d(cup_rows, waist)], cup.profile[-1] - (0, 0.1 * sizes[i])])
        way = np.zeros((waist + 1, 2))
        way[cup_rows] = _ways(line)[: len(cup_rows)]
        p, n = (np.column_stack([x[row[some], :1] * ring, x[row[some], 1]]) for x in (cup.profile, way))
        v[i, some] = cup.set_down(p)
        light[i, some] = cup.set_down(p + 1e-3 * n) - v[i, some]
    middle = [ROWS.index(name) for name in ("bend", "fillet") if ROWS.index(name) in shown]
    between = np.arange(1, len(middle) + 1) / (len(middle) + 1)
    feet = Feet(base, cups_, turn[-1], sizes)
    found = feet.rows(CORNER[0] if waist in shown else CORNER[1], borders, between)
    names = [waist + 1, *middle, ROWS.index("edge"), ROWS.index("foot")]
    for i, place, way in zip(names, *found):
        if i in shown:
            v[:, row == i], light[:, row == i] = place, way
    if names[-2] not in shown:
        # The small ones have no such rim and simply end on the skin.
        last = row == names[-1]
        v[:, last] = feet.clear(v[:, row == shown[-2]], feet.laid(v[:, last], OVER), light[:, last])
    return v, light / np.linalg.norm(light, axis=-1, keepdims=True), f, row, around


def _drift(rng, count):
    """Three slow drifts from sucker to sucker, about as strong as numbers between -1 and 1."""
    near = np.exp(-0.5 * (np.arange(-9, 10) / SLOW) ** 2)
    raw = rng.uniform(-1, 1, (count + 18, 3))
    return np.column_stack([np.convolve(one, near / np.linalg.norm(near), "valid") for one in raw.T])


def standing(skin):
    """All suckers on the finished skin: vertices v and triangles f, and for each vertex the way n the light should see
    it, the number of its arm (part) and of its sucker on it, counted from the mouth (number), its row in ROWS and its
    direction from the middle of its sucker (turn). In their last row the light sees the skin on which they stand, so
    that no edge shows there."""
    base, rng = ground(skin), np.random.default_rng(11)
    arms_ = []
    for name, arm in skeleton.arms().items():
        own, row = [], rows(name)
        spots, drift = cups.places(base, arm, row.s, 0.3, row.stalk), _drift(rng, len(row.s)) * DRIFT
        for i, (spot, face, along) in enumerate(zip(*spots)):
            size, loose = row.size[i], rng.uniform(-1, 1, 3) * ALIVE + drift[i]
            fall = _falls(base, spot, face, along, size)
            shape = section(size) * (1, rng.uniform(0.96, 1.05))
            # The floor of the hole stays above the skin in the middle.
            shape[:2, 1] = np.maximum(shape[:2, 1], fall + np.array([0.06, 0.1]) * size)
            spot = spot - fall * face
            aside = (row.rim[i] - row.stalk[i]) / shape[ROWS.index("lip"), 1]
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
    everyone, sizes = [cup for own, _ in arms_ for cup in own], np.concatenate([row.size for _, row in arms_])
    part = np.repeat(np.arange(8), [len(own) for own, _ in arms_])
    number, spots = np.concatenate([np.arange(len(own)) for own, _ in arms_]), np.array([cup.spot for cup in everyone])
    one, toward, limit = _borders(spots, sizes, part)
    kind = np.array([next(k for k, (least, _) in enumerate(FINE) if size >= least) for size in sizes])
    parts, count = [], 0
    for k, (_, counts) in enumerate(FINE):
        some = np.flatnonzero(kind == k)
        near = np.isin(one, some)
        borders = np.searchsorted(some, one[near]), toward[near], limit[near]
        v, light, f, row, around = _kind(base, counts, [everyone[i] for i in some], sizes[some], borders)
        many, corners = v.shape[:2]
        f = (f + count + corners * np.arange(many)[:, None, None]).reshape(-1, 3)
        parts.append((
            v.reshape(-1, 3), light.reshape(-1, 3), f, np.repeat(part[some], corners), np.repeat(number[some], corners),
            np.tile(row, many), np.tile(around, many),
        ))  # fmt: skip
        count += many * corners
    return SimpleNamespace(
        **dict(zip(("v", "n", "f", "part", "number", "row", "turn"), map(np.concatenate, zip(*parts))))
    )
