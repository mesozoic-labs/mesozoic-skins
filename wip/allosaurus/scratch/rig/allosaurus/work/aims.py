"""aims.py NAME : where hips, chest and head point in the walk (yaw, pitch, roll in degrees), and the way of the head."""
import sys
sys.path.insert(0, "/tmp/claude-0/s/175075497205/scratchpad/rig/allosaurus/work")
from walked import *
q = np.load(R / f"build/{sys.argv[1]}.npz")["poses"]; model = model_of(skeleton.bodies()); data = mujoco.MjData(model); rows = {n: [] for n in ("trunk", "back_3", "neck_3", "skull", "tail_4", "tail_8")}; place = {n: [] for n in rows}
for x in q:
    data.qpos[:] = x; mujoco.mj_kinematics(model, data)
    for n in rows:
        m = data.body(n).xmat.reshape(3, 3); rows[n].append([np.degrees(np.arctan2(m[1, 0], m[0, 0])), np.degrees(np.arcsin(-m[2, 0])), np.degrees(np.arctan2(m[2, 1], m[2, 2]))]); place[n].append(data.body(n).xpos.copy())
t = np.arange(len(q)) / 36
def fast(x, k):  # size and time of the largest of the part that comes k times a stride
    f = 2 * np.fft.rfft(x)[4 * k] / len(x); return abs(f), (-np.angle(f) / (2 * np.pi) / k) % (1 / k) * 100
for n, x in rows.items():
    x = np.array(x); p = np.array(place[n]); p[:, 0] -= 2.0 * t
    print(f"{n:8} yaw {x[:, 0].min():6.2f} {x[:, 0].max():6.2f} (once a stride +-{fast(x[:, 0], 1)[0]:.2f} at {fast(x[:, 0], 1)[1]:3.0f} %)  pitch {x[:, 1].min():6.2f} {x[:, 1].max():6.2f} (twice +-{fast(x[:, 1], 2)[0]:.2f} at {fast(x[:, 1], 2)[1]:3.0f} %)  roll {x[:, 2].min():5.2f} {x[:, 2].max():5.2f} (once +-{fast(x[:, 2], 1)[0]:.2f})"
          f"  way x {1000 * np.ptp(p[:, 0]):3.0f} y {1000 * np.ptp(p[:, 1]):3.0f} (once +-{1000 * fast(p[:, 1], 1)[0]:.0f} at {fast(p[:, 1], 1)[1]:.0f} %) z {1000 * np.ptp(p[:, 2]):3.0f} (twice +-{1000 * fast(p[:, 2], 2)[0]:.0f} at {fast(p[:, 2], 2)[1]:.0f} %)")
