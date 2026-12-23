"""Build the finished animal.

python make.py form OUT    sculpt the animal, then print its measurements beside the evidence    OUT/form.npz
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))

import animal
import check


def make_form(out):
    _, made = animal.meshes(fine=True)
    animal.save(out / "form.npz", made)
    print(", ".join(f"{name} {len(v):,} vertices and {len(f):,} triangles" for name, (v, f) in made.items()))
    check.report(made)


STAGES = {"form": make_form}

if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] not in STAGES:
        sys.exit(__doc__)
    folder = Path(sys.argv[2])
    folder.mkdir(parents=True, exist_ok=True)
    STAGES[sys.argv[1]](folder)
