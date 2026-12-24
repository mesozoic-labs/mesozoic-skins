"""Even triangles of a chosen size.

Marching cubes leaves small and narrow triangles everywhere, also where there is nothing to see. Here short edges are merged,
long ones split and badly placed ones turned, and all the while the mesh stays on the surface.
"""

import numpy as np
from numba import njit
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

from sculptkit import surface


@njit(cache=True)
def _around(f, count):
    """Which triangles meet at each vertex: those of vertex i are own[start[i] : start[i + 1]]."""
    start = np.zeros(count + 2, np.int64)
    for corner in f.ravel():
        start[corner + 2] += 1
    start = np.cumsum(start)
    own = np.empty(f.size, np.int64)
    for i in range(len(f)):
        for corner in f[i]:
            own[start[corner + 1]] = i
            start[corner + 1] += 1
    return start[:-1], own


@njit(cache=True)
def _cross(a, b, c):
    u, w = b - a, c - a
    return np.array([u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]])


@njit(cache=True)
def _merge(v, f, edges, size, rim):
    """Merge the two ends of short edges, the first ones first, as long as no triangle turns over or gets too long. v is changed.
    The answer says which vertex each one has become."""
    start, own = _around(f, len(v))
    busy, become, seen = np.zeros(len(v), np.bool_), np.arange(len(v)), np.full(len(v), -1)
    for turn in range(len(edges)):
        a, b = edges[turn]
        if busy[a] or busy[b]:
            continue
        # Two ends may only share the corners of the triangles between them, and the rim only shrinks along itself.
        between, shared, free = 0, 0, True
        for i in own[start[a] : start[a + 1]]:
            for k in f[i]:
                seen[k], free = 2 * turn, free and not busy[k]
        for i in own[start[b] : start[b + 1]]:
            between += (f[i] == a).any()
            for k in f[i]:
                free = free and not busy[k]
                if seen[k] == 2 * turn:
                    shared += 1
                    seen[k] = 2 * turn + 1
        if not free or shared != between + 2 or (rim[a] and rim[b] and between != 1):
            continue
        place = v[a].copy() if rim[a] and not rim[b] else v[b].copy() if rim[b] and not rim[a] else 0.5 * (v[a] + v[b])
        for own_end, other in ((a, b), (b, a)):
            for i in own[start[own_end] : start[own_end + 1]]:
                p, q, r = f[i]
                if other in (p, q, r):
                    continue
                before = _cross(v[p], v[q], v[r])
                a1, b1, c1 = [place if k == own_end else v[k] for k in (p, q, r)]
                after = _cross(a1, b1, c1)
                longest = max(((a1 - b1) ** 2).sum(), ((b1 - c1) ** 2).sum(), ((c1 - a1) ** 2).sum())
                level = (before * after).sum()
                if longest > (1.3 * size[own_end]) ** 2 or level < 0.8 * np.sqrt((before**2).sum() * (after**2).sum()):
                    free = False
                    break
            if not free:
                break
        if free:
            for own_end in (a, b):
                for i in own[start[own_end] : start[own_end + 1]]:
                    busy[f[i]] = True
            v[a], become[b] = place, a
    return become


@njit(cache=True)
def _shape(a, b, c):
    """1 for a triangle with equal sides, 0 for a flat one."""
    n = _cross(a, b, c)
    return 3.4641 * np.sqrt((n**2).sum()) / (((b - a) ** 2).sum() + ((c - b) ** 2).sum() + ((a - c) ** 2).sum() + 1e-12)


@njit(cache=True)
def _turn(v, f, pairs):
    """Turn an edge between two triangles where the other diagonal gives better ones. f is changed. pairs holds, for each inner
    edge, its two triangles and which corner of each lies opposite to it. The answer is how many were turned."""
    start, own = _around(f, len(v))
    busy, count = np.zeros(len(v), np.bool_), 0
    for one, i, two, j in pairs:
        c, a, b, d = f[one, i], f[one, (i + 1) % 3], f[one, (i + 2) % 3], f[two, j]
        if busy[a] or busy[b] or busy[c] or busy[d]:
            continue
        old = min(_shape(v[a], v[b], v[c]), _shape(v[b], v[a], v[d]))
        new = min(_shape(v[a], v[d], v[c]), _shape(v[d], v[b], v[c]))
        if new < 1.05 * old:
            continue
        n, m = _cross(v[a], v[d], v[c]), _cross(v[d], v[b], v[c])
        flat = (n * m).sum() / (np.sqrt((n**2).sum() * (m**2).sum()) + 1e-12)
        n, m = _cross(v[a], v[b], v[c]), _cross(v[b], v[a], v[d])
        if flat < min(0.93, (n * m).sum() / (np.sqrt((n**2).sum() * (m**2).sum()) + 1e-12)):
            continue
        joined = False
        for i in own[start[c] : start[c + 1]]:
            joined = joined or (f[i] == d).any()
        if not joined:
            f[one], f[two] = np.array([a, d, c]), np.array([d, b, c])
            busy[a] = busy[b] = busy[c] = busy[d] = True
            count += 1
    return count


def turned(v, f, rounds=12):
    """The same triangles with badly placed edges turned, until hardly any is left."""
    f = f.copy()
    for _ in range(rounds):
        if _turn(v, f, _edges(f, len(v))[1]) < 0.002 * len(f):
            break
    return f


def _edges(f, count):
    """The edges as pairs of vertices, and of the inner ones the two triangles with the corners opposite to them."""
    ends = np.concatenate([f[:, [1, 2]], f[:, [2, 0]], f[:, [0, 1]]])
    low, high = ends.min(1), ends.max(1)
    order = np.lexsort((high, low))
    low, high = low[order], high[order]
    first = np.flatnonzero(np.append(True, (np.diff(low) != 0) | (np.diff(high) != 0)))
    double = np.diff(np.append(first, len(order))) == 2
    a, b = order[first[double]], order[first[double] + 1]
    rim = np.zeros(count, bool)
    rim[low[first[~double]]] = rim[high[first[~double]]] = True
    pairs = np.column_stack([a % len(f), a // len(f), b % len(f), b // len(f)])
    return np.column_stack([low[first], high[first]]), pairs, rim


def loops(f):
    """The open edges of a mesh as closed lines of vertex numbers."""
    edge = np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]])
    count = f.max() + 1
    alone = ~np.isin(edge[:, 0] * count + edge[:, 1], edge[:, 1] * count + edge[:, 0])
    follow = dict(edge[alone].tolist())
    out = []
    while follow:
        line = [next(iter(follow))]
        while line[-1] in follow:
            line.append(follow.pop(line[-1]))
        out.append(np.array(line[:-1]))
    return out


class Cloud:
    """A surface given by points on it with their normals. It answers like a field, only roughly but at once."""

    grain = 3.0

    def __init__(self, v, normal):
        self.v, self.normal, self.tree = v, normal, cKDTree(v)

    def __call__(self, p):
        near = self.tree.query(p)[1]
        return ((p - self.v[near]) * self.normal[near]).sum(1)

    def gradient(self, p):
        return self.normal[self.tree.query(p)[1]].copy()


def _heal(field, v, f, sharp=50.0, rounds=4):
    """Smooth the few places where the triangles are crumpled, and keep that wherever it helps."""
    _, pairs, rim = _edges(f, len(v))
    ends, links = f[pairs[:, [0, 2]]].reshape(len(pairs), 6), surface.neighbors(f, len(v))

    def bends(v):
        """How far the two triangles at each inner edge turn against each other, in degrees."""
        a, b, c = (v[f[:, i]] for i in range(3))
        n = np.cross(b - a, c - a)
        n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
        return np.rad2deg(np.arccos(np.clip((n[pairs[:, 0]] * n[pairs[:, 2]]).sum(1), -1, 1)))

    for _ in range(rounds):
        bend = bends(v)
        soft = np.zeros(len(v))
        soft[ends[bend > sharp]] = 1
        for _ in range(2):
            soft = np.maximum(soft, 0.7 * (links @ soft > 0))
        soft[rim] = 0
        near = np.flatnonzero(soft)
        if not len(near):
            break
        new, graph, pull = v.copy(), links[near], soft[near, None]
        for many, strong in ((10, 0.6), (1, 0.35), (1, 0.35)):
            for _ in range(many):
                new[near] += strong * pull * (graph @ new - new[near])
            new[near] = field.project(new[near], rounds=2)
        # Each place is judged for itself. Where two surfaces lie close together it may well get worse.
        spot = np.full(len(v), -1)
        spot[near] = connected_components(links[near][:, near], directed=False)[1]
        at = spot[ends].max(1)
        mine = at >= 0
        before, after = (np.bincount(at[mine], np.maximum(b[mine] - 30, 0)) for b in (bend, bends(new)))
        better = after < 0.8 * before
        if not better.any():
            break
        chosen = near[better[spot[near]]]
        v[chosen] = new[chosen]
    return v


def even(field, v, f, normal, size, rounds=4):
    """The same surface with edges about as long as size says for each vertex."""
    rough, lines = Cloud(v, normal), loops(f)
    begin, end = v[np.concatenate(lines)], v[np.concatenate([np.roll(line, -1) for line in lines])]

    def target(p):
        return size[rough.tree.query(p)[1]]

    def held(v, f):
        """What is evened out shrinks away from its open edges. Put these back where they were."""
        rim = np.concatenate(loops(f))
        gap, along = surface.from_segments(v[rim], begin, end)
        near = gap.argmin(1)
        share = along[np.arange(len(rim)), near, None]
        v[rim] = begin[near] * (1 - share) + end[near] * share
        return v

    def relaxed(shape, v, f, rounds, settle):
        for turn in range(rounds + settle):
            v = held(surface.relax(shape, v, f, int(turn < rounds), int(turn >= rounds)), f)
        return v

    for turn in range(rounds):
        # The last time the surface itself counts and not only the points on it.
        shape = field if turn == rounds - 1 else rough
        v, f = surface.refine(shape, v, f, target, rounds=2 if turn else 3)
        v = held(v, f)
        for _ in range(12):
            wish = target(v)
            edges, _, rim = _edges(f, len(v))
            share = np.linalg.norm(v[edges[:, 0]] - v[edges[:, 1]], axis=1) / wish[edges].min(1)
            short = np.flatnonzero(share < 0.72)
            v, before = v.copy(), len(v)
            become = _merge(v, f, edges[short[np.argsort(share[short])]], wish, rim)
            f = become[f]
            f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 2] != f[:, 0])]
            v, f = surface.keep(v, f, become == np.arange(before))
            if before - len(v) < 0.002 * before:
                break
        f = turned(v, f)
        v = relaxed(shape, v, f, 3, 1)
    return _heal(field, relaxed(field, v, f, 2, 2), f), f
