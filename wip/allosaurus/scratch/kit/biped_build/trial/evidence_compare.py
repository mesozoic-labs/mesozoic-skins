"""evidence_compare.py FOLDER: the legs of walks.py against the table of the evidence, the mean of all strides."""
import sys
import mujoco
import numpy as np
from sculptkit import rig
from evidence_walk import WALK
from pack import STRIDE as R
col = {n: i for i, n in enumerate(R["columns"])}
T = np.array(R["rows"], float)
model = rig.load(f"{sys.argv[1]}/allo.xml")
data, poses = mujoco.MjData(model), np.load(f"{sys.argv[1]}/walk.npz")["qpos"]
frames, strides = len(poses) // WALK["strides"], WALK["strides"]
def at(name): return data.body(name).xpos.copy()
def angle(a, b): return np.degrees(np.arctan2((b - a)[0], (a - b)[2]))  # Lower end ahead of the upper end is more than 0.
out = {}
for side, late, way in (("left", 0, 1), ("right", 0.5, -1)):
    for i, q in enumerate(poses):
        data.qpos[:] = q
        mujoco.mj_kinematics(model, data)
        hip, knee, ankle, toe = (at(f"{side}_{n}") for n in ("thigh", "shin", "foot", "toe_3"))
        thigh, shank, foot = angle(hip, knee), angle(knee, ankle), angle(ankle, toe)
        middle = 0.0
        row = [thigh, shank, foot, thigh - shank, foot - shank, hip[2], toe[2], toe[0] - hip[0], way * toe[1], way * knee[1], way * ankle[1]]
        out.setdefault(round(((i / frames) - late) % 1 * frames), []).append(row)
names = ["thigh from vertical", "shank from vertical", "metatarsus from vertical", "knee bend", "ankle bend", "hip joint height m", "toe base height m", "toe base ahead of the hips m", "toe base beside the middle line m", "knee beside the middle line m", "ankle beside the middle line m"]
share = np.array(sorted(out)) / frames
mean = np.array([np.mean(out[k], 0) for k in sorted(out)])
SHOW = np.arange(0.7, 1.001, 0.05) if "air" in sys.argv else np.arange(0, 1, 0.1)
print("percent of stride:", *(f"{100 * s:6.0f}" for s in SHOW))
for j, name in enumerate(names):
    mine = np.interp(SHOW, share, mean[:, j], period=1)
    theirs = np.interp(SHOW, T[:, 0] / 100, T[:, col[name]])
    k, digits = (1, 1) if j < 5 else (1000, 0)
    if j == 9 or j == 10 or j == 8:
        pass
    print(f"{name[:33]:34}mine  ", *(f"{k * x:6.{digits}f}" for x in mine))
    print(f"{'':34}theirs", *(f"{k * x:6.{digits}f}" for x in theirs))
down = share <= 0.7
for j, name in enumerate(names):
    theirs = np.interp(share, T[:, 0] / 100, T[:, col[name]])
    off = mean[:, j] - theirs
    k = 1 if j < 5 else 1000
    print(f"{name:36} down: mean {k * off[down].mean():6.1f}, largest {k * np.abs(off[down]).max():6.1f}   air: mean {k * off[~down].mean():6.1f}, largest {k * np.abs(off[~down]).max():6.1f}")
