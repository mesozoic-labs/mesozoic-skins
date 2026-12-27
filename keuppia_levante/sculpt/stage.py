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
from sculptkit import atlas, sea, studio, swimming

SKIN = ("body", "arms")
#: Color of the water when one looks up, level and down, as sRGB from 0 to 255, and how bright it is.
WATER, BRIGHT = ((108, 184, 208), (26, 104, 146), (96, 146, 154)), 1.0
#: The share of red, green and blue light that is lost on every meter from the animal to the camera.
LOST = (0.32, 0.068, 0.033)
#: How far the lamps stand from what they light at most, in m.
AWAY = 0.25
#: The finest grain of the skin: how far apart its creases are and how deep, in m.
NET = (0.0004, 0.00003)
#: How the skin shines: its roughness in the hollows and on top of the folds, and how much it mirrors. The last pair is
#: for MuJoCo.
SHINE = {"rough": (0.60, 0.45), "specular": 0.25, "shine": (0.12, 0.25)}
#: The film of slime on it, in which lamps make small sharp lights: how strong it is and how rough.
SLIME = 0.30, 0.20
#: Fine flakes in the water, see swimming.snow(): how many stand in a cubic meter in front of the cameras, how far that
#: reaches and how many there are elsewhere, their sizes, how far they stay from the animal and from the lenses, the
#: height of the way they keep free, and how far their cloud reaches. In m.
SNOW = (30000, 0.45, 8000), (0.0002, 0.0008, 0.0025), (0.11, 0.05), 0.0, (0.06, 0.25, 0.22)
#: What a camera has unless CAMERAS says otherwise: the lens in mm, how bright the lamps are, their color as red, green
#: and blue light, and where the main lamp and the weaker second one stand, to the side of the camera and above it in
#: degrees.
USUAL = {
    "lens": 50, "power": 0.5, "color": (1.0, 0.97, 0.92), "aside": 34, "above": 26, "fill": (-30, 6), "blur": None,
}  # fmt: skip
#: The cameras of the .blend, which travel with the animal: the point looked at in m, the distance in m, and azimuth and
#: elevation in degrees.
CAMERAS = {
    "whole": ((0.030, 0.0, -0.004), 0.62, 62, 12, {"lens": 60}),
    "face": ((-0.018, 0.012, 0.004), 0.20, 58, 14, {"lens": 60}),
}


def _soft(name, folder, depth, size=NET):
    """A material with the soft, wet look of living flesh, from the images of one mesh."""
    color = studio.picture(folder / f"{name}_color.jpg")
    relief = studio.picture(folder / f"{name}_relief.png", "Non-Color")
    much, *reach = adult.value("glow", "body")
    thin = adult.value("glow", "web")[1:] / 1000
    made = sea.soft_skin(name, color, relief, depth, (much, *np.divide(reach, 1000)), tuple(thin), size, **SHINE)
    shader = made.node_tree.nodes["Principled BSDF"]
    shader.inputs["Coat Weight"].default_value, shader.inputs["Coat Roughness"].default_value = SLIME
    made.node_tree.links.new(shader.inputs["Normal"].links[0].from_socket, shader.inputs["Coat Normal"])
    return made


def animal(form, skin, folder, collection=None):
    """Every mesh of the animal with its material, without joints. form and skin are the arrays that make.py saves."""
    folder, out, v = Path(folder), {}, form["hide_v"] / 1000
    for name in SKIN:
        f = skin[f"{name}_f"]
        used, corner = np.unique(f, return_inverse=True)
        # The skin is cut into two meshes. With the normals of the whole one, no cut shows in the light.
        uv, normal = skin[f"{name}_uv"], skin["normal"][used]
        out[name] = atlas.make_mesh(name, v[used], corner.reshape(-1, 3), collection, uv, normal)
        for given, values in (("flesh", skin["flesh"]), ("thin", skin["thin"]), ("rest", v)):
            sea.give(out[name], given, values[used])
        out[name].data.materials.append(_soft(name, folder, float(skin[f"{name}_depth"])))
    out["fins"] = atlas.make_mesh("fins", form["fins_v"] / 1000, form["fins_f"], collection, skin["fins_uv"])
    far = form["fins_far"]
    much = np.interp(far, (0.0, 0.5), (adult.value("glow", "body")[0], adult.value("glow", "fins")[0]))
    for given, values in (
        ("flesh", much),
        ("thin", np.interp(far, (0.1, 0.6), (0, 1))),
        ("rest", form["fins_v"] / 1000),
    ):
        sea.give(out["fins"], given, values)
    out["fins"].data.materials.append(_soft("fins", folder, float(skin["fins_depth"])))

    normal = {"suckers": form["suckers_n"]}
    for name in ("suckers", "eyes"):
        out[name] = atlas.make_mesh(
            name, form[f"{name}_v"] / 1000, form[f"{name}_f"], collection, skin[f"{name}_uv"], normal.get(name)
        )
        out[name].data.materials.append(_small(name, folder))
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
    coat = dict(zip(("coat", "coat_rough"), SLIME))
    return studio.skin_material(name, image, flesh=flesh, bleed=tuple(np.divide(reach, 1000)), **coat, **SHINE)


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
    sea.water(WATER, BRIGHT)
    sea.haze(LOST, 25.0)
    flakes = swimming.snow(views, way, *SNOW)
    sea.snow(*flakes, way, range(-2, 3), (0.80, 0.84, 0.84), 0.6)
