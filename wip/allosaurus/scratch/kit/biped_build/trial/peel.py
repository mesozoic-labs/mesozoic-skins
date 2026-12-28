"""When the side toes should leave the ground: how far their tips slip and when they lift for several ends of their bends."""
import sys
import allo
if "stick" not in sys.argv: sys.modules["stick"] = allo
import stick
import numpy as np
from sculptkit import biped, surface, walk
from allo_walk import STEEP
from variants import changed
np.set_printoptions(linewidth=220, suppress=True)
c = changed(hind__lean=STEEP, hind__roots=[0.52, 1.10, 56])["hind"] if "stick" not in sys.argv else changed()["hind"]
at = {n: np.array(b.at) for n, b in stick.bones().items()}; skin = stick.skin()
frames = 31.2  # of a time on the ground at 48 frames and 0.65
share = np.arange(0, 1, 1 / frames)
s0 = at["left_toe_3"]
for peel in (99, 20, 15, 10, 7, 4):
    foot = biped.Foot(stick.LEG, at, skin, c)
    kept = []
    for off, heights, bend, curl in foot.others:
        n = int(np.searchsorted(curl, np.deg2rad(peel)))
        kept.append((off, heights[:n], bend[:n], curl[:n]))
    foot.others = kept
    ahead, high, root, joints = foot(share); lean = foot.lean(share)
    print(f"the last bones rise by up to {peel} degrees")
    for toe in "24":
        start, middle = at[f"left_toe_{toe}"], at[f"left_tip_{toe}"]
        sole = walk.Sole(skin[f"tip_{toe}"], middle); way = (middle - start)[[0, 2]]
        x, z = biped._turned((start - s0)[[0, 2]], lean); Rx, Rz = ahead + x, high + z
        first = joints[f"toe_{toe}_bend"] + lean; tip = first + joints[f"tip_{toe}_bend"]
        dx, dz = biped._turned(way, first)
        rolled, up = sole(tip)
        slip = 1000 * (Rx + dx - (middle - s0)[0] - rolled); over = 1000 * (Rz + dz - up)
        on = over < 1.5
        leaves = share[np.flatnonzero(on)[-1]]
        rel = np.degrees(np.stack([joints[f"toe_{toe}_bend"], joints[f"tip_{toe}_bend"]]))
        steps, jerk = np.abs(np.diff(rel, axis=1)).max(1), np.abs(np.diff(rel, 2, axis=1)).max(1)
        per = np.abs(np.diff(slip))[on[1:]]
        print(f"   toe {toe}: on the ground until {leaves:.2f}; slip {slip[on].min():6.1f} to {slip[on].max():4.1f} mm, most {per.max():4.1f} in a frame; at the end {over[-1]:3.0f} mm up, bends {np.degrees(first[-1]):3.0f} {np.degrees(tip[-1]):3.0f}, "
              f"joints {rel[:, -1].round(0)}, their largest step {steps.round(1)}, change {jerk.round(1)}")
