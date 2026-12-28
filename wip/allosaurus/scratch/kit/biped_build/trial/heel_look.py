import numpy as np
from sculptkit import studio
SKIN, HORN, GROUND = (0.42, 0.36, 0.30), (0.10, 0.085, 0.07), (0.50, 0.46, 0.38)
show = {}
for row, name in enumerate(("without", "with_0.02", "with_0.03")):
    d = np.load(f"heel/{name}.npz")
    for k, i in enumerate((0, 2, 3, 4, 5)):
        v, c = 1000 * d[f"hide_{i}"].astype(float), 1000 * d[f"claws_{i}"].astype(float)
        left = np.load("whole/form.npz")["hide_v"]; low = (left[:, 2] < 520) & (left[:, 1] > 0)
        keep = low[d["hide_f"]].all(1)
        claw = np.load("whole/form.npz")["claws_v"]; own = ((claw[:, 2] < 300) & (claw[:, 1] > 0))[d["claws_f"]].all(1)
        mid = np.array((v[low][:, 0].mean(), 200, 0))
        shift = np.array((820 * k, 0, -640 * row))
        def cut(p, f):
            used, new = np.unique(f, return_inverse=True); return p[used], new.reshape(-1, 3)
        a, b = cut(v - mid + shift, d["hide_f"][keep]); show[f"s{row}{k}"] = (a, b, SKIN)
        a, b = cut(c - mid + shift, d["claws_f"][own]); show[f"h{row}{k}"] = (a, b, HORN)
        q = np.array([(x, y, z) for x in (-390, 400) for y in (-300, 300) for z in (-14, -0.3)], float) + shift
        quads = np.array([(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
        show[f"g{row}{k}"] = (q, np.vstack([quads[:, [0, 1, 2]], quads[:, [0, 2, 3]]]), GROUND)
studio.clay("heel/look.png", show, [((1640, 0, -430), 7000, 90, 3, 60)], size=(1900, 1000), samples=16, columns=1)
