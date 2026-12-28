"""Where the largest changes of a joint's step lie in the stride of a leg, counted from its landing."""
import sys, numpy as np
from pathlib import Path
out = Path(sys.argv[1]); d = np.load(out / "look.npz"); w = np.load(out / "walk.npz")
hinge = d["hinge"].tolist(); ang = d["ang"]; n = len(ang); F = int(d["frames"])
step = np.diff(np.vstack([ang, ang[:1]]), axis=0); acc = np.diff(np.vstack([step[-1:], step]), axis=0)
for side in ("left", "right"):
    down = w[f"down_{side}"]; land = np.flatnonzero(down & ~np.roll(down, 1)); lift = np.flatnonzero(~down & np.roll(down, 1))
    print(side, "lands at", land.tolist(), "lifts at", lift.tolist())
    for name in ("shin_knee", "foot_ankle", "thigh_swing"):
        j = hinge.index(f"{side}_{name}"); o = np.argsort(-np.abs(acc[:, j]))[:6]
        print("  ", name, [(int(i), int(min((i - land) % n)), round(float(acc[i, j]), 1)) for i in o], "(frame, frames after landing, change)")
        i0 = land[0]; idx = (np.arange(-18, 8) + i0) % n
        print("      angles round the landing:", ang[idx, j].round(1).tolist())
