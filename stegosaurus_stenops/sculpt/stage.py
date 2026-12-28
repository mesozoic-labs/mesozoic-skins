"""The place the animal stands in: the muddy shore of a shallow pond, before a wall of giant araucarias in the haze.

It is chosen after the place where the animal was found: Red Canyon Ranch Quarry near Shell, Wyoming, in the Morrison
Formation, about 150 million years old. The claystone just below the skeleton is olive-green, and the animal may have
died in a pond or a cut-off bend of a river (Maidment et al. 2015). In the same basin grew two araucarias that were at
least 64 to 65 and 74 to 78 m high (Gee et al. 2025). The tallest here are 46 m. Ferns, horsetails, cycads and conifers
are known from the formation (National Park Service, Richmond 2023). There is no grass here, and no flower and no
broad-leaved tree, because none are known from that time. Where things stand, the colors and the light are chosen.
Lengths here are meters.
"""

from functools import partial

import numpy as np

import feet
from adult import SPEC
from sculptkit import mud, plants, studio
from sculptkit.pattern import flat
from sculptkit.surface import step

#: The sun's height and direction in degrees: 0 is ahead of the animal, 90 to its left. From here it reaches between the
#: two rows of plates.
SUN = (40, 100)
#: The strength of the sky.
SKY = 0.066
#: The haze. Its color is what this sky shows at the horizon. Then where it begins, how many meters it takes to thicken,
#: and how bright it is.
AIR = ((0.95, 0.985, 0.955), 34.0, 150.0, 11.0 * SKY)
#: The level of the water, and of the ground round the feet, which press their prints down to 0. How damp those get.
WATER, GROUND, DAMP = -0.042, 0.016, 0.70
#: The shore: how far to the left of the animal the water begins, and how much this line sways.
SHORE, SWAYS = 1.75, 0.42
#: How large the prints are, where 1 stands for feet 55 cm long.
LARGE = 0.65


def _soles():
    """What presses the ground: circles of x, y and radius."""
    c, own = SPEC["hand"], feet.frame("hand")
    # The hands press first. Else the older print of a hand would leave a hole under the hind foot that stands in it now.
    made = mud.soles({"fingers": (c, own), "toes": (SPEC["hind_foot"], feet.frame("hind_foot"))}, LARGE)
    # Each toe presses 10 mm further ahead and 18 mm wider than it is. Else a hoof hangs over the older print of a hand,
    # and another one is hidden behind the rim of its own.
    for side in ("left", "right"):
        made[f"{side}_toes"][1:] += 0.010, 0, 0.018
    # The hand is a half ring, not one round pad: three circles across it, and one under the stump of each finger. The
    # hoof II comes from the kit, after the pad and the hoof I, which hangs above the ground.
    rows = [(58, 36, 65), (34, -31, 65), (9, -99, 65), *((*path[-1][:2], radii[-1]) for path, radii, _ in c["ridges"])]
    x, y, r = np.array(rows, float).T
    left = np.column_stack([own(np.column_stack([x, y, 0 * x]))[:, :2], r]) / 1000
    left = np.vstack([left, made["left_fingers"][2:]])
    return made | {"left_fingers": left, "right_fingers": left * (1, -1, 1)}


#: The prints of the animal. It steps as far as in its walk.
SOLES = _soles()
PRINTS = mud.Prints(SOLES, SPEC["movement"]["walk"]["stride"], WATER, DAMP, LARGE)


def _to_water(x, y):
    """How many meters a place lies from the water, less than 0 in it."""
    line = SHORE + SWAYS * 1.6 * flat(x, 0 * x, 5.5, 2, 21) + 0.35 * flat(x, y, 1.6, 3, 22)
    line = line - 0.55 * step(np.abs(x - 0.6), 4.5, 12)  # The shore bends toward the animal at both sides.
    return line - y


def height(x, y):
    """The ground everywhere. Where the animal stands and walks it is almost level."""
    path, dry = 1 - step(np.abs(y), 0.9, 2.6), _to_water(x, y)
    land = 0.040 * flat(x, y, 3.6, 3, 5) + 0.030 * flat(x, y, 13, 2, 6)
    land = land + 0.16 * step(-y, 3, 11) + 0.55 * step(-y, 9, 60)  # Away from the water it rises.
    land = land * (1 - 0.85 * path)
    bank = np.where(dry > 0, 0.052 * np.tanh(dry / 1.5), 0.12 * np.tanh(dry / 1.6))
    far = step(-dry, 9, 26) * 0.35  # The other shore, behind the cameras.
    level = WATER + 0.004 + bank * (GROUND - WATER) / 0.045
    level = np.minimum(level, GROUND)
    pressed, clear, _ = PRINTS(x, y)
    fine = 0.007 * flat(x, y, 0.26, 3, 8) + 0.004 * flat(x, y, 0.08, 2, 10)
    return (
        clear * (level + np.where(dry > 0.6, land * step(dry, 0.6, 2.5), 0) + far + fine * (1 - 0.4 * path)) + pressed
    )


def _color(name, dark, light, size=0.4, rough=0.7, bump=0.0, stretch=(1, 1, 1), specular=0.3):
    return studio.hazy(studio.noisy_material(name, dark, light, size, rough, bump, stretch, specular=specular), *AIR)


def _dry(shore, x, y):
    """Open the cracks of the mud in front, where it has dried for longest: there it is less than not wet."""
    x, y = np.stack(np.meshgrid(x, y, indexing="ij")).reshape(2, -1)
    wet, values = shore.data.attributes["wet"].data, np.zeros(len(x), np.float32)
    wet.foreach_get("value", values)
    long = step(_to_water(x, y), 0.5, 1.1) * step(y, -1.6, 0.4) * step(0.55 + flat(x, y, 1.9, 2, 91), 0.2, 0.6)
    wet.foreach_set("value", np.where(values > 0.12, values, values - 0.34 * long).astype(np.float32))


def ground(seed=5, full=1.0):
    """The shore with everything that lies and grows on it. full makes the plants fewer for a trial."""
    rng = np.random.default_rng(seed)
    x = mud.lines(((-7, -2.6, 0.06), (-2.6, 5.4, 0.017), (5.4, 8, 0.06)), 900)
    y = mud.lines(((-7, -0.75, 0.06), (-0.75, 1.0, 0.017), (1.0, 8, 0.045)), 900)
    shore = mud.ground(x, y, height, PRINTS, mud.silt((0.040, 0.036, 0.022), (0.135, 0.118, 0.074), AIR))
    _dry(shore, x, y)
    water = studio.hazy(studio.noisy_material("water", (0.020, 0.024, 0.014), (0.030, 0.034, 0.020), 3.0, rough=0.03,
                                              bump=0.0009, specular=0.5), *AIR)  # fmt: skip
    studio.put(studio.shape("water", 900 * np.array([(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)]), [(0, 1, 2, 3)], water),
               (0, 0, WATER))  # fmt: skip

    bark = _color("bark", (0.055, 0.040, 0.030), (0.21, 0.165, 0.125), 0.22, 0.92, 0.02, (1, 1, 0.30))
    fern = [_color(f"fern_{k}", dark, light, 0.35, 0.50) for k, (dark, light) in enumerate((
        ((0.030, 0.056, 0.014), (0.105, 0.160, 0.040)), ((0.046, 0.066, 0.016), (0.165, 0.200, 0.052)),
    ))]  # fmt: skip
    needles = _color("needles", (0.018, 0.034, 0.016), (0.060, 0.092, 0.040), 0.5, 0.6)
    stems = [_color(f"stems_{k}", dark, light, 0.35, 0.5) for k, (dark, light) in enumerate((
        ((0.030, 0.058, 0.018), (0.095, 0.150, 0.045)), ((0.040, 0.062, 0.020), (0.140, 0.170, 0.055)),
    ))]  # fmt: skip
    stiff = [_color("cycad", (0.022, 0.044, 0.018), (0.075, 0.118, 0.042), 0.3, 0.38)]
    old = _color("old_wood", (0.060, 0.042, 0.028), (0.230, 0.165, 0.105), 0.06, 0.9)
    collars = _color("collars", (0.030, 0.022, 0.014), (0.085, 0.060, 0.036), 0.05, 0.8)
    fallen = [_color(f"fallen_{k}", dark, light, 0.12, 0.8) for k, (dark, light) in enumerate((
        ((0.045, 0.030, 0.018), (0.19, 0.125, 0.070)), ((0.022, 0.017, 0.011), (0.080, 0.058, 0.036)),
        ((0.050, 0.040, 0.018), (0.150, 0.120, 0.050)),
    ))]  # fmt: skip

    strew, several = partial(plants.strew, rng, height), partial(plants.several, rng)
    ferns = several("_fern", plants.fern, 5, (fern, False))
    horsetails = several("_horsetails", plants.horsetails, 3, (stems, True), ([collars], True))
    cycads = several("_cycad", plants.cycad, 3, ([old], False), (stiff, False))
    giants = several(
        "_araucaria", lambda r: plants.conifer(r, 35, 0.60, 9.5, 0.11), 3, ([bark], True), ([needles], True)
    )
    sticks = several("_stick", plants.stick, 5, ([bark], True))

    def wild(count, near, far, power, patch, least):
        """Random places in patches on land, off the animal's way."""
        p = studio.ring(rng, int(count * full), near, far, power) + (0.6, 0.0)
        grown = flat(p[:, 0], p[:, 1], patch, 2, 31 + int(patch)) > least
        return p[grown & (p[:, 1] < -1.25 - 0.3 * np.sin(1.3 * p[:, 0]))]

    dry = WATER + 0.012
    strew(dry, ferns, wild(1700, 1.9, 30, 1.15, 3.4, 0.05), (0.25, 0.85), 0.02)
    strew(dry, ferns, wild(3600, 13, 75, 1.0, 9.0, -0.14), (0.8, 1.7), 0.03)
    p = wild(110, 4.5, 26, 1.0, 4.0, 0.05)
    strew(dry, cycads, p[(np.abs(p[:, 0] - 0.4) > 2.4) | (p[:, 1] < -9)], (0.8, 1.5), 0.02)
    # Horsetails stand with their feet in the shallow water, on both sides of the open view.
    p = np.column_stack([rng.uniform(-14, 15, int(520 * full)), rng.uniform(0.2, 6.5, int(520 * full))])
    deep = -_to_water(*p.T)
    p = p[(deep > -0.18) & (deep < 1.1) & ((p[:, 0] > 5.2) | (p[:, 0] < -3.4))]
    strew(-9, horsetails, p[flat(*p.T, 2.6, 2, 61) > -0.10], (0.55, 1.0), 0.0, 0.03)
    # The wall of the forest: trees 32 to 46 m high, whose lowest branches grow at a quarter of that.
    trees = np.column_stack([rng.uniform(-90, 90, 420), -rng.uniform(34, 130, 420)])
    keep = np.array([(np.hypot(*(trees[:i] - t).T) > 7.0).all() if i else True for i, t in enumerate(trees)])
    trees = trees[keep]
    strew(dry, giants, trees[::2], (0.9, 1.3), 0.05, 0.012)
    strew(dry, giants, trees[1::2], (0.35, 0.8), 0.05, 0.02)  # Younger ones.
    side = studio.ring(rng, 90, 42, 110, 1.0)
    side = side[(side[:, 1] > -30) & (np.abs(side[:, 0]) > 25)]
    strew(-9, giants, side, (0.6, 1.3), 0.05, 0.012)
    lying = _color("lying_bark", (0.045, 0.034, 0.025), (0.19, 0.15, 0.11), 0.22, 0.92, 0.02, (0.12, 1, 1))
    for px, py, long, turn, sink in ((-17.5, -9.5, 11.0, 0.85, 0.16), (12.0, -13.0, 11.0, 2.2, 0.16)):
        at = (px, py, height(np.array([px]), np.array([py]))[0] + 0.052 * long - sink)
        studio.put(studio.shape("log", *plants.log(rng, long), lying), at, 1.0, turn, (rng.uniform(0, 6), 0.015))
    strew(dry, sticks, wild(130, 1.7, 18, 1.0, 2.0, -0.2), (0.5, 1.5), 0.0, 0.02)
    # In front it is open: small twigs on the mud, and more leaves than elsewhere.
    front = np.column_stack([rng.uniform(-7, 8, int(900 * full)), rng.uniform(0.5, 2.9, int(900 * full))])
    front = front[_to_water(*front.T) > 0.12]
    p = front[front[:, 1] > 1.15][: int(70 * full)]
    strew(dry, sticks, p, (0.25, 0.75), 0.0, 0.02)
    spread, kinds = [], []
    for k in range(6):
        kinds.append(plants.litter(rng, (0.025, 0.085), (0.12, 0.30)))
        spread.append([studio.shape("litter", *kinds[k], fallen[k % 3])])
    p = studio.ring(rng, int(1100 * full), 0.8, 20, 1.0) + (0.6, 0.0)
    p = p[(flat(p[:, 0], p[:, 1], 2.4, 2, 77) > 0.04) & (_to_water(*p.T) > 0.35)]
    p = np.vstack([p, front[flat(front[:, 0], front[:, 1], 1.5, 2, 78) > -0.05]])
    trodden = (np.abs(p[:, 0] - 0.4) < 8.0) & (p[:, 1] > -1.4) & (p[:, 1] < 3.0)
    strew(dry, spread, p[~trodden], (0.8, 1.2), 0.0, 0.0)
    if trodden.any():
        v, faces, kind = mud.trodden(rng, kinds, p[trodden], height, PRINTS)
        mesh = studio.shape("trodden_leaves", v, faces, fallen[0])
        for look in fallen[1:]:
            mesh.materials.append(look)
        mesh.polygons.foreach_set("material_index", kind % len(fallen))
        studio.put(mesh, (0, 0, 0))


def light():
    """The sun of the late morning in thin haze, which makes a wide part of the sky round the sun bright. That light
    reaches into narrow shadows, as those between the plates.
    """
    # 75 degrees wide, a little lower than the sun and nearer to where the animal looks.
    studio.sun(SUN[0] - 2, SUN[1] - 34, 1.1, (1.0, 0.96, 0.90), 75, "glow of the haze")
    return studio.daylight(*SUN, power=5.0, sky=SKY, color=(1.0, 0.92, 0.79), pale=0.62, width=0.8)


#: Point to look at in meters, distance, azimuth, elevation, lens and f-stop, as in studio.camera(). The last renders.
CAMERAS = {
    "camera_face": ((2.52, 0.03, 1.17), 3.6, 56, 4, 85, 11),
    "camera_whole": ((0.15, 0.0, 0.98), 14.5, 62, 4.5, 78, 16),
}
