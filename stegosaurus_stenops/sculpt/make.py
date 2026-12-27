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

SPECIES = "stegosaurus_stenops"
#: The meshes that the step skin can paint alone.
PAINTED = ("body", "near", "plates", "horn", "hooves", "eyes", "mouth")
#: Cameras for MuJoCo: where they stand when the walk begins and what they look at, in meters, and their angle of view.
CAMERAS = {
    "beside": ((0.05, 10.4, 1.4), (0.05, 0, 1.12), 24),
    "ahead": ((11.2, 3.6, 1.6), (0.9, 0, 1.2), 16),
    "behind": ((-11.6, 3.9, 2.3), (-0.7, 0.05, 1.45), 18),
}
#: The poses at rest in the section "movement" of adult.json, as the action "poses" of the .blend shows them. view.py
#: works without these scripts, so it names the poses and the cameras once more.
POSES = ("standing", "feeding", "watching", "striking", "looking_back")


def make_form(options, say):
    made, shares, numbers = animal.meshes(say)
    animal.save(options.out / "form.npz", made, shares, numbers)
    say("sculpted")
    check.report(made, numbers)


def meshes(form):
    """The meshes of the form in meters, as (vertices, triangles), how much of them goes with the jaw, and which plate
    or horn their vertices belong to."""

    def part(end):
        return {name.removesuffix(end): form[name] for name in form if name.endswith(end)}

    made = {name: (v / 1000, form[f"{name}_f"]) for name, v in part("_v").items()}
    return made, part("_jaw"), part("_number")


def stills(model, bones):
    """The poses at rest by their names."""
    import gait

    return {name: gait.still(model, bones, name) for name in POSES}


def make_rig(options, say):
    import gait
    import rigging
    import skeleton
    from sculptkit import rig

    out, (made, _, numbers) = options.out, meshes(load(options.out / "form.npz"))
    bones = rigging.loaded(made, numbers, skeleton.bodies())
    say(f"{len(bones)} bones that weigh {sum(bone.mass for bone in bones.values()):,.0f} kg")
    rig.write_model(out / "bones.xml", SPECIES, "The bones without their skin.", bones)
    model = rig.load(out / "bones.xml")
    walk = gait.walking(model, bones, made, say)
    moves = {"along": rigging.beside(bones), "together": rigging.tour(bones)}
    rig.write_rig(out, model, walk, gait.WAY, SPECIES, "adult, 5.7 m long", stills=stills(model, bones), **moves)


def make_skin(options, say):
    import skin

    paint(skin, options, say)


def make_blend(options, say):
    import bpy

    import build_starter
    import figure
    import rigging
    import skeleton
    import stage
    from sculptkit import build, rig, studio, tracks

    out, bones = options.out, skeleton.bodies()
    form, skin = load(out / "form.npz"), load(out / "skin.npz")
    made, jaw, numbers = meshes(form)
    # The painted hide is that of the form without what plates, horn and hooves cover.
    made["hide"] = skin["hide_v"] / 1000, np.vstack([skin[f"{name}_f"] for name in figure.HIDE])
    names, weights = list(bones), rigging.weights(made, jaw | {"hide": skin["hide_jaw"]}, numbers, bones)
    say("weights")
    armature, meta, table = build.start(out / "rig.npz", (made["hide"][0], weights["hide"]))
    for name, (part, used) in figure.objects(form, skin, out / "textures").items():
        build.bind(part, weights["hide" if name in figure.HIDE else name][used], names, armature)
        part.users_collection[0].objects.unlink(part)
        bpy.data.collections["Skin"].objects.link(part)
    # All meshes in one, so that each finds its own weights in the reference copy. A plate does not move like the skin
    # beside it.
    first = np.cumsum([0, *(len(made[name][0]) for name in weights)])
    build.whole_skin(
        np.concatenate([made[name][0] for name in weights]),
        np.concatenate([made[name][1] + k for name, k in zip(weights, first)]),
        np.concatenate([*weights.values()]),
        names,
        armature,
    )
    say("skins")
    scene = studio.cycles()
    scene.cycles.use_adaptive_sampling, scene.cycles.adaptive_threshold = True, 0.03
    stage.ground()
    for name, press in (("ground", stage.PRINTS.press), ("trodden_leaves", stage.PRINTS.flatten)):
        tracks.tread(bpy.data.objects[name], armature, meta, table, stage.SOLES, press)
    stage.light()
    anchor = studio.follow(armature, "trunk")
    anchor.constraints[0].use_y = False  # Going straight on, the cameras show how the body sways.
    for name, view in stage.CAMERAS.items():
        studio.camera(name, *view, anchor=anchor)
    say("stage")
    model = rig.load(out / "bones.xml")
    build_starter.key_poses("poses", meta, table, armature, *rig.frames(model, [*stills(model, bones).values()]))
    armature.keyframe_insert('["way"]', frame=1)  # The prints of the walk are not there in these poses.
    build.finish(out / "animal.blend", armature, meta, table)


def surroundings(model, bones):
    """What rig.write_model() needs besides bones and skins: the ground, the cameras and the poses at rest."""
    import gait
    from sculptkit import rig

    world = [rig.camera(name, *how) for name, how in CAMERAS.items()]
    # The pattern of the ground is as long as a third of the extent. So it looks the same again after each loop.
    around = {"frame": ((0.05, 0, 1.1), 1.5 * gait.WAY), "shadow": 2.4, "world": world}
    return around | {"keys": [*stills(model, bones).items()]}


def make_model(options, say):
    import rigging
    import skeleton
    from sculptkit import build, rig

    out, (made, _, numbers) = options.out, meshes(load(options.out / "form.npz"))
    bones = rigging.loaded(made, numbers, skeleton.bodies())
    around = surroundings(rig.load(out / "bones.xml"), bones)

    def write(path, pack, skins):
        note = "A display model of a young adult Stegosaurus stenops, 5.7 m long, written by sculpt/make.py."
        rig.write_model(path, f"{SPECIES}_adult", note, bones, pack=pack, skins=skins, **around)

    build.display_model(options.pack, out / "walk.npz", write)


STEPS = {"form": make_form, "rig": make_rig, "skin": make_skin, "blend": make_blend, "model": make_model}

if __name__ == "__main__":
    run(__doc__, STEPS, PAINTED)
