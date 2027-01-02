"""sharpest.py FORM: where the hide is bent by more than 60 degrees, in groups."""
import sys
sys.path[:0] = ["/home/user/mesozoic-skins/tools", "/home/user/mesozoic-skins/allosaurus_fragilis/sculpt"]
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
import check
from adult import head_frame
d = np.load(sys.argv[1]); made = {n: (d[f"{n}_v"], d[f"{n}_f"]) for n in ("hide", "mouth")}
(_, n60, p60), (_, n90, p90) = check.seams(made)
print(n60, n90)
pairs = cKDTree(p60).query_pairs(40, output_type="ndarray")
n, mine = connected_components(coo_matrix((np.ones(len(pairs)), pairs.T), (len(p60),) * 2), directed=False)
for m in sorted(range(n), key=lambda m: -(mine == m).sum()):
    c = p60[mine == m].mean(0); print((mine == m).sum(), "near", np.round(c).astype(int).tolist(), "head", np.round(head_frame().back(c[None])[0]).astype(int).tolist() if c[0] > 2150 else "")
