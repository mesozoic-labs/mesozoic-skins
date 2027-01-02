import sys, time
sys.path[:0] = ["/home/user/mesozoic-skins/allosaurus_fragilis/sculpt", "/home/user/mesozoic-skins/tools", "."]
import numpy as np, eyeball
made = eyeball.load("kept/tail_base.pkl"); m = made.mosaic
p = made.wide[np.random.default_rng(0).integers(0, len(made.wide), 1000000)]; n = np.tile((0, 1.0, 0), (len(p), 1))
for k in (3, 5, 8, 12):
    t = time.time(); near = m.near(p, others=k); a = time.time() - t; t = time.time(); m(p, n, near); print(k, "near", round(a, 2), "own", round(time.time() - t, 2))
