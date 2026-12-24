"""Recompute the numbers in the two Keuppia guides that no committed script prints. usage: doc_numbers.py REPO [trim]"""
import sys, os, time
repo = sys.argv[1]; sys.path.insert(0, repo); os.chdir(repo)
import mujoco, numpy as np
from examples.keuppia_levante.build import MODEL_PATH
from examples.keuppia_levante.validate import tension_command
from examples.keuppia_levante.swim import load_swimmer, apply_action, JET_N, NET_WEIGHT_FRACTION
from examples.shared.hydrodynamics import AddedMass

def tabletop(impratio=None):
    m = mujoco.MjModel.from_xml_path(str(MODEL_PATH))
    if impratio: m.opt.impratio = impratio
    d = mujoco.MjData(m); tip = d.site("arm0_tip"); line = d.tendon("line_A"); dt = m.opt.timestep
    marks = {round(t / dt): t for t in (0.5, 2.6, 6.0, 8.0, 20.0)}; got = {}; prev = None
    for step in range(1, round(20 / dt) + 1):
        d.ctrl[:] = tension_command(d.time); mujoco.mj_step(m, d)
        if step in marks:
            mujoco.mj_forward(m, d); got[marks[step]] = (tip.xpos.copy(), float(line.length[0]))
        if step == round(5.9 / dt): mujoco.mj_forward(m, d); prev = tip.xpos.copy()
    n = got[0.5][0]
    print(f"tabletop impratio {m.opt.impratio:g}: displacement {1000*np.linalg.norm(got[2.6][0]-n):.2f} mm, shortening {1000*(got[0.5][1]-got[2.6][1]):.3f} mm, return error at 6 s {1000*np.linalg.norm(got[6.0][0]-n):.2f}, 8 s {1000*np.linalg.norm(got[8.0][0]-n):.2f}, 20 s {1000*np.linalg.norm(got[20.0][0]-n):.2f} mm, tip speed 5.9-6 s {1000*np.linalg.norm(got[6.0][0]-prev)/0.1:.2f} mm/s")

def slow_release(peak=0.22, ramp=10.0):
    m = mujoco.MjModel.from_xml_path(str(MODEL_PATH)); m.opt.impratio = 1000
    d = mujoco.MjData(m); tip = d.site("arm0_tip"); dt = m.opt.timestep
    def f(t): return peak * (np.clip((t - 0.5) / ramp, 0, 1) - np.clip((t - 1.5 - ramp) / ramp, 0, 1))
    for step in range(1, round((2 * ramp + 4) / dt) + 1):
        d.ctrl[:] = (f(d.time), 0, 0); mujoco.mj_step(m, d)
        if step == round(0.5 / dt): mujoco.mj_forward(m, d); n = tip.xpos.copy()
        if step == round((1.2 + ramp) / dt): mujoco.mj_forward(m, d); top = tip.xpos.copy()
    mujoco.mj_forward(m, d)
    print(f"slow release from {peak} N over {ramp:g} s, impratio 1000: at the pull {1000*np.linalg.norm(top-n):.1f} mm, at rest {1000*np.linalg.norm(tip.xpos-n):.1f} mm from neutral")

def forward(action):
    m = load_swimmer(); d = mujoco.MjData(m); mujoco.mj_resetDataKeyframe(m, d, m.key("home").id)
    s = AddedMass(m); s.forward(d); b = d.body("mantle"); start = b.subtree_com.copy(); at = {}
    for k in range(1, round(10 / m.opt.timestep) + 1):
        apply_action(m, d, action, 0); s.step(d); t = k * m.opt.timestep
        if abs(t - round(t)) < 1e-9 and round(t) in (2, 4, 10):
            s.forward(d); at[round(t)] = (b.subtree_com - start, np.degrees(np.arccos(np.clip(b.xmat[8], -1, 1))))
    print(f"open water {action} at {m.opt.timestep} s: forward {at[4][0][0]:.4f} m in 4 s, mean speed 2-4 s {(at[4][0][0]-at[2][0][0])/2:.4f} m/s, at 10 s depth change {1000*at[10][0][2]:.1f} mm, tilt {at[10][1]:.1f} deg")

t0 = time.time(); tabletop(); tabletop(1000); slow_release()
m = load_swimmer(); trim = 9.81 * NET_WEIGHT_FRACTION * mujoco.mj_getTotalmass(m) / JET_N
print("trim action of this body", round(trim, 5)); forward([0.645, 0, 0.078, 0])
if abs(trim - 0.078) > 5e-4: forward([0.645, 0, round(trim, 3), 0])
print("wall", round(time.time() - t0, 1), "s")
