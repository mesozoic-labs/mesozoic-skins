"""Where a foot misses its print: distances from hip to root of the toes, and the angles of the joints there."""
import sys
import mujoco, numpy as np
import stick
from sculptkit import biped, rig
from table import WALK
from run import SOLE, HERE

bones = stick.bones(); model = rig.load(HERE / "one" / "stick.xml")
w = biped.Walk(model, bones, stick.NAMES, WALK, stick.skin(), SOLE)
print("ahead", w.c["hind"]["ahead"])
kept = []
def settle(goal, middle, rounds, say, told):
    path = w.way + w.carried(goal - w.way, middle[:, 2].mean()) - (middle[:, :2] - w.way)
    poses = None
    for i in range(3):
        poses, misses = w.poses(np.column_stack([path, w.height]), poses)
        push, middle = w.balance(poses)
        path = path + w.carried(goal - push, middle[:, 2].mean())
        print(told, i, misses, "off", np.abs(goal - push).max(0))
    return poses
w.settle = settle
poses = w()
d = mujoco.MjData(model)
names = [f"left_{j}" for j in stick.LEG.joints]
print("frame  share  hip-toe  hip x-toe x  " + " ".join(n[5:] for n in names))
down = w.courses["left_hind"][3]
for i in range(0, 48, 3):
    d.qpos[:] = poses[i]; mujoco.mj_kinematics(model, d)
    a, b, c = (d.xpos[model.body(f"left_{n}").id] for n in ("thigh", "toe_3", "foot"))
    goal = w.courses["left_hind"][0][i]
    print(f"{i:3d} {(w.t[i]) / 0.67:5.2f} {'down' if down[i] else 'air '} hip z {a[2]:.3f} reach {np.linalg.norm(a - b):.3f} hip to ankle {np.linalg.norm(a - c):.3f} (most {0.80 + 0.66:.2f}) x {b[0] - a[0]:6.3f}  ankle z {c[2]:.3f} miss {1000 * np.abs(b - goal).max() if down[i] else 0:5.1f} ", " ".join(f"{np.degrees(poses[i][model.joint(n).qposadr[0]]):6.1f}" for n in names))
