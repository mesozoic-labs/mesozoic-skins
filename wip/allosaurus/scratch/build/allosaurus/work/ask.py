import pickle, sys
sys.path[:0] = ["/home/user/mesozoic-skins/allosaurus_fragilis/sculpt", "/home/user/mesozoic-skins/tools"]
import numpy as np
import colors, regions
from sculptkit.pattern import noise, shade
from sculptkit.surface import step
made = pickle.load(open("kept/head.pkl", "rb"))
q, m = made.places, made.mosaic
near = np.flatnonzero((np.abs(q.x - 1900) < 25) & (q.side > 0))
near = near[np.argsort(-q.height[near])][::max(len(near) // 14, 1)]
c = colors.C["heights"]
for i in near: print(np.round(q.p[i]), "h", round(float(q.height[i]), 3), "neck", round(float(q.neck[i]), 3), "tail", round(float(q.tail[i]), 3))
k = np.flatnonzero((np.abs(m.center[:, 0] - 1900) < 15) & (m.center[:, 1] > 0))
k = k[np.argsort(-m.center[k, 2])][::max(len(k) // 14, 1)]
Q = regions.Places(m.center[k], m.normal[k])
P = Q.there
a = colors._ground(Q, P); print("ground\n", np.round(a, 2), np.round(Q.height, 2))
b = colors._bars(Q, a.copy(), P, m.chance[k]); print("bars\n", np.round(b, 2))
d = colors._tail(Q, b.copy(), P, m.chance[k]); print("tail\n", np.round(d, 2))
e = colors._limbs(Q, d.copy(), made.share[m.vertex[k]], P, m.chance[k]); print("limbs\n", np.round(e, 2))
