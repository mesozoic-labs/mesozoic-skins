"""Which plates of the rows each region and each image keeps."""
import sys
sys.path[:0] = ["/home/user/mesozoic-skins/allosaurus_fragilis/sculpt", "/home/user/mesozoic-skins/tools", "."]
import numpy as np, rows, charts
from sculptkit import scales, surface
d = np.load("../form/form.npz"); v, f = d["hide_v"].astype(float), d["hide_f"]; n = surface.normals(v, f); mid = v[f].mean(1)
def count(name, keep):
    used, c = np.unique(f[keep], return_inverse=True); g = scales.Ground(v[used], c.reshape(-1, 3), n[used]); out = {}
    for placed, _ in rows._head_rows(g, lambda p: p) + rows._bands(g) + rows._under_the_tail(g) + rows._limb_rows(g):
        for k in placed.kind: out[k] = out.get(k, 0) + 1
    print(name, {int(k): c for k, c in sorted(out.items())}, flush=True)
count("whole", np.ones(len(f), bool))
count("head", charts.close_by(mid, 14.0)); count("body", ~charts.close_by(mid, -14.0))
count("thigh", ((mid > (-350, 60, 560)) & (mid < (360, 520, 1500))).all(1))
