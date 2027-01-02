"""python maps.py: the roof and the floor of the mouth from the tables alone, by x: middle, side, seam. Where they cross is a fault."""
import sys
import numpy as np
sys.path[:0] = ["/home/user/mesozoic-skins/tools", "/home/user/mesozoic-skins/allosaurus_fragilis/sculpt"]
import mouth
m = mouth.mouth()
x, y = m._axes()
inside, middle, half = m.maps[:3]
for a in (48, 52, 60, 70, 80, 90, 105, 120, 140, 160, 180, 200, 220, 240, 262, 300):
    i = np.abs(x - a).argmin(); k = np.flatnonzero(inside[i] > 0)
    if not len(k): print(a, "nothing inside"); continue
    at = [k[0], k[len(k) // 4], k[len(k) // 2], k[3 * len(k) // 4], k[max(-6, -len(k))], k[max(-3, -len(k))]]
    print(a, f"rim y {y[k[-1]]:.0f} seam {m._cheek(a)[0]:.0f}", " ".join(f"y{y[j]:.0f}: {middle[i, j] - half[i, j]:.0f}..{middle[i, j] + half[i, j]:.0f}" for j in at))
