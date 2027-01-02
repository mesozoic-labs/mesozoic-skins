"""A mesh whose triangles follow the sculpted form. All lengths are in mm.

surface.carve() lays one even grid through the field and halves the edges that are too long for their place. That is
quick and does for previews and for smooth forms. An animal with fine forms on a large body needs carve() of this
module: an edge is also split where its middle leaves the sculpted surface, edges that cut across a fold are turned to
run along it, and where triangles are smaller than anybody needs they are merged again.
"""

import numpy as np
from numba import njit
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

from . import surface


class Solid:
    """The distance in mm to a closed mesh, below 0 inside it: along the normal of its nearest place.

    apart tells how close together the places lie that stand for the triangles.
    """

    def __init__(self, v, f, apart=3.0):
        corners = v[f]
        normal = np.cross(corners[:, 1] - corners[:, 0], corners[:, 2] - corners[:, 0])
        normal /= np.maximum(np.linalg.norm(normal, axis=1, keepdims=True), 1e-9)
        long = np.linalg.norm(corners - np.roll(corners, 1, axis=1), axis=2).max(1)
        count = np.maximum(np.ceil(long / apart), 1).astype(int)
        places, own = [], []
        for n in np.unique(count):
            some = np.flatnonzero(count == n)
            i, j = np.mgrid[0:n, 0:n].reshape(2, -1)
            low, high = i + j < n, i + j < n - 1  # The middles of n x n equal parts of a triangle.
            share = np.concatenate([np.stack([i, j], 1)[low] + 1 / 3, np.stack([i, j], 1)[high] + 2 / 3]) / n
            share = np.column_stack([1 - share.sum(1), share])
            places.append(np.einsum("pc,tcx->tpx", share, corners[some]).reshape(-1, 3))
            own.append(np.repeat(some, n * n))
        self.places, self.normals, self.apart = np.vstack(places), normal[np.concatenate(own)], apart
        self.tree = cKDTree(self.places)

    def __call__(self, points):
        away, near = self.tree.query(points, workers=2)
        along = ((points - self.places[near]) * self.normals[near]).sum(1)
        return np.where(along < 0, -1.0, 1.0) * np.maximum(np.abs(along), away - self.apart)


@njit(cache=True)
def _fit(v, n, a, b, c):
    """How well a triangle faces the way the surface does at its corners (1 is perfectly), and its smallest angle."""
    p, q, r = v[a], v[b], v[c]
    face = np.cross(q - p, r - p)
    true = n[a] + n[b] + n[c]
    size = np.sqrt((face**2).sum()) * np.sqrt((true**2).sum())
    long = np.array([((q - r) ** 2).sum(), ((r - p) ** 2).sum(), ((p - q) ** 2).sum()])
    least = 1e9
    for i in range(3):
        one, two = long[(i + 1) % 3], long[(i + 2) % 3]
        cos = (one + two - long[i]) / max(2 * np.sqrt(one * two), 1e-12)
        least = min(least, np.arccos(min(max(cos, -1.0), 1.0)))
    return (face * true).sum() / max(size, 1e-12), least


def edges(f, count):
    """The inner edges: their ends, the corners opposite on either side, and the two triangles. Also all edges as keys.

    crossing.edges() is enough if only the ends are wanted.
    """
    ends = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]])
    other, own = np.concatenate([f[:, 2], f[:, 0], f[:, 1]]), np.tile(np.arange(len(f)), 3)
    key = ends.min(1) * count + ends.max(1)
    order = np.argsort(key, kind="stable")
    key = key[order]
    twice = np.flatnonzero(key[1:] == key[:-1])
    i, j = order[twice], order[twice + 1]
    return np.column_stack([ends[i], other[i], other[j], own[i], own[j]]), key


@njit(cache=True)
def _gains(v, n, rows):
    """How much better two neighboring triangles would lie if they shared their other diagonal."""
    out = np.full(len(rows), -1.0)
    for k in range(len(rows)):
        a, b, c, d = rows[k, 0], rows[k, 1], rows[k, 2], rows[k, 3]
        if c == d:
            continue
        one, two, three, four = _fit(v, n, a, b, c), _fit(v, n, b, a, d), _fit(v, n, a, d, c), _fit(v, n, d, b, c)
        old, new = min(one[0], two[0]), min(three[0], four[0])
        angle = min(three[1], four[1])
        if angle > 0.14 and new > old - 0.02:
            out[k] = new - old + 0.15 * (angle - min(one[1], two[1]))
    return out


@njit(cache=True)
def _turned(f, rows, order, count):
    """Turn the edges in this order, no triangle twice."""
    used, made, done = np.zeros(len(f), np.bool_), {np.int64(-1)}, 0
    for k in order:
        a, b, c, d, x, y = rows[k]
        key = min(c, d) * count + max(c, d)
        if used[x] or used[y] or key in made:
            continue
        used[x] = used[y] = True
        made.add(key)
        f[x] = np.array([a, d, c])
        f[y] = np.array([d, b, c])
        done += 1
    return done


def flip(v, f, n, passes=8):
    """Turn edges until the triangles face the way the surface does. n is the surface's direction at each vertex."""
    f = f.copy()
    for _ in range(passes):
        rows, key = edges(f, len(v))
        gain = _gains(v, n, rows)
        across = rows[:, 2:4].min(1) * len(v) + rows[:, 2:4].max(1)
        ok = np.flatnonzero((gain > 0.02) & ~np.isin(across, key))
        if not _turned(f, rows, ok[np.argsort(-gain[ok])], len(v)):
            break
    return f


@njit(cache=True)
def _merged(v, n, f, start, around, rows, order, size, error):
    """Merge the ends of short edges in this order. Returns where each vertex goes. v and n change in place."""
    goes, still = np.arange(len(v)), np.ones(len(v), np.bool_)
    beside = np.zeros(len(v), np.int64)
    for turn, k in enumerate(order):
        a, b = rows[k, 0], rows[k, 1]
        if not (still[a] and still[b]):
            continue
        ring = np.concatenate((around[start[a] : start[a + 1]], around[start[b] : start[b + 1]]))
        # The two may share only the two triangles beside the edge, or the skin would grow together elsewhere.
        shared = 0
        for t in around[start[a] : start[a + 1]]:
            for m in range(3):
                beside[f[t, m]] = turn + 1
        beside[a] = 0
        for t in around[start[b] : start[b + 1]]:
            for m in range(3):
                if beside[f[t, m]] == turn + 1 and f[t, m] != b:
                    shared += 1
                    beside[f[t, m]] = 0
        if shared != 2:
            continue
        here, where = 0.5 * (v[a] + v[b]), n[a] + n[b]
        where /= max(np.sqrt((where**2).sum()), 1e-9)
        old_a, old_b, dir_a, dir_b = v[a].copy(), v[b].copy(), n[a].copy(), n[b].copy()
        v[a], v[b], n[a], n[b] = here, here, where, where
        good = True
        for t in ring:
            p, q, r = f[t]
            if (p == a or q == a or r == a) and (p == b or q == b or r == b):
                continue
            lies, angle = _fit(v, n, p, q, r)
            if lies < 0.8 or angle < 0.3:
                good = False
            for m in range(3):
                c = f[t, m]
                if c == a or c == b:
                    continue
                gap = v[c] - here
                # An edge leaves a round surface by about an eighth of its length times the turn between its ends.
                # Merged edges may use 0.6 of the error, so that the next round does not split them again.
                if (gap**2).sum() > (1.25 * size[c]) ** 2 or abs((gap * (n[c] - where)).sum()) > 8 * 0.6 * error[c]:
                    good = False
            if not good:
                break
        if not good:
            v[a], v[b], n[a], n[b] = old_a, old_b, dir_a, dir_b
            continue
        goes[b] = a
        for t in ring:
            for m in range(3):
                still[f[t, m]] = False
    return goes


def merge(v, f, n, size, error, *more, passes=6):
    """Merge edges that are far shorter than size, where the triangles then still follow the surface within error mm.

    size and error are given for each vertex, and so is more: there a merged vertex gets the mean of the two before.
    Returns vertices, triangles, and what is left of n, size, error and more.
    """
    v, n, more = v.copy(), n.copy(), [values.copy() for values in more]
    for _ in range(passes):
        rows, _ = edges(f, len(v))
        long = np.linalg.norm(v[rows[:, 0]] - v[rows[:, 1]], axis=1)
        ok = np.flatnonzero(long < 0.66 * np.minimum(size[rows[:, 0]], size[rows[:, 1]]))
        order = ok[np.argsort(long[ok])]
        corner = f.ravel()
        around = np.argsort(corner, kind="stable") // 3
        start = np.concatenate([[0], np.cumsum(np.bincount(corner, minlength=len(v)))])
        goes = _merged(v, n, f, start, around, rows, order, size, error)
        gone = goes != np.arange(len(v))
        for values in more:
            values[goes[gone]] = 0.5 * (values[goes[gone]] + values[gone])
        f = goes[f]
        f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 2] != f[:, 0])]
        v, f, n, size, error, *more = surface.keep(v, f, ~gone, n, size, error, *more)
        if gone.sum() < 0.002 * len(v):
            break
    return v, f, n, size, error, *more


def _direction(field, v):
    n = field.gradient(v)
    steep = np.linalg.norm(n, axis=1)
    return n / np.maximum(steep, 1e-9)[:, None], np.maximum(steep, 0.3)


@njit(cache=True)
def _lies(v, f, n, some):
    out = np.empty(len(some))
    for i, t in enumerate(some):
        out[i] = _fit(v, n, f[t, 0], f[t, 1], f[t, 2])[0]
    return out


def settle(field, v, f, n, moving=None, rounds=3, still=1):
    """Even out the triangles without leaving the surface, as surface.relax() does, but only round some vertices.

    A triangle that is folded already may move as long as it does not get worse. Otherwise it would stay folded.
    Returns the vertices and the directions of the surface there.
    """
    v, n = v.copy(), n.copy()
    if moving is None:
        moving = np.ones(len(v), bool)
    some, own = np.flatnonzero(moving), np.flatnonzero(moving[f].any(1))
    if not len(some):
        return v, n
    graph, most = surface.neighbors(f, len(v))[some], 2 * field.grain
    for turn in range(rounds + still):
        n[some], steep = _direction(field, v[some])
        move = np.clip(field(v[some]) / steep, -most, most)[:, None] * -n[some]
        if turn < rounds:
            pull = graph @ v - v[some]
            move += 0.5 * (pull - (pull * n[some]).sum(1, keepdims=True) * n[some])
        trial, before = v.copy(), _lies(v, f, n, own)
        trial[some] += move
        for _ in range(6):
            now = _lies(trial, f, n, own)
            bad = (now < 0.35) & (now < before)
            if not bad.any():
                break
            stuck = np.zeros(len(v), bool)
            stuck[f[own[bad]].ravel()] = True
            trial[stuck] = 0.5 * (trial[stuck] + v[stuck])
        v = trial
    return v, n


def _near(f, count, chosen, rings=2):
    """The chosen vertices and those up to some rings of triangles round them."""
    corner = np.repeat(np.arange(len(f)), 3)
    lies = coo_matrix((np.ones(len(corner), np.float32), (corner, f.ravel())), shape=(len(f), count)).tocsr()
    for _ in range(rings):
        chosen = (lies.T @ (lies @ chosen.astype(np.float32) > 0).astype(np.float32)) > 0
    return chosen


def mend(field, v, f, n, rounds=12):
    """Smooth the few spots that have crumpled. settle() leaves them, because every small step first makes them worse.

    Each spot is drawn even and laid on the surface again, by no more than 4 mm in each round. It is kept that way only
    if fewer triangles face wrongly then.
    """
    lies = _lies(v, f, n, np.arange(len(f)))
    bad = np.zeros(len(v), bool)
    bad[f[lies < 0.8].ravel()] = True
    chosen = _near(f, len(v), bad)
    some = np.flatnonzero(chosen)
    if not len(some):
        return v, f, n
    smooth, turned, graph = v.copy(), n.copy(), surface.neighbors(f, len(v))[some]
    for _ in range(rounds):
        smooth[some] += 0.6 * (graph @ smooth - smooth[some])
        turned[some], steep = _direction(field, smooth[some])
        smooth[some] -= np.clip(field(smooth[some]) / steep, -4, 4)[:, None] * turned[some]
    turned[some] = _direction(field, smooth[some])[0]
    own = np.flatnonzero(chosen[f].any(1))
    spot = connected_components(graph[:, some], directed=False)[1]
    at = np.zeros(len(v), int)
    at[some] = spot
    first = np.where(chosen[f[own]], f[own], -1).max(1)  # One of the chosen corners of each triangle.
    count = [
        np.bincount(at[first], _lies(*mesh, own) < 0.7, spot.max() + 1) for mesh in ((v, f, n), (smooth, f, turned))
    ]
    better = some[(count[1] < count[0])[spot]]
    v, n = v.copy(), n.copy()
    v[better], n[better] = smooth[better], turned[better]
    return v, flip(v, f, n), n


def split(field, v, f, size, error, shortest, moved):
    """Halve the edges that are too long for their place, or longer than shortest and off the surface by error.

    size and error are functions of points. Only edges with a vertex that has moved are looked at: the others were found
    good before. An edge that leaves the surface by less than 0.1 mm is always good. Returns the vertices, the triangles
    and which vertices are new.
    """
    ends = np.stack([f, np.roll(f, -1, axis=1)], -1)
    pairs, back = np.unique(np.sort(ends, -1).reshape(-1, 2), axis=0, return_inverse=True)
    marks, look = np.zeros(len(pairs), bool), np.flatnonzero(moved[pairs].any(1))
    middle, long = v[pairs[look]].mean(1), np.linalg.norm(v[pairs[look, 0]] - v[pairs[look, 1]], axis=1)
    marks[look] = long > 1.4 * size(middle)
    rest = np.flatnonzero(~marks[look] & (long > shortest))
    off = np.abs(field(middle[rest]))
    rest, off = rest[off > 0.1], off[off > 0.1]
    off /= _direction(field, middle[rest])[1]
    marks[look[rest]] = off > error(middle[rest])
    if not marks.any():
        return v, f, np.zeros(len(v), bool)
    cut, out = surface.halved(f, marks[back.ravel()].reshape(-1, 3), len(v))
    new = np.zeros(len(v) + len(cut), bool)
    new[len(v) :] = True
    return np.vstack([v, v[np.array(cut)].mean(1)]), np.array(out), new


def section(v, f, axis, at):
    """The points where the edges of a mesh cross the plane that lies at at mm along the axis 0, 1 or 2."""
    ends = np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]])
    a, b = v[ends[:, 0]], v[ends[:, 1]]
    crosses = (a[:, axis] > at) != (b[:, axis] > at)
    a, b = a[crosses], b[crosses]
    return a + ((at - a[:, axis]) / (b[:, axis] - a[:, axis]))[:, None] * (b - a)


def cut(v, f, side):
    """Cut a mesh along the line where side, a number for each vertex, is 0. It may be infinite far from that line.

    Returns the vertices, the triangles, and which of these lie above 0.
    """
    side, middle = np.clip(side, -99.0, 99.0), np.clip(side, -99.0, 99.0)[f].sum(1)
    ends = np.unique(np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), axis=1), axis=0)

    def crossing(pairs):
        pairs = pairs[side[pairs[:, 0]] * side[pairs[:, 1]] < 0]
        way = side[pairs[:, 0]] / (side[pairs[:, 0]] - side[pairs[:, 1]])
        return pairs, way, v[pairs[:, 0]] + way[:, None] * (v[pairs[:, 1]] - v[pairs[:, 0]])

    # A vertex close to the line moves onto it. Otherwise tiny triangles would arise.
    pairs, way, places = crossing(np.vstack([ends, ends[:, ::-1]]))
    order = np.argsort(way)
    moved, first = np.unique(pairs[order[way[order] < 0.2], 0], return_index=True)
    v = v.copy()
    v[moved], side[moved] = places[order[first]], 0
    pairs, _, places = crossing(ends)
    new = np.arange(len(v), len(v) + len(pairs))
    count, v = len(v), np.vstack([v, places])
    keys = pairs[:, 0] * count + pairs[:, 1]

    def between(a, b):
        return new[np.searchsorted(keys, np.minimum(a, b) * count + np.maximum(a, b))]

    sign = np.sign(side[f]).astype(int)
    across, zero = (sign.min(1) < 0) & (sign.max(1) > 0), (sign == 0).any(1)
    out, above = [f[~across]], [np.where(sign.any(1), sign.sum(1), middle)[~across] > 0]
    for has in (True, False):  # The line runs through a corner and the side opposite, or it cuts one corner off.
        some = across & (zero == has)
        lone = (sign[some] == (0 if has else -sign[some].sum(1, keepdims=True))).argmax(1)
        a, b, c = (f[some][np.arange(len(lone)), (lone + k) % 3] for k in range(3))
        if has:
            p = between(b, c)
            made = ((a, b, p), b), ((a, p, c), c)
        else:
            p, q = between(a, b), between(a, c)
            made = ((a, p, q), a), ((p, b, c), b), ((p, c, q), b)
        for corners, own in made:
            out.append(np.column_stack(corners))
            above.append(side[own] > 0)
    return v, np.vstack(out), np.concatenate(above)


def _open(f):
    """The edges that only one triangle has, as pairs of vertices in the order in which it names them."""
    ends = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]])
    many = ends.max() + 1
    return ends[~np.isin(ends[:, 0] * many + ends[:, 1], ends[:, 1] * many + ends[:, 0])]


def _borders(f):
    """The open borders of a mesh, each as a ring of vertices in the order in which its triangles name them.

    surface.loops() finds the same rings and is the one to use elsewhere. It begins them at other vertices, and that
    would lay the triangles between two boxes in another way.
    """
    after, out = dict(_open(f).tolist()), []
    while after:
        ring = list(after.popitem())
        while ring[-1] != ring[0]:
            ring.append(after.pop(ring[-1]))
        out.append(np.array(ring[:-1]))
    return out


def thin(v, f, size, error, *more):
    """Merge the short edges of a finished mesh. Its open borders stay as they are, so that it fits its neighbor."""
    size = np.full(len(v), float(size))
    size[_open(f)] = 0
    v, f, _, _, _, *more = merge(v, f, surface.normals(v, f), size, np.full(len(v), float(error)), *more)
    return v, f, *more


def unfold(v, f, limit=90.0, passes=12):
    """Smooth the spots where triangles lie folded over each other, as at the narrow end of a slit. Nothing else moves.

    An edge counts as folded when it is bent by more than limit degrees.
    """
    v, rows, fixed = v.copy(), edges(f, len(v))[0], _open(f)
    for _ in range(passes):
        normal = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
        normal /= np.maximum(np.linalg.norm(normal, axis=1), 1e-9)[:, None]
        folded = (normal[rows[:, 4]] * normal[rows[:, 5]]).sum(1) < np.cos(np.deg2rad(limit))
        if not folded.any():
            break
        chosen = np.zeros(len(v), bool)
        chosen[rows[folded, :4]] = True
        chosen = _near(f, len(v), chosen, rings=1)
        chosen[fixed] = False
        some = np.flatnonzero(chosen)
        graph = surface.neighbors(f, len(v))[some]
        for _ in range(3):  # No more than needed, or a slit would fill up.
            v[some] += 0.5 * (graph @ v - v[some])
    return v


def _bridge(v, a, b):
    """Triangles from one open border to another that lies opposite, always across the shorter diagonal."""
    b = b[::-1]
    b = np.roll(b, -np.linalg.norm(v[b] - v[a[0]], axis=1).argmin())
    a, b = np.append(a, a[0]), np.append(b, b[0])
    i = j = 0
    out = []
    while i < len(a) - 1 or j < len(b) - 1:
        first = np.linalg.norm(v[a[i + 1]] - v[b[j]]) if i < len(a) - 1 else np.inf
        second = np.linalg.norm(v[a[i]] - v[b[j + 1]]) if j < len(b) - 1 else np.inf
        if first < second:
            out.append((a[i + 1], a[i], b[j]))
            i += 1
        else:
            out.append((b[j], b[j + 1], a[i]))
            j += 1
    return np.array(out)


def start(field, boxes):
    """A first mesh from boxes that stand side by side, each with a grid of its own: low, high, voxel.

    The faces of two neighbors lie one fine voxel apart. There the open borders of their meshes are joined. A grid grows
    beyond high until it measures a multiple of four voxels. Choose the faces so that it does not grow into the next
    box, where triangles would then lie over each other. One that is such a multiple already keeps its size.

    Only the largest piece comes back. A shape of the field that does not touch it is missing from the mesh.
    """
    apart = 3 * max(voxel for *_, voxel in boxes)
    made = [surface.extract(field, *box) for box in boxes]
    first = np.cumsum([0, *(len(v) for v, _ in made)])
    v, f = np.vstack([v for v, _ in made]), np.vstack([f + n for (_, f), n in zip(made, first)])
    if len(boxes) > 1:
        rings = [ring for ring in _borders(f) if len(ring) > 12]
        middle = np.array([v[ring].mean(0) for ring in rings])
        box = np.searchsorted(first, [ring[0] for ring in rings], side="right")
        for i, one in enumerate(rings):
            away = np.linalg.norm(middle - middle[i], axis=1) + 1e6 * (box <= box[i])
            if away.min() < apart:
                f = np.vstack([f, _bridge(v, one, rings[away.argmin()])])
    return surface.largest(v, f)


def fits(field, boxes, apart=40.0):
    """Stop before the long work if the body reaches out of the boxes of start() or into a gap between two of them. Its
    mesh would end there unnoticed.

    apart is how far from each other the places on the faces of the boxes lie where that is looked for. Close to the
    body it looks every 5 mm.
    """
    low, high, voxel = (np.array([box[k] for box in boxes], float) for k in range(3))
    block, finer = 4 * voxel[:, None], np.arange(-apart / 2, apart / 2, 5.0)
    high = low + block * np.ceil((high - low) / block - 1e-6)  # So far the grids grow.
    for i in range(len(boxes)):
        for axis in range(3):
            for end in (low, high):
                at = [np.arange(a, b + apart, apart) for a, b in zip(low[i], high[i])]
                at[axis] = end[i, axis : axis + 1]
                p = np.stack(np.meshgrid(*at, indexing="ij"), -1).reshape(-1, 3)
                # Something as thin as the tip of the tail passes between two of these places. Look closer beside it.
                beside = [finer if k != axis else np.zeros(1) for k in range(3)]
                beside = np.stack(np.meshgrid(*beside, indexing="ij"), -1).reshape(-1, 3)
                p = np.vstack([p, (p[field(p) < apart][:, None] + beside).reshape(-1, 3)])
                # On its way into the next box, which begins one fine voxel farther, the body runs on.
                gap = 1.5 * np.minimum(voxel, voxel[i])[:, None]
                on = ((p[:, None] > low - gap) & (p[:, None] < high + gap)).all(2)
                p = p[~np.delete(on, i, 1).any(1)]
                deep = field(p) if len(p) else np.ones(1)
                if deep.min() < 0:
                    where = ", ".join(f"{value:.0f}" for value in p[deep.argmin()])
                    raise ValueError(f"The body reaches out of box {i} near ({where}) mm")


def carve(field, boxes, size, error, shortest, rounds=3, say=lambda line: None):
    """From a field to its finished mesh in one piece. It is closed unless the body goes on beyond the boxes.

    boxes are for start(). size(points) is how long the edges of the triangles may be at each place, and error(points)
    how far their middle may lie off the surface. No edge is split for that below the length shortest, nor where it is
    less than 0.1 mm off.
    """
    v, f = start(field, boxes)
    say(f"{len(f):,} triangles to start with")
    v, n = settle(field, v, f, np.zeros_like(v), rounds=4)
    around = np.ones(len(v), bool)
    for turn in range(rounds):
        v, f, new = split(field, v, f, size, error, shortest, around)
        n = np.vstack([n, np.zeros((len(v) - len(n), 3))])
        around = _near(f, len(v), new)
        v, n = settle(field, v, f, n, around)
        if turn:  # Before that the triangles are too large for the shape and would turn the wrong way.
            before, f = f, flip(v, f, n)
            v, n = settle(field, v, f, n, around, 1)
            around[f[(f != before).any(1)]] = True
        say(f"{len(f):,} triangles after round {turn + 1}")
    before = len(v)
    v, f, n, *_ = merge(v, f, n, size(v), error(v))
    v, n = settle(field, v, f, n, None if len(v) < 0.98 * before else np.zeros(len(v), bool), 2)
    f = flip(v, f, n)
    v, n = settle(field, v, f, n, None, 1)
    v, f, n = mend(field, v, flip(v, f, n), n)
    say(f"{len(f):,} triangles when those too small are merged")
    return v, f
