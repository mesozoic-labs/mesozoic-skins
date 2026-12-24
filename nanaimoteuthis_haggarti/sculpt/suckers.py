"""Suckers and cirri: one row of suckers along each arm, and in every gap between them a pair of soft fingers.

Both are set down on the finished skin, so that they stand on it wherever the web pulls or the arm is squeezed. The cirri
hang like fingers in a slow current: neighbors bend alike, and none runs through another, through a sucker or the web. They
stay away from the web, so that it can move.
"""

from dataclasses import dataclass

import numpy as np
from scipy.interpolate import BSpline
from scipy.spatial import cKDTree

import adult
import skeleton
from crossing import edges, pierced
from sculptkit import surface

#: Half a section through each kind of sucker, from the floor of its pit over the round lip and down to the collar of skin at its
#: foot: radius and height above the skin, in sucker diameters. All have as many points, so that one kind can turn into the next.
SHAPES = {
    "short cylinder": [(0.1, 0.47), (0.3, 0.55), (0.385, 0.7), (0.445, 0.765), (0.5, 0.7), (0.49, 0.42), (0.38, 0.32), (0.225, 0.22), (0.3, 0.05), (0.44, -0.1)],
    "stalked dish": [(0.1, 0.655), (0.3, 0.71), (0.42, 0.825), (0.465, 0.875), (0.5, 0.84), (0.39, 0.7), (0.16, 0.59), (0.115, 0.3), (0.175, 0.06), (0.3, -0.1)],
    "barrel": [(0.09, 0.4), (0.24, 0.52), (0.3, 0.72), (0.345, 0.825), (0.4, 0.785), (0.4, 0.655), (0.475, 0.5), (0.5, 0.28), (0.48, 0.11), (0.56, -0.1)],
}  # fmt: skip
#: A barrel that has half closed its mouth.
SHUT = [
    (0.05, 0.66),
    (0.09, 0.76),
    (0.13, 0.87),
    (0.185, 0.92),
    (0.25, 0.89),
    (0.36, 0.72),
    (0.475, 0.5),
    (0.5, 0.28),
    (0.48, 0.11),
    (0.56, -0.1),
]
#: How many times round the mesh of a sucker is divided: those that everybody looks at, by their numbers, and all others for each
#: least size in mm.
CLOSE, AROUND = (8, 45, 16), ((45, 16), (36, 14), (28, 12), (20, 10), (0, 8))
#: The rims of two suckers keep this far from each other, in mm.
APART = 3.4
#: Pieces along a cirrus and round it, for each least length in mm. Short ones stand where hardly anybody looks.
PIECES = ((290, 14, 6), (100, 10, 5), (0, 7, 5))
#: Up to this share of its length an arm lies deep in the closed tube, and its cirri have fewer pieces.
HIDDEN, FEWER = 0.42, (11, 5)
#: From this one on, of the places between two suckers, the cirri hang more and more each in a way of its own.
LOOSE = 36
#: A cirrus is this much wider where it stands on the skin, and a little above it, as shares of its width at the root.
FOOT, NECK = 1.65, (0.3, 1.22)
#: Cirri keep this far from the skin and from each other, in mm. The shortest ones keep less.
ROOM = 5.0
#: When the arms move, the web moves against them. So a cirrus keeps the more room from it the farther it reaches out: this much
#: for every mm from its foot, on most of the arm and near the rim, and at most so many mm. Then hardly any comes out through the
#: web even when all eight arms turn as far as their joints allow. From a sucker they keep at most the last of these.
SWAY, FAR_OFF, BESIDE = (0.3, 0.65), 110.0, 45.0
#: A cirrus that ends up with less than this share of that room hangs anew.
ENOUGH = 0.5
#: Near its rim the web folds down right beside the arms, from here to there more and more, as shares of an arm. There the cirri
#: stand up from it: they reach aside by at most these shares of their length, before and behind.
RIM, ASIDE = (0.78, 0.86), (0.62, 0.32)
#: They are pushed apart at most this often.
PUSHES = 60
#: How much a cirrus without room gives way each time it hangs anew, and how short it may get, as a share of those beside it.
GIVE, SHORT = 0.15, 0.82
#: A foot stands in the skin. Beyond this share of its length a cirrus must be free.
FREE = 0.06
#: The side of an arm with the suckers is nowhere this much deeper than right beside them, in mm.
OFF = 30.0


class Skin:
    """The inner side of arms and web, for setting things down on it. The outer side of the thin web would only confuse."""

    def __init__(self, v, f, inside):
        self.v, self.normal = v, surface.normals(v, f)
        self.f = f = f[inside[f].sum(1) > 1]
        self.corners, self.middles = v[f], cKDTree(v[f].mean(1))
        self.reach = np.linalg.norm(self.corners - self.corners.mean(1, keepdims=True), axis=2).max()

    def first(self, p, way, tri):
        """The first of some triangles that a straight line meets: how far away and the way it faces, or None."""
        a, b, c = (self.corners[tri, i] for i in range(3))
        one, two = b - a, c - a
        cross = np.cross(way, two)
        size = (one * cross).sum(1)
        size = np.where(np.abs(size) < 1e-9, 1e-9, size)
        off = p - a
        u = (off * cross).sum(1) / size
        turned = np.cross(off, one)
        r = (turned @ way) / size
        t = (two * turned).sum(1) / size
        good = np.flatnonzero((u >= -1e-6) & (r >= -1e-6) & (u + r <= 1 + 1e-6) & (t > 1e-6))
        if not len(good):
            return None
        i = good[t[good].argmin()]
        face = np.array([1 - u[i] - r[i], u[i], r[i]]) @ self.normal[self.f[tri[i]]]
        return t[i], face / np.linalg.norm(face)

    def hit(self, start, way, around):
        """Where straight lines first leave the skin and the way it faces there. around are points near all of the lines."""
        tri = np.unique(np.concatenate(self.middles.query_ball_point(around, 330)).astype(int))
        found = [self.first(p, w, tri) for p, w in zip(start, way)]
        if None in found:
            raise RuntimeError(f"No skin to stand on at {np.round(start[found.index(None)])}")
        return start + np.array([t for t, _ in found])[:, None] * way, np.array([face for _, face in found])

    def gap(self, p, k=8):
        """How far points are from the skin, negative inside, and the way the skin faces at the place nearest to each."""
        _, tri = self.middles.query(p, k=k)
        a, b, c = (self.corners[tri, i] for i in range(3))
        p = p[:, None]
        n = np.cross(b - a, c - a)
        n /= np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-12)
        flat = p - ((p - a) * n).sum(-1, keepdims=True) * n
        inside = np.ones(tri.shape, bool)
        best, away = flat.copy(), np.full(tri.shape, np.inf)
        for one, two in ((a, b), (b, c), (c, a)):
            edge = two - one
            inside &= (np.cross(edge, flat - one) * n).sum(-1) >= 0
            t = np.clip(((p - one) * edge).sum(-1) / np.maximum((edge * edge).sum(-1), 1e-12), 0, 1)
            spot = one + t[..., None] * edge
            far = np.linalg.norm(p - spot, axis=-1)
            best = np.where((far < away)[..., None], spot, best)
            away = np.minimum(away, far)
        best = np.where(inside[..., None], flat, best)
        away = np.where(inside, np.linalg.norm(p - flat, axis=-1), away)
        i = away.argmin(1)[:, None]
        spot, n = (np.take_along_axis(x, i[..., None], 1)[:, 0] for x in (best, n))
        way = p[:, 0] - spot
        high = np.linalg.norm(way, axis=1)
        side = np.where((way * n).sum(1) >= 0, 1.0, -1.0)
        smooth = np.where(high[:, None] > 1, side[:, None] * way / np.maximum(high, 1e-9)[:, None], n)
        return side * high, smooth


def _profile(number):
    """The section of a sucker. Over a few suckers each kind changes into the next."""
    kinds = adult.SPEC["suckers"]["kinds"]["value"]
    names = list(SHAPES)
    share = [skeleton.step((number - kinds[n][0] + 1.5) / 2) for n in names[1:]]
    first = np.array(SHAPES[names[0]]) * (1 - share[0]) + np.array(SHAPES[names[1]]) * share[0]
    profile = first * (1 - share[1]) + np.array(SHAPES[names[2]]) * share[1]
    # Halfway between two kinds the widest rings do not lie at the same height. The diameter must stay what it is.
    return profile * (0.5 / profile[:-1, 0].max(), 1)


def places(skin, arm):
    """Where an arm's suckers stand: distances out, points on the skin, the ways they face and lie, and their diameters."""
    row = adult.value("suckers", "row")
    s, size = row[:, 1] * arm.length, row[:, 2]
    center, out, side = arm.at(s), arm.at(s, "out"), arm.at(s, "side")
    spot, normal = skin.hit(center, -out, center)
    # A sucker mostly faces away from the arm's own middle, whatever the bumps of the skin beside it do.
    face = 0.65 * -out + 0.35 * normal
    face /= np.linalg.norm(face, axis=1, keepdims=True)
    along = np.cross(side, face)
    return s, spot, face, along / np.linalg.norm(along, axis=1, keepdims=True), size


def _turned(profile, around):
    """A sucker turned from half its section: vertices, triangles and for each vertex its row in the section."""
    turn, rows = np.linspace(0, 2 * np.pi, around, endpoint=False), len(profile)
    ring = np.column_stack([np.cos(turn), np.sin(turn)])
    v = np.concatenate([(profile[:, :1, None] * ring), np.repeat(profile[:, 1:, None], around, 1)], 2).reshape(-1, 3)
    index = np.arange(rows * around).reshape(rows, around)
    a, b, c, d = index[:-1], np.roll(index[:-1], -1, 1), np.roll(index[1:], -1, 1), index[1:]
    floor = np.column_stack([index[0], np.roll(index[0], -1), np.full(around, len(v))])
    f = np.concatenate([np.stack(t, -1).reshape(-1, 3) for t in ((a, c, b), (a, d, c))] + [floor])
    return np.vstack([v, [0, 0, profile[0, 1]]]), f, np.append(np.repeat(np.arange(rows), around), 0)


@dataclass
class Cup:
    """One living sucker: its section in mm, where it stands, the ways it faces and lies, how far it leans along and across the
    arm, how oval it is and which way."""

    profile: np.ndarray
    spot: np.ndarray
    face: np.ndarray
    along: np.ndarray
    lean: np.ndarray
    oval: float
    turn: float

    def set_down(self, p):
        """The vertices of a turned sucker on the arm. The foot stays where it is, the cup leans."""
        across = np.cross(self.face, self.along)
        axis = self.face + self.lean[0] * self.along + self.lean[1] * across
        axis /= np.linalg.norm(axis)
        p = p.copy()
        p[:, :2] *= 1 + self.oval * np.cos(2 * (np.arctan2(p[:, 1], p[:, 0]) - self.turn))[:, None]
        one = self.along - (self.along @ axis) * axis
        one /= np.linalg.norm(one)
        straight = p @ np.array([self.along, across, self.face])
        leaning = p @ np.array([one, np.cross(axis, one), axis])
        share = np.clip(p[:, 2:] / self.profile[:, 1].max(), 0, 1)
        return self.spot + straight * (1 - share) + leaning * share


def _alive(number, size, spot, face, along, rng):
    """A sucker with its own shape. No two are alike, and those of the last kind differ the most: some have half closed their
    mouth."""
    last = skeleton.step((number - 28) / 3)
    profile = _profile(number)
    if rng.random() < last / 6:
        profile += rng.uniform(0.6, 1) * (np.array(SHUT) - profile)
    # The rim and the pit inside it are wider or narrower, the body stays.
    rim = 1 + (0.05 + 0.06 * last) * np.clip(rng.normal(), -1.8, 1.8)
    profile[:5, 0] = np.minimum(profile[:5, 0] * (rim + (0, 0, 0, 0, 0.4 * (1 - rim))), 0.5)
    profile[:-1, 1] *= 1 + (0.05 + 0.06 * last) * np.clip(rng.normal(), -1.8, 1.8)
    # They are never quite upright, and those on stalks lean the most.
    lean = rng.normal(0, 0.09 + 0.09 * (5 <= number <= 29) + 0.04 * last, 2)
    oval, turn = rng.uniform(0, 0.07 + 0.04 * last), rng.uniform(0, np.pi)
    return Cup(profile * size * rng.normal(1, 0.03), spot, face, along, np.clip(lean, -0.32, 0.32), oval, turn)


def _make_room(cups):
    """Neighbors in a row lean away from each other as far as it takes to keep their rims apart. Where that is not enough they
    are rounder and a little smaller."""

    def rim(cup):
        return cup.set_down(_turned(cup.profile[1:8], 36)[0][:-1])

    rims, close = [rim(cup) for cup in cups], np.arange(len(cups) - 1)
    for _ in range(60):
        gaps = np.array([cKDTree(rims[i]).query(rims[i + 1])[0].min() for i in close])
        close = close[gaps < APART]
        if not len(close):
            return
        for i in close:
            for cup, toward in ((cups[i], 1), (cups[i + 1], -1)):
                if cup.lean[0] * toward > -0.05:
                    cup.lean[0] -= 0.02 * toward
                else:
                    cup.oval, cup.profile = 0.8 * cup.oval, cup.profile * (0.99, 1)
        changed = np.unique([close, close + 1])
        for k in changed:
            rims[k] = rim(cups[k])
        close = np.unique(np.clip([changed - 1, changed], 0, len(cups) - 2))
    raise RuntimeError(f"Suckers {close + 1} have no room")


def rows(skin, seed=5):
    """All suckers as one mesh: vertices, triangles and for each vertex its arm, its distance out, the number of its sucker and
    its row in the section of it."""
    rng = np.random.default_rng(seed)
    v, f, owner, far, number, wide, rows_, count = [], [], [], [], [], [], [], 0
    for k, arm in enumerate(skeleton.arms().values()):
        s, *where, size = places(skin, arm)
        cups = [_alive(i + 1, size[i], *(x[i] for x in where), rng) for i in range(len(s))]
        _make_room(cups)
        for i, cup in enumerate(cups):
            low, high, around = CLOSE
            if not low <= i + 1 <= high:
                around = next(n for least, n in AROUND if size[i] >= least)
            p, t, row = _turned(cup.profile, around)
            v.append(cup.set_down(p))
            f.append(t + count)
            rows_.append(row)
            for one, value in ((owner, k), (far, s[i]), (number, i + 1), (wide, size[i])):
                one.append(np.full(len(p), value))
            count += len(p)
    v, rows_ = np.vstack(v), np.concatenate(rows_)
    # The collar of every foot lies just under the skin, however that bends there.
    foot = rows_ == len(SHUT) - 1
    gap, up = skin.gap(v[foot], k=24)
    v[foot] -= (gap + 1 + 0.07 * np.concatenate(wide)[foot])[:, None] * up
    return v, np.vstack(f), *(np.concatenate(x) for x in (owner, far, number)), rows_


def _hanging(foot, way, bend, normal, thick, curl, long):
    """One cirrus as it would hang by itself: places along it (0 to 1), its middle line, its radius there and the way it starts.

    It leaves the skin at a slant, runs on almost straight and curls in its outer third.
    """
    t = np.linspace(0, 1, max(int(long / 12), 9) + 1)
    turn = curl * np.clip((t - 0.42) / 0.58, 0, 1) ** 1.6 - 0.16 * np.sin(np.pi * np.clip(t / 0.7, 0, 1))
    run = np.cos(turn)[:, None] * way + np.sin(turn)[:, None] * bend
    first = normal + 0.8 * way
    away = (1 - skeleton.step(t * long / (4 * thick)))[:, None]
    run = away * first / np.linalg.norm(first) + (1 - away) * run
    run /= np.linalg.norm(run, axis=1, keepdims=True)
    line = foot + long * t[1] * np.vstack([np.zeros(3), np.cumsum(0.5 * (run[1:] + run[:-1]), 0)])
    # As thick as at the root for two thirds, then evenly down to a round tip.
    return t, line, np.maximum(0.5 * thick * np.clip((1 - t) / 0.34, 0, 1), 1.8), run[0]


def _sway(share, along):
    """How much room cirri at some shares of an arm keep from the web, at places so far from their feet."""
    slope = SWAY[0] + (SWAY[1] - SWAY[0]) * skeleton.step((share - RIM[0]) / (RIM[1] - RIM[0]))
    return np.minimum(slope * along, FAR_OFF)


def _roomy(skin, balls, share, foot, long, lean, up, wide):
    """How far a row of cirri should reach up and aside. Where the web stands close beside the arm, or other suckers are near,
    they lean away, and their neighbors go along with them."""
    along, tree = np.linspace(0.07, 1, 15) * long[:, None], cKDTree(balls[0])
    best, chosen = np.full(len(foot), -np.inf), np.zeros((2, len(foot)))
    for more in (0, 0.15, 0.3, 0.45):
        for less in (1, 0.75, 0.5, 0.25, 0, -0.25):
            p = foot[:, None] + along[..., None] * lean(up + more, less * wide)[:, None]
            p = p.reshape(-1, 3)
            far, ball = tree.query(p)
            web, sucker = (x.reshape(along.shape) for x in (skin.gap(p)[0], far - balls[1][ball]))
            room = np.minimum(web / _sway(share[:, None], along), sucker / np.minimum(SWAY[0] * along, BESIDE)).min(1)
            score = 45 * np.minimum(room, 1) - 30 * more - 14 * (1 - less)
            better = score > best
            best[better], chosen[:, better] = score[better], ((more,), (less,))
    weight = np.array([1, 2, 3, 2, 1]) / 9
    more, less = (np.convolve(np.pad(x, 2, mode="edge"), weight, "valid") for x in chosen)
    return up + more, less * wide


def _feet(skin, center, out, along, beside, least, thick):
    """Where a row of cirri stands: as far beside the suckers as beside says, but closer to them where the web runs in so near to
    the arm that there would be no room for a foot. Returns the places and the ways the skin faces there."""
    high = np.maximum(thick, 14)[:, None] * (0.9, 1.6, 2.6)
    shares, room, deep = np.linspace(1, 0, 6), [], []
    for share in shares:
        foot, normal = skin.hit(center + (least + share * (beside - least)), -out, center)
        way = normal + 0.6 * along
        way /= np.linalg.norm(way, axis=1, keepdims=True)
        p = foot[:, None] + high[..., None] * way[:, None]
        gap = skin.gap(p.reshape(-1, 3), k=30)[0].reshape(high.shape)
        room.append((gap / high).min(1))
        deep.append(((center - foot) * out).sum(1))
    # Over flat skin that would be 0.86. What lies much deeper than the skin beside the suckers is no longer the arm but a fold
    # of the web next to it.
    room, deep = np.array(room), np.array(deep)
    room[deep > deep[-1] + OFF] = -1
    pick = np.where((room > 0.58).any(0), (room > 0.58).argmax(0), room.argmax(0))
    # They stand in a row, so neighbors give way together.
    share = np.pad(shares[pick], 2, mode="edge")
    share = np.minimum(np.minimum(share[:-2], share[1:-1]), share[2:])
    share = (0.25 * share[:-2] + 0.5 * share[1:-1] + 0.25 * share[2:])[:, None]
    return skin.hit(center + (least + share * (beside - least)), -out, center)


def _threads(skin, balls, rng):
    """For every cirrus its arm, its distance out and what _hanging needs to know."""
    table, aside, row = adult.value("cirri", "length"), adult.value("cirri", "aside"), adult.value("suckers", "row")
    before = table[:, 0].astype(int) - 1
    everyone = list(skeleton.arms().values())
    for k, arm in enumerate(everyone):
        s = 0.5 * (row[before, 1] + row[before + 1, 1]) * arm.length
        size = 0.5 * (row[before, 2] + row[before + 1, 2])
        # The way called "side" leads to the arm before this one in the list.
        for turn, beside in ((1.0, everyone[k - 1]), (-1.0, everyone[(k + 1) % 8])):
            wave = rng.uniform(0, 6.3, 4)
            out, side, center = arm.at(s, "out"), arm.at(s, "side"), arm.at(s)
            along = np.cross(side, out)
            halfway = 0.5 * np.linalg.norm(beside.at(s) - center, axis=1)
            # The arms are narrower on this side, so close to the mouth their feet stand close to those of the next arm.
            here, there = (skin.hit(a.at(s), -a.at(s, "out"), a.at(s))[0] for a in (arm, beside))
            most = np.minimum(0.4 * arm.at(s, "wide"), 0.5 * np.linalg.norm(there - here, axis=1) - 18)
            most = np.minimum(aside * size, most)
            clear = 0.5 * (size + table[:, 2]) + 4
            pitch = 0.5 * (row[before + 1, 1] - row[before, 1]) * arm.length
            least = np.minimum(np.sqrt(np.maximum(clear**2 - pitch**2, (0.16 * arm.at(s, "wide")) ** 2)), most)
            most, least = (turn * x[:, None] * side for x in (most, least))
            foot, normal = _feet(skin, center, out, along, most, least, table[:, 2])
            # They reach in as far as there is room up to the middle of the bundle and aside up to halfway to the next arm. What
            # is left of their length trails toward the tip of the arm.
            inside = np.linalg.norm(foot - skeleton.axis(skeleton.MOUTH[0] - foot[:, 0]), axis=1)
            # Where the bundle is narrow they are drawn in, as living ones can be. On the free ends of the arms, where everybody
            # sees them one by one, no two are alike.
            loose = skeleton.step((before - LOOSE) / 6)
            own = np.clip(rng.normal(0, 1, (3, len(s))), -1.45, 1.45)
            long = np.minimum(table[:, 1], 110 + 0.9 * inside) * (1 + (0.04 + 0.075 * loose) * own[0])
            up = np.clip(0.6 * inside / long, 0.2, 0.7) * (1 + 0.12 * np.sin(s / 610 + wave[0]))
            most = ASIDE[0] + (ASIDE[1] - ASIDE[0]) * skeleton.step((s / arm.length - RIM[0]) / (RIM[1] - RIM[0]))
            wide = np.clip(0.7 * halfway / long, 0.2, most) * (1 + 0.14 * np.sin(s / 830 + wave[1]))

            def lean(up, wide):
                # Side by side they need a slant that leaves each its own lane.
                across = np.hypot(up, wide)
                up, wide = (x * np.clip(across, 0.4, 0.95) / across for x in (up, wide))
                return turn * wide[:, None] * side - up[:, None] * out + np.sqrt(1 - up**2 - wide**2)[:, None] * along

            reach = _roomy(skin, balls, s / arm.length, foot, long, lean, up, wide)
            way = lean(*reach) + rng.normal(0, 0.03, foot.shape)
            way /= np.linalg.norm(way, axis=1, keepdims=True)
            # The outer third curls, all of them much the same way.
            tilt = 0.5 * np.sin(s / 540 + wave[2]) + 0.38 * loose * own[1]
            bend = np.cos(tilt)[:, None] * along - np.sin(tilt)[:, None] * out
            bend -= (bend * way).sum(1, keepdims=True) * way
            bend /= np.linalg.norm(bend, axis=1, keepdims=True)
            curl = 1.35 * (1 + 0.3 * np.sin(s / 470 + wave[3])) + (0.08 + 0.34 * loose) * own[2]
            curl = np.clip(curl, 0.5, 2.0)
            # The short ones near the mouth hardly curl.
            curl *= 0.4 + 0.6 * skeleton.step((s / arm.length - 0.1) / 0.18)
            for i, thick in enumerate(table[:, 2]):
                yield k, s[i], [foot[i], way[i], bend[i], normal[i], thick, curl[i], long[i]]


def _bends(t):
    """The gentle ways to bend a thread that leave its foot as it is, one in each column."""
    return BSpline.design_matrix(t, np.array([0, 0, 0, 0, 0.28, 0.52, 0.76, 1, 1, 1, 1]), 3).toarray()[:, 2:]


def _closest(p, q, a, b):
    """Where two straight pieces, from p to q and from a to b, come closest: shares along both, and the way between them."""
    one, two, off = q - p, b - a, p - a
    aa, bb, ab = (one * one).sum(1), (two * two).sum(1), (one * two).sum(1)
    ao, bo = (one * off).sum(1), (two * off).sum(1)
    s = np.clip((ab * bo - ao * bb) / np.maximum(aa * bb - ab**2, 1e-6 * aa * bb), 0, 1)
    t = np.clip((ab * s + bo) / bb, 0, 1)
    s = np.clip((ab * t - ao) / aa, 0, 1)
    return s, t, off + s[:, None] * one - t[:, None] * two


def _spread_out(skin, threads, balls, rounds=PUSHES):
    """Bend the threads gently until none touches another, a sucker or the skin. threads are as _hanging makes them.

    Returns the middle lines and which of them still touch something.
    """
    first = np.concatenate([[0], np.cumsum([len(t[0]) for t in threads])])
    place, p, thick = (np.concatenate([t[i] for t in threads]) for i in range(3))
    owner = np.repeat(np.arange(len(threads)), np.diff(first))
    room = ROOM * np.clip([_long(t[1]) / 160 for t in threads], 0.25, 1)[owner]
    bends = _bends(place)
    squares = bends[:, :, None] * bends[:, None]
    near_ball, high, up = cKDTree(balls[0]), np.zeros(len(p)), np.zeros_like(p)
    low = np.setdiff1d(np.arange(len(p)), first[1:] - 1)
    for turn in range(rounds + 1):
        push, hits, touch = np.zeros_like(p), np.zeros(len(p)), np.zeros(len(threads), bool)

        def shove(index, way, gap, wanted, share=1.0):
            short = np.maximum(wanted + room[index] - gap, 0)
            np.add.at(push, index, (share * short / np.maximum(gap, 1e-6))[:, None] * way)
            np.add.at(hits, index, short > 0)
            touch[owner[index[short > room[index]]]] = True

        # Between every two pieces of threads that are near each other.
        step = p[low + 1] - p[low]
        reach = 2 * thick.max() + ROOM + np.linalg.norm(step, axis=1).max()
        pairs = low[cKDTree(p[low] + 0.5 * step).query_pairs(reach, output_type="ndarray")]
        one, two = pairs[owner[pairs[:, 0]] != owner[pairs[:, 1]]].T
        s, t, way = _closest(p[one], p[one + 1], p[two], p[two + 1])
        one, two, gap = one + (s > 0.5), two + (t > 0.5), np.linalg.norm(way, axis=1)
        shove(one, way, gap, thick[one] + thick[two], 0.5)
        shove(two, -way, gap, thick[one] + thick[two], 0.5)
        # The feet stand on the skin beside the suckers, so only what is farther out can touch either.
        clear = np.flatnonzero(place > 0.08)
        far, ball = near_ball.query(p[clear], k=2)
        for k in range(2):
            shove(clear, p[clear] - balls[0][ball[:, k]], far[:, k], balls[1][ball[:, k]] + thick[clear])
        look = np.flatnonzero((place > 0.12) & ((high < 70) | (turn % 8 == 0) | (turn == rounds)))
        high[look], up[look] = skin.gap(p[look])
        shove(look, up[look], np.ones(len(look)), thick[look] + 1 - high[look])
        if turn == rounds or (np.abs(push).max(1) < 0.4 * room).all():
            break
        most = np.minimum(1, 40 / np.maximum(np.linalg.norm(push, axis=1), 1e-6))
        push *= (most / np.maximum(hits, 1) ** 0.5)[:, None]
        # The gentle bend that comes closest to what all the pushes on one thread ask for.
        weight = np.where(hits > 0, 1, 0.05)[:, None, None]
        left = np.add.reduceat(weight * squares, first[:-1]) + 0.02 * np.eye(bends.shape[1])
        right = np.add.reduceat(weight * bends[:, :, None] * push[:, None], first[:-1])
        p = p + 1.2 * np.einsum("ij,ijk->ik", bends, np.linalg.solve(left, right)[owner])
    return [p[a:b] for a, b in zip(first[:-1], first[1:])], touch


def _long(line):
    return np.linalg.norm(np.diff(line, axis=0), axis=1).sum()


def _pieces(long, share):
    """Pieces along a cirrus of some length, and round it. Only close to the mouth and near the tip may short ones be simpler."""
    if share < HIDDEN and long >= 100:
        return FEWER
    return PIECES[0][1:] if 0.2 < share < 0.8 else next(counts for least, *counts in PIECES if long >= least)


def _turns(line):
    """How long every piece of a line is, and how far it turns from each piece to the next."""
    step = np.diff(line, axis=0)
    size = np.linalg.norm(step, axis=1)
    way = step / size[:, None]
    return size, np.arccos(np.clip((way[1:] * way[:-1]).sum(1), -1, 1))


def _elbow(line, thick, inner=0.85, outer=1.05):
    """Whether a middle line bends like an elbow somewhere above its foot, instead of curling evenly toward its tip. inner and
    outer are how far it may turn within a fifth of its length in either half."""
    size, turn = _turns(line)
    at = size.cumsum()[:-1] / size.sum()
    before = np.concatenate([[0], turn.cumsum()])
    within = before[np.searchsorted(at, at + 0.2, side="right")] - before[:-1]
    above = at > max(0.2, 4 * thick / size.sum())
    return (within > np.where(at < 0.5, inner, outer))[above].any()


def _corners(line, pieces):
    """Which places along a thread become corners of its mesh, and the sharpest turn between two pieces.

    They are closest together where it bends the most, so that no bend becomes a kink.
    """
    size, turn = _turns(line)
    turned = np.concatenate([[0], turn.cumsum() - 0.5 * turn, turn.sum(keepdims=True)])
    run = np.concatenate([[0], size.cumsum()]) / size.sum()
    corner = np.interp(np.linspace(0, 1, pieces + 1), (run + turned) / (1 + turned[-1]), np.arange(len(line)))
    return corner, _turns(_along(line, corner))[1].max()


def _along(x, corner):
    """Values at places between the points of a thread."""
    x = x.reshape(len(x), -1)
    return np.column_stack([np.interp(corner, np.arange(len(x)), c) for c in x.T])


def _tube(line, radius, around, normal):
    """A round thread with a round end, which flares out to a foot on the skin. The ring of the foot comes first and has twice as
    many corners. The frame is carried along so that the thread never twists."""
    first = line[1] - line[0]
    long = np.linalg.norm(first)
    high = min(2 * radius[0] * NECK[0], 0.4 * long)
    path = np.vstack([line[0] + high / long * first, line[1:]])
    radius = np.append(NECK[1] * radius[0], radius[1:])
    way = np.gradient(path, axis=0)
    way[0] = normal + first / long
    way /= np.linalg.norm(way, axis=1, keepdims=True)
    side, rings = np.cross(way[0], (0.3, 0.5, 0.8)), []

    def ring(p, w, r, count):
        turn = np.linspace(0, 2 * np.pi, count, endpoint=False)
        return p + r * (np.cos(turn)[:, None] * side + np.sin(turn)[:, None] * np.cross(w, side))

    for p, w, r in zip(path, way, radius):
        side = side - (side @ w) * w
        side /= np.linalg.norm(side)
        if not rings:
            rings.append(ring(line[0], normal, FOOT / NECK[1] * r, 2 * around))
        rings.append(ring(p, w, r, around))
    v = np.vstack([*rings, path[-1:] + 0.8 * radius[-1] * way[-1:]])
    index = 2 * around + np.arange(len(path) * around).reshape(-1, around)
    index = np.column_stack([index, index[:, 0]])
    a, b, c, d = index[:-1, :-1], index[:-1, 1:], index[1:, 1:], index[1:, :-1]
    f = [np.stack([a, b, c], -1).reshape(-1, 3), np.stack([a, c, d], -1).reshape(-1, 3)]
    f.append(np.column_stack([index[-1, :-1], index[-1, 1:], np.full(around, len(v) - 1)]))
    foot, low, high = np.arange(2 * around + 1) % (2 * around), index[0, :-1], index[0, 1:]
    f.append(np.column_stack([foot[:-1:2], foot[1::2], low]))
    f.append(np.column_stack([foot[1::2], high, low]))
    f.append(np.column_stack([foot[1::2], foot[2::2], high]))
    return v, np.vstack(f)


def _balls(skin):
    """Balls that fill the suckers: middles and radii."""
    middle, radius = [], []
    for arm in skeleton.arms().values():
        _, spot, face, _, size = places(skin, arm)
        for i in range(len(spot)):
            section = _profile(i + 1) * size[i]
            for high in (0.2, 0.62):
                high *= section[:, 1].max()
                middle.append(spot[i] + high * face[i])
                radius.append(section[np.abs(section[:, 1] - high) < 0.3 * size[i], 0].max())
    return np.array(middle), np.array(radius)


def _find_room(skin, balls, made, share, threads, rounds=26):
    """Hang all threads so that none touches anything and none bends like an elbow. made says how each would hang by itself and
    changes with it. Returns the threads and which of them still touch something."""
    # They hang in rows, a pair in every gap between two suckers.
    row = np.arange(len(made)).reshape(16, -1)
    before, after = (np.concatenate(x, 1).ravel() for x in ((row[:, 1:2], row[:, :-1]), (row[:, 1:], row[:, -2:-1])))
    blocked = np.zeros(len(made), int)
    for left in range(rounds, -1, -1):
        lines, touch = _spread_out(skin, threads, balls)
        threads = [(t, line, *rest) for (t, _, *rest), line in zip(threads, lines)]
        size, long = np.array([_long(line) for line in lines]), np.array([how[-1] for *_, how in made])
        corners, bent = zip(*[_corners(line, _pieces(*how)[0]) for line, *how in zip(lines, size, share)])
        # On the few corners of its mesh a curl looks a little sharper than it is.
        elbow = [
            _elbow(line, how[4]) or _elbow(_along(line, corner), how[4], 1.1, 1.15)
            for line, corner, (*_, how) in zip(lines, corners, made)
        ]
        tight = np.flatnonzero((size > 1.1 * long) | (np.array(bent) > 0.6) | np.array(elbow) | touch)
        if not len(tight) or not left:
            break
        # One that had too little room to bend gently hangs anew, a little shorter and straighter. It gives way a little to the
        # side it was pushed to, but only so far that it still hangs like its neighbors.
        least = SHORT * 0.5 * (long[before] + long[after])
        for i in tight:
            foot, way, bend, normal, thick, curl, _ = made[i][-1]
            pushed, give, new = lines[i][int(0.6 * len(lines[i]))] - foot, GIVE, 0.92 * long[i]
            if new < least[i]:
                # It is no stump among long ones. It gives way more instead, and those beside it get a little shorter too.
                blocked[i] += 1
                give, new = GIVE * (1 + 0.5 * blocked[i]), min(long[i], least[i])
                for k in (before[i], after[i]):
                    made[k][-1][-1] *= 0.96
                    threads[k] = _hanging(*made[k][-1])
            way = way + give * pushed / np.linalg.norm(pushed)
            way /= np.linalg.norm(way)
            bend = bend - (bend @ way) * way
            made[i][-1][:] = foot, way, bend / np.linalg.norm(bend), normal, thick, 0.88 * curl, new
            threads[i] = _hanging(*made[i][-1])
    return threads, touch


def _fleshed(made, share, threads):
    """The meshes of all threads as one: vertices, triangles, and for each vertex its thread, its arm, its distance out, whether
    it belongs to the ring of the foot and its place on its thread."""
    out, count = [], 0
    for i, ((k, s, (*_, normal, _, _, _)), at, (t, line, radius, _)) in enumerate(zip(made, share, threads)):
        pieces, around = _pieces(_long(line), at)
        corner, _ = _corners(line, pieces)
        p, tri = _tube(_along(line, corner), _along(radius, corner)[:, 0], around, normal)
        place = np.concatenate([np.zeros(2 * around), np.repeat(np.append(0, _along(t, corner)[1:, 0]), around), [1]])
        foot = np.arange(len(p)) < 2 * around
        out.append((p, tri + count, *(np.full(len(p), x) for x in (i, k, s)), foot, place))
        count += len(p)
    return [np.concatenate(x) for x in zip(*out)]


def _too_close(skin, share, threads):
    """The threads that hang so close beside the web that it would run into them when the arms move, each with the way out."""
    p = np.concatenate([line for _, line, *_ in threads])
    first = np.concatenate([[0], np.cumsum([len(t) for t, *_ in threads])])
    along = np.maximum(np.linalg.norm(p - np.repeat(p[first[:-1]], np.diff(first), 0), axis=1), 1)
    gap, up = skin.gap(p)
    room = np.where(along > 30, gap / _sway(np.repeat(share, np.diff(first)), along), np.inf)
    least = [a + room[a:b].argmin() for a, b in zip(first[:-1], first[1:])]
    return {i: up[k] for i, k in enumerate(least) if room[k] < ENOUGH}


def _set_free(skin, balls, rows, made, share, threads, mesh):
    """Hang those anew that are too close to the web, and those whose mesh passes through the skin or a sucker although its middle
    line has room: leaning away from what is in the way, and the latter a little shorter. Returns how many there were."""
    v, f, thread, *_, place = mesh
    edge, tree = edges(f), cKDTree(balls[0])
    edge = edge[place[edge].min(1) > FREE]
    turned = {i: (off, 1.0) for i, off in _too_close(skin, share, threads).items()}
    for other, away in (
        ((skin.v, skin.f), lambda p: skin.gap(p)[1]),
        (rows, lambda p: p - balls[0][tree.query(p)[1]]),
    ):
        hit = edge[pierced(v, edge, *other)]
        for i in np.unique(thread[hit]):
            turned[i] = away(v[hit[thread[hit[:, 0]] == i]].mean(1)).mean(0), 0.97
    for i, (off, shorter) in turned.items():
        foot, way, bend, normal, thick, curl, long = made[i][-1]
        way = way + GIVE * off / np.linalg.norm(off)
        way /= np.linalg.norm(way)
        bend = bend - (bend @ way) * way
        made[i][-1][:] = foot, way, bend / np.linalg.norm(bend), normal, thick, curl, shorter * long
        threads[i] = _hanging(*made[i][-1])
    return len(turned)


def cirri(skin, rows, seed=11):
    """All cirri as one mesh: vertices, triangles, for each vertex its arm, its distance out and its place on its cirrus, and how
    many of them still touch something. rows are the vertices and triangles of the suckers."""
    balls = _balls(skin)
    made = list(_threads(skin, balls, np.random.default_rng(seed)))
    share = [s / list(skeleton.arms().values())[k].length for k, s, _ in made]
    threads = [_hanging(*how) for *_, how in made]
    for _ in range(8):
        threads, touch = _find_room(skin, balls, made, share, threads)
        mesh = _fleshed(made, share, threads)
        if not _set_free(skin, balls, rows, made, share, threads, mesh):
            break
    v, f, _, owner, far, feet, place = mesh
    # Every foot lies on the skin, however that bends there, and just far enough in it to leave no gap.
    gap, up = skin.gap(v[feet])
    v[feet] -= (gap + 0.8)[:, None] * up
    return v, f, owner, far, place, touch.sum()
