"""jumps.py PKL VIEW SIZE: where the relief jumps between two neighboring pixels, and what lies on both sides."""
import sys
sys.path[:0] = ["/home/user/mesozoic-skins/allosaurus_fragilis/sculpt", "/home/user/mesozoic-skins/tools", "."]
import numpy as np
from types import SimpleNamespace
import eyeball
from sculptkit import scales
made = eyeball.load(sys.argv[1]); paint = eyeball.painter(made)
view, size = tuple(float(k) for k in sys.argv[2].split(",")), tuple(int(k) for k in sys.argv[3].split("x"))
which, depth, bary, scale = eyeball.seen(made.v, made.f, view, size); good = which >= 0
t, b = made.f[which[good]], bary[good]; w = np.column_stack([1 - b.sum(1), b])
spot = SimpleNamespace(**{k: ((np.asarray(a)[t] * (w[..., None] if np.ndim(a) == 2 else w)).sum(1)).astype(np.float32) for k, a in made.carry.items()})
spot.p, spot.n = ((a[t] * w[..., None]).sum(1).astype(np.float32) for a in (made.wide, made.turned)); spot.pixel = (depth[good] / scale).astype(np.float32)
felt = paint.mosaic.felt(spot.p, spot.size); q = scales.bent(spot.p, felt); number, edge, second, inward = paint.mosaic(q, spot.n)
out = paint(spot); deep, swell, fold = paint._wrinkles(spot.p, spot)
def full(a): m = np.full((*good.shape, *np.shape(a)[1:]), np.nan); m[good] = a; return m
R, P, N, E, F, D, Q = (full(a) for a in (out["relief"], spot.p, number.astype(float), edge, felt, deep, q))
step = np.abs(np.diff(R, axis=1)); near = np.linalg.norm(np.diff(P, axis=1), axis=2)
bad = (step > 0.35) & (near < 0.6); print("jumps of more than 0.35 mm:", bad.sum(), "of", good.sum(), "pixels")
ys, xs = np.nonzero(bad); pick = np.random.default_rng(0).permutation(len(xs))[:14]
for y, x in zip(ys[pick], xs[pick]):
    a, b = int(N[y, x]), int(N[y, x + 1]); m = paint.mosaic
    print(f"px {x},{y} p {P[y, x].round(0)} relief {R[y, x]:.2f} {R[y, x + 1]:.2f} | scale {a} kind {m.kind[a]} wide {m.width[a]:.0f} edge {E[y, x]:.2f} -> {b} kind {m.kind[b]} wide {m.width[b]:.0f} edge {E[y, x + 1]:.2f} | felt {F[y, x]:.2f} {F[y, x + 1]:.2f} | deep {D[y, x]:.2f} {D[y, x + 1]:.2f} | bent by {np.linalg.norm(Q[y, x + 1] - Q[y, x] - P[y, x + 1] + P[y, x]):.2f} | high {paint.form.high[a]:.2f} {paint.form.high[b]:.2f}")
