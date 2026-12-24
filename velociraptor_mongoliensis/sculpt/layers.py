"""Order among the feathers of the coat: where two would pass through each other, both are bent apart a little."""

import numpy as np
from numba import njit
from scipy.sparse import coo_matrix, identity
from scipy.sparse.linalg import cg
from scipy.spatial import cKDTree

from sculptkit import feathers

#: How far apart two feathers lie at least, in millimetres and as a share of the smaller one's width.
CLEAR, SHARE = 0.10, 0.012

#: How far a feather may be bent up and down, in millimetres and in addition for each millimetre of its length.
MOST = np.array([[0.7, 0.020], [0.5, 0.013]])

#: How readily a feather is lifted, leans over, bends along its shaft, arches across, and twists.
EASE = np.ones(5)


@njit(cache=True)
def _met(p, up, sample, samples, f, faces, near, nears, middle, far, reach):
    """Where feathers lie over each other, seen along their normals.

    sample holds three points for each place that is looked at, samples, faces and nears say where those of each feather
    begin, middle and far how much room each takes. Returns for each meeting the place, the triangle over or under it,
    where in the triangle, and the gap.
    """
    met, where = [], []
    for a in range(len(up)):
        nx, ny, nz = up[a]
        for i in range(samples[a], samples[a + 1]):
            i0, i1, i2 = sample[i]
            x = (p[i0, 0] + p[i1, 0] + p[i2, 0]) / 3
            y = (p[i0, 1] + p[i1, 1] + p[i2, 1]) / 3
            z = (p[i0, 2] + p[i1, 2] + p[i2, 2]) / 3
            for j in range(nears[a], nears[a + 1]):
                b = near[j]
                away = (x - middle[b, 0]) ** 2 + (y - middle[b, 1]) ** 2 + (z - middle[b, 2]) ** 2
                if away > (far[b] + reach) ** 2:
                    continue
                for k in range(faces[b], faces[b + 1]):
                    o, r, t = f[k]
                    ex, ey, ez = p[r, 0] - p[o, 0], p[r, 1] - p[o, 1], p[r, 2] - p[o, 2]
                    gx, gy, gz = p[t, 0] - p[o, 0], p[t, 1] - p[o, 1], p[t, 2] - p[o, 2]
                    dx, dy, dz = x - p[o, 0], y - p[o, 1], z - p[o, 2]
                    # Cramer's rule, with the normal as the third side of the box that the triangle's sides span.
                    hx, hy, hz = ny * gz - nz * gy, nz * gx - nx * gz, nx * gy - ny * gx
                    area = -(ex * hx + ey * hy + ez * hz)
                    if abs(area) < 1e-6:
                        continue
                    u = -(dx * hx + dy * hy + dz * hz) / area
                    if u < 0 or u > 1:
                        continue
                    cx, cy, cz = ey * dz - ez * dy, ez * dx - ex * dz, ex * dy - ey * dx
                    w = (nx * cx + ny * cy + nz * cz) / area
                    if w < 0 or u + w > 1:
                        continue
                    gap = (u * ex + w * gx - dx) * nx + (u * ey + w * gy - dy) * ny + (u * ez + w * gz - dz) * nz
                    if abs(gap) < reach:
                        met.append(i)
                        met.append(k)
                        where.append(u)
                        where.append(w)
                        where.append(gap)
                        break
    return np.array(met).reshape(-1, 2), np.array(where).reshape(-1, 3)


@njit(cache=True)
def _parted(bend, a, b, way_a, way_b, gap, over, clear, ease, soft, rounds):
    """Bend feathers a and b apart where they lie on the wrong side of each other or too close, as little as it takes.

    bend holds how much each feather is bent in each way, way_a and way_b what one unit of it does at the meeting. over
    is 1 where b belongs over a and -1 where it belongs under it. The larger soft, the more they yield instead.
    """
    push = np.zeros(len(a))
    for _ in range(rounds):
        for i in range(len(a)):
            now, total = gap[i], soft
            for m in range(len(ease)):
                now += way_b[i, m] * bend[b[i], m] - way_a[i, m] * bend[a[i], m]
                total += ease[m] * (way_a[i, m] ** 2 + way_b[i, m] ** 2)
            # A push that others have made needless is taken back.
            more = max((clear[i] - over[i] * now - soft * push[i]) / total, -push[i])
            if more == 0:
                continue
            push[i] += more
            for m in range(len(ease)):
                bend[a[i], m] -= over[i] * more * ease[m] * way_a[i, m]
                bend[b[i], m] += over[i] * more * ease[m] * way_b[i, m]


def _ranked(a, b, gap, count):
    """One order for all feathers, so that no three lie over each other in a circle. The highest rank lies on top.

    gap says how high b lies over a at each of their meetings. The ranks are the heights that fit all gaps best.
    """
    rows = np.repeat(np.arange(len(a)), 2)
    each = coo_matrix((np.tile([-1.0, 1.0], len(a)), (rows, np.column_stack([a, b]).ravel())), (len(a), count)).tocsr()
    return cg(each.T @ each + 1e-3 * identity(count), each.T @ np.clip(gap, -1.0, 1.0), rtol=1e-6)[0]


def parted(kinds, below=(), soft=0.1, reach=3.0, turns=3, rounds=40):
    """Settle for each two feathers which one lies on top, and bend them apart where they would pass through each other.

    Feathers in front lie over those behind them, neighbors as most of their common area says. Each is bent smoothly as
    a whole and stays where it is at its root. The larger soft, the less they move and the more of them still touch.
    below holds meshes of feathers that do not give way and that all kinds have to lie on: points, triangles and the
    number of each point's feather.
    """
    p, f, owner = feathers.merged([(k.points, k.faces) for k in kinds])
    moved, free = owner[-1] + 1, len(p)
    for points, triangles, number in below:
        f = np.vstack([f, triangles + len(p)])
        p, owner = np.vstack([p, points]), np.concatenate([owner, number + owner[-1] + 1])
    count, sheet = owner[-1] + 1, owner[f[:, 0]]
    faces = np.searchsorted(sheet, np.arange(count + 1))
    x, s = (np.concatenate([getattr(k, name).ravel() for k in kinds]) for name in ("across", "along"))
    ways = np.zeros((len(p), len(EASE)))
    ways[:free] = _ways(x, s)
    width = np.concatenate([k.width for k in kinds])
    normal = np.cross(p[f[:, 1]] - p[f[:, 0]], p[f[:, 2]] - p[f[:, 0]])
    up = np.column_stack([np.bincount(sheet, normal[:, i], count) for i in range(3)])
    up /= np.maximum(np.linalg.norm(up, axis=1, keepdims=True), 1e-9)
    # Look at the points themselves and at the middle of each triangle, but not at the hidden roots.
    s = np.concatenate([s, np.ones(len(p) - free)])
    sample = np.vstack([np.repeat(np.flatnonzero(s > 0.2), 3).reshape(-1, 3), f[s[f].mean(1) > 0.2]])
    sample = sample[np.argsort(owner[sample[:, 0]], kind="stable")]
    samples = np.searchsorted(owner[sample[:, 0]], np.arange(count + 1))
    middle = np.column_stack([np.bincount(owner, p[:, i], count) for i in range(3)]) / np.bincount(owner)[:, None]
    far = np.zeros(count)
    np.maximum.at(far, owner, np.linalg.norm(p - middle[owner], axis=1))
    near, nears = _near(middle, far, up, moved)
    # The ends of each feather stay between two limits, as if one more that does not move lay over it and under it.
    length = np.concatenate([k.length for k in kinds])
    own = np.tile(np.repeat(np.arange(moved), 3), 2)
    ends = np.tile(_ways(np.array([-0.8, 0.0, 0.8]), np.array([0.85, 1.0, 0.85])), (2 * moved, 1))
    limit = np.concatenate([np.repeat(sign * (a + b * length), 3) for sign, (a, b) in zip((1, -1), MOST)])
    rank, bend = None, np.zeros((count + 1, len(EASE)))
    for _ in range(turns):
        met, where = _met(p, up, sample, samples, f, faces, near, nears, middle, far, reach)
        (i, k), (u, w, gap) = met.T, where.T
        a, b = owner[sample[i, 0]], sheet[k]
        way_a = ways[sample[i]].mean(1)
        way_b = (np.stack([1 - u - w, u, w], 1)[:, :, None] * ways[f[k]]).sum(1)
        if rank is None:
            rank = _ranked(a, b, gap, count)
        over = np.where((rank[b] > rank[a]) & (b < moved) | (a >= moved), 1.0, -1.0)
        smaller = np.minimum(width[np.where(a < moved, a, b)], width[np.where(b < moved, b, a)])
        clear = np.minimum(CLEAR, SHARE * smaller)
        # The gaps hold what the feathers are bent already. Without it they are those of the feathers as they grew.
        for m in range(len(EASE)):
            gap = gap + way_a[:, m] * bend[a, m] - way_b[:, m] * bend[b, m]
        rows = [(a, own), (b, np.full(len(own), count)), (way_a, ends), (way_b, 0 * ends), (gap, limit)]
        rows += [(over, np.sign(limit)), (clear, 0 * limit)]
        order = np.random.default_rng(0).permutation(len(a) + len(own))
        new = np.zeros_like(bend)
        _parted(new, *(np.concatenate(row)[order] for row in rows), EASE, soft, rounds)
        p += (ways * (new - bend)[owner]).sum(1)[:, None] * up[owner]
        bend = new
    start = 0
    for kind in kinds:
        n = kind.points.shape[0] * kind.points.shape[1]
        kind.points = p[start : start + n].reshape(kind.points.shape)
        start += n


def _ways(x, s):
    """How far places across and along a feather move for each of the ways to bend it. The root stays where it is."""
    return s[:, None] * np.column_stack([np.ones_like(x), x, 2 * s - 1, x * x - 1 / 3, x * (2 * s - 1)])


def _near(middle, far, up, moved):
    """The neighbors of each feather that face the same way, one after another, and where those of each begin.

    Of two neighbors at least one is among those that may give way, the first ones.
    """
    out = []
    for i, near in enumerate(cKDTree(middle).query_ball_point(middle, far + np.minimum(1.6 * far + 8, far.max()))):
        near = np.array(near)
        near = near[(near != i) & (np.minimum(near, i) < moved)]
        near = near[up[near] @ up[i] > 0.5]
        out.append(near[np.linalg.norm(middle[near] - middle[i], axis=1) < far[near] + far[i]])
    return np.concatenate(out).astype(np.int64), np.cumsum([0] + [len(n) for n in out])
