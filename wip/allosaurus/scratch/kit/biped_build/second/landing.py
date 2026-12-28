"""Speed of a foot round its landing and its take-off, in the world, m/s: the root of the middle toe and the lowest skin."""
import sys, numpy as np
from pathlib import Path
out = Path(sys.argv[1]); d = np.load(out / "look.npz"); w = np.load(out / "walk.npz")
names = d["names"].tolist(); pos = d["pos"]; n = len(pos); along = float(w["along"]); fps = int(d["fps"])
for side in ("left",):
    down = w[f"down_{side}"]; land = np.flatnonzero(down & ~np.roll(down, 1)); lift = np.flatnonzero(~down & np.roll(down, 1))
    p = pos[:, names.index(f"{side}_toe_3")]; q = pos[:, names.index(f"{side}_foot")]
    skin = d[f"feet_{side}"]; low = skin[..., 2].min(1)
    def speed(x):
        nxt = np.roll(x, -1, 0).copy(); nxt[-1] += (along, 0, 0); return (nxt - x) * fps
    a, b = speed(p), speed(q)
    print("frames a stride", d["frames"], "even speed", round(along / n * fps, 2), "m/s")
    for l in land[:2]:
        i = (np.arange(-12, 5) + l) % n
        print(f"landing at frame {l}, frames {-12} to 4 around it")
        print("   toe root ahead m/s ", a[i, 0].round(2).tolist())
        print("   toe root up m/s    ", a[i, 2].round(2).tolist())
        print("   ankle ahead m/s    ", b[i, 0].round(2).tolist())
        print("   ankle up m/s       ", b[i, 2].round(2).tolist())
        print("   lowest skin mm     ", (1000 * low[i]).round(1).tolist())
        print("   toe root height mm ", (1000 * p[i, 2]).round(0).tolist())
        print("   toe root before its place, mm", (1000 * ((p[i, 0] - p[l, 0] + along / 2) % along - along / 2)).round(0).tolist())
    for l in lift[:1]:
        i = (np.arange(-8, 10) + l) % n
        print(f"take-off at frame {l}, frames -8 to 9 around it")
        print("   toe root ahead m/s ", a[i, 0].round(2).tolist())
        print("   toe root up m/s    ", a[i, 2].round(2).tolist())
        print("   lowest skin mm     ", (1000 * low[i]).round(1).tolist())
