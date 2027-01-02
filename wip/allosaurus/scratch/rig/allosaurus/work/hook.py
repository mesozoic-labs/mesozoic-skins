"""hook.py CHANGE.json|- ... : where the skin is strained in feeding on the left side near the knee, in places of the sculpture."""
from groinfit import *
import json
still = dict(np.load(R / "build/stills.npz")); knee, ankle = (np.array(bones[n].at) for n in ("left_shin", "left_foot")); print("knee", knee.round(3), "ankle", ankle.round(3))
for a in sys.argv[1:]:
    rigging.ROOTS["leg"] = {**copy.deepcopy(BASE), **(json.load(open(a)) if a != "-" else {})}; w = rigging.hide(v, jaw, bones); q = still["feeding"]; turn, _ = poser.frames(q); now = poser.places(v, w, q); area, big, small, folded = strain(v, f, w, now, turn); m = v[f].mean(1)
    here = (m[:, 1] > .03) & (m[:, 2] < 1.12) & (m[:, 2] > .8) & (m[:, 0] > .15)
    for what, bad in (("pulled", big > 1.8), ("squeezed", small < .45), ("folded", folded)):
        i = here & bad; cell = np.round(m[i] / .04).astype(int); u, back = np.unique(cell, axis=0, return_inverse=True); s = np.bincount(back.ravel(), 1e4 * area[i]) if len(u) else np.zeros(0); o = np.argsort(-s)[:8]; print(a[-12:], what, f"{1e4 * area[i].sum():.0f} cm2", [(np.round(u[j] * .04, 2).tolist(), round(float(s[j]), 1)) for j in o])
