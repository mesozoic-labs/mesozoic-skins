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

import animal
import check
from sculptkit.steps import run

SPECIES = "stegosaurus_stenops"
#: The meshes that the step skin can paint alone.
PAINTED = ("body", "head", "plates", "horn", "hooves", "eyes", "mouth", "teeth")


def make_form(options, say):
    made, shares, numbers = animal.meshes(say)
    animal.save(options.out / "form.npz", made, shares, numbers)
    say("sculpted")
    check.report(made, numbers)


def later(name):
    """A step that is not written yet."""

    def step(options, say):
        sys.exit(f"The step {name} is not written yet.")

    return step


STEPS = {"form": make_form} | {name: later(name) for name in ("rig", "skin", "blend", "model")}

if __name__ == "__main__":
    run(__doc__, STEPS, PAINTED)
