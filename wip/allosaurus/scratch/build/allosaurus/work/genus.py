"""Where the tunnels of the skin with its mouth lie: the genus of the pieces of the mesh inside boxes. python genus.py FORM.npz"""
import sys
import numpy as np
sys.path[:0] = ["/home/user/mesozoic-skins/tools", "/home/user/mesozoic-skins/allosaurus_fragilis/sculpt"]
import check
from adult import head_frame
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
with np.load(sys.argv[1]) as d:
    made = {n[:-2]: (d[n], d[n[:-2] + "_f"]) for n in d if n.endswith("_v")}
skin = check.Skin(made)
v, f, H = skin.v, skin.f, head_frame()
h = H.back(v)
def genus(some):
    """Genus of the triangles some: handles of every piece, added up."""
    f_ = f[some]
    if not len(f_): return 0
    used, g = np.unique(f_, return_inverse=True); g = g.reshape(-1, 3)
    n, own = connected_components(coo_matrix((np.ones(3 * len(g)), (g.ravel(), np.roll(g, 1, 1).ravel())), (len(used),) * 2), directed=False)
    e = np.sort(np.vstack([g[:, [0, 1]], g[:, [1, 2]], g[:, [2, 0]]]), 1)
    e, times = np.unique(e, axis=0, return_counts=True)
    rim = e[times == 1]
    total = 0
    for i in range(n):
        chi = (own == i).sum() - (own[e[:, 0]] == i).sum() + (own[g[:, 0]] == i).sum()
        r = rim[own[rim[:, 0]] == i]
        b = 0
        if len(r):
            u, k = np.unique(r, return_inverse=True); k = k.reshape(-1, 2)
            b = connected_components(coo_matrix((np.ones(len(k)), k.T), (len(u),) * 2), directed=False)[0]
        total += (2 - b - chi) / 2
    return total
print("all", genus(np.ones(len(f), bool)))
def box(low, high, p): return ((p[f] > low) & (p[f] < high)).all((1, 2))
inf = 1e9
print("head", genus(box((-150, -inf, -inf), (inf, inf, inf), h)))
lining = np.zeros(len(f), bool); lining[len(made["hide"][1]):] = True
print("lining", genus(lining), "hide", genus(~lining))
for a in range(-150, 700, 40):
    print(a, genus(box((a - 15, -inf, -inf), (a + 55, inf, inf), h)), end="; ")
print()
