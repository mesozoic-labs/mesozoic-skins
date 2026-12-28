import numpy as np
import foot_trial as t
from sculptkit import mesh
kept = []
def catch(f, *a, **k):
    kept.append(f); raise SystemExit
mesh.carve, t.mesh.carve = catch, catch
try: t.sculpt()
except SystemExit: pass
f = kept[0]
for y in (60, 30, 0, -30, -60): print("field at x 400, z 15, y", y, round(float(f(np.array([[400.0, y, 15.0]]))[0]), 1))
