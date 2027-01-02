"""groinsearch.py : looks for the border between leg and belly that the walk and the strong poses pull and fold least. Starts from ROOTS["leg"] and changes one number after the other."""
from groinfit import *
import json
NAMES = [("m", i, j) for i in range(4) for j in (1, 2)] + [("own", i) for i in range(3)] + [("below", i) for i in range(3)]
STEP = {"m": .03, "own": .03, "below": .03}; LOW, HIGH = -.12, .42
keel = (np.abs(v[:, 1]) < .03) & (v[:, 0] > .05) & (v[:, 0] < .75) & (v[:, 2] < 1.15)
def build(p):
    m = [list(r) for r in BASE["middle"]]; own, below = list(BASE["own"]), list(BASE["below"])
    for key, x in zip(NAMES, p):
        if key[0] == "m": m[key[1]][key[2]] = x
        elif key[0] == "own": own[key[1]] = x
        else: below[key[1]] = x
    return {"middle": tuple(map(tuple, m)), "own": tuple(own), "below": tuple(below)}
START = np.array([BASE["middle"][k[1]][k[2]] if k[0] == "m" else BASE[k[0]][k[1]] for k in NAMES], float)
home = poser.frames(poser.q({}))
def look(p, full=False):
    for i in range(4):
        if p[2 * i + 1] - p[2 * i] < .03: return 1e9, None
    if min(p[8:]) < .03 or p.min() < LOW or p.max() > HIGH: return 1e9, None
    rigging.ROOTS["leg"] = {**copy.deepcopy(BASE), **build(p)}; w = rigging.hide(v, jaw, bones); W = np.array([row(walk[k], w) for k in (0, 5, 14, 18, 23, 27, 30, 33)]); E = np.array([row(poser.q(t), w) for _, t in POSES[:4]])
    drag = 0
    for k in (0, 9, 27):
        q = walk[k]; turn, _ = poser.frames(q); now = poser.places(v[keel], w[keel], q); pos = poser.data.xpos[poser.ids][0]; drag = max(drag, np.linalg.norm((now - pos) @ turn[0] - (v[keel] - poser.rest[0]), axis=1).max())
    a, e = W.max(0), E.sum(0)
    cost = a[0] / 600 + a[1] / 200 + a[2] / 60 + a[3] / 350 + a[4] / 40 + e[1] / 3400 + e[2] / 1950 + e[3] / 5400 + 5 * max(0, e[4] / 2190 - .9) + 1.5 * e[4] / 2190 + 40 * max(0, drag - .02)
    return cost, (a, e, drag)
def say(name, r): a, e, drag = r[1]; print(f"{name:12} cost {r[0]:5.2f}  walk >2 {a[0]:4.0f} >3 {a[1]:4.0f} >4 {a[2]:3.0f} <.4 {a[3]:4.0f} folded {a[4]:4.1f} strongest {a[5]:3.1f} | strong poses >3 {e[1]:5.0f} >4 {e[2]:5.0f} <.4 {e[3]:5.0f} folded {e[4]:5.0f} | keel moves {1000 * drag:3.0f} mm", flush=True)
START = np.array([.0, .06, -.01, .155, -.02, .23, -.03, .33, .11, .33, .15, .25, .3, .23]); p = START.copy(); best = look(p); say("as it is", best); t = time.time()
for scale in (1, 1, .5, .33):
    for i, key in enumerate(NAMES):
        for way in (1, -1):
            moved = False
            while True:
                n = p.copy(); n[i] += way * scale * STEP[key[0]]; r = look(n)
                if r[0] < best[0] - 1e-3: p, best, moved = n, r, True
                else: break
            if moved: break
    say(f"step {scale}", best); json.dump(build(p), open(R / "build/groin_b.json", "w")); print("   ", {k: np.round(x, 3).tolist() for k, x in build(p).items()}, f"{time.time() - t:.0f} s", flush=True)
