"""The three jet lines of examples/keuppia_levante/swim.py:62-66 for the body in a checkout, by the rule of OPEN_WATER.md:54-58.

usage: setjets.py REPO [--write]     without --write it only prints the lines
Forward: between the resting centre of mass and the centre of drag at 0.04 m/s, at the present shares (55% of the way in y, 30% in z).
Lateral: x stays (41 mm ahead of the present mass centre, a choice), y 0, z the height of the side drag. Vertical: x, y of the mass centre.
The sites have no mass, so one pass is enough.
"""
import sys, os, re, pathlib
repo = os.path.abspath(sys.argv[1]); sys.path.insert(0, repo); os.chdir(repo)
import mujoco, numpy as np
from examples.keuppia_levante.swim import load_swimmer
m = load_swimmer(); d = mujoco.MjData(m); mujoco.mj_forward(m, d)
com = d.body("mantle").subtree_com - d.body("mantle").xpos
def line(axis, v=0.04):
    d = mujoco.MjData(m); d.qvel[axis] = v; mujoco.mj_forward(m, d)
    f, t = d.qfrc_fluid[:3], d.qfrc_fluid[3:6]; return np.cross(f, t) / (f @ f)
ahead, side = line(0), line(1); share = np.array([0.549, 0.300])
fwd = com[1:] + share * (ahead[1:] - com[1:])
def text(*v): return " ".join((f"{x:.6f}".rstrip("0").rstrip(".").replace("-0.", "-.").replace("0.", ".", 1) if abs(x) > 5e-7 else "0") for x in v)
new = [text(-.018, *fwd.round(4)), text(-.005, 0, round(side[2], 5)), text(*com[:2].round(6), 0)]
p = pathlib.Path(repo) / "examples/keuppia_levante/swim.py"; s = p.read_text()
old = re.findall(r'\("[01] [01] [01]", "([^"]+)"\)', s); assert len(old) == 3, old
for a, b in zip(old, new): print(f"{a:26s} -> {b}")
print("torque along a full diagonal thrust (test_keuppia_hydrodynamics.py:51 wants > 0.3):", round(1000 * 0.0075 * (-.005 - com[0]), 4), "mN m")
if "--write" in sys.argv:
    for a, b in zip(old, new): assert s.count(f'"{a}"') == 1; s = s.replace(f'"{a}"', f'"{b}"')
    p.write_text(s); print("written", p)
