"""Build the finished animal.

python make.py form OUT    sculpt the animal, then print its measurements beside the evidence    OUT/form.npz
python make.py skin OUT    UV maps, colors and relief                                            OUT/skin.npz, OUT/textures/

With --size 0.5 the images get half as many pixels on each side, and --only paints single meshes again. Both are there
to try things out.
"""

import argparse
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))

import animal
import check


def clock():
    """Print lines with the seconds since now in front."""
    start = time.time()
    return lambda line: print(f"{time.time() - start:5.0f} s  {line}", flush=True)


def make_form(out, _):
    _, made = animal.meshes(fine=True)
    animal.save(out / "form.npz", made)
    print(", ".join(f"{name} {len(v):,} vertices and {len(f):,} triangles" for name, (v, f) in made.items()))
    check.report(made)


def make_skin(out, options):
    import skin

    with np.load(out / "form.npz") as archive:
        form = {name: archive[name] for name in archive.files}
    file, kept = out / "skin.npz", {}
    if options.only and file.exists():
        with np.load(file) as archive:
            kept = {name: archive[name] for name in archive.files}
    np.savez(file, **(kept | skin.paint(form, out, options.size, options.only, say=clock())))


STAGES = {"form": make_form, "skin": make_skin}


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("stage", choices=STAGES)
    p.add_argument("out", type=Path)
    p.add_argument("--size", type=float, default=1.0)
    p.add_argument("--only", nargs="*")
    a = p.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    STAGES[a.stage](a.out, a)


if __name__ == "__main__":
    main()
