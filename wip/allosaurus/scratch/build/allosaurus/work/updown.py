"""updown.py x z0 z1 step [x ...]: y of the skin on the left over the height, and by how many degrees the slope turns from place to place."""
from quick import *
z = np.arange(*map(float, sys.argv[2:5])); f = animal.hide()
print("z      " + " ".join(f"{k:5.0f}" for k in z))
for x in [float(sys.argv[1]), *map(float, sys.argv[5:])]:
    y = []
    for k in z:
        try: y.append(f.trace([[x, 0.0, k]], (0, 1, 0), reach=480)[0, 1])
        except ValueError: y.append(np.nan)
    a = np.degrees(np.arctan(np.gradient(y, z)))
    print(f"x {x:5.0f}" + " ".join(f"{k:5.1f}" for k in y)); print("  slope" + " ".join(f"{k:5.0f}" for k in a))
