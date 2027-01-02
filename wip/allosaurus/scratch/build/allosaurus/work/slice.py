"""python slice.py z0,z1,.. x0 x1 step: how far out the skin lies on the left at places seen from the side."""
import sys
from quick import *
f = animal.hide()
zs = [float(k) for k in sys.argv[1].split(",")]; x = np.arange(float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]))
print("x      " + " ".join(f"{k:5.0f}" for k in x))
for z in zs:
    p = np.column_stack([x, np.full(len(x), 250.0), np.full(len(x), z)])
    out = []
    for q in p:
        try: out.append(f.trace([q], (0, 1, 0), reach=260)[0, 1])
        except ValueError: out.append(np.nan)
    print(f"z {z:5.0f} " + " ".join(f"{k:5.0f}" for k in out))
