"""Where the three jet lines of swim.py:62-66 stand against the centre of mass and the drag at 0.04 m/s. usage: jets.py REPO"""
import sys, os
repo = sys.argv[1]; sys.path.insert(0, repo); os.chdir(repo)
import mujoco, numpy as np
from examples.keuppia_levante.swim import load_swimmer
m = load_swimmer(); d = mujoco.MjData(m); mujoco.mj_forward(m, d)
com = 1000 * (d.body("mantle").subtree_com - d.body("mantle").xpos)
def line(axis, v=0.04):
    d = mujoco.MjData(m); d.qvel[axis] = v; mujoco.mj_forward(m, d)
    f, t = d.qfrc_fluid[:3], d.qfrc_fluid[3:6]; return 1000 * np.cross(f, t) / (f @ f)
ahead, side = line(0), line(1); f, l, u = (1000 * m.site(n).pos for n in ("jet_forward", "jet_lateral", "jet_vertical"))
print("centre of mass (crown frame, mm)", com.round(3))
print("forward tow: drag passes y, z =", ahead[1:].round(3), "| jet_forward y, z =", f[1:].round(3), "| share of the way from mass to drag:", ((f[1:] - com[1:]) / (ahead[1:] - com[1:])).round(3))
print("side tow: drag passes x, z =", side[[0, 2]].round(3), "| jet_lateral x, z =", l[[0, 2]].round(3), "| x ahead of the mass centre by", (l[0] - com[0]).round(2), "| z share", ((l[2] - com[2]) / (side[2] - com[2])).round(3))
print("jet_vertical x, y =", u[:2].round(3), "| off the mass centre by", (u[:2] - com[:2]).round(4))
