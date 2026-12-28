"""bands_flat.py: how wide a row of chosen plates comes out on a flat piece, for plates of several forms."""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
from types import SimpleNamespace
import numpy as np
from sculptkit import layout, scales

SIDE, EDGE = 240.0, 8.0
g = np.arange(0, SIDE + 1, EDGE)
x, y = np.meshgrid(g, g, indexing="ij")
v = np.column_stack([x.ravel(), y.ravel(), 0 * x.ravel()])
k = len(g)
a = (np.arange(k - 1)[:, None] * k + np.arange(k - 1)).ravel()
t = np.vstack([np.column_stack([a, a + k, a + k + 1]), np.column_stack([a, a + k + 1, a + 1])])
ground = scales.Ground(v, t)
one, rng = np.ones(len(v)), np.random.default_rng(5)
p = np.arange(60, 180, 0.4)
q = np.arange(20, 220, 0.4)
px, py = np.meshgrid(p, q, indexing="ij")
places, up = np.column_stack([px.ravel(), py.ravel(), 0 * px.ravel()]), np.tile((0.0, 0, 1), (px.size, 1))
def turned(way):
    return np.tile(way, (len(v), 1))
for size, along, across in ((3.5, 12, 36), (3.2, 6, 18), (3.2, 4.5, 90), (3.6, 17, 85), (3.6, 7.5, 13.5)):
    for free in (False, True):
        line = np.array([(10.0, 120, 0), (230.0, 120, 0)])
        count = int(220 / (along + 0.3))
        at = layout.in_row(line, np.full(count, float(along)), np.full(count - 1, 0.3))
        place, normal, _, near = ground.foot(at)
        dense = one.copy()
        chosen = layout.Placed(place, normal, near, np.full(count, np.sqrt(along * across / scales.ROUND)), np.full(count, 2), rng.random((count, scales.CHANCES)), np.full(count, along / across))
        own = size * one
        skin = SimpleNamespace(size=own, plate=one, dome=one, groove=one, large=own, apart=9 * one, dense=0 * one, domes=0 * one, long=1.2 * one, way=turned((1.0, 0, 0)), rows=None)
        if free:  # No ordinary scales where the plates will lie: they get the size of a scale as wide as the row there.
            inside = np.abs(v[:, 1] - 120) < across / 2
            skin.size = np.where(inside, np.sqrt(along * across / scales.ROUND), own)
        mosaic = layout.lay(ground, skin, [], chosen, 6.0, np.random.default_rng(3), 11, say=lambda line: None)
        for name, count_near in (("three", 3), ("nine", 9)):
            which = mosaic(places, up, mosaic.near(places, others=count_near))[0].reshape(px.shape)
            wide = (mosaic.kind[which] > 1).sum(1) * 0.4
            print(f"plates of {along} x {across} among scales of {size}, usual size there {'that of the plates' if free else 'that of the skin'}: across {wide.mean():5.1f} mm (from {wide.min():.0f} to {wide.max():.0f}) with the {name} nearest large ones; ordinary scales {int((mosaic.kind == 0).sum())}")
