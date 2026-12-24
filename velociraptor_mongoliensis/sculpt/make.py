"""Build the animal.

python make.py form OUT     sculpt and mesh the animal, and measure it against the evidence    OUT/form.npz
python make.py rig OUT      joints, masses, the walk and a tour of all joints
                                                                         OUT/bones.xml, rig.npz, walk.npz, stills.npz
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

import animal  # noqa: E402
import check  # noqa: E402
from adult import number  # noqa: E402

SPECIES, LENGTH = "velociraptor_mongoliensis", "1.5 m long, 1.7 m with its tail feathers"
#: Cameras for MuJoCo: where they stand when the walk begins and what they look at, in meters, and their angle of view.
CAMERAS = {
    "beside": ((-0.18, 4.49, 0.67), (-0.18, 0, 0.436), 13.2),
    "ahead": ((2.05, 2.11, 0.70), (-0.06, 0, 0.335), 17.4),
}


def clock():
    """Print lines with the seconds since now in front."""
    start = time.time()
    return lambda line: print(f"{time.time() - start:4.0f} s  {line}", flush=True)


def load(file):
    with np.load(file) as archive:
        return {name: archive[name] for name in archive.files}


def make_form(out, _):
    form = animal.build(say=clock())
    np.savez(out / "form.npz", **form)
    check.report(form)


def make_rig(out, _):
    import gait
    import rigging
    import skeleton
    from sculptkit import rig

    say, form, bones = clock(), load(out / "form.npz"), skeleton.bodies()
    masses = rigging.masses(form, bones)
    say(f"{len(bones)} bones that weigh {masses[:, 0].sum():.1f} kg")
    bones = rigging.loaded(bones, masses)
    rig.write_model(out / "bones.xml", SPECIES, "The bones without their skin.", bones)
    model = rig.load(out / "bones.xml")
    foot = gait.Foot(*gait.sole(form, rigging.weights(form, bones), bones))
    walk = gait.Walk(model, foot)
    rig.write_rig(
        out, model, walk(say=say), SPECIES, f"adult, {LENGTH}",
        along=rigging.beside, together=rigging.together(bones), fps=walk.fps,
    )  # fmt: skip
    np.savez_compressed(out / "rig.npz", **load(out / "rig.npz"), masses=masses)  # The step model needs them again.
    np.savez(out / "stills.npz", standing=gait.standing(model, foot), wings_open=gait.wings_open(model))


def make_skin(out, options):
    import skin

    with np.load(out / "form.npz") as archive:
        form = {name: archive[name] for name in archive.files}
    file = out / "skin.npz"
    kept = {}
    if options.only and file.exists():
        with np.load(file) as archive:
            kept = {name: archive[name] for name in archive.files}
    painted = skin.paint(form, out, options.size, options.only, say=clock())
    np.savez(file, **(kept | painted))
    check.pixels(form, painted)


def make_blend(out, _):
    import rigging
    import skeleton
    import stage
    from sculptkit import build, studio, tracks

    say, form, skin, bones = clock(), load(out / "form.npz"), load(out / "skin.npz"), skeleton.bodies()
    weights = rigging.weights(form, bones)
    armature, meta, table = build.start(out / "rig.npz", (form["hide_v"] / 1000, weights["hide"]))
    for name, material in stage.materials(out / "textures", skin).items():
        v, f = form[f"{name}_v"] / 1000, form[f"{name}_f"]
        part = build.add_skin(name, v, f, skin[f"{name}_uv"], weights[name], material, armature, list(bones)).data
        stage.finish(part, f, skin, name)
        if f"{name}_barbs" in skin:
            place = skin[f"{name}_barbs"][f].astype(np.float32)
            part.uv_layers.new(name="barbs").uv.foreach_set("vector", place.ravel())
    say("skins")
    studio.cycles()
    ground = stage.ground()
    tracks.tread(ground, armature, meta, table, ("l_toe_d3", "r_toe_d3"), stage.press, stage.walked, yields=0.03)
    stage.light()
    anchor = studio.follow(armature, "pelvis")
    for name in ("camera_face", "camera_whole"):
        studio.camera(name, *stage.CAMERAS[name], anchor=anchor)
    say("stage")
    build.finish(out / "animal.blend", armature, meta, table)
    say("saved")


def surroundings():
    """What the display model needs besides bones, skins and poses: the ground, its shadows and the cameras."""
    world = []
    for name, (at, target, angle) in CAMERAS.items():
        back = np.subtract(at, target)
        right = np.cross((0, 0, 1), back)
        up = np.cross(back, right)
        axes = np.concatenate([right / np.linalg.norm(right), up / np.linalg.norm(up)])
        place, axes = (" ".join(f"{x:.4g}" for x in row) for row in (at, axes))
        world.append(f'<camera name="{name}" pos="{place}" xyaxes="{axes}" fovy="{angle}"/>')
    # The pattern of the ground is as long as a third of the extent. Ten of them fit into the way of one loop, so nobody
    # sees where a film of it starts over.
    way = number("movement", "strides") * number("movement", "stride") / 1000
    # With a finer shadow map the small feathers of the face throw specks on themselves.
    return {"frame": ((0, 0, 0.4), 0.3 * way), "shadow": 6, "shadowsize": 4096, "world": world}


def make_model(out, options):
    import rigging
    import skeleton
    from sculptkit import build, rig

    if options.pack is None:
        sys.exit("Which skin pack? python make.py model OUT PACK")
    note = f"A display model of an adult Velociraptor mongoliensis, {LENGTH}, written by sculpt/make.py."
    around = surroundings() | {"keys": list(load(out / "stills.npz").items())}
    bones = rigging.loaded(skeleton.bodies(), load(out / "rig.npz")["masses"])

    def write(path, pack, skins):
        rig.write_model(path, f"{SPECIES}_adult", note, bones, pack=pack, skins=skins, **around)

    build.display_model(options.pack, out / "walk.npz", write)


STAGES = {"form": make_form, "rig": make_rig, "skin": make_skin, "blend": make_blend, "model": make_model}


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("stage", choices=STAGES)
    p.add_argument("out", type=Path)
    p.add_argument("pack", type=Path, nargs="?", help="the folder that tools/export_skin.py wrote, for the step model")
    p.add_argument("--size", type=float, default=1.0)
    p.add_argument("--only", nargs="*")
    a = p.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    STAGES[a.stage](a.out, a)


if __name__ == "__main__":
    main()
