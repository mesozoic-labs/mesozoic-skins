"""long_flat.py: what size and long give on a flat piece of skin, and from which long on the ten nearest middles are too few."""
import os, sys
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
from types import SimpleNamespace
import numpy as np
from sculptkit import layout, scales

SIDE, EDGE = 320.0, 8.0
g = np.arange(0, SIDE + 1, EDGE)
x, y = np.meshgrid(g, g, indexing="ij")
v = np.column_stack([x.ravel(), y.ravel(), 0 * x.ravel()])
k = len(g)
a = (np.arange(k - 1)[:, None] * k + np.arange(k - 1)).ravel()
t = np.vstack([np.column_stack([a, a + k, a + k + 1]), np.column_stack([a, a + k + 1, a + 1])])
ground = scales.Ground(v, t)
none = layout.Placed(np.zeros((0, 3)), np.zeros((0, 3)), np.zeros(0, int), np.zeros(0), np.zeros(0, int), np.zeros((0, scales.CHANCES)), np.zeros(0))
one = np.ones(len(v))
PIXEL = 0.4
p = np.arange(40, SIDE - 40, PIXEL)
px, py = np.meshgrid(p, p, indexing="ij")
places = np.column_stack([px.ravel(), py.ravel(), 0 * px.ravel()])
up = np.tile((0.0, 0, 1), (len(places), 1))
for size, long in ((12, 1.0), (12, 1.36), (12, 2.5), (12, 0.33), (23.5, 0.33), (12, 0.2), (5, 20)):
    skin = SimpleNamespace(size=size * one, plate=one, dome=one, groove=one, large=size * one, apart=9 * one, dense=0 * one, domes=0 * one, long=long * one, way=np.tile((1.0, 0, 0), (len(v), 1)), rows=None)
    mosaic = layout.lay(ground, skin, [], none, 6.0, np.random.default_rng(3), 11, say=lambda line: None)
    few, many = mosaic(places, up)[0], mosaic(places, up, mosaic.near(places, ordinary=150))[0]
    # Each scale from its own pixels: its area, and how far it reaches along and across.
    inside = (np.bincount(many, minlength=len(mosaic.kind)) > 0)
    rim = np.zeros(len(mosaic.kind), bool)
    square = many.reshape(px.shape)
    for line in (square[0], square[-1], square[:, 0], square[:, -1]):
        rim[line] = True
    whole = np.flatnonzero(inside & ~rim)
    area = np.bincount(many, minlength=len(mosaic.kind))[whole] * PIXEL**2
    spread = []
    for axis in (0, 1):
        q = places[:, axis]
        n = np.bincount(many, minlength=len(mosaic.kind))[whole]
        mean = np.bincount(many, q, len(mosaic.kind))[whole] / n
        spread.append(np.sqrt(np.maximum(np.bincount(many, q * q, len(mosaic.kind))[whole] / n - mean**2, 0)) * 4)  # An ellipse is 4 sigma long.
    print(f"size {size:4}, long {long:4}: {len(whole):5} whole scales, width of a round one of the same area {np.sqrt(area.mean() / scales.ROUND):5.1f}, along way {spread[0].mean():5.1f}, across {spread[1].mean():5.1f} mm; wrong owner with the ten nearest: {100 * (few != many).mean():.1f} % of the places")
