"""How far a side toe would slip for different courses of its last bone; the first bone always follows from the height."""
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
at = {n: np.array(b.at) for n, b in stick.bones().items()}
skin = stick.skin()
foot = biped.Foot(stick.LEG, at, skin, c)
share = np.linspace(0, 1, 32)
ahead, high, root, joints = foot(share)
lean = foot.lean(share); flat = np.deg2rad(c["lands"]) * (1 - surface.ease(share / c["flat"]))
curl3 = root + joints["tip_3_bend"]
s0 = at["left_toe_3"]
print("share       ", share.round(2)[8:])
print("first toe   ", np.degrees(root).round(0)[8:]); print("       tip  ", np.degrees(curl3).round(0)[8:])
for toe in "24":
    start, middle = at[f"left_toe_{toe}"], at[f"left_tip_{toe}"]
    sole = walk.Sole(skin[f"tip_{toe}"], middle); way = (middle - start)[[0, 2]]; L = np.hypot(*way); own = np.arctan2(-way[1], way[0])
    x, z = biped._turned((start - s0)[[0, 2]], lean); Rx, Rz = ahead + x, high + z
    now = joints[f"toe_{toe}_bend"] + lean; now_tip = now + joints[f"tip_{toe}_bend"]
    print(f"toe {toe}")
    for name, curl in (("as now", now_tip), ("curl of the first toe", curl3), ("less, 0.7", 0.7 * np.maximum(curl3, 0) + flat), ("flat", flat)):
        rolled, up = sole(curl)
        sine = (Rz - up) / L
        slope = np.arcsin(np.clip(sine, -1, 1))
        mx = Rx + L * np.cos(slope)
        slip = 1000 * (mx - ((middle - s0)[0] + rolled))
        float_ = 1000 * np.maximum(sine - 1, 0) * L
        print(f"  {name:22} bend {np.degrees(slope - own).round(0)[8:]}"); print(f"  {'':22} tip  {np.degrees(curl).round(0)[8:]}"); print(f"  {'':22} slip {slip.round(0)[8:]} floats {float_.max():.0f}")
