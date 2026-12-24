"""The painted animal in Blender: its meshes with their UV maps and materials, in metres."""

import bpy
import numpy as np

from sculptkit import atlas, studio

NAMES = {"body": "Body", "head": "Head", "horn": "Horn", "claws": "Hooves", "eyes": "Eyes"}


def _put(name, v, f, uv, normal=None):
    """A mesh of the triangles f and only the vertices these use. normal keeps the light even across a seam."""
    used, corner = np.unique(f, return_inverse=True)
    made = atlas.make_mesh(NAMES[name], v[used] / 1000, corner.reshape(-1, 3))
    made.data.uv_layers.new(name="UVMap").uv.foreach_set("vector", np.asarray(uv, np.float32).ravel())
    if normal is not None:
        made.data.normals_split_custom_set_from_vertices(np.asarray(normal[used], np.float32))
    return made


def materials(folder, skin):
    """One material for each mesh that has images in the folder."""

    def image(name, kind, space="sRGB"):
        path = next(iter(sorted(folder.glob(f"{name}_{kind}.*"))), None)
        return path and studio.picture(path, space)

    made = {}
    for name in ("body", "head", "horn", "claws"):
        if image(name, "color") is None:
            continue
        horny = name in ("horn", "claws")
        made[name] = studio.skin_material(
            NAMES[name], image(name, "color"), image(name, "relief", "Non-Color"), float(skin[f"{name}_depth"]),
            rough=(0.0, 1.0), gloss=image(name, "rough", "Non-Color"), specular=0.48 if horny else 0.38,
            flesh=0.05 if horny else 0.07, bleed=(0.006, 0.003, 0.0016), mujoco=image(name, "mujoco"),
            shine=(0.22, 0.35) if horny else (0.06, 0.10),
        )  # fmt: skip
    if image("eyes", "color"):
        # The front of a living eye mirrors 2.5 percent of the light, which would be a coat of 0.62. Under an empty sky
        # that lays a hard bright edge across the pupil. No lashes or trees break it up here, so it is weaker and softer.
        made["eyes"] = studio.plain_material("Eyes", image("eyes", "color"), 0.35, coat=0.31, shine=(0.9, 0.9))
        shader = next(node for node in made["eyes"].node_tree.nodes if node.type == "BSDF_PRINCIPLED")
        shader.inputs["Coat Roughness"].default_value = 0.14
    return made


def objects(form, skin, folder):
    """Every mesh of the animal that has been painted: {name: object}."""
    looks, made = materials(folder, skin), {}
    for name, look in looks.items():
        if name in ("body", "head"):
            v, f, uv, normal = skin["hide_v"], skin[f"{name}_f"], skin[f"{name}_uv"], skin["hide_n"]
        else:
            v, f, uv, normal = form[f"{name}_v"], form[f"{name}_f"], skin[f"{name}_uv"], None
        uv = uv if uv.ndim == 3 else uv[f]
        made[name] = _put(name, v, f, uv, normal)
        made[name].data.materials.append(look)
    return made


def ground():
    """A plain of dry earth to stand on."""
    earth = studio.noisy_material("earth", (0.20, 0.15, 0.10), (0.34, 0.27, 0.19), 0.5, bump=0.012)
    return studio.terrain(lambda x, y: 0 * x, earth, 220)


def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)
