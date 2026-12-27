"""Build the animal, one step after the other. OUT is any folder, for example
build/keuppia_levante, which git ignores.

python make.py form OUT     sculpt the animal and measure it      OUT/form.npz
python make.py skin OUT     lay the skin out flat and paint it    OUT/skin.npz, OUT/textures/
python make.py rig OUT      joints, a loop of swimming, a sweep   OUT/bones.xml, OUT/rig.npz, OUT/swim.npz
python make.py blend OUT    skin, joints and stage in one file    OUT/animal.blend

After exporting OUT/animal.blend with tools/export_skin.py:

python make.py model OUT PACK    the MuJoCo model that shows the skin pack, beside the pack

To try things out, --size 0.5 or 0.25 paints smaller images, and --only paints some of them again.

The first build after a fresh checkout compiles the kit's functions and may differ from later ones by a vertex or two.
"""

import os
import re
import sys
from pathlib import Path

# The field of the skin works out many small products. Several threads for each only wait for each other on a busy
# computer. NumPy reads this when it is imported.
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))

import numpy as np

import animal
import check
import eyes
import fins
import suckers
from sculptkit import steps

#: The large images. The step skin can paint each of them alone.
PAINTED = ("body", "arms", "fins")


def small_parts(hide):
    """Everything that is not skin, as arrays named after the part they belong to."""
    out = {f"suckers_{name}": values for name, values in vars(suckers.standing(hide)).items()}
    out |= dict(zip(("fins_v", "fins_f", "fins_side", "fins_far"), fins.both(hide.v, hide.f)))
    return out | dict(zip(("eyes_v", "eyes_f", "eyes_uv"), eyes.both()))


def make_form(options, say):
    hide = animal.hide(say)
    parts = small_parts(hide)
    np.savez(options.out / "form.npz", **{f"hide_{k}": v for k, v in vars(hide).items()}, **parts)
    say(f"{len(hide.f) + sum(len(f) for name, f in parts.items() if name.endswith('_f')):,} triangles in all")
    check.main(options.out)


def make_skin(options, say):
    import skin

    steps.paint(skin, options, say)


SPECIES = "keuppia_levante"
#: The bones that the .blend shows together: how their names look, and whether one sees them when it is opened.
GROUPS = {
    "Arms": ("_arm_", True), "Fins": ("_fin(_tip)?$", True), "Eyes and funnel": ("_eye$|^funnel_[12]$", True),
    "Mantle and head": ("^(mantle|head)(_[123]|_rear|_front)?$", True), "Helpers": ("", False),
}  # fmt: skip


def make_rig(options, say):
    import rigging
    import swim
    from sculptkit import rig

    bones = rigging.bones()
    say(f"{len(bones)} bodies that weigh {1000 * sum(bone.mass for bone in bones.values()):.0f} g")
    rig.write_model(options.out / "bones.xml", SPECIES, "The bodies without their skin.", bones)
    model = rig.load(options.out / "bones.xml")
    motion, groups = swim.motion(model), rigging.sweep()
    for arm, miss in swim.missed(model).items():
        say(f"{arm}: {miss:.0f} mm beside its places in movement.poses, which fit one length of the arms only")
    rig.write_rig(
        options.out, model, motion, swim.loop_way(), SPECIES, "adult, 32 cm long", "swim",
        along=rigging.along, together=groups, fps=swim.FPS, stills=dict(swim.stills(model)),
    )  # fmt: skip


def make_blend(options, say):
    import bpy

    import build_starter
    import rigging
    import skeleton
    import stage
    import swim
    from sculptkit import build, rig, studio

    form, skin = (steps.load(options.out / f"{name}.npz") for name in ("form", "skin"))
    bodies = list(rigging.bones())
    weights = rigging.everything(form, bodies)
    say("weights")
    armature, meta, table = build.start(options.out / "rig.npz", (form["hide_v"] / 1000, weights["hide"]))
    for name, part in stage.animal(form, skin, options.out / "textures", bpy.data.collections["Skin"]).items():
        # The skin is cut into two meshes, one for each large image.
        rows = weights["hide"][np.unique(skin[f"{name}_f"])] if name in stage.SKIN else weights[name]
        build.bind(part, rows, bodies, armature)
    # With the fins, because four bones move nothing else. The eyes stay out: the lids touch them, so the exporter
    # would think that the body has lost the bones of the eyes.
    parts = ("hide", "fins")
    first = np.cumsum([0, *(len(form[f"{name}_v"]) for name in parts)])
    build.whole_skin(
        np.concatenate([form[f"{name}_v"] for name in parts]) / 1000,
        np.concatenate([form[f"{name}_f"] + k for name, k in zip(parts, first)]),
        np.concatenate([weights[name] for name in parts]),
        bodies,
        armature,
    )
    for bone in armature.data.bones:
        name = next(name for name, (pattern, _) in GROUPS.items() if re.search(pattern, bone.name))
        group = armature.data.collections.get(name) or armature.data.collections.new(name)
        group.assign(bone)
        group.is_visible = GROUPS[name][1]
    # The poses of the display model, one in each frame.
    model = rig.load(options.out / "bones.xml")
    names, stills = zip(*swim.stills(model))
    build_starter.key_poses("poses", meta, table, armature, *rig.frames(model, stills))
    scene = studio.cycles((1920, 1080), 128)
    scene.cycles.use_adaptive_sampling, scene.cycles.adaptive_threshold = True, 0.03
    scene.frame_set(1 + names.index("resting"))
    seat, start = stage.sitting(armature), skeleton.bodies()["mantle"][1] * (1, 1, 0) / 1000
    stage.scenery(bpy.data.objects["eyes"], studio.follow(armature, "mantle"), start, seat)
    say("meshes and stage")
    build.finish(options.out / "animal.blend", armature, meta, table)


def make_model(options, say):
    import rigging
    import swim
    from sculptkit import build, rig

    model = rig.load(options.out / "bones.xml")
    (images, flakes), (paints, ground) = swim.flakes(), swim.floor()
    note = "A display model of an adult Keuppia levante, 32 cm long, written by sculpt/make.py."

    def write(path, pack, skins):
        rig.write_model(
            path, f"{SPECIES}_adult", note, rigging.bones(), look=rigging.SEA, cameras=swim.along(),
            frame=((0, 0, 0), 0.32), pack=pack, skins=skins, keys=swim.stills(model),
            world=[*swim.cameras(), *flakes, *ground], assets=[*images, *paints],
        )  # fmt: skip

    build.display_model(options.pack, options.out / "swim.npz", write)


STEPS = {"form": make_form, "skin": make_skin, "rig": make_rig, "blend": make_blend, "model": make_model}

if __name__ == "__main__":
    steps.run(__doc__, STEPS, PAINTED)
