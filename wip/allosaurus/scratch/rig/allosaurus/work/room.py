"""room.py [FRAME|POSE ...] : how near the legs come to each other in one stride of build/final, and how many edges of the hide pass through itself in these frames and poses."""
import sys, time
sys.path.insert(0, "/tmp/claude-0/s/175075497205/scratchpad/rig/allosaurus/work")
from walked import *
from sculptkit import crossing
made, w, bones = rigged(); v, f = made["hide"][:2]; names = np.array(list(bones)); poser = Poser(bones); main = names[w["hide"].argmax(1)]
q = np.load(R / "build/final/walk.npz")["qpos"]; near = passing(made, w, bones, poser, q[:36], 2); print("closest legs, mm:", [(round(float(x[0])), x[1], round(float(x[2]), 2), x[3]) for x in sorted(near)[:5]], flush=True)
m = rig.load(R / "build/final/adult.xml")
for a in sys.argv[1:]:
    t = time.time(); e = crossing.itself(poser.places(v, w["hide"], q[int(a)] if a.isdigit() else m.key(a).qpos), f)
    who, n = np.unique(np.array([" ".join(sorted({*main[i]})) for i in e]), return_counts=True) if len(e) else ([], [])
    print(a, len(e), sorted(zip(n, who), reverse=True)[:5], f"{time.time() - t:.0f} s", flush=True)
