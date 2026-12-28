"""How far apart the two swings are between which the rounds flip, and what the optimizer thinks of each."""
import pickle, mujoco, numpy as np
import stick
from pathlib import Path
from sculptkit import biped, rig, walk as kit
from table import WALK
skin = pickle.load(Path("foot/skin.pkl").open("rb"))
bones = stick.bones()
model = rig.load("foot/stick.xml")
log = []
inner = kit._softest
def softest(y, judge, effort, rounds=60):
    out = inner(y, judge, effort, rounds)
    bends = np.vstack([np.diff(np.eye(len(y)), k, axis=0) for k in (2, 3)])
    rows, short = judge(out)
    log.append((((bends @ out * effort) ** 2).sum(), np.clip(short, 0, None).max(), out))
    return out
kit._softest = softest
class Told(biped.Walk):
    kept = []
    def poses(self, at, start=None):
        log.clear()
        out = super().poses(at, start)
        self.kept.append((out[0], list(log)))
        return out
w = Told(model, bones, stick.NAMES, WALK, skin, 0.03)
w.kept.clear()
w(rounds=9)
names = [model.joint(j).name for j in range(1, model.njnt)]
for a, b in ((4, 5), (5, 6), (6, 7), (7, 8), (8, 9)):
    (p, la), (q, lb) = w.kept[a], w.kept[b]
    d = np.degrees(np.abs(p - q)[:, 7:])
    i, j = np.unravel_index(d.argmax(), d.shape)
    print(f"round {a} to {b}: joints differ by at most {d.max():.2f} degrees ({names[j]} at {i});",
          "price of the left swings", [f"{x[0]:.6f}/{1000 * x[1]:.2f}" for x in lb[:3]])
