"""The crown: where the eight arms leave the head, the web between them, and the mouth in the middle."""

from functools import cache

import numpy as np
from scipy.interpolate import LinearNDInterpolator, NearestNDInterpolator, RegularGridInterpolator
from scipy.spatial import cKDTree

import adult
import arms
import skeleton
from body import GRAIN, largest, smallest
from sculptkit.dense import Field
from sculptkit.surface import step

#: The arms are shapes of the body up to here, in mm from the mouth. The mesh of the body ends a little before.
FAR = 52.0
#: How softly two arms melt into each other, and both into the head, in mm. The web flows into an arm the more gently
#: the farther its edge is: at the edge itself, and from 5 mm inside it on.
MELT, FLOW, JOIN = 3.0, 4.0, (0.6, 1.1)
#: The web begins this far behind the mouth, and hangs in by this share of its width. While the mesh is made it is so
#: many mm stouter on both sides.
BEGIN, SAG, STOUT = -5.0, 0.07, 0.32
#: That is only needed where the web stands free. It begins so many mm from an arm and is complete there.
FREE = 0.1, 1.8
#: Grooves between the backs of the arms run out on the head: x, how deep, how wide.
GROOVES = ((-15.0, 0.0, 1.6), (-9.0, 0.35, 1.9), (-4.0, 1.0, 2.2), (0.0, 1.9, 2.4), (4.0, 2.7, 2.6), (8.0, 3.0, 2.6))
#: The hole of the mouth: how much it narrows for each mm inward, where it ends, and how softly its rim is rolled.
THROAT = 0.2, 4.2, 1.1


@cache
def bases():
    """The bases of the eight arms, from inside the head on. There they are slimmer, so that they rise out of it."""
    f = Field(GRAIN)
    for arm in skeleton.arms().values():
        s = np.arange(arm.along[0], FAR, 1.5)
        wide = arm.at(s, "wide") * (0.62 + 0.38 * step(s, -9, 5))
        sections = np.column_stack([wide / 2, wide / 2, arms.DOWN * wide, 0 * s + 2])
        f.sweep(arm.at(s), sections, MELT, arm.at(s, "side"), side=1)
    return f


def grooves(points):
    """How deep the skin lies between the backs of the arms and on the head behind them."""
    x, y, z = points.T
    out = np.zeros(len(points))
    some = np.flatnonzero((x > GROOVES[0][0]) & (x < 12))
    turn, away = np.rad2deg(np.arctan2(y[some], z[some])), np.hypot(y[some], z[some])
    k = np.round(turn / 45)
    # No two of them are quite alike.
    loose = np.sin(2.7 * (k % 8) + 1)
    beside = np.deg2rad(turn - 45 * k - 1.6 * loose) * away
    deep, wide = adult.curve(GROOVES)(x[some] - 1.5 * loose).T
    out[some] = deep * np.exp(-((beside / wide) ** 2)) * step(away, 8, 11)
    return out


def hollow(points):
    """The distance to the space between the bases of the arms, which opens like a cup in front of the mouth."""
    x, away = points[:, 0], np.hypot(points[:, 1], points[:, 2])
    lean = np.deg2rad(33)
    cup = (away - 6.0) * np.cos(lean) - x * np.sin(lean)
    inner = np.minimum(away, 7.0)
    floor = (0.075 * inner**2 - x) / np.sqrt(1 + (0.15 * inner) ** 2)
    return 0.5 * (cup + floor + np.hypot(cup - floor, 1.2))


def hung(k, s, way):
    """Where the web hangs on arm number k: on the side of the next arm (way 1) or of the last one."""
    arm, turn = skeleton.arms()[skeleton.ARMS[k]], np.deg2rad(arms.WEB)
    reach = 0.5 * arm.at(s, "wide")[..., None] * 0.9
    return arm.at(s) + reach * (way * np.cos(turn) * arm.at(s, "side") + np.sin(turn) * arm.at(s, "out"))


def edge(k, across):
    """How far from the mouth the web between arm k and the next one reaches, at shares of the way across."""
    letter = "ABCDE".index(skeleton.SECTORS[k])
    middle, beside = (adult.value("web", name)[letter] for name in ("middle", "beside"))
    return middle + (beside - middle) * np.abs(2 * across - 1) ** 2.4


def _sector(k):
    """The web between arm k and the next one: points in rows outward and across, how far each lies inside the edge, and
    how thick the web is there. The rows go on beyond the edge."""
    across, rng = np.linspace(0, 1, 31), np.random.default_rng(60 + k)
    reach = edge(k, across) + 0.6 * np.sin(np.pi * across) * rng.uniform(-1, 1)
    s = np.linspace(BEGIN, 44, 100)[:, None] * np.ones(31)
    one, two = hung(k, s, 1), hung((k + 1) % 8, s, -1)
    way = across[None, :, None]
    grid = (1 - way) * one + way * two
    # It is loose and hangs in toward the mouth, in the middle of the sector most of all, but its edge is drawn tight.
    wide = np.linalg.norm(two - one, axis=-1, keepdims=True)
    inward = grid * (0, -1, -1)
    inward /= np.linalg.norm(inward, axis=-1, keepdims=True)
    loose = SAG * rng.uniform(0.7, 1.4) * wide * (1 - 0.5 * step(s, 0.5 * reach, reach))[..., None]
    grid = grid + 4 * way * (1 - way) * loose * inward
    slope = np.gradient(reach) / np.linalg.norm(np.gradient(grid[60], axis=0), axis=1)
    left = (reach - s) / np.sqrt(1 + slope**2)
    # The round edge needs a little room before x 35, where the free arms begin (SEAM in animal.py).
    if (ends := grid[left > 0, 0].max()) > 34.5:
        raise ValueError(f"The web beside {skeleton.ARMS[k]} reaches x {ends:.1f}, but it has to end before x 34.5")
    at_arm, half, thin, border = adult.value("web", "thickness")
    middle = np.clip(1.6 * np.minimum(across, 1 - across), 0, 1)
    thick = at_arm + (half - at_arm) * step(middle)
    thick = thin + (thick - thin) * step(left, 1.0, 13.0)
    thick = np.maximum(thick, thin + (border - thin) * np.exp(-((np.maximum(left - 0.25, 0) / 0.35) ** 2)))
    return grid, left, thick


class Web:
    """The skin between the arms. Seen from the axis of the body it lies at one distance in every direction, so a table
    over x and the angle round the axis holds all of it: that distance, how far inside the edge, how thick, and how much
    its slope shortens the way to it."""

    def __init__(self):
        places, values = [], []
        for k in range(8):
            grid, left, thick = _sector(k)
            x, y, z = grid.reshape(-1, 3).T
            places.append(np.column_stack([x, np.rad2deg(np.arctan2(y, z))]))
            values.append(np.column_stack([np.hypot(y, z), left.ravel(), thick.ravel()]))
        place, value = np.vstack(places), np.vstack(values)
        # Once round, with a little of the other end on both sides.
        place = np.vstack([place, place + (0, 360), place - (0, 360)])
        value, some = np.tile(value, (3, 1)), np.abs(place[:, 1]) < 200
        self.x, self.turn = np.arange(-8, 41.1, 0.25), np.arange(-183, 183.1, 0.75)
        at = np.stack(np.meshgrid(self.x, self.turn, indexing="ij"), -1)
        found = LinearNDInterpolator(place[some] * (1, 0.3), value[some])(at * (1, 0.3))
        near = NearestNDInterpolator(place[some] * (1, 0.3), value[some])(at * (1, 0.3))
        found = np.where(np.isfinite(found), found, near)
        along, round_ = np.gradient(found[..., 0], 0.25, np.deg2rad(0.75))
        flat = 1 / np.sqrt(1 + along**2 + (round_ / found[..., 0]) ** 2)
        self.table = RegularGridInterpolator((self.x, self.turn), np.dstack([found, flat]))

    def beside(self, points):
        """How far points are from the middle of the web, how far inside its edge they lie, and how thick it is
        there."""
        x, y, z = points.T
        off, left, thick = np.full(len(points), 1e3), np.full(len(points), -1e3), np.ones(len(points))
        away = np.hypot(y, z)
        some = np.flatnonzero((x > self.x[0]) & (x < self.x[-1]) & (away > 5))
        table = self.table(np.column_stack([x[some], np.rad2deg(np.arctan2(y[some], z[some]))])).T
        high, left[some], thick[some], flat = table
        off[some] = (away[some] - high) * flat
        return off, left, thick

    def joined(self, points, d, arm):
        """How far points are from the skin with the web, from the distance d without it and that to the arms. The web
        is stouter here than it will be: no grid finds a skin that is thinner than a voxel. pressed() gives the mesh
        its true thickness."""
        off, left, thick = self.beside(points)
        half = 0.5 * thick + STOUT * step(points[:, 0], 3, 9) * step(arm, *FREE)
        own = np.hypot(off, np.maximum(half - left, 0)) - half
        return smallest(d, own, JOIN[0] + (JOIN[1] - JOIN[0]) * step(left, 0.5, 5))

    def pressed(self, v):
        """The vertices of a mesh with the web as thin as it is. Space itself is pressed together, less and less away
        from the web, so nothing can fold. The skin of the arms stays where it is."""
        v = v.copy()
        some = np.flatnonzero((v[:, 0] > 3) & (v[:, 0] < 40) & (np.hypot(v[:, 1], v[:, 2]) > 6))
        off, left, thick = self.beside(v[some])
        near = (np.abs(off) < 4) & (left > -1)
        some, off, left, thick = some[near], off[near], left[near], thick[near]
        steps = 0.05 * np.eye(3)
        way = np.stack([self.beside(v[some] + s)[0] - self.beside(v[some] - s)[0] for s in steps], 1)
        way /= np.maximum(np.linalg.norm(way, axis=1, keepdims=True), 1e-9)
        more = STOUT * step(v[some, 0], 3, 9) * step(left, -1, 0) * step(bases()(v[some]), *FREE)
        half = 0.5 * thick
        size = np.abs(off)
        thin = np.interp(size / (half + more), (0, 1, 4), (0, 1, 0)) * more
        v[some] -= (np.sign(off) * thin)[:, None] * way
        return v


class Relief:
    """What the round shapes of the field leave out of the arms: their true section, mounds under the suckers,
    crests."""

    def __init__(self):
        self.reliefs = [arms.Relief(name) for name in skeleton.ARMS]
        lines = [arm.point[arm.along < FAR + 8] for arm in skeleton.arms().values()]
        self.tree, self.own = cKDTree(np.vstack(lines)), np.repeat(np.arange(8), [len(line) for line in lines])

    def beside(self, points):
        """The nearest arm of each point, how far along it, at which angle and how far from its middle line it lies."""
        own = self.own[self.tree.query(points, workers=2)[1]]
        s, angle, reach = np.empty((3, len(points)))
        for k, arm in enumerate(skeleton.arms().values()):
            some = np.flatnonzero(own == k)
            if len(some):
                s[some], angle[some], reach[some] = arm.beside(points[some])
        return own, s, angle, reach

    def __call__(self, points):
        out = np.zeros(len(points))
        some = np.flatnonzero((points[:, 0] > -3) & (np.hypot(points[:, 1], points[:, 2]) > 3))
        if not len(some):
            return out
        own, s, angle, reach = self.beside(points[some])
        for k, (arm, relief) in enumerate(zip(skeleton.arms().values(), self.reliefs)):
            mine = np.flatnonzero((own == k) & (s > 0))
            if not len(mine):
                continue
            at, turn = s[mine], angle[mine]
            old = arms.ellipse(arm, at, turn)
            new = arms.plain(arm, at, turn)
            high = new - old + relief(at, turn, new)
            # Only on the skin of the arm itself, and gently where it comes out of the head.
            near = 1 - step(np.abs(reach[mine] - new), 0.8, 2.2)
            out[some[mine]] = -high * near * step(at, 2, 9)
        return out


def mouth(points, d):
    """The distance to the skin with the mouth: two soft lips, drawn together in pleats, round a dark hole."""
    some = np.flatnonzero((np.abs(points[:, 0]) < 6) & (np.hypot(points[:, 1], points[:, 2]) < 12))
    x, y, z = points[some].T
    away, turn = np.hypot(y, z), np.arctan2(z, y)
    outer, inner = adult.value("mouth", "lips") / 2
    hole = adult.value("mouth", "dimple") / 2
    # The pleats are uneven: they stand closer on one side than on the other, and some hardly show. They end before the
    # inner lip rolls into the hole, so that its rim is round.
    loose = 0.18 * np.sin(2 * turn + 0.4) + 0.12 * np.sin(3 * turn + 2.0)
    pleat = np.sin(11 * turn + 1.9 * np.sin(2 * turn + 0.4)) * (0.7 + 0.3 * np.sin(5 * turn + 1.0))
    pleat *= step(away, 0.9 * hole, 1.45 * hole)
    # The outer lip is a soft swelling, the inner one a narrow roll round the hole.
    high = 1.05 * np.exp(-(((away - outer - loose) / 0.75) ** 2)) * (1 + 0.24 * pleat)
    high += 0.75 * np.exp(-(((away - inner + 0.15) / 0.38) ** 2)) * (1 + 0.28 * pleat)
    # A groove round the lips, and soft folds that run from them out between the arms.
    high -= 0.3 * np.exp(-(((away - outer - 1.7 - loose) / 0.6) ** 2))
    field = step(away, outer + 0.5, outer + 2.1) * (1 - step(away, 6.5, 10.0))
    high += 0.3 * field * np.sin(16 * turn + 1.3 * np.sin(3 * turn)) * (0.65 + 0.35 * np.sin(2 * turn + 2))
    # The hole gets narrower inward and is as wide as it should be a little below its rolled rim.
    narrow, deep, soft = THROAT
    throat = largest((away - hole - narrow * (x - 0.6)) / np.hypot(1, narrow), -deep - x, 0.8)
    d[some] = largest(d[some] - high, -throat, soft)
    return d
