import sys
sys.path[:0] = ["/home/user/mesozoic-skins/allosaurus_fragilis/sculpt", "/home/user/mesozoic-skins/tools", "."]
import numpy as np, eyeball, feet
from sculptkit import scales, surface
made = eyeball.load("kept/foot.pkl"); m = made.mosaic
places, half, above = feet.toes()["III"]
own = np.flatnonzero(m.kind == 7); own = own[np.argsort(m.center[own][:, 0])]
d = surface.from_segments(m.center[own], places[:-2], places[1:-1])[0].min(1); own = own[d < 60]; own = own[abs(m.center[own][:, 1] - 197) < 30]
for k in own: print(k, m.center[k].round(1), "width", m.width[k].round(1), "longer", m.longer[k].round(2), "weight", m.weight[k].round(1), "size", m.size[k].round(1), "normal", m.normal[k].round(2), "way", m.way[k].round(2))
g = scales.Ground(made.wide, made.f, made.turned)
line = np.column_stack([np.linspace(200, 300, 60), np.linspace(198, 201, 60), np.linspace(120, 90, 60)])
at, n, _, near = g.foot(line)
felt = m.felt(at, made.skin.size[near]); q = scales.bent(at, felt); num, edge, sec, _ = m(q, n, m.near(q, others=5))
for i in range(0, 60): print(at[i].round(1), "no", num[i], "kind", m.kind[num[i]], "edge", edge[i].round(2), "next", sec[i], "kind", m.kind[sec[i]])
