"""The flat scales over the bony grains in the skin of throat and neck: where they lie, what outline each has, and the
small scales between them.

Each has an outline of its own: a polygon with round corners, whose sides face its neighbors. So none of them is cut into
a sliver, and small scales always find room between two of them. All lengths are in mm.
"""

import numpy as np
from numba import njit, prange
from scipy.spatial import cKDTree
from scipy.special import ndtri

import regions
from adult import SPEC
from sculptkit import scales
from sculptkit.layout import ORDINARY
from sculptkit.pattern import noise

#: The kind of these scales. That of the domes is in bosses.py.
GRAIN = 3
#: Each outline has so many corners of its own, and one side more for each of the nearest neighbors.
CORNERS, NEIGHBORS = 6, 8
#: How far round the grains the small scales are laid by between(). They are as wide as the gaps, but not less than LEAST.
BESIDE, LEAST = 9.0, 2.0


def _crowd(place, room):
    """The nearest neighbors of each scale, how far away they are, and how much room the two lack."""
    away, which = cKDTree(place).query(place, k=min(10, len(place)))
    away, which = away[:, 1:], which[:, 1:]
    return which, away, np.maximum(0.5 * (room[:, None] + room[which]) - away, 0)


def apart(ground, place, wide, room, valley=None, clear=0.55, rounds=60, spare=0.12):
    """Push scales apart until each has its room, a width in mm. With valley, a tree of the points of all folds, they
    also move out of the folds, which then run between them: their middles keep clear times their width away.

    Where there are too many for that, the most crowded of each crowd goes, until none lacks more than the share spare of
    its room. Returns the numbers of those that stay, their places, the skin's direction there and the nearest vertex.
    """
    kept = np.arange(len(place))
    for turn in range(rounds if len(place) > 1 else 0):
        which, away, lack = _crowd(place, room[kept])
        push = (place[:, None] - place[which]) / np.maximum(away, 1e-6)[..., None]
        moved = place + 0.36 * (push * lack[..., None]).sum(1)
        if valley is not None:
            away, which = valley.query(place, workers=2)
            lack = np.maximum(clear * wide[kept] - away, 0) / np.maximum(away, 1e-6)
            moved += 0.7 * lack[:, None] * (place - valley.data[which])
        place = ground.foot(moved)[0]
        if turn > rounds // 4 and turn % 3 == 2:
            which, _, lack = _crowd(place, room[kept])
            lack /= np.minimum(room[kept][:, None], room[kept][which])
            press, close = lack.sum(1) + 1e-6 * kept, lack > spare
            goes = close.any(1) & (press[:, None] >= np.where(close, press[which], 0)).all(1)
            kept, place = kept[~goes], place[~goes]
    place, normal, _, near = ground.foot(place)
    return kept, place, normal, near


@njit(cache=True, parallel=True)
def _on(p, n, near, place, normal, along, beside, turn, far, sharp, which, inside, second):
    """For each point the grain whose outline it is deepest in, or least outside of, by how many mm, and the same for the
    next grain."""
    for i in prange(len(p)):
        which[i], inside[i], second[i] = -1, -1e3, -1e3
        for j in range(near.shape[1]):
            q = near[i, j]
            if q >= len(place) or n[i, 0] * normal[q, 0] + n[i, 1] * normal[q, 1] + n[i, 2] * normal[q, 2] < -0.1:
                continue
            a = b = 0.0
            for k in range(3):
                a += (p[i, k] - place[q, k]) * along[q, k]
                b += (p[i, k] - place[q, k]) * beside[q, k]
            away, total = np.sqrt(a * a + b * b) + 1e-6, 0.0
            for s in range(turn.shape[1]):
                share = (a * np.cos(turn[q, s]) + b * np.sin(turn[q, s])) / (away * far[q, s])
                if share > 0:
                    total += share ** sharp[q]
            deep = total ** (-1 / sharp[q]) - away
            if deep > inside[i]:
                which[i], inside[i], second[i] = q, deep, inside[i]
            elif deep > second[i]:
                second[i] = deep


class Grains:
    """Flat scales with outlines of their own. gap is how much each keeps free toward its neighbors, sharp how sharp its
    corners are, from about 6 for a round one to 16 for a polygon, longer how much longer than wide it is, and high how
    high it stands."""

    def __init__(self, place, normal, width, gap, sharp, longer, high, seed):
        self.place, self.normal, self.width, self.sharp, self.high = place, normal, width, sharp, high
        rng, count = np.random.default_rng(seed), len(place)
        along = rng.normal(size=(count, 3))
        along -= (along * normal).sum(1, keepdims=True) * normal
        self.along = along / np.linalg.norm(along, axis=1, keepdims=True)
        self.beside = np.cross(normal, self.along)
        self.tree = cKDTree(place)
        # The neighbors. Toward each of them the outline has a side, so far off that the gap between the two stays free.
        which = self.tree.query(place, k=min(NEIGHBORS + 1, count))[1][:, 1:]
        away = place[which] - place[:, None]
        a, b = (away * self.along[:, None]).sum(2), (away * self.beside[:, None]).sum(2)
        turn, share = np.arctan2(b, a), width[:, None] / (width[:, None] + width[which])
        far = share * np.hypot(a, b) - 0.25 * (gap[:, None] + gap[which])
        # Its own sides: one faces the nearest neighbor, and the others follow at about even angles.
        own = turn[:, :1] + 2 * np.pi * (np.arange(CORNERS) + 0.22 * (rng.random((count, CORNERS)) - 0.5)) / CORNERS
        long = np.sqrt(longer[:, None] * np.cos(own) ** 2 + np.sin(own) ** 2 / longer[:, None])
        reach = 0.492 * width[:, None] * long * (1 + 0.12 * (rng.random((count, CORNERS)) - 0.5))
        self.turn, self.far = np.hstack([own, turn]), np.maximum(np.hstack([reach, far]), 0.5)
        #: How far it reaches from its middle in each of 72 directions.
        at = np.linspace(0, 2 * np.pi, 72, endpoint=False)
        cosine = np.maximum(np.cos(at[:, None, None] - self.turn) / self.far, 0)
        self.reach = (cosine ** sharp[:, None]).sum(2) ** (-1 / sharp)
        #: The width of a round scale of the same area, how far the middle lies from the border, and long over wide.
        self.across, self.deep = 2 * np.sqrt((self.reach**2).mean(0)), self.reach.min(0)
        wide = self.reach[:36] + self.reach[36:]
        self.longer = wide.max(0) / wide.min(0)

    def __call__(self, points, normals):
        """The grain that each point lies on or next to, how many mm inside its outline, and how many inside the next
        one's. Outside both are less than 0. A point far from all grains gets -1."""
        points = np.asarray(points, np.float64)
        near = self.tree.query(points, k=3, distance_upper_bound=float(self.reach.max() + BESIDE + 4), workers=2)[1]
        which, inside, second = np.empty(len(points), np.int64), np.empty(len(points)), np.empty(len(points))
        sides = self.turn, self.far, self.sharp
        _on(points, np.asarray(normals, np.float64), near, self.place, self.normal, self.along, self.beside, *sides,
            which, inside, second)  # fmt: skip
        return which, inside, second


def laid(ground, share, valley):
    """The grains of all regions that have them, or None if none are sown. The wrinkles run between them. Toward the
    borders of their region they get smaller and fewer."""
    c, found = SPEC["skin"]["grains"], []
    for i, (region, row) in enumerate((k, r) for k, r in c.items() if isinstance(r, dict)):
        own = share[:, regions.NAMES.index(region)]
        # The border of the region is not a straight line.
        own = own + 4 * own * (1 - own) * row["wanders"] * noise(ground.v, 130, 2, c["seed"] + i)
        dense = np.where(own > 0.25, np.interp(own, (0.25, 0.7), (0.5, 1)), 0) * row["sown"] * 1e-6
        place, _, near, chance = ground.sow(dense, c["seed"] + i)
        width = row["width"] * np.exp(row["varies"] * ndtri(np.clip(chance[:, 1], 0.03, 0.97)))
        width *= np.where(chance[:, 4] < row["few"], np.interp(chance[:, 5], (0, 1), (0.42, 0.68)), 1)
        width *= np.interp(own[near], row["fades"], (0.45, 1))
        gap = np.interp(chance[:, 0], (0, 1), row["gap"])
        longer = np.interp(chance[:, 2], (0, 1), row["longer"])
        high = row["stands"] * np.interp(chance[:, 3], (0, 1), (0.8, 1.2))  # None as high as the next.
        found.append((place, width, gap, np.full(len(place), float(row["corners"])), longer, high))
    if not sum(len(place) for place, *_ in found):
        return None
    place, *rows = (np.concatenate(rows) for rows in zip(*found))
    kept, place, normal, _ = apart(ground, place, rows[0], rows[0] + rows[1], valley)
    width, gap, sharp, longer, high = (values[kept] for values in rows)
    # None lies in a fold, on the ear or on a lid.
    stays = np.ones(len(place), bool) if valley is None else valley.query(place, workers=2)[0] > 0.44 * width
    bare = ground.v[regions.of(share, "ear patch", "eyelids") > 0.3]
    if len(bare):
        stays &= cKDTree(bare).query(place, workers=2)[0] > 0.5 * width
    while True:
        rows = (rows[stays] for rows in (place, normal, width, gap, sharp, longer, high))
        place, normal, width, gap, sharp, longer, high = rows
        grains = Grains(place, normal, width, gap, sharp, longer, high, c["seed"])
        # The neighbors of a few still leave them too little room, or press them flat.
        stays = (grains.across > 0.72 * width) & (grains.longer < 1.6)
        if stays.all():
            return grains


def _spread(place, wide, order):
    """Which points stay if none may lie closer to another than their width. The first in order stay."""
    a, b = cKDTree(place).query_pairs(wide.max(), output_type="ndarray").T
    close = np.linalg.norm(place[a] - place[b], axis=1) < 0.5 * (wide[a] + wide[b])
    a, b, taken, free = a[close], b[close], np.zeros(len(place), bool), np.ones(len(place), bool)
    while free.any():
        both = free[a] & free[b]
        a, b, first = a[both], b[both], np.full(len(place), np.inf)
        np.minimum.at(first, a, order[b])
        np.minimum.at(first, b, order[a])
        new = free & (order < first)
        taken |= new
        free &= ~new
        free[a[new[b]]] = free[b[new[a]]] = False
    return taken


class Layout(scales.Mosaic):
    """All scales of the hide. Those over bony grains keep their outline, and the others end there."""

    def __init__(self, *rows, grains):
        super().__init__(*rows)
        self.grains, self.first = grains, np.flatnonzero(self.kind == GRAIN)[0]

    def __call__(self, points, normals, near=None):
        near = self.near(points) if near is None else near
        near = np.where(self.kind[near] == GRAIN, -1, near)
        number, edge, second, out = super().__call__(points, normals, near)
        which, inside, _ = self.grains(points, normals)
        own = np.flatnonzero(inside > 0)
        number[own], edge[own] = self.first + which[own], inside[own]
        out[own] = self.grains.place[which[own]] - np.asarray(points)[own]
        rest = inside <= 0
        edge[rest] = np.minimum(edge[rest], -inside[rest])
        return number, edge, second, out


def _small(ground, skin, grains, others, seed, rounds=4):
    """Small scales for the gaps between the grains and for a band round them: as many as find room beside the others,
    each moved to the middle of what belongs to it. Returns their places, the skin's direction, the nearest vertex,
    their widths and their random numbers.
    """
    near = grains(ground.v, ground.n)[1] > -BESIDE - 6
    points, normal, vertex, chance = ground.sow(np.where(near, 16 / np.minimum(skin.size, 3.2) ** 2, 0), seed)
    _, inside, second = grains(points, normal)
    use = (inside <= 0) & (inside > -BESIDE)
    # In a narrow gap they are as wide as the gap.
    wide = np.clip(-1.1 * (inside + second), LEAST, skin.size[vertex])
    points, vertex, chance, wide = (rows[use] for rows in (points, vertex, chance, wide))
    free = np.ones(len(points), bool)
    if len(others):
        free = cKDTree(others).query(points, workers=2)[0] > 0.37 * (wide + skin.size[vertex])
    pick = np.flatnonzero(free)
    pick = pick[_spread(points[pick], 0.74 * wide[pick], chance[pick, 0])]
    place, count = points[pick], len(pick)
    for _ in range(rounds):
        own = cKDTree(np.vstack([place, others])).query(points, workers=2)[1]
        many = np.bincount(own, minlength=count)[:count, None]
        middle = np.stack([np.bincount(own, points[:, k], count)[:count] for k in range(3)], 1) / np.maximum(many, 1)
        place, normal, _, vertex = ground.foot(np.where(many > 0, middle, place))
    return place, normal, vertex, wide[pick], chance[pick]


def between(ground, skin, mosaic, grains, valley, seed, say=print):
    """Set the grains into a finished mosaic. Round them and between them all ordinary scales are laid anew. Returns the
    Layout."""
    inside = grains(mosaic.center, mosaic.normal)[1]
    stays = (inside < -BESIDE) | (mosaic.kind != ORDINARY)
    if valley is not None:  # So do those that stand in a row beside a fold.
        stays |= (inside < -0.35 * mosaic.size) & (valley.query(mosaic.center, workers=2)[0] < 0.9 * mosaic.size)
    old = np.flatnonzero(stays)
    place, normal, near, wide, chance = _small(
        ground, skin, grains, mosaic.center[old[inside[old] > -BESIDE - 12]], seed
    )
    count, grain = len(place), len(grains.place)
    say(f"{len(stays) - len(old):,} scales make room for {grain:,} flat ones over grains and {count:,} small ones")
    uneven = wide * (1 + 0.12 * ndtri(np.clip(chance[:, 1], 0.02, 0.98)))
    luck = np.random.default_rng(seed).random((grain, scales.CHANCES))
    made = Layout(
        np.vstack([mosaic.center[old], place, grains.place]),
        np.vstack([mosaic.normal[old], normal, grains.normal]),
        np.concatenate([mosaic.size[old], wide, np.full(grain, 4.0)]),
        np.concatenate([mosaic.width[old], uneven, grains.across]),
        np.concatenate([mosaic.kind[old], np.full(count, ORDINARY), np.full(grain, GRAIN)]),
        np.vstack([mosaic.chance[old], chance, luck]),
        np.vstack([mosaic.way[old], skin.way[near], grains.along]),
        np.concatenate([mosaic.longer[old], skin.long[near], grains.longer]),
        grains=grains,
    )
    made.vertex = ground.tree.query(made.center, workers=2)[1]
    # How large each of the new ones has become, felt out with 1.5 points on a square millimeter. The old ones round
    # them have hardly changed.
    dense = np.where(grains(ground.v, ground.n)[1] > -BESIDE - 6, 1.5, 0)
    number, edge = made(*ground.sow(dense, seed + 1, 2))[:2]
    number, edge, deep = number[number >= 0], edge[number >= 0], np.zeros(len(made.kind))
    np.maximum.at(deep, number, edge)
    across, new = np.sqrt(np.bincount(number, minlength=len(deep)) / 1.5), slice(len(old), len(old) + count)
    made.across = np.concatenate([mosaic.across[old], across[new], grains.across])
    made.deep = np.concatenate([mosaic.deep[old], deep[new], grains.deep])
    return made
