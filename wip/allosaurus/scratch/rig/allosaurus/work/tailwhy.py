"""tailwhy.py NAME : where the up and down of the tail's end comes from: height of the hips, pitch, and each tail joint's own turn."""
import sys
sys.path.insert(0, "/tmp/claude-0/s/175075497205/scratchpad/rig/allosaurus/work")
from walked import *
q = np.load(R / f"build/{sys.argv[1]}.npz")["poses"]; model = model_of(skeleton.bodies()); data = mujoco.MjData(model)
names = [model.joint(j).name for j in range(1, model.njnt)]; tail = [i for i, n in enumerate(names) if n.startswith("tail")]; pitch = [i for i in tail if n_ends(names[i])] if False else [i for i in tail if names[i].endswith("pitch")]
def end(q):
    data.qpos[:] = q; mujoco.mj_kinematics(model, data); b = data.body("tail_11"); return b.xpos + b.xmat.reshape(3, 3) @ (-0.55, 0, 0)
z = np.array([end(x)[2] for x in q]); print("end of the tail, height", z.min().round(3), z.max().round(3), "frames", z.argmin(), z.argmax())
rest = q.copy(); rest[:, [7 + i for i in tail]] = 0; z0 = np.array([end(x)[2] for x in rest]); print("with a stiff tail", z0.min().round(3), z0.max().round(3))
body = np.array([rig_pitch(x) if False else np.degrees(np.arctan2(-(lambda m: m[2, 0])(R_(x[3:7])), 1)) for x in q]) if False else None
def turn(w):
    m = np.zeros(9); mujoco.mju_quat2Mat(m, w); return m.reshape(3, 3)
m = np.array([turn(x[3:7]) for x in q]); p = np.degrees(np.arcsin(-m[:, 2, 0])); print("pitch of the hips", p.min().round(2), p.max().round(2), "at", p.argmin(), p.argmax())
for i in pitch: a = np.degrees(q[:, 7 + i]); print(f"  {names[i]:14} {a.min():6.2f} {a.max():6.2f} mean {a.mean():6.2f}", "over a stride", np.round(a[36:72:4], 2))
print("height over a stride", np.round(z[36:72:3], 3)); print("stiff over a stride ", np.round(z0[36:72:3], 3))
