"""Materials, the water round the animal, and the cameras of the .blend with their lamps.

The scene is the open sea by day at a depth of about 100 m: a soft blue light from above, which has lost all its red on the way
down, and beside the camera the white lamps of a research vehicle, 2 to 4 m from the animal. The water swallows red first. What
is far from the camera sinks into the blue. That is worked out in the compositor, never in the materials.
"""

from pathlib import Path

import numpy as np
from mathutils import Vector

import adult
import skeleton
from sculptkit import atlas, sea, studio

SKIN = ("body", "outside", "inside")
#: Color of the water when one looks up, level and down, as sRGB from 0 to 255.
WATER = ((46, 120, 150), (8, 42, 66), (3, 16, 26))
#: The share of red, green and blue light that is lost on every meter from the animal to the camera.
LOST = (0.058, 0.029, 0.021)
#: How far the lamps stand from what they light at most, in m.
AWAY = 4.0
#: What a camera has unless CAMERAS says otherwise: the lens in mm, how bright the lamps are, their color as red, green and blue
#: light, where the main lamp stands, to the side of the camera and above it in degrees, where the weaker second lamp stands, and
#: the points that lamps aim at, each with its share of the light, if it is not the one point the camera looks at. Torches are
#: narrow lamps for single places: the point they aim at, how far from it they stand, to the side of the camera and above it in
#: degrees, how wide their beam is in degrees, and their strength, where 1 is as bright as the main lamp.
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
#: The cameras of the .blend, which travel with the animal: the point looked at in m, the distance in m, and azimuth and elevation
#: in degrees.
CAMERAS = {
    # So far away that the sculpted pose and the whole loop fit into the picture.
    "crown": (
        (-3.70, 0.30, -0.10),
        8.8,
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
            # the fin that shows behind the web, and the third one the body there. Without them both would be black shapes against
            # the bright water.
            "torches": (
                ((-2.3, 0.1, -0.2), 8.0, 4, 6, 13, 1.0),
                ((0.65, 1.25, 0.2), 4.0, 6, -10, 30, 0.6),
                ((0.35, 0.75, 0.05), 4.0, -22, -6, 48, 1.2),
            ),
        },
    ),
    "front": (
        (-1.30, -0.10, 0.22),
        7.4,
        -48,
        16,
        {"lens": 35.5, "lit": ((0.6, -0.2, 0.1, 1.0), (-3.4, -0.4, 0.4, 1.1))},
    ),
}


def _skin(name, folder, depth):
    """The material of one of the three large images."""
    color = studio.picture(folder / f"{name}_color.png")
    relief = studio.picture(folder / f"{name}_relief.png", "Non-Color")
    flesh, rims, net = adult.value("glow", "flesh"), adult.value("glow", "rims"), adult.value("relief", "net")
    return sea.soft_skin(name, color, relief, depth, flesh, rims, net)


def animal(form, skin, folder, collection=None):
    """Every mesh of the animal with its material, without joints. form and skin are the arrays that make.py saves."""
    folder, out = Path(folder), {}
    v = form["hide_v"] / 1000
    for name in SKIN:
        f = skin[f"{name}_f"]
        used, corner = np.unique(f, return_inverse=True)
        # The skin is cut into three meshes. With the normals of the whole one, no cut shows in the light.
        uv, normal = skin[f"{name}_uv"], skin["normal"][used]
        out[name] = atlas.make_mesh(name, v[used], corner.reshape(-1, 3), collection, uv, normal)
        for given, values in (("flesh", skin["flesh"]), ("thin", skin["thin"]), ("rest", v)):
            sea.give(out[name], given, values[used])
        out[name].data.materials.append(_skin(name, folder, float(skin[f"{name}_depth"])))
    for name in ("suckers", "cirri", "eyes", "beak"):
        out[name] = atlas.make_mesh(name, form[f"{name}_v"] / 1000, form[f"{name}_f"], collection, skin[f"{name}_uv"])
        out[name].data.materials.append(_small(name, folder))
    return out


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


def glint(lamps, camera):
    """A small lamp for the eye on the side of the camera. The front of the eye mirrors it a little above the middle and
    to the right. The groove round the front mirrors it as well, but on that side the lids cover most of the groove."""
    side = 1 if camera[1] > 0 else -1
    lamps.glint(camera, Vector(skeleton.EYE * (1, side, 1)) / 1000, studio.toward(7, 90 * side + 8.5))
