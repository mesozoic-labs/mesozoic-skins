"""Where one surface passes through another, found edge by edge."""

import numpy as np
from scipy.spatial import cKDTree


def edges(f):
    """Every edge of a mesh once."""
    return np.unique(np.sort(np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1), axis=0)


def pierced(v, edge, other, faces, together=None, near=60):
    """The edges that pass through a triangle of a mesh, looked for among the triangles nearest to their middles. together says
    for some edges and some triangles which of them belong to each other and may touch."""
    corners, found = other[faces], []
    tree = cKDTree(corners.mean(1))
    for some in np.array_split(np.arange(len(edge)), len(edge) // 20000 + 1):
        p, q = v[edge[some, 0]], v[edge[some, 1]]
        at = tree.query(0.5 * (p + q), k=near)[1]
        a, b, c = (corners[at, i] for i in range(3))
        way, one, two = (q - p)[:, None], b - a, c - a
        cross = np.cross(way, two)
        size = (one * cross).sum(-1)
        size = np.where(np.abs(size) < 1e-9, np.inf, size)
        off = p[:, None] - a
        turned = np.cross(off, one)
        u, r, t = (off * cross).sum(-1) / size, (way * turned).sum(-1) / size, (two * turned).sum(-1) / size
        hit = (u >= 0) & (r >= 0) & (u + r <= 1) & (t > 0) & (t < 1)
        if together:
            hit &= ~together(some, at)
        found.append(some[hit.any(1)])
    return np.concatenate(found)


def itself(v, f):
    """The edges of a mesh that pass through another part of it."""
    edge = edges(f)
    return edge[pierced(v, edge, v, f, lambda some, at: (f[at][..., None] == edge[some][:, None, None]).any((2, 3)))]
