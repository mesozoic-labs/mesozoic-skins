"""uppertest.py : hips, back, neck, tail without the legs: the same figures as aims.py, for the numbers as they are now, on the way of the hips of walk1."""
import sys
sys.path.insert(0, "/tmp/claude-0/s/175075497205/scratchpad/rig/allosaurus/work")
from walked import *
q = np.load(R / "build/walk1.npz")["poses"]; model = model_of(skeleton.bodies()); made, w, bones = rigged(); walked = gait.prepared(model, bones, made, w); n = len(q)
for name, head in {"upper": {}, "upper_b": {"steady": [0.5, 1.1], "nod": [0.5, 0.04]}, "upper_c": {"steady": [0.6, 1.2], "nod": [0.6, 0.03]}}.items():
    c = json.loads(json.dumps(gait.WALK)); c["head"] |= head; walked.c = c; walked.upper()
    turns = walked.turns | walked.neck(q[:, :3]); out = np.array([rig.pose(model, {k: x[i] for k, x in turns.items()}, q[i, :3], walked.turned[i]) for i in range(n)]); np.savez(R / f"build/{name}.npz", poses=out)
