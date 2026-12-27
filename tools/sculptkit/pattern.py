"""Patterns that skin is painted with: noise, wrinkles and scales. Lengths are millimeters."""

import re

import numpy as np
from numba import njit, prange
from scipy.spatial import cKDTree

from .surface import normals, step


@njit(cache=True)
def _hash(i, j, k, seed):
    h = (i * 374761393 + j * 668265263 + k * 1274126177 + seed * 951274213) & 0x7FFFFFFF
    h = ((h ^ (h >> 13)) * 1103515245 + 12345) & 0x7FFFFFFF
    return ((h ^ (h >> 16)) & 0xFFFF) / 32767.5 - 1.0


@njit(cache=True, parallel=True, fastmath=True)
def _noise(p, seed):
    out = np.empty(len(p), np.float32)
    for n in prange(len(p)):
        x, y, z = p[n, 0], p[n, 1], p[n, 2]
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
                    total += share * _hash(i + di, j + dj, k + dk, seed)
        out[n] = total
    return out


#: Turns space by 90 degrees round a slanted axis between octaves, so that the grid behind the noise never shows.
_TURN = np.array([[0.00, 0.80, 0.60], [-0.80, 0.36, -0.48], [-0.60, -0.48, 0.64]], np.float32)


def noise(p, size, octaves=1, seed=0, stretch=(1, 1, 1)):
    """Smooth random values around 0, about -0.7 to 0.7, with features of the given size."""
    q = np.asarray(p, np.float32) / (np.asarray(stretch, np.float32) * size)
    total, weight = np.zeros(len(q), np.float32), 0.0
    for o in range(octaves):
        total += _noise(q * 2.0**o + 17.3 * o, seed + 101 * o) * 0.5**o
        weight += 0.5**o
        q = q @ _TURN
    return total / weight


def flat(x, y, size, octaves=1, seed=0):
    """The same noise over the ground."""
    return noise(np.column_stack([x, y, np.zeros_like(x)]), size, octaves, seed)


def wander(p, size, reach, seed=0, octaves=2):
    """Points shifted by smooth noise, to bend a regular pattern."""
    return p + reach * np.column_stack([noise(p, size, octaves, seed + s) for s in (1, 2, 3)])


def wrinkles(p, spacing, across, seed=0, length=4.0, bend=1.5, sharp=3.0):
    """Skin folds from 0 to 1, where 1 is the bottom of a fold. across is the direction the skin gets squeezed in.

    length is how many times longer than their spacing the folds run.
    """
    across = np.asarray(across, float) / np.linalg.norm(across)
    other = np.cross(across, [0.36, 0.48, 0.80] if abs(across[2]) < 0.9 else [1.0, 0.2, 0.0])
    other /= np.linalg.norm(other)
    frame = np.column_stack([across, other, np.cross(across, other)]).astype(np.float32)
    q = wander(np.asarray(p, np.float32), 9 * spacing, bend * spacing, seed) @ frame
    lines = 1 - np.abs(noise(q, 2 * spacing, 2, seed + 7, (1, length, length))) * 3.2
    return np.clip(lines, 0, 1) ** sharp


@njit(cache=True, parallel=True, fastmath=True)
def _along(p, path):
    at = np.empty(len(p), np.float32)
    off = np.empty(len(p), np.float32)
    run = np.zeros(len(path))
    for i in range(1, len(path)):
        run[i] = run[i - 1] + np.sqrt(((path[i] - path[i - 1]) ** 2).sum())
    for n in prange(len(p)):
        best = 1e30
        for i in range(len(path) - 1):
            dx, dy, dz = path[i + 1, 0] - path[i, 0], path[i + 1, 1] - path[i, 1], path[i + 1, 2] - path[i, 2]
            ax, ay, az = p[n, 0] - path[i, 0], p[n, 1] - path[i, 1], p[n, 2] - path[i, 2]
            length = dx * dx + dy * dy + dz * dz + 1e-9
            t = min(max((ax * dx + ay * dy + az * dz) / length, 0.0), 1.0)
            q = (ax - t * dx) ** 2 + (ay - t * dy) ** 2 + (az - t * dz) ** 2
            if q < best:
                best = q
                at[n] = run[i] + t * np.sqrt(length)
        off[n] = np.sqrt(best)
    return at, off


def along(p, path):
    """How far along a path each point lies, and how far from it."""
    return _along(np.asarray(p, np.float64), np.asarray(path, np.float64))


def mix(a, b, t):
    """From a to b as t goes from 0 to 1, for colors or numbers."""
    a, b, t = np.asarray(a, np.float32), np.asarray(b, np.float32), np.asarray(t, np.float32)
    return a + (b - a) * (t[..., None] if max(a.ndim, b.ndim) > 1 or b.shape == (3,) else t)


def color(text):
    """'#7a5c3e' as numbers from 0 to 1."""
    if not re.fullmatch("#[0-9a-fA-F]{6}", text):
        raise ValueError(f"{text!r} is not a color like '#7a5c3e'")
    return np.array([int(text[i : i + 2], 16) / 255 for i in (1, 3, 5)], np.float32)


def shade(tone, stops):
    """Colors along a ramp. stops are (value, color) pairs in rising order."""
    at = np.array([s[0] for s in stops], float)
    colors = np.array([color(s[1]) if isinstance(s[1], str) else s[1] for s in stops], np.float32)
    return np.column_stack([np.interp(tone, at, colors[:, i]) for i in range(3)]).astype(np.float32)


def scatter(v, f, width, rng, rounds=14):
    """Points spread evenly over a mesh, about width(points) apart. Returns the points and their widths."""
    corner = v[f]
    area = np.linalg.norm(np.cross(corner[:, 1] - corner[:, 0], corner[:, 2] - corner[:, 0]), axis=1) / 2
    share = area / (0.87 * width(corner.mean(1)) ** 2)
    pick = rng.choice(len(f), max(int(share.sum()), 1), p=share / share.sum())
    a, b = rng.random((2, len(pick)))
    flip = a + b > 1
    a[flip], b[flip] = 1 - a[flip], 1 - b[flip]
    p = (1 - a - b)[:, None] * corner[pick, 0] + a[:, None] * corner[pick, 1] + b[:, None] * corner[pick, 2]
    ground, normal, size = cKDTree(v), normals(v, f), width(p)
    for turn in range(rounds):
        if turn == rounds - 4:  # Take one out of every pair that is still too close, and let the rest close up.
            pairs = cKDTree(p).query_pairs(0.72 * size.max(), output_type="ndarray")
            apart = np.linalg.norm(p[pairs[:, 0]] - p[pairs[:, 1]], axis=1)
            free = np.ones(len(p), bool)
            for i, j in pairs[apart < 0.36 * (size[pairs[:, 0]] + size[pairs[:, 1]])]:
                free[j] &= not free[i]
            p, size = p[free], size[free]
        distance, near = cKDTree(p).query(p, k=8, workers=-1)
        push = p[:, None] - p[near[:, 1:]]
        gap = np.maximum(distance[:, 1:, None], 1e-6)
        p = p + 0.32 * (push / gap * np.maximum(1.15 * size[:, None, None] - gap, 0)).sum(1) / 2
        _, foot = ground.query(p, workers=-1)
        p -= ((p - v[foot]) * normal[foot]).sum(1, keepdims=True) * normal[foot]
    return p, size


class Mosaic:
    """Scales that tile the skin without gaps. Larger scales take more room from their neighbors."""

    def __init__(self, centers, width, seed=0):
        self.centers, self.width, self.tree = np.asarray(centers, float), np.asarray(width, float), cKDTree(centers)
        self.random = np.random.default_rng(seed).random(len(self.centers)).astype(np.float32)

    def __call__(self, p):
        """For each point: its scale's number, the distance to that scale's border and the direction to its center."""
        p = np.asarray(p, np.float32)
        _, near = self.tree.query(p, k=min(5, len(self.centers)), workers=-1)
        c = self.centers[near].astype(np.float32)
        power = ((p[:, None] - c) ** 2).sum(2) - (0.5 * self.width[near].astype(np.float32)) ** 2
        own = power.argmin(1)[:, None]
        mine = np.take_along_axis(c, own[..., None], 1)
        apart = np.linalg.norm(c - mine, axis=2)
        edge = (power - np.take_along_axis(power, own, 1)) / np.maximum(2 * apart, 1e-6)
        edge[apart < 1e-6] = np.inf
        return near[np.arange(len(p)), own[:, 0]], edge.min(1), mine[:, 0] - p


def dome(edge, width, shoulder=0.4, flat=0.0):
    """Height from 0 at a scale's border to 1 at its middle. flat from 0 to 1 levels the top off."""
    t = np.clip(edge / width, 0, 0.5) * 2
    round_top = 0.35 * step(t, 0.0, shoulder) + 0.65 * (1 - (1 - t) ** 2)
    return round_top + (step(t, 0.0, 0.9 * shoulder) - round_top) * flat
