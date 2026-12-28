import sys, time
sys.path[:0] = ["/home/user/mesozoic-skins/tools", "/home/user/mesozoic-skins/allosaurus_fragilis/sculpt"]
import numpy as np
import body
from sculptkit import surface, studio
from sculptkit.field import Field
t = time.time()
rows, n = body.cuts(); print(rows.shape, n, time.time() - t)
g = body.grids(); print({k: v[0].shape for k, v in g.items()}, time.time() - t)
f = Field(1.0); body.add(f)
v, t2 = surface.carve(f, (-5000, -480, 900), (2900, 480, 2400), 16.0); print(len(t2), time.time() - t)
h, ht = surface.carve(f, (1900, -200, 1700), (2900, 200, 2350), 5.0); print(len(ht), time.time() - t)
C = (0.42, 0.36, 0.30)
studio.clay_page(sys.argv[1], {"hide": (v, t2, C)}, [((1400, 520), [((-1000, 0, 1650), 14000, 90, 2, 85)]), ((700, 520), [((900, 0, 1650), 8000, 40, 8, 80), ((0, 0, 1650), 9000, 0, 2, 200)])], samples=8)
studio.clay_page(sys.argv[2], {"hide": (h, ht, C)}, [((900, 620), [((2480, 0, 2020), 2300, 90, 2, 90), ((2480, 0, 2020), 2300, 40, 8, 90)]), ((900, 620), [((2480, 0, 2020), 2300, 5, 2, 90), ((2480, 0, 2020), 2300, 90, 80, 90)])], samples=8)
print(time.time() - t)
