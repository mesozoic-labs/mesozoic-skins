"""Which way the wrinkles of the skin run, and the wrinkles themselves.

Skin full of jelly folds along lines that flow round whatever is in their way. They run from the mantle to the arms, part round
the eyes and the roots of the fins, fan out over the fins and follow the arms to the rim of the web. Noise that is smeared out
along these lines gives folds that split, join and end as real ones do.
"""

import numpy as np
from numba import njit, prange
from scipy.spatial import cKDTree

import adult
import body
import fins
import skeleton
from sculptkit import surface
from sculptkit.surface import step

#: Size of the cells that hold the direction of the lines, in mm.
CELL = 25.0
#: The size of the noise behind the wrinkles, as a share of how far apart they are meant to be. Its waves are about two of its cells
#: long, and only the deeper ones make a wrinkle. Counted on the finished skin. The second number is for wrinkles that are drawn
#: apart, over the outer part of the fins, and for the rings round the eyes.
CLOSE, CLOSER = 0.42, 0.35


def _unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def _past(offset, half, along):
    """How water would flow past a pillar with an oval section: offset holds two coordinates from its middle, half its half axes
    and along the way of the stream far from it."""
    r = offset / half
    square = np.maximum((r**2).sum(-1, keepdims=True), 1e-6)
    stream = _unit(along / half)
    flow = stream + (stream - 2 * (stream * r).sum(-1, keepdims=True) * r / square) / np.maximum(square, 1)
    # Right on the edge the water only runs along it.
    round_it = np.stack([-r[..., 1], r[..., 0]], -1) / np.sqrt(square)
    round_it *= np.sign((round_it * stream).sum(-1, keepdims=True) + 1e-9)
    return _unit((flow + (round_it - flow) * (square < 1.02)) * half)


def ways(v, f, part, far, inside, normal):
    """The direction of the wrinkles at each vertex of the skin, as unit vectors along it."""
    x, y, z = v.T
    way = np.tile([-1.0, 0.0, 0.0], (len(v), 1))
    web = part >= 0
    for k, arm in enumerate(skeleton.arms().values()):
        line = _unit(np.gradient(arm.point, axis=0))
        for unit in (k, (k - 1) % len(skeleton.ARMS)):  # The bays on both sides of this arm.
            own = part == unit
            way[own] += np.stack([np.interp(far[own], arm.along, line[:, i]) for i in range(3)], -1)
    way = _unit(way)

    skin = ~web & ~inside
    # Round the eyes, and in long lines past the roots of the fins.
    root = np.array([skeleton.TIP - adult.mm("fin", "root_back"), adult.mm("fin", "root_height")])
    for middle, half, reach in (
        (skeleton.EYE[[0, 2]], adult.mm("eye", "opening") / 2 + 12, 420.0),
        (root, np.array([0.55 * adult.mm("fin", "root_length"), 80.0]), 700.0),
    ):
        offset = v[:, [0, 2]] - middle
        near = skin * step(np.abs(y), 220, 330) * (1 - step(np.linalg.norm(offset, axis=1), 0.5 * reach, reach))
        flow = _past(offset, half, np.array([-1.0, 0.0]))
        way = _unit(way + near[:, None] * (np.stack([flow[:, 0], 0 * x, flow[:, 1]], -1) - way))
    # Over the fins they fan out from the root and meet the rim squarely.
    line, _ = fins._outline()
    base, out, _ = fins._axes()
    flat = np.column_stack([x, np.abs(y)])
    reached, foot = cKDTree(line).query(flat)
    fan = _unit(flat - (base - 0.75 * out))
    fan = _unit(fan + 0.9 * (1 - step(reached, 20, 330))[:, None] * _unit(line[foot] - flat) * (reached > 4)[:, None])
    fan = np.column_stack([fan[:, 0], fan[:, 1] * np.sign(y), 0 * x])
    way = _unit(way + (step(np.abs(y), 590, 700) * ((part < -1) | skin))[:, None] * (fan - way))
    # Round the mouth they lead away from it.
    away = v - skeleton.MOUTH
    lead = _unit(np.column_stack([0 * x, y, z]) + 0.02 * way)
    near = (inside & ~web) | (inside & (np.linalg.norm(away, axis=1) < 420))
    way = _unit(way + (near * (1 - step(np.linalg.norm(away, axis=1), 160, 420)))[:, None] * (lead - way))
    # Along the funnel.
    path, wide, _ = body.funnel()
    gap, _ = surface.from_segments(v, path[:-1], path[1:])
    own = skin & (gap.min(1) < 1.35 * wide.max()) & (z < -340)
    way[own] = _unit(np.diff(path, axis=0))[gap.argmin(1)][own]

    graph = surface.neighbors(f, len(v))
    for _ in range(4):
        way = 0.4 * way + 0.6 * (graph @ way)
        way = _unit(way - (way * normal).sum(1, keepdims=True) * normal)
    return way


@njit(cache=True, fastmath=True)
def _hash(i, j, k, seed):
    h = (i * 374761393 + j * 668265263 + k * 1274126177 + seed * 951274213) & 0x7FFFFFFF
    h = ((h ^ (h >> 13)) * 1103515245 + 12345) & 0x7FFFFFFF
    return h ^ (h >> 16)


@njit(cache=True, fastmath=True)
def _value(x, y, z, seed):
    """Smooth random values around 0 that go up and down about once per unit of length, without slower changes in between."""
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


def _filled(v, f, way, apart=40.0):
    """More points on the long triangles, until none lies farther than apart from the next one, and the way of the lines there."""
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
    """Patterns that follow the lines of the skin."""

    def __init__(self, v, f, way):
        some = v[:: max(len(v) // 20000, 1)].astype(np.float32)
        v, way = _filled(v, f, way)
        self.low = v.min(0) - 3 * CELL
        shape = np.ceil((v.max(0) - self.low) / CELL).astype(int) + 4
        grid = np.zeros((*shape, 3), np.float32)
        cells = np.round((v - self.low) / CELL).astype(int)
        close = np.zeros(shape, bool)
        for i in range(-2, 3):
            for j in range(-2, 3):
                for k in range(-2, 3):
                    close[tuple((cells + (i, j, k)).T)] = True
        spots = np.argwhere(close)
        gap, near = cKDTree(v).query(spots * CELL + self.low, k=6, workers=2)
        share = 1 / (gap + 0.3 * CELL) ** 2
        grid[tuple(spots.T)] = (way[near] * share[..., None]).sum(1)
        self.grid = grid
        # What the values have to be divided by for a spread of 1.
        self.spread = {n: float(self._raw(some, 30.0, n, 1).std()) for n in (16, 19, 24, 30)}

    def _raw(self, p, size, steps, seed):
        return _smeared(p, self.grid, self.low, CELL, size, steps, 0.4 * size, seed)

    def smear(self, p, size, seed, steps=16):
        """Random values with a spread of 1 that change over size mm across the lines, and slowly along them."""
        return self._raw(np.asarray(p, np.float32), size, steps, seed) / self.spread[steps]

    def folds(self, p, spacing, seed, steps=19, wide=1.0, start=-0.3, close=CLOSE):
        """Wrinkles about spacing mm apart. Returns how deep in a groove each point lies, from 0 to 1. The ridges between are
        broad and round. A groove is narrow and runs out thin at both ends, or into another one."""
        return groove(self.smear(p, close * spacing, seed, steps), wide, start)


def groove(value, wide=1.0, start=-0.3):
    """From random values with a spread of 1 to grooves: only values below start make one."""
    deep = np.clip((start - value) / (1.6 * wide), 0, 1)
    return deep * deep * (3 - 2 * deep)


def rings(p, seed):
    """Round each eye the skin lies in rings that come and go. For each point: how far outside the opening it lies in mm, how deep
    it lies in a fine and in a deep groove from 0 to 1, and which share of their full depth they have there."""
    side = np.where(p[:, 1] > 0, 1.0, -1.0)
    half = adult.mm("eye", "opening") / 2
    offset = p[:, [0, 2]] - skeleton.EYE[[0, 2]]
    r = np.linalg.norm(offset / half, axis=1)
    away = np.linalg.norm(offset, axis=1) * (1 - 1 / np.maximum(r, 1e-6))
    away = np.where(np.abs(p[:, 1]) > 250, away, 1e4)
    turn = np.arctan2(offset[:, 1] / half[1], offset[:, 0] / half[0])
    out = [away]
    near = away < 330
    for (spacing, _), more in zip((adult.mm("relief", "eye_fine"), adult.mm("relief", "eye_deep")), (0, 50)):
        # Along the rings the values change slowly. They run on a circle, so that no seam shows where the angle starts again.
        reach = 0.9 + 0.4 * np.minimum(away[near], 200) / 100
        c, s = reach * np.cos(turn[near]), reach * np.sin(turn[near])
        q = np.column_stack([away[near] / (CLOSER * spacing) + 7.3 * side[near], c, s]).astype(np.float32)
        q[:, 0] += 1.1 * _noise(np.column_stack([0.1 * q[:, 0], 0.8 * c, 0.8 * s]).astype(np.float32), seed + more + 5)
        deep = np.zeros(len(p), np.float32)
        deep[near] = groove(_noise(q, seed + more) / 0.27, 0.9)
        out.append(deep)
    fade = step(away, 1, 12) * (1 - step(away, 70, 250))
    return (*out, fade)


@njit(cache=True, parallel=True, fastmath=True)
def _noise(p, seed):
    out = np.empty(len(p), np.float32)
    for n in prange(len(p)):
        out[n] = _value(p[n, 0], p[n, 1], p[n, 2], seed)
    return out


def grain(p, size, seed=0):
    """Smooth random values with a spread of 1, for patterns so fine that the grid behind other noise would show."""
    turn = np.array([[0.36, 0.48, 0.80], [-0.80, 0.60, 0.0], [-0.48, -0.64, 0.60]], np.float32)
    return _noise(np.asarray(p, np.float32) @ turn / size, seed) / 0.27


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
    """Round spots strewn at random, about size mm apart where the density is 1: 1 in the middle of a spot, 0 between them."""
    return _dots(np.asarray(p, np.float32) / size, np.asarray(density, np.float32), seed)
