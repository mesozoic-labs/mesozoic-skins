"""Build the finished animal.

python make.py form OUT    sculpt the animal, then print its measurements beside the evidence    OUT/form.npz
python make.py rig OUT     give the bones their weight and let them walk                         OUT/rig.npz, OUT/walk.npz
python make.py skin OUT    UV maps, colors and relief                                            OUT/skin.npz, OUT/textures/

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


def clock():
    """Print lines with the seconds since now in front."""
    start = time.time()
    return lambda line: print(f"{time.time() - start:5.0f} s  {line}", flush=True)


def make_form(out, options):
    made, shares = animal.meshes(say=clock())
    animal.save(out / "form.npz", made, shares)
    check.report(made, bones=options.bones)


def make_rig(out, options):
    import gait
    import rigging
    import skeleton
    from sculptkit import rig

    say = clock()
    with np.load(out / "form.npz") as archive:
        names = [name[:-2] for name in archive.files if name.endswith("_v")]
        made = {name: (archive[f"{name}_v"] / 1000, archive[f"{name}_f"]) for name in names}
    bones = rigging.loaded(made, skeleton.bodies())
    say(f"{len(bones)} bones that weigh {sum(bone.mass for bone in bones.values()):,.0f} kg")
    rig.write_model(out / "bones.xml", "triceratops_horridus", "The bones without their skin.", bones)
    model = rig.load(out / "bones.xml")
    walk = gait.Walk(model, bones, gait.soles(made))(say=say)
    rig.write_rig(out, model, walk, "triceratops_horridus", "adult, 6.8 m long", together=rigging.together(bones))


def make_skin(out, options):
    import skin

    with np.load(out / "form.npz") as archive:
        form = {name: archive[name] for name in archive.files}
    file, kept = out / "skin.npz", {}
    if options.only and file.exists():
        with np.load(file) as archive:
            kept = {name: archive[name] for name in archive.files}
    np.savez(file, **(kept | skin.paint(form, out, options.size, options.only, say=clock())))


STAGES = {"form": make_form, "rig": make_rig, "skin": make_skin}


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("stage", choices=STAGES)
    p.add_argument("out", type=Path)
    p.add_argument("--size", type=float, default=1.0)
    p.add_argument("--only", nargs="*")
    p.add_argument(
        "--bones",
        help="a file with the standing bones in full detail, for the check of the form; it is not in the repository",
    )
    a = p.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    STAGES[a.stage](a.out, a)


if __name__ == "__main__":
    main()
