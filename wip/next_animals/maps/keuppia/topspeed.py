"""Forward tow drag in the rest pose, and the speed at which it equals the whole jet budget. usage: topspeed.py REPO"""
import sys, os
repo = sys.argv[1]; sys.path.insert(0, repo); os.chdir(repo)
import mujoco, numpy as np
from examples.keuppia_levante.swim import load_swimmer, JET_N
m = load_swimmer()
def drag(v, axis=0):
    d = mujoco.MjData(m); d.qvel[axis] = v; mujoco.mj_forward(m, d); return -d.qfrc_fluid[axis]
for v in (.02, .04, .05): print(f"{v} m/s: x {1000*drag(v):.3f} mN  y {1000*drag(v,1):.3f}  z {1000*drag(v,2):.3f}")
lo, hi = 0.0, 1.0
for _ in range(50):
    mid = (lo + hi) / 2; lo, hi = (mid, hi) if drag(mid) < JET_N else (lo, mid)
print(f"drag along +x equals {JET_N*1000:.0f} mN at {lo:.4f} m/s; 0.04 m/s is {0.04/lo:.0%} of it")
