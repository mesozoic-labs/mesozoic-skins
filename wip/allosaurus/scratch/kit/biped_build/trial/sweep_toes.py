"""Many tables and skeletons of feet: do the toes jolt, sink or slide?"""
import itertools, os, sys, time
import importlib
import numpy as np
from sculptkit import biped, surface, walk
from table import WALK
import copy
np.set_printoptions(linewidth=200, suppress=True)
STEEP = [[0, -14], [0.15, -8], [0.45, 7], [0.66, 20], [0.84, 33], [1, 44]]
def models():
    import stick
    yield "stick", stick
    import allo
    for middle in ("1,1,2", "2,2,4", "1,2,2", "2,1,1"):
        allo.MIDDLE = dict(zip("324", map(int, middle.split(","))))
        yield "evidence " + middle, allo
    os.environ["LEVEL"] = "1"; allo.MIDDLE = {"3": 1, "2": 1, "4": 2}
    yield "evidence, level", allo
    os.environ.pop("LEVEL")
worst, took = [], []
for name, m in models():
    at = {n: np.array(b.at) for n, b in m.bones().items()}; skin = m.skin(); s0 = at["left_toe_3"]
    for lean, roots, tips, lands, frames in itertools.product((WALK["hind"]["lean"], STEEP), ([0.52, 1.10, 60], [0.45, 1.0, 45], [0.6, 1.15, 75]),
                                                             ([0.78, 1.16, 50], [0.70, 1.1, 35], [0.85, 1.2, 60]), (-6, -12), (31.2, 24)):
        c = copy.deepcopy(WALK["hind"]); c |= {"lean": lean, "roots": roots, "tips": tips, "lands": lands}
        start = time.time()
        try: foot = biped.Foot(m.LEG, at, skin, c)
        except ValueError as e: continue
        took.append(time.time() - start)
        share = np.arange(0, 1 + 1e-9, 1 / frames)
        ahead, high, root, joints = foot(share); l = foot.lean(share)
        for toe in "24":
            start, middle = at[f"left_toe_{toe}"], at[f"left_tip_{toe}"]
            sole = walk.Sole(skin[f"tip_{toe}"], middle)
            x, z = biped._turned((start - s0)[[0, 2]], l)
            first = joints[f"toe_{toe}_bend"] + l; tip = first + joints[f"tip_{toe}_bend"]
            dx, dz = biped._turned((middle - start)[[0, 2]], first); rolled, up = sole(tip)
            over = 1000 * (high + z + dz - up); slip = 1000 * (ahead + x + dx - (middle - s0)[0] - rolled); on = (over < 2) & (share > c["flat"])
            rel = np.degrees(np.stack([joints[f"toe_{toe}_bend"], joints[f"tip_{toe}_bend"]]))
            worst.append((np.abs(np.diff(rel, 2, axis=1)).max(), np.abs(np.diff(rel, axis=1)).max(), over.min(), np.ptp(slip[on]), np.abs(np.diff(slip)[on[1:]]).max(), over[-1], share[on][-1], rel.min(), rel.max(), name, toe, roots, tips, lands, frames, "steep" if lean is STEEP else "long"))
print(len(worst), "cases; a foot takes", np.mean(took).round(3), "s to set up")
for k, label in ((0, "change of a step"), (1, "step of a joint"), (2, "sinks (least height, mm)"), (3, "slides in all, mm"), (4, "slides in a frame, mm")):
    order = sorted(worst, key=lambda r: r[k], reverse=k != 2)
    print(label); [print("   ", *(np.round(x, 1) if isinstance(x, (float, np.floating)) else x for x in r)) for r in order[:4]]
a = np.array([r[:9] for r in worst])
print("middle of all cases: change, step, height, slide, in a frame, at the end up, leaves at", np.median(a, 0).round(2)); print("9 of 10 cases below          ", np.percentile(a, 90, axis=0).round(2))
