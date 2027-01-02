"""cross.py z x0 x1 step: y of the skin on the left along x at one height, for each layer of the build."""
from quick import *
from sculptkit.field import Field
z = float(sys.argv[1]); x = np.arange(*map(float, sys.argv[2:5]))
layers = {"trunk": animal.bare(limbs=False), "bare": animal.bare(), "hide": animal.hide()}
fl = Field(); fl.volume(*animal.flesh(), blend=0, side=1); layers["flesh"] = fl
print("x       " + " ".join(f"{k:5.0f}" for k in x))
for n in ("trunk", "bare", "flesh", "hide"):
    out = []
    for k in x:
        try: out.append(layers[n].trace([[k, 0.0, z]], (0, 1, 0), reach=480)[0, 1])
        except ValueError: out.append(np.nan)
    print(f"{n:7} " + " ".join(f"{k:5.1f}" for k in out))
