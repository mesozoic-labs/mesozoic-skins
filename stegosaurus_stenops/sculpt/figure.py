"""The painted animal in Blender: its meshes with their UV maps and materials, in meters."""

import numpy as np

from colors import TONE
from sculptkit import atlas, studio
from sculptkit.tones import linear

#: How each mesh takes the light: how much of it is mirrored, how much passes through it and how far in meters for red,
#: green and blue, and the shine that MuJoCo gives it.
LOOKS = {
    "body": (0.38, 0.06, (0.006, 0.003, 0.0016), (0.06, 0.10)),
    "near": (0.38, 0.06, (0.006, 0.003, 0.0016), (0.06, 0.10)),
    "plates": (0.12, 0.0, (0.012, 0.0055, 0.0022), (0.12, 0.24)),
    "horn": (0.48, 0.05, (0.006, 0.003, 0.0016), (0.22, 0.35)),
    "hooves": (0.36, 0.03, (0.004, 0.002, 0.001), (0.06, 0.10)),
    "mouth": (0.45, 0.12, (0.006, 0.002, 0.0015), (0.20, 0.35)),
}
#: Only the thin edge of the large plates shines through: so much of its color comes from light that passes the horn.
GLOW = 0.45
HIDE = "body", "near"


def _put(name, v, f, uv, normal=None):
    """A mesh of the triangles f and only the vertices these use. normal keeps the light even across a seam."""
    used, corner = np.unique(f, return_inverse=True)
    normal = None if normal is None else normal[used]
    return atlas.make_mesh(name, v[used] / 1000, corner.reshape(-1, 3), uv=uv, normals=normal), used


def _shining(material, thin):
    """Let light pass where the image thin is bright."""
    nodes, links = material.node_tree.nodes, material.node_tree.links
    shader = nodes["Principled BSDF"]
    span = nodes.new("ShaderNodeMapRange")
    span.inputs["To Min"].default_value, span.inputs["To Max"].default_value = LOOKS["plates"][1], GLOW
    links.new(studio.texture_node(material, thin, (-700, -750)).outputs[0], span.inputs["Value"])
    links.new(span.outputs[0], shader.inputs["Subsurface Weight"])


def materials(folder, painted):
    """One material for each mesh that has images in the folder, and one for the teeth."""

    def image(name, kind, space="sRGB"):
        path = next(iter(sorted(folder.glob(f"{name}_{kind}.*"))), None)
        return path and studio.picture(path, space)

    made = {}
    for name, (specular, flesh, bleed, shine) in LOOKS.items():
        color = image(name, "color")
        if color is None:
            continue
        made[name] = studio.skin_material(
            name, color, image(name, "relief", "Non-Color"), float(painted[f"{name}_depth"]), rough=(0.0, 1.0),
            gloss=image(name, "rough", "Non-Color"), specular=specular, flesh=flesh, bleed=bleed,
            mujoco=image(name, "mujoco"), shine=shine,
        )  # fmt: skip
    if "plates" in made and (thin := image("plates", "thin", "Non-Color")):
        _shining(made["plates"], thin)
    if color := image("eyes", "color"):
        # The front of a living eye mirrors 2.5 percent of the light, which is a coat of 0.62.
        made["eyes"] = studio.plain_material("eyes", color, 0.35, coat=0.62, shine=(0.9, 0.9))
        studio.texture_node(made["eyes"], image("eyes", "mujoco"), (-700, 650), "MuJoCo")
        shader = next(node for node in made["eyes"].node_tree.nodes if node.type == "BSDF_PRINCIPLED")
        shader.inputs["Coat Roughness"].default_value = 0.04
    made["teeth"] = studio.plain_material("teeth", tuple(linear(TONE["teeth"]).tolist()), 0.35)
    return made


def objects(form, painted, folder):
    """Every mesh of the animal that has been painted: {name: (object, the vertices of form.npz or skin.npz it uses)}."""
    looks, made = materials(folder, painted), {}
    for name, look in looks.items():
        if name in HIDE:
            v, f, uv, normal = painted["hide_v"], painted[f"{name}_f"], painted[f"{name}_uv"], painted["hide_n"]
        else:
            v, f, uv, normal = form[f"{name}_v"], form[f"{name}_f"], painted.get(f"{name}_uv"), None
        uv = uv if uv is None or uv.ndim == 3 else uv[f]
        made[name] = _put(name, v, f, uv, normal)
        made[name][0].data.materials.append(look)
    return made
