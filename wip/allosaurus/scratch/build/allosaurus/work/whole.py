"""python whole.py OUT.npz [voxel] [limb voxel]: the whole animal roughly, mouth closed, each region at its own voxel."""
import sys
from quick import *
import arms, feet, legs, muscles, talons
from sculptkit import surface
from sculptkit.field import Field
def bare():
    f = Field(1.0); body.add(f); legs.add(f); return f
def hide():
    f, base = bare(), bare()
    muscles.add(f, base)
    feet.add(f); arms.add(f); talons.add_roots(f); talons.add_collars(f)
    f.floor(0, 6); feet.creases(f)
    return f
if __name__ == "__main__":
    big, small = (float(a) for a in (sys.argv[2:4] or (12, 6)))
    f = hide(); say(f"{len(f.rows)} shapes")
    made = {}
    parts_ = [("trunk", (-5044, -480, 380), (2010, 480, 2396), big), ("foot", (-200, -480, -4), (560, 480, 380), small), ("head", (2010, -240, 1600), (2956, 240, 2396), small)]
    vs, fs, n = [], [], 0
    for name, low, high, voxel in parts_:
        v, t = surface.carve(f, low, high, voxel); vs.append(v); fs.append(t + n); n += len(v); say(f"{name} {len(t):,}")
    v, t, _ = talons.horn(); 
    np.savez(sys.argv[1], hide_v=np.vstack(vs), hide_f=np.vstack(fs), claws_v=v, claws_f=t); say("saved")
