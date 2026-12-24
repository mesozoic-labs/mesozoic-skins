"""Where the motor demand peaks: python torques.py  (run from the root of a checkout)"""
import mujoco, numpy as np
from examples.stegosaurus_stenops.build import MODEL_PATH
from examples.stegosaurus_stenops.walk import PERIOD, START, WalkController

m = mujoco.MjModel.from_xml_path(str(MODEL_PATH)); d = mujoco.MjData(m); mujoco.mj_forward(m, d)
c = WalkController(m); T, U, Q = [], [], []
for i in range(round(20 / m.opt.timestep)):
    c.step(d); T.append(d.time); U.append(d.ctrl.copy()); Q.append(d.qpos[7:].copy()); mujoco.mj_step(m, d)
T, U, Q = np.array(T), np.array(U), np.array(Q); lim = m.actuator_ctrlrange[:, 1]
for label, w in (("start, 0 to 4 s", T < 4), ("steady, 4 to 20 s", T >= 4)):
    print(label)
    for leg in ("lf", "rf", "lh", "rh"):
        row = []
        for j in ("roll", "pitch", "flex", "ankle"):
            a = m.actuator(f"{leg}_{j}").id; k = np.argmax(np.abs(U[w, a])); t = T[w][k]
            row.append(f"{j} {U[w, a][k]:+6.0f} N m ({abs(U[w, a][k]) / lim[a]:.0%}, t {t:.2f} s, cycle {(t - START) / PERIOD % 1:.2f})")
        print("  ", leg, "; ".join(row))
print("joint range used in 4 to 20 s, deg")
for j in range(1, m.njnt):
    a = m.jnt_qposadr[j] - 7; q = np.degrees(Q[T >= 4, a]); lo, hi = np.degrees(m.jnt_range[j])
    print(f"   {m.joint(j).name:13s} {q.min():+6.1f}..{q.max():+6.1f}   limit {lo:+6.1f}..{hi:+6.1f}   whole trial {np.degrees(Q[:, a]).min():+6.1f}..{np.degrees(Q[:, a]).max():+6.1f}")
