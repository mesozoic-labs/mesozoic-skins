"""outward_look.py FORM.npz FOLDER: the frames around the closest passing, for two values of "outward"."""
import contextlib, copy, io, sys
import numpy as np
import mujoco
from scipy.spatial import cKDTree
with contextlib.redirect_stdout(io.StringIO()):
    import walks as W
from sculptkit import biped
places = np.vstack([W.v, W.d["claws_v"] / 1000]); table = np.vstack([W.w, W.claws])
names = ("shin", "foot", "toe_3", "tip_3", "toe_2", "tip_2", "toe_4", "tip_4")
leg = {s: (table[:, [W.column[f"{s}_{n}"] for n in names]].sum(1) > 0.6) & (places[:, 2] < 0.45) for s in ("left", "right")}
for outward in (0.105, 0.11):
    c = copy.deepcopy(W.c); c["hind"]["outward"] = outward
    w = biped.Walk(W.model, W.B, W.NAMES, c, W.skin, 0.03)
    w.turns = dict(W.walked.turns)
    poses = w(say=lambda *a: None)
    print("outward", outward)
    for i in range(133, 144):
        W.data.qpos[:] = poses[i]; mujoco.mj_kinematics(W.model, W.data)
        l, r = W.data.body("left_tip_2").xpos.copy(), W.data.body("right_foot").xpos.copy()
        a, b = (W.posed(places[leg[s]], table[leg[s]], poses[i]) for s in ("left", "right"))
        d, k = cKDTree(b).query(a)
        one = d.argmin()
        q = {n: float(np.degrees(poses[i][W.model.joint(n).qposadr[0]]).round(1)) for n in ("left_foot_ankle", "left_toe_2_bend", "left_tip_2_bend", "left_toe_2_turn", "left_shin_knee")}
        print(f"  frame {i}: tip of left II at {(1000 * l).round().tolist()}, right ankle {(1000 * r).round().tolist()}, least {1000 * d.min():.0f} mm at {(1000 * a[one]).round().tolist()} against {(1000 * b[k[one]]).round().tolist()}; {q}")
