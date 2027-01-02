"""How far the lines of the rows lie from the skin of the whole animal."""
import sys
sys.path[:0] = ["/home/user/mesozoic-skins/allosaurus_fragilis/sculpt", "/home/user/mesozoic-skins/tools", "."]
import numpy as np, rows
from sculptkit import scales, surface
d = np.load("../form/form.npz"); v, f = d["hide_v"].astype(float), d["hide_f"]
g = scales.Ground(v, f, surface.normals(v, f))
keep, rows.ELSEWHERE = rows.ELSEWHERE, 1e9
old = rows._row
def spy(ground, line, c, rng, kind):
    placed, ahead = old(ground, line, c, rng, kind)
    from sculptkit import layout
    gap = np.linalg.norm(ground.foot(line)[0] - line, axis=1)
    print("kind", kind, "plates", len(placed.place), "from", line[0].round(0), "to", line[-1].round(0), "gap to the skin", gap.round(0).tolist() if len(gap) < 24 else np.percentile(gap, [0, 50, 90, 100]).round(0).tolist())
    return placed, ahead
rows._row = spy
rows._limb_rows(g); rows._bands(g); rows._under_the_tail(g); rows._head_rows(g, lambda p: p)
