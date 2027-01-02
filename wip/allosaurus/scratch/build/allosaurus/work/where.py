"""Where the skin of a finished form passes through itself, where its tunnels are, and where it is bent sharply.
python where.py FORM.npz"""
import sys
from pathlib import Path
import numpy as np
sys.path[:0] = ["/home/user/mesozoic-skins/tools", "/home/user/mesozoic-skins/allosaurus_fragilis/sculpt"]
import check
from adult import head_frame
from sculptkit import crossing, mesh, surface
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

with np.load(sys.argv[1]) as d:
    made = {n[:-2]: (d[n], d[n[:-2] + "_f"]) for n in d if n.endswith("_v")}
skin = check.Skin(made)
H = head_frame()

def groups(p, reach=25):
    p = np.asarray(p, float)
    if not len(p): return []
    pairs = cKDTree(p).query_pairs(reach, output_type="ndarray")
    g = coo_matrix((np.ones(len(pairs)), pairs.T), (len(p), len(p)))
    n, own = connected_components(g, directed=False)
    return sorted(((int((own == i).sum()), np.round(p[own == i].mean(0)).astype(int), np.round(np.ptp(p[own == i], axis=0)).astype(int)) for i in range(n)), key=lambda r: -r[0])

nh = len(made["hide"][0])
hits = np.asarray(list(crossing.itself(skin.v, skin.f)))
print("crossings", hits.shape)
if len(hits):
    mid = skin.v[hits].mean(1)  # itself() gives the edges as pairs of vertices
    lining = hits >= nh
    print("edges of the lining", int(lining.any(1).sum()), "of the hide", int((~lining.any(1)).sum()))
    for n, m, s in groups(mid):
        print("  crossing", n, "world", m, "size", s, "head", np.round(H.back(m[None].astype(float))[0]).astype(int))
for limit, n, places in check.seams(made):
    print("bent more than", limit, n)
    for k, m, s in groups(places):
        print("   ", k, "world", m, "size", s, "head", np.round(H.back(m[None].astype(float))[0]).astype(int))
t = crossing.itself(*made["teeth"])
t = np.asarray(list(t))
own = surface.pieces(made["teeth"][1], len(made["teeth"][0]))[1]
from collections import Counter
print("teeth", Counter(tuple(sorted(own[r])) for r in t))
mid = H.back(made["teeth"][0][t].mean(1).astype(float)) if len(t) else []
for n, m, s in groups(mid, 12): print("   teeth cross", n, "head", m)
