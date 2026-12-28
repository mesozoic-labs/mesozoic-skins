"""The same walk with other numbers, judged by numbers."""
import copy, sys, time
import mujoco, numpy as np
import stick
from run import HERE, SOLE
from sculptkit import biped, rig
from table import WALK

def changed(**changes):
    c = copy.deepcopy(WALK)
    for path, value in changes.items():
        *way, last = path.split("__"); d = c
        for k in way: d = d[k]
        d[last] = value
    return c

def judge(name, c, leg=stick.LEG, save=True):
    from dataclasses import replace
    bones = stick.bones(); folder = HERE / name; folder.mkdir(exist_ok=True)
    rig.write_model(folder / "stick.xml", "stick", "A stick model for a trial.", bones)
    model = rig.load(folder / "stick.xml"); start = time.time(); said = []
    try:
        walk = biped.Walk(model, bones, replace(stick.NAMES, legs={"hind": leg}), c, stick.skin(), SOLE)
        poses = walk(say=said.append)
    except ValueError as e:
        print(f"{name:14} {e}"); return
    took = time.time() - start
    d = mujoco.MjData(model); ang, head, trunk = {"foot": [], "shin": [], "thigh": []}, [], []
    for q in poses:
        d.qpos[:] = q; mujoco.mj_kinematics(model, d)
        for a, b in (("foot", "toe_3"), ("shin", "foot"), ("thigh", "shin")):
            v = d.xpos[model.body(f"left_{b}").id] - d.xpos[model.body(f"left_{a}").id]
            ang[a].append(np.degrees(np.arctan2(v[0], -v[2])))
        s = model.body("skull").id
        head.append(d.xpos[s] + d.xmat[s].reshape(3, 3) @ (0.5, 0, -0.1)); trunk.append(d.xpos[1] + d.xmat[1].reshape(3, 3) @ (1.15, 0, 0.18))
    down = walk.courses["left_hind"][3]
    head, trunk = np.array(head), np.array(trunk)
    way = c["stride"] * c["strides"]
    def shake(x):
        x = np.vstack([x[-1:] - (way, 0, 0), x, x[:1] + (way, 0, 0)]); a = np.diff(x, 2, axis=0) * rig.FPS**2
        return np.sqrt((a**2).mean(0))
    ids = [j for j in range(model.njnt) if model.jnt_type[j] != mujoco.mjtJoint.mjJNT_FREE]
    around = np.vstack([poses[-1:], poses, poses[:1]])[:, model.jnt_qposadr[ids]]
    step, jerk = np.degrees(np.abs(np.diff(around, axis=0))).max(0), np.degrees(np.abs(np.diff(around, 2, axis=0))).max(0)
    knee = np.degrees(poses[:, model.joint("left_shin_knee").qposadr[0]]) + 60
    a = {k: np.array(v) for k, v in ang.items()}
    print(f"{name:14} {took:4.0f} s; foot from upright {a['foot'][down].min():4.0f}..{a['foot'][down].max():3.0f} down {a['foot'][~down].min():4.0f}..{a['foot'][~down].max():3.0f} air; shin air {a['shin'][~down].min():4.0f}; thigh {a['thigh'].min():3.0f}..{a['thigh'].max():3.0f}; knee bend {knee.min():3.0f}..{knee.max():3.0f}; "
          f"step {step.max():4.1f} {model.joint(ids[step.argmax()]).name}, change {jerk.max():4.1f} {model.joint(ids[jerk.argmax()]).name}; head {shake(head).round(2)} neck root {shake(trunk).round(2)} m/s2; {said[0].split(',')[0][:80]}")
    if save: np.savez(folder / "walk.npz", qpos=poses, push=rig.push(model, poses, (way, 0, 0), 1 / rig.FPS)[0], middle=walk.balance(poses)[1], goal=walk.push(0), **{f"low_{s}_{b}": np.zeros(len(poses)) for s in ("left", "right") for b in stick.skin()})
    return walk, poses

toes = lambda a, b: {f"{k}_{t}_bend": x for k, x in (("toe", a), ("tip", b)) for t in "324"}

def leg(*e):
    from dataclasses import replace
    return replace(stick.LEG, effort=e)

if __name__ == "__main__":
    import os
    if os.environ.get("STEEP"):
        lean = [[0, -15], [0.15, -8], [0.45, 7], [0.66, 20], [0.84, 33], [1, 44]]
        less = dict(hind__lean=lean, hind__roots=[0.52, 1.10, 56])
        bend0 = 48
        e = leg(2, 2, 2, 1, 1.5, 1, 0.6)
        judge("steep_24", changed(body__hip=1.42, **less), e)
        judge("steep_21", changed(body__hip=1.48, stride=2.1, frames=42, **less), e)
        judge("steep_20", changed(body__hip=1.51, stride=2.0, frames=42, **less), e)
    else:
        judge("ankle_15", changed(body__hip=1.52), leg(2, 2, 2, 1, 1.5, 1, 0.6))
        judge("ankle_20", changed(body__hip=1.52), leg(2, 2, 2, 1, 2.0, 1, 0.6))
        judge("ankle_30", changed(body__hip=1.52), leg(2, 2, 2, 1, 3.0, 1, 0.6))
        judge("lean_18", changed(body__hip=1.52, hind__lean=[[0, -18], [0.15, -10], [0.45, 7], [0.66, 22], [0.84, 38], [1, 54]]), leg(2, 2, 2, 1, 1.5, 1, 0.6))
