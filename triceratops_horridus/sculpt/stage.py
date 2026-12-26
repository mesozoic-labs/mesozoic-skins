"""The place the animal stands in: a floodplain of damp silt after rain, with scattered trees in the haze.

Horned dinosaurs of this time are found in mudstone almost twice as often as in sandstone, so they lived on the
floodplain, away from the rivers (Lyson and Longrich 2011). About nine of ten kinds of leaves from there belong to
broad-leaved plants (Johnson 2006), and at one site with a dinosaur a dawn redwood came third, after two broad-leaved
trees (Beatty et al. 2022). Both are abstracts. No source that was opened names grass, so there is none. Where things
stand, the puddles, the colors and the light are chosen. Lengths here are meters.
"""

from functools import partial

import numpy as np

from sculptkit import mud, plants, studio
from sculptkit.pattern import flat
from sculptkit.surface import step
from spec import SPEC, foot_frame

#: The sun's height and direction in degrees: 0 is ahead of the animal, 90 to its left. It shines across the flank.
SUN = (31, 98)
#: The strength of the sky.
SKY = 0.072
#: The haze. Its color is what this sky shows at the horizon, so that the plain has no edge. Then where it begins, how
#: many meters it takes to thicken, and how bright it is.
AIR = ((0.955, 1.0, 0.99), 20.0, 115.0, 12.3 * SKY)
#: The level of the water, and of the ground round the feet, which press their prints down to 0. How damp those get.
WATER, GROUND, DAMP = -0.030, 0.024, 0.55
#: The prints of the animal. It steps as far as in its walk.
SOLES = mud.soles({"fingers": (SPEC["hand"], foot_frame("hand")), "toes": (SPEC["hind_foot"], foot_frame("hind_foot"))})
PRINTS = mud.Prints(SOLES, SPEC["movement"]["walk"]["stride"], WATER, DAMP)
#: Puddles near the animal: x, y, and half their length and width. The last is a pond.
PUDDLES = (
    (3.9, 2.3, 1.5, 0.7),
    (-0.6, 3.3, 1.9, 0.8),
    (-3.4, -2.6, 1.6, 0.9),
    (6.4, -1.9, 1.7, 0.8),
    (-24, -17, 15, 7),
)


def height(x, y):
    """The ground everywhere. Where the animal stands and walks it is almost level."""
    path = 1 - step(np.abs(y), 1.2, 3.0)
    land = 0.045 * flat(x, y, 4.2, 3, 5) + 0.030 * flat(x, y, 14, 2, 6) + 0.05 * step(np.hypot(x, y), 12, 60)
    hollow = np.zeros(len(x))
    for a, b, long, wide in PUDDLES:
        away = np.hypot((x - a) / long, (y - b) / wide) + 0.45 * flat(x, y, 0.55 * wide + 0.4, 3, 7)
        hollow = np.maximum(hollow, 1 - step(away, 0.35, 1.25))
    more = step(flat(x, y, 9, 2, 9), 0.20, 0.48) * step(np.hypot(x - 1, y), 6, 14)
    land = land * (1 - 0.8 * path) - 0.085 * np.maximum(hollow, more) * (1 - path)
    pressed, clear, _ = PRINTS(x, y)
    fine = 0.010 * flat(x, y, 0.30, 3, 8) + 0.006 * flat(x, y, 0.09, 2, 10)
    return clear * (GROUND + land + fine * (1 - 0.4 * path)) + pressed


def _color(name, dark, light, size=0.4, rough=0.7, bump=0.0, stretch=(1, 1, 1), specular=0.3):
    return studio.hazy(studio.noisy_material(name, dark, light, size, rough, bump, stretch, specular=specular), *AIR)


def _herb(rng):
    """A low plant with broad leaves on bent stalks, about 0.6 across."""
    count = rng.integers(9, 16)
    turn, rise = 2.4 * np.arange(count) + rng.normal(0, 0.3, count), rng.uniform(0.35, 1.25, count)
    way = np.column_stack([np.cos(turn) * np.cos(rise), np.sin(turn) * np.cos(rise), np.sin(rise)])
    stalk = rng.uniform(0.10, 0.26, count)
    ends = way * stalk[:, None]
    parts = [plants.leaves(ends, way * (1, 1, 0.25), rng.uniform(0.11, 0.19, count), rng.uniform(0.08, 0.13, count))]
    parts += [plants.tube([(0, 0, -0.02), 0.6 * end + (0, 0, 0.012), end], (0.004, 0.003, 0.002), 3) for end in ends]
    return plants.joined(parts)


def _shrub(rng):
    """A young broad-leaved tree or shrub, about 1.6 high: its wood and its leaves."""
    ends, parts = [], []
    for _ in range(rng.integers(4, 7)):
        turn, rise = rng.uniform(0, 2 * np.pi), rng.uniform(0.8, 1.4)
        way = np.array([np.cos(turn) * np.cos(rise), np.sin(turn) * np.cos(rise), np.sin(rise)])
        plants.branches(rng, (0, 0, -0.03), way, rng.uniform(0.5, 0.8), 0.014, 2, 0.5, ends, parts)
    return plants.joined(parts), plants.crown(rng, ends, 620, 0.105, 0.052, 0.05)


def _broad_tree(rng):
    """A broad-leaved tree, about 14 high, with roots that spread at its foot."""
    ends, parts = [], []
    z = np.array([-0.3, 0.0, 0.25, 0.7, 1.5, 3.0, 4.6])
    lean = np.cumsum(rng.normal(0, 0.05, (7, 2)), axis=0)
    trunk = np.column_stack([lean, z])
    parts.append(plants.tube(trunk, (0.62, 0.50, 0.37, 0.30, 0.27, 0.24, 0.21), 14))
    for k in range(rng.integers(4, 6)):
        turn, rise = 2.1 * k + rng.normal(0, 0.4), rng.uniform(0.75, 1.35)
        way = np.array([np.cos(turn) * np.cos(rise), np.sin(turn) * np.cos(rise), np.sin(rise)])
        start = trunk[-1] - (0, 0, rng.uniform(0, 1.6) if k else 0)
        plants.branches(rng, start, way, rng.uniform(2.8, 4.2), 0.13, 3, 0.55, ends, parts, 0.10)
    return plants.joined(parts), plants.crown(rng, ends, 26000, 0.21, 0.12, 0.45, plants.FAR_LEAF, plants.FAR_FACES)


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
    x = mud.lines(((-9, -3.2, 0.06), (-3.2, 7.2, 0.019), (7.2, 9, 0.06)), 900)
    y = mud.lines(((-6, -0.95, 0.06), (-0.95, 0.95, 0.019), (0.95, 7, 0.06)), 900)
    mud.ground(x, y, height, PRINTS, mud.silt((0.062, 0.046, 0.031), (0.185, 0.138, 0.090), AIR))
    water = studio.hazy(studio.noisy_material("water", (0.030, 0.024, 0.016), (0.040, 0.032, 0.022), 3.0, rough=0.035,
                                              bump=0.0010, specular=0.5), *AIR)  # fmt: skip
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

    strew = partial(plants.strew, rng, height, WATER + 0.008)
    conifer = partial(plants.conifer, high=18, thick=0.36, bare=3.6, wide=0.235)
    several, wood, leaves = partial(plants.several, rng), ([bark], True), (greens, False)
    ferns, herbs = several("_fern", plants.fern, 5, leaves), several("_herb", _herb, 6, leaves)
    shrubs, broad = several("_shrub", _shrub, 4, wood, leaves), several("_broad_tree", _broad_tree, 4, wood, leaves)
    redwoods = several("_redwood", conifer, 2, wood, ([greens[2]], True))
    sticks = several("_stick", plants.stick, 5, wood)

    def wild(count, near, far, power, patch, least=0.0):
        """Random places in patches, off the animal's way."""
        p = studio.ring(rng, count, near, far, power) + (1.0, 0.0)
        grown = flat(p[:, 0], p[:, 1], patch, 2, 31 + int(patch)) > least
        return p[grown & (np.abs(p[:, 1]) > 1.35 + 0.3 * np.sin(1.3 * p[:, 0]))]

    low, high = wild(2600, 1.6, 45, 1.25, 3.0, 0.02), wild(420, 6, 70, 1.0, 7.0, -0.05)
    strew(herbs, low, (0.45, 0.95))
    strew(ferns, wild(900, 3.0, 50, 1.1, 5.0, 0.10), (0.45, 0.85), 0.02)
    strew(shrubs, high[~_open(*high.T)], (0.6, 1.5), 0.02)
    trees = studio.ring(rng, 420, 24, 165, 0.75)
    toward = np.array([np.cos(np.deg2rad(SUN[1])), np.sin(np.deg2rad(SUN[1]))])
    shades = (trees @ toward > 0) & (np.abs(trees @ (-toward[1], toward[0])) < 9) & (np.hypot(*trees.T) < 45)
    trees = trees[~_open(*trees.T) & ~shades]
    strew(broad, trees[::2], (0.7, 1.45), 0.05, 0.03)
    strew(redwoods, trees[1::4], (0.75, 1.3), 0.05, 0.015)
    strew(broad, trees[3::4], (0.6, 1.2), 0.05, 0.03)
    lying = _color("lying_bark", (0.036, 0.028, 0.020), (0.19, 0.15, 0.11), 0.22, 0.92, 0.02, (0.12, 1, 1))
    for px, py, long, turn, sink in (
        (-9.4, -3.4, 7.0, 2.62, 0.10),
        (-16.0, -15.0, 8.0, 0.2, 0.12),
        (13.0, -13.0, 6.0, 1.2, 0.05),
    ):
        place = (px, py, height(np.array([px]), np.array([py]))[0] + 0.052 * long - sink)
        studio.put(studio.shape("log", *plants.log(rng, long), lying), place, 1.0, turn, (rng.uniform(0, 6), 0.015))
    strew(sticks, wild(130, 1.8, 20, 1.0, 2.0, -0.2), (0.5, 1.5), 0.0, 0.02)
    spread, kinds = [], []
    for k in range(8):
        kinds.append(plants.litter(rng, (0.035, 0.095), (0.34, 0.55)))
        spread.append([studio.shape("litter", *kinds[k], fallen[k % 4])])
    p = studio.ring(rng, 2300, 0.8, 24, 1.0) + (1.0, 0.0)
    p = p[flat(p[:, 0], p[:, 1], 3.4, 2, 77) > -0.08]
    trodden = (np.abs(p[:, 0] + 0.7) < 9.5) & (np.abs(p[:, 1]) < 2.2)  # From its oldest print to the end of its walk.
    strew(spread, p[~trodden], (0.8, 1.2), 0.0, 0.0)
    v, faces, kind = mud.trodden(rng, kinds, p[trodden], height, PRINTS)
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
