"""scatter_trial.py FORM.npz: the kit's plain way to scales, pattern.scatter and pattern.Mosaic, on the whole rough animal
with the sizes of the skin map, against layout.lay in skin_trial.py."""
import os, resource, sys, time
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
from pathlib import Path
import numpy as np
T = Path(__file__).resolve().parent
text = (T / "skin_trial.py").read_text()
head = text[:text.index("skin = patches.mixed(share")]  # Everything up to the numbers of the regions.
sys.argv = [sys.argv[0], sys.argv[1], str(T / "runs/scatter")]
exec(compile(head, "skin_trial.py", "exec"))
from scipy.spatial import cKDTree
from sculptkit import pattern
size = np.array([rows[i]["size"] for i in own], float)[part]
tree = cKDTree(v)
say("start of the scatter")
t1 = time.time()
p, wide = pattern.scatter(v, t, lambda q: size[tree.query(q, workers=2)[1]], np.random.default_rng(1))
say(f"{len(p):,} scales in {time.time() - t1:.0f} s")
t1 = time.time()
m = pattern.Mosaic(p, wide)
rng = np.random.default_rng(2)
pick = rng.integers(len(t), size=4_000_000)
a = rng.dirichlet((1, 1, 1), len(pick)).astype(np.float32)
q = (v[t[pick]] * a[..., None]).sum(1)
own_, *_ = m(q)
say(f"4 million places looked up in {time.time() - t1:.0f} s")
