"""python slab.py x0 x1 step z0 z1 step: y of the skin on the left (first met from outside), as a table seen from the side."""
import sys
from quick import *
f = Field = animal.hide() if len(sys.argv) < 8 else animal.bare()
x = np.arange(*map(float, sys.argv[1:4])); z = np.arange(*map(float, sys.argv[4:7]))[::-1]
print("z\\x   " + " ".join(f"{k:4.0f}" for k in x))
for one in z:
    p = np.column_stack([x, np.zeros(len(x)), np.full(len(x), one)]); out = []
    for q in p:
        try: out.append(f"{f.trace([q], (0, 1, 0), reach=480)[0, 1]:4.0f}")
        except ValueError: out.append("   .")
    print(f"{one:5.0f}  " + " ".join(out))
