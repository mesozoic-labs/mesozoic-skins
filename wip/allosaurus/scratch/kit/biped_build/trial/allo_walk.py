"""The walk with the skeleton of the evidence: which strides and heights of the hips go together, and how the toes roll.
allo_walk.py NAME STRIDE FRAMES HIP [DOWN]"""
import sys
import allo
sys.modules["stick"] = allo  # run.py, look.py and variants.py measure and draw whatever model goes by this name.
import numpy as np
import variants
from variants import changed, judge

STEEP = [[0, -14], [0.15, -8], [0.45, 7], [0.66, 20], [0.84, 33], [1, 44]]
if __name__ == "__main__":
    name, stride, frames, hip = sys.argv[1], float(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4])
    down = float(sys.argv[5]) if len(sys.argv) > 5 else 0.65
    c = changed(stride=stride, frames=frames, body__hip=hip, hind__lean=STEEP, hind__roots=[0.52, 1.10, 56])
    c["down"] = {"hind": down}
    n = len(allo.TAIL)
    c["tail"] = c["tail"] | {"swing": [[0.5 + 0.12 * i, 0.10 + 0.03 * i, 0.03 * (i + 1) + 0.002 * i * i] for i in range(n)]}
    judge(name, c)
