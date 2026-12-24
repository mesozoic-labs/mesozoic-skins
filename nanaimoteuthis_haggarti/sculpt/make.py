"""Build the animal, one step after the other. OUT is any folder, for example
build/nanaimoteuthis_haggarti, which git ignores.

python make.py form OUT     sculpt the animal and measure it      OUT/form.npz
python make.py skin OUT     lay the skin out flat and paint it    OUT/skin.npz, OUT/textures/

To try things out, --size 0.5 paints the large images with half as many pixels on each side, and --only paints some of them:
body, outside or inside.

The first build after a fresh checkout compiles the kit's functions and may differ from later ones by a vertex or two.
"""

import argparse
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))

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


STEPS = {"form": make_form, "skin": make_skin}

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("step", choices=STEPS)
    parser.add_argument("out", type=Path)
    parser.add_argument("--size", type=float, default=1.0)
    parser.add_argument("--only", nargs="*")
    options, start = parser.parse_args(), time.time()
    options.out.mkdir(parents=True, exist_ok=True)
    STEPS[options.step](options, lambda line: print(f"{time.time() - start:5.0f} s  {line}", flush=True))
    print(f"{options.step}: {time.time() - start:.0f} s")
