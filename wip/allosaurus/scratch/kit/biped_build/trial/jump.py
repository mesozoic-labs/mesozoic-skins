"""Where in the step do the toes of the rough animal with raised claws jump?"""
import runpy, sys
import numpy as np
np.set_printoptions(linewidth=220, suppress=True, precision=1)
sys.argv = ["walks.py", sys.argv[1], sys.argv[2]]
g = runpy.run_path("walks.py")
poses, walked, model, qnames = g["poses"], g["walked"], g["model"], g["qnames"]
for side in ("left", "right"):
    down = walked.courses[f"{side}_hind"][3]
    for t in "324":
        for kind in ("toe", "tip"):
            j = qnames.index(f"{side}_{kind}_{t}_bend"); q = np.degrees(poses[:, 7 + j]); s = np.diff(q); k = np.argsort(-np.abs(s))[:3]
            print(side, kind, t, "largest steps after frames", [(int(i), round(float(s[i]), 1), "down" if down[i] else "air", "down" if down[i + 1] else "air") for i in k], "range", q.min().round(1), q.max().round(1))
foot = walked.feet["hind"]
import pickle
pickle.dump({"skin": g["skin"], "at": g["at"], "c": g["c"]["hind"], "frames": g["c"]["frames"] * g["c"]["down"]["hind"]}, open(f"{sys.argv[2]}/foot.pkl", "wb"))
