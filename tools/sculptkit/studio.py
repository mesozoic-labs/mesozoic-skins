"""Photographs of the finished animal: light, materials, ground and cameras. Lengths are meters at life size."""

import os

import bpy
import numpy as np
from mathutils import Vector


def stage():
    """Everything in the picture besides the animal."""
    made = bpy.data.collections.get("Stage")
    if made is None:
        made = bpy.data.collections.new("Stage")
        bpy.context.scene.collection.children.link(made)
    return made


def cycles(size=(1920, 1080), samples=128, look="AgX - Medium High Contrast"):
    """Set the scene up for photographs."""
    s = bpy.context.scene
    s.render.engine, s.cycles.device = "CYCLES", "CPU"
    s.cycles.samples, s.cycles.use_denoising = samples, True
    s.cycles.max_bounces, s.cycles.diffuse_bounces, s.cycles.glossy_bounces = 6, 3, 2
    s.render.resolution_x, s.render.resolution_y = size
    s.view_settings.view_transform, s.view_settings.look = "AgX", look
    if threads := int(os.environ.get("NUMBA_NUM_THREADS", 0)):
        s.render.threads_mode, s.render.threads = "FIXED", threads
    return s


def toward(height, direction):
    """A unit vector to a place in the sky. Degrees: direction 0 is ahead of the animal, 90 to its left."""
    a, e = np.deg2rad(direction), np.deg2rad(height)
    return Vector((np.cos(a) * np.cos(e), np.sin(a) * np.cos(e), np.sin(e)))


def sun(height, direction, power=4.2, color=(1.0, 0.89, 0.74), width=5.0, name="sun"):
    lamp = bpy.data.objects.new(name, bpy.data.lights.new(name, "SUN"))
    lamp.data.energy, lamp.data.angle, lamp.data.color = power, np.deg2rad(width), color
    lamp.rotation_euler = toward(height, direction).to_track_quat("Z", "Y").to_euler()
    stage().objects.link(lamp)
    return lamp


def daylight(height=34, direction=22, power=4.2, sky=0.14, color=(1.0, 0.89, 0.74), pale=0.5, width=5.0):
    """A physical sky with a sun in it. pale takes some of the blue out of the shadows, as haze does."""
    world = bpy.data.worlds.new("sky")
    bpy.context.scene.world = world
    nodes, links = world.node_tree.nodes, world.node_tree.links
    texture = nodes.new("ShaderNodeTexSky")
    texture.sun_disc = False
    # The sky counts the direction of its sun from +y and clockwise.
    texture.sun_elevation, texture.sun_rotation = np.deg2rad(height), np.deg2rad(90 - direction)
    faded = nodes.new("ShaderNodeHueSaturation")
    faded.inputs["Saturation"].default_value = pale
    links.new(texture.outputs[0], faded.inputs["Color"])
    links.new(faded.outputs[0], nodes["Background"].inputs[0])
    nodes["Background"].inputs[1].default_value = sky
    return sun(height, direction, power, color, width)


def picture(path, space="sRGB"):
    """Load an image file and keep it inside the .blend."""
    image = bpy.data.images.load(str(path), check_existing=True)
    image.colorspace_settings.name = space
    data = path.read_bytes()
    image.filepath_raw = "/" * 1023  # Fill the whole field, or the end of a private path stays in the file.
    image.filepath_raw = f"//textures/{path.name}"  # Where Blender puts it if someone unpacks it.
    image.pack(data=data, data_len=len(data))
    image.filepath_raw = ""  # The .blend holds the pixels, so forget where they came from.
    return image


def texture_node(material, image, spot, name=None):
    node = material.node_tree.nodes.new("ShaderNodeTexImage")
    node.image, node.location = image, spot
    if name:
        node.name = node.label = name
    return node


def _principled(name):
    material = bpy.data.materials.new(name)
    tree = material.node_tree
    return material, tree.nodes, tree.links, tree.nodes["Principled BSDF"]


def skin_material(
    name, color, relief=None, depth=0.0, rough=(0.92, 0.55), gloss=None, specular=0.40, flesh=0.08,
    bleed=(0.004, 0.0018, 0.001), coat=0.0, coat_rough=0.1, sheen=0.0, mujoco=None, shine=(0.10, 0.12),
):  # fmt: skip
    """Skin, horn, feathers or anything else that was painted with atlas.bake().

    relief is a gray image where black to white spans depth in meters. rough gives the roughness of its hollows and its
    tops, or, with a gloss image, the roughness where that is black and white. flesh is how much light passes through and
    bleed how far, in meters, for red, green and blue. mujoco is the image for MuJoCo and shine its specular and shininess.
    """
    material, nodes, links, shader = _principled(name)
    links.new(texture_node(material, color, (-700, 300)).outputs[0], shader.inputs["Base Color"])
    shine_from = None
    if relief is not None:
        height = texture_node(material, relief, (-700, -100))
        height.interpolation = "Cubic"
        bump = nodes.new("ShaderNodeBump")
        bump.location = (-300, -250)
        bump.inputs["Strength"].default_value, bump.inputs["Distance"].default_value = 1.0, depth
        links.new(height.outputs[0], bump.inputs["Height"])
        links.new(bump.outputs[0], shader.inputs["Normal"])
        if coat:
            links.new(bump.outputs[0], shader.inputs["Coat Normal"])
        shine_from = height
    if gloss is not None:
        shine_from = texture_node(material, gloss, (-700, -450))
    if shine_from is None:
        shader.inputs["Roughness"].default_value = float(np.mean(rough))
    else:
        span = nodes.new("ShaderNodeMapRange")
        span.location = (-300, 50)
        span.inputs["To Min"].default_value, span.inputs["To Max"].default_value = rough
        links.new(shine_from.outputs[0], span.inputs["Value"])
        links.new(span.outputs[0], shader.inputs["Roughness"])
    shader.inputs["Specular IOR Level"].default_value = specular
    shader.inputs["Subsurface Weight"].default_value = flesh
    shader.inputs["Subsurface Radius"].default_value = bleed
    shader.inputs["Subsurface Scale"].default_value = 1.0
    shader.inputs["Coat Weight"].default_value, shader.inputs["Coat Roughness"].default_value = coat, coat_rough
    shader.inputs["Sheen Weight"].default_value = sheen
    if mujoco is not None:
        texture_node(material, mujoco, (-700, 650), "MuJoCo")
    material["mujoco_specular"], material["mujoco_shininess"] = shine
    return material


def plain_material(name, image, rough, coat=0.0, specular=0.5, shine=(0.3, 0.45)):
    """A smooth surface with one picture or color. coat adds a clear, wet layer, as over an eye."""
    material, _, links, shader = _principled(name)
    if isinstance(image, bpy.types.Image):
        links.new(texture_node(material, image, (-400, 300)).outputs[0], shader.inputs["Base Color"])
    else:
        shader.inputs["Base Color"].default_value = (*image, 1.0)
    shader.inputs["Roughness"].default_value = rough
    shader.inputs["Coat Weight"].default_value, shader.inputs["Coat Roughness"].default_value = coat, 0.01
    shader.inputs["Specular IOR Level"].default_value = 0.0 if coat else specular  # Only the wet layer mirrors the sky.
    material["mujoco_specular"], material["mujoco_shininess"] = shine
    return material


def hazy(material, color=(0.56, 0.62, 0.66), clear_to=25.0, thickness=180.0, power=0.62):
    """Fade a surface of the stage into the air with distance. The animal has to stand closer than clear_to meters.

    Do not use it on the animal: the exporter needs a Principled BSDF connected to the output there.
    """
    nodes, links = material.node_tree.nodes, material.node_tree.links
    out = nodes["Material Output"]
    surface = out.inputs["Surface"].links[0].from_socket
    camera, air, both = (nodes.new(f"ShaderNode{kind}") for kind in ("CameraData", "Emission", "MixShader"))
    air.inputs[0].default_value, air.inputs[1].default_value = (*color, 1), power

    def math(operation, first, second=None, third=None):
        node = nodes.new("ShaderNodeMath")
        node.operation = operation
        links.new(first, node.inputs[0])
        for socket, value in zip(node.inputs[1:], (second, third)):
            if value is not None:
                socket.default_value = value
        return node.outputs[0]

    seen = math("MULTIPLY_ADD", camera.outputs["View Distance"], -1 / thickness, clear_to / thickness)
    links.new(math("EXPONENT", math("MINIMUM", seen, 0.0)), both.inputs[0])
    links.new(air.outputs[0], both.inputs[1])
    links.new(surface, both.inputs[2])
    links.new(both.outputs[0], out.inputs["Surface"])
    return material


def noisy_material(
    name, dark, light, size, rough=0.95, bump=0.01, stretch=(1, 1, 1), detail=8, ends=(0.44, 0.66), specular=0.25
):
    """Two colors mixed by noise in the object's own space, with matching bumps. size is the width of a blotch in meters."""
    material, nodes, links, shader = _principled(name)
    where, place = nodes.new("ShaderNodeTexCoord"), nodes.new("ShaderNodeMapping")
    place.inputs["Scale"].default_value = stretch
    links.new(where.outputs["Object"], place.inputs[0])
    total = None
    for scale in (1 / size, 5.3 / size, 0.13 / size):
        noise = nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value, noise.inputs["Detail"].default_value = scale, detail
        noise.inputs["Roughness"].default_value = 0.65
        links.new(place.outputs[0], noise.inputs["Vector"])
        if total is None:
            total = noise.outputs[0]
            continue
        mixed = nodes.new("ShaderNodeMath")
        mixed.operation = "MULTIPLY_ADD"
        mixed.inputs[1].default_value = 0.6
        links.new(noise.outputs[0], mixed.inputs[0])
        links.new(total, mixed.inputs[2])
        total = mixed.outputs[0]
    ramp, span = nodes.new("ShaderNodeValToRGB"), nodes.new("ShaderNodeMath")
    ramp.color_ramp.elements[0].color, ramp.color_ramp.elements[1].color = (*dark, 1), (*light, 1)
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = ends
    span.operation, span.inputs[1].default_value = "MULTIPLY", 0.5  # The ramp reads 0 to 1.
    links.new(total, span.inputs[0])
    links.new(span.outputs[0], ramp.inputs[0])
    links.new(ramp.outputs[0], shader.inputs["Base Color"])
    shader.inputs["Roughness"].default_value, shader.inputs["Specular IOR Level"].default_value = rough, specular
    raised = nodes.new("ShaderNodeBump")
    raised.inputs["Distance"].default_value = bump
    links.new(total, raised.inputs["Height"])
    links.new(raised.outputs[0], shader.inputs["Normal"])
    return material


def shape(name, vertices, faces, material, smooth=True):
    """A mesh for the stage. Faces may have any number of corners."""
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(np.asarray(vertices, float).tolist(), [], [list(map(int, f)) for f in faces])
    if smooth:
        mesh.shade_smooth()
    mesh.materials.append(material)
    return mesh


def put(mesh, place, size=1.0, turn=0.0, lean=(0, 0)):
    """Place a copy of a mesh. Copies share their data, so thousands are cheap."""
    obj = bpy.data.objects.new(mesh.name, mesh)
    obj.location, obj.scale, obj.rotation_euler = place, (size,) * 3 if np.isscalar(size) else size, (*lean, turn)
    stage().objects.link(obj)
    return obj


def terrain(height, material, reach, name="ground", count=420, power=2.6, middle=(0, 0)):
    """A square of ground from height(x, y), fine in the middle and coarse toward its edge at reach meters."""
    g = np.sign(np.linspace(-1, 1, count)) * np.abs(np.linspace(-1, 1, count)) ** power * reach
    x, y = (a.ravel() for a in np.meshgrid(g + middle[0], g + middle[1], indexing="ij"))
    i = np.arange((count - 1) * count).reshape(count - 1, count)[:, :-1].ravel()
    faces = np.column_stack([i, i + count, i + count + 1, i + 1])
    return put(shape(name, np.column_stack([x, y, height(x, y)]), faces, material), (0, 0, 0))


def stone(rng, material, name="stone"):
    """A rounded, lumpy pebble about 2 m across before scaling."""
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1)
    ball = bpy.context.object
    c = np.array([v.co for v in ball.data.vertices])
    f = [tuple(p.vertices) for p in ball.data.polygons]
    bpy.data.objects.remove(ball)
    c = c * (1 + 0.11 * np.sin(c @ rng.normal(size=(3, 3)) * 2.2).sum(1, keepdims=True))
    return shape(name, c * rng.uniform([0.8, 0.6, 0.35], [1.2, 1.0, 0.6]), f, material)


def ring(rng, count, near, far, power=1.0):
    """Places scattered around the middle, more of them close by with a higher power."""
    r, a = near + (far - near) * rng.random(count) ** power, rng.uniform(0, 2 * np.pi, count)
    return np.column_stack([r * np.cos(a), r * np.sin(a)])


def follow(armature, body, height=False):
    """A point that travels with a bone, over the ground or also up and down. Cameras on it keep the animal in view."""
    anchor = bpy.data.objects.new("camera_anchor", None)
    anchor.empty_display_size = 0.4
    track = anchor.constraints.new("COPY_LOCATION")
    track.target, track.subtarget, track.use_z = armature, body, height
    stage().objects.link(anchor)
    return anchor


def camera(name, target, distance, azimuth, elevation, lens, blur=None, anchor=None, clip=(0.01, 2000)):
    """Add a camera around a point and make it the one that renders.

    Azimuth 0 looks at the animal's face, 90 at its left side. blur is the f-stop, focused on the point. None keeps
    everything sharp. With an anchor the point is counted from there.
    """
    made = bpy.data.objects.new(name, bpy.data.cameras.new(name))
    made.parent = anchor
    stage().objects.link(made)
    made.data.lens, made.data.sensor_width = lens, 36
    made.data.clip_start, made.data.clip_end = clip
    away = toward(elevation, azimuth) * distance
    made.location, made.rotation_euler = Vector(target) + away, away.to_track_quat("Z", "Y").to_euler()
    made.data.dof.use_dof = blur is not None
    if blur:
        made.data.dof.aperture_fstop, made.data.dof.focus_distance = blur, distance
    bpy.context.scene.camera = made
    return made


def shoot(path, size=None, samples=None):
    """Render the active camera to a file."""
    s = bpy.context.scene
    if size:
        s.render.resolution_x, s.render.resolution_y = size
    if samples:
        s.cycles.samples = samples
    before, s.render.filepath = s.render.filepath, str(path)
    bpy.ops.render.render(write_still=True)
    s.render.filepath = before


def clay(path, meshes, views, size=(900, 560), samples=24, columns=2, light=((0.75, 0.25, 0.5), 3.2)):
    """Quick gray pictures of sculpts in millimeters, side by side.

    meshes maps names to (vertices, triangles) or (vertices, triangles, color). views are (target in mm, distance in mm,
    azimuth, elevation, lens), as for camera().
    """
    from PIL import Image

    from .atlas import make_mesh

    bpy.ops.wm.read_factory_settings(use_empty=True)
    cycles(size, samples, "None")
    world = bpy.data.worlds.new("clay")
    bpy.context.scene.world = world
    world.node_tree.nodes["Background"].inputs[0].default_value = (0.62, 0.68, 0.75, 1)
    world.node_tree.nodes["Background"].inputs[1].default_value = 0.55
    for name, angle, power in (("key", *light), ("rim", (1.1, 0, 3.6), 1.2)):
        lamp = bpy.data.objects.new(name, bpy.data.lights.new(name, "SUN"))
        lamp.data.energy, lamp.rotation_euler, lamp.data.angle = power, angle, 0.05
        stage().objects.link(lamp)
    for name, (v, f, *color) in meshes.items():
        obj = make_mesh(name, np.asarray(v) / 1000, f)
        material, _, _, shader = _principled(name)
        shader.inputs["Base Color"].default_value = (*(color[0] if color else (0.42, 0.38, 0.34)), 1)
        shader.inputs["Roughness"].default_value = 0.6
        obj.data.materials.append(material)
    shots, single = [], f"{path}.tmp.png"
    for target, distance, azimuth, elevation, lens in views:
        camera(
            "clay",
            np.asarray(target, float) / 1000,
            distance / 1000,
            azimuth,
            elevation,
            lens,
            clip=(distance / 20000, distance / 50),
        )
        shoot(single)
        shots.append(Image.open(single).convert("RGB"))
    os.remove(single)
    columns = min(columns, len(shots))
    sheet = Image.new("RGB", (size[0] * columns, size[1] * -(-len(shots) // columns)))
    for i, shot in enumerate(shots):
        sheet.paste(shot, (size[0] * (i % columns), size[1] * (i // columns)))
    sheet.save(path)
