"""groinsearch_f.py : the search once more, with the poses that are really shown, with an eye on calf, front of the shank and the line of the belly, and with a border that may lean outward ahead of the knee."""
from groinfit import *
import json
NAMES = [("m", i, j) for i in range(4) for j in (1, 2)] + [("own", i) for i in range(4)] + [("lean", 0), ("lean", 1)]; STEP = [.03] * 12 + [.05, .25]; LOW, HIGH = [-.14] * 8 + [0, .05, .15, .05] + [.1, -.5], [.42] * 8 + [.12, .25, .42, .3] + [.5, 1.2]
still = dict(np.load(R / "build/stills.npz")); mid = v[f].mean(1); knee, ankle = (np.array(bones[n].at) for n in ("left_shin", "left_foot")); way = ankle - knee; t_ = np.clip((mid - knee) @ way / (way @ way), 0, 1); off = np.linalg.norm(mid - knee - t_[:, None] * way, axis=1)
calf = (mid[:, 2] < .93) & (mid[:, 2] > .62) & (mid[:, 1] > 0); front = (off < .20) & (mid[:, 1] > .12) & (mid[:, 2] < 1.05) & (mid[:, 2] > .62) & (mid[:, 0] > knee[0] + (mid[:, 2] - knee[2]) * way[0] / way[2])
belly = (np.abs(mid[:, 1]) < .16) & (mid[:, 0] > .05) & (mid[:, 0] < .95) & (mid[:, 2] < 1.12) & ((off > .19) | (mid[:, 1] < .09)); keel = (np.abs(v[:, 1]) < .03) & (v[:, 0] > .05) & (v[:, 0] < .75) & (v[:, 2] < 1.15)
print("faces: calf", calf.sum(), "front", front.sum(), "belly", belly.sum())
def build(p):
    m = [list(r) for r in BASE["middle"]]; out = {"own": list(BASE["own"]), "lean": list(BASE["lean"])}
    for key, x in zip(NAMES, p):
        if key[0] == "m": m[key[1]][key[2]] = float(x)
        else: out[key[0]][key[1]] = float(x)
    return {"middle": tuple(map(tuple, m)), "own": tuple(out["own"]), "lean": tuple(out["lean"])}
START = np.array([BASE["middle"][k[1]][k[2]] if k[0] == "m" else BASE[k[0]][k[1]] for k in NAMES], float)
def row(q, w):
    turn, _ = poser.frames(q); now = poser.places(v, w, q); area, big, small, folded = strain(v, f, w, now, turn); area = 1e4 * area
    return np.array([area[big > 2].sum(), area[big > 3].sum(), area[big > 4].sum(), area[small < .4].sum(), area[folded].sum(), area[calf & ((big > 1.25) | (small < .8))].sum(), area[front & ((big > 1.35) | (small < .7))].sum(), area[belly & (small < .55)].sum()])
REST = None
def look(p):
    global REST
    if any(p[2 * i + 1] - p[2 * i] < .03 for i in range(4)) or (p < np.array(LOW) - 1e-9).any() or (p > np.array(HIGH) + 1e-9).any(): return 1e9, None
    rigging.ROOTS["leg"] = {**copy.deepcopy(BASE), **build(p)}; w = rigging.hide(v, jaw, bones); W = np.array([row(walk[k], w) for k in (0, 9, 18, 23, 27, 30, 33)]).max(0); F, L = row(still["feeding"], w), row(still["resting"], w); E = sum(row(poser.q(t), w) for _, t in (POSES[0], POSES[3])); drag = 0
    for k in (0, 9, 27):
        q = walk[k]; turn, _ = poser.frames(q); now = poser.places(v[keel], w[keel], q); pos = poser.data.xpos[poser.ids][0]; drag = max(drag, np.linalg.norm((now - pos) @ turn[0] - (v[keel] - poser.rest[0]), axis=1).max())
    q = still["feeding"]; turn, _ = poser.frames(q); now = poser.places(v[keel], w[keel], q); pos = poser.data.xpos[poser.ids][0]; pulled = np.linalg.norm((now - pos) @ turn[0] - (v[keel] - poser.rest[0]), axis=1).max()
    x = np.concatenate([W, F, L, E])
    if REST is None: REST = np.maximum(x, 5)
    r = x / REST; w8, f8, l8, e8 = r[:8], r[8:16], r[16:24], r[24:]
    cost = .7 * w8[0] + 1.5 * w8[1] + w8[2] + w8[3] + 1.5 * w8[4] + 4 * max(0, w8[5] - 1.05) + 2 * w8[7] + f8[4] + .7 * f8[3] + .7 * f8[1] + 1.5 * f8[6] + 1.5 * f8[7] + 2 * max(0, f8[5] - 1.05) + l8[4] + .5 * l8[1] + .7 * l8[6] + 2 * max(0, l8[5] - 1.05) + e8[4] + .5 * e8[2] + 40 * max(0, drag - .02) + 50 * max(0, pulled - .012)
    return cost, (W, F, L, E, drag, pulled)
def say(name, r):
    *x, drag, pulled = r[1]; print(f"{name:9} cost {r[0]:5.2f} keel {1000 * drag:3.0f}, {1000 * pulled:3.0f} mm | " + " | ".join(f"{n} >3 {a[1]:4.0f} >4 {a[2]:4.0f} <.4 {a[3]:4.0f} fold {a[4]:4.0f} calf {a[5]:3.0f} front {a[6]:3.0f} belly {a[7]:3.0f}" for n, a in zip(("walk", "feeding", "resting", "strong"), x)), flush=True)
if __name__ == "__main__":
    t = time.time(); p = START.copy(); best = look(p); say("as it is", best); name = sys.argv[1]
    for a in sys.argv[2:]:
        c = json.load(open(a)); q = START.copy()
        for i, k in enumerate(NAMES):
            if k[0] == "m": q[i] = c["middle"][k[1]][k[2]]
            elif k[0] in c: q[i] = c[k[0]][k[1]]
        r = look(q); say(Path(a).stem, r)
        if r[0] < best[0]: p, best = q, r
    for scale in (1, 1, .5, .5, .33):
        for i, key in enumerate(NAMES):
            for way_ in (1, -1):
                moved = False
                while True:
                    n = p.copy(); n[i] += way_ * scale * STEP[i]; r = look(n)
                    if r[0] < best[0] - 2e-3: p, best, moved = n, r, True
                    else: break
                if moved: break
        say(f"step {scale}", best); json.dump(build(p), open(R / f"build/{name}.json", "w")); print("   ", {k: np.round(x, 3).tolist() for k, x in build(p).items()}, f"{time.time() - t:.0f} s", flush=True)
