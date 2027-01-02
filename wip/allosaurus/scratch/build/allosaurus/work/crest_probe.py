"""Where skin and horn of the crests lie: y of the skin at some heights, and how high the skin reaches beside the horn."""
from quick import *
from adult import SPEC, head_frame
import head
f = animal.hide(1.0); h = head_frame().on(f)
c = SPEC["crests"]
outer = lambda x: np.interp(-x, *(np.array(c["outer"], float) * (-1, 1)).T)
edge = np.array(c["edge"], float)
print("   x  edge  outer(top)  skin y at z 270 280 288 292 296 300 304 | skin z over y outer-2, outer-8, outer-16, 40, 0")
for x in range(345, 165, -12):
    row = []
    for z in (270, 280, 288, 292, 296, 300, 304):
        try: row.append(h.trace([[x, 130, z]], (0, 1, 0), reach=60)[0][1])
        except Exception: row.append(np.nan)
    tops = []
    for y in (outer(x) - 2, outer(x) - 8, outer(x) - 16, 40, 0):
        try: tops.append(h.trace([[x, y, 330]], (0, 0, 1), reach=80)[0][2])
        except Exception: tops.append(np.nan)
    print(f"{x:4d} {np.interp(-x, -edge[:, 0], edge[:, 1]):6.0f} {outer(x):7.0f}   ", " ".join(f"{v:6.1f}" for v in row), " | ", " ".join(f"{v:6.1f}" for v in tops))
