"""Constant trim thrust on the resting swimmer for 10 s, with the jet line as written and moved through the centre of mass. usage: trim.py REPO"""
import sys, os
repo = sys.argv[1]; sys.path.insert(0, repo); os.chdir(repo)
import mujoco, numpy as np
from examples.keuppia_levante.swim import load_swimmer, JET_N, NET_WEIGHT_FRACTION, apply_action
from examples.shared.hydrodynamics import AddedMass
def run(m, action, seconds=10.0):
    d = mujoco.MjData(m); mujoco.mj_resetDataKeyframe(m, d, m.key("home").id)
    s = AddedMass(m); s.forward(d); b = d.body("mantle"); start = b.subtree_com.copy(); out = []
    for k in range(round(seconds / 0.01)):
        apply_action(m, d, action, k)
        for _ in range(round(0.01 / m.opt.timestep)): s.step(d)
        if (k + 1) % 250 == 0:
            s.forward(d); mm = 1000 * (b.subtree_com - start); tilt = np.degrees(np.arccos(np.clip(b.xmat[8], -1, 1)))
            out.append(f"{(k+1)*0.01:4.1f}s dz {mm[2]:+7.2f} mm drift {np.hypot(*mm[:2]):6.2f} mm tilt {tilt:5.2f} deg")
    return out
m = load_swimmer(); m.opt.timestep = 0.002
g = -m.opt.gravity[2]; trim = g * NET_WEIGHT_FRACTION * mujoco.mj_getTotalmass(m) / JET_N
d = mujoco.MjData(m); mujoco.mj_forward(m, d); com = d.body("mantle").subtree_com - d.body("mantle").xpos
print("trim", trim, "COM mm", 1000 * com, "jet_vertical mm", 1000 * m.site("jet_vertical").pos)
print("zero action   ", *run(m, [0, 0, 0, 0]), sep="\n   ")
print("trim, as coded", *run(m, [0, 0, trim, 0]), sep="\n   ")
m.site("jet_vertical").pos[:2] = com[:2]
print("trim, through the COM", *run(m, [0, 0, trim, 0]), sep="\n   ")
