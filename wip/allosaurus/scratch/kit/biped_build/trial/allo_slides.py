"""When the tips of the side toes slide: for each frame of one step the way of the touching skin, and how high all is."""
import sys
import allo
sys.modules["stick"] = allo
import mujoco, numpy as np
from sculptkit import rig
name = sys.argv[1]
bones = allo.bones(); model = rig.load(f"{name}/stick.xml"); poses = np.load(f"{name}/walk.npz")["qpos"]
data, skin = mujoco.MjData(model), allo.skin(); at = {n: np.array(b.at) for n, b in bones.items()}
side, way = "left", 1
place = {}
for q in poses:
    data.qpos[:] = q; mujoco.mj_kinematics(model, data)
    for bone, v in skin.items():
        n = f"{side}_{bone}"; b = model.body(n).id
        place.setdefault(bone, []).append(data.xpos[b] + (v - at[n]) @ data.xmat[b].reshape(3, 3).T)
place = {k: np.array(x) for k, x in place.items()}
low = np.min([x[:, :, 2].min(1) for x in place.values()], 0)
start = 48  # the second step begins about here
print("frame lowest  " + "  ".join(f"{b:>13}" for b in place))
for i in range(start - 2, start + 36):
    if i + 1 >= len(poses): break
    row = []
    for bone, x in place.items():
        touch = (x[i, :, 2] < 3e-3) & (x[i + 1, :, 2] < 3e-3)
        move = 1000 * (x[i + 1] - x[i])[touch, :2].mean(0) if touch.any() else np.array((0, 0))
        row.append(f"{move[0]:5.1f} {move[1]:5.1f}" + (f"{touch.sum():3d}" if touch.any() else "  -"))
    print(f"{i:4d} {1000 * low[i]:6.1f}  " + "  ".join(row))
