"""Push the flat pieces of a skin close together in their image.

Blender's own way of doing that leaves half of the image empty when long tapering strips lie beside broad pieces, and
strips.side_by_side() of the kit knows only strips. Here every piece falls onto the ones below it, as in the old game
with the falling blocks, and many orders and turns are tried.
"""

import numpy as np
from numba import njit
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

from sculptkit.atlas import covered

#: So many columns wide the image is at first while the pieces fall. The search tries other widths too.
COLUMNS = 200
#: How many degrees the pieces may lean, beside their four sides, so that tapering ones lie against each other.
LEANS = (-5, -2.5, 0, 2.5, 5)


def _turned(p, angle):
    out = p @ np.array([[np.cos(angle), np.sin(angle)], [-np.sin(angle), np.cos(angle)]])
    return out - out.min(0)


def _hull(corners, wide, gap):
    """The lower and the upper edge of a piece over columns of this width, with half of the gap all round."""
    a, b = corners.reshape(-1, 3, 2), np.roll(corners.reshape(-1, 3, 2), -1, 1)
    p = np.concatenate([a + t * (b - a) for t in np.linspace(0, 1, 6)]).reshape(-1, 2) + gap / 2
    count = int(np.ceil((corners[:, 0].max() + gap) / wide))
    low, high = np.full(count, np.inf), np.full(count, -np.inf)
    for shift in (-gap / 2, 0, gap / 2):
        at = np.clip(((p[:, 0] + shift) / wide).astype(int), 0, count - 1)
        np.minimum.at(low, at, p[:, 1] - gap / 2)
        np.maximum.at(high, at, p[:, 1] + gap / 2)
    return low, high


@njit(cache=True)
def _fall(order, way, columns, start, count, low, high, x, y):
    """Let the pieces fall one after the other, each where it comes to lie lowest. How high they stand at last."""
    ground = np.zeros(columns)
    for i in order:
        a, n = start[i, way[i]], count[i, way[i]]
        if n > columns:
            return np.inf
        best = np.inf
        for left in range(columns - n + 1):
            lie = 0.0
            for k in range(n):
                lie = max(lie, ground[left + k] - low[a + k])
                if lie >= best:
                    break
            if lie < best:
                best, x[i] = lie, left
        y[i] = best
        for k in range(n):
            ground[x[i] + k] = max(ground[x[i] + k], best + high[a + k])
    return ground.max()


@njit(cache=True)
def _search(tries, seed, pieces, ways, columns, wide, start, count, low, high):
    """Try orders, turns and widths of the image, and keep what makes the smallest square."""
    np.random.seed(seed)
    order, way = np.random.permutation(pieces), np.random.randint(0, ways, pieces)
    x, y, now, best = np.zeros(pieces, np.int64), np.zeros(pieces), np.inf, np.inf
    kept = order.copy(), way.copy(), columns
    for t in range(tries):
        one, two, across = order.copy(), way.copy(), columns
        what = np.random.randint(0, 5)
        i, j = np.random.randint(0, pieces), np.random.randint(0, pieces)
        if what < 2:
            one[i], one[j] = one[j], one[i]
        elif what < 4:
            two[i] = np.random.randint(0, ways)
        else:
            across = max(8, columns + np.random.randint(-6, 7))
        tall = _fall(one, two, across, start, count, low, high, x, y)
        side = max(tall, across * wide)
        # At first a worse one is taken now and then, so that the search does not end in the first corner.
        if side < now * (1 + 0.02 * (1 - t / tries) ** 2 * np.random.random() ** 2):
            order, way, columns, now = one, two, across, side
            if side < best:
                best, kept = side, (one.copy(), two.copy(), across)
    return best, kept


def islands(uv):
    """Which triangles lie flat in one piece: a number for each."""
    corner = np.unique(uv.reshape(-1, 2).round(6), axis=0, return_inverse=True)[1].ravel()
    some, count = np.repeat(np.arange(len(uv)), 3), len(uv) + corner.max() + 1
    joined = coo_matrix((np.ones(len(some), bool), (some, len(uv) + corner)), (count, count))
    return connected_components(joined, directed=False)[1][: len(uv)]


def packed(uv, gap=0.002, tries=20000, seeds=4):
    """The pieces of an image pushed together. uv, (triangles, 3, 2), are the pieces lying anywhere, each in its right
    size, and gap is the space between them as a share of the image."""
    label = islands(uv)
    names, pieces = np.unique(label), []
    for name in names:
        p = uv[label == name].reshape(-1, 2).astype(float)
        upright = min(np.linspace(0, np.pi, 90, endpoint=False), key=lambda a: np.ptp(_turned(p, a)[:, 0]))
        pieces.append([_turned(p, upright + np.deg2rad(side + lean)) for side in (0, 90, 180, 270) for lean in LEANS])
    full = np.sqrt(covered(uv))
    wide, gap = 1.2 * full / COLUMNS, 1.2 * full * gap
    hulls = [[_hull(p, wide, gap) for p in piece] for piece in pieces]
    count = np.array([[len(low) for low, _ in piece] for piece in hulls])
    start = np.concatenate([[0], np.cumsum(count)[:-1]]).reshape(count.shape)
    low, high = (np.concatenate([hull[i] for piece in hulls for hull in piece]) for i in (0, 1))
    found = [_search(tries, seed, *count.shape, COLUMNS, wide, start, count, low, high) for seed in range(seeds)]
    side, (order, way, columns) = min(found, key=lambda one: one[0])
    x, y = np.zeros(len(names), np.int64), np.zeros(len(names))
    _fall(order, way, columns, start, count, low, high, x, y)
    out = np.empty_like(uv)
    for i, name in enumerate(names):
        out[label == name] = ((pieces[i][way[i]] + (x[i] * wide + gap / 2, y[i])) / side).reshape(-1, 3, 2)
    return out
