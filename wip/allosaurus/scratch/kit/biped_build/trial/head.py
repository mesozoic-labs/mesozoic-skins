"""Does the table say how much the head takes back? From a head that goes along with the body to one held still."""
import mujoco, numpy as np
import stick
from run import HERE, SOLE
from sculptkit import biped, rig
from table import WALK

bones = stick.bones(); model = rig.load(HERE / "one" / "stick.xml"); d = mujoco.MjData(model)
way = WALK["stride"] * WALK["strides"]
for name, turns, steady, nod in (("goes along", 0, (0, 0), 0), ("half", 0.5, (0.5, 0.5), 0), ("trial", 0.6, (0.4, 0.5), 1.2), ("all taken back", 1, (1, 1), 0)):
    c = WALK | {"body": WALK["body"] | {"hip": 1.52}, "head": {"look": 0, "nod": [nod, 0.2], "neck_nods": 0.6, "steady": steady, "turns": turns}}
    walk = biped.Walk(model, bones, stick.NAMES, c, stick.skin(), SOLE)
    poses = walk(rounds=4, say=lambda _: None)
    rows = []
    for q in poses:
        d.qpos[:] = q; mujoco.mj_kinematics(model, d)
        s = model.body("skull").id; m = d.xmat[s].reshape(3, 3)
        rows.append((*d.xpos[s], *(d.xpos[1] + d.xmat[1].reshape(3, 3) @ (1.15, 0, 0.18)), np.degrees(np.arctan2(m[1, 0], m[0, 0])), np.degrees(-np.arcsin(m[2, 0])), np.degrees(np.arctan2(m[2, 1], m[2, 2]))))
    r = np.array(rows); r[:, [0, 3]] -= np.linspace(0, way, len(r), endpoint=False)[:, None]
    spread = np.ptp(r, axis=0)
    print(f"{name:15} head goes aside {1000 * spread[1]:4.0f} mm, up {1000 * spread[2]:3.0f}; root of the neck {1000 * spread[4]:4.0f}, {1000 * spread[5]:3.0f}; head turns {spread[6]:.1f} yaw {spread[7]:.1f} pitch {spread[8]:.1f} roll degrees in all")
