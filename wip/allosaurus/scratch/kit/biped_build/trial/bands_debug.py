import json, os, sys
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np
src = open("plates_trial.py").read()
head = src[:src.index("rng, start = ")]
sys.argv = ["x", "whole/form.npz", "none.png"]
exec(head)
rng = np.random.default_rng(5)
slices = N["neck_slices"]["slices"][::-1]
middle = np.array([mm(s["centre"]) for s in slices])
v, t = piece((V[:, 0] > 1600) & (V[:, 0] < 1900) & (V[:, 2] > middle[:, 2].min() - 260))
ground = scales.Ground(v, t)
going = unit(np.gradient(middle, axis=0))
down = unit(np.cross(np.cross(going, (0, 0, -1.0)), going))
under = ground.foot(np.array([m + g * 1000 * s["below"] for m, g, s in zip(middle, down, slices)]))[0]
print("down", down.round(2).tolist()[:4], "under", under.round().tolist()[:5])
way = going[((v[:, None] - middle[None]) ** 2).sum(2).argmin(1)]
skin = skin_of(np.full(len(v), 17), way)
print("size", skin.size.min(), skin.size.max(), "dense", skin.dense.max(), "large", skin.large.max(), "long", skin.long.max())
bands = row(ground, under, 4.5, (90, 90), rng, gap=0.2)
print("bands", len(bands.place), "x from", bands.place[:, 0].min().round(), "to", bands.place[:, 0].max().round(), "height over the skin", np.abs(ground.foot(bands.place)[2]).max().round(3), "width", bands.width.mean().round(1), "longer", bands.longer.mean().round(3))
b = bands.place[(bands.place[:, 0] - 1750).__abs__().argmin()]
i = (np.abs(bands.place[:, 0] - 1750)).argmin()
w = way[bands.near[i]]
print("band", b.round(1), "way", w.round(3), "line at the band", unit(bands.place[i + 3] - bands.place[i - 3]).round(3), "n", bands.normal[i].round(2))
side = np.array((0, 1.0, 0))
for out in (5, 10, 15, 20, 25, 30, 40, 50):
    # The place on the skin in the band's own plane, square to its way.
    q = b + out * side
    for _ in range(20):
        q, n, h, _ = (x[0] for x in ground.foot(q[None]))
        q = q - ((q - b) @ w) * w
        q = q + (out - q[1]) * side
    away = np.linalg.norm(bands.place - q, axis=1)
    order = np.argsort(away)[:5]
    x = q - b
    a_ = x @ w
    d_ = x @ x
    cost = np.sqrt((d_ - a_ * a_) * bands.longer[i] + a_ * a_ / bands.longer[i]) - 31 * (bands.width[i] - 3.5) / 59
    print(f"out {out}: at {q.round(1).tolist()}, nearest bands {order.tolist()} (own {i}) at {away[order].round(1).tolist()}, own rank {np.argsort(away).tolist().index(i)}, cost {cost:.2f}")
