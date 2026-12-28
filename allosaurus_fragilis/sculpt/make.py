"""Build the animal.

python make.py form OUT     sculpt the animal and measure it against the evidence    OUT/form.npz

So far this folder holds only the form. The steps for joints and walk, for the paint and for the finished file follow.
"""

import os
import sys
from pathlib import Path

# On a busy computer several threads for many small equations take longer than one. NumPy reads this when it is imported.
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))

import animal
import check
from sculptkit.steps import run

#: The meshes that the form consists of.
MESHES = ("hide", "mouth", "teeth", "claws", "crests", "eyes")


def make_form(options, say):
    made, shares = animal.meshes(say)
    animal.save(options.out / "form.npz", made, shares)
    say(f"sculpted, {sum(len(f) for _, f in made.values()):,} triangles")
    check.report(made, shares)


if __name__ == "__main__":
    run(__doc__, {"form": make_form}, MESHES)
