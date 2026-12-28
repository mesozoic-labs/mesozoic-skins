"""Where the skin of the sculpted trial foot is open, and why."""
import numpy as np
import foot_trial as t
from sculptkit import mesh
from sculptkit.field import Field
v, g, _ = t.sculpt()
v = 1000 * v
edges = np.sort(np.vstack([g[:, [0, 1]], g[:, [1, 2]], g[:, [2, 0]]]), 1)
pairs, count = np.unique(edges, axis=0, return_counts=True)
rim = np.unique(pairs[count == 1])
print("skin from", v.min(0).round(1), "to", v.max(0).round(1), "open edges", (count == 1).sum())
p = v[rim]
for name, own in (("top", p[:, 2] > 150), ("low", p[:, 2] <= 150)):
    if own.any(): print(name, own.sum(), "from", p[own].min(0).round(1), "to", p[own].max(0).round(1))
print("toe II ends at", 1000 * t.ends["2"], "its middle", 1000 * t.at["tip_2"], "root", 1000 * t.at["toe_2"])
ankle = t.ANKLE * 1000
print("box", (ankle[0] - 110, -25, -9), (max(c[0] for c in t.ends.values()) * 1000 + 45, 345, ankle[2] + 150))
