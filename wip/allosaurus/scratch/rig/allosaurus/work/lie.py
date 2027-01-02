"""lie.py : numbers for the pose at rest on the ground: the legs as the evidence has them, the tail laid on the ground, the hands beside the feet.
Prints the turns in degrees, and saves the pose in build/lie.npz."""
import sys, pickle
sys.path.insert(0, "/tmp/claude-0/s/175075497205/scratchpad/rig/allosaurus/work")
from bench import *
from scipy.optimize import least_squares
made, shares = form(); bones = skeleton.bodies(); poser = Poser(bones); names = list(bones); at = {n: np.array(b.at) for n, b in bones.items()}
v = np.vstack([made["hide"][0], made["claws"][0]]); w = rigging.weights(made, shares, bones); w = np.vstack([w["hide"], w["claws"]]); main = w.argmax(1)
TAIL = [f"tail_{i}" for i in range(1, 12)]; rest = np.array([at[n] for n in TAIL] + [v[v[:, 0].argmin()]])
slope0 = np.degrees(np.arctan2(rest[1:, 2] - rest[:-1, 2], -(rest[1:, 0] - rest[:-1, 0])))   # up going back is more than 0
print("slopes of the tail in the sculpture, going back:", np.round(slope0, 1))
HIP, FRONT = 1.703 - 1.074, 17.256
tail = np.flatnonzero(np.isin(main, [names.index(n) for n in TAIL]))[::25]; owner = main[tail]
want = np.interp(-rest[:-1, 0], [0.3, 0.55, 0.9, 1.25, 1.6, 2.0, 2.5, 5], [-15, -21, -22, -15, -9, -4, -3, -3])
first = np.diff(np.r_[FRONT * -1.0, want - slope0])   # turn of each joint: what the piece turns more than the one before


def pose(p): return poser.q({"up": HIP - at["trunk"][2], "pitch": -FRONT, **{f"{n}_pitch": x for n, x in zip(TAIL, p)}})


def lows(p):
    now = poser.places(v[tail], w[tail], pose(p)); return np.array([now[owner == names.index(n), 2].min() for n in TAIL])


lim = np.array([[b[2:4] for b in bones[n].joints if b[0].endswith("pitch")][0] for n in TAIL]); print("first guess", np.round(first, 1), "lowest skin", np.round(lows(first), 3))
def miss(p):
    low = lows(p); return np.r_[40 * low[5:], 60 * np.minimum(low[:5], 0), 0.05 * (p - first), 0.12 * np.diff(p, 2)]
r = None if 'arms' in sys.argv else least_squares(miss, np.clip(first, *(lim.T * .9)), bounds=(lim[:, 0] * .95, lim[:, 1] * .95), diff_step=.02, max_nfev=12)
if r is not None: print("tail", {n: round(float(x), 1) for n, x in zip(TAIL, r.x)}, "lowest skin", np.round(lows(r.x), 3))

arm = np.flatnonzero(np.isin(main, [i for i, n in enumerate(names) if n.startswith("left_") and any(k in n for k in ("hand", "finger", "middle", "claw"))]))[::3]
print("parts of the hand:", {n: 0 for n in []})
for swing, elbow, wrist, spread, curl in ((-14, 38, -14, 8, 20), (-12, 34, -20, 8, 20), (-8, 34, -18, 8, 20), (-8, 38, -20, 8, 20)):
    q = poser.q({"up": HIP - at["trunk"][2], "pitch": -FRONT, **{f"back_{i}_pitch": 2.1 for i in (1, 2, 3)}, "upper_arm_swing": swing, "forearm_elbow": elbow, "hand_wrist": wrist, "upper_arm_spread": spread, "finger_2_curl": .6 * curl, "middle_2_curl": curl, "claw_2_curl": 1.6 * curl, "finger_3_curl": .5 * curl, "middle_3_curl": curl, "claw_3_curl": 1.5 * curl, "finger_1_curl": .4 * curl, "claw_1_curl": curl})
    now = poser.places(v[arm], w[arm], q); k = np.argsort(now[:, 2])[:1]; d = poser.data; own = {names[j].removeprefix("left_"): int(round(1000 * now[main[arm] == j, 2].min())) for j in np.unique(main[arm])}
    print((swing, elbow, wrist, spread, curl), own, "elbow", np.round(d.body("left_forearm").xpos, 2), "wrist", np.round(d.body("left_hand").xpos, 2))
