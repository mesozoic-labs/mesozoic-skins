"""kinds.py PKL x0,x1,y0,y1,z0,z1: which kinds of scales lie in a box, how wide and where."""
import sys
sys.path[:0] = ["/home/user/mesozoic-skins/allosaurus_fragilis/sculpt", "/home/user/mesozoic-skins/tools", "."]
import numpy as np, eyeball
made = eyeball.load(sys.argv[1]); m = made.mosaic
b = np.array([float(k) for k in sys.argv[2].split(",")]).reshape(3, 2)
inside = ((m.center > b[:, 0]) & (m.center < b[:, 1])).all(1)
names = ["ordinary", "large", "lip", "rim", "brow", "band", "tail", "toe", "shield", "finger"]
for k in np.unique(m.kind):
    own = m.kind == k; here = own & inside
    print(f"{names[k]:9s} all {own.sum():6d}  in the box {here.sum():6d}", "" if not here.any() else f"width {np.percentile(m.width[here], [0, 50, 100]).round(1)} across {np.percentile(m.across[here], [5, 50, 95]).round(1)} longer {np.percentile(m.longer[here], [5, 50, 95]).round(2)}")
