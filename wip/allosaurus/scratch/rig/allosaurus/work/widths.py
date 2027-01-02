"""widths.py : over how many mm of skin the thigh passes into the trunk ahead of it and behind it, and the thigh into the shank round the knee. Measured along the skin of the left side."""
import sys
sys.path.insert(0, "/tmp/claude-0/s/175075497205/scratchpad/rig/allosaurus/work")
from walked import *
made, w, bones = rigged(); v, f = made["hide"][:2]; W = w["hide"]; names = list(bones); LEG = [i for i, n in enumerate(names) if n.startswith("left_") and any(k in n for k in ("thigh", "shin", "foot", "toe", "tip"))]; limb = W[:, LEG].sum(1); shin = W[:, [i for i in LEG if "thigh" not in names[i]]].sum(1) / np.maximum(limb, 1e-9)
edge = np.unique(np.sort(np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1), axis=0)
def cut(at, way):
    """Where the edges pass through a plane: places and the two shares."""
    h = (v - at) @ way; a, b = edge.T; on = h[a] * h[b] < 0; a, b = a[on], b[on]; t = (h[a] / (h[a] - h[b]))[:, None]; return v[a] + t * (v[b] - v[a]), limb[a] + t[:, 0] * (limb[b] - limb[a]), shin[a] + t[:, 0] * (shin[b] - shin[a])
def run(p, s, far=.03):
    """Length along the row of points between shares of 0.9, 0.1 and of 0.98, 0.02, p in their order."""
    gone = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; out = []
    for high, low in ((.9, .1), (.98, .02)):
        i = np.flatnonzero(s >= high); j = np.flatnonzero(s <= low); out.append(round(1000 * (gone[j[j > i[-1]][0]] - gone[i[-1]])) if len(i) and len(j[j > i[-1]]) else None)
    return out
print("thigh to trunk, mm of skin for the share of the leg from .9 to .1, and from .98 to .02 (height: most, ahead, behind)")
for z in (1.1, 1.2, 1.3, 1.4, 1.5, 1.6, 1.7, 1.8):
    p, s, _ = cut(np.array([0, 0, z]), np.array([0, 0, 1.0])); cell = np.round(p[:, 0] / .01).astype(int); rows = []
    for c in np.unique(cell):
        i = np.flatnonzero(cell == c); k = i[p[i, 1].argmax()]; rows.append((*p[k], s[k]))
    rows = np.array(rows); rows = rows[(rows[:, 0] > -1.1) & (rows[:, 0] < 1.2) & (rows[:, 1] > .05)]; top = rows[:, 3].argmax(); print(f"  {z:.1f}: {rows[top, 3]:.2f} at x {rows[top, 0]:.2f}  ahead {run(rows[top:, :3], rows[top:, 3])}  behind {run(rows[:top + 1, :3][::-1], rows[:top + 1, 3][::-1])}")
hip, knee, ankle = (np.array(bones[n].at) for n in ("left_thigh", "left_shin", "left_foot"))
print("thigh to shank round the knee, mm of skin from .9 to .1 and .98 to .02")
side = np.cross(unit := (ankle - hip) / np.linalg.norm(ankle - hip), [0, 1.0, 0]); side /= np.linalg.norm(side)
for label, way, out in (("front and back", np.array([0, 1.0, 0]), side), ("outside", side, np.array([0, 1.0, 0]))):
    p, l, s = cut(knee, way); h = (p - knee) @ unit; o = (p - knee) @ out
    for name, keep in (("front", o * np.sign(side[0]) > 0), ("back", o * np.sign(side[0]) < 0)) if "front" in label else (("outside", o > 0),):
        i = np.flatnonzero(keep & (np.abs(h) < .34) & (np.abs(o) < .2) & (l > .5)); cell = np.round(h[i] / .01).astype(int); rows = []
        for c in np.unique(cell): k = i[cell == c]; k = k[np.abs(o[k]).argmax()]; rows.append((*p[k], s[k]))
        rows = np.array(rows); print(f"  {name}: {run(rows[::-1, :3], rows[::-1, 3])}   shares from {rows[0, 3]:.2f} to {rows[-1, 3]:.2f}")
