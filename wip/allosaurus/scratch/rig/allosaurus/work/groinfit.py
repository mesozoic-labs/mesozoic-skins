"""groinfit.py : how far the walk and a few strong poses pull and fold the skin between leg and belly, for other borders between them (ROOTS["leg"]). Prints square centimeters of the sculpture, both sides."""
import sys, copy
sys.path.insert(0, "/tmp/claude-0/s/175075497205/scratchpad/rig/allosaurus/work")
from measure import *
made, shares = form(); bones = skeleton.bodies(); poser = Poser(bones); v, f = made["hide"]; jaw = np.asarray(shares["hide"], float)
x, y, z = v.T; near = (x > -.75) & (x < 1.0) & (z > .62); f = f[near[f].all(1)]; used = np.unique(f); new = np.zeros(len(v), int); new[used] = np.arange(len(used)); v, f, jaw = v[used], new[f], jaw[used]
walk = np.load(R / "build/final/walk.npz")["qpos"]; BASE = copy.deepcopy(rigging.ROOTS["leg"])
POSES = [("thigh -58, knee 75", {"left_thigh_swing": -58, "left_shin_knee": 75}), ("both -57, 77", {"thigh_swing": -57, "shin_knee": 77}), ("thigh 25", {"left_thigh_swing": 25}), ("thigh 65, knee 40", {"left_thigh_swing": 65, "left_shin_knee": 40}), ("turn -30", {"left_thigh_turn": -30}), ("spread 23.8", {"left_thigh_spread": 23.8})]
def row(q, w):
    turn, _ = poser.frames(q); now = poser.places(v, w, q); area, big, small, folded = strain(v, f, w, now, turn); area = 1e4 * area
    return np.array([area[big > 2].sum(), area[big > 3].sum(), area[big > 4].sum(), area[small < .4].sum(), area[folded].sum(), np.sort(big[area > 1e-6])[-40:].mean()])
def tell(name, change, extremes=True):
    rigging.ROOTS["leg"] = {**copy.deepcopy(BASE), **change}; w = rigging.hide(v, jaw, bones); rows = np.array([row(walk[k], w) for k in (0, 5, 9, 14, 18, 23, 27, 30, 33)])
    print(f"{name:34} walk, most of 9 moments: >2 {rows[:, 0].max():5.0f}  >3 {rows[:, 1].max():4.0f}  >4 {rows[:, 2].max():4.0f}  <0.4 {rows[:, 3].max():4.0f}  folded {rows[:, 4].max():4.1f}  strongest {rows[:, 5].max():4.1f}", flush=True)
    if extremes:
        for n, turns in POSES: r = row(poser.q(turns), w); print(f"      {n:28} >2 {r[0]:5.0f}  >3 {r[1]:5.0f}  >4 {r[2]:5.0f}  <0.4 {r[3]:5.0f}  folded {r[4]:6.1f}", flush=True)
    return w
if __name__ == "__main__":
    t = time.time(); tell("as it is", {}); print(f"{time.time() - t:.0f} s")
    M = BASE["middle"]
    def rows(**k): return tuple(k.get(f"z{int(round(100 * a))}", (a, b, c)) for a, b, c in M)
    tell("wider at 1.06: -.03 .22", {"middle": rows(z106=(1.06, -.03, .22))}, False)
    tell("wider at .98 and 1.06", {"middle": rows(z98=(.98, .02, .14), z106=(1.06, -.03, .22))}, False)
    tell("narrower own .10", {"own": (.10, .30, .12)}, False)
    tell("softer own .14 .30 .20", {"own": (.14, .30, .20)}, False)
    tell("no own", {"own": (.0, .0, .01)}, False)
