"""The detailed measurements of run.py for the skeleton of the evidence. allo_run.py NAME STRIDE FRAMES HIP"""
import sys
import allo
sys.modules["stick"] = allo
import run
from allo_walk import STEEP
from variants import changed

name, stride, frames, hip = sys.argv[1], float(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4])
c = changed(stride=stride, frames=frames, body__hip=hip, hind__lean=STEEP, hind__roots=[0.52, 1.10, 56])
c["tail"] = c["tail"] | {"swing": [[0.5 + 0.12 * i, 0.10 + 0.03 * i, 0.03 * (i + 1) + 0.002 * i * i] for i in range(len(allo.TAIL))]}
run.WALK = c
sys.argv = [sys.argv[0], name]
run.main()

# What the pictures need, for a Python without numba.
import json
from pathlib import Path
leg, ends = allo._leg()
(Path(run.HERE) / name / "geometry.json").write_text(json.dumps({
    "stations": [[r["x"], r["top"], r["bottom"], r["half_width"]] for r in sorted(allo.BONES["body_stations"], key=lambda r: -r["x"])],
    "tail": allo.TAIL, "neck": allo.NECK, "snout": allo.BONES["main_numbers"]["snout_tip"],
    "leg": {k: v.tolist() for k, v in leg.items()}, "ends": {k: v.tolist() for k, v in ends.items()}}))
