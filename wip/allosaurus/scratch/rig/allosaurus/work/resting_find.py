import sys
sys.path.insert(0, "/tmp/claude-0/s/175075497205/scratchpad/rig/allosaurus/work")
from walked import *
from scipy.optimize import minimize
from sculptkit import walk as kit
made, w, bones = rigged(); model = model_of(bones); walked = gait.prepared(model, bones, made, w); data = mujoco.MjData(model); print("MISS", kit.MISS, "ASKEW", kit.ASKEW)
base = gait.MOVES["resting"]; turns = gait._both({"thigh_spread": 0, "thigh_turn": 3, "foot_turn": 0}) | base["turns"]; lim = model.jnt_range[1:]
start = np.array([1.074, .615, .05, 7.863, -74.786, -17.256]); scale = np.array([.01, .02, .02, 2, 2, 1.0]); last = {}
v = made["hide"][0]; t = w["hide"]; main = t.argmax(1); nm = list(bones); poser = Poser(bones)
seat = np.flatnonzero(np.isin(main, [nm.index("trunk"), nm.index("tail_1")]) & (v[:, 2] < 1.45) & (np.abs(v[:, 1]) < .2))[::6]
heel = np.flatnonzero(np.isin(main, [nm.index("left_foot"), nm.index("left_shin")]) & (v[:, 2] > .33) & (v[:, 2] < .56) & (v[:, 0] < .0))[::3]
def lows(q): return poser.places(v[seat], t[seat], q)[:, 2].min(), poser.places(v[heel], t[heel], q)[:, 2].min()
old = rig.Reach.__call__
def spy(self, *a, **k): out = old(self, *a, **k); last["miss"] = out[1]; return out
rig.Reach.__call__ = spy; kit.MISS = 99


def pose(x):
    c = base | {"lower": x[0], "pitch": x[5], "feet": {f"{s}_hind": [x[1], x[2], x[3], x[4]] for s in ("left", "right")}, "turns": turns}
    return gait._lying(walked, c)


def cost(u):
    x = start + u * scale; q = pose(x); room = np.degrees(np.minimum(q[7:] - lim[:, 0], lim[:, 1] - q[7:])); legs = room[[i for i in range(len(lim)) if any(k in model.joint(i + 1).name for k in ("thigh", "shin", "foot", "toe"))]]
    a, b = lows(q); return (last["miss"] * 400) ** 2 + 2e3 * (a + .004) ** 2 + 2e3 * (b + .002) ** 2 + .03 * (u ** 2).sum() + 2 * (np.clip(.6 - legs, 0, 1) ** 2).sum()


r = minimize(cost, np.zeros(6), method="Nelder-Mead", options={"maxfev": 300, "initial_simplex": np.vstack([np.zeros(6), 1.5 * np.eye(6)])}); x = start + r.x * scale; q = pose(x)
print("seat and heel", np.round(lows(q), 3)); print("found lower, ahead, aside, turned, lean, pitch", np.round(x, 3), "cost", round(r.fun, 2), "miss", round(last["miss"], 4)); d = np.degrees(q[7:])
print({model.joint(i + 1).name: (round(float(d[i]), 1), np.round(np.degrees(lim[i]), 1).tolist()) for i in range(len(lim)) if model.joint(i + 1).name.startswith("left_") and any(k in model.joint(i + 1).name for k in ("thigh", "shin", "foot"))})
np.savez(R / "build/resting.npz", resting=q)
