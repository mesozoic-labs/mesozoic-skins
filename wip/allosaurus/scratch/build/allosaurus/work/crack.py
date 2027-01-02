"""crack.py PKL VIEW SIZE x0,x1,y: what the painter says along a row of pixels."""
import sys
sys.path[:0] = ["/home/user/mesozoic-skins/allosaurus_fragilis/sculpt", "/home/user/mesozoic-skins/tools", "."]
import numpy as np
from types import SimpleNamespace
import eyeball
from sculptkit import scales
made = eyeball.load(sys.argv[1]); paint = eyeball.painter(made)
view, size = tuple(float(k) for k in sys.argv[2].split(",")), tuple(int(k) for k in sys.argv[3].split("x")); x0, x1, y = (int(k) for k in sys.argv[4].split(","))
which, depth, bary, scale = eyeball.seen(made.v, made.f, view, size)
xs = np.arange(x0, x1); t, b = made.f[which[y, xs]], bary[y, xs]; w = np.column_stack([1 - b.sum(1), b])
spot = SimpleNamespace(**{k: ((np.asarray(a)[t] * (w[..., None] if np.ndim(a) == 2 else w)).sum(1)).astype(np.float32) for k, a in made.carry.items()})
spot.p, spot.n = ((a[t] * w[..., None]).sum(1).astype(np.float32) for a in (made.wide, made.turned)); spot.pixel = (depth[y, xs] / scale).astype(np.float32)
felt = paint.mosaic.felt(spot.p, spot.size); number, edge, second, inward = paint.mosaic(scales.bent(spot.p, felt), spot.n)
out = paint(spot); deep, swell, fold = paint._wrinkles(spot.p, spot)
for i, x in enumerate(xs): print(x, spot.p[i].round(1), "felt", round(float(felt[i]), 2), "no", number[i], "kind", paint.mosaic.kind[number[i]], "edge", round(float(edge[i]), 2), "| relief", round(float(out["relief"][i]), 2), "deep", round(float(deep[i]), 2), "swell", round(float(swell[i]), 2), "high", round(float(paint.form.high[number[i]]), 2), "| tone", out["color"][i].round(2))
