"""outward_look_2.py FORM.npz FOLDER: all joints of the left leg around the closest passing, for several values of "outward"."""
import contextlib, copy, io, sys
import numpy as np
import mujoco
with contextlib.redirect_stdout(io.StringIO()):
    import walks as W
from sculptkit import biped
JOINTS = ("thigh_swing", "thigh_spread", "thigh_turn", "shin_knee", "foot_ankle", "foot_tilt", "foot_turn")
for side in ("left", "right"):
    for j in JOINTS:
        print(side, j, np.degrees(W.model.joint(f"{side}_{j}").range).round(1).tolist(), end="; ")
print()
for outward in (0.10, 0.105, 0.11, 0.115):
    c = copy.deepcopy(W.c); c["hind"]["outward"] = outward
    w = biped.Walk(W.model, W.B, W.NAMES, c, W.skin, 0.03)
    w.turns = dict(W.walked.turns)
    poses = w(say=lambda *a: None)
    q = {f"{s}_{j}": np.degrees(poses[:, W.model.joint(f"{s}_{j}").qposadr[0]]) for s in ("left", "right") for j in JOINTS}
    jump = {k: float(np.abs(np.diff(np.r_[x, x[:1]])).max().round(1)) for k, x in q.items()}
    print("outward", outward, "largest steps", {k: v for k, v in jump.items() if "spread" in k or "turn" in k or "tilt" in k})
    for j in ("thigh_spread", "thigh_turn", "foot_tilt", "foot_turn"):
        print(f"   left_{j:12} frames 131 to 143 and 0 to 1:", " ".join(f"{x:6.1f}" for x in np.r_[q[f'left_{j}'][131:144], q[f'left_{j}'][:2]]))
