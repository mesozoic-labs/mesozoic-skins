"""The painted animal in Blender: its meshes with their UV maps and materials, in meters."""

import numpy as np

from sculptkit import atlas, studio

#: How each mesh takes the light: how much of it is mirrored, how much passes through it and how far in meters for red,
#: green and blue, and the shine that MuJoCo gives it.
LOOKS = {
    "body": (0.40, 0.05, (0.004, 0.002, 0.001), (0.06, 0.10)),
    "head": (0.40, 0.05, (0.004, 0.002, 0.001), (0.06, 0.10)),
    "crests": (0.50, 0.04, (0.005, 0.0024, 0.001), (0.20, 0.35)),
    "claws": (0.50, 0.03, (0.005, 0.0024, 0.001), (0.25, 0.40)),
    "teeth": (0.50, 0.12, (0.003, 0.002, 0.0012), (0.40, 0.55)),
    "mouth": (0.50, 0.12, (0.006, 0.002, 0.0015), (0.30, 0.45)),
}
#: The hide in its two parts. They bring their own vertices, and normals that keep the light even where they meet.
HIDE = "body", "head"


def materials(folder, painted):
    """One material for each mesh that has images in the folder."""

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
    if color := image("eyes", "color"):
        # The front of a living eye mirrors 2.5 percent of the light, which is a coat of 0.62.
        made["eyes"] = studio.plain_material("eyes", color, 0.35, coat=0.62, shine=(0.9, 0.9))
        studio.texture_node(made["eyes"], image("eyes", "mujoco"), (-700, 650), "MuJoCo")
        shader = next(node for node in made["eyes"].node_tree.nodes if node.type == "BSDF_PRINCIPLED")
        shader.inputs["Coat Roughness"].default_value = 0.04
    return made


def objects(form, painted, folder):
    """Every mesh of the animal that has been painted: {name: (object, the vertices of the form that it uses)}."""
    made = {}
    for name, look in materials(folder, painted).items():
        if name in HIDE:
            used, corner = np.unique(painted[f"{name}_f"], return_inverse=True)
            v, f, uv = painted[f"{name}_v"][used], corner.reshape(-1, 3), painted[f"{name}_uv"]
            normal, used = painted[f"{name}_n"][used], painted[f"{name}_used"][used]
        else:
            v, f, uv, normal = form[f"{name}_v"], form[f"{name}_f"], painted[f"{name}_uv"], None
            used = np.arange(len(v))
        made[name] = atlas.make_mesh(name, v / 1000, f, uv=uv, normals=normal), used
        made[name][0].data.materials.append(look)
    return made
