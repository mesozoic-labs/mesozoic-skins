"""prints_trial.py WALK_FOLDER OUT.png: the prints of the Allosaurus in mud, with mud.Prints and circles of its own, and when
tracks.landings() lets a foot of the walk of walks.py come down. WALK_FOLDER is that of walks.py."""
import json, os, sys
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
from pathlib import Path
import mujoco
import numpy as np
from PIL import Image, ImageDraw
S = Path("/tmp/claude-0/s/175075497205/scratchpad")
sys.path[:0] = [os.environ.get("KIT", str(S / "kit/biped/tools"))]
from sculptkit import mud, rig, tracks

from pack import TOES
PADS = np.load(f"{sys.argv[1]}/walk.npz")["pads"]  # Of form.py: middle, half the length and width in mm, direction.
rows, outlines = [], []
for x, y, long, wide, turn in PADS:  # Two circles for each pad, along its longer axis, and a small one at each claw's tip.
    ahead, side = np.array((np.cos(turn), np.sin(turn))), np.array((-np.sin(turn), np.cos(turn)))
    way, (more, less) = (ahead, (long, wide)) if long > wide else (side, (wide, long))
    r = 1.04 * less
    for sign in (1, -1):
        rows.append((*((x, y) + sign * max(more - r, 0) * way), r))
    around = np.linspace(0, 2 * np.pi, 60)[:, None]
    outlines.append((x, y) + np.cos(around) * long * ahead + np.sin(around) * wide * side)
for name in ("II", "III", "IV"):
    c, tip = (1000 * np.array(TOES[name][k]["centre"][:2]) for k in (-2, -1))
    rows += [(*(tip - 14 * (tip - c) / np.linalg.norm(tip - c)), 9.0)]
left = np.array(rows) / 1000
feet = {"left_toe_3": left, "right_toe_3": left * (1, -1, 1)}
prints = mud.Prints(feet, 2.0, -0.012, 0.7, 0.8)
x, y = np.linspace(-0.25, 0.55, 800), np.linspace(-0.02, 0.45, 470)
a, b = np.meshgrid(x, y, indexing="ij")
high, clear, _ = prints(a.ravel(), b.ravel(), [(left, 0)])
inside = clear.reshape(a.shape) < 0.5
area = lambda q: abs((q[:, 0] * np.roll(q[:, 1], -1) - np.roll(q[:, 0], -1) * q[:, 1]).sum()) / 2e6
print(f"print {1000 * np.ptp(a[inside]):.0f} x {1000 * np.ptp(b[inside]):.0f} mm and {inside.sum() * (x[1] - x[0]) * (y[1] - y[0]):.4f} m2, its pads {max(np.ptp(np.vstack(outlines), axis=0)):.0f} x {min(np.ptp(np.vstack(outlines), axis=0)):.0f} mm and {sum(area(q) for q in outlines):.4f} m2")
z = high.reshape(a.shape)
image = Image.fromarray(np.clip(128 + 108 * np.gradient(z, x[1] - x[0], axis=0) + 1500 * z, 0, 255).astype(np.uint8).T[::-1]).convert("RGB")
draw = ImageDraw.Draw(image)
for outline in outlines:
    px = [((u - x[0]) / (x[1] - x[0]), len(y) - 1 - (w - y[0]) / (y[1] - y[0])) for u, w in outline / 1000]
    draw.line(px + px[:1], fill=(220, 40, 30), width=2)
image.save(sys.argv[2])

# When does the ground take a print? The bone of the leading toe lies flat longest.
model = rig.load(f"{sys.argv[1]}/allo.xml")
data, poses = mujoco.MjData(model), np.load(f"{sys.argv[1]}/walk.npz")["qpos"]
names = [model.body(i).name for i in range(1, model.nbody)]
place, turn = [], []
for q in poses:
    data.qpos[:] = q
    mujoco.mj_kinematics(model, data)
    place.append(data.xpos[1:].copy()), turn.append(data.xquat[1:].copy())
data.qpos[:] = model.qpos0
mujoco.mj_kinematics(model, data)
meta = {"bodies": names, "parents": [int(model.body_parentid[i]) - 1 for i in range(1, model.nbody)]}
table = {"motion_pos": np.array(place), "motion_quat": np.array(turn), "body_pos": data.xpos[1:].copy()}
steps = tracks.landings(meta, table, ("left_toe_3", "right_toe_3"))
print(f"{len(steps)} steps, two of them before the walk begins:", [(s.foot[:5], round(float(s.way), 2), round(float(s.shift[0]), 2), round(float(np.degrees(s.turn)), 1)) for s in steps])
