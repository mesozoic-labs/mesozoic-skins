"""The place the animal stands in: a floodplain of damp silt after rain, with scattered trees in the haze.

Horned dinosaurs of this time are found in mudstone more often than in sandstone, so they lived on the floodplain and
away from the rivers (Lyson and Longrich 2011). Nine of ten kinds of leaves from there belong to broad-leaved plants,
and the dawn redwood is a common conifer (Johnson 2006, Beatty et al. 2022, both abstracts). No source that was opened
names grass, so there is none. Where things stand, the puddles, the colors and the light are chosen. Lengths here are
meters.
"""

import numpy as np

from sculptkit import studio
from sculptkit.pattern import noise
from sculptkit.surface import step
from spec import SPEC, foot_frame

#: The sun's height and direction in degrees: 0 is ahead of the animal, 90 to its left. It shines across the flank.
SUN = (31, 98)
HAZE = (0.64, 0.68, 0.68)
#: Where the haze begins, how many meters it takes to thicken, and how bright it is.
AIR = (20.0, 125.0, 0.74)
#: The level of the water, and of the ground round the feet, which press their prints down to 0.
WATER, GROUND = -0.030, 0.012
#: How far a foot steps, as in the walk. The prints of the steps before lie behind the animal.
STRIDE = 1.65
#: Puddles near the animal: x, y, and half their length and width. The last is a pond.
PUDDLES = (
    (3.9, 2.3, 1.5, 0.7),
    (-0.6, 3.3, 1.9, 0.8),
    (-3.4, -2.6, 1.6, 0.9),
    (6.4, -1.9, 1.7, 0.8),
    (-24, -17, 15, 7),
)


def _flat(x, y, size, octaves=1, seed=0):
    """Noise over the ground."""
    return noise(np.column_stack([x, y, np.zeros_like(x)]), size, octaves, seed)


def _feet():
    """The prints: circles of the pad and the toes in x, y and radius, and how much rain and mud have filled each up."""
    out = []
    for part in ("hand", "hind_foot"):  # A hind foot steps into the print of the hand before it.
        c, frame = SPEC[part], foot_frame(part)
        round_pad = [(c["column"][0][1], c["column"][0][2], c["column"][0][3] + 12)]
        for toe in c["digits"].values():
            a, r = np.deg2rad(toe["turn"]), 0.5 * toe["width"] + 8
            round_pad.append((toe["tip"][0] - r * np.cos(a), toe["tip"][1] - r * np.sin(a), r))
        x, y, r = np.array(round_pad, float).T
        places = frame(np.column_stack([x, y, 0 * x])) / 1000
        for side in (1, -1):
            for k in range(6):
                back = 0 if k == 0 else STRIDE * (k - (0.5 if side < 0 else 0)) + 0.03 * np.sin(5.1 * k + side)
                circles = np.column_stack([places[:, 0] - back, side * places[:, 1], r / 1000])
                out.append((circles, 0.0 if k == 0 else 0.30 + 0.11 * k))
    return out


def prints(x, y):
    """The marks of the feet: how high the ground lies in and beside them, and where nothing else shapes it."""
    high, clear = np.zeros(len(x)), np.ones(len(x))
    for circles, filled in _feet():
        middle = circles[:, :2].mean(0)
        near = np.flatnonzero((np.abs(x - middle[0]) < 0.75) & (np.abs(y - middle[1]) < 0.75))
        away = np.min([np.hypot(x[near] - a, y[near] - b) - r for a, b, r in circles], axis=0)
        away += 0.022 * _flat(x[near], y[near], 0.16, 2, 41)
        inside = 1 - step(away, -0.012, 0.030)
        rim = 0.020 * np.exp(-(((away - 0.055) / 0.040) ** 2)) * (1 + 1.2 * _flat(x[near], y[near], 0.3, 2, 42))
        floor = -0.004 if filled == 0 else -GROUND - 0.016 * (1 - filled)
        high[near] = high[near] * (1 - inside) + floor * inside + rim * (1 - filled) * (1 - inside)
        clear[near] *= 1 - inside
    return high, clear


def height(x, y):
    """The ground everywhere. Where the animal stands and walks it is almost level."""
    path = 1 - step(np.abs(y), 1.2, 3.0)
    land = 0.045 * _flat(x, y, 4.2, 3, 5) + 0.030 * _flat(x, y, 14, 2, 6) + 0.05 * step(np.hypot(x, y), 12, 60)
    hollow = np.zeros(len(x))
    for a, b, long, wide in PUDDLES:
        away = np.hypot((x - a) / long, (y - b) / wide) + 0.45 * _flat(x, y, 0.55 * wide + 0.4, 3, 7)
        hollow = np.maximum(hollow, 1 - step(away, 0.35, 1.25))
    more = step(_flat(x, y, 9, 2, 9), 0.20, 0.48) * step(np.hypot(x - 1, y), 6, 14)
    land = land * (1 - 0.8 * path) - 0.085 * np.maximum(hollow, more) * (1 - path)
    pressed, clear = prints(x, y)
    fine = 0.010 * _flat(x, y, 0.30, 3, 8) + 0.006 * _flat(x, y, 0.09, 2, 10)
    return clear * (GROUND + land + fine * (1 - 0.4 * path)) + pressed


def _lines(parts, reach, count=70):
    """Places of grid lines along one axis. parts are (from, to, spacing). Beyond them the lines lie ever wider."""
    inner = np.concatenate([np.arange(*part) for part in parts])
    grow = np.linspace(0, 1, count + 1)[1:]
    grow = 0.10 * grow + grow**3.2
    return np.concatenate([inner[0] - (reach * grow)[::-1], inner, inner[-1] + reach * grow])


def _mud():
    """Gray-brown silt: dark, smooth and shining where it is wet, pale and cracked where it has begun to dry."""
    material = studio.noisy_material("mud", (0.062, 0.046, 0.031), (0.185, 0.138, 0.090), 0.55, bump=0.004,
                                     detail=11, ends=(0.38, 0.70))  # fmt: skip
    nodes, links = material.node_tree.nodes, material.node_tree.links
    shader, where = nodes["Principled BSDF"], next(n for n in nodes if n.type == "TEX_COORD")

    def math(operation, *values):
        node = nodes.new("ShaderNodeMath")
        node.operation = operation
        for socket, value in zip(node.inputs, values):
            if isinstance(value, (int, float)):
                socket.default_value = value
            else:
                links.new(value, socket)
        return node.outputs[0]

    wet = nodes.new("ShaderNodeAttribute")
    wet.attribute_name = "wet"
    wet = wet.outputs["Fac"]
    bent = nodes.new("ShaderNodeTexNoise")
    bent.inputs["Scale"].default_value = 5.0
    links.new(where.outputs["Object"], bent.inputs["Vector"])
    shifted = nodes.new("ShaderNodeVectorMath")
    shifted.operation = "MULTIPLY_ADD"
    links.new(bent.outputs[1], shifted.inputs[0])
    shifted.inputs[1].default_value = (0.09, 0.09, 0.0)
    links.new(where.outputs["Object"], shifted.inputs[2])
    crack = nodes.new("ShaderNodeTexVoronoi")
    crack.feature, crack.voronoi_dimensions = "DISTANCE_TO_EDGE", "2D"
    crack.inputs["Scale"].default_value = 1 / 0.17
    links.new(shifted.outputs[0], crack.inputs["Vector"])
    # From 0 beside a crack to 1 in it, and none where the mud is wet.
    dry = math("SUBTRACT", 1.0, math("MINIMUM", math("MULTIPLY", wet, 2.2), 1.0))
    open_ = math("MULTIPLY", math("MAXIMUM", math("MULTIPLY_ADD", crack.outputs["Distance"], -16.0, 1.0), 0.0), dry)
    dark = math("SUBTRACT", math("MULTIPLY_ADD", wet, -0.50, 1.0), math("MULTIPLY", open_, 0.45))
    tone = nodes.new("ShaderNodeVectorMath")
    tone.operation = "SCALE"
    links.new(shader.inputs["Base Color"].links[0].from_socket, tone.inputs[0])
    links.new(dark, tone.inputs["Scale"])
    links.new(tone.outputs[0], shader.inputs["Base Color"])
    links.new(math("MULTIPLY_ADD", wet, -0.62, 0.92), shader.inputs["Roughness"])
    shader.inputs["Specular IOR Level"].default_value = 0.42
    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Distance"].default_value = 0.012
    links.new(math("MULTIPLY", open_, -1.0), bump.inputs["Height"])
    links.new(shader.inputs["Normal"].links[0].from_socket, bump.inputs["Normal"])
    links.new(bump.outputs[0], shader.inputs["Normal"])
    return studio.hazy(material, HAZE, *AIR)


def _color(name, dark, light, size=0.4, rough=0.7, bump=0.0, stretch=(1, 1, 1), specular=0.3):
    return studio.hazy(
        studio.noisy_material(name, dark, light, size, rough, bump, stretch, specular=specular), HAZE, *AIR
    )


#: A leaf 1 long and 1 wide, folded a little along its middle and hanging at its tip: along, across and up.
LEAF = np.array([(0, 0, 0), (0.3, -0.46, 0.07), (0.33, 0, 0), (0.3, 0.46, 0.07), (0.72, -0.34, -0.03), (0.75, 0, -0.09),
                 (0.72, 0.34, -0.03), (1, 0, -0.24)])  # fmt: skip
LEAF_FACES = ((0, 2, 1), (0, 3, 2), (1, 2, 5, 4), (2, 3, 6, 5), (4, 5, 7), (5, 6, 7))


def _leaves(places, ways, long, wide, turn=None):
    """Many leaves at once: where each begins, where it points, and its length and width. turn rolls it round its middle."""
    ways = ways / np.linalg.norm(ways, axis=1, keepdims=True)
    side = np.cross(np.where(np.abs(ways[:, 2:]) > 0.95, (1.0, 0, 0), (0, 0, 1.0)), ways)
    side /= np.linalg.norm(side, axis=1, keepdims=True)
    up = np.cross(ways, side)
    if turn is not None:
        c, s = np.cos(turn)[:, None], np.sin(turn)[:, None]
        side, up = c * side + s * up, c * up - s * side
    long, wide = np.broadcast_to(long, len(places)), np.broadcast_to(wide, len(places))
    v = places[:, None] + np.einsum("l,nx,n->nlx", LEAF[:, 0], ways, long)
    v += np.einsum("l,nx,n->nlx", LEAF[:, 1], side, wide) + np.einsum("l,nx,n->nlx", LEAF[:, 2], up, long)
    faces = [tuple(8 * i + k for k in face) for i in range(len(places)) for face in LEAF_FACES]
    return v.reshape(-1, 3), faces


def _tube(path, radii, around=6):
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


def _joined(parts):
    """Vertices and faces of several pieces as one."""
    v, f, n = [], [], 0
    for more, faces in parts:
        v.append(more)
        f.extend(tuple(n + k for k in face) for face in faces)
        n += len(more)
    return np.vstack(v), f


def _fern(rng):
    """Arching fronds round one middle, about 1.2 across."""
    places, ways, long, wide = [], [], [], []
    for k in range(rng.integers(8, 13)):
        turn, reach, rise = 2.4 * k + rng.normal(0, 0.25), rng.uniform(0.42, 0.66), rng.uniform(0.5, 1.0)
        out, t = np.array([np.cos(turn), np.sin(turn), 0]), np.linspace(0.10, 0.98, 24)
        spine = out * (reach * t)[:, None] + (0, 0, 1) * (reach * rise * (1.7 * t - 1.5 * t**2))[:, None]
        along = np.gradient(spine, axis=0)
        across = np.cross(along, (0, 0, 1.0))
        across /= np.linalg.norm(across, axis=1, keepdims=True)
        size = 0.30 * reach * np.sin(np.pi * t**0.75) ** 0.7 + 0.01
        for sign in (1, -1):
            places.append(spine)
            ways.append(sign * across + 0.5 * along / np.linalg.norm(along, axis=1, keepdims=True) - (0, 0, 0.15))
            long.append(size)
            wide.append(np.full(24, 0.042 * reach / 0.5))
    return _leaves(np.vstack(places), np.vstack(ways), np.concatenate(long), np.concatenate(wide))


def _herb(rng):
    """A low plant with broad leaves on bent stalks, about 0.6 across."""
    count = rng.integers(9, 16)
    turn, rise = 2.4 * np.arange(count) + rng.normal(0, 0.3, count), rng.uniform(0.35, 1.25, count)
    way = np.column_stack([np.cos(turn) * np.cos(rise), np.sin(turn) * np.cos(rise), np.sin(rise)])
    stalk = rng.uniform(0.10, 0.26, count)
    ends = way * stalk[:, None]
    parts = [_leaves(ends, way * (1, 1, 0.25), rng.uniform(0.11, 0.19, count), rng.uniform(0.08, 0.13, count))]
    parts += [_tube([(0, 0, -0.02), 0.6 * end + (0, 0, 0.012), end], (0.004, 0.003, 0.002), 3) for end in ends]
    return _joined(parts)


def _branches(rng, start, way, long, thick, levels, spread, ends, parts, bend=0.12):
    """A stem that forks again and again. The outer half of the last twigs is collected in ends: place and way."""
    points = [np.array(start, float)]
    for _ in range(5):
        way = way + rng.normal(0, bend, 3) + (0, 0, 0.05)
        way /= np.linalg.norm(way)
        points.append(points[-1] + way * long / 5)
    parts.append(_tube(points, thick * np.linspace(1, 0.55, 6), 7 if levels > 1 else 4))
    if levels == 0:
        ends.extend((p, way) for p in points[2:])
        return
    for k in range(rng.integers(3, 5)):
        at, lean = points[5 if k == 0 else rng.integers(2, 6)], way + rng.normal(0, spread, 3) * (1, 1, 0.6)
        lean /= np.linalg.norm(lean)
        _branches(rng, at, lean, long * rng.uniform(0.55, 0.78), 0.55 * thick, levels - 1, spread, ends, parts, bend)


def _crown(rng, ends, count, long, wide, reach):
    """Leaves scattered round the ends of the twigs."""
    places, ways = (np.array(a) for a in zip(*ends))
    k = rng.integers(0, len(places), count)
    way = ways[k] + rng.normal(0, 0.7, (count, 3)) - (0, 0, 0.25)
    size = rng.uniform(0.75, 1.25, count)
    return _leaves(
        places[k] + rng.normal(0, reach, (count, 3)), way, long * size, wide * size, rng.uniform(-0.8, 0.8, count)
    )


def _shrub(rng):
    """A young broad-leaved tree or shrub, about 1.6 high: its wood and its leaves."""
    ends, parts = [], []
    for _ in range(rng.integers(4, 7)):
        turn, rise = rng.uniform(0, 2 * np.pi), rng.uniform(0.8, 1.4)
        way = np.array([np.cos(turn) * np.cos(rise), np.sin(turn) * np.cos(rise), np.sin(rise)])
        _branches(rng, (0, 0, -0.03), way, rng.uniform(0.5, 0.8), 0.014, 2, 0.5, ends, parts)
    return _joined(parts), _crown(rng, ends, 620, 0.105, 0.052, 0.05)


def _broad_tree(rng):
    """A broad-leaved tree, about 14 high, with roots that spread at its foot."""
    ends, parts = [], []
    z = np.array([-0.3, 0.0, 0.25, 0.7, 1.5, 3.0, 4.6])
    lean = np.cumsum(rng.normal(0, 0.05, (7, 2)), axis=0)
    trunk = np.column_stack([lean, z])
    parts.append(_tube(trunk, (0.62, 0.50, 0.37, 0.30, 0.27, 0.24, 0.21), 14))
    for k in range(rng.integers(4, 6)):
        turn, rise = 2.1 * k + rng.normal(0, 0.4), rng.uniform(0.75, 1.35)
        way = np.array([np.cos(turn) * np.cos(rise), np.sin(turn) * np.cos(rise), np.sin(rise)])
        start = trunk[-1] - (0, 0, rng.uniform(0, 1.6) if k else 0)
        _branches(rng, start, way, rng.uniform(2.8, 4.2), 0.13, 3, 0.55, ends, parts, 0.10)
    return _joined(parts), _crown(rng, ends, 5200, 0.42, 0.24, 0.42)


def _redwood(rng):
    """A dawn redwood, about 18 high: a straight trunk with grooves at its foot, and whorls of feathery branches."""
    z = np.concatenate([[-0.4, 0, 0.3, 0.8, 1.6], np.linspace(3, 18, 12)])
    thick = 0.36 * (1 - z.clip(0) / 18.4) + 0.34 * np.exp(-(z + 0.4) / 0.7)
    wood = [_tube(np.column_stack([0.004 * z.clip(0) ** 1.5, 0 * z, z]), thick, 18)]
    places, ways = [], []
    for h in np.arange(3.6, 17.8, 0.21):
        turn, long = rng.uniform(0, 6.3), (0.4 + 0.235 * (18.2 - h)) * rng.uniform(0.7, 1.1)
        out = np.array([np.cos(turn), np.sin(turn), 0])
        t = np.linspace(0, 1, 6)
        path = (
            (0.004 * h**1.5, 0, h) + out * (long * t)[:, None] + (0, 0, 1) * (long * (0.32 * t - 0.42 * t**2))[:, None]
        )
        wood.append(_tube(path, 0.035 * (1.1 - t), 4))
        s = rng.uniform(0.12, 1, 34)
        places.append(np.column_stack([np.interp(s, t, path[:, k]) for k in range(3)]))
        ways.append(rng.choice((-1, 1), 34)[:, None] * (-out[1], out[0], 0) + 0.7 * out + rng.normal(0, 0.25, (34, 3)))
    places, ways = np.vstack(places), np.vstack(ways) - (0, 0, 0.35)
    return _joined(wood), _leaves(places, ways, rng.uniform(0.35, 0.75, len(places)), 0.16)


def _log(rng):
    """A fallen trunk, 1 long and 0.09 thick before scaling, broken at both ends."""
    t = np.linspace(-0.5, 0.5, 26)
    path = np.column_stack([t, 0.02 * np.sin(4 * t + 1), 0.006 * np.sin(9 * t)])
    v, f = _tube(path, 0.045 * (1 - 0.35 * (t + 0.5)) * (1 + 0.10 * rng.normal(size=26)), 16)
    v += 0.006 * rng.normal(size=v.shape) * (np.abs(v[:, :1]) > 0.46)
    return v, [*f, tuple(range(16))[::-1], tuple(range(len(v) - 16, len(v)))]


def _open(x, y):
    """Whether a place lies between the animal and the cameras or on its way, where nothing high may stand."""
    seen = (y > 0.2) & (np.hypot(x - 1, y) < 24) & (x > -9)
    return seen | ((np.abs(y) < 3.2) & (x > -14) & (x < 30))


def ground(seed=5):
    """The floodplain with everything that lies and grows on it."""
    rng = np.random.default_rng(seed)
    x = _lines(((-9, -3.2, 0.06), (-3.2, 2.5, 0.019), (2.5, 9, 0.06)), 190)
    y = _lines(((-6, -0.95, 0.06), (-0.95, 0.95, 0.019), (0.95, 7, 0.06)), 190)
    gx, gy = (a.ravel() for a in np.meshgrid(x, y, indexing="ij"))
    gz, n, m = height(gx, gy), len(x), len(y)
    i = np.arange((n - 1) * m).reshape(n - 1, m)[:, :-1].ravel()
    mesh = studio.shape("ground", np.column_stack([gx, gy, gz]), np.column_stack([i, i + m, i + m + 1, i + 1]), _mud())
    wet = (1 - step(gz - WATER, 0.004, 0.045 + 0.03 * _flat(gx, gy, 1.3, 2, 12))).clip(0, 1)
    mesh.attributes.new("wet", "FLOAT", "POINT").data.foreach_set("value", wet.astype(np.float32))
    studio.put(mesh, (0, 0, 0))
    water = studio.hazy(studio.noisy_material("water", (0.030, 0.024, 0.016), (0.040, 0.032, 0.022), 3.0, rough=0.035,
                                              bump=0.0010, specular=0.5), HAZE, *AIR)  # fmt: skip
    studio.put(studio.shape("water", 200 * np.array([(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)]), [(0, 1, 2, 3)], water),
               (0, 0, WATER))  # fmt: skip

    def level(px, py):
        return float(height(np.atleast_1d(np.float64(px)), np.atleast_1d(np.float64(py)))[0])

    bark = _color("bark", (0.040, 0.030, 0.022), (0.20, 0.155, 0.115), 0.25, 0.92, 0.02, (1, 1, 0.12))
    greens = [_color(f"leaves_{k}", dark, light, 0.35, 0.50) for k, (dark, light) in enumerate((
        ((0.030, 0.052, 0.014), (0.105, 0.150, 0.038)), ((0.044, 0.060, 0.016), (0.165, 0.185, 0.050)),
        ((0.026, 0.044, 0.018), (0.080, 0.115, 0.042)),
    ))]  # fmt: skip
    fallen = _color("fallen_leaves", (0.055, 0.032, 0.016), (0.27, 0.165, 0.075), 0.12, 0.8)

    def scatter(kinds, places, size, sink=0.0, lean=0.06):
        """Copies of plants on the ground, none in the water. Each kind is a list of meshes that belong together."""
        for px, py in places:
            pz = level(px, py)
            if pz < WATER + 0.008:
                continue
            kind, s, turn = kinds[rng.integers(len(kinds))], rng.uniform(*size), rng.uniform(0, 6.3)
            tilt = rng.normal(0, lean, 2)
            for mesh in kind:
                studio.put(mesh, (px, py, pz - sink * s), s, turn, tilt)

    def shapes(make, count, *looks):
        """Several plants of a sort. make gives one piece for each material in looks."""
        made = []
        for k in range(count):
            pieces = make(rng)
            pieces = pieces if len(looks) > 1 else (pieces,)
            made.append([
                studio.shape(make.__name__, *piece, look[k % len(look)], smooth=look is not greens)
                for piece, look in zip(pieces, looks)
            ])  # fmt: skip
        return made

    ferns, herbs = shapes(_fern, 5, greens), shapes(_herb, 6, greens)
    shrubs, broad = shapes(_shrub, 4, [bark], greens), shapes(_broad_tree, 4, [bark], greens)
    redwoods, logs = shapes(_redwood, 2, [bark], [greens[2]]), shapes(_log, 3, [bark])

    def wild(count, near, far, power, patch, least=0.0):
        """Random places in patches, off the animal's way."""
        p = studio.ring(rng, count, near, far, power) + (1.0, 0.0)
        grown = _flat(p[:, 0], p[:, 1], patch, 2, 31 + int(patch)) > least
        return p[grown & (np.abs(p[:, 1]) > 1.35 + 0.3 * np.sin(1.3 * p[:, 0]))]

    low, high = wild(2600, 1.6, 45, 1.25, 3.0, 0.02), wild(420, 6, 70, 1.0, 7.0, -0.05)
    scatter(herbs, low, (0.45, 0.95))
    scatter(ferns, wild(900, 3.0, 50, 1.1, 5.0, 0.10), (0.45, 0.85), 0.02)
    scatter(shrubs, high[~_open(*high.T)], (0.6, 1.5), 0.02)
    trees = studio.ring(rng, 420, 24, 165, 0.75)
    toward = np.array([np.cos(np.deg2rad(SUN[1])), np.sin(np.deg2rad(SUN[1]))])
    shades = (trees @ toward > 0) & (np.abs(trees @ (-toward[1], toward[0])) < 9) & (np.hypot(*trees.T) < 45)
    trees = trees[~_open(*trees.T) & ~shades]
    scatter(broad, trees[::2], (0.7, 1.45), 0.05, 0.03)
    scatter(redwoods, trees[1::4], (0.75, 1.3), 0.05, 0.015)
    scatter(broad, trees[3::4], (0.6, 1.2), 0.05, 0.03)
    for px, py, long, turn in (
        (-9.5, -8.0, 7.5, 0.5),
        (-3.0, -11.5, 6.0, -0.35),
        (9.0, -9.0, 5.0, 1.2),
        (-14, 6.5, 6.5, 2.2),
    ):
        studio.put(
            logs[rng.integers(3)][0], (px, py, level(px, py) + 0.030 * long), long, turn, (rng.uniform(0, 6), 0.02)
        )
    spread = []
    for _ in range(4):
        count = 34
        at = np.column_stack([rng.normal(0, 0.42, (count, 2)), rng.uniform(0.004, 0.012, count)])
        turn, size = rng.uniform(0, 6.3, count), rng.uniform(0.045, 0.105, count)
        way = np.column_stack([np.cos(turn), np.sin(turn), rng.normal(0.08, 0.08, count)])
        spread.append([studio.shape("litter", *_leaves(at, way, size, 0.5 * size, rng.normal(0, 0.25, count)), fallen)])
    p = studio.ring(rng, 1500, 0.8, 24, 1.0) + (1.0, 0.0)
    scatter(spread, p[_flat(p[:, 0], p[:, 1], 3.4, 2, 77) > -0.10], (0.8, 1.2), 0.0, 0.0)


def light():
    return studio.daylight(*SUN, power=4.3, sky=0.15, color=(1.0, 0.90, 0.77), pale=0.55, width=2.5)


#: Point to look at in meters, distance, azimuth, elevation, lens and f-stop, as in studio.camera(). The last renders.
CAMERAS = {
    "camera_face": ((3.22, 0.06, 1.36), 6.2, 44, 3, 100, 11),
    "camera_flank": ((0.95, 0.62, 1.55), 4.4, 62, 5, 75, 11),
    "camera_foot": ((0.20, 0.47, 0.28), 2.9, 52, 9, 75, 13),
    "camera_whole": ((0.85, 0.0, 1.22), 14.5, 43, 4.0, 62, 16),
}
