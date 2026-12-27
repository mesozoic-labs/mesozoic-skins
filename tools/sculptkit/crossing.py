"""Where one surface passes through another, found edge by edge.

For meshes in mm with edges of a few hundredths of a millimeter or more. In meters small triangles would count as
parallel to every line and never be hit.
"""

import numpy as np
from scipy.spatial import cKDTree


def edges(f):
    """Every edge of a mesh once."""
    return np.unique(np.sort(np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1), axis=0)


def meets(start, way, a, b, c):
    """Where straight lines meet the planes of triangles with the corners a, b and c: as shares of the ways from a to b
    and from a to c, and how far along the line in lengths of way. A line that runs along a plane gets three zeros."""
    one, two = b - a, c - a
    cross = np.cross(way, two)
    size = (one * cross).sum(-1)
    size = np.where(np.abs(size) < 1e-9, np.inf, size)
    off = start - a
    turned = np.cross(off, one)
    # For a single line @ is faster.
    along = turned @ way if way.ndim == 1 else (way * turned).sum(-1)
    return (off * cross).sum(-1) / size, along / size, (two * turned).sum(-1) / size


def pierced(v, edge, other, faces, together=None, near=60):
    """The edges that pass through a triangle of a mesh, looked for among the triangles nearest to their middles.
    together says for some edges and some triangles which of them belong to each other and may touch."""
    corners, found = other[faces], []
    tree = cKDTree(corners.mean(1))
    for some in np.array_split(np.arange(len(edge)), len(edge) // 20000 + 1):
        p, q = v[edge[some, 0]], v[edge[some, 1]]
        at = tree.query(0.5 * (p + q), k=range(1, min(near, len(faces)) + 1))[1]
        u, r, t = meets(p[:, None], (q - p)[:, None], *(corners[at, i] for i in range(3)))
        hit = (u >= 0) & (r >= 0) & (u + r <= 1) & (t > 0) & (t < 1)
        if together:
            hit &= ~together(some, at)
        found.append(some[hit.any(1)])
    return np.concatenate(found)


def itself(v, f):
    """The edges of a mesh that pass through another part of it."""
    edge = edges(f)
    return edge[pierced(v, edge, v, f, lambda some, at: (f[at][..., None] == edge[some][:, None, None]).any((2, 3)))]
