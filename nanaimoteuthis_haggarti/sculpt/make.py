"""Build the animal, one step after the other. OUT is any folder, for example
build/nanaimoteuthis_haggarti, which git ignores.

python make.py form OUT     sculpt the animal and measure it      OUT/form.npz
python make.py skin OUT     lay the skin out flat and paint it    OUT/skin.npz, OUT/textures/
python make.py rig OUT      joints, a loop of swimming, a sweep   OUT/bones.xml, OUT/rig.npz, OUT/swim.npz
python make.py blend OUT    skin, joints and stage in one file    OUT/animal.blend

After exporting OUT/animal.blend with tools/export_skin.py:

python make.py model OUT PACK    the MuJoCo model that shows the skin pack, beside the pack

To try things out, --size 0.5 paints the large images with half as many pixels on each side, and --only paints some of them:
body, outside or inside.

The first build after a fresh checkout compiles the kit's functions and may differ from later ones by a vertex or two.
"""

import argparse
import os
import re
import sys
import time
from pathlib import Path

# The joints are found by solving thousands of small equations. With several threads for each, they took a hundred times
# as long on a busy computer. NumPy reads this when it is imported.
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))

import numpy as np

import animal  # noqa: E402
import beak  # noqa: E402
import check  # noqa: E402
import eyes  # noqa: E402
import suckers  # noqa: E402


def small_parts(hide):
    """Everything that is not skin, as arrays named after the part they belong to."""
    skin = suckers.Skin(hide.v, hide.f, hide.inside)
    names = ("suckers_v", "suckers_f", "suckers_part", "suckers_far", "suckers_number", "suckers_row")
    out = dict(zip(names, suckers.rows(skin)))
    names = ("cirri_v", "cirri_f", "cirri_part", "cirri_far", "cirri_place", "cirri_touching")
    out |= dict(zip(names, suckers.cirri(skin, (out["suckers_v"], out["suckers_f"]))))
    low, up = beak.jaws()
    count = len(low[0])
    out |= {"beak_v": np.vstack([low[0], up[0]]), "beak_f": np.vstack([low[1], up[1] + count]), "beak_first": count}
    return out | dict(zip(("eyes_v", "eyes_f", "eyes_row"), eyes.both()))


def make_form(options, say):
    hide = animal.hide()
    np.savez(options.out / "form.npz", **{f"hide_{k}": v for k, v in vars(hide).items()}, **small_parts(hide))
    check.main(options.out)


def make_skin(options, say):
    import skin

    with np.load(options.out / "form.npz", allow_pickle=True) as archive:
        form = {name: archive[name] for name in archive.files}
    file, kept = options.out / "skin.npz", {}
    if options.only and file.exists():
        with np.load(file) as archive:
            kept = {name: archive[name] for name in archive.files}
    np.savez(file, **(kept | skin.paint(form, options.out, options.size, options.only, say)))


SPECIES = "nanaimoteuthis_haggarti"
#: The cameras of the .blend travel with the animal. This one stands farther back than for the photograph, because the
#: sculpted pose and the whole loop have to fit into its picture: the point it looks at and its distance, in m.
BEHIND = (-3.70, 0.30, -0.10), 8.8
#: One more lamp for it, written like the torches of stage.CAMERAS. Without it the body behind the web would be a black
#: shape against the bright water.
BODY = (0.35, 0.75, 0.05), 4.0, -22, -6, 48, 1.2
#: How bright the marine snow is by itself, as a share of its color.
GLOW = 0.6
#: The bones that the .blend shows together: how their names look, and whether one sees them when it is opened.
GROUPS = {
    "Handles": ("_lead$", True), "Arms": ("_section_", True), "Fins": ("_fin", True), "Web": ("_web_", True),
    "Cirri": ("_cirri_", False), "Helpers": ("_follow$", False), "Body": ("", True),
}  # fmt: skip


def make_rig(options, say):
    import rigging
    import swim
    from sculptkit import rig

    bones = rigging.bones()
    say(f"{len(bones)} bodies that weigh {sum(bone.mass for bone in bones.values()):,.0f} kg")
    rig.write_model(options.out / "bones.xml", SPECIES, "The bodies without their skin.", bones)
    model = rig.load(options.out / "bones.xml")
    motion, groups = swim.motion(model), rigging.sweep()
    rig.write_rig(options.out, model, motion, SPECIES, "adult, 8 m long", "swim", together=groups)


def handles(armature):
    """A handle outside the web for each arm. Turned, it leads the root of its arm, and the web takes the other arms
    along as in rigging.lead(). That comes on top of any animation.

    A hidden bone beside each arm root collects what all eight handles ask of it. Neither handles nor hidden bones are
    bodies of the model, so the exporters leave them out."""
    import bpy
    from mathutils import Vector

    import rigging
    import skeleton

    arms, (_, outward, inward, aside) = skeleton.arms(), rigging.SECTIONS["1"]
    # One arm alone may lead this far outward. Farther out its cirri come through the web.
    ranges = {"x": np.radians([-min(outward, 20), inward]), "z": np.radians([-aside, aside])}
    bpy.context.view_layer.objects.active = armature
    bpy.ops.object.mode_set(mode="EDIT")
    for name, arm in arms.items():
        side, out = arm.at(0, "side"), arm.at(0, "out")
        for kind in ("lead", "follow"):
            bone = armature.data.edit_bones.new(f"{rigging.called(name)}_{kind}")
            # Its x axis is that of the arm's first joint, and z points into the crown.
            bone.head = arm.at(0) / 1000
            bone.tail = bone.head + Vector(1.5 * np.cross(side, out))
            bone.align_roll(Vector(-out))
            bone.parent, bone.use_deform = armature.data.edit_bones["head"], False
    bpy.ops.object.mode_set(mode="OBJECT")
    bones, letters = armature.pose.bones, "abcdefgh"
    for k, (name, arm) in enumerate(arms.items()):
        root = bones[rigging.section_body(name, "1")]
        handle, follow = (bones[f"{rigging.called(name)}_{kind}"] for kind in ("lead", "follow"))
        handle.rotation_mode = follow.rotation_mode = "ZYX"
        handle.lock_location = handle.lock_scale = (True, True, True)
        handle.lock_rotation[1] = True
        limit = handle.constraints.new("LIMIT_ROTATION")
        limit.owner_space, limit.use_transform_limit, limit.use_limit_y = "LOCAL", True, True
        # The farther an arm stands from the handle's own, the less it follows. Of two handles the stronger one wins.
        gaps = [min(abs(j - k), 8 - abs(j - k)) for j in range(8)]
        pulls = ",".join(f"{rigging.FOLLOW[gap]:g}*{letter}" for gap, letter in zip(gaps, letters))
        for axis, (least, most) in ranges.items():
            setattr(limit, f"use_limit_{axis}", True)
            setattr(limit, f"min_{axis}", least)
            setattr(limit, f"max_{axis}", most)
            driver = follow.driver_add("rotation_euler", "xyz".index(axis)).driver
            driver.expression = f"min(0,{pulls})+max(0,{pulls})"
            for letter, other in zip(letters, arms):
                asked = driver.variables.new()
                asked.name, asked.type, source = letter, "TRANSFORMS", asked.targets[0]
                source.id, source.bone_target = armature, f"{rigging.called(other)}_lead"
                source.transform_type, source.rotation_mode = f"ROT_{axis.upper()}", "ZYX"
                source.transform_space = "LOCAL_SPACE"
        track = root.constraints.new("COPY_ROTATION")
        track.target, track.subtarget, track.mix_mode = armature, follow.name, "BEFORE"
        track.target_space, track.owner_space = "LOCAL_OWNER_ORIENT", "LOCAL"
        # It looks like a ring that floats outside the web, 1.5 m from the mouth, and goes along with its arm.
        turn, (side, out) = np.linspace(0, 2 * np.pi, 33)[:-1, None], (arm.at(1500, what) for what in ("side", "out"))
        ring = arm.at(1500) + 420 * out + 130 * (np.cos(turn) * side + np.sin(turn) * np.cross(side, out))
        rest, mesh = root.bone.matrix_local.inverted(), bpy.data.meshes.new(handle.name)
        mesh.from_pydata([rest @ Vector(p) for p in ring / 1000], [(i, (i + 1) % 32) for i in range(32)], [])
        handle.custom_shape = bpy.data.objects.new(handle.name, mesh)
        handle.custom_shape_transform, handle.use_custom_shape_bone_size = root, False
        handle.bone.color.palette = "THEME09"
    for bone in armature.data.bones:
        name = next(name for name, (pattern, _) in GROUPS.items() if re.search(pattern, bone.name))
        group = armature.data.collections.get(name) or armature.data.collections.new(name)
        group.assign(bone)
        group.is_visible = GROUPS[name][1]


def scenery(armature):
    """The water, the marine snow and the lamps of the photographs, and two cameras that travel along with the animal.
    Each camera has lamps of its own, as if a research vehicle carried it. They shine while it is the active camera. The last
    one renders."""
    import bpy

    import stage
    import swim
    from sculptkit import atlas, studio

    scene = studio.cycles((1920, 1080), 128)
    scene.cycles.use_adaptive_sampling, scene.cycles.adaptive_threshold = True, 0.03
    anchor, place, views = studio.follow(armature, "mantle"), studio.stage(), []
    for i, name in enumerate(("crown", "front")):
        target, *view, more = stage.CAMERAS[name]
        if name == "crown":
            target, view[0] = BEHIND
        shot = stage.USUAL | more
        camera = studio.camera(f"camera_{name}", target, *view, shot["lens"], anchor=anchor)
        camera["lamps"], turned = i, np.array(camera.rotation_euler.to_matrix())
        views.append((np.array(camera.location), turned[:, 0], turned[:, 1]))
        before = set(place.objects)
        for *spot, share in shot["lit"] or [(*target, 1.0)]:
            stage.lamps(spot, *view, share * shot["power"], shot["aside"], shot["above"], shot["fill"], shot["color"])
        for spot, away, aside, above, wide, strength in [*shot["torches"], *([BODY] if name == "crown" else [])]:
            stage.torch(spot, away, view[1] + aside, view[2] + above, wide, strength, shot["color"])
        stage.glint(camera.location)
        lamps = bpy.data.collections.new(f"lamps_{name}")
        place.children.link(lamps)
        for lamp in sorted(set(place.objects) - before, key=lambda lamp: lamp.name):
            place.objects.unlink(lamp)
            lamps.objects.link(lamp)
            lamp.parent = anchor
            for hidden in ("hide_render", "hide_viewport"):
                driver = lamp.driver_add(hidden).driver
                active = driver.variables.new()
                active.name, seen = "active", active.targets[0]
                seen.id_type, seen.id, seen.data_path = "SCENE", scene, 'camera["lamps"]'
                # With a camera that somebody adds, the lamps of the last one shine.
                seen.use_fallback_value, seen.fallback_value = True, 1
                # The frame is in there so that a switch shows in the viewport with the next one.
                driver.expression = f"active != {i} + 0 * frame"
    stage.water()
    stage.haze()
    # The flakes stand still. Each cloud of them is as long as the way of one loop, and one follows the other. They glow a
    # little: the lamps do not reach all of them, and the others would pass the animal as dark specks.
    cloud, pale = atlas.make_mesh("snow", *swim.snow(views), place).data, (0.42, 0.44, 0.40)
    cloud.materials.append(studio.plain_material("snow", pale, 0.9, specular=0.0))
    shader = cloud.materials[0].node_tree.get_output_node("ALL").inputs["Surface"].links[0].from_node
    shader.inputs["Emission Color"].default_value, shader.inputs["Emission Strength"].default_value = (*pale, 1), GLOW
    cloud.materials[0].cycles.emission_sampling = "NONE"
    for i in (-4, -3, -2, -1, 1):
        studio.put(cloud, (i * swim.loop_way(), 0, 0))


def make_blend(options, say):
    import bpy

    import rigging
    import stage
    from sculptkit import atlas, build

    arrays = []
    for name in ("form", "skin"):
        with np.load(options.out / f"{name}.npz", allow_pickle=True) as archive:
            arrays.append({key: archive[key] for key in archive.files})
    (form, skin), bodies = arrays, list(rigging.bones())
    weights = rigging.everything(form, bodies)
    say("weights")
    armature, meta, table = build.start(options.out / "rig.npz", (form["hide_v"] / 1000, weights["hide"]))
    for name, part in stage.animal(form, skin, options.out / "textures", bpy.data.collections["Skin"]).items():
        # The skin is cut into three meshes, one for each large image.
        rows = weights["hide"][np.unique(skin[f"{name}_f"])] if name in stage.SKIN else weights[name]
        build.bind(part, rows, bodies, armature)
    # The light copy of the skin is made from all of it in one piece. That piece itself does not get into the file.
    whole = atlas.make_mesh("hide", form["hide_v"] / 1000, form["hide_f"])
    build.bind(whole, weights["hide"], bodies, armature)
    bpy.context.scene.collection.objects.unlink(whole)
    whole.data.user_clear()
    handles(armature)
    scenery(armature)
    say("meshes and stage")
    build.finish(options.out / "animal.blend", armature, meta, table)


def make_model(options, say):
    import rigging
    import swim
    from sculptkit import build, rig

    if options.pack is None:
        sys.exit("Which skin pack? python make.py model OUT PACK")
    model, (assets, flakes) = rig.load(options.out / "bones.xml"), swim.flakes()
    note = "A display model of an adult Nanaimoteuthis haggarti, 8 m long with outstretched arms, written by sculpt/make.py."

    def write(path, pack, skins):
        rig.write_model(
            path, f"{SPECIES}_adult", note, rigging.bones(), look=rigging.SEA, cameras=[swim.ahead()],
            frame=((-2, 0, 0), 4.5), pack=pack, skins=skins, keys=swim.stills(model),
            world=[*swim.cameras(), *flakes], assets=assets,
        )  # fmt: skip

    build.display_model(options.pack, options.out / "swim.npz", write)


STEPS = {"form": make_form, "skin": make_skin, "rig": make_rig, "blend": make_blend, "model": make_model}

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("step", choices=STEPS)
    parser.add_argument("out", type=Path)
    parser.add_argument("pack", type=Path, nargs="?", help="the exported skin pack, for the step model")
    parser.add_argument("--size", type=float, default=1.0)
    parser.add_argument("--only", nargs="*")
    options, start = parser.parse_args(), time.time()
    options.out.mkdir(parents=True, exist_ok=True)
    STEPS[options.step](options, lambda line: print(f"{time.time() - start:5.0f} s  {line}", flush=True))
    print(f"{options.step}: {time.time() - start:.0f} s")
