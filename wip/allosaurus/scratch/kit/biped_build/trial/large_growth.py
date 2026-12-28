"""How the time of the kit's scales.large grows with the number of large scales, on the flank of the rough Allosaurus."""
import sys, time
from types import SimpleNamespace
import numpy as np
import large_quick
from sculptkit import scales
d = np.load("whole/form.npz")
v, t = d["hide_v"].astype(float), d["hide_f"]
for x0 in (700, 400, -200):
    some = ((v[t][:, :, 0] > x0) & (v[t][:, :, 0] < 1000) & (v[t][:, :, 1] > 0)).all(1)
    used = np.unique(t[some]); new = np.full(len(v), -1); new[used] = np.arange(len(used))
    p, q = v[used], new[t[some]]; one = np.ones(len(p))
    skin, ground, out, times = SimpleNamespace(large=4.7 * one, dense=3400 * one, apart=12 * one), scales.Ground(p, q), [], []
    for way in (scales.large, large_quick.large):
        t0 = time.time(); out.append(way(ground, skin, 12, 6.0, lambda place, width: np.zeros(len(place), bool))); times.append(time.time() - t0)
    print(f"{len(out[0][0]):,} large scales: the kit {times[0]:.1f} s, only the near ones {times[1]:.1f} s, the same: {all(np.array_equal(a, b) for a, b in zip(*out))}", flush=True)
