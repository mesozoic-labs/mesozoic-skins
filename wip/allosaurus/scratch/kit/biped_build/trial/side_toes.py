"""A side toe that stays in its print: its middle joint is one bone's length from the root while its last bone rolls over
its own skin. Compare with the bends it gets now."""
import sys
import allo
sys.modules["stick"] = allo
import numpy as np
from sculptkit import biped, rig, walk
from allo_walk import STEEP
from variants import changed

c = changed(hind__lean=STEEP, hind__roots=[0.52, 1.10, 56])["hind"]
at = {n: np.array(b.at) for n, b in allo.bones().items()}
skin = allo.skin()
foot = biped.Foot(allo.LEG, at, skin, c)
share = np.linspace(0, 1, 53)
ahead, high, root, joints = foot(share)
lean = foot.lean(share)
from sculptkit import surface
flat = np.deg2rad(c["lands"]) * (1 - surface.ease(share / c["flat"]))
start0 = at["left_toe_3"]
curls = np.deg2rad(np.arange(-30, 90, 0.5))
print("the first toe:")
print("share", (share[::4]).round(2))
first = {"toe_3": np.degrees(joints["toe_3_bend"] + lean), }
print("root pitch", np.degrees(root)[::4].round(0)); tip3 = np.degrees(root + joints["tip_3_bend"]); print("tip pitch", tip3[::4].round(0))
for toe in "24":
    start, middle = at[f"left_toe_{toe}"], at[f"left_tip_{toe}"]
    sole = walk.Sole(skin[f"tip_{toe}"], middle)
    L = np.hypot(*(middle - start)[[0, 2]])
    off = (start - start0)[[0, 2]]
    x, z = biped._turned(off, lean)
    R = np.stack([ahead + x, high + z], -1)                     # From the first root's place in the sculpture, and the ground.
    rolled, up = sole(curls)
    M = np.stack([(middle - start0)[0] + rolled, up], -1)
    g = np.linalg.norm(M[None] - R[:, None], axis=2) - L        # share x curl
    curl = []
    for i in range(len(share)):
        k0 = np.searchsorted(curls, flat[i])
        row = g[i, k0:]
        if row[0] <= 0:
            curl.append((flat[i], row[0])); continue
        hit = np.flatnonzero(row <= 0)
        if not len(hit):
            curl.append((np.nan, row.min())); continue
        j = hit[0] + k0
        t = g[i, j - 1] / (g[i, j - 1] - g[i, j])
        curl.append((curls[j - 1] + t * (curls[j] - curls[j - 1]), 0))
    curl = np.array(curl)
    now_first, now_tip = np.degrees(joints[f"toe_{toe}_bend"] + lean), np.degrees(joints[f"toe_{toe}_bend"] + lean + joints[f"tip_{toe}_bend"])
    print(f"toe {toe}: first bone {1000 * L:.0f} mm")
    print("  now: root pitch ", now_first[::4].round(0)); print("       tip pitch  ", now_tip[::4].round(0))
    c_ok = np.where(np.isnan(curl[:, 0]), curls[-1], curl[:, 0])
    m = np.stack([np.interp(c_ok, curls, M[:, k]) for k in (0, 1)], -1)
    d = m - R
    flat_way = (middle - start)[[0, 2]]
    pitch = np.degrees(np.arctan2(-d[:, 1], d[:, 0]) - np.arctan2(-flat_way[1], flat_way[0]))
    print("  held: root pitch", pitch[::4].round(0)); print("       tip pitch  ", np.degrees(curl[:, 0])[::4].round(0)); print("       short by mm", (1000 * curl[:, 1])[::4].round(1))
