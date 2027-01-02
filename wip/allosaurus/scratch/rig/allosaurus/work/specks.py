"""specks.py : triangles of the hide that lie against their neighbors, in the sculpture itself and in single poses: what makes dark dots?"""
import sys
sys.path.insert(0, "/tmp/claude-0/s/175075497205/scratchpad/rig/allosaurus/work")
sys.path.insert(0, "/home/user/mesozoic-skins/tools"); import numpy as np
from sculptkit.steps import load
f = dict(np.load("/tmp/claude-0/s/175075497205/scratchpad/rig/allosaurus/out/form.npz")); print({k: v.shape for k, v in f.items()})
v, t = f["hide_v"] if "hide_v" in f else f["v"], f["hide_f"] if "hide_f" in f else f["f"]
n = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); size = np.linalg.norm(n, axis=1); around = np.zeros_like(v)
for k in range(3): np.add.at(around, t[:, k], n)
around /= np.maximum(np.linalg.norm(around, axis=1, keepdims=True), 1e-12); mean = around[t].mean(1); turn = (n * mean).sum(1) / np.maximum(size, 1e-12)
bad = turn < 0; print("triangles", len(t), "against their neighbors", bad.sum(), "nearly edge-on", (turn < .3).sum(), "thinner than 1/50", (size / np.maximum(np.stack([np.linalg.norm(v[t[:, i]] - v[t[:, j]], axis=1) for i, j in ((0, 1), (1, 2), (2, 0))]).max(0) ** 2, 1e-12) < .02).sum())
e = np.sort(np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]), axis=1); _, c = np.unique(e, axis=0, return_counts=True); print("edges that do not have two triangles:", (c != 2).sum())
spots = v[t[bad]].mean(1); print(np.round(spots[:12]))
