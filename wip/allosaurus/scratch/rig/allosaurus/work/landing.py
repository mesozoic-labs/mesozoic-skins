"""landing.py NAME ... : the last pictures before the left foot lands, and the first after it."""
import sys
sys.path.insert(0, "/tmp/claude-0/s/175075497205/scratchpad/rig/allosaurus/work")
from bench import *
model = rig.load(R / "build/bones.xml"); data = mujoco.MjData(model); angle = lambda a, b: np.degrees(np.arctan2((b - a)[0], (a - b)[2]))
for name in sys.argv[1:]:
    q = np.load(R / f"build/{name}.npz")["poses"]; n = len(q); rows = []
    for k in range(25, 42):
        p = q[k % n].copy(); data.qpos[:] = p; mujoco.mj_kinematics(model, data); hip, knee, ankle, toe, tip = (data.body(f"left_{b}").xpos.copy() for b in ("thigh", "shin", "foot", "toe_3", "tip_3"))
        rows.append([toe[0], toe[1], toe[2], angle(hip, knee), angle(knee, ankle), angle(ankle, toe), ankle[2], ankle[0], knee[2]])
    a = np.array(rows); end = a[14, :3]; step = np.diff(a[:, :3], axis=0) * 1000
    print(name, "  frame | toe base: ahead of its print, aside, above it (mm) | way in this picture | thigh shank metatarsus | their change")
    for i, k in enumerate(range(25, 42)):
        d = (a[i, :3] - end) * 1000; s = step[i - 1] if i else np.zeros(3); c = a[i, 3:6] - a[i - 1, 3:6] if i else np.zeros(3)
        print(f"   {k:3d} | {d[0]:6.0f} {d[1]:5.0f} {d[2]:5.0f} | {s[0]:5.0f} {s[1]:5.0f} {s[2]:5.0f} | {a[i,3]:6.1f} {a[i,4]:6.1f} {a[i,5]:6.1f} | {c[0]:5.1f} {c[1]:5.1f} {c[2]:5.1f}")
