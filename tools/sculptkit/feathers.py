"""What a coat of feathers needs: which way they point, a place in the image for each, and all of them in one mesh."""

import numpy as np

from .surface import neighbors


def flow(v, f, normal, wish, rounds=30, hold=0.15):
    """The way feathers point at every vertex: the wished direction, laid flat on the skin and combed smooth.

    wish has one row per vertex. hold from 0 to 1 is how firmly it stays as wished while its surroundings pull at it.
    """
    graph = neighbors(f, len(v))

    def flat(d):
        d = d - (d * normal).sum(1, keepdims=True) * normal
        return d / np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9)

    own = flat(np.asarray(wish, float))
    out = own.copy()
    for _ in range(rounds):
        out = flat((1 - hold) * (graph @ out) + hold * own)
    return out


def lay_out(width, length, margin=2, size=4096):
    """A place of its own in a square image for every feather, as large as fits. Returns corners and spans in UV.

    width and length are the feathers' sizes. All get the same number of pixels per millimeter.
    """
    width, length = np.asarray(width, float), np.asarray(length, float)
    order = np.argsort(-length, kind="stable")

    def pack(scale):
        w, h = np.ceil(width * scale) + 2 * margin, np.ceil(length * scale) + 2 * margin
        corner, x, y, shelf = np.zeros((len(w), 2)), 0.0, 0.0, 0.0
        for i in order:
            if x + w[i] > size:
                x, y, shelf = 0.0, y + shelf, 0.0
            if shelf == 0.0:
                shelf = h[i]
            corner[i] = x, y
            x += w[i]
        return corner, w, h, y + shelf <= size

    low, high = 0.0, size / np.sqrt((width * length).sum())
    for _ in range(18):
        scale = (low + high) / 2
        low, high = (scale, high) if pack(scale)[3] else (low, scale)
    corner, w, h, _ = pack(low)
    return (corner + margin) / size, np.column_stack([w - 2 * margin, h - 2 * margin]) / size, low


def merged(kinds):
    """Many feathers as one mesh. kinds holds (points (n, k, 3), faces of one, values (n, k, ...), more values, ...).

    Returns vertices, faces, the number of each vertex's feather, and the values, one row per vertex.
    """
    v, f, owner, start, first = [], [], [], 0, 0
    for points, faces, *_ in kinds:
        n, k = points.shape[:2]
        v.append(points.reshape(-1, 3)), owner.append(np.repeat(np.arange(n), k) + first)
        f.append((faces[None] + (np.arange(n) * k)[:, None, None]).reshape(-1, 3) + start)
        start, first = start + n * k, first + n
    values = [
        np.concatenate([a.reshape(-1, *a.shape[2:]) for a in more]) for more in zip(*(kind[2:] for kind in kinds))
    ]
    return np.vstack(v), np.vstack(f), np.concatenate(owner), *values
