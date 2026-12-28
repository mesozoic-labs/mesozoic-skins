import sys, numpy as np
np.set_printoptions(linewidth=250, suppress=True, precision=2)
from sculptkit import biped, walk
from table import WALK
import allo
allo.MIDDLE = dict(zip("324", map(int, sys.argv[1].split(","))))
STEEP = [[0, -14], [0.15, -8], [0.45, 7], [0.66, 20], [0.84, 33], [1, 44]]
c = WALK["hind"] | {"lean": STEEP, "roots": [0.52, 1.10, 56]}
at = {n: np.array(b.at) for n, b in allo.bones().items()}; skin = allo.skin(); s0 = at["left_toe_3"]
foot = biped.Foot(allo.LEG, at, skin, c)
share = np.linspace(0.14, 1, 32); ahead, high, root, joints = foot(share); l = foot.lean(share)
print("share", share)
for (off, heights, first, last), toe in zip(foot.others, "24"):
    start, middle = at[f"left_toe_{toe}"], at[f"left_tip_{toe}"]; sole = walk.Sole(skin[f"tip_{toe}"], middle)
    x, z = biped._turned((start - s0)[[0, 2]], l); a = joints[f"toe_{toe}_bend"] + l; tip = a + joints[f"tip_{toe}_bend"]
    dx, dz = biped._turned((middle - start)[[0, 2]], a); rolled, up = sole(tip)
    over = 1000 * (high + z + dz - up); slip = 1000 * (ahead + x + dx - (middle - s0)[0] - rolled)
    print("toe", toe, "root high", 1000 * (high + z)); print("   first", np.degrees(a)); print("   last ", np.degrees(tip)); print("   over ", over); print("   slip ", slip)
    print("   table: heights", 1000 * heights[25:200:12]); print("          first", np.degrees(first[25:200:12])); print("          last ", np.degrees(last[25:200:12]))
