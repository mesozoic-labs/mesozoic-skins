"""Turn a field into an even triangle mesh, finer where asked, and spread values over it."""

import numpy as np
from numba import njit, prange
from scipy.sparse import coo_matrix, csc_matrix, diags
from scipy.sparse.csgraph import connected_components
from scipy.sparse.linalg import splu
from scipy.spatial import cKDTree
from skimage.measure import marching_cubes


def step(x, low=0, high=1):
    """0 below low, 1 above high and smooth in between."""
    t = np.clip((x - low) / (high - low), 0, 1)
    return t * t * (3 - 2 * t)


def ease(x):
    """From 0 to 1 while x does the same, without a jerk: speed and acceleration start and end at 0."""
    x = np.clip(x, 0, 1)
    return x**3 * (10 - 15 * x + 6 * x * x)


@njit(cache=True, parallel=True)
def _stretch(rough, ratio, shape):
    """Fill a fine grid with the nearest coarse samples."""
    fine = np.empty(shape, np.float32)
    for i in prange(shape[0]):
        for j in range(shape[1]):
            for k in range(shape[2]):
                fine[i, j, k] = rough[i // ratio, j // ratio, k // ratio]
    return fine


def extract(field, low, high, voxel):
    """Marching cubes that evaluates the field finely only near the surface."""
    low, high = np.asarray(low, float), np.asarray(high, float)
    ratio = 4
    coarse = voxel * ratio
    # A box of a whole number of blocks can measure a hair more. It must not get one more and reach into its neighbor.
    blocks = np.ceil((high - low) / coarse - 1e-6).astype(int)
    axes = [low[a] + coarse * np.arange(blocks[a] + 1) for a in range(3)]
    grid = np.stack(np.meshgrid(*axes, indexing="ij"), -1)
    rough = field(grid.reshape(-1, 3)).reshape(grid.shape[:3]).astype(np.float32)
    del grid
    fine = _stretch(rough, ratio, tuple(int(b) * ratio + 1 for b in blocks))
    near = np.zeros(tuple(blocks), bool)
    for shift in np.ndindex(2, 2, 2):
        near |= np.abs(rough[tuple(slice(s, n + s) for s, n in zip(shift, blocks))]) < 2.4 * coarse
    offsets = np.stack(np.meshgrid(*[np.arange(ratio + 1)] * 3, indexing="ij"), -1).reshape(-1, 3)
    cells = np.argwhere(near) * ratio
    for chunk in np.array_split(cells, max(len(cells) // 40000, 1)):
        index = (chunk[:, None] + offsets).reshape(-1, 3)
        fine[index[:, 0], index[:, 1], index[:, 2]] = field(low + voxel * index)
    vertices, faces, _, _ = marching_cubes(fine, 0.0)  # Already winds so that normals point outward.
    return low + voxel * vertices, faces.astype(np.int64)


def pieces(faces, count):
    """How many separate pieces a mesh has, and which one each vertex belongs to."""
    graph = coo_matrix(
        (np.ones(2 * len(faces)), (faces[:, [0, 1]].ravel(), faces[:, [1, 2]].ravel())), shape=(count, count)
    )
    return connected_components(graph, directed=False)


def keep(vertices, faces, chosen, *extra):
    """The part of a mesh whose vertices are chosen, with any values that belong to its vertices."""
    renumber = np.cumsum(chosen) - 1
    return vertices[chosen], renumber[faces[chosen[faces].all(1)]], *(e[chosen] for e in extra)


def largest(vertices, faces):
    """Drop loose crumbs."""
    _, label = pieces(faces, len(vertices))
    return keep(vertices, faces, label == np.bincount(label).argmax())


def loops(faces):
    """The open edges of a mesh as closed lines of vertex numbers, in the order in which its triangles name them. New
    triangles that are sewn on have to name them the other way round. A line that touches itself is given as several."""
    edge = np.vstack([faces[:, [0, 1]], faces[:, [1, 2]], faces[:, [2, 0]]])
    count = faces.max() + 1
    alone = ~np.isin(edge[:, 0] * count + edge[:, 1], edge[:, 1] * count + edge[:, 0])
    follow = {}
    for a, b in edge[alone].tolist():
        follow.setdefault(a, []).append(b)
    out = []
    while follow:
        line = [next(iter(follow))]
        while line[-1] in follow:
            a = line[-1]
            b = follow[a].pop()
            if not follow[a]:
                del follow[a]
            if b in line:
                start = line.index(b)
                out.append(np.array(line[start:]))
                del line[start:]
            line.append(b)
    return out


def normals(vertices, faces):
    a, b, c = (vertices[faces[:, i]] for i in range(3))
    n = np.cross(b - a, c - a)
    out = np.zeros_like(vertices)
    for i in range(3):
        for axis in range(3):
            out[:, axis] += np.bincount(faces[:, i], n[:, axis], len(vertices))
    return out / np.maximum(np.linalg.norm(out, axis=1, keepdims=True), 1e-12)


def _links(faces, count):
    """Which vertices share an edge, as a matrix of ones."""
    i = np.concatenate([faces[:, a] for a in (0, 1, 2, 1, 2, 0)])
    j = np.concatenate([faces[:, a] for a in (1, 2, 0, 0, 1, 2)])
    graph = coo_matrix((np.ones(len(i)), (i, j)), shape=(count, count)).tocsr()
    graph.data[:] = 1
    return graph


def neighbors(faces, count):
    """Multiply by this to give each vertex the mean of the vertices around it."""
    graph = _links(faces, count)
    degree = np.asarray(graph.sum(1)).ravel()
    graph.data /= np.repeat(np.maximum(degree, 1), np.diff(graph.indptr))
    return graph


def _folded(vertices, faces, direction, limit=0.35):
    """Triangles that face away from the true surface direction at their corners."""
    a, b, c = (vertices[faces[:, i]] for i in range(3))
    n = np.cross(b - a, c - a)
    true = direction[faces].sum(1)
    return (n * true).sum(1) < limit * np.linalg.norm(n, axis=1) * np.linalg.norm(true, axis=1)


def relax(field, vertices, faces, rounds=6, settle=2):
    """Even out the triangles without leaving the surface, undoing any move that folds one over."""
    graph, most = neighbors(faces, len(vertices)), 2 * field.grain
    for turn in range(rounds + settle):
        n = field.gradient(vertices)
        steep = np.linalg.norm(n, axis=1, keepdims=True)
        n /= np.maximum(steep, 1e-9)
        move = np.clip(field(vertices) / np.maximum(steep[:, 0], 0.3), -most, most)[:, None] * -n
        if turn < rounds:
            pull = graph @ vertices - vertices
            move += 0.5 * (pull - (pull * n).sum(1, keepdims=True) * n)
        trial = vertices + move
        for _ in range(6):
            bad = _folded(trial, faces, n)
            if not bad.any():
                break
            stuck = np.zeros(len(vertices), bool)
            stuck[faces[bad].ravel()] = True
            trial[stuck] = 0.5 * (trial[stuck] + vertices[stuck])
        vertices = trial
    return vertices


@njit(cache=True)
def halved(faces, marks, count):
    """Split every marked edge, closing the mesh with 1, 2 or 3 cuts per triangle."""
    middle = {}
    pairs, out = [], []
    for f in range(len(faces)):
        tri = faces[f]
        mid = np.full(3, -1)
        for e in range(3):
            if marks[f, e]:
                a, b = tri[e], tri[(e + 1) % 3]
                key = (min(a, b), max(a, b))
                if key not in middle:
                    middle[key] = count + len(pairs)
                    pairs.append(key)
                mid[e] = middle[key]
        cuts = (mid >= 0).sum()
        if cuts == 0:
            out.append((tri[0], tri[1], tri[2]))
        elif cuts == 3:
            out.append((tri[0], mid[0], mid[2]))
            out.append((mid[0], tri[1], mid[1]))
            out.append((mid[2], mid[1], tri[2]))
            out.append((mid[0], mid[1], mid[2]))
        elif cuts == 1:
            e = np.argmax(mid)
            a, b, c = tri[e], tri[(e + 1) % 3], tri[(e + 2) % 3]
            out.append((a, mid[e], c))
            out.append((mid[e], b, c))
        else:
            e = np.argmin(mid)
            a, b, c = tri[e], tri[(e + 1) % 3], tri[(e + 2) % 3]
            m, k = mid[(e + 1) % 3], mid[(e + 2) % 3]
            out.append((c, k, m))
            out.append((a, b, m))
            out.append((a, m, k))
    return pairs, out


def refine(field, vertices, faces, target, rounds=2):
    """Split edges longer than 1.4 times target(points) and pull the new vertices onto the surface."""
    for _ in range(rounds):
        ends = np.stack([faces, np.roll(faces, -1, axis=1)], -1)
        middle = vertices[ends].mean(2)
        length = np.linalg.norm(vertices[ends[..., 0]] - vertices[ends[..., 1]], axis=2)
        marks = length > 1.4 * target(middle.reshape(-1, 3)).reshape(-1, 3)
        if not marks.any():
            break
        # Shared edges have to agree.
        key = np.sort(ends, -1).reshape(-1, 2)
        key = key[:, 0] * len(vertices) + key[:, 1]
        marks = np.isin(key, np.unique(key[marks.ravel()])).reshape(-1, 3)
        pairs, out = halved(faces, marks, len(vertices))
        vertices = np.vstack([vertices, vertices[np.array(pairs)].mean(1)])
        faces = np.array(out)
        vertices = relax(field, vertices, faces, rounds=3, settle=1)
    return vertices, faces


def carve(field, low, high, voxel, target=None, rounds=2):
    """The whole way from a field to a finished mesh. target(points) asks for finer triangles in places."""
    vertices, faces = largest(*extract(field, low, high, voxel))
    vertices = relax(field, vertices, faces)
    if target is not None:
        vertices, faces = refine(field, vertices, faces, target, rounds)
    return vertices, faces


def cavities(vertices, faces, rounds=(4, 40)):
    """The normals, and how hollow (positive) or raised (negative) the surface is in mm at a fine and a broad scale."""
    graph, normal = neighbors(faces, len(vertices)), normals(vertices, faces)
    out, smooth = [], vertices.copy()
    for count in rounds:
        for _ in range(count):
            smooth = graph @ smooth
        out.append(((smooth - vertices) * normal).sum(1))
    return normal, *out


def shelter(field, vertices, normal, reach=(4, 9, 20, 45, 90)):
    """How open the surface is to light, from 0 (deep fold) to 1, judged by nearby surfaces. reach is in grains."""
    closed = np.zeros(len(vertices))
    for i, h in enumerate(np.multiply(reach, field.grain)):
        closed += 0.62**i * np.clip(1 - field(vertices + h * normal) / h, 0, 1)
    return np.clip(1 - closed / 1.5, 0, 1)


def openness(vertices, faces, normal, reach, start, rays=48):
    """What shelter() tells, for a mesh that has no field or has thin sheets close together, such as a gathered web: how
    much of the open each vertex sees when it looks around, from 0 to 1. That takes about 0.2 ms for a vertex.

    What lies farther away than reach does not count. The rays begin at start above the surface. It has to be less than
    the narrowest gap between two folds.
    """
    import bpy  # noqa: F401  Without it there is no mathutils.
    from mathutils.bvhtree import BVHTree

    tree = BVHTree.FromPolygons(vertices.tolist(), faces.tolist(), all_triangles=True)
    height, turn = np.sqrt((np.arange(rays) + 0.5) / rays), 2.39996 * np.arange(rays)
    flat = np.sqrt(1 - height**2)
    way = np.column_stack([flat * np.cos(turn), flat * np.sin(turn), height])
    side = np.cross(normal, np.where(np.abs(normal[:, :1]) < 0.7, [[1.0, 0, 0]], [[0, 1.0, 0]]))
    side /= np.linalg.norm(side, axis=1, keepdims=True)
    other, spin = np.cross(normal, side), np.random.default_rng(5).random(len(vertices)) * 2 * np.pi
    out, first = np.empty(len(vertices)), vertices + start * normal
    for i in range(len(vertices)):
        c, s = np.cos(spin[i]), np.sin(spin[i])
        a, b = c * side[i] + s * other[i], c * other[i] - s * side[i]
        total = 0.0
        for ray in way @ np.stack([a, b, normal[i]]):
            hit = tree.ray_cast(first[i], ray, reach)[3]
            total += 1.0 if hit is None else (hit / reach) ** 0.7
        out[i] = total / rays
    return out


class Spread:
    """Carry values from some of the vertices smoothly over the whole surface, never through the air."""

    def __init__(self, faces, count, fixed, hold=1e3):
        """fixed says how firmly each vertex keeps its own value: 0 lets it take whatever its surroundings have."""
        graph = _links(faces, count)
        degree = np.asarray(graph.sum(1)).ravel()
        self.hold = np.maximum(np.asarray(fixed, float) * hold, 1e-7)
        self.solver = splu(
            csc_matrix(diags(degree + self.hold) - graph),
            permc_spec="MMD_AT_PLUS_A",
            diag_pivot_thresh=0.0,
            options={"SymmetricMode": True},
        )

    def __call__(self, values):
        return self.solver.solve((np.asarray(values, float).T * self.hold).T)


def from_segments(points, a, b):
    """Distance from each point to each segment and how far along it the closest place lies, from 0 to 1."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = b - a
    t = np.clip(((points[:, None] - a) * d).sum(2) / np.maximum((d * d).sum(1), 1e-9), 0, 1)
    return np.linalg.norm(points[:, None] - a - t[..., None] * d, axis=2), t


def nearest(source, points, values):
    """The value at the closest source point."""
    return values[cKDTree(source).query(points, workers=-1)[1]]
