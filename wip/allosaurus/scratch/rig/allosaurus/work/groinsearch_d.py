"""groinsearch_d.py : the search of groinsearch.py with a border round the shank that may lie farther back, and with an eye on the calf."""
from groinfit import *
import json
NAMES = [("m", i, j) for i in range(4) for j in (1, 2)] + [("own", i) for i in range(4)]; LOW, HIGH = -.14, .42
keel = (np.abs(v[:, 1]) < .03) & (v[:, 0] > .05) & (v[:, 0] < .75) & (v[:, 2] < 1.15); middle = v[f].mean(1); calf = (middle[:, 2] < .93) & (middle[:, 2] > .62)
def build(p):
    m = [list(r) for r in BASE["middle"]]; own = list(BASE["own"])
    for key, x in zip(NAMES, p):
        if key[0] == "m": m[key[1]][key[2]] = float(x)
        else: own[key[1]] = float(x)
    return {"middle": tuple(map(tuple, m)), "own": tuple(own)}
START = np.array([BASE["middle"][k[1]][k[2]] if k[0] == "m" else BASE[k[0]][k[1]] for k in NAMES], float)
def row(q, w):
    turn, _ = poser.frames(q); now = poser.places(v, w, q); area, big, small, folded = strain(v, f, w, now, turn); area = 1e4 * area; c = area[calf]
    return np.array([area[big > 2].sum(), area[big > 3].sum(), area[big > 4].sum(), area[small < .4].sum(), area[folded].sum(), np.sort(big[area > 1e-6])[-40:].mean(), c[(big[calf] > 1.25) | (small[calf] < .8)].sum()])
def look(p):
    for i in range(4):
        if p[2 * i + 1] - p[2 * i] < .03: return 1e9, None
    if p[9] < .05 or p[10] < .15 or p[11] < .05 or not 0 <= p[8] <= .15 or p.min() < LOW or p.max() > HIGH: return 1e9, None
    rigging.ROOTS["leg"] = {**copy.deepcopy(BASE), **build(p)}; w = rigging.hide(v, jaw, bones); W = np.array([row(walk[k], w) for k in (0, 5, 14, 18, 23, 27, 30, 33)]); E = np.array([row(poser.q(t), w) for _, t in POSES[:4]])
    drag = 0
    for k in (0, 9, 27):
        q = walk[k]; turn, _ = poser.frames(q); now = poser.places(v[keel], w[keel], q); pos = poser.data.xpos[poser.ids][0]; drag = max(drag, np.linalg.norm((now - pos) @ turn[0] - (v[keel] - poser.rest[0]), axis=1).max())
    a, e = W.max(0), E.sum(0); c = W[:, 6].max() + E[:, 6].max() / 3
    cost = a[0] / 600 + a[1] / 200 + a[2] / 60 + a[3] / 350 + a[4] / 40 + e[1] / 3400 + e[2] / 1950 + e[3] / 5400 + 5 * max(0, e[4] / 2190 - .95) + 1.5 * e[4] / 2190 + 40 * max(0, drag - .02) + 4 * max(0, c / CALF - 1.02)
    return cost, (a, e, drag, c)
def say(name, r): a, e, drag, c = r[1]; print(f"{name:10} cost {r[0]:5.2f}  walk >2 {a[0]:4.0f} >3 {a[1]:4.0f} >4 {a[2]:3.0f} <.4 {a[3]:4.0f} folded {a[4]:4.1f} strongest {a[5]:3.1f} calf {c:4.0f} | strong poses >3 {e[1]:5.0f} >4 {e[2]:5.0f} <.4 {e[3]:5.0f} folded {e[4]:5.0f} | keel moves {1000 * drag:3.0f} mm", flush=True)
CALF = 1e9; CALF = look(START)[1][3]; best = look(START); say("as it is", best); t = time.time()
if __name__ == "__main__":
    p = np.array([-.03, .03, -.01, .14, -.03, .20, -.06, .30, .05, .10, .30, .12]); r = look(p); say("guess", r)
    if r[0] < best[0]: best = r
    else: p = START.copy()
    for scale in (1, 1, .5, .33):
        for i, key in enumerate(NAMES):
            for way in (1, -1):
                moved = False
                while True:
                    n = p.copy(); n[i] += way * scale * .03; r = look(n)
                    if r[0] < best[0] - 1e-3: p, best, moved = n, r, True
                    else: break
                if moved: break
        say(f"step {scale}", best); json.dump(build(p), open(R / "build/groin_d.json", "w")); print("   ", {k: np.round(x, 3).tolist() for k, x in build(p).items()}, f"{time.time() - t:.0f} s", flush=True)
