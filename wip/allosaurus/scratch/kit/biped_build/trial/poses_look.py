"""poses_look.py FOLDER: the named poses of evidence_poses.py side by side."""
import sys
import numpy as np
from sculptkit import studio
d = np.load(sys.argv[1] + "/poses.npz")
SKIN, HORN, GROUND = (0.42, 0.36, 0.30), (0.10, 0.085, 0.07), (0.50, 0.46, 0.38)
show, names = {}, [n[5:] for n in d.files if n.startswith("hide_") and n != "hide_f"]
for k, name in enumerate(names):
    v, c = 1000 * d[f"hide_{name}"].astype(float), 1000 * d[f"claws_{name}"].astype(float)
    shift = np.array((-v[:, 0].mean() + 8400 * (k % 2), 0, -3300 * (k // 2)))
    show[f"s{k}"], show[f"h{k}"] = (v + shift, d["hide_f"], SKIN), (c + shift, d["claws_f"], HORN)
    q = np.array([(x, y, z) for x in (-4700, 3000) for y in (-600, 600) for z in (-30, -1.5)], float) + (8400 * (k % 2), 0, -3300 * (k // 2))
    quads = np.array([(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
    show[f"g{k}"] = (q, np.vstack([quads[:, [0, 1, 2]], quads[:, [0, 2, 3]]]), GROUND)
print(names)
studio.clay(sys.argv[1] + "/poses.png", show, [((4100, 0, -2100), 30000, -90, 2, 50)], size=(1900, 1250), samples=14, columns=1)
