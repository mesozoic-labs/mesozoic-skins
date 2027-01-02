"""selfcross.py NAME [FRAME ...] [--only REGION] : where the posed hide passes through itself, grouped by place (bone of the rest pose), for the named poses and for frames of build/NAME.npz."""
import sys
sys.path.insert(0, "/tmp/claude-0/s/175075497205/scratchpad/rig/allosaurus/work")
from walked import *
from sculptkit import crossing
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
made, w, bones = rigged(); v, f = made["hide"][:2]; names = np.array(list(bones)); poser = Poser(bones); main = names[w["hide"].argmax(1)]
def tell(label, q):
    t = time.time(); now = poser.places(v, w["hide"], q); e = crossing.itself(now, f)
    if not len(e): print(f"{label:16} none  {time.time() - t:.0f} s", flush=True); return
    spot = v[e].mean(1); near = cKDTree(spot).query_pairs(.04, output_type="ndarray"); n = len(e)
    group = connected_components(coo_matrix((np.ones(len(near)), near.T), (n, n)))[1] if len(near) else np.arange(n)
    print(f"{label:16} {n} edges  {time.time() - t:.0f} s")
    rows = [(int((group == g).sum()), np.round(spot[group == g].mean(0), 2).tolist(), np.round(now[e[group == g]].mean((0, 1)), 2).tolist(), sorted(set(main[e[group == g]].ravel()))) for g in np.unique(group)]
    for row in sorted(rows, key=lambda r: -r[0])[:7]: print("      ", *row, flush=True)
if __name__ == "__main__":
    poses = dict(np.load(R / "build/stills.npz")); walk = np.load(R / f"build/{sys.argv[1]}.npz")["poses"]
    rest = np.zeros(len(next(iter(poses.values())))); rest[:7] = [*bones["trunk"].at, 1, 0, 0, 0]; jobs = {"sculpture": rest}
    for a in sys.argv[2:]: jobs[a if a.isalpha() or "_" in a else f"frame {a}"] = poses[a] if not a.isdigit() else walk[int(a)]
    for label, q in jobs.items(): tell(label, q)
