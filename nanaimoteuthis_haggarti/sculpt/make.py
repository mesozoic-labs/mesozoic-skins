"""Build the animal, one step after the other. OUT is any folder outside the repository.

python make.py form OUT     sculpt the animal and measure it    OUT/form.npz
"""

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


def make_form(out):
    hide = animal.hide()
    np.savez(out / "form.npz", **{f"hide_{k}": v for k, v in vars(hide).items()}, **small_parts(hide))
    check.main(out)


if __name__ == "__main__":
    steps = {"form": make_form}
    if len(sys.argv) != 3 or sys.argv[1] not in steps:
        sys.exit(__doc__)
    folder, start = Path(sys.argv[2]), time.time()
    folder.mkdir(parents=True, exist_ok=True)
    steps[sys.argv[1]](folder)
    print(f"{sys.argv[1]}: {time.time() - start:.0f} s")
