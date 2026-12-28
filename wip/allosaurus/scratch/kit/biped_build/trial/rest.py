"""Poses at rest of the stick model: is the weight where it should be, do the feet stand on the ground, and what does a
wrong request say?"""
import time
import mujoco, numpy as np
import stick
from run import HERE, SOLE, feet
from sculptkit import biped, rig
from table import WALK

bones, folder = stick.bones(), HERE / "rest"
folder.mkdir(exist_ok=True)
rig.write_model(folder / "stick.xml", "stick", "A stick model for a trial.", bones)
model = rig.load(folder / "stick.xml")
walk = biped.Walk(model, bones, stick.NAMES, WALK, stick.skin(), SOLE)
asked = {
    "even": {"feet": {"left_hind": (0, 0, 0, 0), "right_hind": (0, 0, 0, 0)}, "weight": 0.5, "push": 0.08, "lower": 0.0, "pitch": 0, "turns": {}},
    "stride": {"feet": {"left_hind": (0.25, -0.03, 8, -6), "right_hind": (-0.30, 0.0, 10, 22)}, "weight": 0.6, "push": 0.08, "lower": 0.05, "pitch": 3, "turns": {"skull_yaw": 15, "neck_1_pitch": 4}},
    "one leg": {"feet": {"left_hind": (0.1, -0.08, 5, 0), "right_hind": (-0.45, 0.0, 10, 45)}, "weight": 1.0, "push": 0.08, "lower": 0.05, "pitch": 0, "turns": {}},
}
poses = []
for name, c in asked.items():
    start = time.time(); pose = walk.still(c); poses.append(pose)
    low, _ = feet(model, [pose])
    d = mujoco.MjData(model); d.qpos[:] = pose; mujoco.mj_kinematics(model, d)
    roots = {s: d.xpos[model.body(f"{s}_toe_3").id].round(3) for s in ("left", "right")}
    print(f"{name}: {time.time() - start:.1f} s, center of mass {walk.center(pose).round(3)}, roots of the toes {roots}")
    print("   lowest in mm:", {k: round(1000 * float(v[0]), 1) for k, v in low.items()})
    rig.inside(model, [pose], [name], tell=False)
wrong = {"feet": {"left_hind": (0.9, 0, 0, 0), "right_hind": (-0.5, 0, 0, 0)}, "weight": 0.5, "push": 0.08, "lower": 0.0, "pitch": 0, "turns": {}}
try:
    walk.still(wrong)
except ValueError as e:
    print("a wrong request says:", e)
np.savez(folder / "walk.npz", qpos=np.array(poses))
