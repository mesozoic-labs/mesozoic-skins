"""Sculpt with distances: simple shapes blend into one field, and the skin is where that field is zero.

Lengths are millimeters at life size: +x forward, +y the animal's left, +z up, the ground at z = 0. Shapes apply in the
order they are added. Give them as they lie on the left. Each is mirrored to the right as well, unless side=1 (only as
it is given) or side=-1 (only its mirror image) is given. Only a volume stays as it is unless side=0 is given. Negative
is inside.
"""

import numpy as np
from numba import njit, prange
from scipy.interpolate import PchipInterpolator, RectBivariateSpline, splev, splprep

ELLIPSOID, TUBE, SWEEP, LOFT, SHEET, VOLUME, BUMP, CREASE, FLOOR = range(9)
# Columns of a shape's row.
KIND, BLEND, CENTER, REACH, ADD, START, COUNT, VALUE, ONLY, PAIR, GRID, ORIGIN = (
    0, 1, 2, 5, 6, 19, 20, 21, 22, 23, 24, 28,
)  # fmt: skip
# For shapes along a path or sheet: the farthest their skin gets from it, and how slowly their distance can grow.
THICK, SLOPE = 24, 25
_WIDTH, _POOL, _BLOCK, _RUN = 32, 11, 32, 16


@njit(cache=True, fastmath=True)
def _smin(a, b, k):
    if k <= 0:
        return min(a, b)
    h = max(k - abs(a - b), 0.0) / k
    return min(a, b) - h * h * k * 0.25


@njit(cache=True, fastmath=True)
def _segment(x, y, z, pool, i):
    """Closest point on one segment of a path: how far along it lies, the offset from it and the distance squared."""
    ax, ay, az = pool[i, 0], pool[i, 1], pool[i, 2]
    dx, dy, dz = pool[i + 1, 0] - ax, pool[i + 1, 1] - ay, pool[i + 1, 2] - az
    length = dx * dx + dy * dy + dz * dz + 1e-12
    t = min(max(((x - ax) * dx + (y - ay) * dy + (z - az) * dz) / length, 0.0), 1.0)
    ox, oy, oz = x - ax - t * dx, y - ay - t * dy, z - az - t * dz
    return t, ox, oy, oz, ox * ox + oy * oy + oz * oz


@njit(cache=True, fastmath=True)
def _triangle(px, py, pz, a, b, c):
    """Closest point on a triangle: the weights of its last two corners and the distance squared."""
    e1x, e1y, e1z = b[0] - a[0], b[1] - a[1], b[2] - a[2]
    e2x, e2y, e2z = c[0] - a[0], c[1] - a[1], c[2] - a[2]
    qx, qy, qz = px - a[0], py - a[1], pz - a[2]
    aa, ab, bb = (
        e1x * e1x + e1y * e1y + e1z * e1z,
        e1x * e2x + e1y * e2y + e1z * e2z,
        e2x * e2x + e2y * e2y + e2z * e2z,
    )
    d, e = e1x * qx + e1y * qy + e1z * qz, e2x * qx + e2y * qy + e2z * qz
    det = aa * bb - ab * ab
    s, t = bb * d - ab * e, aa * e - ab * d
    if det > 1e-12 and s >= 0 and t >= 0 and s + t <= det:
        s, t = s / det, t / det
    else:
        # Outside: the nearest place on one of the three edges.
        u = min(max(d / (aa + 1e-12), 0.0), 1.0)
        s, t = u, 0.0
        best = (qx - u * e1x) ** 2 + (qy - u * e1y) ** 2 + (qz - u * e1z) ** 2
        u = min(max(e / (bb + 1e-12), 0.0), 1.0)
        r = (qx - u * e2x) ** 2 + (qy - u * e2y) ** 2 + (qz - u * e2z) ** 2
        if r < best:
            best, s, t = r, 0.0, u
        fx, fy, fz = e2x - e1x, e2y - e1y, e2z - e1z
        u = ((qx - e1x) * fx + (qy - e1y) * fy + (qz - e1z) * fz) / (fx * fx + fy * fy + fz * fz + 1e-12)
        u = min(max(u, 0.0), 1.0)
        r = (qx - e1x - u * fx) ** 2 + (qy - e1y - u * fy) ** 2 + (qz - e1z - u * fz) ** 2
        if r < best:
            s, t = 1 - u, u
    ox, oy, oz = qx - s * e1x - t * e2x, qy - s * e1y - t * e2y, qz - s * e1z - t * e2z
    return s, t, ox * ox + oy * oy + oz * oz


@njit(cache=True, fastmath=True)
def _squared(side, up, wide, high, n):
    """Distance from a rounded-box outline. n = 2 is an ellipse."""
    if n > 1.99 and n < 2.01:
        rho = np.sqrt((side / wide) ** 2 + (up / high) ** 2)
    else:
        rho = (abs(side / wide) ** n + abs(up / high) ** n) ** (1 / n)
    radius = np.sqrt(side * side + up * up)
    e = radius * (1 - 1 / rho) if rho > 1e-4 else -min(wide, high)
    return e if e > 0 else max(e, -min(wide, high))


@njit(cache=True, fastmath=True)
def _sample(grids, op, x, y, z):
    """A stored distance grid between its samples, and past its edge the distance to it as well."""
    start, step = int(op[GRID]), op[ORIGIN + 3]
    nx, ny, nz = int(op[GRID + 1]), int(op[GRID + 2]), int(op[GRID + 3])
    u, v, w = (x - op[ORIGIN]) / step, (y - op[ORIGIN + 1]) / step, (z - op[ORIGIN + 2]) / step
    cu, cv, cw = min(max(u, 0.0), nx - 1.001), min(max(v, 0.0), ny - 1.001), min(max(w, 0.0), nz - 1.001)
    out = np.sqrt((u - cu) ** 2 + (v - cv) ** 2 + (w - cw) ** 2) * step
    i, j, k = int(cu), int(cv), int(cw)
    a, b, c = cu - i, cv - j, cw - k
    total = 0.0
    for di in range(2):
        for dj in range(2):
            at = start + ((i + di) * ny + j + dj) * nz + k
            share = (a if di else 1 - a) * (b if dj else 1 - b)
            total += share * ((1 - c) * grids[at] + c * grids[at + 1])
    return total + out


@njit(cache=True, fastmath=True)
def _block(block, ops, pool, grids, corners, triangles, runs, d, near):
    n = len(block)
    cx, cy, cz = block[:, 0].mean(), block[:, 1].mean(), block[:, 2].mean()
    spread = 0.0
    for i in range(n):
        spread = max(spread, (block[i, 0] - cx) ** 2 + (block[i, 1] - cy) ** 2 + (block[i, 2] - cz) ** 2)
    spread = np.sqrt(spread)
    d[:] = 1e4
    low = high = 1e4
    for j in range(len(ops)):
        op = ops[j]
        kind, k, add = int(op[KIND]), op[BLEND], op[ADD] > 0
        for turn in range(2):
            flip = 1.0 if turn == 0 else -1.0
            if (turn == 0 and op[ONLY] < 0) or (turn == 1 and (op[ONLY] > 0 or op[PAIR] == 0)):
                continue
            # Skip a shape that is too far from this block to change it.
            mx, my, mz = cx, flip * cy, cz
            away = np.sqrt((mx - op[CENTER]) ** 2 + (my - op[CENTER + 1]) ** 2 + (mz - op[CENTER + 2]) ** 2)
            away -= op[REACH] + spread
            if away > 0:
                if kind == BUMP or kind == CREASE:
                    continue
                if kind != FLOOR and ((add and away > high + k) or (not add and away > -low + k)):
                    continue
            first, count = int(op[START]), int(op[COUNT])
            picked = 0
            if kind == TUBE or kind == SWEEP or kind == CREASE:
                # Only the segments that can hold the closest point of the path.
                best = 1e30
                for i in range(first, first + count - 1):
                    best = min(best, _segment(mx, my, mz, pool, i)[4])
                gap = np.sqrt(best) - spread - op[THICK]
                if gap > 0 and (kind == CREASE or gap * op[SLOPE] > (high if add else -low) + k):
                    continue
                limit = (np.sqrt(best) + 2 * spread + 1e-6) ** 2
                for i in range(first, first + count - 1):
                    if _segment(mx, my, mz, pool, i)[4] <= limit:
                        near[picked] = i
                        picked += 1
            elif kind == SHEET:
                # Each run of triangles has a sphere around it. Measure the most promising run, then keep what can be closer.
                best, lead, gap = 1e30, first, 1e30
                for i in range(first, first + count):
                    c = np.sqrt((mx - runs[i, 0]) ** 2 + (my - runs[i, 1]) ** 2 + (mz - runs[i, 2]) ** 2)
                    gap = min(gap, c - runs[i, 3])
                    if c + runs[i, 3] < best:
                        best, lead = c + runs[i, 3], i
                gap -= spread + op[THICK]
                if gap > 0 and gap > (high if add else -low) + k:
                    continue
                best *= best
                for m in range(int(runs[lead, 4]), int(runs[lead, 5])):
                    f = triangles[m]
                    best = min(best, _triangle(mx, my, mz, corners[f[0]], corners[f[1]], corners[f[2]])[2])
                limit = np.sqrt(best) + 2 * spread + 1e-6
                for i in range(first, first + count):
                    c = np.sqrt((mx - runs[i, 0]) ** 2 + (my - runs[i, 1]) ** 2 + (mz - runs[i, 2]) ** 2) - runs[i, 3]
                    if c > limit:
                        continue
                    for m in range(int(runs[i, 4]), int(runs[i, 5])):
                        f = triangles[m]
                        if _triangle(mx, my, mz, corners[f[0]], corners[f[1]], corners[f[2]])[2] <= limit * limit:
                            near[picked] = m
                            picked += 1
            for p in range(n):
                x, y, z = block[p, 0], flip * block[p, 1], block[p, 2]
                e = 0.0
                if kind == ELLIPSOID:
                    dx, dy, dz = x - op[CENTER], y - op[CENTER + 1], z - op[CENTER + 2]
                    u = (op[7] * dx + op[8] * dy + op[9] * dz) / op[16]
                    v = (op[10] * dx + op[11] * dy + op[12] * dz) / op[17]
                    w = (op[13] * dx + op[14] * dy + op[15] * dz) / op[18]
                    k0 = np.sqrt(u * u + v * v + w * w)
                    u, v, w = u / op[16], v / op[17], w / op[18]
                    k1 = np.sqrt(u * u + v * v + w * w)
                    e = k0 * (k0 - 1) / k1 if k1 > 1e-9 else -min(op[16], op[17], op[18])
                elif kind == TUBE:
                    best, ox, oy, oz, r, s = 1e30, 0.0, 0.0, 0.0, 0.0, 0.0
                    for m in range(picked):
                        i = near[m]
                        t, qx, qy, qz, q = _segment(x, y, z, pool, i)
                        if q < best:
                            best, ox, oy, oz = q, qx, qy, qz
                            r = pool[i, 3] + t * (pool[i + 1, 3] - pool[i, 3])
                            s = pool[i, 4] + t * (pool[i + 1, 4] - pool[i, 4])
                    # The second radius applies along the flattening direction.
                    f = (ox * op[7] + oy * op[8] + oz * op[9]) * (r / max(s, 1e-6) - 1)
                    ox, oy, oz = ox + f * op[7], oy + f * op[8], oz + f * op[9]
                    e = (np.sqrt(ox * ox + oy * oy + oz * oz) - r) * (min(1.0, s / max(r, 1e-6)) if s < r else 1.0)
                elif kind == SWEEP:
                    best, ox, oy, oz, at, part = 1e30, 0.0, 0.0, 0.0, first, 0.0
                    for m in range(picked):
                        t, qx, qy, qz, q = _segment(x, y, z, pool, near[m])
                        if q < best:
                            best, ox, oy, oz, at, part = q, qx, qy, qz, near[m], t
                    # Split the offset into along, sideways and up.
                    tx, ty, tz = (
                        pool[at + 1, 0] - pool[at, 0],
                        pool[at + 1, 1] - pool[at, 1],
                        pool[at + 1, 2] - pool[at, 2],
                    )
                    size = np.sqrt(tx * tx + ty * ty + tz * tz) + 1e-12
                    tx, ty, tz = tx / size, ty / size, tz / size
                    sx = pool[at, 7] + part * (pool[at + 1, 7] - pool[at, 7])
                    sy = pool[at, 8] + part * (pool[at + 1, 8] - pool[at, 8])
                    sz = pool[at, 9] + part * (pool[at + 1, 9] - pool[at, 9])
                    q = sx * tx + sy * ty + sz * tz
                    sx, sy, sz = sx - q * tx, sy - q * ty, sz - q * tz
                    size = np.sqrt(sx * sx + sy * sy + sz * sz) + 1e-12
                    sx, sy, sz = sx / size, sy / size, sz / size
                    along = ox * tx + oy * ty + oz * tz
                    side = ox * sx + oy * sy + oz * sz
                    up = ox * (ty * sz - tz * sy) + oy * (tz * sx - tx * sz) + oz * (tx * sy - ty * sx)
                    wide = pool[at, 3] + part * (pool[at + 1, 3] - pool[at, 3])
                    c = 4 if up > 0 else 5
                    tall = pool[at, c] + part * (pool[at + 1, c] - pool[at, c])
                    e = _squared(side, up, wide, tall, pool[at, 6] + part * (pool[at + 1, 6] - pool[at, 6]))
                    # Past an end the gap to it counts too, and inside the way to the nearer end.
                    size = np.sqrt(
                        (pool[at + 1, 0] - pool[at, 0]) ** 2
                        + (pool[at + 1, 1] - pool[at, 1]) ** 2
                        + (pool[at + 1, 2] - pool[at, 2]) ** 2
                    )
                    if (at == first and part <= 0) or (at == first + count - 2 and part >= 1):
                        e = np.sqrt(max(e, 0.0) ** 2 + along * along)
                    else:
                        run = pool[at, 10] + part * size
                        e = max(e, -run, run - pool[first + count - 1, 10])
                elif kind == LOFT:
                    # Upright sections, evenly spaced: x, center z, half width, half height up and down, squareness.
                    x0, x1 = pool[first, 0], pool[first + count - 1, 0]
                    at = min(max(x, x0), x1)
                    i = first + min(int((at - x0) / (x1 - x0) * (count - 1)), count - 2)
                    t = (at - pool[i, 0]) / (pool[i + 1, 0] - pool[i, 0])
                    up = z - pool[i, 1] - t * (pool[i + 1, 1] - pool[i, 1])
                    c = 3 if up > 0 else 4
                    e = _squared(
                        y,
                        up,
                        pool[i, 2] + t * (pool[i + 1, 2] - pool[i, 2]),
                        pool[i, c] + t * (pool[i + 1, c] - pool[i, c]),
                        pool[i, 5] + t * (pool[i + 1, 5] - pool[i, 5]),
                    )
                    if x != at:
                        e = np.sqrt(max(e, 0.0) ** 2 + (x - at) ** 2)
                    else:
                        e = max(e, x0 - x, x - x1)
                elif kind == SHEET:
                    best, at, part, rest = 1e30, 0, 0.0, 0.0
                    for m in range(picked):
                        f = triangles[near[m]]
                        s, t, q = _triangle(x, y, z, corners[f[0]], corners[f[1]], corners[f[2]])
                        if q < best:
                            best, at, part, rest = q, near[m], s, t
                    # A flat facet lies as far below the true curve as the planes at its corners lie above it. Halfway
                    # between the two is smooth.
                    high_up, half = 0.0, 0.0
                    ox, oy, oz, nx, ny, nz = x, y, z, 0.0, 0.0, 0.0
                    for m in range(3):
                        g = corners[triangles[at, m]]
                        w = (1 - part - rest) if m == 0 else (part if m == 1 else rest)
                        high_up += w * ((x - g[0]) * g[3] + (y - g[1]) * g[4] + (z - g[2]) * g[5])
                        ox, oy, oz = ox - w * g[0], oy - w * g[1], oz - w * g[2]
                        nx, ny, nz = nx + w * g[3], ny + w * g[4], nz + w * g[5]
                        half += w * g[6]
                    size = np.sqrt(nx * nx + ny * ny + nz * nz) + 1e-12
                    q = (ox * nx + oy * ny + oz * nz) / size
                    aside = max(best - q * q, 0.0)
                    e = np.sqrt((0.5 * (high_up / size + q)) ** 2 + aside) - half
                elif kind == VOLUME:
                    e = _sample(grids, op, x, y, z) - op[VALUE]
                elif kind == BUMP:
                    dx, dy, dz = x - op[CENTER], y - op[CENTER + 1], z - op[CENTER + 2]
                    u = (op[7] * dx + op[8] * dy + op[9] * dz) / op[16]
                    v = (op[10] * dx + op[11] * dy + op[12] * dz) / op[17]
                    w = (op[13] * dx + op[14] * dy + op[15] * dz) / op[18]
                    d[p] -= op[VALUE] * np.exp(-(u * u + v * v + w * w))
                    continue
                elif kind == CREASE:
                    best, wide, deep = 1e30, 1.0, 0.0
                    for m in range(picked):
                        i = near[m]
                        t, _, _, _, q = _segment(x, y, z, pool, i)
                        if q < best:
                            best = q
                            wide = pool[i, 3] + t * (pool[i + 1, 3] - pool[i, 3])
                            deep = pool[i, 4] + t * (pool[i + 1, 4] - pool[i, 4])
                    q = best / (wide * wide)
                    # A sharp crease has a pointed bottom, a soft one a round bottom.
                    d[p] += deep * np.exp(-(q if op[VALUE] >= 2 else q ** (0.5 * op[VALUE])))
                    continue
                else:
                    d[p] = -_smin(-d[p], z - op[VALUE], k)
                    continue
                d[p] = _smin(d[p], e, k) if add else -_smin(-d[p], e, k)
            low, high = d.min(), d.max()


@njit(cache=True, parallel=True, fastmath=True)
def _evaluate(points, ops, pool, grids, corners, triangles, runs):
    out = np.empty(len(points))
    most = max(len(pool), len(triangles)) + 1
    batch = 64 * _BLOCK
    for b in prange((len(points) + batch - 1) // batch):
        near = np.empty(most, np.int64)
        for first in range(b * batch, min((b + 1) * batch, len(points)), _BLOCK):
            last = min(first + _BLOCK, len(points))
            _block(points[first:last], ops, pool, grids, corners, triangles, runs, out[first:last], near)
    return out


@njit(cache=True, parallel=True)
def compact(points, cell):
    """A number for each point. Sorted by it, points that follow each other lie close together."""
    low = np.array([points[:, 0].min(), points[:, 1].min(), points[:, 2].min()])
    out = np.empty(len(points), np.int64)
    for i in prange(len(points)):
        code = 0
        for axis in range(3):
            at = int((points[i, axis] - low[axis]) / cell)
            for bit in range(20):
                code |= ((at >> bit) & 1) << (3 * bit + axis)
        out[i] = code
    return out


def rotation(yaw=0.0, pitch=0.0, roll=0.0):
    """Rows are the local x, y and z axes. Degrees. Positive pitch raises the local x axis, positive yaw turns it left."""
    a, b, c = np.deg2rad([yaw, -pitch, roll])
    rz = np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]])
    ry = np.array([[np.cos(b), 0, np.sin(b)], [0, 1, 0], [-np.sin(b), 0, np.cos(b)]])
    rx = np.array([[1, 0, 0], [0, np.cos(c), -np.sin(c)], [0, np.sin(c), np.cos(c)]])
    return (rz @ ry @ rx).T


def smooth_path(points, values, step):
    """A spline through the points, with the values at each point carried along it without overshoot."""
    points, values = np.asarray(points, float), np.asarray(values, float)
    if len(points) == 2:
        return points, values
    chord = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(points, axis=0), axis=1))])
    tck, _ = splprep(points.T, u=chord, s=0, k=min(3, len(points) - 1))
    t = np.linspace(0, chord[-1], max(int(chord[-1] / step), len(points)) + 1)
    return np.array(splev(t, tck)).T, PchipInterpolator(chord, values)(t)


class Field:
    """An ordered list of shapes. grain is the size in mm of the finest detail: paths and steps are sampled to suit it."""

    def __init__(self, grain=1.0):
        self.grain = grain
        self.rows, self.pools, self.used = [], [], 0
        self.grids, self.stored = [np.zeros(1, np.float32)], 1
        self.corners, self.triangles, self.runs = [np.zeros((1, 7))], [np.zeros((1, 3), np.int64)], [np.zeros((1, 6))]
        self._ready = None

    def _row(self, kind, blend, center, reach, add, side, mirror):
        row = np.zeros(_WIDTH)
        row[KIND], row[BLEND], row[CENTER : CENTER + 3], row[REACH] = kind, blend, center, reach
        row[ADD] = 1 if add else -1
        row[ONLY], row[PAIR] = (0, 1) if side == 0 and mirror else (1, 0) if side >= 0 else (-1, 1)
        self.rows.append(row)
        self._ready = None
        return row

    def _pool(self, table):
        padded = np.zeros((len(table), _POOL))
        padded[:, : table.shape[1]] = table
        self.pools.append(padded)
        self.used += len(table)
        return self.used - len(table), len(table)

    def ellipsoid(self, center, radii, blend=20.0, yaw=0, pitch=0, roll=0, cut=False, side=0):
        """A muscle belly or boss. cut=True carves it out instead."""
        mirror = abs(center[1]) > 1e-6 or yaw or roll
        row = self._row(ELLIPSOID, blend, center, max(radii), not cut, side, mirror)
        row[7:16], row[16:19] = rotation(yaw, pitch, roll).ravel(), radii
        return self

    def tube(self, points, radii, blend=20.0, flat=None, flat_axis=(0, 1, 0), cut=False, side=0):
        """A tapering round cord through the points. flat gives a second set of radii along flat_axis."""
        points = np.asarray(points, float)
        both = np.column_stack(
            [np.broadcast_to(radii, len(points)), np.broadcast_to(radii if flat is None else flat, len(points))]
        )
        path, both = smooth_path(points, both, 6 * self.grain)
        center = (path.min(0) + path.max(0)) / 2
        reach = (np.linalg.norm(path - center, axis=1) + both.max(1)).max()
        # A flattened cord blends from farther away along its thin side.
        reach += blend * max((both[:, 0] / both[:, 1]).max() - 1, 0)
        row = self._row(TUBE, blend, center, reach, not cut, side, np.abs(path[:, 1]).max() > 1e-6)
        row[THICK], row[SLOPE] = both.max(), min(1, (both[:, 1] / both[:, 0]).min())
        row[7:10] = np.asarray(flat_axis, float) / np.linalg.norm(flat_axis)
        row[19:21] = self._pool(np.column_stack([path, both]))
        return self

    def sweep(self, points, sections, blend=20.0, sideways=(0, 1, 0), cut=False, side=0):
        """A body along a curved line. Each section is half width, height above the line, depth below it and squareness.

        sideways is the direction of the width, one for all points or one each. Squareness 2 is an ellipse and more is
        boxier. Up is the direction of travel crossed with sideways.
        """
        points = np.asarray(points, float)
        sections = np.asarray(sections, float)
        across = np.broadcast_to(np.asarray(sideways, float), points.shape)
        path, values = smooth_path(points, np.column_stack([sections, across]), 6 * self.grain)
        center = (path.min(0) + path.max(0)) / 2
        size = np.abs(values[:, :3]).max(1) * 1.42
        reach = (np.linalg.norm(path - center, axis=1) + size).max()
        mirror = np.abs(path[:, 1]).max() > 1e-6
        row = self._row(SWEEP, blend, center, reach, not cut, side, mirror)
        row[THICK], row[SLOPE] = size.max(), 1
        run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))])
        row[19:21] = self._pool(np.column_stack([path, values, run]))
        return self

    def loft(self, sections, blend=20.0):
        """A body on the midline from upright sections: x, half width, bottom z, top z, widest z, squareness."""
        s = np.asarray(sorted(map(tuple, sections)), float)
        x = np.linspace(s[0, 0], s[-1, 0], int((s[-1, 0] - s[0, 0]) / (6 * self.grain)) + 2)
        width, low, high, wide, n = (PchipInterpolator(s[:, 0], s[:, c])(x) for c in range(1, 6))
        table = np.column_stack([x, wide, width, high - wide, wide - low, n])
        center = np.array([(x[0] + x[-1]) / 2, 0, (low.min() + high.max()) / 2])
        reach = np.linalg.norm([(x[-1] - x[0]) / 2, width.max(), (high.max() - low.min()) / 2])
        row = self._row(LOFT, blend, center, reach, True, 0, False)
        row[19:21] = self._pool(table)
        return self

    def sheet(self, grid, thickness, blend=20.0, cut=False, side=0, smooth=True, spacing=None):
        """A thin curved sheet through a grid of points, shape (rows, columns, 3), such as a frill, a fin or a web.

        thickness is the full thickness, one for all points or one each. Its edge is rounded.
        """
        grid = np.asarray(grid, float)
        rows, columns = grid.shape[:2]
        thickness = np.broadcast_to(np.asarray(thickness, float), (rows, columns))
        if smooth:
            spacing = spacing or 16 * self.grain
            u = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(grid, axis=0), axis=2).max(1))])
            v = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(grid, axis=1), axis=2).max(0))])
            fine_u = np.linspace(0, u[-1], max(int(u[-1] / spacing), rows) + 1)
            fine_v = np.linspace(0, v[-1], max(int(v[-1] / spacing), columns) + 1)
            order = {"kx": min(3, rows - 1), "ky": min(3, columns - 1)}
            grid = np.stack([RectBivariateSpline(u, v, grid[..., i], **order)(fine_u, fine_v) for i in range(3)], -1)
            thickness = RectBivariateSpline(u, v, thickness, kx=1, ky=1)(fine_u, fine_v)
            rows, columns = grid.shape[:2]
        i = np.arange(rows * columns).reshape(rows, columns)
        a, b, c, d = i[:-1, :-1].ravel(), i[1:, :-1].ravel(), i[1:, 1:].ravel(), i[:-1, 1:].ravel()
        faces = np.stack([np.column_stack([a, b, c]), np.column_stack([a, c, d])], 1).reshape(-1, 3)
        return self.plate(grid.reshape(-1, 3), faces, thickness.ravel(), blend, cut, side)

    def plate(self, vertices, faces, thickness, blend=20.0, cut=False, side=0):
        """A sheet of any outline, from triangles."""
        v, f = np.asarray(vertices, float), np.asarray(faces, np.int64)
        half = np.broadcast_to(np.asarray(thickness, float), len(v)) / 2
        cross = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
        normal = np.zeros_like(v)
        for i in range(3):
            np.add.at(normal, f[:, i], cross)
        normal /= np.maximum(np.linalg.norm(normal, axis=1, keepdims=True), 1e-12)
        # Sort the triangles so that each run of them is a compact patch.
        f = f[np.argsort(compact(v[f].mean(1), 4 * self.grain), kind="stable")]
        before = sum(map(len, self.triangles)), sum(map(len, self.corners)), sum(map(len, self.runs))
        runs = []
        for start in range(0, len(f), _RUN):
            part = v[f[start : start + _RUN]].reshape(-1, 3)
            at = (part.min(0) + part.max(0)) / 2
            last = before[0] + min(start + _RUN, len(f))
            runs.append((*at, np.linalg.norm(part - at, axis=1).max(), before[0] + start, last))
        center = (v.min(0) + v.max(0)) / 2
        reach = (np.linalg.norm(v - center, axis=1) + half).max()
        row = self._row(SHEET, blend, center, reach, not cut, side, np.abs(v[:, 1]).max() > 1e-6)
        row[START], row[COUNT], row[THICK] = before[2], len(runs), half.max()
        self.corners.append(np.column_stack([v, normal, half]))
        self.triangles.append(f + before[1])
        self.runs.append(np.array(runs))
        return self

    def volume(self, distance, origin, spacing, grow=0.0, blend=20.0, cut=False, side=1):
        """A stored distance grid in mm, such as a scanned bone. grow adds that much flesh all round.

        It is not mirrored unless side=0 is given, because a scan mostly holds both sides already.
        """
        distance = np.asarray(distance, np.float32)
        shape = np.array(distance.shape)
        origin = np.asarray(origin, float)
        size = (shape - 1) * spacing
        row = self._row(VOLUME, blend, origin + size / 2, np.linalg.norm(size) / 2 + max(grow, 0), not cut, side, True)
        row[VALUE], row[GRID], row[GRID + 1 : GRID + 4] = grow, self.stored, shape
        row[ORIGIN : ORIGIN + 3], row[ORIGIN + 3] = origin, spacing
        self.grids.append(distance.ravel())
        self.stored += distance.size
        return self

    def bump(self, center, radii, height, yaw=0, pitch=0, roll=0, side=0):
        """Swell (or, with a negative height, hollow) the surface near a point by a soft mound."""
        mirror = abs(center[1]) > 1e-6 or yaw or roll
        row = self._row(BUMP, 0, center, 3 * max(radii), True, side, mirror)
        row[7:16], row[16:19], row[VALUE] = rotation(yaw, pitch, roll).ravel(), radii, height
        return self

    def crease(self, points, width, depth, side=0, sharp=0.0):
        """A groove along a path, with half its width and its depth at each point. A negative depth raises a ridge.

        The half width counts from the path to where 0.37 of the depth is left, so the whole groove looks about twice as
        wide as this number or more.

        sharp from 0 to 1 turns the round bottom of the groove into a pointed one. Only a groove that is much shallower
        than wide gets its full depth.
        """
        points = np.asarray(points, float)
        both = np.column_stack([np.broadcast_to(width, len(points)), np.broadcast_to(depth, len(points))])
        path, both = smooth_path(points, both, 4 * self.grain)
        center = (path.min(0) + path.max(0)) / 2
        reach = (np.linalg.norm(path - center, axis=1) + (3 + 4 * sharp) * both[:, 0]).max()
        row = self._row(CREASE, 0, center, reach, True, side, np.abs(path[:, 1]).max() > 1e-6)
        row[VALUE], row[THICK] = 2 - sharp, (3 + 4 * sharp) * both[:, 0].max()
        row[19:21] = self._pool(np.column_stack([path, both]))
        return self

    def floor(self, z, blend=4.0):
        """Flatten everything below z, as weight does to a sole."""
        self._row(FLOOR, blend, (0, 0, 0), 1e9, True, 1, False)[VALUE] = z
        return self

    def __call__(self, points):
        if self._ready is None:
            pool = np.vstack(self.pools) if self.pools else np.zeros((1, _POOL))
            sheets = (np.vstack(part) for part in (self.corners, self.triangles, self.runs))
            self._ready = np.array(self.rows), pool, np.concatenate(self.grids), *sheets
        points = np.ascontiguousarray(points, dtype=np.float64)
        if len(points) < 100:
            return _evaluate(points, *self._ready)
        # Points that are close together go into the same block, which then needs only a few of the shapes.
        order = np.argsort(compact(points, 4 * self.grain))
        out = np.empty(len(points))
        out[order] = _evaluate(points[order], *self._ready)
        return out

    def gradient(self, points):
        """Four samples at the corners of a tetrahedron."""
        total, step = np.zeros((len(points), 3)), 0.5 * self.grain
        for corner in ((1, -1, -1), (-1, -1, 1), (-1, 1, -1), (1, 1, 1)):
            corner = np.array(corner, float)
            total += self(points + step * corner)[:, None] * corner
        return total / (4 * step)

    def normal(self, points):
        g = self.gradient(points)
        return g / np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-9)

    def project(self, points, height=0.0, rounds=4, limit=None):
        """Slide points along the gradient until they lie at a height above the surface: one for all, or one each."""
        points = np.array(points, float)
        limit = limit or 4 * self.grain
        for _ in range(rounds):
            d, g = self(points) - height, self.gradient(points)
            move = (d / np.maximum((g * g).sum(1), 0.05))[:, None] * g
            length = np.linalg.norm(move, axis=1, keepdims=True)
            points -= move * np.minimum(1, limit / np.maximum(length, 1e-9))
        return points

    def edge(self, point, direction, reach=400.0):
        """The outermost surface point met when looking back along direction, for placing details. See trace()."""
        return self.trace([point], direction, reach=reach)[0]

    def trace(self, points, direction, sink=0.0, reach=400.0):
        """Drop a path onto the surface along a direction (one, or one per point), optionally sinking it below.

        The direction leads out of the body. The surface is looked for on the way back, from reach mm outside each
        point to reach mm inside it, and the first one met counts.
        """
        points = np.asarray(points, float)
        direction = np.broadcast_to(np.asarray(direction, float), points.shape)
        direction = direction / np.linalg.norm(direction, axis=1, keepdims=True)
        # March inward in coarse steps, then again in fine steps across the first crossing.
        coarse = 4 * self.grain
        steps = np.arange(reach, -reach, -coarse)
        t = np.broadcast_to(steps, (len(points), len(steps)))
        for fine in (False, True):
            inside = self((points[:, None] + t[..., None] * direction[:, None]).reshape(-1, 3)).reshape(t.shape) < 0
            if not inside.any(1).all():
                missed = np.flatnonzero(~inside.any(1))[0]
                raise ValueError(f"No surface along {direction[missed]} from {points[missed]}")
            first = np.take_along_axis(t, inside.argmax(1)[:, None], 1)
            if not fine:
                t = first + np.linspace(coarse, 0, 41)
        return points + (first - sink) * direction
