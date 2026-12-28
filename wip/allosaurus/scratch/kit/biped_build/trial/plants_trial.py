"""plants_trial.py OUT.png: the kit's horsetails and cycads at the sizes that the evidence gives, 0.3 to 0.9 m and trunks
of 0.3 to 1 m, beside a post of 1.7 m, the height of the hips."""
import sys
from pathlib import Path
import numpy as np
from sculptkit import plants, studio
rng, show = np.random.default_rng(4), {}
colors = {"stem": (0.42, 0.40, 0.20), "collar": (0.20, 0.15, 0.09), "wood": (0.30, 0.22, 0.14), "leaf": (0.16, 0.25, 0.10)}
for i, size in enumerate((0.4, 0.6, 0.8)):
    stems, collars = plants.horsetails(rng)
    old, green = plants.cycad(rng)
    for name, (v, f), at, scale in (("stem", stems, (0, 1.2 - 1.2 * i, 0), size), ("collar", collars, (0, 1.2 - 1.2 * i, 0), size),
                                    ("wood", old, (0, -2.4 - 2.0 * i, 0), 1.0 + 0.6 * i), ("leaf", green, (0, -2.4 - 2.0 * i, 0), 1.0 + 0.6 * i)):
        v = (np.asarray(v) * scale + at) * 1000
        three = np.array([t for face in f for t in ([face[:3]] if len(face) == 3 else [face[:3], (face[0], face[2], face[3])])])
        show[f"{name}{i}"] = (v, three, colors[name])
        print(f"{name} {i}: {len(three):,} triangles, {np.ptp(v[:, 2]):.0f} mm high")
post = plants.tube([(0, 2.2, 0), (0, 2.2, 0.85), (0, 2.2, 1.7)], (0.05, 0.05, 0.05), 12)
show["post"] = (np.asarray(post[0]) * 1000, np.array([t for q in post[1] for t in (q[:3], (q[0], q[2], q[3]))]), (0.6, 0.6, 0.6))
studio.clay_page(str(Path(sys.argv[1]).resolve()), show, [((1500, 600), [((0, -2200, 900), 9500, 0, 6, 60)])], samples=16)
