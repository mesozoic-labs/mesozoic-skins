"""Lay scales over the skin of an animal: many-sided, uneven, close together, with a large one here and there.

This is the recipe that was tested against the flank of a Triceratops (HMNS PV.1506), where 47 scales have a mean width
of 56 mm: large scales lie at random but keep apart, ordinary ones fill the rest at random, each place belongs to the
scale whose middle is nearest after the scale's own size is taken off, and the ordinary ones move three times to the
middle of what belongs to them. Everywhere all lengths follow the size of the scales there. All lengths are in mm.

Every random number belongs to a place in space and not to a vertex. The pattern therefore stays where it is when the
form changes a little, and it differs from left to right.

Mosaic lays scales that are drawn one by one, each with its own width, form and corners. Small even ones need less:
scatter() and Mosaic of pattern.py lay them in a fifth of the time and with two thirds of the memory, with straight
borders and all about round.

The skin is a namespace with one number for each vertex: size, the usual width of an ordinary scale; large and dense,
how wide the large ones are and how many lie on a square meter; apart, how far from middle to middle two of them keep;
long, how much longer than wide a scale is along way, a direction. rows is None, or a Rows of layout.py: how strictly
the scales keep to rows, the direction across them, their distance and how many lie before each vertex.
"""

from itertools import product

import numpy as np
from numba import njit, prange
from scipy.spatial import cKDTree
from scipy.special import ndtri

from . import surface
from .pattern import noise
from .surface import step

#: Scales are measured by the width of a round one of the same area.
ROUND = np.pi / 4
#: The numbers of the recipe: how wide an ordinary and a large scale are, how uneven the ordinary ones, and how many mm
#: farther than theirs the border of a large one reaches. Only their shares of each other count.
TYPICAL, BROAD, UNEVEN, LARGER = 56.0, 115.0, 4.2, 31.0
#: How soft the corners are: the larger, the sharper.
CORNERS = 0.55 * TYPICAL
#: A scale whose middle lies nearer to its border than this share of its size is squeezed out by its neighbors.
THIN = 0.12
#: So many scales have to be sown for each that is left in the end.
SPARE = 1.08
#: Points are thrown into the cells of a grid that lie close to the skin. Its pitch and the depth of that layer, and how
#: far a place on the skin may lie from the nearest vertex: the edges of the mesh are no longer than 40 mm.
CELL, LAYER, EDGE = 24.0, 9.0, 24.0
#: How many random numbers each scale brings along, for its width, its form and its color.
CHANCES = 6
#: So many points are worked out at once, to save memory.
PART = 250_000


@njit(cache=True)
def _mix(x):
    """Turn a number into one that looks random."""
    x = (x ^ (x >> np.uint64(30))) * np.uint64(0xBF58476D1CE4E5B9)
    x = (x ^ (x >> np.uint64(27))) * np.uint64(0x94D049BB133111EB)
    return x ^ (x >> np.uint64(31))


@njit(cache=True)
def _start(i, j, k, seed):
    a = _mix(np.uint64(i + 100000) * np.uint64(0x9E3779B97F4A7C15) + np.uint64(seed))
    b = _mix(a + np.uint64(j + 100000) * np.uint64(0xC2B2AE3D27D4EB4F))
    return _mix(b + np.uint64(k + 100000) * np.uint64(0x165667B19E3779F9))


@njit(cache=True)
def _throw(cells, count, first, seed, out):
    """Random points in the cells: x, y, z in cells, and CHANCES more random numbers from 0 to 1."""
    scale, wide = 1.0 / 2.0**53, out.shape[1]
    for c in range(len(cells)):
        state = _start(cells[c, 0], cells[c, 1], cells[c, 2], seed)
        for n in range(count[c]):
            for a in range(wide):
                state = state + np.uint64(0x9E3779B97F4A7C15)
                out[first[c] + n, a] = (_mix(state) >> np.uint64(11)) * scale
            for a in range(3):
                out[first[c] + n, a] += cells[c, a]


@njit(cache=True)
def _chance(cells, seed):
    out = np.empty(len(cells))
    for c in range(len(cells)):
        out[c] = (_start(cells[c, 0], cells[c, 1], cells[c, 2], seed) >> np.uint64(11)) / 2.0**53
    return out


def used_up(rows):
    """The arrays of a list, one after the other. The list lets go of each, so that its memory soon gets free."""
    while rows:
        yield rows.pop(0)


def _gathered(parts):
    """The columns of a table that comes in parts. They grow with each part: to join all in the end would take twice the
    memory."""
    out = []
    for part in parts:
        out = out or [rows[:0].copy() for rows in part]
        for whole, rows in zip(out, part, strict=True):
            count = len(whole)
            whole.resize((count + len(rows), *rows.shape[1:]), refcheck=False)
            whole[count:] = rows
    return out


class Ground:
    """The skin that the scales lie on, a mesh in mm. No edge of its triangles may be longer than 40 mm."""

    def __init__(self, vertices, faces, normals=None):
        self.v, self.f = vertices, faces
        self.n = surface.normals(vertices, faces) if normals is None else normals
        self.tree = cKDTree(vertices)
        corner = vertices[faces]
        # Every cell near the skin, found from points no farther apart than half a cell.
        parts = [vertices, corner.mean(1)]
        parts += [(1 - t) * corner[:, i] + t * corner[:, (i + 1) % 3] for i in range(3) for t in (0.33, 0.67)]
        cells = np.unique(np.floor(np.vstack(parts) / CELL).astype(np.int64), axis=0)
        around = np.stack(np.meshgrid(*[(-1, 0, 1)] * 3, indexing="ij"), -1).reshape(-1, 3)
        cells = np.unique((cells[:, None] + around).reshape(-1, 3), axis=0)
        middle = (cells + 0.5) * CELL
        away, self.at = self.tree.query(middle, workers=2)
        near = away < CELL * 3**0.5 / 2 + LAYER + EDGE
        self.cells, self.at = cells[near], self.at[near]

    def foot(self, points):
        """The place on the skin next to each point, the skin's direction there, the height above it and the vertex."""
        return _gathered(self._foot(points[i : i + PART]) for i in range(0, max(len(points), 1), PART))

    def _foot(self, points):
        away, near = self.tree.query(points, k=3, workers=2)
        weight = 1 / (away + 1e-3) ** 2
        weight /= weight.sum(1, keepdims=True)
        normal = (self.n[near] * weight[..., None]).sum(1)
        normal /= np.maximum(np.linalg.norm(normal, axis=1, keepdims=True), 1e-9)
        gap = points[:, None] - self.v[near]
        height = ((gap * self.n[near]).sum(2) * weight).sum(1)
        return points - height[:, None] * normal, normal, height, near[:, 0]

    def _strewn(self, dense, seed):
        """What sow() returns, part by part. Only one of six points stays, and all at once would need much memory."""
        hoped = dense[self.at] * CELL**3 / (2 * LAYER)
        count = np.floor(hoped + _chance(self.cells, seed + 7919)).astype(np.int64)
        total = np.cumsum(count)
        for some in np.split(np.arange(len(count)), np.searchsorted(total, np.arange(PART, total[-1], PART))):
            first = np.concatenate([[0], np.cumsum(count[some])])
            thrown = np.empty((first[-1], 3 + CHANCES))
            _throw(self.cells[some], count[some], first, seed, thrown)
            place, normal, height, near = self.foot(thrown[:, :3] * CELL)
            keep = np.abs(height) < LAYER
            yield place[keep], normal[keep], near[keep], thrown[keep, 3:]

    def sow(self, dense, seed, count=4):
        """Points strewn at random over the skin. dense tells for each vertex how many lie on a square millimeter. Where
        two skins lie closer together than 2 * LAYER, on a thin part or in a narrow fold, fewer stay, down to half.

        Returns the first count of these: the points, the skin's direction, the nearest vertex and some random numbers
        for each.
        """
        return _gathered(part[:count] for part in self._strewn(dense, seed))


def _darts(coverage):
    """How many discs have to be thrown for each that stays, if none may touch another and they are to cover so much."""
    t = np.linspace(0, 1, 60)[:, None] * np.atleast_1d(coverage)
    # Which share of the ground is still free for the middle of one more disc: the series of Schaaf and Talbot 1989,
    # doi 10.1103/PhysRevLett.62.175, as equation 33 of Talbot et al. 2000 gives it, doi 10.1016/S0927-7757(99)00409-4.
    free = 1 - 4 * t + 3.308 * t**2 + 1.407 * t**3
    return np.trapezoid(1 / free, t, axis=0) / np.maximum(np.atleast_1d(coverage), 1e-9)


def _within(ground, reach, block):
    """What adds up the values of all vertices within reach of each vertex. It counts whole blocks, which is quicker."""
    _, first, own = np.unique(np.floor(ground.v / block), axis=0, return_index=True, return_inverse=True)
    tree, own = cKDTree(ground.v[first]), own.ravel()
    near = tree.query_ball_point(tree.data, reach)

    def add(values):
        blocks = np.bincount(own, values)
        return np.array([blocks[some].sum() for some in near])[own]

    return add, tree, own


def _areas(ground):
    """The skin that belongs to each vertex, in square millimeters."""
    corner = ground.v[ground.f]
    area = np.linalg.norm(np.cross(corner[:, 1] - corner[:, 0], corner[:, 2] - corner[:, 0]), axis=1) / 6
    return np.bincount(ground.f.ravel(), np.repeat(area, 3), len(ground.v))


def _room(ground, wanted, free, reach, block):
    """Which share of the skin near each vertex is free for large scales. The rest lies too close to a fold."""
    add, area = _within(ground, reach, block)[0], _areas(ground) * wanted
    return np.clip(add(area * free) / np.maximum(add(area), 1e-9), 0.3, 1)


def _missing(ground, dense, place, reach, block):
    """Which share of the scales that should lie within reach of each vertex is not there."""
    add, tree, own = _within(ground, reach, block)
    found = cKDTree(place).query_ball_point(tree.data, reach, return_length=True)[own]
    return np.clip(1 - found / np.maximum(add(_areas(ground) * dense), 1e-9), 0, 1)


def large(ground, skin, seed, broad, closed, rounds=3):
    """The large scales: at random, but none closer to another than the skin's apart.

    broad is how wide they usually are, and closed(places, widths) says where none may lie. None are sown where the skin
    asks for less than 0.4 on a square meter. Some are lost beside folds and other large ones. So more are sown where
    folds leave less room, and later rounds sow as many more where they are missing. None is ever taken away, so more
    come out than dense asks for: with a broad of 115 mm about 20 percent more for 12 on a square meter, up to 40 for 5
    and up to 90 for 2. Returns their places, the skin's direction, the nearest vertex, their widths and their random
    numbers.
    """
    share = broad / BROAD
    dense = np.where(skin.dense > 0.4, skin.dense, 0) * 1e-6
    thrown = dense / _room(ground, dense > 0, ~closed(ground.v, skin.large), 150.0 * share, 60.0 * share)
    thrown = thrown * _darts(np.minimum(thrown * ROUND * skin.apart**2, 0.3))
    taken, more = [], 1.0
    # Two that are too close lie in the same box or in two that touch, so the others need no look.
    boxes, wide, around = {}, max(1.01 * skin.apart.max(), 1.0), list(product((-1, 0, 1), repeat=3))
    for turn in range(rounds):
        rows = ground.sow(thrown * more, seed + 5000 * turn)
        apart, chance = skin.apart[rows[2]], rows[3]
        width = skin.large[rows[2]] * (1 + 0.17 * (2 * chance[:, 1] - 1))
        free, box = ~closed(rows[0], width), np.floor(rows[0] / wide).astype(int).tolist()
        for i in np.argsort(chance[:, 0]):
            place, own, (a, b, c) = rows[0][i], apart[i], box[i]
            near = (other for x, y, z in around for other in boxes.get((a + x, b + y, c + z), ()))
            if free[i] and all(np.linalg.norm(place - other[0]) > 0.5 * (own + other[-1]) for other in near):
                taken.append((place, rows[1][i], rows[2][i], width[i], chance[i], own))
                boxes.setdefault((a, b, c), []).append(taken[-1])
        if not taken:
            break
        more = _missing(ground, dense, np.array([row[0] for row in taken]), 420.0 * share, 110.0 * share)
    if not taken:
        return np.zeros((0, 3)), np.zeros((0, 3)), np.zeros(0, int), np.zeros(0), np.zeros((0, CHANCES))
    return tuple(np.array(column) for column in list(zip(*taken))[:5])


@njit(cache=True, parallel=True, fastmath=True)
def _own(p, n, near, c, cn, weight, sharp, way, longer, number, edge, second, out):
    """The scale of each point, how far its border is, the scale beyond that border and the way to its own middle."""
    k = near.shape[1]
    for i in prange(len(p)):
        cost = np.empty(k)
        best, least, runner, after = -1, 1e30, -1, 1e30
        for j in range(k):
            q = near[i, j]
            cost[j] = 1e30
            if q < 0 or q >= len(c):
                continue
            if n[i, 0] * cn[q, 0] + n[i, 1] * cn[q, 1] + n[i, 2] * cn[q, 2] < -0.1:
                continue  # On the other side of a thin part.
            x, y, z = p[i, 0] - c[q, 0], p[i, 1] - c[q, 1], p[i, 2] - c[q, 2]
            d = x * x + y * y + z * z
            if longer[q] != 1.0:
                a = x * way[q, 0] + y * way[q, 1] + z * way[q, 2]
                d = (d - a * a) * longer[q] + a * a / longer[q]
            cost[j] = np.sqrt(d) - weight[q]
            if cost[j] < least:
                runner, after, best, least = best, least, q, cost[j]
            elif cost[j] < after:
                runner, after = q, cost[j]
        number[i], second[i] = best, runner
        if best < 0:
            edge[i] = 0
            continue
        s, total = sharp[best], 0.0
        for j in range(k):
            if near[i, j] != best and cost[j] < 1e29:
                total += np.exp(-s * (cost[j] - least) / 2)
        edge[i] = -np.log(max(total, 1e-30)) / s
        for a in range(3):
            out[i, a] = c[best, a] - p[i, a]


class Mosaic:
    """The finished layout. Call it with points to learn which scale each lies on and how far the scale's border is."""

    def __init__(self, center, normal, size, width, kind, chance, way=None, longer=None):
        """size is what is usual for a scale at its place, width its own. kind is 0 for ordinary scales. chance holds
        the random numbers of each."""
        self.center, self.normal = np.asarray(center, np.float64), np.asarray(normal, np.float64)
        self.size, self.width, self.kind = np.asarray(size, float), np.asarray(width, float), np.asarray(kind, int)
        self.chance, count = chance, len(self.center)
        self.way = np.zeros((count, 3)) if way is None else np.asarray(way, float)
        self.longer = np.ones(count) if longer is None else np.asarray(longer, float)
        more = self.width - self.size
        self.weight = np.where(self.kind > 0, LARGER * more / (BROAD - TYPICAL), 0.5 * more)
        self.small, self.big = np.flatnonzero(self.kind == 0), np.flatnonzero(self.kind > 0)
        self._trees = [cKDTree(self.center[rows]) if len(rows) else None for rows in (self.small, self.big)]

    def near(self, points, ordinary=10, others=3):
        """The scales that may own each point."""
        found = []
        for tree, rows, count in zip(self._trees, (self.small, self.big), (ordinary, others)):
            if tree is None:
                continue
            count = min(count, len(rows))
            _, index = tree.query(points, k=count, workers=2)
            found.append(rows[index.reshape(len(points), count)])
        return np.hstack(found)

    def felt(self, points, size):
        """The size of the scales for the wavering of borders. Near a large scale it follows that one's own width."""
        if self._trees[1] is None:
            return size
        # Between two of them of unlike width it must not jump, so the nearest one alone will not do.
        count = min(3, len(self.big))
        away, which = self._trees[1].query(points, k=count, workers=2)
        width = self.width[self.big][which].reshape(len(points), count)
        share = 1 - step(2 * away.reshape(len(points), count) / width, 1.05, 1.5)
        return size + (share * np.maximum(0.55 * width - size[:, None], 0)).max(1)

    def __call__(self, points, normals, near=None):
        """The number of each point's scale, how many mm off its border is, the next scale and the way to its middle."""
        near = self.near(points) if near is None else near
        count = len(points)
        number, second = np.empty(count, np.int64), np.empty(count, np.int64)
        edge, out = np.empty(count, np.float32), np.zeros((count, 3), np.float32)
        _own(
            np.asarray(points, np.float64), np.asarray(normals, np.float64), np.asarray(near, np.int64),
            self.center, self.normal, self.weight, CORNERS / self.size, self.way, self.longer, number, edge, second,
            out,
        )  # fmt: skip
        return number, edge, second, out


def _in_rows(ground, rows, place):
    """The places, pulled toward the middle of the nearest row, as far as the skin keeps to rows there."""
    near = ground.tree.query(place, workers=2)[1]
    at = rows.count[near] + ((place - ground.v[near]) * rows.across[near]).sum(1) / rows.wide[near]
    return place + ((np.rint(at) - at) * rows.wide[near] * rows.strict[near])[:, None] * rows.across[near]


def _felt_out(mosaic, place, normal):
    """How many of the points belong to each scale, the sum of their places and how deep the deepest of them lies. It is
    worked out part by part to save memory.

    On thin edges a point may find only scales of the other side. The others move up into its place. Returned last is
    how many are left.
    """
    size, left = len(mosaic.center), 0
    count, deep, total = np.zeros(size), np.zeros(size), np.zeros((3, size))
    for start in range(0, len(place), PART):
        p, n = place[start : start + PART], normal[start : start + PART]
        number, edge = mosaic(p, n, mosaic.near(p, 8, 2))[:2]
        p, n, number, edge = (rows[number >= 0] for rows in (p, n, number, edge))
        place[left : left + len(p)], normal[left : left + len(p)] = p, n
        left += len(p)
        count += np.bincount(number, minlength=size)
        np.maximum.at(deep, number, edge)
        for a in range(3):
            np.add.at(total[a], number, p[:, a])
    return count, deep, total.T, left


def even(ground, mosaic, skin, seed, rounds=3, slide=None, each=40):
    """Move the ordinary scales to the middle of what belongs to them, and in places toward the middle of their row.

    slide holds a direction for each scale that may only move along it, and NaN for the others. What belongs to a scale
    is felt out with about each points, a number for all or one for each vertex. Returns the new Mosaic, which also has
    the nearest vertex of each scale, its width across and how deep its middle lies.
    """
    each = np.broadcast_to(np.asarray(each, float), len(ground.v))
    slide = np.full((len(mosaic.center), 3), np.nan) if slide is None else slide
    bound, free = np.isfinite(slide).all(1), mosaic.kind == 0
    strewn = ground._strewn(each / (ROUND * skin.size**2), seed)
    # The directions only tell the two sides of a thin part apart. Short numbers do for that.
    place, normal = _gathered((part[0], part[1].astype(np.float32)) for part in strewn)
    for turn in range(rounds + 1):
        count, deep, moved, left = _felt_out(mosaic, place, normal)
        place, normal = place[:left], normal[:left]
        if turn == rounds:
            break
        moved = np.where((free & (count > 0))[:, None], moved / np.maximum(count, 1)[:, None], mosaic.center)
        if skin.rows is not None:
            moved = np.where((free & ~bound)[:, None], _in_rows(ground, skin.rows, moved), moved)
        way = slide[bound]
        moved[bound] = mosaic.center[bound] + ((moved - mosaic.center)[bound] * way).sum(1, keepdims=True) * way
        center, direction, _, _ = ground.foot(moved)
        center[~free], direction[~free] = mosaic.center[~free], mosaic.normal[~free]
        # Slivers would only be dark specks. Their neighbors take the place in the next round.
        keep = ~free | (deep > THIN * mosaic.size) if turn else np.ones(len(free), bool)
        rows = [center, direction, mosaic.size, mosaic.width, mosaic.kind, mosaic.chance, mosaic.way, mosaic.longer]
        del mosaic, moved, center, direction
        mosaic = Mosaic(*(values[keep] for values in used_up(rows)))
        slide, bound, free = slide[keep], bound[keep], free[keep]
    mosaic.vertex = ground.tree.query(mosaic.center, workers=2)[1]
    #: The width of a round scale of the same area.
    mosaic.across = mosaic.size * np.sqrt(count / each[mosaic.vertex])
    #: How far the middle of each scale lies from its border.
    mosaic.deep = deep
    return mosaic


class Relief:
    """How the ordinary scales stand out. Some are cobbles, round right up to a narrow groove, others are plates with
    round shoulders.

    For this the skin holds four more numbers for each vertex: dome and plate, how high a cobble and a plate stand in
    mm, domes, which share of the scales are cobbles, and groove, how wide the grooves between the scales are in mm.

    What follows from them for each scale of the mosaic is flat, from 0 for a cobble to 1 for a plate, high in mm,
    groove, how many mm of it lie on this scale, across and deep, its size in mm, and tilt, which way it leans. The
    painter may change these for kinds of scales of its own before it asks for the relief.
    """

    def __init__(self, mosaic, skin):
        at, chance = mosaic.vertex, mosaic.chance
        domes, pick = skin.domes[at], chance[:, 1]
        # Between the two kinds lies a gap, but every scale is a little different.
        dome, plate = pick / np.maximum(domes, 1e-6), (pick - domes) / np.maximum(1 - domes, 1e-6)
        self.flat = np.where(pick < domes, 0.28 * dome, 0.6 + 0.4 * plate)
        self.high = skin.dome[at] * (1 - self.flat) + skin.plate[at] * self.flat
        self.high *= np.interp(chance[:, 2], (0, 1), (0.7, 1.3))
        self.groove = 0.42 * skin.groove[at]  # Two neighbors share a groove, which comes out 0.84 times as wide.
        self.across = np.maximum(mosaic.across, 0.4 * mosaic.size)
        # The points that felt out the depth of a scale miss its very middle by a little.
        self.deep = np.maximum(1.05 * mosaic.deep, 0.22 * self.across)
        # No scale lies quite level. The later digits of the random numbers are as random as the first.
        slope = ndtri(np.clip(61.8 * chance[:, [0, 3, 5]] % 1, 0.02, 0.98))
        self.tilt = 0.055 * slope * (mosaic.kind == 0)[:, None]

    def __call__(self, number, edge, inward, gap):
        """The height of the skin in mm over the bottom of the grooves, and how far each place lies inside its scale.

        number, edge and inward come from the Mosaic: the scale of each point, how far its border is and the way to its
        middle. gap is how far the groove reaches into the scale there, at least 0.4 pixels, or it would not show.
        """
        wide, flat = self.across[number], self.flat[number]
        # The curve of a cobble begins almost at the border.
        floor = 0.15 * gap
        away = np.maximum(edge - floor, 0)
        cobble = (1 - (1 - np.clip(away / np.maximum(self.deep[number] - floor, 0.1), 0, 1)) ** 2) ** 0.9
        plate = 1 - (1 - np.clip(away / (0.24 * wide), 0, 1)) ** 2.2
        z = (cobble + flat * (0.75 * plate - 0.75 * cobble)) * self.high[number]
        z -= (self.tilt[number] * inward).sum(1) * step(away, 0, 0.12 * wide)
        return z, away


def tuned(points, size, seed, share=0.62):
    """Smooth random numbers whose blotches follow a size in mm that changes from place to place."""
    level = np.log2(np.maximum(share * size, 0.6) / 2.5)
    low, out = np.floor(level), np.zeros(len(points), np.float32)
    for k in np.unique(np.concatenate([low, low + 1])):
        weight = np.clip(1 - np.abs(level - k), 0, 1)
        use = weight > 1e-3
        if use.any():
            out[use] += weight[use] * noise(points[use], 2.5 * 2.0**k, 1, seed + 31 * int(k))
    return out


def bent(points, size):
    """The points shifted a little, so that the borders of the scales waver."""
    return points + 0.117 * size[:, None] * np.stack([tuned(points, size, seed) for seed in (901, 902, 903)], 1)
