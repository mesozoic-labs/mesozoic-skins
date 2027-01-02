"""The place the animal walks through: the wide, almost dry bed of a sand river at the end of the dry season.

It is chosen after the place where the neotype was found: Felch Quarry 1 in Garden Park near Cañon City, Colorado, in
the Morrison Formation, about 150 million years old. A river of sand and gravel flowed there and at times stood still,
and many animals got stuck in a mire (the city's museum after Evanoff and Carpenter 1998). The land was dry, with rain
in one season (Turner and Peterson 2004, Parrish et al. 2004) and long droughts. Horsetails and conifers are known from
the area (City of Cañon City), ferns, cycads, bennettites and relatives of the ginkgo from a few kilometers away (Gorman
et al. 2007), and conifers with leaves like scales from the formation (Richmond 2023). There is no grass here, and no
flower, no broad-leaved tree and no palm, because none are known from that time. Where things stand, the bones, the
colors, the time of the year and the light are chosen.

It is the dry river of the website's playground, with the same banks, channels, pools, trees and tones. Lengths here are
meters.
"""

from functools import cache, partial
from typing import NamedTuple

import bpy
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree

from adult import SPEC
from sculptkit import mud, plants, studio
from sculptkit.pattern import along, flat
from sculptkit.surface import step

#: The sun's height and direction in degrees: 0 is ahead of the animal, 90 to its left. From here it shines along the
#: flank, so that the shadows show the form of the body, and across the ripples and cracks of the ground.
SUN = (25, 26)
#: The strength of the sky as one sees it, and as it lights the shade.
SKY, SHADE = 0.048, 0.095
#: The air: its color, where the haze begins, how many meters it takes to thicken, and how bright it is.
AIR = ((0.60, 0.68, 0.78), 25.0, 750.0, 0.75)
#: The level of the water, and of the ground round the feet, which press their prints down to 0. How damp those get.
WATER, GROUND, DAMP = -0.10, 0.016, 0.55
#: How high the plain is where the land ends and only a flat ring goes on to the horizon.
PLAIN = 1.7
#: The land looks the same again after so many meters along the river.
AGAIN = 160.0

#: The bank on the right of the animal and the one on its left: x, how far away the edge of the plain is there and how
#: high the plain. Then where it has slumped into a ramp: x and half the length.
RIGHT = ((-74, 34.5, 1.50), (-58, 40.0, 1.10), (-41, 37.0, 1.50), (-24, 32.0, 1.90), (-7, 34.5, 1.70), (10, 39.0, 1.25),
         (27, 41.5, 1.00), (45, 37.0, 1.45), (62, 32.0, 1.85))  # fmt: skip
LEFT = ((-70, 50.5, 1.05), (-52, 46.0, 1.55), (-34, 45.0, 1.85), (-15, 48.5, 1.40), (4, 51.0, 1.05), (22, 47.5, 1.50),
        (40, 45.0, 1.90), (59, 48.0, 1.45), (75, 51.0, 1.10))  # fmt: skip
SLUMPS = ((-49, 7.0), (36, 5.0)), ((-22, 6.0), (63, 7.5))
#: A gully that the rain on the plain has cut into the right bank, from its mouth to its head: x and y.
GULLY = ((-9.0, -31.5), (-9.4, -36.5), (-12.0, -41.5), (-16.5, -45.5), (-19.0, -50.0))
#: Old channels of the river: places in their middle, x and y, and the pools that are left in them: x, half the length
#: and half the width.
CHANNELS = (
    (((-73, 7.0), (-60, 6.0), (-46, 7.3), (-33, 5.8), (-20, 7.0), (-9, 6.3), (1, 5.3), (9, 6.6), (18, 5.6), (30, 7.6),
      (42, 6.0), (54, 7.5), (67, 5.9)),
     ((-1.5, 9.5, 1.9), (24.0, 7.5, 1.7), (48.0, 5.0, 1.5), (-62.0, 9.0, 1.9), (-38.0, 6.5, 1.5), (-20.5, 3.0, 1.0))),
    (((-70, -17.0), (-50, -13.4), (-30, -15.6), (-10, -19.4), (12, -16.2), (35, -12.4), (58, -16.8)),
     ((-28.0, 9.5, 1.3), (47.0, 7.0, 1.2))),
    (((-72, -29.0), (-48, -26.0), (-25, -29.6), (0, -26.6), (25, -29.2), (52, -25.6)),
     ((-58.0, 7.0, 1.1), (21.0, 6.5, 1.1))),
    (((-66, 27.0), (-44, 21.6), (-22, 26.0), (0, 30.4), (24, 25.0), (47, 21.0), (64, 25.0)),
     ((9.0, 10.5, 1.5), (-53.0, 6.0, 1.2))),
)  # fmt: skip
#: Tongues of pebbles: x and y of the middle, half the length, half the width, and how far they are turned in degrees.
TONGUES = ((-9.5, -5.6, 4.6, 1.1, 7), (4.5, -9.5, 3.4, 0.8, -6), (22, -5.0, 3.8, 0.9, 4), (13, 9.2, 3.0, 0.8, -9),
           (-10, -30.0, 3.4, 1.5, -12), (-27, -9.0, 5.0, 1.2, 10), (1.0, 2.2, 1.6, 0.45, 12))  # fmt: skip
#: The colors of the pebbles, and how large a share of them has each.
STONES = (((0.23, 0.205, 0.175), 0.32), ((0.34, 0.255, 0.165), 0.27), ((0.175, 0.125, 0.085), 0.17),
          ((0.235, 0.115, 0.075), 0.12), ((0.085, 0.078, 0.070), 0.07), ((0.47, 0.42, 0.35), 0.05))  # fmt: skip
#: Driftwood: x, y, its length, and how far it is turned in radians. Then where the bones lie.
DRIFTWOOD = ((-1.6, -9.6, 3.9, 0.30), (-7.6, -30.6, 5.0, -0.4), (-24.5, -17.5, 4.4, 2.6), (27.0, 41.6, 5.0, 0.6))
BONES = (-6.2, -20.4)


class Tree(NamedTuple):
    """How a sort of tree grows. Lengths are in meters, angles in radians."""

    high: float
    thick: float  #: The radius of the trunk.
    bare: float  #: How high the lowest limbs grow.
    limbs: int
    reach: float  #: How long the longest limbs are.
    rise: tuple  #: How steeply the limbs rise, from the lowest to the highest.
    shape: tuple  #: How long they are against the longest, from the lowest to the highest.
    crook: float = 0.05  #: How far the trunk sways, against its height.
    forks: int = 2  #: How often a limb forks.
    leafy: float = 1.0  #: The share of the twigs that bear leaves.
    sprays: str = "cords"  #: What grows at the ends of the twigs: cords() or fans().
    large: float = 1.0  #: How large these are.


#: The trees of the place: three conifers with open crowns, one that is narrow, a half dead one, a young one, two
#: ginkgos and a dead tree.
TREES = {
    "A": Tree(14.0, 0.29, 4.6, 13, 5.2, (0.05, 0.35, 0.95), (0.75, 1.0, 0.95, 0.60), 0.07),
    "B": Tree(15.5, 0.31, 3.4, 16, 4.8, (-0.10, 0.25, 0.90), (0.95, 1.0, 0.70, 0.35)),
    "C": Tree(12.0, 0.28, 4.4, 12, 6.0, (0.05, 0.25, 0.60), (0.60, 0.90, 1.05, 0.90), 0.10),
    "T": Tree(17.5, 0.25, 5.5, 26, 2.6, (-0.30, 0.0, 0.75), (0.75, 1.0, 0.85, 0.40), 0.03, 1),
    "H": Tree(12.5, 0.31, 3.6, 11, 4.4, (0.0, 0.35, 0.90), (0.80, 1.0, 0.80, 0.50), 0.09, 2, 0.45),
    "Y": Tree(6.0, 0.09, 0.45, 30, 2.0, (-0.10, 0.12, 0.65), (1.0, 0.74, 0.44, 0.12), 0.02, 1, large=0.65),
    "G": Tree(9.5, 0.21, 2.0, 12, 4.4, (0.55, 0.85, 1.25), (0.80, 1.0, 0.75, 0.45), sprays="fans"),
    "F": Tree(8.0, 0.17, 1.4, 10, 3.9, (0.70, 1.0, 1.30), (0.90, 1.0, 0.80, 0.50), sprays="fans"),
    "D": Tree(10.5, 0.27, 2.6, 9, 3.0, (0.10, 0.40, 0.90), (0.70, 1.0, 0.70, 0.40), 0.08, 2, 0.0),
}
#: The trees on the right bank that stand behind the animal in the pictures: the sort, x, y and size. Each camera sees
#: its head before the free sky.
FIRST = (("A", -7.4, -39.8, 1.10), ("Y", -24.6, -36.6, 0.85), ("C", -30.0, -41.4, 1.00), ("G", -31.2, -36.2, 1.00),
         ("B", -42.0, -41.6, 0.86), ("F", -46.8, -44.6, 1.00), ("T", -57.0, -45.8, 1.05), ("Y", -67.0, -42.6, 1.00),
         ("A", -70.2, -42.4, 0.95), ("H", -74.4, -40.4, 1.00), ("T", -28.5, -74.0, 1.10))  # fmt: skip
#: Groups of others: on the right bank (0) or the left one (1), x of the first, how far behind the edge, and the sorts.
GROVES = ((0, -110, 8, "ATB"), (0, -86, 4, "BG"), (0, -1, 4, "YB"), (0, 14, 6, "D"), (0, 22, 24, "AF"),
          (0, 25, 4, "AGY"), (0, 40, 5, "T"), (0, 45, 27, "C"), (0, 51, 4, "CFY"), (1, -105, 6, "ABT"),
          (1, -74, 4, "GAY"), (1, -62, 22, "C"), (1, -54, 4, "H"), (1, -43, 4, "BC"), (1, -24, 6, "T"),
          (1, -12, 4, "FYA"), (1, -8, 24, "GB"), (1, 8, 4, "CGYB"), (1, 23, 7, "D"), (1, 43, 4, "BF"),
          (1, 50, 21, "T"), (1, 61, 5, "AY"))  # fmt: skip


def _again(table):
    """A line through the places of a table that goes on smoothly where the land repeats."""
    table = np.array(table, float)
    x, values = np.r_[table[:, 0], table[0, 0] + AGAIN], np.vstack([table[:, 1:], table[:1, 1:]])
    return CubicSpline(x, values, bc_type="periodic")


def _from(x, middle):
    """How far x lies from a place or from where the land repeats it, whichever is nearer."""
    return (x - middle + AGAIN / 2) % AGAIN - AGAIN / 2


def bend(x):
    """How far the river has turned to the left: more than 45 m away it winds, so that its bank closes the view."""
    return 0.0045 * np.maximum(np.abs(x) - 45, 0) ** 2


@cache
def _bites(seed, count=12):
    """Where the arcs that the river has bitten into its bank end, and how deep they are against their length."""
    rng = np.random.default_rng(seed)
    wide = rng.uniform(7, 19, count)
    return np.r_[0, np.cumsum(wide / wide.sum() * AGAIN)], rng.uniform(0.07, 0.15, count)


def bank(x, side):
    """How far away the edge of the plain is at the right (0) or the left (1), how high the plain, and over how many
    meters the land rises."""
    far, high = _again((RIGHT, LEFT)[side])(x).T
    ends, deep = _bites(23 + side)
    k = np.searchsorted(ends, x % AGAIN, "right") - 1
    t = (x % AGAIN - ends[k]) / (ends[k + 1] - ends[k])
    bitten = 2.8 * t * (1 - t) * (ends[k + 1] - ends[k]) * deep[k]  # Between two arcs there is a sharp point.
    slumped = sum(step(-np.abs(_from(x, a)) / half, -1.0, -0.35) for a, half in SLUMPS[side])
    torn = 1.1 * flat(x, 0 * x, 2.6, 3, 31 + side) + 0.12 * flat(x, 0 * x, 0.8, 2, 33 + side)
    return far + bitten + torn + 1.6 * slumped, high, 0.85 + 4.6 * slumped


def _gully(x, y):
    """How far the sides of the gully are, below 0 in it, and how far up it a place lies, from 0 to 1."""
    way = CubicSpline(np.linspace(0, 1, len(GULLY)), np.array(GULLY))(np.linspace(0, 1, 60))
    path = np.column_stack([way, np.zeros(60)])
    at, off = along(np.column_stack([x, y, np.zeros(len(x))]), path)
    up = at / np.linalg.norm(np.diff(path, axis=0), axis=1).sum()
    half = 0.5 + 2.1 * (1 - up) ** 0.8  # It is widest at its mouth.
    return off - half * (1 + 0.28 * flat(x, y, 1.5, 2, 45)), up


def edge(x, y):
    """How far the edge of the plain is: above 0 on the plain, below 0 on the bed of the river and in the gully."""
    y = y - bend(x)
    return np.minimum(np.where(y < 0, -y - bank(x, 0)[0], y - bank(x, 1)[0]), _gully(x, y)[0])


def waters(x, y):
    """How far the nearest pool is, below 0 in it, and how far the middle of the nearest old channel."""
    y = y - bend(x)
    pool, channel = np.full(len(x), np.inf), np.full(len(x), np.inf)
    for k, (middles, pools) in enumerate(CHANNELS):
        line = _again(middles)
        off = (y - line(x)[:, 0] - 0.5 * flat(x, 0 * x, 6.5, 2, 71 + k)) / np.hypot(1, line(x, 1)[:, 0])
        channel = np.minimum(channel, np.abs(off))
        for middle, long, wide in pools:
            by = _from(x, middle)
            r = np.hypot(by / long, off / wide) + 1e-6
            pool = np.minimum(pool, (r - 1) * r / np.hypot(by / long**2, off / wide**2))
    return pool + 0.55 * flat(x, y, 2.6, 3, 11), channel


def muddy(x, y):
    """How much mud covers the sand, from 0 to 1: up to 7 m round the pools, and a little in the old channels."""
    pool, channel = waters(x, y)
    shore = 1 - pool / (7.0 + 2.6 * flat(x, y, 7, 2, 13))
    return np.maximum(shore, 0.50 * (1 - channel / 2.4) + 0.25 * flat(x, y, 5, 2, 14)).clip(0, 1)


def _bed(x, y):
    """The bed of the river: low bars, old channels between them, and the pools. Where the animal walks it is level."""
    pool, channel = waters(x, y)
    bars = 0.11 * flat(x / 3.4, y, 5.5, 2, 1) + 0.035 * flat(x / 2.4, y, 2.0, 2, 2)
    bars = np.where(bars < 0, 0.075 * np.tanh(bars / 0.075), bars) + 0.035
    bars = bars - 0.055 * np.exp(-((channel / 1.5) ** 2))  # Even here the bed lies just above the water.
    shore = WATER + np.where(pool < 0, 0.115 * np.tanh(pool / 0.9), 0.125 * np.tanh(pool / 3.0))
    low = -0.015 * np.logaddexp(-bars / 0.015, -shore / 0.015)  # The lower one, with a round edge between them.
    way = 1 - step(np.abs(y), 1.5, 3.2)
    return low + way * (GROUND - low)


def land(x, y):
    """The land without prints."""
    low, beyond, off = _bed(x, y), edge(x, y), y - bend(x)
    (_, high_r, wide_r), (_, high_l, wide_l) = bank(x, 0), bank(x, 1)
    high, wide = np.where(off < 0, high_r, high_l), np.where(off < 0, wide_r, wide_l)
    foot = step(-wide, -2.5, -0.9) * step(beyond, -2.8, -0.6)  # Crumbled soil lies at the foot of the steep sides.
    heaps = 0.16 * flat(x, y, 0.9, 2, 41).clip(-0.5, 1) + 0.12 * flat(x / 2, y, 3, 1, 42).clip(-0.5, 1)
    low = low + foot * (0.14 + heaps)
    plain = high + 0.10 * flat(x, y, 10, 2, 43) + 0.04 * flat(x, y, 2.5, 2, 44) + 0.40 * step(np.abs(off), 46, 74)
    # What the gully has washed out lies before its mouth. Its bottom rises to the plain.
    away, up = _gully(x, off)
    low = low + 0.14 * step(-np.hypot(x - GULLY[0][0], off - GULLY[0][1]), -6.0, -1.0) * step(-beyond, 0.2, 1.5)
    low = low + (plain - low) * up**1.3 * step(-away, -1.0, 0.0)
    # The steep side is a pile of crumbs, a face, a ledge and the edge that roots hold together.
    torn = beyond + step(-np.abs(beyond), -2.0, -0.5) * 0.75 * flat(x, y, 1.3, 3, 46)
    rise = np.interp(torn / wide, (-0.80, -0.50, -0.38, -0.20, -0.06, 0.20), (0, 0.20, 0.58, 0.68, 0.96, 1))
    return low + (plain - low) * rise


def _soles():
    """What presses the ground at rest: two circles of x, y and radius along each pad, and two under each claw."""
    rows = []  # In millimeters, as in adult.json. Each pad presses 2 mm less than it is wide.
    for x, y, long, wide, turn, *_ in SPEC["foot"]["pads"]["rows"]:
        a, r = np.deg2rad(turn), min(long, wide) - 2
        reach = max(long, wide) - r
        rows += [(x + s * reach * np.cos(a), y + s * reach * np.sin(a), r) for s in (-1, 1)]
    for toe in ("II", "III", "IV"):
        joint, tip = np.array(SPEC["toes"][toe]["joints"][-2:])[:, :2]
        way = (tip - joint) / np.linalg.norm(tip - joint)
        rows += [(*(tip - back * way), r) for back, r in ((18, 11), (4, 7))]
    left = np.array(rows) / 1000
    return {"left_toe_3": left, "right_toe_3": left * (1, -1, 1)}


#: The prints of the animal, and how far a foot steps. The last number is their size: 1 stands for feet 55 cm long.
SOLES, STRIDE = _soles(), SPEC["movement"]["walk"]["stride"]
PRINTS = mud.Prints(SOLES, STRIDE, -0.002, DAMP, 0.8)


def height(x, y):
    """The ground everywhere, with the prints of the animal at rest and of the steps that brought it there."""
    pressed, clear, _ = PRINTS(x, y)
    return clear * land(x, y) + pressed


def walked(places, steps):
    """The ground before the walk steps on it, for tracks.tread(): level, with the older prints of the way there."""
    first = {made.foot: made.shift for made in reversed(steps)}  # Where each foot stands before the walk begins.
    older = [(SOLES[foot] + (a - k * STRIDE, b, 0), k) for foot, (a, b) in first.items() for k in range(1, 5)]
    x, y, _ = places.T
    pressed, clear, _ = PRINTS(x, y, older)
    return np.column_stack([x, y, clear * land(x, y) + pressed])


def net(wanted, low, high, fine, levels):
    """A net of squares over the ground: the places x and y, the faces, and the middle of each. Squares get smaller
    where wanted(x, y) asks for points that lie closer together, from fine times 2**levels down to fine. One beside
    smaller ones has their corners on its own edges, so there is no gap. low and high are the corners of the whole."""
    size, done = 2**levels, []
    i, j = (np.arange(round((b - a) / fine / size)) * size for a, b in zip(low, high))
    cells = np.stack(np.meshgrid(i, j, indexing="ij"), -1).reshape(-1, 2)  # Counted in squares of the finest kind.
    while size:
        half = size // 2
        split = (wanted(*((cells + size / 2) * fine + low).T) < 0.75 * size * fine) & (size > 1)
        done.append((size, cells[~split]))
        cells, size = (cells[split][:, None] + [(0, 0), (half, 0), (0, half), (half, half)]).reshape(-1, 2), half
    code = np.array((2**24, 1))  # One number for each place.
    corners = np.array([(0, 0), (1, 0), (1, 1), (0, 1)])
    known = np.unique(np.concatenate([((c[:, None] + corners * size) @ code).ravel() for size, c in done]))
    faces, middles = [], []
    for size, c in done:
        t = np.arange(size)[:, None]  # Whatever corner lies on its edge belongs to the face.
        border = np.vstack([a * size + t * (b - a) for a, b in zip(corners, np.roll(corners, -1, 0))])
        here = (c[:, None] + border) @ code
        at = np.searchsorted(known, here).clip(max=len(known) - 1)
        faces += [row[on].tolist() for row, on in zip(at, known[at] == here)]
        middles.append((c + size / 2) * fine + low)
    return np.column_stack([known >> 24, known & (2**24 - 1)]) * fine + low, faces, np.vstack(middles)


class Look:
    """Puts the nodes of a material together. Each method adds a node and returns its output."""

    def __init__(self, material):
        self.tree, self.math, self.link = material.node_tree, studio.math(material), material.node_tree.links.new
        self.out = self.tree.nodes["Material Output"]

    def node(self, kind, inputs=None, **settings):
        """All outputs of a new node. inputs holds outputs of other nodes or values by name or number."""
        made = self.tree.nodes.new(f"ShaderNode{kind}")
        for name, value in settings.items():
            setattr(made, name, value)
        for name, value in (inputs or {}).items():
            if isinstance(value, bpy.types.NodeSocket):
                self.link(value, made.inputs[name])
            else:
                made.inputs[name].default_value = value
        return made.outputs

    def attribute(self, name):
        """What the points of the mesh know."""
        return self.node("Attribute", attribute_name=name)["Fac"]

    def vector(self, operation, *values):
        return self.node("VectorMath", dict(enumerate(values)), operation=operation)[0]

    def scaled(self, value, by):
        return self.node("VectorMath", {0: value, "Scale": by}, operation="SCALE")[0]

    def smooth(self, x, low, high, start=0.0, end=1.0):
        """From start to end while x goes from low to high."""
        names = ("Value", "From Min", "From Max", "To Min", "To Max")
        return self.node("MapRange", dict(zip(names, (x, low, high, start, end))), interpolation_type="SMOOTHSTEP")[0]

    def noise(self, where, size, detail=2.0, output="Fac"):
        """Noise about 0.5, in patches of this size in meters. The output Color has three such values."""
        return self.node("TexNoise", {"Vector": where, "Scale": 1 / size, "Detail": detail})[output]

    def mix(self, a, b, t):
        """From color a to color b as t goes from 0 to 1."""
        a, b = ((*c, 1) if isinstance(c, tuple) else c for c in (a, b))
        return self.node("Mix", {0: t, 6: a, 7: b}, data_type="RGBA")[2]

    def steps(self, x, colors):
        """One of the colors for x from 0 to 1. colors holds each with its share."""
        made = self.node("ValToRGB", {0: x})[0]
        ramp, share = made.node.color_ramp, 0.0
        ramp.interpolation = "CONSTANT"
        for k, (color, more) in enumerate(colors):
            spot = ramp.elements[k] if k < 2 else ramp.elements.new(share)
            spot.position, spot.color, share = share, (*color, 1), share + more
        return made

    def tile(self, tile, where):
        """What a tile() of the ground holds at a place."""
        image, width, spans = tile
        colors = self.node("TexImage", {0: self.scaled(where, 1 / width)}, image=image)[0]
        colors = self.node("SeparateColor", {0: colors})
        return [self.math("MULTIPLY_ADD", color, high - low, low) for color, (low, high) in zip(colors, spans)]


def _rough(rng, count, size):
    """Smooth random values, about -2 to 2, over a square of count times count points whose edges fit together. size is
    that of their features against the square."""
    values = gaussian_filter(rng.normal(size=(count, count)), 0.35 * size * count, mode="wrap")
    return values / values.std()


def ripples(rng, count, width, apart, turn):
    """A square of sand that flowing water has rippled, as height from 0 to 1 at count times count places. Its edges fit
    together. width and apart, from crest to crest, are in meters. The water flows toward turn, in degrees: the sand
    rises slowly that way and falls steeply behind each crest. The crests wind and fork."""
    a, f = np.deg2rad(turn), np.fft.fftfreq(count, width / count) * apart
    ahead, aside = np.cos(a) * f[:, None] + np.sin(a) * f, np.cos(a) * f - np.sin(a) * f[:, None]
    band = np.exp(-(((ahead - 1) / 0.12) ** 2) - (aside / 0.24) ** 2)  # Wider bands make more forks.
    waves = np.fft.ifft2(band * np.exp(2j * np.pi * rng.random((count, count))))
    phase, strong, crest = np.angle(waves) / (2 * np.pi) % 1, np.abs(waves), 0.74
    profile = np.minimum(phase / crest, (1 - phase) / (1 - crest)) ** 1.3
    return profile * np.minimum(1.6 * strong / np.median(strong), 1)  # Where crests fork they are low.


def plates(rng, count, width, size):
    """A square of mud that has cracked into plates as it dried: for count times count places the height of the plate in
    meters, how far the next crack is, below 0 in it, and a number from 0 to 1 that each plate has for itself. Its edges
    fit together. width is that of the square and size that of a plate, in meters. The first cracks were the widest.
    Later ones cut what lay between them into plates. These lean a little, and their edges curl up."""

    def spots(apart):
        n = round(width / apart)
        i = np.stack(np.meshgrid(np.arange(n), np.arange(n), indexing="ij"), -1).reshape(-1, 2)
        return (i + 0.5 + rng.uniform(-0.45, 0.45, i.shape)) * width / n

    def over(way):
        return (way + width / 2) % width - width / 2

    i = np.arange(count)
    where = (np.stack(np.meshgrid(i, i, indexing="ij"), -1).reshape(-1, 2) + 0.5) * width / count
    for wide, reach in ((1.5, 0.10), (0.25, 0.011)):  # No crack is straight.
        shift = np.stack([_rough(rng, count, wide * size / width) for _ in "xy"], -1)
        where = where + reach * size * shift.reshape(-1, 2)
    where, own = where % width, spots(size)
    piece = cKDTree(spots(3.4 * size), boxsize=width).query(own)[1]  # What lay between the first cracks.
    away, near = cKDTree(own, boxsize=width).query(where, k=5)
    mine, others = near[:, 0], near[:, 1:]
    apart = np.linalg.norm(over(own[others] - own[mine][:, None]), axis=2)
    inside = (away[:, 1:] ** 2 - away[:, :1] ** 2) / (2 * apart)
    chance, first = rng.random(len(own)), piece[others] != piece[mine][:, None]
    half = (0.032 + 0.045 * first) * (0.55 + 0.9 * ((chance[others] + chance[mine][:, None]) % 1)) * size
    inside = (inside - half).min(1)
    lean, curl = rng.normal(0, 0.022, (len(own), 2)), rng.uniform(0.02, 0.09, len(own)) * size
    top = (over(where - own[mine]) * lean[mine]).sum(1) + curl[mine] * np.exp(-inside.clip(0) / (0.13 * size))
    return [values.reshape(count, count) for values in (top, inside, rng.random(len(own))[mine])]


def pebbles(rng, count, width, many):
    """A square with so many round stones on it: for count times count places their height in meters, and two numbers
    from 0 to 1 that each stone has for itself. Its edges fit together. width is that of the square in meters."""
    high, tone, chance = np.zeros((3, count, count))
    half = 0.5 * (0.009 + 0.036 * rng.random(many) ** 3.2)  # From 9 to 45 mm wide. Most are small.
    long, thick = half * rng.uniform(1, 1.55, many), half * rng.uniform(0.5, 0.95, many)
    turn, middle = rng.uniform(0, 2 * np.pi, many), rng.integers(0, count, (many, 2))
    for k in range(many):
        reach = int(long[k] / width * count) + 2
        i = np.arange(-reach, reach + 1)
        u, v, c, s = i[:, None] * width / count, i * width / count, np.cos(turn[k]), np.sin(turn[k])
        q = ((c * u + s * v) / long[k]) ** 2 + ((c * v - s * u) / half[k]) ** 2
        stone, at = thick[k] * np.sqrt((1 - q).clip(0)), np.ix_(*((i + m) % count for m in middle[k]))
        over = stone > high[at]
        for values, new in ((high, stone), (tone, rng.random()), (chance, rng.random())):
            values[at] = np.where(over, new, values[at])
    return high, tone, chance


def tile(name, width, squares):
    """A square of values that repeats over the ground, or up to three such squares, as one image in the .blend, for
    Look.tile(). width is that of the squares in meters."""
    count = np.shape(squares)[-1]
    squares = np.reshape(squares, (-1, count, count))
    spans = [(float(values.min()), float(values.max())) for values in squares]
    image = bpy.data.images.new(name, count, count)
    image.colorspace_settings.name = "Non-Color"
    pixels = np.ones((count, count, 4), np.float32)
    for k, (values, (low, high)) in enumerate(zip(squares, spans)):
        pixels[..., k] = ((values - low) / (high - low)).T
    image.pixels.foreach_set(pixels.ravel())
    image.pack()
    return image, width, spans


def _bed_look(look, place, tiles, near):
    """Rippled sand, mud that the sun has cracked, and pebbles: color, roughness and gloss. The relief too, if near.

    Each of the three has a height over the mesh, in meters, and the highest one shows.
    """
    math, smooth, where = look.math, look.smooth, look.vector("MULTIPLY", place, (1, 1, 0))
    cover, stony, moist, wet = (look.attribute(name) for name in ("mud", "stony", "moist", "wet"))
    pressed = smooth(math("SUBTRACT", wet, moist), 0.10, 0.35)  # What is wetter than the ground round it is a print.
    shift = look.vector("SUBTRACT", look.noise(where, 1.6, 2.0, "Color"), (0.5, 0.5, 0.5))
    uneven = look.node("SeparateXYZ", {0: shift})[2]
    moved = look.vector("MULTIPLY_ADD", shift, (0.35, 0.35, 0), where)  # So nobody sees that the squares repeat.
    top, inside, own = look.tile(tiles["plates"], moved)
    stone, kind, chance = look.tile(tiles["pebbles"], moved)

    # Each plate dries as a whole, some sooner than others. Cracks close where the mud is wet, and under a foot.
    sooner = math("MULTIPLY", math("SUBTRACT", own, 0.5), smooth(wet, 0.05, 0.3, 0.0, 0.26))
    wet = math("ADD", sooner, math("MULTIPLY_ADD", uneven, 0.5, wet))
    dry = smooth(wet, 0.55, 0.95, 1.0, 0.0)
    closed = math("MULTIPLY_ADD", pressed, 0.050, math("MULTIPLY_ADD", dry, -0.013, 0.013))
    solid = smooth(math("ADD", inside, closed), -0.0060, 0.0030)
    crust = math("MULTIPLY", math("MULTIPLY", top, dry), solid)
    crust = math("ADD", crust, math("MULTIPLY_ADD", solid, 0.034, -0.034))  # The cracks are so deep.
    # Where there is less mud, sand has buried it, until only the edges of the plates look out. Where there is much, no
    # sand lies on it.
    patchy = math("MULTIPLY_ADD", uneven, 0.5, cover)
    crust = math("ADD", crust, smooth(patchy, 0.12, 0.60, -0.045, 0.0))
    sand = smooth(cover, 0.30, 0.75, 0.0, -0.040)
    stone = math("MULTIPLY", stone, math("LESS_THAN", chance, stony))
    if near:
        waves = smooth(patchy, 0.25, 0.70, 0.013, 0.002)  # How high the ripples are. On mud only a little sand lies.
        rippled = math("MULTIPLY_ADD", look.tile(tiles["ripples"], moved)[0], waves, sand)
        high = math("MAXIMUM", math("MAXIMUM", crust, rippled), math("SUBTRACT", stone, 0.002))
        high = math("ADD", high, math("MULTIPLY_ADD", look.noise(where, 0.04, 3.0), 0.004, -0.002))
        high = math("MULTIPLY", math("MULTIPLY", high, math("SUBTRACT", 1.0, pressed)), look.attribute("inner"))
        raised = look.node("Displacement", {"Height": high, "Midlevel": 0.0, "Scale": 1.0})[0]
        look.link(raised, look.out.inputs["Displacement"])

    # Paler and darker sand lies in long streaks, as the water has left it.
    streaks = look.noise(look.vector("MULTIPLY", where, (0.16, 1, 1)), 0.9, 4.0)
    streaks = math("MULTIPLY_ADD", look.noise(where, 0.02, 2.0), 0.35, math("MULTIPLY", streaks, 0.7))
    color = look.mix((0.330, 0.245, 0.136), (0.620, 0.485, 0.288), smooth(streaks, 0.35, 0.75))
    color = look.mix(color, (0.175, 0.128, 0.074), math("MULTIPLY", wet, 0.8))
    dried = math("MULTIPLY_ADD", own, 0.6, math("MULTIPLY_ADD", uneven, 0.4, 0.2))
    dried = look.mix((0.190, 0.142, 0.088), (0.415, 0.325, 0.205), dried)
    dried = look.mix(dried, (0.074, 0.055, 0.031), smooth(wet, 0.10, 0.70))
    dried = look.mix((0.030, 0.022, 0.015), dried, math("MULTIPLY_ADD", solid, 0.8, 0.2))  # Cracks are dark.
    shows = smooth(math("SUBTRACT", crust, sand), 0.001, 0.007)
    color = look.mix(color, dried, shows)
    color = look.mix(color, look.steps(kind, STONES), math("GREATER_THAN", stone, 0.003))
    shiny = math("MULTIPLY", smooth(wet, 0.60, 1.0), shows)
    return color, math("MULTIPLY_ADD", shiny, -0.50, 0.92), math("MULTIPLY_ADD", shiny, 0.28, 0.15)


def _soil_look(look, place):
    """The color of the soil: brown on the plain, red on the steep sides of the bank, where one sees what the river once
    left, layer by layer. Rain has washed it down in streaks."""
    layers = look.noise(look.vector("MULTIPLY", place, (0.03, 0.03, 1)), 0.30, 3.0)
    streaks = look.noise(look.vector("MULTIPLY", place, (1, 1, 0.35)), 0.20, 4.0)
    tone = look.math("MULTIPLY_ADD", streaks, 0.20, look.math("MULTIPLY", look.noise(place, 0.9, 3.0), 0.20))
    tone = look.math("MULTIPLY_ADD", layers, 0.60, tone)
    steep = look.mix((0.135, 0.077, 0.043), (0.370, 0.240, 0.138), look.smooth(tone, 0.38, 0.62))
    plain = look.mix((0.170, 0.115, 0.066), (0.430, 0.325, 0.200), look.smooth(look.noise(place, 1.3, 5.0), 0.35, 0.65))
    return look.mix(plain, steep, look.smooth(look.attribute("earth"), 0.5, 1.0))


def airy(material):
    """Fade a surface into the air with distance. Without the first line Blender would take the bright air for a lamp as
    large as the land. Then a picture has twice the grain and takes three times as long."""
    material.cycles.emission_sampling = "NONE"
    return studio.hazy(material, *AIR)


def bed_material(tiles, near):
    """What the bed of the river and its banks are made of. The mesh says where there is mud, pebbles and soil, see
    _of_bed(). near adds the relief, as fine as the picture shows it. Farther away only its colors are left."""
    material = bpy.data.materials.new("river bed, near" if near else "river bed, far")
    look = Look(material)
    shader, place = look.tree.nodes["Principled BSDF"], look.node("TexCoord")["Object"]
    for value, name in zip(_bed_look(look, place, tiles, near), ("Base Color", "Roughness", "Specular IOR Level")):
        look.link(value, shader.inputs[name])
    shown = shader.outputs[0]
    if near:
        material.displacement_method = "DISPLACEMENT"
    else:
        clods = look.noise(look.vector("MULTIPLY", place, (1, 1, 0.5)), 0.30, 6.0)
        clods = look.node("Bump", {"Height": clods, "Distance": 0.16})[0]
        soil = look.node("BsdfDiffuse", {"Color": _soil_look(look, place), "Normal": clods})[0]
        shown = look.node("MixShader", {0: look.smooth(look.attribute("earth"), 0.0, 0.4), 1: shown, 2: soil})[0]
    look.link(shown, look.out.inputs["Surface"])
    return airy(material)


def water_material():
    """Water full of mud that mirrors the sky. At the shore one sees the bottom."""
    material = bpy.data.materials.new("water")
    look = Look(material)
    look.tree.nodes.remove(look.tree.nodes["Principled BSDF"])
    waves = look.noise(look.node("TexCoord")["Object"], 0.25)
    waves = look.node("Bump", {"Height": waves, "Distance": 0.0006})[0]
    clear = look.math("EXPONENT", look.math("MULTIPLY", look.attribute("depth"), -22.0))  # A third is left in 5 cm.
    murk = look.node("BsdfDiffuse", {"Color": (0.072, 0.072, 0.050, 1)})[0]
    below = look.node("MixShader", {0: clear, 1: murk, 2: look.node("BsdfTransparent")[0]})[0]
    mirror = look.node("BsdfAnisotropic", {"Roughness": 0.03, "Normal": waves})[0]
    mirrors = look.node("Fresnel", {"IOR": 1.333, "Normal": waves})[0]
    look.link(look.node("MixShader", {0: mirrors, 1: below, 2: mirror})[0], look.out.inputs["Surface"])
    return airy(material)


def _wanted(x, y):
    """How far apart the points of the ground have to be, in meters: closest where the animal steps, and closer than
    elsewhere at the banks and at the shores."""
    way = np.hypot(np.maximum(np.abs(x - 2.5) - 6.5, 0), np.maximum(np.abs(y) - 0.45, 0))
    size = np.maximum(0.0175, 0.022 + 0.030 * way)
    # The bank behind the animal is finer than what lies beside the pictures or behind the cameras.
    aside = 0.014 * np.maximum(np.abs(x + 25) - 35, 0) + 0.10 * (y > 0)
    size = np.minimum(size, 0.09 + aside + 0.15 * np.abs(edge(x, y)))
    return np.minimum(size, 0.07 + 0.09 * np.abs(waters(x, y)[0]) + 0.02 * way)


def _near(x, y):
    """How far inside the part of the ground with real relief a place lies: the bed of the river without its banks, as
    far away as the cameras still see ripples and cracks."""
    return np.minimum.reduce([24 - np.abs(x + 2), 17 - np.abs(y + 7), -1.5 - edge(x, y)])


def _of_bed(x, y):
    """What the material of the bed has to know: how much mud, pebbles and soil lies there, how wet it is without prints
    and with them, and where the relief ends, so that there is no gap to the part without it."""
    (pool, _), beyond, stony = waters(x, y), edge(x, y), np.zeros(len(x))
    for a, b, long, wide, turn in TONGUES:
        c, s = np.cos(np.deg2rad(turn)), np.sin(np.deg2rad(turn))
        r = np.hypot((c * (x - a) + s * (y - b)) / long, (c * (y - b) - s * (x - a)) / wide)
        stony = np.maximum(stony, 1 - step(r + 0.5 * flat(x, y, 1.2, 2, 51), 0.55, 1.15))
    moist = 1 - step(pool + 0.9 * flat(x, y, 1.7, 3, 12), 0.1, 2.9)
    return {
        "mud": muddy(x, y),
        "stony": stony * step(pool, 0.3, 1.0),
        "earth": step(beyond, -1.3, -0.3) * (1 - 0.6 * step(beyond, 0.1, 0.5)),
        "moist": moist,
        "wet": np.maximum(moist, DAMP * PRINTS(x, y)[2]),
        "inner": step(np.abs(_near(x, y)), 0.0, 0.5),
    }


def _part(name, places, faces, material, **values):
    """The part of a mesh with these faces as an object, and what its points know."""
    used, at = np.unique(np.concatenate(faces), return_inverse=True)
    faces = np.split(at, np.cumsum([len(f) for f in faces])[:-1])
    made = studio.put(studio.shape(name, places[used], faces, material), (0, 0, 0))
    for key, value in values.items():
        made.data.attributes.new(key, "FLOAT", "POINT").data.foreach_set("value", value[used].astype(np.float32))
    return made


def ground(seed=5, full=1.0):
    """The bed of the river and its banks with all that lies and grows there. full makes plants fewer for a trial."""
    reach = 179.2  # How far the land goes on to each side. It holds the largest squares 80 times.
    places, faces, middles = net(_wanted, (-reach, -reach), (reach, reach), 0.0175, 8)
    x, y = places.T
    places, known = np.column_stack([places, height(x, y)]), _of_bed(x, y)
    rng, tiles = np.random.default_rng(3), {}
    for make, width, *rest in ((plates, 5.12, 0.135), (pebbles, 2.3, 9000), (ripples, 5.12, 1 / 14, 206)):
        tiles[make.__name__] = tile(make.__name__, width, make(rng, 1024, width, *rest))
    # Near the cameras the relief is real. Its points lie 2.5 pixels apart. Under deep water nobody sees it.
    near = (_near(*middles.T) > 0) & (waters(*middles.T)[0] > -0.4)
    near_look, far_look = (bed_material(tiles, k) for k in (True, False))
    bed = _part("ground", places, [f for f, on in zip(faces, near) if on], near_look, **known)
    _part("land", places, [f for f, on in zip(faces, near) if not on], far_look, **known)
    relief = bed.modifiers.new("relief", "SUBSURF")
    relief.subdivision_type, relief.levels, relief.render_levels = "SIMPLE", 0, 0
    relief.use_adaptive_subdivision, relief.adaptive_pixel_size, relief.use_pin_to_last = True, 2.5, True
    # Else more of its points would lie beside the picture than in it.
    bpy.context.scene.cycles.offscreen_dicing_scale = 20
    corners = np.array([(-1, -1), (1, -1), (1, 1), (-1, 1)])
    ring = np.column_stack([np.vstack([reach * corners, 1200 * corners]), np.full(8, PLAIN)])
    _part("plain", ring, [(k, k + 4, (k + 1) % 4 + 4, (k + 1) % 4) for k in range(4)], far_look, earth=np.full(8, 0.4))
    depth = WATER - places[:, 2]
    level = np.column_stack([x, y, np.full(len(x), WATER)])
    _part("water", level, [f for f in faces if depth[f].max() > 0], water_material(), depth=depth.clip(0))
    rng = np.random.default_rng(seed)
    _grow(rng, full)
    _strewn(rng, full)
    return bed


#: A piece of a shoot like a cord, covered with scales, and a leaf of a ginkgo with a cleft in its middle, as
#: plants.leaves() takes them: along, across and up.
CORD = np.array([(0, 0, 0), (0.3, -0.5, -0.3), (0.3, 0.5, -0.3), (0.3, 0, 0.55), (1, 0, 0)])
CORD_FACES = ((0, 2, 1), (0, 1, 3), (0, 3, 2), (1, 2, 4), (3, 1, 4), (2, 3, 4))
FAN = np.array([(0.25, 0, 0), (0.72, -0.56, 0.08), (0.98, -0.24, 0.02), (0.80, 0, -0.04), (0.98, 0.24, 0.02),
                (0.72, 0.56, 0.08)])  # fmt: skip
FAN_FACES = ((0, 1, 2, 3), (0, 3, 4, 5))


def cords(rng):
    """The end of a branch of a conifer with leaves like scales, 1.1 long: cords that fork in one plane and hang a
    little."""
    places, ways, long, wide = [], [], [], []

    def shoot(start, turn, size, level):
        count = max(int(size / 0.05), 1)
        t = np.linspace(0, 1, count + 1)
        bends = turn + rng.normal(0, 0.16) * t
        line = np.column_stack([np.cos(bends), np.sin(bends), rng.normal(0, 0.12) - (0.45 if level == 0 else 0.20) * t])
        path = start + np.vstack([np.zeros(3), np.cumsum(line[1:] * size / count, axis=0)])
        places.extend(path[:-1])
        ways.extend(np.diff(path, axis=0))
        long.extend(np.full(count, 1.25 * size / count))  # Each piece reaches into the next one.
        wide.extend(0.016 + 0.010 * (1 - t[1:]))
        # Side shoots stand in turn on both sides and get shorter toward the tip. Those of the second kind do not fork.
        for k in range(1, count + 1) if level < 2 else ():
            if level == 1 or k % 2:
                side = (-1) ** (k if level else k // 2) * rng.uniform(0.40, 0.85)
                shorter = (0.50, 0.15)[level] * (1 - 0.55 * t[k]) * rng.uniform(0.7, 1.2)
                shoot(path[k], bends[k] + side, shorter, level + 1)

    shoot(np.zeros(3), 0.0, 1.1, 0)
    return plants.leaves(np.array(places), np.array(ways), np.array(long), np.array(wide), None, CORD, CORD_FACES)


def fans(rng):
    """A twig of a ginkgo, 1.3 long. Its leaves stand together on short spurs."""
    places, ways, parts = [], [], []
    for turn, start, size in ((0.0, 0.0, 1.3), (0.6, 0.35, 0.6), (-0.7, 0.55, 0.5)):
        t = np.linspace(0, 1, 7)[:, None]
        path = (start, 0, 0) + size * t * (np.cos(turn), np.sin(turn), 0.1) + rng.normal(0, 0.015, (7, 3))
        parts.append(plants.tube(path, np.linspace(0.009, 0.003, 7), 3))
        for at in rng.uniform(0.1, 1, int(22 * size)):
            spur, count = [np.interp(at, t[:, 0], axis) for axis in path.T], rng.integers(3, 6)
            places.append(spur + rng.normal(0, 0.012, (count, 3)))
            ways.append(rng.normal(0, 1, (count, 3)) * (1, 1, 0.6) - (0, 0, 0.25))
    places, ways = np.vstack(places), np.vstack(ways)
    size, turn = rng.uniform(0.07, 0.11, len(places)), rng.uniform(-1, 1, len(places))
    return plants.joined([*parts, plants.leaves(places, ways, size, size, turn, FAN, FAN_FACES)])


def tree(rng, sort):
    """The wood of a Tree, and where the ends of its branches grow: their places and ways."""
    z = np.concatenate([[-0.5, 0, 0.35, 0.9], np.linspace(1.8, sort.high, 9)])
    up = (z / sort.high).clip(0)
    sway = sort.crook * sort.high * up[:, None] * np.sin(rng.uniform(0, 6, 2) + up[:, None] * rng.uniform(2, 4, 2))
    trunk = np.column_stack([sway, z])
    radius = sort.thick * (1 - 0.88 * up + 0.6 * np.exp(-(z + 0.5) / 0.45))  # At the ground it is wider.
    parts, ends = [plants.tube(trunk, radius, 12)], []
    for k in range(sort.limbs):
        u = (k + rng.uniform(0, 0.7)) / sort.limbs
        high, turn = sort.bare + (0.94 * sort.high - sort.bare) * u, 2.4 * k + rng.normal(0, 0.3)
        rise = np.interp(u, np.linspace(0, 1, len(sort.rise)), sort.rise)
        long = sort.reach * np.interp(u, np.linspace(0, 1, len(sort.shape)), sort.shape) * rng.uniform(0.78, 1.12)
        way = np.array([np.cos(turn) * np.cos(rise), np.sin(turn) * np.cos(rise), np.sin(rise)])
        start, thick = [np.interp(high, z, axis) for axis in trunk.T], 0.10 * sort.thick + 0.012 * long
        first = long / (1 + 0.6 * sort.forks)  # A limb is so long before it forks.
        plants.branches(rng, start, way, first, thick, sort.forks, 0.45, ends, parts, 0.09)
    return plants.joined(parts), [end for end in ends if rng.random() < sort.leafy]


def sprigs(rng, ends, size):
    """Squares at the ends of branches, turned as they grow. Blender puts a copy of a spray on each of them."""
    places, ways = (np.array(k) for k in zip(*ends))
    ways = ways + rng.normal(0, 0.35, ways.shape) * (1, 1, 0.6) - (0, 0, 0.10)
    ways /= np.linalg.norm(ways, axis=1, keepdims=True)
    side = np.cross((0, 0, 1) + rng.normal(0, 0.25, ways.shape), ways)
    wide = size * rng.uniform(0.75, 1.2, len(ways))[:, None]
    side *= wide / np.linalg.norm(side, axis=1, keepdims=True)
    corners = [places + a * wide * ways + b * side for a, b in ((-0.5, -0.5), (0.5, -0.5), (0.5, 0.5), (-0.5, 0.5))]
    return np.stack(corners, 1).reshape(-1, 3), np.arange(4 * len(places)).reshape(-1, 4)


def _forest(rng, looks):
    """A collection for each sort of tree, which all trees of this sort share."""

    def add(name, mesh, letter):
        made = bpy.data.objects.new(name, mesh)
        out[letter].objects.link(made)
        return made

    sprays = {
        name: [studio.shape(name, *make(rng), looks[name], False) for _ in range(3)]
        for name, make in (("cords", cords), ("fans", fans))
    }
    out = {}
    for letter, sort in TREES.items():
        out[letter] = bpy.data.collections.new(f"tree {letter}")
        wood, ends = tree(rng, sort)
        add("wood", studio.shape("wood", *wood, looks["bark" if ends else "bleached"]), letter)
        rng.shuffle(ends)
        for k, spray in enumerate(sprays[sort.sprays] if ends else ()):
            squares = sprigs(rng, ends[k::3], sort.large)
            grow = add("sprigs", studio.shape("sprigs", *squares, looks["bark"]), letter)
            grow.instance_type, grow.use_instance_faces_scale, grow.show_instancer_for_render = "FACES", True, False
            add(spray.name, spray, letter).parent = grow
    return out


def _standing(rng):
    """Every tree on the banks: its sort, x, y and size."""
    out = [(letter, x, y + bend(np.array([x]))[0], size) for letter, x, y, size in FIRST]
    for side, x, beyond, letters in GROVES:
        for k, letter in enumerate(letters):
            x = x + rng.uniform(3, 5) * (k > 0)
            at = np.array([float(x)])
            away = bank(at, side)[0][0] + beyond + rng.uniform(-1.5, 3)
            out.append((letter, x, bend(at)[0] + (away if side else -away), rng.uniform(0.75, 1.1)))
    return out


def _color(name, dark, light, size=0.3, stretch=(1, 1, 1)):
    """Dull, in darker and lighter blotches of this size in meters. That is enough for what stands far from the cameras,
    and the light in the crowns of the trees takes less time than with the fine bumps of studio.noisy_material()."""
    material = bpy.data.materials.new(name)
    look = Look(material)
    look.tree.nodes.remove(look.tree.nodes["Principled BSDF"])
    blotches = look.noise(look.vector("MULTIPLY", look.node("TexCoord")["Object"], stretch), size, 3.0)
    dull = look.node("BsdfDiffuse", {"Color": look.mix(dark, light, look.smooth(blotches, 0.34, 0.66))})[0]
    look.link(dull, look.out.inputs["Surface"])
    return airy(material)


def _grow(rng, full):
    """The trees: those on the banks, and others far away of which only the tops look over the edge."""
    looks = {
        "bark": _color("bark", (0.036, 0.029, 0.023), (0.205, 0.168, 0.132), 0.25, (1, 1, 0.3)),
        "bleached": _color("old wood", (0.215, 0.172, 0.122), (0.600, 0.505, 0.370), 0.15, (1, 1, 0.3)),
        "cords": _color("scale leaves", (0.020, 0.028, 0.012), (0.145, 0.172, 0.084), 0.5),
        "fans": _color("yellow leaves", (0.105, 0.092, 0.020), (0.400, 0.345, 0.085)),
    }
    sorts = _forest(rng, looks)
    # Far away none stands behind the head of the animal, as camera_whole sees it.
    count = int(200 * full)
    away, turn = rng.uniform(280, 900, count), np.deg2rad(rng.uniform(-113, 236, count))
    x, y = away * np.cos(turn), away * np.sin(turn)
    wooded = np.flatnonzero(flat(x, y, 160, 2, 65) > 0)
    kinds, sizes = rng.integers(0, 5, len(wooded)), rng.uniform(0.6, 1.0, len(wooded))
    far = [("ABCTY"[k], x[i], y[i], size) for i, k, size in zip(wooded, kinds, sizes)]
    for letter, x, y, size in _standing(rng) + far:
        made = bpy.data.objects.new(f"tree {letter}", None)
        made.instance_type, made.instance_collection, made.empty_display_size = "COLLECTION", sorts[letter], 0.5
        made.location = x, y, land(np.array([float(x)]), np.array([float(y)]))[0] if np.hypot(x, y) < 200 else PLAIN
        made.rotation_euler, made.scale = (0, 0, rng.uniform(0, 6.3)), (size,) * 3
        studio.stage().objects.link(made)


def _bones():
    """Bones of a large animal that died here long ago: a thigh 1.6 long, and ribs that stand out of the sand."""
    t = np.linspace(0, 1, 15)
    thick = np.interp(t, (0, 0.05, 0.16, 0.35, 0.65, 0.84, 0.95, 1), (0.05, 0.17, 0.17, 0.10, 0.095, 0.15, 0.17, 0.06))
    v, f = plants.tube(np.column_stack([1.6 * t - 0.8, 0.05 * np.sin(2.5 * t), 0 * t]), thick, 14)
    parts = [(v * (1, 1, 0.62) + (0, 0, 0.04), f)]
    for k, high in enumerate((0.55, 0.78, 0.85, 0.50, 0.66)):
        rises = np.linspace(-0.15, 1, 8)
        rib = np.column_stack([1.35 + 0.34 * k + 0.16 * rises, 0.5 + 0.45 * rises**2, high * rises])
        parts.append(plants.tube(rib, np.linspace(0.040, 0.018, 8), 6))
    return plants.joined(parts)


def _strewn(rng, full):
    """What lies on the sand, and what grows at the water and under the banks."""
    strew, several = partial(plants.strew, rng, height), partial(plants.several, rng)
    bleached = (0.150, 0.118, 0.086), (0.440, 0.360, 0.262), 0.10, 0.9, 0.004, (0.15, 1, 1)
    bleached = airy(studio.noisy_material("driftwood", *bleached))
    bone = studio.noisy_material("bone", (0.230, 0.185, 0.135), (0.560, 0.500, 0.400), 0.12, 0.8, 0.004)
    dry_stems = [_color("dry stems", (0.110, 0.080, 0.034), (0.460, 0.365, 0.170))]
    stems = [_color("stems", (0.032, 0.046, 0.019), (0.160, 0.196, 0.080))]
    collars = [_color("collars", (0.030, 0.022, 0.014), (0.110, 0.080, 0.050), 0.05)]
    fronds = [_color("dead fronds", (0.105, 0.064, 0.030), (0.500, 0.325, 0.155))]
    wood = [_color("cycad trunk", (0.060, 0.042, 0.028), (0.230, 0.165, 0.105), 0.06)]
    stiff = [_color("cycad leaves", (0.020, 0.036, 0.014), (0.125, 0.172, 0.066))]
    straw = several("dry horsetails", plants.horsetails, 3, (dry_stems, True), (collars, True))
    green = several("horsetails", plants.horsetails, 3, (stems, True), (collars, True))
    ferns = several("dead fern", plants.fern, 4, (fronds, False))
    cycads = several("cycad", plants.cycad, 3, (wood, False), (stiff, False))
    sticks = several("stick", plants.stick, 5, ([bleached], True))

    def wild(count, x, y):
        return np.column_stack([rng.uniform(*x, int(count * full)), rng.uniform(*y, int(count * full))])

    # Horsetails keep to the water. They leave the view over the pool to the animal free wherever it walks.
    p = wild(5200, (-45, 40), (-20, 13))
    p = p[~((p[:, 0] > -4.5) & (p[:, 0] < 20) & (p[:, 1] > 1))]
    p, away = p[grown := flat(*p.T, 2.3, 2, 61) > -0.02], waters(*p.T)[0][grown]
    strew(-9, straw, p[(away > 0.2) & (away < 1.4)][::2], (0.35, 0.85), 0.0, 0.16)
    strew(-9, green, p[(away > -0.55) & (away < 0.45)], (0.5, 1.0), 0.0, 0.05)
    # Dead ferns lie in the shade of the banks, and a few cycads stand on them, but none behind the animal's head.
    p = wild(5000, (-75, 45), (-46, 62))
    beyond = edge(*p.T)
    strew(0, ferns, p[(beyond > -2.6) & (beyond < -0.7)][::2], (0.3, 0.6), 0.02)
    strew(0, cycads, p[(beyond > 0.8) & (beyond < 9) & (np.abs(p[:, 0] + 18) > 6)][::9], (0.8, 1.2), 0.02)
    p = wild(900, (-30, 30), (-26, 12))
    strew(0.02, sticks, p[(np.abs(p[:, 1]) > 2.2) & (flat(*p.T, 4.0, 2, 63) > 0.12)], (0.4, 1.4), 0.0, 0.03)
    for x, y, long, turn in DRIFTWOOD:
        v, f = plants.log(rng, long)
        log = studio.shape("driftwood", v * (1, 0.62, 0.62), f, bleached)
        z = height(np.array([x]), np.array([y]))[0] + 0.018 * long  # The sand has buried a part of it.
        studio.put(log, (x, y, z), 1.0, turn, (rng.uniform(0, 6), 0.02))
    bones = studio.shape("bones", *_bones(), airy(bone))
    studio.put(bones, (*BONES, height(*np.array(BONES)[:, None])[0]), 1.0, 0.5)


def light():
    """The sun of the late afternoon in clear, dry air. There is little dust in it, so the sky is blue far down.

    Lit by this sky alone the shade would be almost black and as blue as ink. So where nobody sees it, it is stronger
    and paler. Then one sees into the shade, as an eye does, and it is still blue.
    """
    sun = studio.daylight(*SUN, power=7.4, sky=SKY, color=(1.0, 0.84, 0.61), width=0.6)
    world = bpy.context.scene.world
    nodes, link, math = world.node_tree.nodes, world.node_tree.links.new, studio.math(world)
    sky, faded, out = (next(n for n in nodes if n.type == kind) for kind in ("TEX_SKY", "HUE_SAT", "BACKGROUND"))
    sky.aerosol_density, sky.ozone_density = 0.6, 2.0
    faded.inputs["Hue"].default_value = 0.53  # 0.5 leaves the blue as it is, a little too green.
    path = nodes.new("ShaderNodeLightPath").outputs
    seen = math("MAXIMUM", path["Is Camera Ray"], path["Is Glossy Ray"])
    link(math("MULTIPLY_ADD", seen, 0.35, 0.7), faded.inputs["Saturation"])
    link(math("MULTIPLY_ADD", seen, SKY - SHADE, SHADE), out.inputs["Strength"])
    return sun


#: Point to look at in meters, distance, azimuth, elevation, lens and f-stop, as in studio.camera(). The last renders.
CAMERAS = {
    "camera_face": ((2.45, 0.03, 2.03), 4.0, 60, -4, 85, 8),
    "camera_low": ((0.6, 0.0, 1.15), 9.0, 48, -4.5, 35, 11),
    "camera_side": ((-0.9, 0.0, 1.1), 20.0, 90, 1.6, 72, 16),
    "camera_whole": ((-0.6, 0.0, 1.08), 17.5, 53, 1.4, 69, 16),
}
