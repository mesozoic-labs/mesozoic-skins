"""splitleg.py : how far from the shank its skin reaches: folds of hip and knee and the crease at landing, for several zones."""
import sys
sys.path.insert(0, "/tmp/claude-0/s/175075497205/scratchpad/rig/allosaurus/work")
from walked import *
import measure
from sculptkit import crossing
made, shares = form(); bones = skeleton.bodies(); poser = Poser(bones); v, f = made["hide"]; old = rigging._own; step = rigging.step
walk = np.load(R / "build/walk3.npz")["poses"]; near = np.flatnonzero((v[:, 0] > -.3) & (v[:, 0] < 1.0) & (v[:, 2] > .55) & (v[:, 2] < 1.7)); new = np.full(len(v), -1); new[near] = np.arange(len(near)); g = new[f]; g = g[(g >= 0).all(1)]
L = measure.L; measure.GROUPS["some"] = [L(thigh_swing=-30, shin_knee=45), {"thigh_swing": -57, "shin_knee": 77}, L(shin_knee=84), L(shin_knee=40), {"left_thigh_swing": -12, "right_thigh_swing": 22}]
inside = [False]
for one in sys.argv[1:]:
    zone = None if one == "all" else list(map(float, one.split(",")))
    plain = rigging._leg
    def leg(p, at, own, zone=zone):
        line = [at[f"left_{n}"] for n in ("thigh", "shin", "foot", "tip_3")]
        mine = np.ones(len(p)) if zone is None else 1 - step(rigging.joints.outside(p, line[1:], zone[:2]), 0, zone[2])
        return plain(p, at, mine)
    rigging._leg = leg
    w = rigging.hide(v, np.asarray(shares["hide"], float), bones); rigging._leg = plain
    rows = measure.table("some", v, f, w, poser, False); cut = [len(crossing.itself(poser.places(v[near], w[near], walk[k]), g)) for k in (0, 18)]
    print(f"{one:16} folded", np.round(rows[:, 0], 1), "over-stretched", np.round(rows[:, 1]).astype(int), "crease at landing", cut, flush=True)
