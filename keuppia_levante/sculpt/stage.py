"""Materials, the water round the animal, and the cameras of the .blend with their lamps.

The scene is a clear warm shelf sea by day, a few meters above a pale floor of lime mud: bright light from above, which
has lost its red on the way down, some light back from the floor, and beside the camera the lamps of a diver. What is
far from the camera sinks into the blue. That is worked out in the compositor, never in the materials.
"""

from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

import adult
import body
import sand
import skeleton
import suckers
import swim
from sculptkit import atlas, sea, studio, swimming

SKIN = ("body", "arms")
#: Color of the water when one looks up, level and down, as sRGB from 0 to 255, and how bright it is.
WATER, BRIGHT = ((108, 184, 208), (26, 104, 146), (66, 126, 150)), 0.55
#: The daylight that comes down through the surface: its height and direction in degrees, how strong it is, its color as
#: red, green and blue light, and how many degrees of the sky it fills.
DAY = {"height": 55, "direction": 165, "power": 1.7, "color": (0.62, 0.93, 1.0), "width": 45}
#: The share of red, green and blue light that is lost on every meter from the animal to the camera, and how many meters
#: of that count. Beyond them stands nothing but water. With a long way a blurred edge, which is half animal and half
#: water, would get a green fringe.
LOST, REACH = (0.32, 0.068, 0.033), 1.2
#: How far the lamps stand from what they light at most, in m. From closer by they would burn out the arms.
AWAY = 0.5
#: The finest grain of the skin: how far apart its creases are and how deep, in m.
NET = (0.0004, 0.00003)
#: How the skin shines: its roughness in the hollows and on top of the folds, and how much it mirrors. The last pair is
#: for MuJoCo.
SHINE = {"rough": (0.60, 0.45), "specular": 0.25, "shine": (0.12, 0.25)}
#: The film of slime on it, which mirrors the lamps: how strong it is and how rough, first on most of the skin, where it
#: makes a broad soft gleam, then on the lids and other rims, where it lies tight.
SLIME = (0.38, 0.19), (0.56, 0.12)
#: So many mm a black color cell would stand out from white skin, and from the film on it. That breaks up the gleam.
CELLS = 0.02, 0.010
#: The folds of the film are so many times as high as those of the skin.
LEVEL = 0.7
#: On the suckers, which have no folds, it is uneven by itself: how wide its bumps are and how high, in mm. On an even
#: film every lamp would draw one straight bright line into every cup.
UNEVEN = 0.5, 0.15
#: The color of the flecks in the water, as red, green and blue light, and how bright they are by themselves.
FLECKS = (0.80, 0.84, 0.84), 0.6
#: What a camera has unless CAMERAS says otherwise: the lens in mm, how bright the lamps are, their color as red, green
#: and blue light, and where the main lamp and the weaker second one stand, to the side of the camera and above it in
#: degrees.
USUAL = {
    "lens": 60, "power": 1.05, "color": (1.0, 0.97, 0.92), "aside": 34, "above": 26, "fill": (-30, 6), "blur": None,
}  # fmt: skip
#: The cameras of the .blend, which travel with the animal: the point looked at in m, the distance in m, and azimuth and
#: elevation in degrees. "gliding" is meant for the pose of that name.
CAMERAS = {
    "gliding": ((0.050, -0.012, -0.022), 0.525, 44, 8, {"blur": 28, "aside": 42, "above": 40, "power": 0.85}),
    "suckers": ((0.044, -0.026, 0.009), 0.072, 52, -10, {"blur": 22, "aside": 45, "above": 30}),
    "crown": ((0.022, 0.0, 0.002), 0.30, -20, 14, {"blur": 40, "aside": 30, "above": 20}),
    "face": ((-0.018, 0.012, 0.004), 0.20, 58, 5, {"blur": 16, "aside": 34, "above": 36}),
    "side": ((0.033, 0.0, 0.005), 0.62, 90, 3, {"blur": 11, "aside": -30, "above": 48}),
    "whole": ((0.055, -0.019, -0.028), 0.60, 38, 16, {"blur": 22, "aside": 48, "above": 42}),
}
#: The one that stands on the ground beside the pose "resting", counted from the ground below the mouth.
RESTING = (-0.020, -0.004, 0.020), 0.365, 48, 12, {"blur": 18, "aside": 44, "above": 40, "power": 0.75}


def _slimy(material):
    """Lay the film of slime over a material. Its mesh needs "wet" for every vertex, from 0 where the gleam is broad and
    soft to 1 where it is tight. Below 0 it gets dull."""
    nodes, links = material.node_tree.nodes, material.node_tree.links
    shader, wet = nodes["Principled BSDF"], nodes.new("ShaderNodeAttribute")
    wet.attribute_name = "wet"
    for socket, ends in zip(("Coat Weight", "Coat Roughness"), zip(*SLIME)):
        span = nodes.new("ShaderNodeMapRange")
        span.clamp = False
        span.inputs["To Min"].default_value, span.inputs["To Max"].default_value = ends
        links.new(wet.outputs["Fac"], span.inputs["Value"])
        links.new(span.outputs[0], shader.inputs[socket])
    return material


def _soft(name, folder, depth, level=LEVEL):
    """A material with the soft, wet look of living flesh, from the images of one mesh. The folds of the film on it are
    level times as high as its own."""
    color = studio.picture(folder / f"{name}_color.jpg")
    relief = studio.picture(folder / f"{name}_relief.png", "Non-Color")
    much, *reach = adult.value("glow", "body")
    thin = adult.value("glow", "web")[1:] / 1000
    made = sea.soft_skin(name, color, relief, depth, (much, *np.divide(reach, 1000)), tuple(thin), NET, **SHINE)
    studio.texture_node(made, studio.picture(folder / f"{name}_mujoco.jpg"), (-700, 650), "MuJoCo")
    # The finest creases lie on the painted folds, and the cells on both. The film of slime fills the finest creases and
    # levels the others.
    nodes, links = made.node_tree.nodes, made.node_tree.links
    shader = nodes["Principled BSDF"]
    skin, painted = shader.inputs["Normal"].links[0].from_socket, shader.inputs["Base Color"].links[0].from_socket
    folds, film = skin.node.inputs["Normal"].links[0].from_node, nodes.new("ShaderNodeBump")
    links.new(folds.inputs["Height"].links[0].from_socket, film.inputs["Height"])
    film.inputs["Distance"].default_value = level * folds.inputs["Distance"].default_value
    for socket, under, high in (("Normal", skin, CELLS[0]), ("Coat Normal", film.outputs[0], CELLS[1])):
        cells = nodes.new("ShaderNodeBump")
        cells.invert, cells.inputs["Distance"].default_value = True, high / 1000
        links.new(painted, cells.inputs["Height"])
        links.new(under, cells.inputs["Normal"])
        links.new(cells.outputs[0], shader.inputs[socket])
    return _slimy(made)


def animal(form, skin, folder, collection=None):
    """Every mesh of the animal with its material, without joints. form and skin are the arrays that make.py saves."""
    folder, out, v = Path(folder), {}, form["hide_v"] / 1000
    for name in SKIN:
        f = skin[f"{name}_f"]
        used, corner = np.unique(f, return_inverse=True)
        # The skin is cut into two meshes. With the normals of the whole one, no cut shows in the light.
        uv, normal = skin[f"{name}_uv"], skin["normal"][used]
        out[name] = atlas.make_mesh(name, v[used], corner.reshape(-1, 3), collection, uv, normal)
        for given in ("flesh", "thin", "wet"):
            sea.give(out[name], given, skin[given][used])
        sea.give(out[name], "rest", v[used])
        out[name].data.materials.append(_soft(name, folder, float(skin[f"{name}_depth"])))
    out["fins"] = atlas.make_mesh("fins", form["fins_v"] / 1000, form["fins_f"], collection, skin["fins_uv"])
    far = form["fins_far"]
    much = np.interp(far, (0.0, 0.5), (adult.value("glow", "body")[0], adult.value("glow", "fins")[0]))
    thin = np.interp(far, (0.1, 0.6), (0, 1))
    given = {"flesh": much, "thin": thin, "wet": skin["fins_wet"], "rest": form["fins_v"] / 1000}
    for name, values in given.items():
        sea.give(out["fins"], name, values)
    # The relief of their feet hides the edge that dives into the skin, and the film has to follow all of it.
    out["fins"].data.materials.append(_soft("fins", folder, float(skin["fins_depth"]), 1.0))

    normal = {"suckers": form["suckers_n"]}
    for name in ("suckers", "eyes"):
        out[name] = atlas.make_mesh(
            name, form[f"{name}_v"] / 1000, form[f"{name}_f"], collection, skin[f"{name}_uv"], normal.get(name)
        )
        out[name].data.materials.append(_small(name, folder))
    sea.give(out["suckers"], "rest", form["suckers_v"] / 1000)
    # Their rims shine, and no light comes back from the bottom of the hole.
    wet = {"floor": -1.7, "pit": -1.7, "hole": -1.0, "bead": 1.0, "lip": 1.0, "rim": 1.0}
    sea.give(out["suckers"], "wet", np.array([wet.get(row, 0.0) for row in suckers.ROWS])[form["suckers_row"]])
    return out


def _small(name, folder):
    image = studio.picture(folder / f"{name}_color.png")
    if name == "eyes":
        # The front of the eyeball is clear and smooth, so lamps are mirrored in it.
        return studio.skin_material(
            name, image, rough=(0.25, 0.25), specular=0.3, flesh=0, coat=1.0, coat_rough=0.02,
            mujoco=studio.picture(folder / "eyes_mujoco.png"), shine=(0.6, 0.9),
        )  # fmt: skip
    flesh, *reach = adult.value("glow", name)
    made = studio.skin_material(name, image, flesh=flesh, bleed=tuple(np.divide(reach, 1000)), **SHINE)
    nodes, links = made.node_tree.nodes, made.node_tree.links
    rest, noise, bump = (nodes.new(f"ShaderNode{kind}") for kind in ("Attribute", "TexNoise", "Bump"))
    rest.attribute_name = "rest"
    noise.inputs["Scale"].default_value, bump.inputs["Distance"].default_value = 1000 / UNEVEN[0], UNEVEN[1] / 1000
    links.new(rest.outputs["Vector"], noise.inputs["Vector"])
    links.new(noise.outputs[0], bump.inputs["Height"])
    links.new(bump.outputs[0], nodes["Principled BSDF"].inputs["Coat Normal"])
    return _slimy(made)


def _alone(eyes, state):
    """The eyes as a group for a lamp that lights only them, "INCLUDE", or all but them, "EXCLUDE"."""
    name = f"{eyes.name}: {state.lower()}"
    group = bpy.data.collections.get(name)
    if group is None:
        group = bpy.data.collections.new(name)
        group.objects.link(eyes)
        group.collection_objects[0].light_linking.link_state = state
    return group


def _twin(lamp, eyes, share):
    """A weaker copy of a lamp that lights nothing but the eyes and is not mirrored in them."""
    twin = lamp.copy()
    twin.data = lamp.data.copy()
    twin.data.energy *= share
    twin.name, twin.visible_glossy = f"{lamp.name} of the eyes", False
    twin.light_linking.receiver_collection = _alone(eyes, "INCLUDE")
    studio.stage().objects.link(twin)
    return twin


def _eyes(moved=None):
    """The middle of each eye in m and the way it looks, for the left one, 1, and the right one, -1. moved says how the
    joints have moved each of them."""
    places = {
        side: (Vector(skeleton.EYE * (1, side, 1) / 1000), Vector(body.sight()[2] * (1, side, 1))) for side in (1, -1)
    }
    if moved is None:
        return places
    return {side: (moved[side] @ at, moved[side].to_3x3() @ look) for side, (at, look) in places.items()}


def light_eyes(lamps, camera, places, start=(0.0, 0.0, 0.0)):
    """Light for the eyes, once the other lamps stand, because those leave the eyes out: they are so large that an eye
    would mirror them as white discs. So each has a twin here. What an eye mirrors is one small lamp, a little above the
    middle of its front. places are those of _eyes(), and the camera is counted from start."""
    at, look = places[1 if camera[1] > 0 else -1]
    twins = [_twin(lamp, lamps.eyes, 0.55) for lamp in lamps.made]
    lamps.glint(camera, at - Vector(start), (look + Vector((0.10, 0.0, 0.24))).normalized())
    lamps.made.extend(twins)


def sea_by_day(eyes):
    """The water on all sides, the light in it, and the haze. The daylight, too, is mirrored by the skin but not by the
    eyes."""
    sea.water(WATER, BRIGHT)
    day = studio.sun(**DAY, name="day")
    _twin(day, eyes, 1.0)
    day.light_linking.receiver_collection = _alone(eyes, "EXCLUDE")
    sea.haze(LOST, REACH)


def _camera(eyes, name, view, places, anchor=None, start=(0.0, 0.0, 0.0)):
    """A camera and its lamps, and where it stands and which ways the right and the upper side of its picture point."""
    target, *view, more = view
    shot, target = USUAL | more, np.subtract(target, start)
    camera = studio.camera(f"camera_{name}", target, *view, shot["lens"], shot["blur"], anchor)
    turned, lamps = np.array(camera.rotation_euler.to_matrix()), sea.Lamps(eyes, AWAY)
    lamps.beside(target, *view, shot["power"], shot["aside"], shot["above"], shot["fill"], shot["color"])
    light_eyes(lamps, camera.location, places, start)
    return camera, lamps, (np.add(camera.location, start), turned[:, 0], turned[:, 1])


def sitting(armature):
    """How the animal sits in the pose that it has now: points of its skin, and its eyes as in _eyes()."""
    graph, points = bpy.context.evaluated_depsgraph_get(), []
    for name in ("arms", "suckers"):
        mesh = bpy.data.objects[name].evaluated_get(graph).data
        points.append(np.empty(3 * len(mesh.vertices), np.float32))
        mesh.vertices.foreach_get("co", points[-1])
    bones = {1: "left_eye", -1: "right_eye"}
    moved = {
        k: armature.pose.bones[n].matrix @ armature.data.bones[n].matrix_local.inverted() for k, n in bones.items()
    }
    return np.concatenate(points).reshape(-1, 3), _eyes(moved)


def scenery(eyes, anchor=None, start=(0.0, 0.0, 0.0), seat=None):
    """The water, the marine snow in it, and the cameras. Each of these has lamps of its own, as if a diver held it, and
    they shine while it is the active one. All travel with the anchor, which stands at start in the sculpture, in m. The
    last camera renders.

    seat is what sitting() gives for the pose on the ground. That gets a camera of its own, which does not travel, and
    the sand is only there for this one."""
    last, views = len(CAMERAS) - 1 + (seat is not None), []
    if seat is not None:
        skin, places = seat
        ground = np.array([0, 0, -adult.value("movement", "floor")])
        camera, lamps, view = _camera(eyes, "resting", (ground + RESTING[0], *RESTING[1:]), places)
        there = set(studio.stage().objects)
        dense, sizes, clear, space = (
            adult.value("movement", name) for name in ("snow", "snow_size", "snow_clear", "snow_space")
        )
        flecks = swimming.snow([view], swim.loop_way(), dense, sizes, clear, ground[2] + 0.03, space)
        sea.snow(*flecks, swim.loop_way(), (0,), *FLECKS)
        lamps.made += [obj for obj in studio.stage().objects if obj not in there]
        lamps.made += sand.ground(skin, ground[2], LOST, REACH)
        lamps.belong(camera, 0, last)
    for name, view in CAMERAS.items():
        camera, lamps, view = _camera(eyes, name, view, _eyes(), anchor, start)
        lamps.belong(camera, len(views) + (seat is not None), last)
        views.append(view)
    sea_by_day(eyes)
    sea.snow(*swim.snow(views), swim.loop_way(), range(-1, 3), *FLECKS)
