"""Put a finished animal together: the .blend with rig, skins and stage, and the display model beside its skin pack."""

import json
import shutil
import sys
from pathlib import Path

import bpy
import numpy as np

from . import atlas, rig, tracks

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import build_starter


def bind(obj, weights, bodies, armature):
    """Vertex groups in steps of 1/1000, so that equal weights are set together."""
    steps = np.rint(weights * 1000).astype(int)
    for column in np.flatnonzero(steps.any(0)):
        group = obj.vertex_groups.new(name=bodies[column])
        order = np.argsort(steps[:, column], kind="stable")
        values, first = np.unique(steps[order, column], return_index=True)
        for value, ids in zip(values, np.split(order, first[1:])):
            if value:
                group.add(ids.tolist(), value / 1000, "REPLACE")
    obj.parent = armature
    obj.modifiers.new("Armature", "ARMATURE").object = armature


def start(rig_file, hide):
    """An empty file with the rig. hide is (vertices, weights) in meters, to draw the end bones as long as their skin."""
    with np.load(rig_file) as archive:
        table = {name: archive[name] for name in archive.files}
    table["vertices"], table["weights"] = hide
    meta = json.loads(str(table["meta"]))
    bpy.ops.wm.read_factory_settings(use_empty=True)
    armature = build_starter.build_armature(meta, table)
    build_starter.collection("Skin")
    return armature, meta, table


def add_skin(name, v, f, uv, weights, material, armature, bodies, normals=None):
    """One mesh of the skin, in meters. uv and normals are those of atlas.make_mesh()."""
    obj = atlas.make_mesh(name, v, f, bpy.data.collections["Skin"], uv, normals)
    obj.data.materials.append(material)
    bind(obj, weights, bodies, armature)
    return obj


def whole_skin(v, f, weights, bodies, armature):
    """The skin in one piece, for the light copy that finish() makes. The piece itself is not saved."""
    piece = atlas.make_mesh("hide", v, f)
    bind(piece, weights, bodies, armature)
    bpy.context.scene.collection.objects.unlink(piece)
    piece.data.user_clear()


def finish(path, armature, meta, table, reference="hide", keep=0.15):
    """Add the light reference copy and the animations, hide what is only there for renders, and save."""
    source = bpy.data.objects[reference].copy()
    source.data, source.name = source.data.copy(), "reference"
    collection = build_starter.collection("Reference")
    collection.objects.link(source)
    bpy.context.view_layer.objects.active = source
    source.modifiers.new("Decimate", "DECIMATE").ratio = keep
    source.modifiers.move(1, 0)
    bpy.ops.object.modifier_apply(modifier="Decimate")
    source.data.materials.clear()
    source.display_type, source.hide_select, collection.hide_render = "WIRE", True, True
    layers = bpy.context.view_layer.layer_collection.children
    layers["Reference"].hide_viewport = True
    build_starter.animate(meta, table, armature)
    if "way" in armature:  # The ground takes the prints of the walk.
        tracks.key_way(meta, table)
    if "Stage" in layers:
        layers["Stage"].hide_viewport = True
    render = bpy.context.scene.render
    render.filepath, render.threads_mode = "//render/", "AUTO"  # Whoever opens the file renders on all cores.
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active = armature  # So that the Action Editor shows its animations.
    armature.select_set(True)
    bpy.context.scene.view_layers[0].update()
    # Every 3D view opens near the animal. At Blender's own distances, up to 18 m, a small one is only a dot.
    box = np.array(source.bound_box)
    for space in (space for screen in bpy.data.screens for area in screen.areas for space in area.spaces):
        if space.type == "VIEW_3D":
            space.region_3d.view_location = box.mean(0)
            space.region_3d.view_distance = 1.2 * np.ptp(box, axis=0).max()
    build_starter.save(path)


def display_model(pack, motion, write):
    """Write the MuJoCo model beside an exported skin pack and copy the motion there.

    write(path, pack name, entries of skin.json) saves the model, usually with rig.write_model().
    """
    pack = Path(pack)
    skins = json.loads((pack / "skin.json").read_text(encoding="utf-8"))["skins"]
    path = pack.parent / "adult.xml"
    write(path, pack.name, skins)
    if Path(motion).resolve() != (beside := pack.parent / Path(motion).name).resolve():
        shutil.copyfile(motion, beside)
    model = rig.load(path)
    print(f"Wrote {path}: {model.nbody - 1} bodies, {model.nskin} skins, {model.nskinvert:,} vertices")
    return model
