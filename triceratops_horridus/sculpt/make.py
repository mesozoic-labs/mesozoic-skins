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

# The joints are found by solving thousands of small equations. With several threads for each, they took a hundred times
# as long on a busy computer. NumPy reads this when it is imported.
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))

import numpy as np

import animal
import check
from sculptkit.steps import load, paint, run

SPECIES = "triceratops_horridus"
#: The meshes that the step skin can paint alone.
PAINTED = ("body", "head", "horn", "claws", "eyes", "mouth")
#: Cameras for MuJoCo: where they stand when the walk begins and what they look at, in meters, and their angle of view.
CAMERAS = {
    "beside": ((0.42, 10.4, 1.45), (0.42, 0, 1.17), 25),
    "ahead": ((12.4, 3.9, 1.7), (1.55, 0, 1.22), 14.5),
    "behind": ((-12.2, 3.9, 2.2), (-0.5, 0, 1.2), 14.5),
}


def make_form(options, say):
    made, shares = animal.meshes(say=say)
    animal.save(options.out / "form.npz", made, shares)
    check.report(made)


def meshes(form):
    """The meshes of the form in meters, as (vertices, triangles), and how much of them goes with the jaw."""
    made = {name[:-2]: (form[name] / 1000, form[f"{name[:-2]}_f"]) for name in form if name.endswith("_v")}
    return made, {name[:-4]: form[name] for name in form if name.endswith("_jaw")}


def make_rig(options, say):
    import gait
    import rigging
    import skeleton
    from sculptkit import rig

    out, (made, _) = options.out, meshes(load(options.out / "form.npz"))
    bones = rigging.loaded(made, skeleton.bodies())
    say(f"{len(bones)} bones that weigh {sum(bone.mass for bone in bones.values()):,.0f} kg")
    rig.write_model(out / "bones.xml", SPECIES, "The bones without their skin.", bones)
    model = rig.load(out / "bones.xml")
    walk = gait.Walk(model, bones, gait.soles(made))(say=say)
    rig.write_rig(out, model, walk, gait.WAY, SPECIES, "adult, 6.8 m long", together=rigging.together(bones))


def make_skin(options, say):
    import skin

    paint(skin, options, say)


def make_blend(options, say):
    import bpy

    import figure
    import rigging
    import skeleton
    import stage
    from sculptkit import build, studio, tracks

    out, bones = options.out, skeleton.bodies()
    form, skin = load(out / "form.npz"), load(out / "skin.npz")
    (made, jaw), names = meshes(form), list(bones)
    whole, rows = made["hide"], rigging.weights(made, jaw, bones)["hide"]
    armature, meta, table = build.start(out / "rig.npz", (whole[0], rows))
    # The painted hide has a few more vertices than the form, and it is cut into the meshes of the body and the head.
    made["hide"] = skin["hide_v"] / 1000, np.vstack([skin["body_f"], skin["head_f"]])
    weights = rigging.weights(made, jaw | {"hide": skin["hide_jaw"]}, bones)
    say("weights")
    for name, part in figure.objects(form, skin, out / "textures").items():
        cut = name in ("body", "head")
        used = np.unique(skin[f"{name}_f"] if cut else form[f"{name}_f"])
        build.bind(part, weights["hide" if cut else name][used], names, armature)
        part.users_collection[0].objects.unlink(part)
        bpy.data.collections["Skin"].objects.link(part)
    say("skins")
    build.whole_skin(*whole, rows, names, armature)
    studio.cycles()
    stage.ground()
    for name, press in (("ground", stage.press), ("trodden_leaves", stage.flatten)):
        tracks.tread(bpy.data.objects[name], armature, meta, table, stage.soles(), press)
    stage.light()
    anchor = studio.follow(armature, "trunk")
    anchor.constraints[0].use_y = False  # Going straight on, the cameras show how the body sways.
    for name, view in stage.CAMERAS.items():
        studio.camera(name, *view, anchor=anchor)
    say("stage")
    build.finish(out / "animal.blend", armature, meta, table)


def surroundings(model, bones):
    """What rig.write_model() needs besides bones and skins: the ground, the cameras and the poses at rest."""
    import gait
    from sculptkit import rig

    world = [rig.camera(name, *how) for name, how in CAMERAS.items()]
    # The pattern of the ground is as long as a third of the extent. So it looks the same again after each loop.
    way = gait.WALK["stride"] * gait.STRIDES
    keys = [(name, gait.still(model, bones, name)) for name in ("standing", "grazing")]
    return {"frame": ((0.6, 0, 1.2), 1.5 * way), "shadow": 2, "world": world, "keys": keys}


def make_model(options, say):
    import rigging
    import skeleton
    from sculptkit import build, rig

    out = options.out
    bones = rigging.loaded(meshes(load(out / "form.npz"))[0], skeleton.bodies())
    around = surroundings(rig.load(out / "bones.xml"), bones)

    def write(path, pack, skins):
        note = "A display model of an adult Triceratops horridus, 6.8 m long, written by sculpt/make.py."
        rig.write_model(path, f"{SPECIES}_adult", note, bones, pack=pack, skins=skins, **around)

    build.display_model(options.pack, out / "walk.npz", write)


STEPS = {"form": make_form, "rig": make_rig, "skin": make_skin, "blend": make_blend, "model": make_model}

if __name__ == "__main__":
    run(__doc__, STEPS, PAINTED)
