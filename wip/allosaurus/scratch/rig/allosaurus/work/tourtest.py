"""tourtest.py [SHEET] : the tour of the joints as write_rig would save it: labels, limits, lowest skin, and the legs' distance; pictures of both ends with SHEET."""
import sys
sys.path.insert(0, "/tmp/claude-0/s/175075497205/scratchpad/rig/allosaurus/work")
from walked import *
made, w, bones = rigged(); model = model_of(bones); tour = rigging.tour(bones); along = rigging.beside(bones)
poses, labels = rig.sweep(model, along, tour, 24); rig.inside(model, poses, ["rest", *(f"frame {k} of {n}" for n in labels for k in range(24))], tell=False); print(len(labels), "groups, all inside the limits")
v = np.vstack([made["hide"][0], made["claws"][0], made["teeth"][0]])[::4]; t = np.vstack([w["hide"], w["claws"], w["teeth"]])[::4]; main = t.argmax(1); poser = Poser(bones); names = list(bones); ends = {}
for i, label in enumerate(labels):
    row = []
    for k in (5, 17):
        q = poses[1 + i * 24 + k]; now = poser.places(v, t, q); j = now[:, 2].argmin(); row.append((round(1000 * now[j, 2]), names[main[j]])); ends[f"{label} {'+' if k == 5 else '-'}"] = q
    near = passing(made, w, bones, poser, np.array([poses[1 + i * 24 + k] for k in (5, 17)]), 1) if any(x in label for x in ("thigh", "shin", "foot", "toe", "tip")) else []
    print(f"  {label:22} {len(tour[label]):2d} joints; lowest skin {row}", [round(x[0]) for x in near])
if len(sys.argv) > 1:
    from look import Stage, page
    stage = Stage((640, 480)); out = []
    for name, q in ends.items():
        if sys.argv[1] != "all" and not any(x in name for x in sys.argv[1].split(",")): continue
        hips = q[:3] * (1, 1, 0); head = any(x in name for x in ("neck", "skull", "jaw")); out.append((name, stage.shot(q, hips + ((1.9, 0, 1.9) if head else (.35, 0, 1.0) if any(x in name for x in ("thigh", "shin", "foot", "toe", "tip", "arm", "hand", "finger")) else (-1, 0, 1.3)), 9 if head or any(x in name for x in ("thigh", "shin", "foot", "toe", "tip", "arm", "hand", "finger")) else 18, 60, 6, 20)))
    page(out, 6, R / f"pics/tour.png"); print(len(out), "pictures")
