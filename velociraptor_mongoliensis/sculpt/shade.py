"""How much of the sky each place on the animal sees past the feathers and folds around it.

MuJoCo and the website draw no soft shadows, so skin.py paints them. About 300,000 places look around in 14 directions
each. So the rays walk through a grid of small boxes that know which triangles they hold.
"""

import numpy as np
from numba import njit, prange

BOX = 3.0  # Millimeters.


@njit(cache=True)
def _fill(low, high, shape, first, held):
    """List the triangles in each box. With held empty it only counts them, into first."""
    counting = len(held) == 0
    for t in range(len(low)):
        for i in range(low[t, 0], high[t, 0] + 1):
            for j in range(low[t, 1], high[t, 1] + 1):
                for k in range(low[t, 2], high[t, 2] + 1):
                    box = (i * shape[1] + j) * shape[2] + k
                    if counting:
                        first[box + 1] += 1
                    else:
                        held[first[box]] = t
                        first[box] += 1


@njit(cache=True, fastmath=True)
def _hit(a, e1, e2, o, d):
    """How far along the ray o + s * d the triangle lies, or a large number."""
    px, py, pz = d[1] * e2[2] - d[2] * e2[1], d[2] * e2[0] - d[0] * e2[2], d[0] * e2[1] - d[1] * e2[0]
    det = e1[0] * px + e1[1] * py + e1[2] * pz
    if abs(det) < 1e-9:
        return 1e9
    x, y, z = o[0] - a[0], o[1] - a[1], o[2] - a[2]
    u = (x * px + y * py + z * pz) / det
    if u < 0 or u > 1:
        return 1e9
    qx, qy, qz = y * e1[2] - z * e1[1], z * e1[0] - x * e1[2], x * e1[1] - y * e1[0]
    v = (d[0] * qx + d[1] * qy + d[2] * qz) / det
    if v < 0 or u + v > 1:
        return 1e9
    s = (e2[0] * qx + e2[1] * qy + e2[2] * qz) / det
    return s if s > 1e-4 else 1e9


@njit(cache=True, parallel=True, fastmath=True)
def _look(origin, way, reach, corner, first, held, low, shape):
    """How far each ray gets, up to reach."""
    out = np.empty(len(origin), np.float32)
    a, e1, e2 = corner[:, 0], corner[:, 1] - corner[:, 0], corner[:, 2] - corner[:, 0]
    for n in prange(len(origin)):
        o, d = origin[n], way[n]
        box, to, step, gain = np.empty(3, np.int64), np.empty(3), np.empty(3, np.int64), np.empty(3)
        for c in range(3):
            q = (o[c] - low[c]) / BOX
            box[c] = int(np.floor(q))
            step[c] = 1 if d[c] > 0 else -1
            gain[c] = BOX / abs(d[c]) if abs(d[c]) > 1e-12 else 1e12
            to[c] = (box[c] + 1 - q if d[c] > 0 else q - box[c]) * gain[c]
        best, gone = reach, 0.0
        while gone < best:
            if 0 <= box[0] < shape[0] and 0 <= box[1] < shape[1] and 0 <= box[2] < shape[2]:
                at = (box[0] * shape[1] + box[1]) * shape[2] + box[2]
                for t in held[first[at] : first[at + 1]]:
                    s = _hit(a[t], e1[t], e2[t], o, d)
                    if s < best:
                        best = s
            c = 0 if to[0] <= to[1] and to[0] <= to[2] else 1 if to[1] <= to[2] else 2
            gone = to[c]
            box[c] += step[c]
            to[c] += gain[c]
        out[n] = best
    return out


class Surroundings:
    """Everything that can stand in the way of light."""

    def __init__(self, v, f):
        self.corner = np.asarray(v, float)[f]
        low, high = self.corner.min(1), self.corner.max(1)
        self.low = low.min(0) - 1
        low, high = (((a - self.low) / BOX).astype(np.int64) for a in (low, high))
        self.shape = high.max(0) + 1
        first = np.zeros(self.shape.prod() + 1, np.int32)
        _fill(low, high, self.shape, first, first[:0])
        self.first = np.cumsum(first, dtype=np.int32)
        self.held = np.empty(self.first[-1], np.int32)
        _fill(low, high, self.shape, self.first[:-1].copy(), self.held)

    def openness(self, points, normals, reach=26.0, rays=14, lift=0.35, seed=3):
        """How much of the sky places see past what lies close to them, from 0 to 1. What is far away does not count."""
        rng = np.random.default_rng(seed)
        # Directions spread evenly over the half sphere, more toward the middle, turned at random for each place.
        k = np.arange(rays) + 0.5
        up, turn = np.sqrt(1 - k / rays * 0.96), np.pi * (1 + 5**0.5) * k
        across = np.sqrt(1 - up**2)
        side = np.cross(normals, np.where(np.abs(normals[:, 2:]) < 0.8, [[0.0, 0.0, 1.0]], [[1.0, 0.0, 0.0]]))
        side /= np.maximum(np.linalg.norm(side, axis=1, keepdims=True), 1e-9)
        other = np.cross(normals, side)
        spin = rng.uniform(0, 2 * np.pi, len(points))
        start, seen = np.asarray(points + lift * normals, float), np.zeros(len(points))
        for i in range(rays):
            around = np.cos(turn[i] + spin)[:, None] * side + np.sin(turn[i] + spin)[:, None] * other
            way = np.asarray(up[i] * normals + across[i] * around, float)
            seen += (_look(start, way, reach, self.corner, self.first, self.held, self.low, self.shape) / reach) ** 1.2
        return (seen / rays).astype(np.float32)
