"""Photographs of the finished animal: light, materials, ground and cameras. Lengths are meters at life size."""

import os

import bpy
import numpy as np
from mathutils import Vector
from PIL import Image, ImageDraw
from scipy.ndimage import binary_dilation, binary_erosion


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
    image = bpy.data.images.load(str(path))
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


def math(material):
    """A function that adds a math node to the material and returns its output. It takes the operation, then what goes
    into the node: outputs of other nodes, numbers, or None for the value that stands there."""
    nodes, links = material.node_tree.nodes, material.node_tree.links

    def add(operation, *values):
        node = nodes.new("ShaderNodeMath")
        node.operation = operation
        for socket, value in zip(node.inputs, values):
            if isinstance(value, bpy.types.NodeSocket):
                links.new(value, socket)
            elif value is not None:
                socket.default_value = value
        return node.outputs[0]

    return add


def hazy(material, color=(0.56, 0.62, 0.66), clear_to=25.0, thickness=180.0, power=0.62):
    """Fade a surface of the stage into the air with distance. The animal has to stand closer than clear_to meters.

    Do not use it on the animal: the exporter needs a Principled BSDF connected to the output there.
    """
    nodes, links = material.node_tree.nodes, material.node_tree.links
    out = nodes["Material Output"]
    surface = out.inputs["Surface"].links[0].from_socket
    camera, air, both = (nodes.new(f"ShaderNode{kind}") for kind in ("CameraData", "Emission", "MixShader"))
    air.inputs[0].default_value, air.inputs[1].default_value = (*color, 1), power
    add = math(material)
    seen = add("MULTIPLY_ADD", camera.outputs["View Distance"], -1 / thickness, clear_to / thickness)
    links.new(add("EXPONENT", add("MINIMUM", seen, 0.0)), both.inputs[0])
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


def terrain(x, y, height, material, name="ground"):
    """Ground from height(x, y) over a grid whose lines lie at x and at y, in meters. Set them close where it shows."""
    count, places = len(y), np.stack(np.meshgrid(x, y, indexing="ij"), -1).reshape(-1, 2)
    i = np.arange((len(x) - 1) * count).reshape(-1, count)[:, :-1].ravel()
    faces = np.column_stack([i, i + count, i + count + 1, i + 1])
    return put(shape(name, np.column_stack([places, height(*places.T)]), faces, material), (0, 0, 0))


def ring(rng, count, near, far, power=1.0):
    """Places scattered around the middle, more of them close by with a higher power."""
    r, a = near + (far - near) * rng.random(count) ** power, rng.uniform(0, 2 * np.pi, count)
    return np.column_stack([r * np.cos(a), r * np.sin(a)])


def follow(armature, body):
    """A point that travels with a bone over the ground, but not up and down. Cameras on it keep the animal in view."""
    anchor = bpy.data.objects.new("camera_anchor", None)
    anchor.empty_display_size = 0.4
    track = anchor.constraints.new("COPY_LOCATION")
    track.target, track.subtarget, track.use_z = armature, body, False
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
    # Blender would look for a short path beside its own file.
    before, s.render.filepath = s.render.filepath, os.path.abspath(path)
    bpy.ops.render.render(write_still=True)
    s.render.filepath = before


def page(rows):
    """Pictures on one page. rows holds lists of those that stand side by side."""
    high = [max(one.height for one in row) for row in rows]
    whole = Image.new("RGB", (max(sum(one.width for one in row) for row in rows), sum(high)))
    for top, row in zip(np.cumsum([0, *high]), rows):
        for left, one in zip(np.cumsum([0, *(one.width for one in row)]), row):
            whole.paste(one, (int(left), int(top)))
    return whole


def _figure(picture):
    """Where a picture shows something, and not only the even sky behind it."""
    return binary_erosion(binary_dilation(np.abs(picture - picture[2, 2]).max(-1) > 5))


def see_through(flesh, bone, view, bar, coat=None):
    """The skeleton inside the body, from clay pictures of the two as arrays, both with an outline.

    A picture of a coat lends the page its outline too. view is that of the pictures, and bar how many mm the line at the
    edge shows.
    """
    body, inside, (high, wide, _) = _figure(flesh), _figure(bone), flesh.shape
    whole, picture = body if coat is None else _figure(coat), np.full(flesh.shape, 228.0)
    picture[whole] = (206, 199, 188)
    picture[body] = 0.6 * flesh[body] + 0.4 * np.array([222, 176, 156])
    picture[inside] = bone[inside] * (1.13, 1.08, 0.95)
    for shown, color in ((whole, (84, 74, 62)), (inside, (92, 62, 48))):
        picture[binary_dilation(shown) & ~binary_erosion(shown)] = color
    sheet = Image.fromarray(np.clip(picture, 0, 255).astype(np.uint8))
    pen, (_, distance, _, _, lens), left, low = ImageDraw.Draw(sheet), view, wide // 60, high - wide // 60
    pen.line([(left, low), (left + bar * max(wide, high) * lens / 36 / distance, low)], fill=(60, 52, 44), width=4)
    pen.text((left, low - 30), "1 m" if bar == 1000 else f"{bar} mm", fill=(60, 52, 44), font_size=20)
    return sheet


def clay(path, meshes, views, size=(900, 560), samples=24, columns=2, light=((0.75, 0.25, 0.5), 3.2)):
    """Quick gray pictures of sculpts in millimeters, side by side.

    meshes maps names to (vertices, triangles) or (vertices, triangles, color). views are (target in mm, distance in mm,
    azimuth, elevation, lens), as for camera().
    """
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
        near, target, clip = distance / 1000, np.asarray(target, float) / 1000, (distance / 20000, distance / 50)
        camera("clay", target, near, azimuth, elevation, lens, clip=clip)
        shoot(single)
        shots.append(Image.open(single).convert("RGB"))
    os.remove(single)
    page([shots[i : i + columns] for i in range(0, len(shots), columns)]).save(path)


def clay_page(path, meshes, rows, samples=16, bones=None):
    """Clay pictures of several sizes on one page. rows holds the size of the pictures in each row and their views.

    meshes and views are those of clay(). The light falls over the left shoulder of the camera, low or from below when
    the camera looks up. With bones, the meshes of a skeleton, each picture shows it inside the body, beside a line 1 m
    long.
    """
    single = f"{path}.one.png"

    def shot(shown, view, size):
        height = max(46 + 2 * min(view[3], 0), -50)
        light = (np.deg2rad((90 - height, 0, view[2] - 50 + 90)), 2.5)
        clay(single, shown, [view], size, samples, 1, light)
        return Image.open(single).convert("RGB")

    def picture(view, size):
        if bones is None:
            return shot(meshes, view, size)
        return see_through(*(np.asarray(shot(shown, view, size), float) for shown in (meshes, bones)), view, 1000)

    done = [[picture(view, size) for view in views] for size, views in rows]
    os.remove(single)
    page(done).save(path)
