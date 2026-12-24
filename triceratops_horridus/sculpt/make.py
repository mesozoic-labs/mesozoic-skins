"""Build the animal.

python make.py form OUT     sculpt the animal and measure it against the evidence    OUT/form.npz
python make.py rig OUT      joints, the walk and a tour of all joints    OUT/bones.xml, OUT/rig.npz, OUT/walk.npz
python make.py skin OUT     UV maps, colors and relief                   OUT/skin.npz, OUT/textures/
python make.py blend OUT    skin, joints and stage in one file           OUT/animal.blend

After exporting OUT/animal.blend with tools/export_skin.py:

python make.py model OUT PACK    the MuJoCo model that shows the skin pack, beside the pack

With --size 0.5 the images get half as many pixels on each side, and --only paints single meshes again. Both are there
to try things out.
"""

import argparse
import os
import sys
import time
from pathlib import Path

# The joints are found by solving thousands of small equations. With several threads for each, they took a hundred times
# as long on a busy computer. NumPy reads this when it is imported.
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))

import numpy as np

import animal
import check

SPECIES = "triceratops_horridus"
#: Cameras for MuJoCo: where they stand when the walk begins and what they look at, in meters, and their angle of view.
CAMERAS = {
    "beside": ((0.42, 10.4, 1.45), (0.42, 0, 1.17), 25),
    "ahead": ((12.4, 3.9, 1.7), (1.55, 0, 1.22), 14.5),
    "behind": ((-12.2, 3.9, 2.2), (-0.5, 0, 1.2), 14.5),
}


def clock():
    """Print lines with the seconds since now in front."""
    start = time.time()
    return lambda line: print(f"{time.time() - start:5.0f} s  {line}", flush=True)


def make_form(out, options):
    made, shares = animal.meshes(say=clock())
    animal.save(out / "form.npz", made, shares)
    check.report(made, bones=options.bones)


def load(file):
    with np.load(file) as archive:
        return {name: archive[name] for name in archive.files}


def meshes(form):
    """The meshes of the form in meters, as (vertices, triangles), and how much of them goes with the jaw."""
    made = {name[:-2]: (form[name] / 1000, form[f"{name[:-2]}_f"]) for name in form if name.endswith("_v")}
    return made, {name[:-4]: form[name] for name in form if name.endswith("_jaw")}


def make_rig(out, options):
    import gait
    import rigging
    import skeleton
    from sculptkit import rig

    say, (made, _) = clock(), meshes(load(out / "form.npz"))
    bones = rigging.loaded(made, skeleton.bodies())
    say(f"{len(bones)} bones that weigh {sum(bone.mass for bone in bones.values()):,.0f} kg")
    rig.write_model(out / "bones.xml", SPECIES, "The bones without their skin.", bones)
    model = rig.load(out / "bones.xml")
    walk = gait.Walk(model, bones, gait.soles(made))(say=say)
    rig.write_rig(out, model, walk, SPECIES, "adult, 6.8 m long", together=rigging.together(bones))


def make_skin(out, options):
    import skin

    with np.load(out / "form.npz") as archive:
        form = {name: archive[name] for name in archive.files}
    file, kept = out / "skin.npz", {}
    if options.only and file.exists():
        with np.load(file) as archive:
            kept = {name: archive[name] for name in archive.files}
    np.savez(file, **(kept | skin.paint(form, out, options.size, options.only, say=clock())))


def make_blend(out, options):
    import bpy

    import figure
    import rigging
    import skeleton
    import stage
    from sculptkit import atlas, build, studio, tracks

    say, form, skin, bones = clock(), load(out / "form.npz"), load(out / "skin.npz"), skeleton.bodies()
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
    # The light copy of the skin is made from all of the hide in one piece. That piece itself is not saved.
    piece = atlas.make_mesh("hide", *whole)
    build.bind(piece, rows, names, armature)
    bpy.context.scene.collection.objects.unlink(piece)
    piece.data.user_clear()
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
    say("saved")


def surroundings(model, bones):
    """What rig.write_model() needs besides bones and skins: the ground, the cameras and the poses at rest."""
    import gait

    world = []
    for name, (at, target, angle) in CAMERAS.items():
        back = np.subtract(at, target)
        right = np.cross((0, 0, 1), back)
        axes = [*right / np.linalg.norm(right), *np.cross(back, right) / np.linalg.norm(np.cross(back, right))]
        place, axes = (" ".join(f"{x:.4g}" for x in row) for row in (at, axes))
        world.append(f'<camera name="{name}" pos="{place}" xyaxes="{axes}" fovy="{angle}"/>')
    # The pattern of the ground is as long as a third of the extent. So it looks the same again after each loop.
    way = gait.WALK["stride"] * gait.STRIDES
    keys = [(name, gait.still(model, bones, name)) for name in ("standing", "grazing")]
    return {"frame": ((0.6, 0, 1.2), 1.5 * way), "shadow": 2, "world": world, "keys": keys}


def make_model(out, options):
    import rigging
    import skeleton
    from sculptkit import build, rig

    if options.pack is None:
        sys.exit("Which skin pack? python make.py model OUT PACK")
    bones = rigging.loaded(meshes(load(out / "form.npz"))[0], skeleton.bodies())
    around = surroundings(rig.load(out / "bones.xml"), bones)

    def write(path, pack, skins):
        note = "A display model of an adult Triceratops horridus, 6.8 m long, written by sculpt/make.py."
        rig.write_model(path, f"{SPECIES}_adult", note, bones, pack=pack, skins=skins, **around)

    build.display_model(options.pack, out / "walk.npz", write)


STEPS = {"form": make_form, "rig": make_rig, "skin": make_skin, "blend": make_blend, "model": make_model}


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("step", choices=STEPS)
    p.add_argument("out", type=Path)
    p.add_argument("pack", type=Path, nargs="?", help="the folder that tools/export_skin.py wrote, for the step model")
    p.add_argument("--size", type=float, default=1.0)
    p.add_argument("--only", nargs="*")
    p.add_argument(
        "--bones",
        help="a file with the standing bones in full detail, for the check of the form; it is not in the repository",
    )
    a = p.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    STEPS[a.step](a.out, a)


if __name__ == "__main__":
    main()
