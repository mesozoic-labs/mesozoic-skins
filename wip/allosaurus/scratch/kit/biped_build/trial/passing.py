"""passing.py FORM.npz FOLDER: how close the two legs come to each other in the walk of walks.py, and how the head moves."""
import contextlib, io, sys
import mujoco, numpy as np
from scipy.spatial import cKDTree
with contextlib.redirect_stdout(io.StringIO()):
    import walks as W
poses = W.poses
places = np.vstack([W.v, W.d["claws_v"] / 1000]); table = np.vstack([W.w, W.claws])
leg = {s: (table[:, [W.column[f"{s}_{n}"] for n in ("shin", "foot", "toe_3", "tip_3", "toe_2", "tip_2", "toe_4", "tip_4")]].sum(1) > 0.6) for s in ("left", "right")}
near, parts, NAMES = [], [], list(W.B)
# The first toe is what sticks out inward over the other toes at the back of the foot.
FIRST = (np.abs(places[:, 1]) < 0.135) & (places[:, 2] > 0.09) & (places[:, 2] < 0.30) & (places[:, 0] < 0.13)
for i, q in enumerate(poses):
    a, b = (W.posed(places[leg[s]], table[leg[s]], q) for s in ("left", "right"))
    d, k = cKDTree(b).query(a)
    one, two = d.argmin(), k[d.argmin()]
    part = [NAMES[table[leg[s]][j].argmax()] + (" first toe" if FIRST[leg[s]][j] else "") for s, j in (("left", one), ("right", two))]
    near.append((d.min(), *a[one])), parts.append(" / ".join(part))
near = np.array(near)
order = np.argsort(near[:, 0])[:6]
print("closest the two legs come, mm:", [(int(i), round(1000 * near[i, 0]), "height", round(float(near[i, 3]), 2), parts[i]) for i in order])
print("   by parts:", {p: round(1000 * min(near[i, 0] for i in range(len(near)) if parts[i] == p)) for p in dict.fromkeys(sorted(parts, key=lambda p: min(near[i, 0] for i in range(len(near)) if parts[i] == p)))})
# The head: its way against an even walk, and its turns.
model, data = W.model, W.data
at, turned = [], []
for q in poses:
    data.qpos[:] = q; mujoco.mj_kinematics(model, data)
    at.append(data.body("skull").xpos.copy()); turned.append(data.body("skull").xmat.reshape(3, 3).copy())
at, turned = np.array(at), np.array(turned)
way = at - np.column_stack([W.walked.way, 0 * W.walked.t])
print("head: ahead", *(f"{name} {1000 * np.ptp(way[:, j]):.0f} mm" for j, name in enumerate(("to and fro", "aside", "up"))))
v = np.diff(np.vstack([way, way[:1] ]), axis=0) * 24
acc = np.diff(np.vstack([v, v[:1]]), axis=0) * 24
print(f"   fastest {np.linalg.norm(v, axis=1).max():.2f} m/s against an even walk, largest acceleration {np.linalg.norm(acc, axis=1).max():.2f} m/s2")
yaw, pitch = np.degrees(np.arctan2(turned[:, 1, 0], turned[:, 0, 0])), np.degrees(np.arcsin(-turned[:, 2, 0]))
print(f"   yaw {yaw.min():.1f} to {yaw.max():.1f}, pitch {pitch.min():.1f} to {pitch.max():.1f} degrees")
trunk = np.degrees(W.walked.angles)
print("   trunk yaw", trunk[:, 0].min().round(1), trunk[:, 0].max().round(1))
step = np.degrees(np.abs(np.diff(np.vstack([poses[:, 7:], poses[:1, 7:]]), axis=0)))
print("largest step over the seam of the loop, degrees:", step[-1].max().round(1), "elsewhere", step[:-1].max().round(1))
change = np.degrees(np.abs(np.diff(np.vstack([poses[:, 7:], poses[:2, 7:]]), 2, axis=0)))
names = [model.joint(j).name for j in range(1, model.njnt)]
top = np.argsort(-change.max(0))[:6]
print("largest change of a step from one frame to the next, degrees:", {names[j]: (round(float(change[:, j].max()), 1), int(change[:, j].argmax())) for j in top})
