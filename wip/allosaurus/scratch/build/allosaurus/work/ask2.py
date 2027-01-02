import sys
sys.path[:0] = ["/home/user/mesozoic-skins/allosaurus_fragilis/sculpt", "/home/user/mesozoic-skins/tools"]
import numpy as np
import colors, eyeball
made = eyeball.load("kept/head2.pkl"); m = made.mosaic
c = colors.pattern(made.spots, made.share[m.vertex], m.chance, m.kind)
k = np.flatnonzero(m.kind == 5); k = k[np.argsort(-m.center[k, 0])]
print(len(k)); 
for i in k[:60:3]: print(np.round(m.center[i]), np.round(c[i], 3), "R/G %.3f G/B %.3f" % (c[i, 0] / c[i, 1], c[i, 1] / c[i, 2]), "h %.2f" % made.spots.height[i])
near = np.flatnonzero((np.abs(m.center[:, 0] - m.center[k[20], 0]) < 20) & (made.spots.height < 0.2))
print("around", np.round(c[near].mean(0), 3), np.round(c[near].std(0), 3))
