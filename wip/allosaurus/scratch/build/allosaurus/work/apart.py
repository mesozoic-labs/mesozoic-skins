"""Try the last step on a finished mesh: draw the few spots smooth where the skin passes through itself."""
import sys, time
sys.path[:0] = ["/home/user/mesozoic-skins/tools", "/home/user/mesozoic-skins/allosaurus_fragilis/sculpt"]
import numpy as np
from scipy.spatial import cKDTree
from sculptkit import crossing, surface
d = np.load(sys.argv[1]); made = {n: (d[f"{n}_v"], d[f"{n}_f"]) for n in ("hide", "mouth")}
t0 = time.time()
def apart(made, rounds=30):
    (v, f), (w, g) = made["hide"], made["mouth"]
    away, same = cKDTree(v).query(w, distance_upper_bound=1e-3)
    new = ~np.isfinite(away); goes = np.where(new, len(v) + np.cumsum(new) - 1, same)
    p, t = np.vstack([v, w[new]]).astype(float), np.vstack([f, goes[g]])
    beside = surface.neighbors(t, len(p))
    start = p.copy()
    for i in range(rounds):
        hits = crossing.itself(p, t)
        print(i, len(hits), f"{time.time() - t0:.1f} s", "moved up to", round(float(np.linalg.norm(p - start, axis=1).max()), 2), flush=True)
        if not len(hits): break
        some = np.unique(hits)
        some = np.unique(np.concatenate([some, beside[some].indices]))
        p[some] += 0.5 * (beside[some] @ p - p[some])
    return p, goes
p, goes = apart(made)
