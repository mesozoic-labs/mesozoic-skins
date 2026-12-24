"""Build the animal.

python make.py form OUT     sculpt and mesh the animal, and measure it against the evidence    OUT/form.npz
python make.py rig OUT      joints, masses, the walk and a tour of all joints
                                                                         OUT/bones.xml, rig.npz, walk.npz, stills.npz
python make.py skin OUT     UV maps, colors and relief                   OUT/skin.npz, OUT/textures/
python make.py blend OUT    skin, joints and stage in one file           OUT/animal.blend

After exporting OUT/animal.blend with tools/export_skin.py:

python make.py model OUT PACK    the MuJoCo model that shows the skin pack, beside the pack

To try things out, --size 0.5 or 0.25 paints smaller images, and --only paints single meshes again.
"""

import os
import sys
from pathlib import Path

# The joints are found by solving thousands of small equations. With several threads for each, they took a hundred times
# as long on a busy computer. NumPy reads this when it is imported.
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))

import numpy as np

import animal
import check
from adult import number
from sculptkit.steps import load, paint, run

SPECIES, LENGTH = "velociraptor_mongoliensis", "1.5 m long, 1.7 m with its tail feathers"
#: The meshes that the step skin can paint alone.
PAINTED = ("hide", "plumage", "quills", "claws", "eyes")
#: Cameras for MuJoCo: where they stand when the walk begins and what they look at, in meters, and their angle of view.
CAMERAS = {
    "beside": ((-0.18, 4.49, 0.67), (-0.18, 0, 0.436), 13.2),
    "ahead": ((2.05, 2.11, 0.70), (-0.06, 0, 0.335), 17.4),
}


def make_form(options, say):
    form = animal.build(say=say)
    np.savez(options.out / "form.npz", **form)
    check.report(form)


def make_rig(options, say):
    import gait
    import rigging
    import skeleton
    from sculptkit import rig

    out, form = options.out, load(options.out / "form.npz")
    bones = rigging.loaded(form, skeleton.bodies())
    say(f"{len(bones)} bones that weigh {sum(bone.mass for bone in bones.values()):.1f} kg")
    rig.write_model(out / "bones.xml", SPECIES, "The bones without their skin.", bones)
    model = rig.load(out / "bones.xml")
    foot = gait.Foot(*gait.sole(form, rigging.weights(form, bones), bones))
    walk = gait.Walk(model, foot)
    rig.write_rig(
        out, model, walk(say=say), walk.travel[0], SPECIES, f"adult, {LENGTH}",
        along=rigging.beside, together=rigging.together(bones), fps=walk.fps,
    )  # fmt: skip
    np.savez(out / "stills.npz", standing=gait.standing(model, foot), wings_open=gait.wings_open(model))


def make_skin(options, say):
    import skin

    painted = paint(skin, options, say)
    check.pixels(load(options.out / "form.npz"), painted)


def make_blend(options, say):
    import rigging
    import skeleton
    import stage
    from sculptkit import build, studio, tracks

    out, bones = options.out, skeleton.bodies()
    form, skin = load(out / "form.npz"), load(out / "skin.npz")
    weights = rigging.weights(form, bones)
    armature, meta, table = build.start(out / "rig.npz", (form["hide_v"] / 1000, weights["hide"]))
    for name, material in stage.materials(out / "textures", skin).items():
        v, f = form[f"{name}_v"] / 1000, form[f"{name}_f"]
        part = build.add_skin(
            name, v, f, skin[f"{name}_uv"], weights[name], material, armature, list(bones), skin.get(f"{name}_n")
        ).data
        if f"{name}_free" in skin:
            part.attributes.new("free", "FLOAT", "POINT").data.foreach_set("value", skin[f"{name}_free"])
        if f"{name}_barbs" in skin:
            place = skin[f"{name}_barbs"][f].astype(np.float32)
            part.uv_layers.new(name="barbs").uv.foreach_set("vector", place.ravel())
    say("skins")
    studio.cycles()
    ground = stage.ground()
    tracks.tread(ground, armature, meta, table, ("l_toe_d3", "r_toe_d3"), stage.press, stage.walked, yields=0.03)
    stage.light()
    anchor = studio.follow(armature, "pelvis")
    for name, view in stage.CAMERAS.items():
        studio.camera(name, *view, anchor=anchor)
    say("stage")
    build.finish(out / "animal.blend", armature, meta, table)


def surroundings():
    """What the display model needs besides bones, skins and poses: the ground, its shadows and the cameras."""
    from sculptkit import rig

    world = [rig.camera(name, *how) for name, how in CAMERAS.items()]
    # The pattern of the ground is as long as a third of the extent. Ten of them fit into the way of one loop, so nobody
    # sees where a film of it starts over.
    way = number("movement", "strides") * number("movement", "stride") / 1000
    # With a finer shadow map the small feathers of the face throw specks on themselves.
    return {"frame": ((0, 0, 0.4), 0.3 * way), "shadow": 6, "shadowsize": 4096, "world": world}


def make_model(options, say):
    import rigging
    import skeleton
    from sculptkit import build, rig

    out = options.out
    note = f"A display model of an adult Velociraptor mongoliensis, {LENGTH}, written by sculpt/make.py."
    around = surroundings() | {"keys": list(load(out / "stills.npz").items())}
    bones = rigging.loaded(load(out / "form.npz"), skeleton.bodies())

    def write(path, pack, skins):
        rig.write_model(path, f"{SPECIES}_adult", note, bones, pack=pack, skins=skins, **around)

    build.display_model(options.pack, out / "walk.npz", write)


STEPS = {"form": make_form, "rig": make_rig, "skin": make_skin, "blend": make_blend, "model": make_model}

if __name__ == "__main__":
    run(__doc__, STEPS, PAINTED)
