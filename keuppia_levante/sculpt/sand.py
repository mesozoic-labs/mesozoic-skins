"""The pale sand that the animal sits on in its resting pose: low ripples, grains, crumbs of shell, and the dents that
its arms press into it.

Nothing rested on the ground where the fossils lie, because there was no oxygen down there. This is the lime sand of the
shallower shelf round these basins. Its colors, grains and ripples are chosen, not measured.
"""

import bpy
import numpy as np
from scipy import ndimage

from sculptkit import creases, studio, tones
from sculptkit.surface import step

#: The colors of the grains as sRGB from 0 to 255, and which share of them has each.
GRAINS = {
    (196, 180, 150): 0.42, (172, 150, 116): 0.29, (226, 217, 200): 0.15, (132, 112, 88): 0.10, (74, 62, 54): 0.04,
}  # fmt: skip
#: How wide a grain is and how far it stands out, in m.
GRAIN = 0.0006, 0.00022
#: The ripples: how far their crests lie apart and how high they are, in m, and which way they run, in degrees.
RIPPLES = 0.085, 0.0075, 35
#: So close to the animal they are worn flat, and so far away they have their full height, in m from its mouth.
WORN = 0.11, 0.32
#: How far the sand reaches up the lowest points of the skin, in m.
SUNK = 0.0008
#: The lines of its grid lie so many m apart up to this distance and ever farther apart beyond it, as far as the sand
#: reaches.
FINE, NEAR, GROWS, FAR = 0.0015, 0.16, 1.05, 80.0
#: The finest mud in the water above the ground takes this share of all light on every meter. So the sand fades into the
#: blue and has no edge.
MURK = 0.14


class Bed:
    """The height of the sand in m, 0 where the lowest point of the skin lies."""

    def __init__(self, skin):
        """skin holds points of the skin above the ground, in m from the middle of it."""
        self.corner, self.cell = skin[:, :2].min(0) - 0.03, 0.001
        at = ((skin[:, :2] - self.corner) / self.cell).round().astype(int)
        low = np.full(at.max(0) + round(0.03 / self.cell), np.inf)
        np.minimum.at(low, tuple(at.T), skin[:, 2])
        self.low = ndimage.minimum_filter(low, 3)
        x, y = (np.moveaxis(np.indices(low.shape), 0, -1) * self.cell + self.corner).reshape(-1, 2).T
        flat = self.flat(x, y).reshape(low.shape)
        dent = ndimage.gaussian_filter(np.maximum(flat - self.low, 0), 0.8)
        # What an arm pushes away stands beside it as a low rim.
        rim = np.maximum(ndimage.gaussian_filter(dent, 3.5) - 0.5 * dent, 0)
        self.change = rim - dent

    def flat(self, x, y):
        """Without the animal."""
        p, away = 1000 * np.column_stack([x, y, 0 * x]), np.hypot(x, y)
        wide, high, way = RIPPLES
        # Far away the lines of the grid lie too far apart for ripples.
        much = (0.1 + 0.9 * step(away, *WORN)) * (1 - step(away, 0.8, 1.6))
        along = (x * np.cos(np.radians(way)) + y * np.sin(np.radians(way))) / wide
        along = along + 0.30 * creases.grain(p, 140, 3) + 0.07 * creases.grain(p, 40, 4)
        # Their crests are narrower than the troughs.
        ripple = 0.5 - np.abs(np.sin(np.pi * along)) ** 0.8
        ripple = high * np.clip(0.75 + 0.4 * creases.grain(p, 260, 5), 0.2, 1.3) * ripple
        humps = 0.0020 * creases.grain(p, 95, 6) + 0.0006 * creases.grain(p, 24, 7)
        return SUNK + much * (ripple + humps) + 0.0002 * creases.grain(p, 8, 8)

    def _look(self, table, x, y, outside):
        at = (np.stack([x, y]) - self.corner[:, None]) / self.cell
        return ndimage.map_coordinates(table, at, order=1, mode="constant", cval=outside)

    def __call__(self, x, y):
        return self.flat(x, y) + self._look(self.change, x, y, 0.0)

    def free(self, x, y):
        """Whether nothing of the animal lies closely above."""
        return self._look(np.minimum(self.low, 1.0), x, y, 1.0) > 0.008


def _lines():
    """Where the lines of the grid lie, on both sides alike."""
    near = np.arange(FINE / 2, NEAR, FINE)
    count = int(np.log(1 + (FAR - NEAR) * (GROWS - 1) / FINE) / np.log(GROWS))
    out = np.append(near, near[-1] + np.cumsum(FINE * GROWS ** np.arange(1, count)))
    return np.append(-out[::-1], out)


def _material(lost, reach):
    """Grains of several colors. What is farther from the camera than reach sinks into the color of the water behind it,
    as sea.haze() does with all that is nearer."""
    material = bpy.data.materials.new("sand")
    nodes, links = material.node_tree.nodes, material.node_tree.links
    shader, add = nodes["Principled BSDF"], studio.math(material)
    where, grain = nodes.new("ShaderNodeTexCoord"), nodes.new("ShaderNodeTexVoronoi")
    links.new(where.outputs["Object"], grain.inputs["Vector"])
    grain.inputs["Scale"].default_value = 1 / GRAIN[0]
    one, ramp = nodes.new("ShaderNodeSeparateColor"), nodes.new("ShaderNodeValToRGB")
    links.new(grain.outputs["Color"], one.inputs[0])
    links.new(one.outputs[0], ramp.inputs[0])
    ramp.color_ramp.interpolation, stops, begins = "CONSTANT", ramp.color_ramp.elements, 0.0
    for i, (color, share) in enumerate(GRAINS.items()):
        stop = stops[i] if i < 2 else stops.new(begins)
        stop.position, stop.color = begins, (*tones.linear(np.array(color) / 255), 1)
        begins += share
    # The share of red, green and blue that is left behind the first meters.
    far = add("MAXIMUM", add("SUBTRACT", nodes.new("ShaderNodeCameraData").outputs["View Distance"], reach), 0.0)
    left, gone = nodes.new("ShaderNodeCombineColor"), nodes.new("ShaderNodeCombineColor")
    for i, share in enumerate(lost):
        power = add("POWER", (1 - share) * (1 - MURK), far)
        links.new(power, left.inputs[i])
        links.new(add("SUBTRACT", 1.0, power), gone.inputs[i])
    kept = nodes.new("ShaderNodeMix")
    kept.data_type, kept.blend_type, kept.inputs["Factor"].default_value = "RGBA", "MULTIPLY", 1.0
    links.new(ramp.outputs[0], kept.inputs["A"])
    links.new(left.outputs[0], kept.inputs["B"])
    links.new(kept.outputs["Result"], shader.inputs["Base Color"])
    shader.inputs["Roughness"].default_value, shader.inputs["Specular IOR Level"].default_value = 1.0, 0.0
    raised = nodes.new("ShaderNodeBump")
    raised.invert, raised.inputs["Distance"].default_value = True, GRAIN[1]
    links.new(grain.outputs["Distance"], raised.inputs["Height"])
    links.new(raised.outputs[0], shader.inputs["Normal"])
    clear, both = nodes.new("ShaderNodeBsdfTransparent"), nodes.new("ShaderNodeAddShader")
    links.new(gone.outputs[0], clear.inputs[0])
    links.new(shader.outputs[0], both.inputs[0])
    links.new(clear.outputs[0], both.inputs[1])
    links.new(both.outputs[0], nodes["Material Output"].inputs["Surface"])
    return material


def _crumbs(bed, name, count, color, seed):
    """Crumbs of shell that lie on the sand, most of them close to the animal, as corners and triangles."""
    rng = np.random.default_rng(seed)
    x, y = studio.ring(rng, count, 0.0, 0.8, 1.3).T
    kept = bed.free(x, y)
    x, y, count = x[kept], y[kept], kept.sum()
    corners = np.array([[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]])
    faces = np.array([[0, 2, 4], [2, 1, 4], [1, 3, 4], [3, 0, 4], [2, 0, 5], [1, 2, 5], [3, 1, 5], [0, 3, 5]])
    wide = np.clip(np.exp(rng.normal(np.log(0.0006), 0.55, count)), 0.0004, 0.0032)
    each = corners * rng.uniform(0.6, 1.0, (count, 6, 1)) * rng.uniform((0.8, 0.5, 0.25), (1, 0.9, 0.5), (count, 1, 3))
    turn = np.linalg.qr(np.array([[1, 0, 0], [0, 1, 0], [0, 0, 1]]) + rng.normal(0, 0.25, (count, 3, 3)))[0]
    around = rng.uniform(0, 2 * np.pi, count)
    flat = np.stack([np.cos(around), -np.sin(around), 0 * around, np.sin(around), np.cos(around), 0 * around], -1)
    each[..., :2] = np.einsum("nij,nkj->nki", flat.reshape(-1, 2, 3)[..., :2], each[..., :2])
    v = np.einsum("nij,nkj->nki", turn, each) * wide[:, None, None]
    v += np.column_stack([x, y, bed(x, y) + 0.15 * wide])[:, None]
    material = studio.plain_material(name, tuple(tones.linear(np.array(color) / 255)), 0.85, specular=0.2)
    return studio.shape(
        name, v.reshape(-1, 3), (faces + 6 * np.arange(count)[:, None, None]).reshape(-1, 3), material, False
    )


def ground(skin, high, lost, reach):
    """The sand at this height, in m, under an animal whose skin has these points. The objects are only good for the
    camera of this pose. lost and reach are those of sea.haze()."""
    bed, lines = Bed(skin - (0, 0, high)), _lines()
    made = [studio.terrain(lines, lines, bed, _material(lost, reach), "sand")]
    for name, count, color, seed in (("pale crumbs", 1500, (236, 228, 212), 3), ("dark crumbs", 350, (112, 96, 82), 4)):
        made.append(studio.put(_crumbs(bed, name, count, color, seed), (0, 0, 0)))
    for obj in made:
        obj.location.z = high
    return made
