"""outward_trial.py FORM.npz FOLDER: how the way of the swinging foot and the least distance of the legs change with "outward"."""
import contextlib, io, sys
import numpy as np
import mujoco
from scipy.spatial import cKDTree
with contextlib.redirect_stdout(io.StringIO()):
    import walks as W
places = np.vstack([W.v, W.d["claws_v"] / 1000]); table = np.vstack([W.w, W.claws])
names = ("shin", "foot", "toe_3", "tip_3", "toe_2", "tip_2", "toe_4", "tip_4")
leg = {s: table[:, [W.column[f"{s}_{n}"] for n in names]].sum(1) > 0.6 for s in ("left", "right")}
low = places[:, 2] < 0.45
import copy
from sculptkit import biped
def walk_with(outward):
    c = copy.deepcopy(W.c); c["hind"]["outward"] = outward
    w = biped.Walk(W.model, W.B, W.NAMES, c, W.skin, 0.03)
    w.turns = {k: x for k, x in W.walked.turns.items()}
    return w, w(say=lambda *a: None)
for outward in (0.08, 0.09, 0.10, 0.105, 0.11, 0.115, 0.12):
    w, poses = walk_with(outward)
    aside = {}
    for side, sign in (("left", 1), ("right", -1)):
        foot, down = w.courses[f"{side}_hind"][0], w.courses[f"{side}_hind"][3]
        aside[side] = 1000 * sign * foot[:, 1]
    near = []
    for q in poses:
        a, b = (W.posed(places[leg[s] & low], table[leg[s] & low], q) for s in ("left", "right"))
        near.append(cKDTree(b).query(a)[0].min())
    near = 1000 * np.array(near)
    down = w.courses["left_hind"][3], w.courses["right_hind"][3]
    parts = []
    for side, on in zip(("left", "right"), down):
        # One number for each step in the air: how far aside the toes' base goes at most, and the least distance meanwhile.
        n = len(on); start = [i for i in range(n) if on[i - 1] and not on[i]]
        for i in start:
            some = [(i + k) % n for k in range(n) if not on[(i + np.arange(k + 1)) % n].any()]
            parts.append(f"{side[0]} {max(aside[side][some]):.0f}/{near[some].min():.0f}")
    print(f"outward {outward}: aside at most / least distance for each of the steps, mm:", "  ".join(parts))
