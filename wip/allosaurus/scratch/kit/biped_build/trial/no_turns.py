"""no_turns.py FORM.npz FOLDER: how near to the middle the knees come, with and without the courses in w.turns."""
import contextlib, io, sys
import numpy as np
import mujoco
import evidence_walk
if "--without" in sys.argv:
    sys.argv.remove("--without")
    evidence_walk.WAY = {}
with contextlib.redirect_stdout(io.StringIO()):
    import walks as W
away = []
for q in W.poses:
    W.data.qpos[:] = q; mujoco.mj_kinematics(W.model, W.data)
    away.append([abs(W.data.body(f"{side}_shin").xpos[1] - W.data.body("trunk").xpos[1]) for side in ("left", "right")])
print("knee from the middle of the hips, mm: least", round(1000 * np.min(away)), "most", round(1000 * np.max(away)), "; WAY", evidence_walk.WAY)
