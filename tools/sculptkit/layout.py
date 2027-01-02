"""Where each scale of a hide lies: along folds, in places that the animal chooses, in rows, and at random elsewhere.

How single scales are sown and share the skin is in scales.py. All lengths are in mm.
"""

from typing import NamedTuple

import numpy as np
from scipy.ndimage import gaussian_filter1d, median_filter
from scipy.spatial import cKDTree
from scipy.special import ndtri

from . import scales
from .field import COUNT, CREASE, KIND, ONLY, PAIR, START
from .surface import step

#: Kinds of scales. An animal numbers those that it lays itself from 2 on.
ORDINARY, LARGE = 0, 1
#: A fold that anywhere lies farther than this from the skin belongs to a part of the animal that is not on this mesh.
ELSEWHERE = 60.0


class Placed(NamedTuple):
    """Scales in chosen places: one row of each array for each scale."""

    place: np.ndarray
    normal: np.ndarray  # The skin's direction.
    near: np.ndarray  # The nearest vertex.
    width: np.ndarray
    kind: np.ndarray
    chance: np.ndarray  # scales.CHANCES random numbers from 0 to 1, for the painter.
    longer: np.ndarray  # How much longer than wide.


def folds(field, least, widest):
    """The lines on which all folds were pressed into the sculpt, on both sides: points a few mm apart, one list each.
    They lie on the skin as it was before the fold. Its bottom lies deeper, by up to the depth of the fold (bottoms).

    A fold counts where it is deeper than least. Broad soft furrows between muscles are no folds of the skin and are
    left out: those with more than widest as half their width, which is how Field.crease() takes it.
    """
    pool, found = np.vstack(field.pools), []
    for row in field.rows:
        if row[KIND] != CREASE:
            continue
        table = pool[int(row[START]) : int(row[START] + row[COUNT])]
        line = table[table[:, 4] > least, :5]
        if len(line) < 2 or np.median(line[:, 3]) > widest:
            continue
        both = (1, -1) if row[PAIR] == 1 and row[ONLY] == 0 else (np.sign(row[ONLY]),)
        found += [line[:, :3] * (1, side, 1) for side in both]
    return found


def bottoms(field, lines, v, normal, deepest):
    """The bottoms of deep folds, which lie far under the lines that folds() gives. Take them in place of those lines.

    v and normal are the vertices of the finished skin and its directions. A bottom is looked for less than deepest mm
    under its line. Where it lies deeper, the place stays on the line, so take more than the deepest fold has. Where
    other flesh covers a line by 6 mm or more, as between two spikes, it ends.
    """
    near, out, down = cKDTree(v), [], np.arange(-6.0, deepest)
    for line in lines:
        way = normal[near.query(line, k=80)[1]].sum(1)
        way /= np.maximum(np.linalg.norm(way, axis=1, keepdims=True), 1e-9)
        flesh = field((line[:, None] - down[:, None] * way[:, None]).reshape(-1, 3)).reshape(len(line), -1) < 0
        deep = np.where(flesh.any(1), down[flesh.argmax(1)], 0.0).clip(0)
        low, free = line - gaussian_filter1d(median_filter(deep, 5), 1.0)[:, None] * way, ~flesh[:, 0]
        runs = np.split(np.arange(len(line)), np.flatnonzero(np.diff(free)) + 1)
        out += [low[run] for run in runs if free[run[0]] and len(run) > 3]
    return out


def _beside_folds(ground, skin, lines, rng):
    """A row of scales on each side of every fold, equally far from it, so that the fold runs between them.

    Returns their places, the skin's direction, the nearest vertex, the direction of the fold and their widths. Later
    they may slide along it. Without that, and with even widths, they would look like bricks.
    """
    centers, ways, widths, taken = [], [], [], None
    for line in lines:
        way = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
        start = skin.size[ground.tree.query(line[0])[1]] * rng.uniform(0.1, 0.5)
        for side in (1, -1):
            at = start
            while at < way[-1]:
                here, ahead = (np.array([np.interp(at + t, way, line[:, k]) for k in range(3)]) for t in (0, 2))
                foot, normal, _, near = ground.foot(here[None])
                size = skin.size[near[0]]
                along = ahead - here if at + 2 < way[-1] else here - line[-2]
                own = size * (1 + 2 * scales.UNEVEN / scales.TYPICAL * np.clip(rng.normal(), -1.8, 1.8))
                out = np.cross(normal[0], along)
                # A wider one stands farther away by just as much as its border reaches farther.
                far = (0.47 * size + 0.5 * (own - size)) * rng.uniform(0.96, 1.08)
                place = foot[0] + side * far * out / max(np.linalg.norm(out), 1e-9)
                if taken is None or taken.query(place)[0] > 0.66 * size:
                    centers.append(place), ways.append(along / max(np.linalg.norm(along), 1e-9)), widths.append(own)
                at += 0.5 * (own + size) * rng.uniform(0.74, 1.34)
            start += 0.5 * skin.size[ground.tree.query(line[0])[1]] * rng.uniform(0.6, 1.4)
        taken = cKDTree(np.vstack(centers)) if centers else None
    place, normal, _, near = ground.foot(np.vstack(centers))
    return place, normal, near, np.array(ways), np.array(widths)


def in_row(line, widths, gaps):
    """Places for scales of these widths one behind the other along a line. There is one gap less than there are scales.
    Each lies before its scale: the first one in front of the whole row, and the last two scales touch. On a line that
    is too short they all move together, until the last one still lies on it."""
    way = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
    ends = np.cumsum(np.r_[0, widths] + np.r_[0, gaps, 0][: len(widths) + 1])
    middle = ends[1:] - widths / 2
    middle *= min(1.0, (way[-1] - 0.3 * widths[-1]) / middle[-1])
    return np.stack([np.interp(middle, way, line[:, k]) for k in range(3)], 1)


class Rows:
    """Rows to which the ordinary scales keep in some places: what scales.py wants to know about them.

    normals are the directions of the skin at its vertices. Where two sets of rows meet, the stricter one counts.
    """

    def __init__(self, normals):
        self.normals, count = normals, len(normals)
        self.strict, self.across = np.zeros(count), np.zeros((count, 3))
        self.wide, self.count = np.ones(count), np.zeros(count)

    def add(self, strict, across, wide, count):
        """One set of rows, given for each vertex: strict tells from 0 to 1 how strictly the scales keep to them, across
        is the direction from one row to the next, wide how far apart they lie in it, and count how many rows lie
        before: a whole number in the middle of a row. On skin that slants against across they lie farther apart.
        """
        across = across - (across * self.normals).sum(1, keepdims=True) * self.normals
        length = np.linalg.norm(across, axis=1)
        use = strict > self.strict
        self.strict[use], self.count[use] = strict[use], count[use]
        self.across[use] = across[use] / np.maximum(length[use], 1e-6)[:, None]
        self.wide[use] = wide[use] / np.clip(length[use], 0.6, 1)


def counted(at, place, wide, own):
    """How far apart the rows lie at each vertex, and how many lie before it, where scales change their size on the way.

    place tells for each vertex how far across the rows it lies, and at are even steps on that way. wide is the distance
    that suits the scales at each vertex, and own marks the vertices of the part that has these rows.
    """
    near = [wide[own & (np.abs(place - a) < 1.5 * (at[1] - at[0]))] for a in at]
    known = [k for k, some in enumerate(near) if len(some) > 5]
    if not known:  # That part is not on this mesh.
        return np.ones(len(place)), np.zeros(len(place))
    usual = np.interp(at, at[known], [np.median(near[k]) for k in known])
    many = np.concatenate([[0], np.cumsum(np.diff(at) * 2 / (usual[1:] + usual[:-1]))])
    return np.interp(place, at, usual), np.interp(place, at, many)


def graded(ground, skin, place, width, beside):
    """Let the scales next to larger ones in chosen places grow toward them. This is chosen.

    The scales at their border are beside times as wide as they. Changes the values of the skin: size, and plate, dome
    and groove, the height of flat and of round scales and the width of the grooves. Without this the large ones would
    look as if they were glued on.
    """
    away, which = cKDTree(place).query(ground.v, workers=2)
    width = width[which]
    share = 1 - step(away / width, 0.45, 1.25)
    wider = np.maximum(beside * width / skin.size, 1) ** share
    skin.size = skin.size * wider
    for name in ("plate", "dome", "groove"):
        setattr(skin, name, getattr(skin, name) * wider**0.8)


def _wide(skin, near, chance):
    """Widths of ordinary scales: uneven, as in the recipe, and more even in rows."""
    strict = 0 if skin.rows is None else skin.rows.strict[near]
    size, uneven = skin.size[near], 2 * scales.UNEVEN / scales.TYPICAL * (1 - 0.5 * strict)
    return size * (1 + uneven * ndtri(np.clip(chance, 0.004, 0.996)))


def lay(ground, skin, lines, chosen, broad, rng, seed, rounds=3, say=print):
    """The layout of all scales of a hide, as a scales.Mosaic.

    ground is a scales.Ground, and skin the namespace that scales.py describes. lines are the folds, chosen is a Placed,
    with empty arrays if nothing was chosen, and broad is how wide the large scales usually are. The scales beside folds
    take their random numbers from rng, and the others follow from seed and from their place.

    The large scales that lie at random do not keep away from the chosen ones. Set the skin's dense to 0 round those.
    """
    lines = [line for line in lines if ground.tree.query(line)[0].max() < ELSEWHERE]
    valley = cKDTree(np.vstack(lines)) if lines else None

    def closed(place, width):
        """No large scale lies in a fold."""
        return np.zeros(len(place), bool) if valley is None else valley.query(place)[0] < 0.62 * width

    place, normal, near, width, chance = scales.large(ground, skin, seed + 1, broad, closed)
    found = Placed(place, normal, near, width, np.full(len(place), LARGE), chance, skin.long[near])
    big = Placed(*(np.concatenate(rows) for rows in zip(chosen, found)))
    around = cKDTree(big.place) if len(big.place) else None
    say(f"{len(place)} large scales, {len(chosen.place)} in chosen places")

    def crowded(place):
        """Too close to a large scale, which would then have one at its rim that is only a sliver."""
        if around is None:
            return np.zeros(len(place), bool)
        away, which = around.query(place, k=min(3, len(big.place)), workers=2)
        return (away < 66 / scales.BROAD * big.width[which]).reshape(len(place), -1).any(1)

    held = [np.zeros((0, 3))] * 2 + [np.zeros(0, int), np.zeros((0, 3)), np.zeros(0)]
    if lines:
        held = _beside_folds(ground, skin, lines, rng)
        free = ~crowded(held[0])
        held = [rows[free] for rows in held]
    place, normal, near, chance = ground.sow(scales.SPARE / (scales.ROUND * skin.size**2), seed + 2)
    free = ~crowded(place)
    if valley is not None:
        free &= valley.query(place, workers=2)[0] > 0.86 * skin.size[near]
    place, normal, near, chance = place[free], normal[free], near[free], chance[free]
    say(f"{len(place):,} ordinary scales and {len(held[0]):,} beside folds")

    beside, count = len(held[0]), len(held[0]) + len(place)
    width = np.concatenate([held[4], _wide(skin, near, chance[:, 0]), big.width])
    near = np.concatenate([held[2], near, big.near])
    kind = np.concatenate([np.full(count, ORDINARY), big.kind])
    chance = np.vstack([rng.random((beside, scales.CHANCES)), chance, big.chance])
    rows = [
        np.vstack([held[0], place, big.place]), np.vstack([held[1], normal, big.normal]), skin.size[near], width, kind,
        chance, skin.way[near], np.concatenate([skin.long[near[:count]], big.longer]),
    ]  # fmt: skip
    slide = np.full((len(kind), 3), np.nan)
    slide[:beside] = held[3]
    each = np.interp(skin.size, [6, 20], [18, 40])  # The smallest are felt out with fewer points, to save time.
    del place, normal, near, width, kind, chance  # From here on even() alone holds the scales, to save memory.
    return scales.even(ground, scales.Mosaic(*scales.used_up(rows)), skin, seed + 3, rounds, slide, each)
