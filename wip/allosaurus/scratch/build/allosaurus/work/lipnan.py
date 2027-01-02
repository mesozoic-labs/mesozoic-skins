import sys
sys.path[:0] = ["/home/user/mesozoic-skins/tools", "/home/user/mesozoic-skins/allosaurus_fragilis/sculpt"]
import numpy as np, check, teeth
from adult import head_frame
from sculptkit import measure
from sculptkit.joints import unit
with np.load(sys.argv[1]) as d: made = {n[:-2]: (d[n], d[f"{n[:-2]}_f"]) for n in d if n.endswith("_v")}
skull, each = head_frame(), (teeth.MESH[0] + 1) * teeth.MESH[1] + 2
every = skull.back(made["teeth"][0].astype(float)).reshape(-1, each, 3)
hide = skull.back(made["hide"][0].astype(float))
lips = measure.Probe(hide, made["hide"][1][(hide[made["hide"][1]][:, :, 0] > 150).all(1)])
n = 22
for t, tooth in enumerate(every[:n]):
    out_ = []
    for p in tooth[::3]:
        out = unit(np.array((max(p[0] - 560, 0), p[1], 0)))
        out_.append([lips.reach(p + (0, 0, up), out) for up in (-1.5, 0, 1.5)])
    o = np.median(np.array(out_), 1); bad = np.isnan(o)
    print(t + 1, "least", np.round(np.nanmin(o), 1) if (~bad).any() else None, "nan", bad.sum(), "of", len(o), "at", np.round(tooth[::3][bad][:3]).tolist(), "tip", np.round(tooth[tooth[:, 2].argmin()], 1).tolist())
