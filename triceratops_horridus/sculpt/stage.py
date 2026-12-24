"""The place the animal stands in: a floodplain of damp silt after rain, with scattered trees in the haze.

Horned dinosaurs of this time are found in mudstone almost twice as often as in sandstone, so they lived on the
floodplain, away from the rivers (Lyson and Longrich 2011). About nine of ten kinds of leaves from there belong to
broad-leaved plants (Johnson 2006), and at one site with a dinosaur a dawn redwood came third, after two broad-leaved
trees (Beatty et al. 2022). Both are abstracts. No source that was opened names grass, so there is none. Where things
stand, the puddles, the colors and the light are chosen. Lengths here are meters.
"""

import numpy as np

from sculptkit import studio
from sculptkit.pattern import noise
from sculptkit.surface import step
from spec import SPEC, foot_frame

#: The sun's height and direction in degrees: 0 is ahead of the animal, 90 to its left. It shines across the flank.
SUN = (31, 98)
#: The strength of the sky, and the haze: its color is what this sky shows at the horizon, so that the plain has no edge.
SKY = 0.072
HAZE = (0.955, 1.0, 0.99)
#: Where the haze begins, how many meters it takes to thicken, and how bright it is.
AIR = (20.0, 115.0, 12.3 * SKY)
#: The level of the water, and of the ground round the feet, which press their prints down to 0. How damp those get.
WATER, GROUND, DAMP = -0.030, 0.024, 0.55
#: How far a foot steps, as in the walk. The prints of the steps before lie behind the animal.
STRIDE = SPEC["movement"]["walk"]["stride"]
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


def soles():
    """What presses the ground at rest: circles of the pad and the toes in x, y and radius, for each foot."""
    out = {}
    for part, toes in (("hand", "fingers"), ("hind_foot", "toes")):
        c, frame = SPEC[part], foot_frame(part)
        round_pad = [(c["column"][0][1], c["column"][0][2], c["column"][0][3] + 12)]
        for toe in c["digits"].values():
            a, r = np.deg2rad(toe["turn"]), 0.5 * toe["width"] + 8
            round_pad.append((toe["tip"][0] - r * np.cos(a), toe["tip"][1] - r * np.sin(a), r))
        x, y, r = np.array(round_pad, float).T
        x, y, _ = frame(np.column_stack([x, y, 0 * x])).T
        for side, sign in (("left", 1), ("right", -1)):
            out[f"{side}_{toes}"] = np.column_stack([x, sign * y, r]) / 1000
    return out


def _feet():
    """The prints at rest and of the steps before: their circles, and how many steps ago each was made."""
    out = []
    for foot, circles in soles().items():  # A hind foot steps into the print of the hand before it.
        side = 1 if foot.startswith("left") else -1
        for k in range(6):
            back = 0 if k == 0 else STRIDE * (k - (0.5 if side < 0 else 0)) + 0.03 * np.sin(5.1 * k + side)
            out.append((circles - (back, 0, 0), k))
    return out


def prints(x, y, feet=None):
    """The marks of the feet: how high the ground lies in and beside them, where nothing else shapes it, and where the
    mud is freshly pressed. Water stands in the older ones. feet are other prints than those of the animal at rest.
    """
    high, clear, fresh = np.zeros(len(x)), np.ones(len(x)), np.zeros(len(x))
    for circles, ago in feet or _feet():
        middle = circles[:, :2].mean(0)
        near = np.flatnonzero((np.abs(x - middle[0]) < 0.75) & (np.abs(y - middle[1]) < 0.75))
        away = np.min([np.hypot(x[near] - a, y[near] - b) - r for a, b, r in circles], axis=0)
        away += 0.022 * _flat(x[near], y[near], 0.16, 2, 41)
        inside = 1 - step(away, -0.006, 0.022)
        rim = 0.024 * 0.8**ago * np.exp(-(((away - 0.050) / 0.036) ** 2))
        rim *= 1 + 1.3 * _flat(x[near], y[near], 0.24, 2, 42)
        floor = WATER - 0.012 + 0.002 * ago if ago else -0.004
        high[near] = high[near] * (1 - inside) + floor * inside + rim * (1 - inside)
        clear[near] *= 1 - inside
        fresh[near] = np.maximum(fresh[near], np.exp(-((away.clip(0) / 0.11) ** 2)) * 0.6**ago)
    return high, clear, fresh


def press(x, y, z, step, gap=0.0):
    """The ground z after one more step of the walk, and how damp it is there. What lies on it keeps this gap."""
    high, clear, fresh = prints(x, y, [(soles()[step.foot] + (*step.shift, 0), 0)])
    return z * clear + high + gap * (1 - clear), DAMP * fresh


def flatten(x, y, z, step):
    """The same for the corners of fallen leaves: a foot presses them flat onto the mud."""
    return press(x, y, z, step, LEAF_GAP)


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
    pressed, clear, _ = prints(x, y)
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
    # From 0 beside a crack to 1 in it. Cracks open where the mud has dried, not all alike, and none where it is wet.
    patchy = nodes.new("ShaderNodeTexNoise")
    patchy.inputs["Scale"].default_value = 0.9
    links.new(where.outputs["Object"], patchy.inputs["Vector"])
    dry = math("MULTIPLY_ADD", patchy.outputs[0], 3.6, -1.35)
    dry = math("MINIMUM", math("MAXIMUM", math("SUBTRACT", dry, math("MULTIPLY", wet, 2.2)), 0.0), 1.0)
    narrow = math("DIVIDE", crack.outputs["Distance"], math("MULTIPLY_ADD", dry, 0.034, 0.004))
    open_ = math("MULTIPLY", math("MAXIMUM", math("SUBTRACT", 1.0, narrow), 0.0), math("SQRT", dry))
    dark = math("SUBTRACT", math("MULTIPLY_ADD", wet, -0.50, 1.0), math("MULTIPLY", open_, 0.42))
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
#: How far a fallen leaf stays over the ground.
LEAF_GAP = 0.002
#: The same in two triangles, for trees that stand far away.
FAR_LEAF, FAR_FACES = np.array([(0, 0, 0), (0.5, -0.5, 0.05), (0.5, 0.5, 0.05), (1, 0, -0.18)]), ((0, 2, 1), (1, 2, 3))


def _leaves(places, ways, long, wide, turn=None, leaf=LEAF, faces=LEAF_FACES):
    """Many leaves at once: where each begins, where it points, and its length and width. turn rolls it round its middle."""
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


def _trodden(rng, kinds, places):
    """Fallen leaves where the feet come. Each lies on the ground by itself, because a whole patch would hang over the
    prints and stick in the feet. None lies on a steep edge. Gives their vertices and faces, and the kind of each face.
    """
    leaves, which = [], []
    for place in places:
        k, turn, size = rng.integers(len(kinds)), rng.uniform(0, 6.3), rng.uniform(0.8, 1.2)
        c, s = size * np.cos(turn), size * np.sin(turn)
        leaves.append(kinds[k][0] @ ((c, s, 0), (-s, c, 0), (0, 0, size)) + (*place, 0))
        which.append(np.full(len(leaves[-1]) // len(LEAF), k))
    v, which = np.vstack(leaves), np.concatenate(which)
    below, clear = height(*v[:, :2].T), prints(*v[:, :2].T)[1]
    v, below, clear = v.reshape(-1, len(LEAF), 3), below.reshape(-1, len(LEAF)), clear.reshape(-1, len(LEAF))
    v[:, :, 2] = below + LEAF_GAP + clear * (v[:, :, 2] - v[:, :, 2].min(1, keepdims=True))
    level = np.ptp(below, axis=1) < 0.5 * np.linalg.norm(v[:, -1, :2] - v[:, 0, :2], axis=1)
    faces = [tuple(len(LEAF) * i + k for k in face) for i in range(level.sum()) for face in LEAF_FACES]
    return v[level].reshape(-1, 3), faces, np.repeat(which[level], len(LEAF_FACES))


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
        parts.append(_tube(spine, np.linspace(0.0045, 0.0012, 30), 3))
        for sign in (1, -1):
            places.append(spine[4:])
            ways.append((sign * across + 0.42 * along - (0, 0, 0.12) + rng.normal(0, 0.05, (30, 3)))[4:])
            long.append(size[4:])
            wide.append(np.full(26, 0.036 * reach))
    return _joined([*parts, _leaves(np.vstack(places), np.vstack(ways), np.concatenate(long), np.concatenate(wide))])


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


def _crown(rng, ends, count, long, wide, reach, *leaf):
    """Leaves scattered round the ends of the twigs."""
    places, ways = (np.array(a) for a in zip(*ends))
    k = rng.integers(0, len(places), count)
    way = ways[k] + rng.normal(0, 0.7, (count, 3)) - (0, 0, 0.25)
    size = rng.uniform(0.75, 1.25, count)
    places = places[k] + rng.normal(0, reach, (count, 3))
    return _leaves(places, way, long * size, wide * size, rng.uniform(-0.8, 0.8, count), *leaf)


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
    return _joined(parts), _crown(rng, ends, 26000, 0.21, 0.12, 0.45, FAR_LEAF, FAR_FACES)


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


def _log(rng, long):
    """A fallen trunk of this length, with long ridges of bark, stubs of branches and splintered ends."""
    count, around = int(14 * long), 72
    t = np.linspace(-0.5, 0.5, count)
    thick = 0.052 * long * (1 - 0.40 * (t + 0.5))
    path = np.column_stack([long * t, 0.022 * long * np.sin(3.6 * t + 1), 0.006 * long * np.sin(7 * t)])
    v, f = _tube(path, thick, around)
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
        stub, faces = _tube(path[k] + steps * way, thick[k] * np.linspace(0.32, 0.17, 5), 9)
        parts.append((stub, [*faces, tuple(range(len(stub) - 9, len(stub)))]))
    return _joined(parts)


def _stick(rng):
    """A thin dead branch on the ground, about 0.8 long."""
    parts, ends = [], []
    _branches(
        rng, (-0.4, 0, 0.012), np.array([1.0, 0.1, 0.0]), rng.uniform(0.5, 0.8), 0.012, 1, 0.45, ends, parts, 0.10
    )
    v, f = _joined(parts)
    return v * (1, 1, 0.22) + (0, 0, 0.008), f


def _open(x, y):
    """Where nothing high may stand: on the animal's way, between it and the cameras, and behind its horns, which
    stand out best against the haze.
    """
    seen = (y > 0.2) & (np.hypot(x - 1, y) < 24) & (x > -9)
    target, distance, turn = CAMERAS["camera_whole"][:3]
    ahead = np.array([-np.cos(np.deg2rad(turn)), -np.sin(np.deg2rad(turn))])
    x, y = x - target[0], y - target[1]
    far, right = x * ahead[0] + y * ahead[1] + distance, x * ahead[1] - y * ahead[0]
    horns = (far > distance) & (far < 75) & (np.abs(right / far.clip(1) + 0.155) < 0.085)
    x, y = x + target[0], y + target[1]
    return seen | horns | ((np.abs(y) < 3.2) & (x > -14) & (x < 30))


def ground(seed=5):
    """The floodplain with everything that lies and grows on it."""
    rng = np.random.default_rng(seed)
    x = _lines(((-9, -3.2, 0.06), (-3.2, 7.2, 0.019), (7.2, 9, 0.06)), 900)
    y = _lines(((-6, -0.95, 0.06), (-0.95, 0.95, 0.019), (0.95, 7, 0.06)), 900)
    gx, gy = (a.ravel() for a in np.meshgrid(x, y, indexing="ij"))
    gz, n, m = height(gx, gy), len(x), len(y)
    i = np.arange((n - 1) * m).reshape(n - 1, m)[:, :-1].ravel()
    mesh = studio.shape("ground", np.column_stack([gx, gy, gz]), np.column_stack([i, i + m, i + m + 1, i + 1]), _mud())
    wet = (1 - step(gz - WATER, 0.004, 0.045 + 0.03 * _flat(gx, gy, 1.3, 2, 12))).clip(0, 1)
    wet = np.maximum(wet, DAMP * prints(gx, gy)[2])
    mesh.attributes.new("wet", "FLOAT", "POINT").data.foreach_set("value", wet.astype(np.float32))
    studio.put(mesh, (0, 0, 0))
    water = studio.hazy(studio.noisy_material("water", (0.030, 0.024, 0.016), (0.040, 0.032, 0.022), 3.0, rough=0.035,
                                              bump=0.0010, specular=0.5), HAZE, *AIR)  # fmt: skip
    studio.put(studio.shape("water", 900 * np.array([(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)]), [(0, 1, 2, 3)], water),
               (0, 0, WATER))  # fmt: skip

    bark = _color("bark", (0.040, 0.030, 0.022), (0.20, 0.155, 0.115), 0.25, 0.92, 0.02, (1, 1, 0.12))
    greens = [_color(f"leaves_{k}", dark, light, 0.35, 0.50) for k, (dark, light) in enumerate((
        ((0.030, 0.052, 0.014), (0.105, 0.150, 0.038)), ((0.044, 0.060, 0.016), (0.165, 0.185, 0.050)),
        ((0.026, 0.044, 0.018), (0.080, 0.115, 0.042)),
    ))]  # fmt: skip
    fallen = [_color(f"fallen_{k}", dark, light, 0.12, 0.8) for k, (dark, light) in enumerate((
        ((0.045, 0.030, 0.018), (0.21, 0.140, 0.078)), ((0.022, 0.016, 0.011), (0.085, 0.056, 0.034)),
        ((0.050, 0.026, 0.014), (0.165, 0.080, 0.036)), ((0.070, 0.052, 0.030), (0.25, 0.185, 0.105)),
    ))]  # fmt: skip

    def scatter(kinds, places, size, sink=0.0, lean=0.06):
        """Copies of plants on the ground, none in the water. Each kind is a list of meshes that belong together."""
        for px, py, pz in zip(*places.T, height(*places.T)):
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
    redwoods, sticks = shapes(_redwood, 2, [bark], [greens[2]]), shapes(_stick, 5, [bark])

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
    lying = _color("lying_bark", (0.036, 0.028, 0.020), (0.19, 0.15, 0.11), 0.22, 0.92, 0.02, (0.12, 1, 1))
    for px, py, long, turn, sink in (
        (-9.4, -3.4, 7.0, 2.62, 0.10),
        (-16.0, -15.0, 8.0, 0.2, 0.12),
        (13.0, -13.0, 6.0, 1.2, 0.05),
    ):
        place = (px, py, height(np.array([px]), np.array([py]))[0] + 0.052 * long - sink)
        studio.put(studio.shape("log", *_log(rng, long), lying), place, 1.0, turn, (rng.uniform(0, 6), 0.015))
    scatter(sticks, wild(130, 1.8, 20, 1.0, 2.0, -0.2), (0.5, 1.5), 0.0, 0.02)
    spread, kinds = [], []
    for k in range(8):
        count = rng.integers(12, 30)
        at = np.column_stack([rng.normal(0, 0.45, (count, 2)), rng.uniform(0.003, 0.014, count)])
        turn, size = rng.uniform(0, 6.3, count), rng.uniform(0.035, 0.095, count)
        way = np.column_stack([np.cos(turn), np.sin(turn), rng.normal(0.02, 0.07, count)])
        wide = rng.uniform(0.34, 0.55) * size
        kinds.append(_leaves(at, way, size, wide, rng.normal(0, 0.2, count), LEAF * (1, 1, 0.45)))
        spread.append([studio.shape("litter", *kinds[k], fallen[k % 4])])
    p = studio.ring(rng, 2300, 0.8, 24, 1.0) + (1.0, 0.0)
    p = p[_flat(p[:, 0], p[:, 1], 3.4, 2, 77) > -0.08]
    trodden = (np.abs(p[:, 0] + 0.7) < 9.5) & (np.abs(p[:, 1]) < 2.2)  # From its oldest print to the end of its walk.
    scatter(spread, p[~trodden], (0.8, 1.2), 0.0, 0.0)
    v, faces, kind = _trodden(rng, kinds, p[trodden])
    mesh = studio.shape("trodden_leaves", v, faces, fallen[0])
    for look in fallen[1:]:
        mesh.materials.append(look)
    mesh.polygons.foreach_set("material_index", kind % len(fallen))
    studio.put(mesh, (0, 0, 0))


def light():
    """A low sun in thin haze."""
    return studio.daylight(*SUN, power=5.4, sky=SKY, color=(1.0, 0.88, 0.72), pale=0.55, width=1.6)


#: Point to look at in meters, distance, azimuth, elevation, lens and f-stop, as in studio.camera(). The last renders.
CAMERAS = {
    "camera_face": ((3.08, 0.06, 1.44), 7.2, 44, 3, 80, 11),
    "camera_whole": ((0.85, 0.0, 1.22), 14.5, 43, 4.0, 66, 16),
}
