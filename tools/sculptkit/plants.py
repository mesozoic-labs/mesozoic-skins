"""Plants and dead wood for the stage of an animal: single plants as vertices and faces, and how to strew them.

Lengths are in meters. rng decides the form of each plant, so no two are alike.
"""

import numpy as np

from . import studio
from .pattern import noise

#: A leaf 1 long and 1 wide, folded a little along its middle and hanging at its tip: along, across and up.
LEAF = np.array([(0, 0, 0), (0.3, -0.46, 0.07), (0.33, 0, 0), (0.3, 0.46, 0.07), (0.72, -0.34, -0.03), (0.75, 0, -0.09),
                 (0.72, 0.34, -0.03), (1, 0, -0.24)])  # fmt: skip
LEAF_FACES = ((0, 2, 1), (0, 3, 2), (1, 2, 5, 4), (2, 3, 6, 5), (4, 5, 7), (5, 6, 7))
#: The same in two triangles, for trees that stand far away.
FAR_LEAF, FAR_FACES = np.array([(0, 0, 0), (0.5, -0.5, 0.05), (0.5, 0.5, 0.05), (1, 0, -0.18)]), ((0, 2, 1), (1, 2, 3))


def leaves(places, ways, long, wide, turn=None, leaf=LEAF, faces=LEAF_FACES):
    """Many leaves at once: where each begins and points, and its length and width. turn rolls it round its middle."""
    ways = ways / np.linalg.norm(ways, axis=1, keepdims=True)
    side = np.cross(np.where(np.abs(ways[:, 2:]) > 0.95, (1.0, 0, 0), (0, 0, 1.0)), ways)
    side /= np.linalg.norm(side, axis=1, keepdims=True)
    up = np.cross(ways, side)
    if turn is not None:
        c, s = np.cos(turn)[:, None], np.sin(turn)[:, None]
        side, up = c * side + s * up, c * up - s * side
    long, wide = np.broadcast_to(long, len(places)), np.broadcast_to(wide, len(places))
    v = places[:, None] + np.einsum("l,nx,n->nlx", leaf[:, 0], ways, long)
    v += np.einsum("l,nx,n->nlx", leaf[:, 1], side, wide) + np.einsum("l,nx,n->nlx", leaf[:, 2], up, long)
    faces = [tuple(len(leaf) * i + k for k in face) for i in range(len(places)) for face in faces]
    return v.reshape(-1, 3), faces


def tube(path, radii, around=6):
    """A round stem along a path."""
    path, radii = np.asarray(path, float), np.asarray(radii, float)
    way = np.gradient(path, axis=0)
    way /= np.linalg.norm(way, axis=1, keepdims=True)
    side = np.cross(way, (0.31, 0.17, 0.93) if abs(way[0, 2]) < 0.8 else (0.9, 0.3, 0.1))
    side /= np.linalg.norm(side, axis=1, keepdims=True)
    other, turn = np.cross(way, side), np.linspace(0, 2 * np.pi, around, endpoint=False)
    v = path[:, None] + radii[:, None, None] * (
        np.cos(turn)[:, None] * side[:, None] + np.sin(turn)[:, None] * other[:, None]
    )
    n, k = np.arange(len(path) - 1)[:, None] * around, np.arange(around)
    a, b = n + k, n + (k + 1) % around
    return v.reshape(-1, 3), np.stack([a, b, b + around, a + around], -1).reshape(-1, 4).tolist()


def joined(parts):
    """Vertices and faces of several pieces as one."""
    v, f, n = [], [], 0
    for more, faces in parts:
        v.append(more)
        f.extend(tuple(n + k for k in face) for face in faces)
        n += len(more)
    return np.vstack(v), f


def fern(rng):
    """Fronds that rise from one middle and arch over, about 1.2 across."""
    places, ways, long, wide, parts = [], [], [], [], []
    for k in range(rng.integers(9, 14)):
        turn, reach = 2.4 * k + rng.normal(0, 0.25), rng.uniform(0.55, 0.85)
        t = np.linspace(0, 1, 30)
        rise = np.deg2rad(rng.uniform(58, 80) - rng.uniform(85, 125) * t**1.15)
        out = np.array([np.cos(turn), np.sin(turn), 0])
        along = out * np.cos(rise)[:, None] + (0, 0, 1) * np.sin(rise)[:, None]
        spine = np.cumsum(along, axis=0) * reach / 30
        across = np.array([-out[1], out[0], 0]) + rng.normal(0, 0.10, 3)
        size = reach * (0.27 * np.sin(np.pi * t.clip(0.08) ** 0.62) ** 0.8 + 0.012)
        parts.append(tube(spine, np.linspace(0.0045, 0.0012, 30), 3))
        for sign in (1, -1):
            places.append(spine[4:])
            ways.append((sign * across + 0.42 * along - (0, 0, 0.12) + rng.normal(0, 0.05, (30, 3)))[4:])
            long.append(size[4:])
            wide.append(np.full(26, 0.036 * reach))
    return joined([*parts, leaves(np.vstack(places), np.vstack(ways), np.concatenate(long), np.concatenate(wide))])


def branches(rng, start, way, long, thick, levels, spread, ends, parts, bend=0.12):
    """A stem that forks again and again. The outer half of the last twigs is collected in ends: place and way."""
    points = [np.array(start, float)]
    for _ in range(5):
        way = way + rng.normal(0, bend, 3) + (0, 0, 0.05)
        way /= np.linalg.norm(way)
        points.append(points[-1] + way * long / 5)
    parts.append(tube(points, thick * np.linspace(1, 0.55, 6), 7 if levels > 1 else 4))
    if levels == 0:
        ends.extend((p, way) for p in points[2:])
        return
    for k in range(rng.integers(3, 5)):
        at, lean = points[5 if k == 0 else rng.integers(2, 6)], way + rng.normal(0, spread, 3) * (1, 1, 0.6)
        lean /= np.linalg.norm(lean)
        branches(rng, at, lean, long * rng.uniform(0.55, 0.78), 0.55 * thick, levels - 1, spread, ends, parts, bend)


def crown(rng, ends, count, long, wide, reach, *leaf):
    """Leaves scattered round the ends of the twigs."""
    places, ways = (np.array(a) for a in zip(*ends))
    k = rng.integers(0, len(places), count)
    way = ways[k] + rng.normal(0, 0.7, (count, 3)) - (0, 0, 0.25)
    size = rng.uniform(0.75, 1.25, count)
    places = places[k] + rng.normal(0, reach, (count, 3))
    return leaves(places, way, long * size, wide * size, rng.uniform(-0.8, 0.8, count), *leaf)


def conifer(rng, high, thick, bare, wide):
    """A tree with a straight trunk, wider at its foot, and feathery branches all round it: its wood and its leaves.

    high is its height and thick its radius. The lowest branches grow at the height bare, and below the top they get
    longer by wide for each meter. A tree of any height, from more than 3 on, has a branch every 0.21, leaves 0.35 to
    0.75 long, and at the ground a radius that is larger by 0.2.
    """
    if not high > 3:
        raise ValueError(f"This tree has to be higher than 3 m, not {high}")
    z = np.concatenate([[-0.4, 0, 0.3, 0.8, 1.6], np.linspace(3, high, 12)])
    radius = thick * (1 - z.clip(0) / (high + 0.4)) + 0.34 * np.exp(-(z + 0.4) / 0.7)
    wood = [tube(np.column_stack([0.004 * z.clip(0) ** 1.5, 0 * z, z]), radius, 18)]
    places, ways = [], []
    for h in np.arange(bare, high - 0.2, 0.21):
        turn, long = rng.uniform(0, 6.3), (0.4 + wide * (high + 0.2 - h)) * rng.uniform(0.7, 1.1)
        out = np.array([np.cos(turn), np.sin(turn), 0])
        t = np.linspace(0, 1, 6)
        path = (
            (0.004 * h**1.5, 0, h) + out * (long * t)[:, None] + (0, 0, 1) * (long * (0.32 * t - 0.42 * t**2))[:, None]
        )
        wood.append(tube(path, 0.035 * (1.1 - t), 4))
        s = rng.uniform(0.12, 1, 34)
        places.append(np.column_stack([np.interp(s, t, path[:, k]) for k in range(3)]))
        ways.append(rng.choice((-1, 1), 34)[:, None] * (-out[1], out[0], 0) + 0.7 * out + rng.normal(0, 0.25, (34, 3)))
    places, ways = np.vstack(places), np.vstack(ways) - (0, 0, 0.35)
    return joined(wood), leaves(places, ways, rng.uniform(0.35, 0.75, len(places)), 0.16)


def log(rng, long):
    """A fallen trunk of this length, with long ridges of bark, stubs of branches and splintered ends."""
    count, around = int(14 * long), 72
    t = np.linspace(-0.5, 0.5, count)
    thick = 0.052 * long * (1 - 0.40 * (t + 0.5))
    path = np.column_stack([long * t, 0.022 * long * np.sin(3.6 * t + 1), 0.006 * long * np.sin(7 * t)])
    v, f = tube(path, thick, around)
    middle = np.repeat(path, around, axis=0)
    ridges = 0.8 * noise(v * (0.16, 1, 1), 0.10, 3, 3) + 0.8 * noise(v, 0.65, 2, 4)
    ridges -= 0.7 * (0.16 - np.abs(noise(v * (0.05, 1, 1), 0.07, 2, 6))).clip(0) / 0.16
    v = middle + (v - middle) * (1 + 0.20 * ridges)[:, None]
    torn = np.abs(v[:, 0]) > 0.48 * long
    v[torn, 0] += 0.25 * noise(v[torn] * (0.2, 1, 1), 0.05, 2, 5)
    parts = [(v, [*f, tuple(range(around))[::-1], tuple(range(len(v) - around, len(v)))])]
    for k in rng.integers(count // 6, count - 3, 4):
        way = np.array([0.5, *rng.normal(0, 1, 2)]) + (0, 0, 0.6)
        way /= np.linalg.norm(way)
        steps = np.linspace(0, rng.uniform(1.4, 3.2), 5)[:, None] * thick[k]
        stub, faces = tube(path[k] + steps * way, thick[k] * np.linspace(0.32, 0.17, 5), 9)
        parts.append((stub, [*faces, tuple(range(len(stub) - 9, len(stub)))]))
    return joined(parts)


def stick(rng):
    """A thin dead branch on the ground, about 0.8 long."""
    parts, ends = [], []
    branches(rng, (-0.4, 0, 0.012), np.array([1.0, 0.1, 0.0]), rng.uniform(0.5, 0.8), 0.012, 1, 0.45, ends, parts, 0.10)
    v, f = joined(parts)
    return v * (1, 1, 0.22) + (0, 0, 0.008), f


def litter(rng, long, slim):
    """A patch of fallen leaves, about 2 across. long is their length and slim their width against it, from and to."""
    count = rng.integers(12, 30)
    at = np.column_stack([rng.normal(0, 0.45, (count, 2)), rng.uniform(0.003, 0.014, count)])
    turn, size = rng.uniform(0, 6.3, count), rng.uniform(*long, count)
    way = np.column_stack([np.cos(turn), np.sin(turn), rng.normal(0.02, 0.07, count)])
    wide = rng.uniform(*slim) * size
    return leaves(at, way, size, wide, rng.normal(0, 0.2, count), LEAF * (1, 1, 0.45))


def several(rng, name, make, count, *looks):
    """A few plants of one sort, each as a list of meshes that belong together.

    make(rng) gives the vertices and faces of a plant, or several such pieces. looks holds for each piece the materials
    that it takes in turn, and whether it is smooth.
    """
    made = []
    for k in range(count):
        pieces = make(rng)
        pieces = pieces if len(looks) > 1 else (pieces,)
        made.append([
            studio.shape(name, *piece, look[k % len(look)], smooth)
            for piece, (look, smooth) in zip(pieces, looks, strict=True)
        ])  # fmt: skip
    return made


def strew(rng, height, dry, sorts, places, size, sink=0.0, lean=0.06):
    """Copies of plants on the ground height(x, y), but none where it lies lower than dry, in the water.

    sorts comes from several(), and places holds x and y in each row. Each copy is larger by a factor from and to size,
    stands deeper by sink times that, and leans by about so many radians.
    """
    for px, py, pz in zip(*places.T, height(*places.T)):
        if pz < dry:
            continue
        kind, s, turn = sorts[rng.integers(len(sorts))], rng.uniform(*size), rng.uniform(0, 6.3)
        tilt = rng.normal(0, lean, 2)
        for mesh in kind:
            studio.put(mesh, (px, py, pz - sink * s), s, turn, tilt)
