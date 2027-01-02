"""tune_bends.py NAME SECONDS : the same for one row of BENDS."""
import sys, json
sys.path.insert(0, "/tmp/claude-0/s/175075497205/scratchpad/rig/allosaurus/work")
from measure import *
kind, seconds = sys.argv[1], float(sys.argv[2])
made, shares = form(); bones = skeleton.bodies(); poser = Poser(bones); v, f = made["hide"]
c = v[f].mean(1); area0 = np.linalg.norm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), axis=1) / 2
at = {n: np.array(b.at) for n, b in bones.items()}
body, reach, poses = {
    "knee": ("left_shin", .36, [(1, L(shin_knee=84)), (1, L(shin_knee=60)), (2, L(shin_knee=30)), (2, L(shin_knee=-21)), (.6, L(shin_knee=-45))]),
    "ankle": ("left_foot", .26, [(1, L(foot_ankle=-80)), (2, L(foot_ankle=-40)), (1, L(foot_ankle=32)), (1, L(foot_ankle=15)), (.5, L(foot_tilt=12.9)), (.5, L(foot_turn=-20))]),
    "elbow": ("left_forearm", .17, [(1, L(forearm_elbow=52)), (2, L(forearm_elbow=30)), (1, L(forearm_elbow=-22))]),
    "wrist": ("left_hand", .13, [(1, L(hand_wrist=40)), (1, L(hand_wrist=-20))]),
}[kind]
near = np.linalg.norm(c - at[body], axis=1) < reach
rng = np.random.default_rng(1); pick = np.flatnonzero(near); pick = rng.choice(pick, min(4000, len(pick)), replace=False, p=area0[pick] / area0[pick].sum())
ids, local = np.unique(f[pick], return_inverse=True); local = local.reshape(-1, 3); p = v[ids]; jaw = np.zeros(len(p)); qs = [(k, poser.q(t)) for k, t in poses]
parent = at[bones[body].parent]; child = {"left_shin": "left_foot", "left_foot": "left_toe_3", "left_forearm": "left_hand", "left_hand": "left_finger_2"}[body]


def energy(say=False):
    w = rigging.hide(p, jaw, bones); total, out = 0.0, []
    for k, q in qs:
        turn, shift = poser.frames(q); now = poser.places(p, w, q)
        area, big, small, folded = strain(p, local, w, now, turn)
        # How much thinner the limb gets: the skin against the lines of its bones.
        ends = [turn[i] @ x + shift[i] for i, x in ((list(bones).index(bones[body].parent), parent), (list(bones).index(body), at[body]), (list(bones).index(body), at[child]))]
        from sculptkit.surface import from_segments
        r0 = from_segments(p, np.array([parent, at[body]]), np.array([at[body], at[child]]))[0].min(1); r1 = from_segments(now, np.array(ends[:2]), np.array(ends[1:]))[0].min(1)
        thin = np.clip(1 - r1 / r0 - .05, 0, 1) ** 2
        e = np.clip(big - 1.25, 0, 3) ** 2 + 2 * np.clip(.65 - small, 0, None) ** 2 + 2.5 * folded
        total += k * (e.mean() + 2.5 * thin.mean()); out.append((e.mean(), 2.5 * thin.mean(), folded.mean()))
    if say: print("   parts", " ".join(f"{a:.3f}/{b:.3f}/{c:.3f}" for a, b, c in out))
    return total


row = rigging.BENDS[kind] = list(rigging.BENDS[kind]); steps = [.015, .2, .15, .04]
start = time.time(); best = energy(True); print(f"start {best:.4f}, one look {time.time() - start:.2f} s", row)
first = list(steps)
while time.time() - start < seconds and max(a / b for a, b in zip(steps, first)) > .12:
    for i in range(4):
        for way in (1, -1):
            old = row[i]; row[i] = old + way * steps[i]; ok = row[0] > .012 and row[1] >= 0 and row[2] >= 0 and .02 < row[3] < .4
            new = energy() if ok else 1e9
            if new < best - 1e-5: best = new; steps[i] *= 1.3; break
            row[i] = old
        else: steps[i] *= .55
energy(True); print(f"{time.time() - start:.0f} s {best:.4f}", kind, [round(x, 3) for x in row])
