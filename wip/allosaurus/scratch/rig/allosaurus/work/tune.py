"""tune.py leg|arm SECONDS : moves the numbers of ROOTS step by step to where the skin is stretched, squeezed and folded least."""
import sys, json, copy
sys.path.insert(0, "/tmp/claude-0/s/175075497205/scratchpad/rig/allosaurus/work")
from measure import *
kind, seconds = sys.argv[1], float(sys.argv[2])
made, shares = form(); bones = skeleton.bodies(); poser = Poser(bones); v, f = made["hide"]
c = v[f].mean(1); area0 = np.linalg.norm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), axis=1) / 2
if kind == "leg":
    box = (c[:, 0] > -1.0) & (c[:, 0] < 1.1) & (c[:, 2] > .8) & (c[:, 1] > -.15)
    poses = [(1, L(thigh_swing=-58, shin_knee=75)), (2, L(thigh_swing=-30, shin_knee=45)), (4, {"left_thigh_swing": -12, "right_thigh_swing": 22}), (4, {"left_thigh_swing": 22, "right_thigh_swing": -12}), (.6, L(thigh_swing=65, shin_knee=40)),
             (.7, L(thigh_spread=23.8)), (.7, L(thigh_spread=-11)), (.7, L(thigh_turn=26)), (.7, L(thigh_turn=-30)), (.5, {"thigh_swing": -58, "shin_knee": 75, "thigh_spread": 10})]
else:
    box = (c[:, 0] > .7) & (c[:, 0] < 1.7) & (c[:, 2] > 1.0) & (c[:, 1] > .0)
    poses = [(1, L(upper_arm_swing=57)), (2, L(upper_arm_swing=25)), (1, L(upper_arm_swing=-21)), (1, L(upper_arm_spread=45)), (1.5, L(upper_arm_spread=20, upper_arm_swing=20)), (1, L(upper_arm_swing=-5, forearm_elbow=31))]
rng = np.random.default_rng(1); pick = np.flatnonzero(box); pick = rng.choice(pick, min(4500, len(pick)), replace=False, p=area0[pick] / area0[pick].sum())
ids, local = np.unique(f[pick], return_inverse=True); local = local.reshape(-1, 3); p = v[ids]; jaw = np.zeros(len(p))
m = p[local].mean(1); seen = np.where((np.abs(m[:, 1]) < .15) & (m[:, 2] < 1.15) & (m[:, 0] < .45), .25, 1.0)
qs = [(k, poser.q(t)) for k, t in poses]
joint = np.array(bones["left_thigh" if kind == "leg" else "left_upper_arm"].at); names = list(bones); own = [i for i, n in enumerate(names) if n.startswith("left_") and any(k in n for k in (("thigh", "shin", "foot", "toe", "tip") if kind == "leg" else ("arm", "hand", "finger", "claw", "middle")))]


def energy(say=False):
    w = rigging.hide(p, jaw, bones); total, out = 0.0, []
    leg = w[:, own].sum(1)
    for k, q in qs:
        turn, _ = poser.frames(q); now = poser.places(p, w, q)
        area, big, small, folded = strain(p, local, w, now, turn)
        e = (np.clip(big - 1.3, 0, 3) ** 2 + 2 * np.clip(.65 - small, 0, None) ** 2 + 1.5 * folded) * seen
        r0, r1 = np.hypot(p[:, 0] - joint[0], p[:, 2] - joint[2]), np.hypot(now[:, 0] - joint[0], now[:, 2] - joint[2])
        shrink = (np.clip(1 - r1 / np.maximum(r0, .15) - .04, 0, 1) ** 2 * (np.abs(p[:, 1]) > .2) * (p[:, 1] > 0)).mean() * 12
        belly = (((now - p) ** 2).sum(1) * (np.abs(p[:, 1]) < .12) * (p[:, 2] < 1.15) * (p[:, 0] > .33)).mean() * 20 if kind == "leg" else 0
        total += k * (e.mean() + shrink + belly); out.append((e.mean(), shrink, belly, folded.mean()))
    if kind == "leg":
        knee = np.array(bones["left_shin"].at); by = np.hypot(p[:, 0] - knee[0], p[:, 2] - knee[2])
        firm = ((p[:, 2] < 1.04) | (by < .16)) * (p[:, 1] > .13) * 60
        other = w[:, [names.index(n.replace("left_", "right_")) for n in (names[i] for i in own)]].sum(1)
        keep = (np.clip(1 - leg, 0, 1) ** 2 * firm * (p[:, 1] > 0)).mean() + (other ** 2 * (p[:, 1] > .05) * (p[:, 2] < 1.0)).mean() * 60
    else: keep = (np.clip(1 - leg, 0, 1) ** 2 * (np.linalg.norm(p - np.array(bones["left_forearm"].at), axis=1) < .07)).mean() * 30 + (np.clip(1 - leg, 0, 1) ** 2 * (p[:, 2] < 1.2) * (p[:, 1] > .21) * (p[:, 0] > 1.05)).mean() * 30
    if say: print("   parts", " ".join(f"{a:.3f}/{b:.3f}/{c:.3f}/{d:.3f}" for a, b, c, d in out), f"keep {keep:.3f}")
    return total + keep


C = rigging.ROOTS[kind]; C["middle"] = [list(r) for r in C["middle"]]
for name in ("ahead", "behind", "away", "above", "own", "ends"): C[name] = list(C[name])
where = [(C, "up", .03), *[(C[n], i, s) for n, s in (("ahead", 8), ("behind", 8), ("away", .08), ("above", .05), ("ends", .06)) for i in (0, 1)], *[(C["own"], i, .03) for i in range(3)], *[(r, i, .03) for r in C["middle"][1:] for i in (1, 2)]]
start = time.time(); best = energy(True); print(f"start {best:.4f}, {len(where)} numbers, one look {time.time() - start:.2f} s")
steps = [s for *_, s in where]
while time.time() - start < seconds and max(s / w0[2] for s, w0 in zip(steps, where)) > .12:
    for i, (d, key, _) in enumerate(where):
        for way in (1, -1):
            old = d[key]; d[key] = old + way * steps[i]
            ok = all(r[1] + .015 <= r[2] for r in C["middle"]) and C["ahead"][0] + 15 < C["ahead"][1] and C["behind"][0] + 15 < C["behind"][1] and C["above"][0] + .05 < C["above"][1] and C["away"][0] + .08 < C["away"][1] and C["ahead"][1] < 150 and C["behind"][1] < 170 and C["ends"][1] - C["ends"][0] > .08
            ok = ok and C["own"][2] > .03 and C["own"][0] > .03 and C["own"][1] > .1
            if kind == "leg": ok = ok and .14 <= C["own"][0] < .24 and C["own"][1] == .3 and C["middle"][1][1] > -.05 and C["middle"][1][2] < .1 and C["middle"][2][2] < .2 and all(r[1] > -.13 for r in C["middle"])
            new = energy() if ok else 1e9
            if new < best - 1e-5: best = new; steps[i] *= 1.3; break
            d[key] = old
        else: steps[i] *= .55
        if time.time() - start > seconds: break
    print(f"{time.time() - start:5.0f} s  {best:.4f}", flush=True)
energy(True)
text = json.dumps({k: (round(x, 3) if not isinstance(x, list) else [[round(a, 3) for a in r] if isinstance(r, list) else round(r, 3) for r in x]) for k, x in C.items()})
print(text); (R / f"build/tuned_{kind}.json").write_text(text)
