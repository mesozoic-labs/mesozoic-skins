"""look.py FOLDER: measure my stick walk and draw it: side and front at eight moments, and plots."""
import sys
from pathlib import Path
import mujoco
import numpy as np
import os
S = Path("/tmp/claude-0/s/175075497205/scratchpad")
sys.path.insert(0, os.environ.get("KIT", str(S / "kit/biped/tools")))
from sculptkit import rig
out = Path(sys.argv[1])
d = np.load(out / "walk.npz")
m = rig.load(out / "stick.xml"); data = mujoco.MjData(m)
q, places, table, t = d["poses"], d["places"], d["table"], d["t"]
names = rig.names(m); n = len(q); frames = n // round(d["along"] / d["stride"]); fps = rig.FPS
rest = {}
data.qpos[:] = m.qpos0; mujoco.mj_kinematics(m, data)
rest = data.xpos[1:].copy()
pos = np.empty((n, m.nbody - 1, 3)); mat = np.empty((n, m.nbody - 1, 3, 3))
for i, x in enumerate(q):
    data.qpos[:] = x; mujoco.mj_kinematics(m, data); pos[i] = data.xpos[1:]; mat[i] = data.xmat[1:].reshape(-1, 3, 3)
def skinned(side):
    p = places * (1, 1 if side == "left" else -1, 1); w = table
    ids = [names.index(x.replace("left_", f"{side}_")) for x in names]
    o = np.zeros((n, len(p), 3))
    for k in np.flatnonzero(w.sum(0)):
        b = ids[k]
        o += w[:, k][None, :, None] * (np.einsum("nij,pj->npi", mat[:, b], p - rest[b]) + pos[:, b][:, None])
    return o
push, mid = rig.push(m, q, (d["along"], 0, 0), 1 / fps)
at = {x: i for i, x in enumerate(names)}
print("FEET")
feet = {}
for side in ("left", "right"):
    p = skinned(side); down = d[f"down_{side}"]; feet[side] = p
    low = 1000 * p[..., 2].min(1)
    run = down & np.roll(down, -1)
    nxt = np.roll(p, -1, 0).copy(); nxt[-1] += (d["along"], 0, 0)
    move = 1000 * np.linalg.norm((nxt - p)[..., :2], axis=2)
    touch = (p[..., 2] < 1.5e-3) & (nxt[..., 2] < 1.5e-3) & run[:, None]
    by = {b: move[:, table[:, names.index(f"left_{b}")] == 1][touch[:, table[:, names.index(f"left_{b}")] == 1]] for b in ("foot", "toe_3", "tip_3", "toe_2", "tip_2", "toe_4", "tip_4")}
    print(f"{side}: lowest place while down {low[down].min():.2f} to {low[down].max():.2f} mm; in the air it reaches {low[~down].max():.0f} mm; slide of touching skin a frame: mean {move[touch].mean():.2f}, most {move[touch].max():.2f} mm")
    print("   most by bone:", {k: round(float(v.max()), 2) if len(v) else None for k, v in by.items()})
    # How far a place that touches wanders in one step in all
    starts = np.flatnonzero(down & ~np.roll(down, 1))
    for s0 in starts[:1]:
        idx = np.arange(s0, s0 + np.argmax(~np.roll(down, -s0)))
        pp = p[idx % n] + ((idx // n)[:, None, None] * (d["along"], 0, 0))
        far = []
        for j in range(pp.shape[1]):
            z = pp[:, j, 2] < 1.5e-3
            if z.sum() > 2:
                xy = pp[z, j, :2]; far.append(1000 * np.linalg.norm(xy - xy[0], axis=1).max())
        print(f"   in one step a touching place wanders {np.mean(far):.2f} mm on average, {np.max(far):.2f} at most")
        z = pp[..., 2]
        for b in ("toe_3", "tip_3", "toe_2", "tip_2", "toe_4", "tip_4"):
            own = table[:, names.index(f"left_{b}")] == 1
            print(f"   {b}: lowest place by tenths of the stand, mm:", (1000 * z[:, own].min(1))[np.linspace(0, len(idx) - 1, 11).astype(int)].round(1).tolist())
print("JOINTS")
hinge = [m.joint(j).name for j in range(1, m.njnt)]
ang = np.degrees(q[:, 7:]); step = np.diff(np.vstack([ang, ang[:1]]), axis=0); acc = np.diff(np.vstack([step[-1:], step]), axis=0)
o = np.argsort(-np.abs(step).max(0))[:8]
print("largest steps, degrees a frame:", {hinge[j]: round(float(np.abs(step[:, j]).max()), 1) for j in o})
o = np.argsort(-np.abs(acc).max(0))[:8]
print("largest changes of the step:", {hinge[j]: round(float(np.abs(acc[:, j]).max()), 1) for j in o})
r = np.degrees(m.jnt_range[1:]); room = np.minimum(ang - r[:, 0], r[:, 1] - ang).min(0); o = np.argsort(room)[:6]
print("least room to a limit:", {hinge[j]: round(float(room[j]), 1) for j in o})
print("BODY")
even = np.outer(t, (d["stride"], 0))
hip = pos[:, at["trunk"]]
print(f"hips {hip[:, 2].min():.3f} to {hip[:, 2].max():.3f} m high, sway {1000 * np.ptp(hip[:, 1]):.0f} mm; weight sways {1000 * np.ptp(mid[:, 1]):.0f} mm, up and down {1000 * np.ptp(mid[:, 2]):.0f} mm")
sk = pos[:, at["skull"]]; turned = mat[:, at["skull"]]
pitch = np.degrees(-np.arcsin(turned[:, 2, 0])); yaw = np.degrees(np.arctan2(turned[:, 1, 0], turned[:, 0, 0])); roll = np.degrees(np.arctan2(turned[:, 2, 1], turned[:, 2, 2]))
hs = sk - np.column_stack([even, np.zeros(n)])
print(f"head: aside {1000 * np.ptp(hs[:, 1]):.0f} mm, up {1000 * np.ptp(hs[:, 2]):.0f}, ahead {1000 * np.ptp(hs[:, 0]):.0f}; pitch {np.ptp(pitch):.1f}, yaw {np.ptp(yaw):.1f}, roll {np.ptp(roll):.1f} degrees")
def second(x, closed=0):
    e = np.vstack([x[-1:] - closed, x, x[:1] + closed]); return (e[2:] - 2 * e[1:-1] + e[:-2]) * fps**2
print(f"acceleration of the head: most {np.linalg.norm(second(sk, np.array((d['along'], 0, 0))), axis=1).max():.2f} m/s2, of the weight {np.linalg.norm(second(mid, np.array((d['along'], 0, 0))), axis=1).max():.2f}")
load = 1 + second(mid, np.array((d['along'], 0, 0)))[:, 2] / 9.81
print(f"the ground carries {load.min():.2f} to {load.max():.2f} of the weight")
print(f"push off its goal: {1000 * np.abs(push - d['goal']).max():.1f} mm")

ipos, par, bodymass = m.body_ipos[1:], m.body_parentid[1:] - 1, m.body_mass[1:]
np.savez(out / "look.npz", names=names, hinge=hinge, pos=pos, mat=mat, feet_left=feet["left"].astype(np.float32), feet_right=feet["right"].astype(np.float32), push=push, mid=mid, hip=hip, sk=sk, pitch=pitch, yaw=yaw, ang=ang, even=even, ipos=ipos, par=par, table=table.astype(np.float32), frames=frames, fps=fps)
import subprocess
subprocess.run([str(S / "labs-venv/bin/python"), str(Path(__file__).parent / "draw.py"), str(out)], check=True)
