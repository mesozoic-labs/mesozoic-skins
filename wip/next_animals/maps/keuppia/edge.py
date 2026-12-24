"""Which inertia lies on the edge of the fingerprint's 12-digit rounding? usage: edge.py REPO"""
import sys
sys.path.insert(0, sys.argv[1])
import numpy as np
from examples.keuppia_levante.swim import load_swimmer
model = load_swimmer(); n = 0
for name in ("body_inertia", "body_ipos", "geom_fluid", "body_mass"):
    a = np.array(getattr(model, name)); b = np.nextafter(a, np.inf)
    for i, j in np.argwhere(np.vectorize(lambda x, y: f"{x:.12g}" != f"{y:.12g}")(a, b).reshape(a.shape[0], -1)):
        v, w = a.reshape(a.shape[0], -1)[i, j], b.reshape(a.shape[0], -1)[i, j]
        label = model.body(i).name if name.startswith("body") else model.geom(i).name
        scale = np.abs(a).max(axis=0).reshape(-1)[j] if name == "geom_fluid" else np.abs(a).max()
        if abs(v) > 1e-12 * scale: print(name, label, j, repr(float(v)), f"{v:.12g} -> {w:.12g}"); n += 1
print(n, "values on an edge")
