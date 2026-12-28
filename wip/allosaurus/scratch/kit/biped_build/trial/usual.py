"""Largest step and change of a step of the side toes for the tables and skeletons that will be used."""
import os, sys, copy
import numpy as np
from sculptkit import biped, walk
from table import WALK
STEEP = [[0, -14], [0.15, -8], [0.45, 7], [0.66, 20], [0.84, 33], [1, 44]]
def rows():
    import stick, allo
    yield "stick", stick, WALK["hind"], 31.2
    for middle, level in (("1,1,2", ""), ("2,2,4", ""), ("1,1,2", "1")):
        allo.MIDDLE = dict(zip("324", map(int, middle.split(",")))); os.environ.pop("LEVEL", None)
        if level: os.environ["LEVEL"] = "1"
        for frames in (31.2, 27.3):
            yield f"evidence {middle}{' level' if level else ''} {frames}", allo, WALK["hind"] | {"lean": STEEP, "roots": [0.52, 1.10, 56]}, frames
for name, m, c, frames in rows():
    at = {n: np.array(b.at) for n, b in m.bones().items()}; skin = m.skin(); s0 = at["left_toe_3"]
    foot = biped.Foot(m.LEG, at, skin, c); out = []
    for shift in np.linspace(0, 1, 7):
        share = np.arange(shift / frames, 1 + 1e-9, 1 / frames); ahead, high, root, joints = foot(share); l = foot.lean(share)
        for toe in "24":
            start, middle = at[f"left_toe_{toe}"], at[f"left_tip_{toe}"]; sole = walk.Sole(skin[f"tip_{toe}"], middle)
            x, z = biped._turned((start - s0)[[0, 2]], l); first = joints[f"toe_{toe}_bend"] + l; tip = first + joints[f"tip_{toe}_bend"]
            dx, dz = biped._turned((middle - start)[[0, 2]], first); rolled, up = sole(tip)
            over = 1000 * (high + z + dz - up); slip = 1000 * (ahead + x + dx - (middle - s0)[0] - rolled); on = (over < 2) & (share > c["flat"])
            rel = np.degrees(np.stack([joints[f"toe_{toe}_bend"], joints[f"tip_{toe}_bend"]]))
            out.append((np.abs(np.diff(rel, 2, axis=1)).max(), np.abs(np.diff(rel, axis=1)).max(), np.ptp(slip[on]), np.abs(np.diff(slip)[on[1:]]).max(), over[(share > 0.5) & (share < 0.8)].max(), over[-1], over.min()))
    out = np.array(out)
    print(f"  {name:28} change {out[:, 0].max():5.1f}  step {out[:, 1].max():5.1f}  slides {out[:, 2].max():5.1f}, in a frame {out[:, 3].max():4.1f}  hovers {out[:, 4].max():4.1f} mm, at the end {out[:, 5].max():4.0f}, lowest {out[:, 6].min():5.1f}")
