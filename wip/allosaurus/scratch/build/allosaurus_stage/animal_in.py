"""The clay animal with a plain skin in the tones of the evidence, so that light and contrast can be judged."""
from pathlib import Path
import bpy
import numpy as np
from sculptkit import atlas, studio
from sculptkit.pattern import noise, color, mix
from sculptkit.surface import step
from sculptkit.tones import linear

HERE = Path(__file__).resolve().parent
FORMS = (HERE.parents[0] / "allosaurus/form/form.npz", HERE / "animal.npz")


def tones(v):
    """sRGB for places of the hide in mm: cream below, straw flanks, dark strip, bars that lean back, dark legs."""
    x, y, z = v.T
    # belly line and back line along x, about
    xs = np.array([-4900, -3000, -1500, -600, 0, 600, 1300, 1700, 2200, 2900])
    top = np.array([1700, 1790, 1950, 2080, 2100, 2090, 2030, 2050, 2250, 2250])
    low = np.array([1640, 1560, 1330, 1000, 830, 870, 1100, 1500, 1830, 1830])
    h = ((z - np.interp(x, xs, low)) / (np.interp(x, xs, top) - np.interp(x, xs, low))).clip(0, 1)
    h = (h + 0.10 * noise(v, 160, 2, 3)).clip(0, 1)
    stops = [(0.0, "#d4c29c"), (0.2, "#d4c29c"), (0.35, "#bea375"), (0.5, "#a38153"), (0.74, "#a38153"), (0.86, "#705737"), (1.0, "#544028")]
    at = np.array([s[0] for s in stops]); cs = np.array([color(s[1]) for s in stops])
    c = np.column_stack([np.interp(h, at, cs[:, i]) for i in range(3)])
    phase = (x + 0.30 * (z - 1500) + 60 * noise(v, 240, 2, 5)) / 205
    wide = 0.42 + 0.14 * np.sin(np.floor(phase) * 2.4)
    bar = step(0.5 * wide - np.abs(phase % 1 - 0.5), -0.03, 0.05) * step(h, 0.36, 0.62) * step(noise(v, 120, 2, 9), -0.42, -0.2)
    head = step(x, 2080, 2250)
    c = mix(c, color("#3b2c1f"), 0.92 * bar * (1 - head))
    leg = step(-z, -900, -560) * step(-np.abs(x - 150), -900, -500)
    c = mix(c, color("#4b3a29"), leg)
    arm = step(x, 950, 1050) * step(-z, -1250, -1050) * step(-x, -1700, -1500)
    c = mix(c, color("#5d472e"), 0.8 * arm)
    c = mix(c, color("#95754b"), 0.7 * head * step(-z, -2200, -2080))
    c = mix(c, color("#5d472e"), head * step(z, 2120, 2200))
    return linear(c * (1 + 0.05 * noise(v, 30, 2, 11))[:, None])


def clay(file=None):
    """Puts the animal in the scene, in meters. Returns its objects."""
    file = Path(file) if file else next(f for f in FORMS if f.exists())
    with np.load(file, allow_pickle=True) as z:
        form = {k: z[k] for k in z.files}
    plain = {"mouth": (0.16, 0.05, 0.045), "teeth": (0.62, 0.55, 0.42), "crests": (0.035, 0.028, 0.022), "eyes": (0.55, 0.30, 0.02), "claws": (0.05, 0.042, 0.035)}
    made = []
    for name in [k[:-2] for k in form if k.endswith("_v")]:
        v, f = form[f"{name}_v"], form[f"{name}_f"]
        obj = atlas.make_mesh(name, v / 1000, f, bpy.context.scene.collection)
        if name == "hide":
            layer = obj.data.color_attributes.new("tone", "FLOAT_COLOR", "POINT")
            layer.data.foreach_set("color", np.column_stack([tones(v), np.ones(len(v))]).astype(np.float32).ravel())
            m = studio.plain_material("hide", (0.3, 0.2, 0.1), 0.62, specular=0.35)
            a = m.node_tree.nodes.new("ShaderNodeAttribute"); a.attribute_name = "tone"
            m.node_tree.links.new(a.outputs["Color"], m.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
        else:
            m = studio.plain_material(name, plain[name], 0.35, coat=0.6 if name == "eyes" else 0.0)
        obj.data.materials.append(m)
        made.append(obj)
    return made
