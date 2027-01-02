"""strides.py NAME : for each step the distance of the foot from the hips at landing and take-off, and the thigh's farthest angle."""
import sys
sys.path.insert(0, "/tmp/claude-0/s/175075497205/scratchpad/rig/allosaurus/work")
from walked import *
q = np.load(R / f"build/{sys.argv[1]}.npz")["poses"]; model = model_of(skeleton.bodies()); data = mujoco.MjData(model); row = []
for x in q:
    data.qpos[:] = x; mujoco.mj_kinematics(model, data); at = lambda n: data.body(n).xpos.copy()
    row.append([*(at(f"{s}_{n}") for s in ("left", "right") for n in ("thigh", "shin", "toe_3")), at("trunk")])
p = np.array(row); ang = lambda a, b: np.degrees(np.arctan2(b[:, 0] - a[:, 0], a[:, 2] - b[:, 2]))
for k, s in enumerate(("left", "right")):
    thigh, hip, toe = ang(p[:, 3 * k], p[:, 3 * k + 1]), p[:, 3 * k], p[:, 3 * k + 2]; first = 18 * k
    for n in range(4):
        land, off = first + 36 * n, first + 36 * n + 25; span = np.arange(first + 36 * n, first + 36 * n + 36)
        x = lambda i: (toe[i % 144, 0] + (8 if i >= 144 else 0)) - (hip[i % 144, 0] + (8 if i >= 144 else 0))
        a = thigh[span % 144]; print(f"{s:5} {n}: lands {1000 * x(land):4.0f} mm ahead, leaves {-1000 * x(off):4.0f} behind; thigh least {a.min():5.1f} at {100 * a.argmin() / 36:3.0f} %, at take-off {a[25]:5.1f}, most {a.max():5.1f}; print {1000 * toe[(land + 8) % 144, 1]:5.0f} beside")
drift = p[:, 6, 0] - np.arange(144) * 8 / 144; print("body against an even course, mm, every 9 frames", np.round(1000 * (drift - drift.mean())[::9]).astype(int))
