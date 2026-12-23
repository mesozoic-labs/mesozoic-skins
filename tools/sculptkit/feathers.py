"""Feathers as geometry. Neither MuJoCo nor the website draws transparent skin, so every outline is cut from triangles.

A coat feather is a single sheet that lies along the skin, higher toward its tip, so that each covers the root of the next.
A flight feather is a closed blade with a top and an underside, because it is seen from both. Lengths are millimetres.
"""

from types import SimpleNamespace

import numpy as np

from .pattern import noise
from .surface import neighbors, step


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


#: Coat feather outlines. Rows run from root to tip: how far along, and the half width there. The last two rows are the tip,
#: from the left edge over the shaft to the right edge: how far each point reaches along and across.
OUTLINES = {
    # Loose barbs that spread from a short quill into an open, broken brush, as in Anchiornis.
    "shaggy": (
        ((0.0, 0.12), (0.30, 0.62), (0.62, 0.80)),
        (0.70, 0.86, 0.74, 1.00, 0.80, 0.97, 0.72, 0.88, 0.70),
        (1.00, 0.86, 0.58, 0.30, 0.04, 0.24, 0.52, 0.80, 1.00),
    ),
    # A closed vane with a round end, as on the back and wing of living birds.
    "closed": (((0.0, 0.10), (0.20, 0.66), (0.45, 1.00), (0.72, 0.92)), (0.84, 0.97, 1.00, 0.97, 0.84), (0.72, 0.42, 0.0, 0.42, 0.72)),
    # A narrow tuft, for faces, throats and shins.
    "tuft": (((0.0, 0.25), (0.45, 0.80)), (0.74, 1.00, 0.78, 0.93, 0.72), (1.00, 0.45, 0.05, 0.50, 0.95)),
}  # fmt: skip


def coat(field, root, along, length, width, lift, outline="shaggy", rng=None, droop=0.35, curl=0.0, stray=6.0, march=6):
    """Lay feathers over a sculpt.

    root and along are the places and tangents, one row per feather. length, width and lift, the height of the tip over
    the skin, are one number or one per feather. droop is how much lower than the shaft the edges lie, as a share of
    that height. curl raises the tips off the coat, in lengths. stray is how many degrees each one points its own way.

    Returns points (feathers, points of each, 3), the faces of one feather, across (-1 to 1) and along (0 at the root to 1)
    for every point, and every feather's length and width.
    """
    rng = rng or np.random.default_rng(0)
    rows, tip, across = OUTLINES[outline]
    columns, count = len(tip), len(root)
    side = np.linspace(-1, 1, columns)
    # Where the points of a feather lie: along its length and across, as shares of its length and half width.
    s = np.concatenate([np.repeat([r[0] for r in rows], columns), tip])
    x = np.concatenate([np.concatenate([side * r[1] for r in rows]), np.sign(side) * across])
    length, width, lift = (np.broadcast_to(np.asarray(a, float), count) for a in (length, width, lift))
    length = length * rng.uniform(0.86, 1.14, count)
    width = width * rng.uniform(0.88, 1.12, count)
    own = rng.uniform(0.80, 1.20, count)  # Neighbors must not lie at the same height, or they cut into each other.

    normal = field.normal(root)
    t = along - (along * normal).sum(1, keepdims=True) * normal
    t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9)
    angle = np.deg2rad(rng.normal(0, stray, count))[:, None]
    t = np.cos(angle) * t + np.sin(angle) * np.cross(normal, t)
    # Walk each shaft along the skin.
    line, over, ways = [np.array(root, float)], [normal], [t]
    for _ in range(march):
        p = line[-1] + t * (length / march)[:, None]
        p = field.project(p, 0.0, rounds=2)
        normal = field.normal(p)
        t = t - (t * normal).sum(1, keepdims=True) * normal
        t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9)
        line.append(p), over.append(normal), ways.append(t)
    line, over, ways = (np.stack(a, 1) for a in (line, over, ways))

    # The points at the tip are of uneven length, and never the same twice.
    s = s + 0.05 * rng.normal(size=(count, len(s))) * (s >= 0.66) if outline != "closed" else np.tile(s, (count, 1))
    s = np.where(s >= 0.66, np.clip(s, rows[-1][0] + 0.03, 1), s)
    at = s * march
    i = np.minimum(at.astype(int), march - 1)
    part, each = (at - i)[..., None], np.arange(count)[:, None]

    def between(a):
        return a[each, i] * (1 - part) + a[each, i + 1] * part

    place, up, way = between(line), between(over), between(ways)
    up /= np.maximum(np.linalg.norm(up, axis=2, keepdims=True), 1e-9)
    sideways = np.cross(up, way)
    p = place + sideways * (x[None, :] * width[:, None] / 2)[..., None]
    # The coat's height at each point. The root starts just under the skin. Every feather's points fray by themselves.
    fray = 1 + 0.22 * rng.normal(size=s.shape) * (s >= 0.66)
    rise = lift[:, None] * own[:, None] * fray * (0.10 + 0.90 * s**0.8) * (1 - droop * np.abs(x)[None, :] ** 1.5)
    rise -= (s < 1e-9) * 0.6 * lift[:, None]
    p = field.project(p.reshape(-1, 3), rise.ravel(), rounds=3).reshape(p.shape)
    if np.any(np.asarray(curl) > 0):
        p += up * (np.broadcast_to(np.asarray(curl, float), count)[:, None] * length[:, None] * s**3)[..., None]

    a = np.arange(len(rows) * columns).reshape(-1, columns)
    grid = np.vstack([a, len(rows) * columns + np.arange(columns)])
    a, b, c, d = grid[:-1, :-1].ravel(), grid[1:, :-1].ravel(), grid[1:, 1:].ravel(), grid[:-1, 1:].ravel()
    # The diagonals mirror each other about the shaft.
    left = (np.arange(len(a)) % (columns - 1)) < (columns - 1) / 2
    f = np.where(left[:, None, None], np.stack([np.column_stack([a, d, c]), np.column_stack([a, c, b])], 1),
                 np.stack([np.column_stack([a, d, b]), np.column_stack([d, c, b])], 1)).reshape(-1, 3)  # fmt: skip
    x = np.broadcast_to(x, s.shape)
    return SimpleNamespace(points=p, faces=f, across=x, along=s, length=length, width=width)


def blade(line, up, width, thickness=1.6, lean=0.5, rows=14, camber=0.10, tip=0.55, notch=0.0):
    """One flight feather as a closed blade, for wings and tails.

    line holds points along the shaft from root to tip and up the direction of its upper face at each. width is the
    full width at its widest. lean is the share of the width that lies on the leading side, 0.5 for an even vane. tip
    sets how pointed the end is: 0 square, 1 long and pointed. notch frays the edges, as a share of the width.

    Returns vertices, triangles and UVs. The top is drawn from the image's left half, the underside from its right half.
    """
    line, up = np.asarray(line, float), np.broadcast_to(np.asarray(up, float), np.shape(line))
    run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))]) / 1.0
    s = np.linspace(0, 1, rows + 1) ** 0.9
    p = np.column_stack([np.interp(s * run[-1], run, line[:, i]) for i in range(3)])
    n = np.column_stack([np.interp(s * run[-1], run, up[:, i]) for i in range(3)])
    t = np.gradient(p, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    n -= (n * t).sum(1, keepdims=True) * t
    n /= np.linalg.norm(n, axis=1, keepdims=True)
    lead = np.cross(t, n)
    # A bare quill, then a vane that widens fast, runs even and rounds off toward the tip.
    vane = step(s, 0.03, 0.20) * np.sqrt(
        np.clip(1 - (np.clip(s - (1 - tip), 0, 1) / max(tip, 1e-3)) ** (2.6 - tip), 0, 1)
    )
    wide = width * np.maximum(vane, 0.03)
    edges = [(-(1 - lean), -1.0), (-(1 - lean) * 0.5, -0.5), (0.0, 0.0), (lean * 0.5, 0.5), (lean, 1.0)]
    ragged = np.ones((len(s), 5))
    if notch:
        wave = np.arange(len(s)) % 2 * 2 - 1.0
        ragged[1:-1, 0] -= notch * wave[1:-1] * 0.5
        ragged[1:-1, 4] += notch * wave[1:-1] * 0.5
    v, uv = [], []
    for face, sign in ((0, 1), (1, -1)):
        for k, (share, x) in enumerate(edges):
            shaft = 1.0 if x == 0 else 0.25
            half = 0.5 * thickness * shaft * (1 - 0.75 * s) * (abs(x) < 1) + 0.02
            bow = -camber * wide * x * x
            v.append(p + lead * (share * wide * ragged[:, k])[:, None] + n * (bow + sign * half)[:, None])
            uv.append(np.column_stack([np.full(len(s), 0.25 + 0.24 * x + 0.5 * face), s]))
    v, uv = np.stack(v, 1), np.stack(uv, 1)  # Rows along the feather, ten columns around it.
    index = np.arange(v.shape[0] * 10).reshape(-1, 10)
    f = []
    for face in range(2):
        g = index[:, 5 * face : 5 * face + 5]
        a, b, c, d = g[:-1, :-1].ravel(), g[1:, :-1].ravel(), g[1:, 1:].ravel(), g[:-1, 1:].ravel()
        two = np.vstack([np.column_stack([a, d, c]), np.column_stack([a, c, b])])
        f.append(two if face == 0 else two[:, ::-1])
    for low, high, turned in ((0, 5, False), (4, 9, True)):  # Close the edges.
        a, b, c, d = index[:-1, low], index[1:, low], index[1:, high], index[:-1, high]
        two = np.vstack([np.column_stack([a, b, c]), np.column_stack([a, c, d])])
        f.append(two[:, ::-1] if turned else two)
    for row, turned in ((0, True), (len(s) - 1, False)):  # And both ends.
        g = index[row]
        two = np.array([[g[k], g[k + 1], g[k + 6]] for k in range(4)] + [[g[k], g[k + 6], g[k + 5]] for k in range(4)])
        f.append(two[:, ::-1] if turned else two)
    return v.reshape(-1, 3), np.vstack(f), uv.reshape(-1, 2)


def vane(u, t, number, barbs=60, angle=1.0, loose=0.6, lean=0.5, shaft=0.03):
    """The barbs of feathers at given places. u runs from -1 to 1 across, t from 0 at the root to 1 at the tip.

    number tells feathers apart, so that no two are alike. loose is 0 for the closed vane of a flight feather and 1 for an
    open brush. Returns, each from 0 to 1: how light the barbs are, how dark the gaps between them, and the shaft.
    """
    u, t, number = (np.asarray(a, np.float32) for a in (u, t, number))
    middle = 2 * lean - 1
    off = np.where(u < middle, (u - middle) / (1 + middle), (u - middle) / (1 - middle))
    out = np.abs(off)
    sway = noise(np.column_stack([u * 1.5, t * 3, number * 7.13]), 1, 2, 21)
    # Barbs leave the shaft and sweep toward the tip. Each keeps the number of the place on the shaft that it comes from.
    place = (t - angle * out**0.8 * (0.16 + 0.12 * t) + 0.03 * loose * sway) * barbs
    line = np.column_stack([place + 211.0 * (off > 0), out * 1.2, number * 3.71])
    tone = noise(line * (0.9, 1, 1), 1, 2, 22)
    clump = noise(line * (0.22, 0.5, 1), 1, 2, 23)
    gap = step(clump + 0.4 * tone, 0.42 - 0.30 * loose, 0.75 - 0.15 * loose) * step(out, 0.1, 0.8) * (0.3 + 0.7 * loose)
    quill = np.exp(-((np.abs(u - middle) / (shaft * (1.4 - t))) ** 2)) * (1 - step(t, 0.75, 0.98))
    return np.clip(0.5 + 0.8 * tone, 0, 1), np.clip(gap, 0, 1), quill


def lay_out(width, length, margin=2, size=4096):
    """A place of its own in a square image for every feather, as large as fits. Returns corners and spans in UV.

    width and length are the feathers' sizes. All get the same number of pixels per millimetre.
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


def place(across, along, corner, span, hidden=1.5):
    """UVs for the points of every feather, each in its own place. hidden above 1 leaves less of the image to the roots."""
    return corner[:, None] + np.stack([0.5 + 0.5 * across, along**hidden], -1) * span[:, None]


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
