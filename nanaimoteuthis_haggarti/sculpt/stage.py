"""Materials, the water round the animal, lamps and cameras for photographs.

The scene is the open sea by day at a depth of about 100 m: a soft blue light from above, which has lost all its red on the way
down, and beside the camera the white lamps of a research vehicle, 2 to 4 m from the animal. The water swallows red first. What
is far from the camera sinks into the blue. That is worked out in the compositor, never in the materials.
"""

from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

import adult
import skeleton
from sculptkit import atlas, studio

SKIN = ("body", "outside", "inside")
#: Color of the water when one looks up, level and down, as sRGB from 0 to 255.
WATER = ((46, 120, 150), (8, 42, 66), (3, 16, 26))
#: The share of red, green and blue light that is lost on every meter from the animal to the camera.
LOST = (0.058, 0.029, 0.021)
#: What a camera has unless CAMERAS says otherwise: the lens in mm, how bright the lamps are, their color as red, green and blue
#: light, where the main lamp stands, to the side of the camera and above it in degrees, where the weaker second lamp stands, and the points that lamps aim at, each with its
#: share of the light, if it is not the one point the camera looks at. A lamp more than 90 degrees aside shines through thin skin.
#: Torches are narrow lamps for single places: the point they aim at, how far from it they stand, to the side of the camera and
#: above it in degrees, how wide their beam is in degrees, and their strength, where 1 is as bright as the main lamp.
USUAL = {
    "lens": 50,
    "power": 1.0,
    "color": (1.0, 0.97, 0.92),
    "aside": 34,
    "above": 26,
    "fill": (-30, 6),
    "lit": None,
    "torches": (),
}
#: Where the photographs are taken: the point looked at in m, the distance in m, and azimuth and elevation in degrees.
CAMERAS = {
    "front": (
        (-1.30, -0.10, 0.22),
        7.4,
        -48,
        16,
        {"lens": 35.5, "lit": ((0.6, -0.2, 0.1, 1.0), (-3.4, -0.4, 0.4, 1.1))},
    ),
    "side": (
        (-2.05, 0.0, -0.22),
        7.7,
        90,
        3,
        {
            "lens": 30,
            "lit": ((0.3, 0.4, 0.0, 1.55), (-2.9, 0.4, -0.2, 0.9)),
            # A trace of light under the near fin: a dark oval there reads as a gill slit.
            "torches": (((0.65, 1.0, 0.2), 3.5, 6, -26, 34, 0.35),),
        },
    ),
    "crown": (
        (-3.85, 0.10, 0.05),
        7.0,
        160,
        -16,
        {
            "lens": 39,
            "power": 0.65,
            # On the long way through the water the light loses its red. A camera balances that out.
            "color": (1.0, 0.83, 0.66),
            "aside": 14,
            "above": 10,
            # Between the arms it is dark. The first one shows where the rows of suckers meet, at the mouth. The second one lights
            # the fin that shows behind the web, which would be a black oval.
            "torches": (((-2.3, 0.1, -0.2), 8.0, 4, 6, 13, 1.0), ((0.65, 1.25, 0.2), 4.0, 6, -10, 30, 0.6)),
        },
    ),
    # Farther to the side the second lamp would stand behind the fin, as seen from the eye that mirrors it.
    "face": ((0.10, 0.50, 0.02), 2.7, 104, 6, {"above": 12, "fill": (-22, 8)}),
    "eye": ((0.045, 0.52, 0.02), 0.95, 99, 6, {"lens": 60, "above": 20, "fill": (-15, 8)}),
    "fin": ((0.70, 1.02, 0.18), 2.7, 128, -24, {"power": 1.6, "aside": 130, "above": 85}),
    "suckers": ((-4.00, 0.72, -0.05), 1.45, 188, -10, {"power": 0.85, "aside": 30, "above": 20}),
    "mantle": ((1.45, 0.05, 0.02), 2.9, 32, 14, {"lens": 55}),
    "pleats": ((-0.95, 0.42, 0.10), 2.4, 78, 16, {}),
    "edge": ((-4.90, 1.05, 0.30), 2.2, 40, 6, {"power": 1.6, "aside": 150}),
}


def _attribute(nodes, name, spot):
    node = nodes.new("ShaderNodeAttribute")
    node.attribute_name, node.location = name, spot
    return node


def _skin(name, folder, depth):
    """The material of one of the three large images."""
    material = studio.skin_material(
        name, studio.picture(folder / f"{name}_color.png"), studio.picture(folder / f"{name}_relief.png", "Non-Color"), depth,
        rough=(0.70, 0.60), specular=0.04, flesh=adult.value("glow", "flesh")[0], bleed=tuple(adult.value("glow", "flesh")[1:]),
        shine=(0.03, 0.08),
    )  # fmt: skip
    nodes, links = material.node_tree.nodes, material.node_tree.links
    shader = nodes["Principled BSDF"]
    # The finest net of creases is too fine for the images. It is worked out from the place on the sculpture, so it moves with the
    # skin.
    rest = _attribute(nodes, "rest", (-1100, -600))
    bent = nodes.new("ShaderNodeTexNoise")
    bent.location = (-1100, -800)
    apart, high = adult.value("relief", "net")
    bent.inputs["Scale"].default_value, bent.inputs["Detail"].default_value = 0.35 / apart, 1.0
    links.new(rest.outputs["Vector"], bent.inputs["Vector"])
    moved = nodes.new("ShaderNodeMix")
    moved.data_type, moved.blend_type, moved.location = "RGBA", "LINEAR_LIGHT", (-900, -650)
    moved.inputs["Factor"].default_value = 0.9 * apart
    links.new(rest.outputs["Vector"], moved.inputs["A"])
    links.new(bent.outputs["Color"], moved.inputs["B"])
    net = nodes.new("ShaderNodeTexVoronoi")
    net.feature, net.location = "DISTANCE_TO_EDGE", (-700, -650)
    net.inputs["Scale"].default_value = 1 / apart
    links.new(moved.outputs["Result"], net.inputs["Vector"])
    soft = nodes.new("ShaderNodeMapRange")
    soft.interpolation_type, soft.location = "SMOOTHSTEP", (-500, -650)
    soft.inputs["From Max"].default_value = 0.28
    links.new(net.outputs["Distance"], soft.inputs["Value"])
    bump = nodes.new("ShaderNodeBump")
    bump.location = (-300, -500)
    bump.inputs["Strength"].default_value, bump.inputs["Distance"].default_value = 0.6, high
    links.new(soft.outputs[0], bump.inputs["Height"])
    folds = shader.inputs["Normal"].links[0].from_node
    links.new(folds.outputs[0], bump.inputs["Normal"])
    links.new(bump.outputs[0], shader.inputs["Normal"])
    # Thin rims let light through, and it comes out redder than it went in.
    links.new(_attribute(nodes, "flesh", (-700, -900)).outputs["Fac"], shader.inputs["Subsurface Weight"])
    reach = nodes.new("ShaderNodeMix")
    reach.data_type, reach.location = "VECTOR", (-300, -800)
    links.new(_attribute(nodes, "thin", (-700, -1100)).outputs["Fac"], reach.inputs["Factor"])
    reach.inputs["A"].default_value = adult.value("glow", "flesh")[1:]
    reach.inputs["B"].default_value = adult.value("glow", "rims")
    links.new(reach.outputs["Result"], shader.inputs["Subsurface Radius"])
    return material


def animal(form, skin, folder, collection=None):
    """Every mesh of the animal with its material, without joints. form and skin are the arrays that make.py saves."""
    folder, out = Path(folder), {}
    v = form["hide_v"] / 1000
    for name in SKIN:
        f = skin[f"{name}_f"]
        used, corner = np.unique(f, return_inverse=True)
        out[name] = _mesh(name, v[used], corner.reshape(-1, 3), skin[f"{name}_uv"], skin["normal"][used], collection)
        for given in ("flesh", "thin"):
            if given in skin:
                _give(out[name], given, skin[given][used])
        _give(out[name], "rest", v[used])
        out[name].data.materials.append(_skin(name, folder, float(skin[f"{name}_depth"])))
    for name in ("suckers", "cirri", "eyes", "beak"):
        f = form[f"{name}_f"]
        out[name] = _mesh(name, form[f"{name}_v"] / 1000, f, skin[f"{name}_uv"][f], None, collection)
        out[name].data.materials.append(_small(name, folder))
    return out


def _mesh(name, v, f, uv, normal, collection):
    made = atlas.make_mesh(name, v, f, collection)
    made.data.uv_layers.new(name="UVMap").uv.foreach_set("vector", uv.astype(np.float32).ravel())
    if normal is not None:
        # The skin is cut into three meshes. With the normals of the whole one, no cut shows in the light.
        made.data.normals_split_custom_set_from_vertices(normal.astype(np.float32).tolist())
    return made


def _give(made, name, values):
    """Numbers or vectors for every vertex, for the material to read."""
    kind, field = ("FLOAT", "value") if values.ndim == 1 else ("FLOAT_VECTOR", "vector")
    made.data.attributes.new(name, kind, "POINT").data.foreach_set(field, values.astype(np.float32).ravel())


def _small(name, folder):
    image = studio.picture(folder / f"{name}_color.png")
    if name == "eyes":
        # The front of the eyeball is clear and smooth, so lamps are mirrored in it.
        made = studio.skin_material(
            name, image, rough=(0.25, 0.25), specular=0.3, flesh=0, coat=1.0, coat_rough=0.015,
            mujoco=studio.picture(folder / "eyes_mujoco.png"), shine=(0.6, 0.9),
        )  # fmt: skip
        return made
    if name == "beak":
        return studio.skin_material(name, image, rough=(0.3, 0.3), specular=0.35, flesh=0.05, shine=(0.35, 0.45))
    flesh, *bleed = adult.value("glow", name)
    return studio.skin_material(
        name, image, rough=(0.6, 0.6), specular=0.05, flesh=flesh, bleed=tuple(bleed), shine=(0.04, 0.12)
    )


def _linear(color):
    c = np.asarray(color, float) / 255
    return tuple(np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)) + (1.0,)


def water(brightness=1.8):
    """The sea as background and as light: bright above, dark below."""
    world = bpy.data.worlds.new("water")
    bpy.context.scene.world = world
    nodes, links = world.node_tree.nodes, world.node_tree.links
    way, split, ramp = (nodes.new(f"ShaderNode{n}") for n in ("TexCoord", "SeparateXYZ", "ValToRGB"))
    links.new(way.outputs["Generated"], split.inputs[0])
    half = nodes.new("ShaderNodeMapRange")
    half.inputs["From Min"].default_value = -1
    links.new(split.outputs["Z"], half.inputs["Value"])
    links.new(half.outputs[0], ramp.inputs[0])
    up, level, down = WATER
    stops = ramp.color_ramp.elements
    ramp.color_ramp.interpolation = "B_SPLINE"
    stops[0].color, stops[1].color = _linear(down), _linear(up)
    for place, color in ((0.36, down), (0.5, level), (0.80, up)):
        stops.new(place).color = _linear(color)
    links.new(ramp.outputs["Color"], nodes["Background"].inputs["Color"])
    nodes["Background"].inputs["Strength"].default_value = brightness
    return world


def haze(reach=40.0):
    """Let the water between camera and animal swallow light, red first, and put its own blue in the place."""
    scene = bpy.context.scene
    near = scene.view_layers[0]
    near.use_pass_mist = True
    mist = scene.world.mist_settings
    mist.start, mist.depth, mist.falloff = 0.0, reach, "LINEAR"
    # The same view without the animal says which blue lies behind each pixel.
    behind = scene.view_layers.get("water") or scene.view_layers.new("water")
    behind.samples, behind.use_solid = 1, False
    tree = bpy.data.node_groups.new("water", "CompositorNodeTree")
    tree.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    scene.compositing_node_group, nodes, links = tree, tree.nodes, tree.links
    front, back = nodes.new("CompositorNodeRLayers"), nodes.new("CompositorNodeRLayers")
    front.layer, back.layer = near.name, behind.name
    left = nodes.new("CompositorNodeCombineColor")
    for name, lost in zip(("Red", "Green", "Blue"), LOST):
        power = nodes.new("ShaderNodeMath")
        power.operation, power.inputs[0].default_value = "POWER", (1 - lost) ** reach
        links.new(front.outputs["Mist"], power.inputs[1])
        links.new(power.outputs[0], left.inputs[name])

    def join(kind, a, b):
        node = nodes.new("ShaderNodeVectorMath")
        node.operation = kind
        for socket, value in zip(node.inputs, (a, b)):
            links.new(value, socket) if hasattr(value, "links") else setattr(socket, "default_value", value)
        return node.outputs[0]

    kept = join("MULTIPLY", front.outputs["Image"], left.outputs[0])
    veil = join("MULTIPLY", back.outputs["Image"], join("SUBTRACT", (1, 1, 1), left.outputs[0]))
    links.new(join("ADD", kept, veil), nodes.new("NodeGroupOutput").inputs[0])


def _light(lamp, eyes):
    """Let a lamp light only the eyes, and nothing stands in its way, or let it light everything but them."""
    ball, name = bpy.data.objects["eyes"], "only the eyes" if eyes else "all but the eyes"
    group = bpy.data.collections.get(name)
    if group is None:
        group = bpy.data.collections.new(name)
        group.objects.link(ball)
        group.collection_objects[0].light_linking.link_state = "INCLUDE" if eyes else "EXCLUDE"
    lamp.light_linking.receiver_collection = group
    if eyes:
        lamp.light_linking.blocker_collection = group


def _lamp(name, size, color, energy, target, way, away):
    """A round lamp that shines on the target from this way, so many meters from it."""
    lamp = bpy.data.objects.new(name, bpy.data.lights.new(name, "AREA"))
    lamp.data.shape, lamp.data.size, lamp.data.color, lamp.data.energy = "DISK", size, color, energy
    lamp.location, lamp.rotation_euler = Vector(target) + way * away, way.to_track_quat("Z", "Y").to_euler()
    studio.stage().objects.link(lamp)
    return lamp


def lamps(target, distance, azimuth, elevation, power, aside, above, fill, tint=USUAL["color"]):
    """The lamps of the vehicle that carries the camera, on both sides of it and above. They stand no farther than 4 m from what
    they light. The wet eyes would mirror such large lamps as white discs and bars, so these leave the eyes out: see glint()."""
    away = float(np.clip(distance, 1.6, 4.0))
    for name, side, up, size, share, color in (
        ("key", aside, above, 0.55, 1.0, tint),
        ("fill", *fill, 0.9, 0.34, (0.95, 1.01 * tint[1], 1.08 * tint[2])),
    ):
        way = studio.toward(np.clip(elevation + up, -60, 75), azimuth + side)
        _light(_lamp(name, size * away / 4, color, 14.0 * share * power * away**2, target, way, away), False)


def glint(camera):
    """A small lamp for the eye on the side of the camera, which lights nothing else. The front of the eye mirrors it a little
    above the middle and to the right. The groove round the front mirrors it as well, but on that side the lids cover most of the
    groove. An eye so far away that the lamps of the camera do not reach it gets none: it would glow in the dark."""
    side = 1 if camera[1] > 0 else -1
    eye = Vector(skeleton.EYE * (1, side, 1)) / 1000
    way = Vector(camera) - eye
    facing, seen = studio.toward(7, 90 * side + 8.5), way.normalized()
    if facing.dot(seen) > 0.2 and way.length < 9:
        _light(_lamp("glint", 0.17, (0.95, 0.98, 1.0), 5.0, eye, 2 * facing.dot(seen) * facing - seen, 1.6), True)


def torch(target, away, azimuth, elevation, wide, strength, tint=USUAL["color"]):
    """A narrow lamp that lights one place, with a soft edge."""
    lamp = bpy.data.objects.new("torch", bpy.data.lights.new("torch", "SPOT"))
    _light(lamp, False)
    lamp.data.spot_size, lamp.data.spot_blend, lamp.data.shadow_soft_size = np.deg2rad(wide), 1.0, 0.15
    # A spot lamp of so many watts is as bright from this distance as the lamps above.
    lamp.data.energy, lamp.data.color = 14.0 * 4 * strength * away**2, tint
    way = studio.toward(elevation, azimuth)
    lamp.location, lamp.rotation_euler = Vector(target) + way * away, way.to_track_quat("Z", "Y").to_euler()
    studio.stage().objects.link(lamp)


def snow(target, camera, rng, count=5200, clear=0.7, wide=0.62):
    """Marine snow: soft flakes of dead plankton that sink through the water, sparse and small. All of them are one mesh."""
    camera, target = np.asarray(camera, float), np.asarray(target, float)
    reach = np.linalg.norm(target - camera)
    way = (target - camera) / reach
    side = np.cross(way, (0, 0, 1.0))
    side /= np.linalg.norm(side)
    # In a cone in front of the camera, evenly by volume.
    flat, turn = np.sqrt(rng.random(count)) * np.tan(wide), rng.uniform(0, 2 * np.pi, count)
    ray = way + (flat * np.cos(turn))[:, None] * side + (flat * np.sin(turn))[:, None] * np.cross(side, way)
    ray /= np.linalg.norm(ray, axis=1, keepdims=True)
    middle = camera + np.maximum(1.7 * reach * rng.random(count) ** (1 / 3), clear)[:, None] * ray
    # Each flake is a small crumb with eight faces, no two alike.
    crumb = np.array([[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1.0]])
    faces = np.array([[0, 2, 4], [2, 1, 4], [1, 3, 4], [3, 0, 4], [2, 0, 5], [1, 2, 5], [3, 1, 5], [0, 3, 5]])
    size = 0.00045 * rng.lognormal(0, 0.5, count) * np.where(rng.random(count) < 0.05, 2.6, 1.0)
    turned = np.linalg.qr(rng.normal(size=(count, 3, 3)))[0]
    v = crumb * rng.uniform(0.45, 1.3, (count, 6, 1)) @ turned * size[:, None, None] + middle[:, None]
    material = bpy.data.materials.get("snow") or studio.plain_material("snow", (0.42, 0.44, 0.40), 0.9, specular=0.0)
    made = atlas.make_mesh(
        "snow", v.reshape(-1, 3), (faces + 6 * np.arange(count)[:, None, None]).reshape(-1, 3), studio.stage()
    )
    made.data.materials.append(material)


def photograph(name, path, size=(1200, 800), samples=96, sea=True, flakes=True):
    """One of the CAMERAS, or another camera described like them, in the sea or in white light like a studio's."""
    target, *view, more = CAMERAS[name] if isinstance(name, str) else name
    shot = USUAL | more
    scene = studio.cycles(size, samples)
    # Even water needs fewer rays than wrinkled skin.
    scene.cycles.use_adaptive_sampling, scene.cycles.adaptive_threshold = True, 0.03
    for old in list(studio.stage().objects):
        bpy.data.objects.remove(old)
    camera = studio.camera("camera", target, *view, shot["lens"])
    if sea:
        water()
        for *spot, share in shot["lit"] or [(*target, 1.0)]:
            lamps(spot, *view, share * shot["power"], shot["aside"], shot["above"], shot["fill"], shot["color"])
        for spot, away, aside, above, wide, strength in shot["torches"]:
            torch(spot, away, view[1] + aside, view[2] + above, wide, strength, shot["color"])
        glint(camera.location)
        if flakes:
            snow(target, camera.location, np.random.default_rng(7))
        haze()
    else:
        world = bpy.data.worlds.new("studio")
        scene.world, scene.compositing_node_group = world, None
        world.node_tree.nodes["Background"].inputs[0].default_value = (0.80, 0.86, 0.95, 1)
        world.node_tree.nodes["Background"].inputs[1].default_value = 0.45
        studio.sun(48, view[1] + 38, 2.5, (1, 0.97, 0.92), 14)
    studio.shoot(path)
    return path
