"""The finished animal's materials, and the place it stands in: the dunes of the Djadokhta at the end of the afternoon.

The rock that Velociraptor is found in was wind-blown sand: red to pale orange, rippled, with layers that dip by 25
degrees (Dingus 2008); 31 is the slope that Loope 1999 calculate with for the steep side of a dune. Fossil roots show
that plants grew there (Dashzeveg 2005), but not which ones: the shrubs and the missing grass are a choice. Lengths here
are meters.
"""

import bpy
import numpy as np

import vanes
from adult import TOES, number
from sculptkit import atlas, studio
from sculptkit.pattern import noise
from sculptkit.surface import step

#: The sun's height and direction in degrees: 0 is ahead of the animal, 90 to its left. It stands low and shines across
#: the ripples.
SUN = (17, 28)
#: The ways the wind blows that made the dunes and the ripples. They lie across it, their steep sides away from it.
DUNE_WIND, WIND = np.array([0.94, -0.342]), np.array([0.45, 0.893])
HAZE = (0.74, 0.62, 0.52)
#: Where the haze begins, how many meters it takes to thicken, and how bright it is.
AIR = (14.0, 260.0, 0.62)
#: The mean height of the sand around the animal. Its feet press it down to about 0.
LEVEL = 0.0037
#: How much farther the ground is rippled and level while the animal walks, in meters.
AHEAD = 2.4


def feather_material(name, color, barbs, edge, uv="barbs", rough=0.72):
    """Soft feathers. barbs is the image that vanes.Close draws, for what the color image is too coarse for. edge says
    how far in from the edge of its feather each place lies: there the ends of the barbs lie free."""
    material = bpy.data.materials.new(name)
    nodes, links = material.node_tree.nodes, material.node_tree.links
    shader = nodes["Principled BSDF"]
    base = studio.texture_node(material, color, (-900, 300), "MuJoCo")
    place = nodes.new("ShaderNodeUVMap")
    place.uv_map, place.location = uv, (-1150, -100)
    close = studio.texture_node(material, barbs, (-900, -100))
    links.new(place.outputs[0], close.inputs["Vector"])
    parts = nodes.new("ShaderNodeSeparateColor")
    parts.location = (-620, -100)
    links.new(close.outputs[0], parts.inputs[0])

    def math(operation, first, second, third=None):
        node = nodes.new("ShaderNodeMath")
        node.operation = operation
        for socket, value in zip(node.inputs, (first, second, third)):
            if isinstance(value, bpy.types.NodeSocket):
                links.new(value, socket)
            elif value is not None:
                socket.default_value = value
        return node.outputs[0]

    tone = math("MULTIPLY_ADD", parts.outputs[0], 0.42, 0.79)
    tone = math("MULTIPLY", tone, math("MULTIPLY_ADD", parts.outputs[2], -0.24, 1.0))
    scaled = nodes.new("ShaderNodeVectorMath")
    scaled.operation = "SCALE"
    links.new(base.outputs[0], scaled.inputs[0])
    links.new(tone, scaled.inputs["Scale"])
    links.new(scaled.outputs[0], shader.inputs["Base Color"])
    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value, bump.inputs["Distance"].default_value = 0.8, 0.0004
    links.new(parts.outputs[1], bump.inputs["Height"])
    links.new(bump.outputs[0], shader.inputs["Normal"])
    shader.inputs["Roughness"].default_value, shader.inputs["Specular IOR Level"].default_value = rough, 0.22
    shader.inputs["Sheen Weight"].default_value, shader.inputs["Sheen Roughness"].default_value = 0.22, 0.45
    material["mujoco_specular"], material["mujoco_shininess"] = 0.04, 0.08

    # Between the free ends one sees through. Only Cycles shows that: MuJoCo and the website have no such edges, and the
    # exporters read the first output, where the feathers are whole.
    away, free = studio.texture_node(material, edge, (-900, -500)), nodes.new("ShaderNodeAttribute")
    free.attribute_name, free.location = "free", (-900, -800)
    length = math("MULTIPLY", free.outputs["Fac"], math("MULTIPLY_ADD", parts.outputs[0], 1.4, -0.30))
    beyond = math("SUBTRACT", math("MULTIPLY", away.outputs[0], vanes.EDGE), length)
    whole = math("MULTIPLY_ADD", beyond, 1.2, 0.5)  # Their ends are finer than a pixel, so they thin out softly.
    clear, mixed = nodes.new("ShaderNodeBsdfTransparent"), nodes.new("ShaderNodeMixShader")
    for value, socket in zip((whole, clear.outputs[0], shader.outputs[0]), mixed.inputs):
        links.new(value, socket)
    shown = nodes.new("ShaderNodeOutputMaterial")
    shown.target, shown.location = "CYCLES", (600, -300)
    links.new(mixed.outputs[0], shown.inputs["Surface"])
    return material


def materials(folder, skin):
    """One material for each mesh of the animal, from the images in folder and the relief's depths in skin.npz."""

    def image(name, space="sRGB"):
        return studio.picture(next(folder.glob(f"{name}.*")), space)

    def relief(name):
        return image(f"{name}_relief", "Non-Color")

    out = {
        "hide": studio.skin_material(
            "bare_skin", image("hide_color"), relief("hide"), float(skin["hide_depth"]), rough=(0.80, 0.50),
            specular=0.35, flesh=0.10, shine=(0.12, 0.15),
        ),
        "plumage": feather_material(
            "feathers", image("plumage_color"), image("barbs", "Non-Color"), image("plumage_edge", "Non-Color")
        ),
        "quills": studio.skin_material(
            "flight_feathers", image("quills_color"), relief("quills"), float(skin["quills_depth"]), rough=(0.70, 0.50),
            specular=0.28, flesh=0.0, sheen=0.10, shine=(0.06, 0.12),
        ),
        "claws": studio.skin_material(
            "horn", image("claws_color"), relief("claws"), float(skin["claws_depth"]), rough=(0.66, 0.52),
            specular=0.30, flesh=0.0, shine=(0.30, 0.30),
        ),
        "eyes": studio.plain_material("eye", image("eyes_color"), 0.30, coat=1.0),
    }  # fmt: skip
    # Blender mirrors the sky in the wet eye. The others get a picture with a spot of light on it.
    studio.texture_node(out["eyes"], image("eyes_mujoco"), (-400, 650), "MuJoCo")
    # The film of tears is not quite smooth: the sun in it is a spot that one can see, and the horizon is no hard line.
    wet = out["eyes"].node_tree.nodes["Principled BSDF"].inputs
    wet["Coat Roughness"].default_value, wet["Coat IOR"].default_value = 0.07, 1.42
    return out


def standing(form, skin, folder):
    """The animal in its rest pose, without a rig, to look at its surface."""
    collection = bpy.data.collections.new("Skin")
    bpy.context.scene.collection.children.link(collection)
    for name, material in materials(folder, skin).items():
        v, f, uv = form[f"{name}_v"], form[f"{name}_f"], skin[f"{name}_uv"]
        obj = atlas.make_mesh(name, v / 1000, f, collection)
        finish(obj.data, f, skin, name)
        obj.data.uv_layers.new(name="UVMap").uv.foreach_set(
            "vector", (uv[f] if uv.ndim == 2 else uv).astype(np.float32).ravel()
        )
        if name == "plumage":
            obj.data.uv_layers.new(name="barbs").uv.foreach_set(
                "vector", skin["plumage_barbs"][f].astype(np.float32).ravel()
            )
        obj.data.materials.append(material)


def finish(mesh, f, skin, name):
    """Give a mesh of feathers the normals that let the light run on from one to the next, and the length of the free
    ends of their barbs."""
    if f"{name}_n" in skin:
        mesh.normals_split_custom_set_from_vertices(skin[f"{name}_n"].astype(np.float32))
    if f"{name}_free" in skin:
        mesh.attributes.new("free", "FLOAT", "POINT").data.foreach_set("value", skin[f"{name}_free"])


def _flat(x, y, size, octaves=1, seed=0):
    """Noise over the ground. x, y and size are meters."""
    return noise(np.column_stack([x, y, np.zeros_like(x)]), size, octaves, seed)


def dunes(x, y):
    """The large shapes: low, long dunes around a flat hollow where the animal is."""
    s, across = DUNE_WIND[0] * x + DUNE_WIND[1] * y, DUNE_WIND[0] * y - DUNE_WIND[1] * x
    s = s + 5.0 * _flat(across, 0 * s, 34, 2, 5) + 1.2 * _flat(x, y, 11, 2, 6)
    phase = ((s + 19.0) / 38.0) % 1.0
    # A long climb with the wind, a crisp crest, and a slip face at the angle of rest.
    profile = np.where(phase < 0.86, (phase / 0.86) ** 1.6, 1 - step((phase - 0.86) / 0.14, 0.0, 1.0) ** 0.8)
    away = np.hypot(x - 1.0, y)
    height = np.interp(away, [15, 40, 140], [1.7, 2.6, 7.0]) * (0.85 + 0.6 * _flat(across, s, 45, 2, 7)) * profile
    return height * step(away, 6.0, 20.0) + 0.05 * _flat(x, y, 2.6, 2, 8) * step(away, 0.8, 3.0)


def ripples(x, y):
    """Wind ripples about 9 cm apart: from 0 in their troughs to 1 on their crests."""
    s = WIND[0] * x + WIND[1] * y + 0.055 * _flat(x, y, 0.42, 2, 11) + 0.10 * _flat(x, y, 1.7, 1, 12)
    phase = (s / 0.088) % 1.0
    saw = np.where(phase < 0.72, phase / 0.72, (1 - phase) / 0.28)
    # Round troughs and crisp crests.
    return saw**1.35 * np.clip(0.85 + 0.5 * _flat(x, y, 0.5, 2, 13), 0.35, 1.1)


def tracks():
    """Where the feet stand and where they stood before: places, side and how much the wind has filled the print.

    The strides and the narrow track are those of the walk. The track is the distance between the third toes: the
    middles of the prints lie farther apart, because the fourth toe stands outside the third. At rest the feet are
    wider apart.
    """
    out = [(0.0, 0.0, 1, 0.0), (0.0, 0.0, -1, 0.0)]
    stride, inward = number("movement", "stride") / 1000, (number("movement", "track") / 2 - TOES[3][0][1]) / 1000
    for k in range(1, 9):
        side = 1 if k % 2 else -1
        uneven = 0.007 * np.sin(2.4 * k)
        out.append((-0.5 * stride * k + uneven, inward * side, side, min(0.10 + 0.07 * k, 0.75)))
    return out


def prints(x, y, where=None):
    """The marks of the feet: how deep they are pressed in and how far the sand is pushed up beside them, in meters.

    Two toes and the round pad behind them leave a mark. The second toe, held up, only touches with its root. where are
    other prints than those of tracks().
    """
    deep, clear = np.zeros(len(x)), np.ones(len(x))
    for px, py, side, filled in tracks() if where is None else where:
        near = np.flatnonzero((np.abs(x - px - 0.10) < 0.20) & (np.abs(y - py - 0.05 * side) < 0.14))
        q = np.column_stack([x[near] - px, (y[near] - py) * side]) * 1000
        away = np.full(len(near), 1e3)
        for toe, half in ((3, 6.6), (4, 6.0)):
            line = TOES[toe][:, :2]
            for a, b in zip(line[:-1], line[1:]):
                t = np.clip((q - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1)
                away = np.minimum(away, np.linalg.norm(q - a - t[:, None] * (b - a), axis=1) - half)
        for place, half in ((TOES[3][0][:2] + (1.0, 3.0), 13.0), (TOES[2][0][:2] + (4.0, 0.0), 6.0)):
            away = np.minimum(away, np.linalg.norm(q - place, axis=1) - half)
        away += 1.6 * _flat(*(q.T), 9, 2, 21 + int(1000 * abs(px)))
        pressed = -0.0075 * (1 - step(away, -4.5, 3.0)) + 0.0032 * np.exp(-(((away - 7.5) / 5.5) ** 2))
        deep[near] += pressed * (1 - filled)
        clear[near] *= 1 - (1 - step(away, 6, 34)) * (1 - 0.6 * filled)
    return deep, clear


def lines(fine, near, reach, rough=0.015, count=62):
    """Places of grid lines along one axis: fine from fine[0] to fine[1], wider over near, then ever wider to reach."""
    a = np.arange(fine[0], fine[1], fine[2])
    b, c = np.arange(near[0], fine[0], rough), np.arange(fine[1], near[1], rough)
    grow = np.linspace(0, 1, count + 1)[1:]
    low, high = (
        near[0] - (reach + near[0]) * grow**3.4 - 0.02 * grow,
        near[1] + (reach - near[1]) * grow**3.4 + 0.02 * grow,
    )
    return np.concatenate([low[::-1], b, a, c, high])


def _wide(x, y, ahead=0.0):
    """Where the grid is too wide for ripples: from 0 around the animal to 1. ahead is how much farther it goes."""
    beyond = np.abs(x - 1.0 - ahead / 2) - 3.0 - ahead / 2
    return step(np.hypot(np.maximum(beyond, 0), np.maximum(np.abs(y) - 0.9, 0)), 0.2, 1.2)


def height(x, y, where=None, ahead=0.0):
    """The ground everywhere. Where the animal stands it is about 0. where and ahead are as in prints() and _wide()."""
    pressed, clear = prints(x, y, where)
    shown, land = 1 - _wide(x, y, ahead), dunes(x, y)
    if ahead:  # The way is level. Beside it the ground stays as it is, with the things that lie on it.
        land *= step(np.hypot(x - np.clip(x, 0, 4 + ahead), y), 0.25, 1.05)
    return land + shown * (0.0092 * clear * (ripples(x, y) - 0.40)) + LEVEL * shown + pressed


def walked(places, steps):
    """Where the points of the ground lie while the animal walks, from where they lie at rest. For tracks.tread().

    The lines of the grid move ahead with the animal and stand close together where its feet come down. The prints of
    the animal at rest are gone, and those of the steps before the walk are there instead.
    """
    x, line = np.unique(places[:, 0], return_inverse=True)
    stride = number("movement", "stride") / 1000
    older = [(s.shift[0] - k * stride, s.shift[1], _side(s), 0.2 + 0.14 * k) for k in (1, 2, 3) for s in steps[:2]]
    # A print lies 0.02 to 0.21 m ahead of its place. There the lines are 7 mm apart, and 24 mm between two prints.
    near, on = (x > -2.2) & (x < 4), np.linspace(-2.2, 4 + AHEAD, 8600)
    away = np.min([np.abs(on - at - 0.114) for at, *_ in [*(s.shift for s in steps), *older]], axis=0)
    much = np.cumsum(1 + 2.4 * (1 - step(away, 0.085, 0.125)))
    x = np.where(x < 4, x, x + AHEAD * (150 - x) / 146)  # Less and less toward the horizon at 150 m.
    x[near] = np.interp(np.linspace(much[0], much[-1], near.sum() + 2)[1:-1], much, on)
    x, y = x[line], places[:, 1]
    return np.column_stack([x, y, height(x, y, older, AHEAD)])


def press(x, y, z, made):
    """How high the ground z lies after a step of the walk. For tracks.tread(). A print turns with the third toe."""
    root = made.shift + TOES[3][0][:2] / 1000 * (1, _side(made))
    c, s = np.cos(made.turn), np.sin(made.turn)
    x, y = ((np.column_stack([x, y]) - root) @ ((c, -s), (s, c)) + root).T
    deep, clear = prints(x, y, [(*made.shift, _side(made), 0.0)])
    return LEVEL + (z - LEVEL) * clear + deep, 0.0


def _side(made):
    return 1 if made.foot.startswith("l_") else -1


def sand():
    """Fine red to pale orange sand. Far away, where the grid is too wide for ripples, a bump map draws them."""
    material = studio.noisy_material("sand", (0.345, 0.172, 0.090), (0.52, 0.292, 0.168), 0.9, rough=0.95, bump=0.0012,
                                     detail=10, ends=(0.36, 0.70), specular=0.12)  # fmt: skip
    nodes, links = material.node_tree.nodes, material.node_tree.links
    shader = nodes["Principled BSDF"]
    where = next(n for n in nodes if n.type == "TEX_COORD")

    def math(operation, *values):
        node = nodes.new("ShaderNodeMath")
        node.operation = operation
        for socket, value in zip(node.inputs, values):
            if isinstance(value, bpy.types.NodeSocket):
                links.new(value, socket)
            else:
                socket.default_value = value
        return node.outputs[0]

    turned = nodes.new("ShaderNodeMapping")
    turned.vector_type = "POINT"
    turned.inputs["Rotation"].default_value[2] = -float(np.arctan2(WIND[1], WIND[0]))
    links.new(where.outputs["Object"], turned.inputs[0])
    wave = nodes.new("ShaderNodeTexWave")
    wave.wave_profile, wave.bands_direction = "SAW", "X"
    wave.inputs["Scale"].default_value, wave.inputs["Distortion"].default_value = 0.314 / 0.095, 2.4
    wave.inputs["Detail"].default_value, wave.inputs["Detail Scale"].default_value = 2.0, 0.45
    links.new(turned.outputs[0], wave.inputs["Vector"])
    far = nodes.new("ShaderNodeAttribute")
    far.attribute_name = "far"
    # Grains 0.4 mm across, each with a tone of its own.
    grains = nodes.new("ShaderNodeTexVoronoi")
    grains.inputs["Scale"].default_value = 2500.0
    links.new(where.outputs["Object"], grains.inputs["Vector"])
    tone = nodes.new("ShaderNodeSeparateColor")
    links.new(grains.outputs["Color"], tone.inputs[0])
    raised = math("MULTIPLY_ADD", math("MULTIPLY", wave.outputs[1], far.outputs["Fac"]), 0.010,
                  math("MULTIPLY", grains.outputs["Distance"], -0.00022))  # fmt: skip
    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Distance"].default_value = 1.0
    links.new(raised, bump.inputs["Height"])
    before = shader.inputs["Normal"].links[0].from_socket
    links.new(before, bump.inputs["Normal"])
    links.new(bump.outputs[0], shader.inputs["Normal"])
    speckle = nodes.new("ShaderNodeVectorMath")
    speckle.operation = "SCALE"
    links.new(shader.inputs["Base Color"].links[0].from_socket, speckle.inputs[0])
    links.new(math("MULTIPLY_ADD", tone.outputs[0], 0.50, 0.75), speckle.inputs["Scale"])
    links.new(speckle.outputs[0], shader.inputs["Base Color"])
    return studio.hazy(material, HAZE, *AIR)


def shrub(rng, material, name="shrub"):
    """A low dry shrub about 1 m across before scaling: stems that fork again and again, with a few curled leaves."""
    v, f = [], []

    def twig(start, way, length, thick, level):
        points, p = [start], start
        for _ in range(4):
            way = way + rng.normal(0, 0.16, 3) + (0, 0, 0.05)
            way = way / np.linalg.norm(way)
            p = p + way * length / 4
            points.append(p)
        side = np.cross(way, (0.3, 0.2, 1.0))
        side /= np.linalg.norm(side)
        other = np.cross(way, side)
        first = len(v)
        for i, p in enumerate(points):
            r = thick * (1 - 0.55 * i / 4)
            v.extend(p + r * (np.cos(a) * side + np.sin(a) * other) for a in (0, 2.09, 4.19))
        for i in range(4):
            for j in range(3):
                a, b = first + 3 * i + j, first + 3 * i + (j + 1) % 3
                f.append((a, b, b + 3, a + 3))
        if level:
            for _ in range(rng.integers(2, 5)):
                at = points[rng.integers(2, 5)]
                spread = way + rng.normal(0, 0.55, 3)
                twig(at, spread / np.linalg.norm(spread), length * rng.uniform(0.5, 0.8), thick * 0.55, level - 1)
        elif rng.random() < 0.55:
            for _ in range(2):
                at, a, b = points[rng.integers(2, 5)], rng.normal(0, 0.012, 3), rng.normal(0, 0.012, 3)
                n = len(v)
                v.extend((at, at + a + way * 0.012, at + a + b + way * 0.030, at + b + way * 0.014))
                f.append((n, n + 1, n + 2, n + 3))

    for _ in range(rng.integers(8, 13)):
        turn, rise = rng.uniform(0, 2 * np.pi), rng.uniform(0.35, 1.3)
        way = np.array([np.cos(turn) * np.cos(rise), np.sin(turn) * np.cos(rise), np.sin(rise)])
        twig(0.05 * way - (0, 0, 0.05), way, rng.uniform(0.24, 0.38), 0.0085, 3)
    return studio.shape(name, v, f, material, smooth=False)


def tube(rng, material):
    """A chalky tube that formed around a root, as the wind digs them out of the sand. 1 m long before scaling."""
    t = np.linspace(-0.5, 0.5, 14)
    path = np.column_stack([t, 0.10 * np.sin(5 * t + rng.uniform(0, 6)), 0.05 * np.sin(8 * t + rng.uniform(0, 6))])
    turn = np.linspace(0, 2 * np.pi, 9, endpoint=False)
    r = 0.055 * (1 + 0.35 * np.sin(11 * t + rng.uniform(0, 6)) * 0.5 + 0.12 * rng.normal(size=14))
    v = path[:, None] + r[:, None, None] * np.stack([0 * turn, np.cos(turn), np.sin(turn)], -1)[None]
    i = np.arange(14 * 9).reshape(14, 9)
    a, b = i[:-1], np.roll(i, -1, 1)[:-1]
    f = np.stack([a, b, b + 9, a + 9], -1).reshape(-1, 4).tolist() + [i[0][::-1].tolist(), i[-1].tolist()]
    return studio.shape("root_tube", v.reshape(-1, 3), f, material)


def ground(seed=8):
    """The dunes with everything that lies and grows on them. Returns the ground alone."""
    rng = np.random.default_rng(seed)
    x, y = lines((-2.62, 0.24, 0.0042), (-3.0, 4.0), 150.0), lines((-0.125, 0.125, 0.0042), (-0.95, 0.95), 150.0)
    gx, gy = (a.ravel() for a in np.meshgrid(x, y, indexing="ij"))
    n, m = len(x), len(y)
    i = np.arange((n - 1) * m).reshape(n - 1, m)[:, :-1].ravel()
    mesh = studio.shape(
        "ground", np.column_stack([gx, gy, height(gx, gy)]), np.column_stack([i, i + m, i + m + 1, i + 1]), sand()
    )
    mesh.attributes.new("far", "FLOAT", "POINT").data.foreach_set("value", _wide(gx, gy).astype(np.float32))
    alone = studio.put(mesh, (0, 0, 0))

    def level(x, y):
        return height(np.atleast_1d(np.float64(x)), np.atleast_1d(np.float64(y)))[0]

    wood = studio.hazy(
        studio.noisy_material("dry_wood", (0.105, 0.072, 0.048), (0.33, 0.245, 0.165), 0.05, 0.9, 0.001), HAZE, *AIR
    )
    chalk = studio.noisy_material("chalk", (0.36, 0.26, 0.19), (0.56, 0.44, 0.34), 0.02, 0.95, 0.001)
    kinds = [shrub(rng, wood) for _ in range(4)]
    for px, py in studio.ring(rng, 120, 2.6, 60, 1.25):
        if abs(py) < 1.5 and -3 < px < 6 or _flat(np.array([px]), np.array([py]), 9.0, 2, 31)[0] < -0.02:
            continue
        size = rng.uniform(0.30, 0.85)
        made = studio.put(
            kinds[rng.integers(4)], (px, py, level(px, py) - 0.02), (size, size, 0.72 * size), rng.uniform(0, 6.3)
        )
        if 0 < px < 8 and 0 < py < 3:  # A camera comes by here during the walk.
            bpy.data.objects.remove(made)
    tubes = [tube(rng, chalk) for _ in range(3)]
    for px, py in studio.ring(rng, 46, 0.45, 7, 1.2):
        if abs(py) < 0.22 and px < 0.4:
            continue
        size = rng.uniform(0.03, 0.10)
        made = studio.put(
            tubes[rng.integers(3)],
            (px, py, level(px, py) + 0.012 * size),
            size,
            rng.uniform(0, 6.3),
            rng.normal(0, 0.12, 2),
        )
        if 0 < px < 6 and abs(py) < 0.10:  # The feet come down here during the walk.
            bpy.data.objects.remove(made)
    return alone


def light():
    return studio.daylight(*SUN, power=4.4, sky=0.115, color=(1.0, 0.80, 0.58), pale=0.75, width=1.2)


#: Point to look at in meters, distance, azimuth, elevation, lens and f-stop, as in studio.camera(). The last renders.
CAMERAS = {
    "camera_face": ((0.580, 0.0, 0.664), 1.5, 62, 3, 145, 18),
    "camera_wing": ((0.105, 0.09, 0.292), 1.6, 84, 4, 100, 16),
    "camera_foot": ((0.085, 0.045, 0.060), 1.0, 50, 13, 112, 22),
    "camera_tail": ((-0.62, 0.0, 0.445), 2.0, 104, 26, 85, 16),
    "camera_whole": ((-0.09, 0.0, 0.360), 3.3, 52, 4.5, 75, 11),
}
