"""Take tiny tunnels and crumbs out of a mesh, and even out its open edges.

Where two skins lie closer together than a voxel, as at the narrow end of a slit, a grid leaves threads from one to the
other and pinholes. Nobody sees them, but nothing that needs one plain closed skin works with them. In narrow corners it
leaves triangles that are next to nothing.
"""

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import breadth_first_order, minimum_spanning_tree

from sculptkit import surface

#: A tunnel that is longer round than this, in mm, is no accident of the grid. Edges shorter than CRUMB are. A triangle
#: with a smaller area than SLIVER, in mm2, is only a line.
TINY, CRUMB, SLIVER = 4.0, 0.1, 1e-4


def _spanning(pairs, long, count):
    """Which of some links are needed to join everything, taking the short ones first."""
    tree = minimum_spanning_tree(coo_matrix((long, pairs.T), (count, count))).tocoo()
    return tree, np.isin(np.sort(pairs, 1) @ (count, 1), np.sort([tree.row, tree.col], 0).T @ (count, 1))


def _shortest(v, f):
    """The shortest of the closed ways along the edges of a closed mesh that run round its tunnels or through them, or
    None if it has no tunnel."""
    edge = np.sort(np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), axis=1)
    edge, back = np.unique(edge, axis=0, return_inverse=True)
    beside = np.tile(np.arange(len(f)), 3)[np.argsort(back.ravel(), kind="stable")].reshape(-1, 2)
    long = np.linalg.norm(v[edge[:, 0]] - v[edge[:, 1]], axis=1) + 1e-6
    tree, used = _spanning(edge, long, len(v))
    # Once all vertices are joined, all triangles can be joined over the other edges. Two edges are left for each
    # tunnel.
    rest = np.flatnonzero(~used)
    _, joined = _spanning(beside[rest], 1 + long.max() - long[rest], len(f))
    best, tree = None, (tree + tree.T).tocsr()
    for first, last in edge[rest[~joined]]:
        _, before = breadth_first_order(tree, first, return_predecessors=True)
        way = [last]
        while way[-1] != first:
            way.append(before[way[-1]])
        length = np.linalg.norm(np.diff(v[[*way, last]], axis=0), axis=1).sum()
        if best is None or length < best[0]:
            best = length, way
    return best


def _cut(v, f, way):
    """Cut a mesh along a closed way and close both openings, each with a new vertex in the middle."""
    f, k, count = f.copy(), len(way), len(v)
    near = np.flatnonzero(np.isin(f, way).any(1))
    after = {(a, b): t for t in near for a, b in zip(f[t], np.roll(f[t], -1))}
    third, left = {t: set(f[t].tolist()) for t in near}, []
    for i, b in enumerate(way):
        # All triangles at b on the left side of the way, from the one at its next edge round to the one at its last.
        goes, end = way[(i + 1) % k], way[i - 1]
        while goes != end:
            t = after[b, goes]
            left.append((t, b, count + i))
            (goes,) = third[t] - {b, goes}
    for t, b, new in left:
        f[t][f[t] == b] = new
    one, two = np.array(way), np.arange(count, count + k)
    lids = [
        np.column_stack([np.roll(two, -1), two, np.full(k, count + k)]),
        np.column_stack([one, np.roll(one, -1), np.full(k, count + k + 1)]),
    ]
    middle = v[way].mean(0)
    return np.vstack([v, v[way], middle, middle]), np.vstack([f, *lids])


def without_tunnels(v, f):
    """The mesh without its tiny tunnels. The places where they were are left crumpled: see mesh.unfold(). Open borders
    stay as they are."""
    while True:
        rings, whole, points = surface.loops(f), [f], [v]
        for i, ring in enumerate(rings):
            whole.append(np.column_stack([np.roll(ring, -1), ring, np.full(len(ring), len(v) + i)]))
            points.append(v[ring].mean(0))
        found = _shortest(np.vstack(points), np.vstack(whole))
        if found is None:
            return v, f
        length, way = found
        if length > TINY:
            raise RuntimeError(f"A tunnel {length:.1f} mm round near {np.round(v[way[0]], 1)}")
        v, f = _cut(v, f, way)


def _around(f, some):
    """The triangles round some vertices and round all that stand beside them."""
    at = {}
    for t in np.flatnonzero(np.isin(f, f[np.isin(f, some).any(1)]).any(1)):
        for a in f[t].tolist():
            at.setdefault(a, set()).add(t)
    return at


def _merge(v, f, at, a, b, place):
    """Merge the ends a and b of an edge at a place, unless the skin would grow together elsewhere or a triangle turn
    over, which one that is only a line cannot. Returns whether it was done. v, f and the triangles at each vertex
    change, and those that vanish become -1."""
    both, rest = at[a] & at[b], list(at[a] ^ at[b])
    one, two = (set(f[list(at[c])].ravel().tolist()) - {a, b} for c in (a, b))
    if len(one & two) != len(both):
        return False
    old = v[f[rest]]
    new = np.where(np.isin(f[rest], (a, b))[..., None], place, old)
    before, after = (np.cross(c[:, 1] - c[:, 0], c[:, 2] - c[:, 0]) for c in (old, new))
    if (((before * after).sum(1) <= 0) & (np.linalg.norm(before, axis=1) > 2 * SLIVER)).any():
        return False
    v[a] = place
    for t in both:
        for c in f[t].tolist():
            at[c].discard(t)
        f[t] = -1
    for t in at.pop(b):
        f[t][f[t] == b] = a
        at[a].add(t)
    return True


def _rest(v, f):
    """What is left of a mesh after merging."""
    f = f[f[:, 0] >= 0]
    return surface.keep(v, f, np.isin(np.arange(len(v)), f))


def _merged(v, f, some):
    """The mesh with the ends of the very short edges of some triangles merged. Open borders stay as they are."""
    v, f = v.copy(), f.copy()
    edge = np.unique(np.sort(np.vstack([some[:, [0, 1]], some[:, [1, 2]], some[:, [2, 0]]]), axis=1), axis=0)
    edge = edge[~np.isin(edge, np.concatenate([[-1], *surface.loops(f)])).any(1)]
    long = np.linalg.norm(v[edge[:, 0]] - v[edge[:, 1]], axis=1)
    edge = edge[np.argsort(long)][: (long < CRUMB).sum()]
    at = _around(f, edge)
    for a, b in edge.tolist():
        if a in at and b in at and np.linalg.norm(v[a] - v[b]) < CRUMB:
            _merge(v, f, at, a, b, 0.5 * (v[a] + v[b]))
    return _rest(v, f)


def without_crumbs(v, f):
    """The mesh with the ends of all its very short edges merged."""
    return _merged(v, f, f)


def lines(v, f):
    """Which triangles are only lines."""
    return np.linalg.norm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), axis=1) < 2 * SLIVER


def without_lines(v, f):
    """The mesh without such triangles, which mesh.unfold() leaves in narrow corners."""
    count = 0
    while len(f) != count:
        count = len(f)
        v, f = _merged(v, f, f[lines(v, f)])
    return v, f


def evened(v, f, shortest, longest, error):
    """The mesh with fewer vertices along its open edges. One of them merges with the one before it where it is closer
    than shortest, or where it lies on the way to the next one, give or take an error, and the edge does not get too
    long."""
    v, f = v.copy(), f.copy()
    for ring in surface.loops(f):
        at, a = _around(f, ring), int(ring[0])
        for b, c in zip(ring[1:].tolist(), np.roll(ring, -2)[:-1].tolist()):
            one, two = v[b] - v[a], v[c] - v[a]
            long = np.linalg.norm(two)
            straight = long < longest and np.linalg.norm(np.cross(one, two)) < error * long
            if not ((straight or np.linalg.norm(one) < shortest) and _merge(v, f, at, a, b, v[a])):
                a = b
    return _rest(v, f)
