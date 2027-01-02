"""Build the animal.

python make.py form OUT     sculpt the animal and measure it against the evidence    OUT/form.npz
python make.py rig OUT      joints, the walk and a tour of all joints    OUT/bones.xml, OUT/rig.npz, OUT/walk.npz
python make.py skin OUT     UV maps, colors and relief                   OUT/skin.npz, OUT/textures/
python make.py blend OUT    skin, joints and stage in one file           OUT/animal.blend

After exporting OUT/animal.blend with tools/export_skin.py:

python make.py model OUT PACK    the MuJoCo model that shows the skin pack, beside the pack

To try things out, --size 0.5 or 0.25 paints smaller images, and --only paints single meshes again.
"""

import os
import sys
from pathlib import Path

# On a busy computer several threads for many small equations take longer than one. NumPy reads this when it is imported.
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))

import numpy as np

import animal
import check
import skin
from sculptkit.steps import load, paint, run

SPECIES = "allosaurus_fragilis"
#: Cameras for MuJoCo: where they stand when the walk begins and what they look at, in meters, and their angle of view.
CAMERAS = {
    "beside": ((-1.05, 15.5, 1.5), (-1.05, 0, 1.13), 19.5),
    "ahead": ((11.7, 3.5, 1.7), (0.8, 0, 1.15), 15),
    "behind": ((-11.8, 3.2, 2.6), (-0.8, 0, 1.2), 17),
}


def make_form(options, say):
    made, shares = animal.meshes(say)
    animal.save(options.out / "form.npz", made, shares)
    say(f"sculpted, {sum(len(f) for _, f in made.values()):,} triangles")
    check.report(made, shares)


def meshes(form):
    """The meshes of the form in meters, as (vertices, triangles), and how much of them goes with the jaw."""

    def part(end):
        return {name.removesuffix(end): form[name] for name in form if name.endswith(end)}

    return {name: (v / 1000, form[f"{name}_f"]) for name, v in part("_v").items()}, part("_jaw")


def prepared(out):
    """The bones with their weight, and the walk before its first step."""
    import gait
    import rigging
    import skeleton
    from sculptkit import rig

    made, jaw = meshes(load(out / "form.npz"))
    bones = rigging.loaded(made, skeleton.bodies())
    rig.write_model(out / "bones.xml", SPECIES, "The bones without their skin.", bones)
    return bones, gait.prepared(rig.load(out / "bones.xml"), bones, made, rigging.weights(made, jaw, bones))


def make_rig(options, say):
    import gait
    import rigging
    from sculptkit import rig

    bones, walked = prepared(options.out)
    say(f"{len(bones)} bones that weigh {sum(bone.mass for bone in bones.values()):,.0f} kg")
    walk, stills = walked(say=say), gait.stills(walked)
    moves = {"along": rigging.beside(bones), "together": rigging.tour(bones)}
    rig.write_rig(options.out, walked.model, walk, gait.WAY, SPECIES, "adult, 7.8 m long", stills=stills, **moves)


def make_skin(options, say):
    paint(skin, options, say)


def make_blend(options, say):
    import bpy

    import build_starter
    import figure
    import gait
    import rigging
    import stage
    from sculptkit import build, rig, studio, tracks

    out, (bones, walked) = options.out, prepared(options.out)
    form, painted = load(out / "form.npz"), load(out / "skin.npz")
    made, jaw = meshes(form)
    names, weights = list(bones), rigging.weights(made, jaw, bones)
    say("weights")
    armature, meta, table = build.start(out / "rig.npz", (made["hide"][0], weights["hide"]))
    for name, (part, used) in figure.objects(form, painted, out / "textures").items():
        build.bind(part, weights["hide" if name in figure.HIDE else name][used], names, armature)
        part.users_collection[0].objects.unlink(part)
        bpy.data.collections["Skin"].objects.link(part)
    # All meshes in one, so that each finds its own weights in the reference copy.
    first = np.cumsum([0, *(len(made[name][0]) for name in weights)])
    build.whole_skin(
        np.concatenate([made[name][0] for name in weights]),
        np.concatenate([made[name][1] + k for name, k in zip(weights, first)]),
        np.concatenate([*weights.values()]),
        names,
        armature,
    )
    say("skins")
    studio.cycles()
    tracks.tread(stage.ground(), armature, meta, table, stage.SOLES, stage.PRINTS.press, stage.walked)
    stage.light()
    anchor = studio.follow(armature, "trunk")
    anchor.constraints[0].use_y = False  # Going straight on, the cameras show how the body sways.
    for name, view in stage.CAMERAS.items():
        studio.camera(name, *view, anchor=anchor)
    say("stage")
    poses = [*gait.stills(walked).values()]
    build_starter.key_poses("poses", meta, table, armature, *rig.frames(walked.model, poses))
    armature.keyframe_insert('["way"]', frame=1)  # The prints of the walk are not there in these poses.
    build.finish(out / "animal.blend", armature, meta, table)


def make_model(options, say):
    import gait
    from sculptkit import build, rig

    bones, walked = prepared(options.out)
    # The pattern of the ground is as long as a third of the extent. So it looks the same again after each loop.
    around = {"frame": ((0.05, 0, 1.1), 1.5 * gait.WAY), "shadow": 2.4, "keys": [*gait.stills(walked).items()]}
    around["world"] = [rig.camera(name, *how) for name, how in CAMERAS.items()]

    def write(path, pack, skins):
        note = "A display model of an adult Allosaurus fragilis, 7.8 m long, written by sculpt/make.py."
        rig.write_model(path, f"{SPECIES}_adult", note, bones, pack=pack, skins=skins, **around)

    build.display_model(options.pack, options.out / "walk.npz", write)


if __name__ == "__main__":
    steps = {"form": make_form, "rig": make_rig, "skin": make_skin, "blend": make_blend, "model": make_model}
    run(__doc__, steps, skin.SIZE)
