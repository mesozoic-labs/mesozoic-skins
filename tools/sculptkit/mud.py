"""Damp ground that an animal has trodden: its prints, how wet it is, the look of the mud, and leaves pressed into it.

Lengths are in meters. The feet press their prints down to the height 0, so the ground round them has to lie a little
higher.
"""

import numpy as np

from . import studio
from .pattern import flat
from .plants import LEAF, LEAF_FACES
from .surface import step

#: How far a fallen leaf stays over the ground.
LEAF_GAP = 0.002


def soles(feet, size=1.0):
    """What presses the ground at rest: circles of the pad and the toes in x, y and radius, for each foot.

    feet holds for each bone that lies in a print, without its side, the numbers of the foot in mm as limbs.py takes
    them, and the frames.Frame that sets it on the ground: {"toes": (numbers, frame)}. The numbers are a dictionary with
    the rows for column() in column and the digits in digits: {name: digit}. size is 1 for feet 55 cm long.

    The pad becomes one circle as wide as its lowest section. For a foot that is far from round, such as a hand that is
    wider than long, write circles of your own: an array of x, y and radius in meters for each foot, under names such as
    left_fingers.
    """
    out = {}
    for bone, (c, frame) in feet.items():
        round_pad = [(c["column"][0][1], c["column"][0][2], c["column"][0][3] + 12 * size)]
        for toe in c["digits"].values():
            a, r = np.deg2rad(toe["turn"]), 0.5 * toe["width"] + 8 * size
            round_pad.append((toe["tip"][0] - r * np.cos(a), toe["tip"][1] - r * np.sin(a), r))
        x, y, r = np.array(round_pad, float).T
        x, y, _ = frame(np.column_stack([x, y, 0 * x])).T
        for side, sign in (("left", 1), ("right", -1)):
            out[f"{side}_{bone}"] = np.column_stack([x, sign * y, r]) / 1000
    return out


class Prints:
    """The prints of an animal: those it stands in at rest, and those of the steps that brought it there.

    feet comes from soles(), and stride is how far a foot steps. Water stands in the older prints at the height water,
    below 0. damp is how wet the mud gets where it is freshly pressed, from 0 to 1. size is 1 for feet 55 cm long.
    """

    def __init__(self, feet, stride, water, damp, size=1.0):
        self.feet, self.stride, self.water, self.damp, self.size = feet, stride, water, damp, size

    def before(self):
        """The prints at rest and of the steps before: their circles, and how many steps ago each was made."""
        out = []
        for foot, circles in self.feet.items():  # A hind foot steps into the print of the hand before it.
            side = 1 if foot.startswith("left") else -1
            for k in range(6):
                back = self.stride * (k - (0.5 if side < 0 else 0)) + 0.03 * self.size * np.sin(5.1 * k + side)
                out.append((circles - (back if k else 0, 0, 0), k))
        return out

    def __call__(self, x, y, feet=None):
        """The marks of the feet: how high the ground lies in and beside them, where nothing else shapes it, and where
        the mud is freshly pressed. Water stands in the older ones. feet are other prints than those of the animal at
        rest.
        """
        high, clear, fresh, s = np.zeros(len(x)), np.ones(len(x)), np.zeros(len(x)), self.size
        for circles, ago in feet or self.before():
            middle = circles[:, :2].mean(0)
            near = np.flatnonzero((np.abs(x - middle[0]) < 0.75 * s) & (np.abs(y - middle[1]) < 0.75 * s))
            away = np.min([np.hypot(x[near] - a, y[near] - b) - r for a, b, r in circles], axis=0)
            away += 0.022 * s * flat(x[near], y[near], 0.16 * s, 2, 41)
            inside = 1 - step(away, -0.006 * s, 0.022 * s)
            rim = 0.024 * s * 0.8**ago * np.exp(-(((away - 0.050 * s) / (0.036 * s)) ** 2))
            rim *= 1 + 1.3 * flat(x[near], y[near], 0.24 * s, 2, 42)
            floor = self.water - 0.012 * s + 0.002 * s * ago if ago else -0.004 * s
            high[near] = high[near] * (1 - inside) + floor * inside + rim * (1 - inside)
            clear[near] *= 1 - inside
            fresh[near] = np.maximum(fresh[near], np.exp(-((away.clip(0) / (0.11 * s)) ** 2)) * 0.6**ago)
        return high, clear, fresh

    def press(self, x, y, z, step, gap=0.0):
        """The ground z after one more step of the walk, and how damp it is there: for tracks.tread(). What lies on the
        ground keeps this gap."""
        a, b, r = self.feet[step.foot].T
        turn = np.round(step.turn, 6)  # What is smaller is only what the solver of the walk left over.
        ahead, left, less, sin = a - step.bone[0], b - step.bone[1], np.cos(turn) - 1, np.sin(turn)
        circles = np.column_stack([a + less * ahead - sin * left, b + sin * ahead + less * left, r])
        high, clear, fresh = self(x, y, [(circles + (*step.shift, 0), 0)])
        return z * clear + high + gap * (1 - clear), self.damp * fresh

    def flatten(self, x, y, z, step):
        """The same for the corners of fallen leaves: a foot presses them flat onto the mud."""
        return self.press(x, y, z, step, LEAF_GAP)


def lines(parts, reach, count=70):
    """Places of grid lines along one axis. parts are (from, to, spacing). Beyond them they lie wider and wider, over
    1.1 times reach on both sides."""
    inner = np.concatenate([np.arange(*part) for part in parts])
    grow = np.linspace(0, 1, count + 1)[1:]
    grow = 0.10 * grow + grow**3.2
    return np.concatenate([inner[0] - (reach * grow)[::-1], inner, inner[-1] + reach * grow])


def silt(dark, light, air):
    """The material of silt between two colors: dark, smooth and shining where it is wet, pale and cracked where it has
    begun to dry. air is the haze, as studio.hazy() takes it after the material.
    """
    material = studio.noisy_material("mud", dark, light, 0.55, bump=0.004, detail=11, ends=(0.38, 0.70))
    nodes, links, math = material.node_tree.nodes, material.node_tree.links, studio.math(material)
    shader, where = nodes["Principled BSDF"], next(n for n in nodes if n.type == "TEX_COORD")
    wet = nodes.new("ShaderNodeAttribute")
    wet.attribute_name = "wet"
    wet = wet.outputs["Fac"]
    bent = nodes.new("ShaderNodeTexNoise")
    bent.inputs["Scale"].default_value = 5.0
    links.new(where.outputs["Object"], bent.inputs["Vector"])
    shifted = nodes.new("ShaderNodeVectorMath")
    shifted.operation = "MULTIPLY_ADD"
    links.new(bent.outputs[1], shifted.inputs[0])
    shifted.inputs[1].default_value = (0.09, 0.09, 0.0)
    links.new(where.outputs["Object"], shifted.inputs[2])
    crack = nodes.new("ShaderNodeTexVoronoi")
    crack.feature, crack.voronoi_dimensions = "DISTANCE_TO_EDGE", "2D"
    crack.inputs["Scale"].default_value = 1 / 0.17
    links.new(shifted.outputs[0], crack.inputs["Vector"])
    # From 0 beside a crack to 1 in it. Cracks open where the mud has dried, not all alike, and none where it is wet.
    patchy = nodes.new("ShaderNodeTexNoise")
    patchy.inputs["Scale"].default_value = 0.9
    links.new(where.outputs["Object"], patchy.inputs["Vector"])
    dry = math("MULTIPLY_ADD", patchy.outputs[0], 3.6, -1.35)
    dry = math("MINIMUM", math("MAXIMUM", math("SUBTRACT", dry, math("MULTIPLY", wet, 2.2)), 0.0), 1.0)
    narrow = math("DIVIDE", crack.outputs["Distance"], math("MULTIPLY_ADD", dry, 0.034, 0.004))
    open_ = math("MULTIPLY", math("MAXIMUM", math("SUBTRACT", 1.0, narrow), 0.0), math("SQRT", dry))
    dark = math("SUBTRACT", math("MULTIPLY_ADD", wet, -0.50, 1.0), math("MULTIPLY", open_, 0.42))
    tone = nodes.new("ShaderNodeVectorMath")
    tone.operation = "SCALE"
    links.new(shader.inputs["Base Color"].links[0].from_socket, tone.inputs[0])
    links.new(dark, tone.inputs["Scale"])
    links.new(tone.outputs[0], shader.inputs["Base Color"])
    links.new(math("MULTIPLY_ADD", wet, -0.62, 0.92), shader.inputs["Roughness"])
    shader.inputs["Specular IOR Level"].default_value = 0.42
    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Distance"].default_value = 0.012
    links.new(math("MULTIPLY", open_, -1.0), bump.inputs["Height"])
    links.new(shader.inputs["Normal"].links[0].from_socket, bump.inputs["Normal"])
    links.new(bump.outputs[0], shader.inputs["Normal"])
    return studio.hazy(material, *air)


def ground(x, y, height, prints, material):
    """The ground from height(x, y), which includes the prints, over a grid whose lines lie at x and at y.

    Its attribute "wet", from 0 to 1, tells silt() and tracks.tread() how damp it is: near the water and in fresh
    prints.
    """
    made = studio.terrain(x, y, height, material)
    x, y = np.stack(np.meshgrid(x, y, indexing="ij")).reshape(2, -1)
    wet = 1 - step(height(x, y) - prints.water, 0.004, 0.045 + 0.03 * flat(x, y, 1.3, 2, 12))
    wet = np.maximum(wet, prints.damp * prints(x, y)[2])
    made.data.attributes.new("wet", "FLOAT", "POINT").data.foreach_set("value", wet.astype(np.float32))
    return made


def trodden(rng, kinds, places, height, prints):
    """Fallen leaves where the feet come. Each lies on the ground by itself, because a whole patch would hang over the
    prints and stick in the feet. None lies on a steep edge. kinds are patches as plants.litter() makes them. Gives the
    vertices and faces of all leaves, and the kind of each face.
    """
    leaves, which = [], []
    for place in places:
        k, turn, size = rng.integers(len(kinds)), rng.uniform(0, 6.3), rng.uniform(0.8, 1.2)
        c, s = size * np.cos(turn), size * np.sin(turn)
        leaves.append(kinds[k][0] @ ((c, s, 0), (-s, c, 0), (0, 0, size)) + (*place, 0))
        which.append(np.full(len(leaves[-1]) // len(LEAF), k))
    v, which = np.vstack(leaves), np.concatenate(which)
    below, clear = height(*v[:, :2].T), prints(*v[:, :2].T)[1]
    v, below, clear = v.reshape(-1, len(LEAF), 3), below.reshape(-1, len(LEAF)), clear.reshape(-1, len(LEAF))
    v[:, :, 2] = below + LEAF_GAP + clear * (v[:, :, 2] - v[:, :, 2].min(1, keepdims=True))
    level = np.ptp(below, axis=1) < 0.5 * np.linalg.norm(v[:, -1, :2] - v[:, 0, :2], axis=1)
    faces = [tuple(len(LEAF) * i + k for k in face) for i in range(level.sum()) for face in LEAF_FACES]
    return v[level].reshape(-1, 3), faces, np.repeat(which[level], len(LEAF_FACES))
