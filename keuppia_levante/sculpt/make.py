"""Build the animal, one step after the other. OUT is any folder, for example
build/keuppia_levante, which git ignores.

python make.py form OUT     sculpt the animal and measure it      OUT/form.npz

The first build after a fresh checkout compiles the kit's functions and may differ from later ones by a vertex or two.
"""

import os
import sys
from pathlib import Path

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))

import numpy as np

import animal
import check
import eyes
import fins
import suckers
from sculptkit import steps

#: The large images. The step skin can paint each of them alone.
SKIN = ("hide",)


def small_parts(hide):
    """Everything that is not skin, as arrays named after the part they belong to."""
    names = ("suckers_v", "suckers_f", "suckers_part", "suckers_number", "suckers_row")
    out = dict(zip(names, suckers.standing(hide)))
    out |= dict(zip(("fins_v", "fins_f", "fins_side", "fins_far"), fins.both(hide.v, hide.f)))
    return out | dict(zip(("eyes_v", "eyes_f", "eyes_uv"), eyes.both()))


def make_form(options, say):
    hide = animal.hide(say)
    parts = small_parts(hide)
    np.savez(options.out / "form.npz", **{f"hide_{k}": v for k, v in vars(hide).items()}, **parts)
    say(f"{len(hide.f) + sum(len(f) for name, f in parts.items() if name.endswith('_f')):,} triangles in all")
    check.main(options.out)


STEPS = {"form": make_form}

if __name__ == "__main__":
    steps.run(__doc__, STEPS, SKIN)
