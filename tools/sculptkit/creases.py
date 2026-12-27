"""Patterns of soft skin: wrinkles that follow lines over it, fine grain, round spots such as color cells, uneven rings.

Soft skin folds along lines that flow round whatever is in their way. An animal says for every vertex of its skin which
way they run there. Noise that is smeared out along these lines gives folds that split, join and end as real ones do.
Lengths are in mm. For skin that is squeezed in one direction everywhere take `pattern.wrinkles`, which needs no lines.
"""

import numpy as np
from numba import njit, prange
from scipy.spatial import cKDTree

from .surface import step

#: The size of the noise behind the wrinkles, as a share of how far apart they are meant to be. Its waves are about two
#: of its cells long, and only the deeper ones make a wrinkle. Counted on a finished skin. The second number is for
#: wrinkles that are drawn apart, as on an outspread fin, and for the rings round an eye.
CLOSE, CLOSER = 0.42, 0.35
#: How many steps to either side a line can be followed. Each is 0.4 times as long as the noise is wide.
STEPS = 16, 19, 24, 30


def _unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def past(offset, half, along):
    """How water would flow past a pillar with an oval section, as unit vectors: offset holds two coordinates from its
    middle, half its half axes and along the way of the stream far from it. For lines that part round an eye or the root
    of a fin."""
    r = offset / half
    square = np.maximum((r**2).sum(-1, keepdims=True), 1e-6)
    stream = _unit(along / half)
    flow = stream + (stream - 2 * (stream * r).sum(-1, keepdims=True) * r / square) / np.maximum(square, 1)
    # Right on the edge the water only runs along it.
    round_it = np.stack([-r[..., 1], r[..., 0]], -1) / np.sqrt(square)
    round_it *= np.sign((round_it * stream).sum(-1, keepdims=True) + 1e-9)
    return _unit((flow + (round_it - flow) * (square < 1.02)) * half)


@njit(cache=True, fastmath=True)
def _hash(i, j, k, seed):
    h = (i * 374761393 + j * 668265263 + k * 1274126177 + seed * 951274213) & 0x7FFFFFFF
    h = ((h ^ (h >> 13)) * 1103515245 + 12345) & 0x7FFFFFFF
    return h ^ (h >> 16)


@njit(cache=True, fastmath=True)
def _value(x, y, z, seed):
    """Smooth random values around 0 that go up and down about once per unit of length, without slower changes in
    between."""
    i, j, k = int(np.floor(x)), int(np.floor(y)), int(np.floor(z))
    u, v, w = x - i, y - j, z - k
    a, b, c = (
        u * u * u * (u * (u * 6 - 15) + 10),
        v * v * v * (v * (v * 6 - 15) + 10),
        w * w * w * (w * (w * 6 - 15) + 10),
    )
    total = 0.0
    for dk in range(2):
        for dj in range(2):
            for di in range(2):
                share = (a if di else 1 - a) * (b if dj else 1 - b) * (c if dk else 1 - c)
                # Each corner has a slope of its own, one of twelve.
                h = _hash(i + di, j + dj, k + dk, seed) % 12
                p, q, r = u - di, v - dj, w - dk
                one, two = (p, q) if h < 4 else ((p, r) if h < 8 else (q, r))
                total += share * ((one if h & 1 else -one) + (two if h & 2 else -two))
    return total


@njit(cache=True, fastmath=True)
def _way(grid, x, y, z):
    """The direction at a place given in cells of the grid."""
    i = min(max(int(x), 0), grid.shape[0] - 2)
    j = min(max(int(y), 0), grid.shape[1] - 2)
    k = min(max(int(z), 0), grid.shape[2] - 2)
    u, v, w = x - i, y - j, z - k
    dx, dy, dz = 0.0, 0.0, 0.0
    for di in range(2):
        for dj in range(2):
            for dk in range(2):
                share = (u if di else 1 - u) * (v if dj else 1 - v) * (w if dk else 1 - w)
                dx += share * grid[i + di, j + dj, k + dk, 0]
                dy += share * grid[i + di, j + dj, k + dk, 1]
                dz += share * grid[i + di, j + dj, k + dk, 2]
    long = np.sqrt(dx * dx + dy * dy + dz * dz) + 1e-9
    return dx / long, dy / long, dz / long


@njit(cache=True, parallel=True, fastmath=True)
def _smeared(p, grid, low, cell, size, steps, stride, seed):
    out = np.empty(len(p), np.float32)
    turn = np.array([[0.36, 0.48, 0.80], [-0.80, 0.60, 0.0], [-0.48, -0.64, 0.60]])
    for n in prange(len(p)):
        total, weight = 0.0, 0.0
        for side in (-1.0, 1.0):
            x, y, z = p[n, 0], p[n, 1], p[n, 2]
            for s in range(steps + 1):
                if s:
                    dx, dy, dz = _way(grid, (x - low[0]) / cell, (y - low[1]) / cell, (z - low[2]) / cell)
                    x, y, z = x + side * stride * dx, y + side * stride * dy, z + side * stride * dz
                elif side > 0:
                    continue
                share = 0.5 + 0.5 * np.cos(np.pi * s / (steps + 1))
                a = (turn[0, 0] * x + turn[0, 1] * y + turn[0, 2] * z) / size
                b = (turn[1, 0] * x + turn[1, 1] * y + turn[1, 2] * z) / size
                c = (turn[2, 0] * x + turn[2, 1] * y + turn[2, 2] * z) / size
                total += share * _value(a, b, c, seed)
                weight += share * share
        out[n] = total / np.sqrt(weight)
    return out


def _filled(v, f, way, apart):
    """More points on the long triangles, until none lies farther than apart from the next one, and the way of the lines
    there."""
    corners, spots, ways = v[f], [v], [way]
    parts = np.ceil(np.linalg.norm(corners - np.roll(corners, 1, 1), axis=2).max(1) / apart).astype(int)
    for count in range(2, parts.max() + 1):
        own = f[parts == count]
        for i, j in np.ndindex(count + 1, count + 1):
            share = np.array([i, j, count - i - j]) / count
            if len(own) and 0 <= share.min() and share.max() < 1:
                spots.append(np.tensordot(v[own], share, (1, 0)))
                ways.append(np.tensordot(way[own], share, (1, 0)))
    return np.vstack(spots), _unit(np.vstack(ways))


class Lines:
    """Patterns that follow the lines of the skin.

    way has a unit vector along the skin for each vertex. It is kept in cells of cell mm, 12 bytes for each one in the
    box round the whole animal. They have to be small enough to show how the lines bend.
    """

    def __init__(self, v, f, way, cell):
        some = v[:: max(len(v) // 20000, 1)].astype(np.float32)
        v, way = _filled(v, f, way, 1.6 * cell)
        self.cell, self.low = cell, v.min(0) - 3 * cell
        shape = np.ceil((v.max(0) - self.low) / cell).astype(int) + 4
        grid = np.zeros((*shape, 3), np.float32)
        cells = np.round((v - self.low) / cell).astype(int)
        close = np.zeros(shape, bool)
        for i in range(-2, 3):
            for j in range(-2, 3):
                for k in range(-2, 3):
                    close[tuple((cells + (i, j, k)).T)] = True
        spots = np.argwhere(close)
        gap, near = cKDTree(v).query(spots * cell + self.low, k=6, workers=2)
        share = 1 / (gap + 0.3 * cell) ** 2
        grid[tuple(spots.T)] = (way[near] * share[..., None]).sum(1)
        self.grid = grid
        # What the values have to be divided by for a spread of 1.
        self.spread = {n: float(self._raw(some, 1.2 * cell, n, 1).std()) for n in STEPS}

    def _raw(self, p, size, steps, seed):
        return _smeared(p, self.grid, self.low, self.cell, size, steps, 0.4 * size, seed)

    def smear(self, p, size, seed, steps=16):
        """Random values with a spread of 1 that change over size mm across the lines, and slowly along them. steps is
        one of STEPS: more of them make longer strands."""
        return self._raw(np.asarray(p, np.float32), size, steps, seed) / self.spread[steps]

    def folds(self, p, spacing, seed, steps=19, wide=1.0, start=-0.3, close=CLOSE):
        """Wrinkles about spacing mm apart. Returns how deep in a groove each point lies, from 0 to 1. The ridges
        between are broad and round. A groove is narrow and runs out thin at both ends, or into another one."""
        return groove(self.smear(p, close * spacing, seed, steps), wide, start)


def groove(value, wide=1.0, start=-0.3):
    """From random values with a spread of 1 to grooves: only values below start make one."""
    return step((start - value) / (1.6 * wide))


@njit(cache=True, parallel=True, fastmath=True)
def bumps(p, seed):
    """Smooth random values around 0 with a spread of about 0.27 that go up and down about once per unit of length."""
    out = np.empty(len(p), np.float32)
    for n in prange(len(p)):
        out[n] = _value(p[n, 0], p[n, 1], p[n, 2], seed)
    return out


def grain(p, size, seed=0):
    """Smooth random values with a spread of 1 that change over size mm. Fine or repeated patterns of `pattern.noise`
    show the grid behind it, and these do not."""
    turn = np.array([[0.36, 0.48, 0.80], [-0.80, 0.60, 0.0], [-0.48, -0.64, 0.60]], np.float32)
    return bumps(np.asarray(p, np.float32) @ turn / size, seed) / 0.27


@njit(cache=True, parallel=True, fastmath=True)
def _dots(p, density, seed):
    out = np.zeros(len(p), np.float32)
    for n in prange(len(p)):
        x, y, z = p[n, 0], p[n, 1], p[n, 2]
        i, j, k = int(np.floor(x)), int(np.floor(y)), int(np.floor(z))
        best = 0.0
        for di in range(-1, 2):
            for dj in range(-1, 2):
                for dk in range(-1, 2):
                    h = _hash(i + di, j + dj, k + dk, seed)
                    if (h & 255) / 255.0 > density[n]:
                        continue
                    a, b, c = ((h >> 8) & 127) / 127.0, ((h >> 15) & 127) / 127.0, ((h >> 22) & 127) / 127.0
                    gap = np.sqrt((i + di + a - x) ** 2 + (j + dj + b - y) ** 2 + (k + dk + c - z) ** 2)
                    wide = 0.22 + 0.30 * ((h >> 5) & 31) / 31.0
                    best = max(best, min(max(1.5 * (1 - gap / wide), 0.0), 1.0))
        out[n] = best
    return out


def dots(p, size, density, seed=0):
    """Round spots strewn at random: 1 in the middle of a spot, 0 between them.

    Where the density is 1, a square with sides of size mm holds 0.6 of them on average, and where it is lower, that
    much less. They are 0.2 to 1.1 times size wide, most of them 0.6. For more of them take several seeds.
    """
    return _dots(np.asarray(p, np.float32) / size, np.asarray(density, np.float32), seed)


def wavy(turn, rng, orders, falling=1.0):
    """Smooth random values round a circle, or along anything else that turn counts from 0 to 2 pi: waves that go round
    so many times as orders say, the finer ones weaker. With falling=0.5 it draws what horns.uneven() does."""
    out = np.zeros_like(turn)
    for n in orders:
        out += rng.normal(0, 1) * np.cos(n * turn + rng.uniform(0, 6.3)) / n**falling
    return out
