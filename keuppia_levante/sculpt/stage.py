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
import skeleton
import suckers
from sculptkit import atlas, sea, studio, swimming

SKIN = ("body", "arms")
#: Color of the water when one looks up, level and down, as sRGB from 0 to 255, and how bright it is.
WATER, BRIGHT = ((108, 184, 208), (26, 104, 146), (96, 146, 154)), 0.65
#: The daylight that comes down through the surface: its height and direction in degrees, how strong it is, its color as
#: red, green and blue light, and how many degrees of the sky it fills.
DAY = {"height": 72, "direction": 150, "power": 1.4, "color": (0.62, 0.93, 1.0), "width": 75}
#: The share of red, green and blue light that is lost on every meter from the animal to the camera, and how many meters
#: of that count. Beyond them stands nothing but water. With a long way a blurred edge, which is half animal and half
#: water, would get a green fringe.
LOST, REACH = (0.32, 0.068, 0.033), 1.2
#: How far the lamps stand from what they light at most, in m.
AWAY = 0.25
#: The finest grain of the skin: how far apart its creases are and how deep, in m.
NET = (0.0004, 0.00003)
#: How the skin shines: its roughness in the hollows and on top of the folds, and how much it mirrors. The last pair is
#: for MuJoCo.
SHINE = {"rough": (0.60, 0.45), "specular": 0.25, "shine": (0.12, 0.25)}
#: The film of slime on it, which mirrors the lamps: how strong it is and how rough, first on most of the skin, where it
#: makes a broad soft gleam, then on the lids and other rims, where it lies tight.
SLIME = (0.32, 0.21), (0.50, 0.13)
#: So many mm a black color cell would stand out from white skin. That breaks up the gleam.
CELLS = 0.02
#: Fine flakes in the water, see swimming.snow(): how many stand in a cubic meter in front of the cameras, how far that
#: reaches and how many there are elsewhere, their sizes, how far they stay from the animal and from the lenses, the
#: height of the way they keep free, and how far their cloud reaches. In m.
SNOW = (30000, 0.45, 8000), (0.0002, 0.0008, 0.0025), (0.11, 0.05), 0.0, (0.06, 0.25, 0.22)
#: What a camera has unless CAMERAS says otherwise: the lens in mm, how bright the lamps are, their color as red, green
#: and blue light, and where the main lamp and the weaker second one stand, to the side of the camera and above it in
#: degrees.
USUAL = {
    "lens": 60, "power": 0.62, "color": (1.0, 0.97, 0.92), "aside": 34, "above": 26, "fill": (-30, 6), "blur": None,
}  # fmt: skip
#: The cameras of the .blend, which travel with the animal: the point looked at in m, the distance in m, and azimuth and
#: elevation in degrees.
CAMERAS = {
    "suckers": ((0.044, -0.026, 0.009), 0.072, 52, -10, {"blur": 22}),
    "crown": ((0.012, 0.0, 0.0), 0.27, 9, 5, {"blur": 11, "aside": 14, "above": 10}),
    "face": ((-0.018, 0.012, 0.004), 0.20, 58, 5, {"blur": 16}),
    "whole": ((0.030, 0.0, -0.004), 0.62, 62, 4, {"blur": 8}),
}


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


def _soft(name, folder, depth, size=NET):
    """A material with the soft, wet look of living flesh, from the images of one mesh."""
    color = studio.picture(folder / f"{name}_color.jpg")
    relief = studio.picture(folder / f"{name}_relief.png", "Non-Color")
    much, *reach = adult.value("glow", "body")
    thin = adult.value("glow", "web")[1:] / 1000
    made = sea.soft_skin(name, color, relief, depth, (much, *np.divide(reach, 1000)), tuple(thin), size, **SHINE)
    studio.texture_node(made, studio.picture(folder / f"{name}_mujoco.jpg"), (-700, 650), "MuJoCo")
    nodes, links = made.node_tree.nodes, made.node_tree.links
    shader, cells = nodes["Principled BSDF"], nodes.new("ShaderNodeBump")
    cells.invert, cells.inputs["Distance"].default_value = True, CELLS / 1000
    links.new(shader.inputs["Base Color"].links[0].from_socket, cells.inputs["Height"])
    links.new(shader.inputs["Normal"].links[0].from_socket, cells.inputs["Normal"])
    for socket in ("Normal", "Coat Normal"):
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
    for given, values in {"flesh": much, "thin": thin, "wet": 0.5 * thin, "rest": form["fins_v"] / 1000}.items():
        sea.give(out["fins"], given, values)
    out["fins"].data.materials.append(_soft("fins", folder, float(skin["fins_depth"])))

    normal = {"suckers": form["suckers_n"]}
    for name in ("suckers", "eyes"):
        out[name] = atlas.make_mesh(
            name, form[f"{name}_v"] / 1000, form[f"{name}_f"], collection, skin[f"{name}_uv"], normal.get(name)
        )
        out[name].data.materials.append(_small(name, folder))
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
    return _slimy(studio.skin_material(name, image, flesh=flesh, bleed=tuple(np.divide(reach, 1000)), **SHINE))


def light_eyes(lamps, camera):
    """Light for the eyes, once the other lamps stand, because those leave the eyes out: they are so large that an eye
    would mirror them as white discs. So each has a weaker twin here that lights nothing but the eyes and is not
    mirrored. What an eye mirrors is one small lamp, a little above the middle of its front."""
    side = 1 if camera[1] > 0 else -1
    look = body.sight()[2] * (1, side, 1)
    facing = Vector(look + np.array([0.10, 0.0, 0.24])).normalized()
    alone = bpy.data.collections.get("lit eyes") or bpy.data.collections.new("lit eyes")
    if not alone.objects:
        alone.objects.link(lamps.eyes)
    others = list(lamps.made)
    lamps.glint(camera, Vector(skeleton.EYE * (1, side, 1)) / 1000, facing)
    for lamp in others:
        twin = lamp.copy()
        twin.data = lamp.data.copy()
        twin.data.energy *= 0.55
        twin.name, twin.visible_glossy = f"{lamp.name} of the eyes", False
        twin.light_linking.receiver_collection = alone
        studio.stage().objects.link(twin)
        lamps.made.append(twin)


def sea_by_day():
    """The water on all sides, the light in it, and the haze."""
    sea.water(WATER, BRIGHT)
    # The eyes do not mirror it. Under water they mirror next to nothing.
    studio.sun(**DAY, name="day").visible_glossy = False
    sea.haze(LOST, REACH)


def scenery(eyes, anchor=None, way=-0.67):
    """The water, the marine snow in it, and the cameras. Each of these has lamps of its own, as if a diver held it, and
    they shine while it is the active one. All travel with the anchor. The last camera renders. way is that of one loop
    of swimming."""
    views = []
    for i, (name, (target, *view, more)) in enumerate(CAMERAS.items()):
        shot = USUAL | more
        camera = studio.camera(f"camera_{name}", target, *view, shot["lens"], shot["blur"], anchor)
        turned, lamps = np.array(camera.rotation_euler.to_matrix()), sea.Lamps(eyes, AWAY)
        views.append((np.array(camera.location), turned[:, 0], turned[:, 1]))
        lamps.beside(target, *view, shot["power"], shot["aside"], shot["above"], shot["fill"], shot["color"])
        light_eyes(lamps, camera.location)
        lamps.belong(camera, i, len(CAMERAS) - 1)
    sea_by_day()
    flakes = swimming.snow(views, way, *SNOW)
    sea.snow(*flakes, way, range(-2, 3), (0.80, 0.84, 0.84), 0.6)
