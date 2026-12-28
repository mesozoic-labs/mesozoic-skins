"""The rough animal at eight moments of its walk, from the side and from the front. whole_look.py FOLDER"""
import sys
import numpy as np
from sculptkit import studio
folder = sys.argv[1]
d = np.load(folder + "/posed.npz")
SKIN, HORN, GROUND = (0.42, 0.36, 0.30), (0.10, 0.085, 0.07), (0.50, 0.46, 0.38)
def sheet(path, moments, step, down, views, size, box, columns=1, per=4):
    show = {}
    for k, i in enumerate(moments):
        v = 1000 * d[f"hide_{i}"].astype(float); c = 1000 * d[f"claws_{i}"].astype(float)
        mid = np.array((d["middle"][k] * 1000 if "middle" in d else np.median(v[:, 0]), 0, 0))
        shift = np.array((step[0] * (k % per), step[1] * (k % per), -down * (k // per)))
        show[f"skin_{i}"] = (v - mid + shift, d["hide_f"], SKIN); show[f"horn_{i}"] = (c - mid + shift, d["claws_f"], HORN)
        lo, hi = np.array(box, float)
        q = np.array([(x, y, z) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (-30, -0.5)]) + shift
        quads = np.array([(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
        show[f"ground_{i}"] = (q, np.vstack([quads[:, [0, 1, 2]], quads[:, [0, 2, 3]]]), GROUND)
    studio.clay(path, show, views, size=size, samples=14, columns=columns)
moments = list(range(8))
# Side views stand one behind the other along x, front views beside each other along y.
sheet(folder + "/side.png", moments, (8200, 0), 3000, [((12300, 0, -400), 40000, -90, 0, 42)], (2000, 700), ((-4900, -500), (3000, 500)))
sheet(folder + "/front.png", moments, (0, -1500), 2800, [((0, -2250, -200), 16000, 0, 0, 55)], (1500, 1250), ((-700, -600), (900, 600)))
sheet(folder + "/legs.png", moments, (2300, 0), 2050, [((3450, 0, -250), 13800, -90, 0, 45)], (2000, 940), ((-1100, -500), (1100, 500)))
sheet(folder + "/rest.png", ["rest"], (0, 0), 0, [((-900, 0, 1100), 13500, -90, 3, 50), ((600, 0, 1200), 7500, -35, 8, 50)], (1000, 560), ((-1500, -700), (1700, 700)), columns=2)
