"""plan.py FORM.npz OUT.png axis lowA highA lowB highB scale at...: cuts of the finished hide square to an axis (0 x, 1 y, 2 z), each in its own panel, with the evidence's bony points near the cut. Prints depth and radius of the narrow hollows."""
import sys
sys.path[:0] = ["/home/user/mesozoic-skins/tools", "/home/user/mesozoic-skins/allosaurus_fragilis/sculpt"]
import numpy as np
from PIL import Image, ImageDraw
from sculptkit import mesh
form, out, axis = sys.argv[1], sys.argv[2], int(sys.argv[3]); a0, a1, b0, b1, k = map(float, sys.argv[4:9]); at = list(map(float, sys.argv[9:]))
d = np.load(form); keep = [i for i in (0, 1, 2) if i != axis]
v, f = d["hide_v"].astype(float), d["hide_f"]
cv, cf = d["claws_v"].astype(float), d["claws_f"]
w, h = int((a1 - a0) * k), int((b1 - b0) * k); page = Image.new("RGB", (w * min(len(at), 4), h * -(-len(at) // 4)), (240, 240, 236)); pen = ImageDraw.Draw(page)
def cut(v, f, c):
    s = v[:, axis] - c - 0.0137; t = s[f]; m = (t.min(1) < 0) & (t.max(1) > 0); segs = []
    for tri, q in zip(f[m], t[m]):
        p = []
        for i, j in ((0, 1), (1, 2), (2, 0)):
            if q[i] * q[j] < 0: p.append(v[tri[i]] + (v[tri[j]] - v[tri[i]]) * q[i] / (q[i] - q[j]))
        if len(p) == 2: segs.append([p[0][keep], p[1][keep]])
    return np.array(segs)
for n, c in enumerate(at):
    ox, oy = (n % 4) * w, (n // 4) * h
    for (vv, ff), col in (((v, f), (30, 30, 30)), ((cv, cf), (190, 90, 30))):
        for p, q in cut(vv, ff, c):
            P = [(ox + (e[0] - a0) * k, oy + h - (e[1] - b0) * k) for e in (p, q)]
            if all(ox <= e[0] < ox + w and oy <= e[1] < oy + h for e in P): pen.line([*P[0], *P[1]], fill=col, width=2)
    pen.text((ox + 6, oy + 4), f"{'xyz'[axis]} {c:.0f}   grid 50 mm", fill=(120, 0, 0))
    for g in np.arange(np.ceil(a0 / 50) * 50, a1, 50): pen.line([ox + (g - a0) * k, oy, ox + (g - a0) * k, oy + h], fill=(214, 214, 208))
    for g in np.arange(np.ceil(b0 / 50) * 50, b1, 50): pen.line([ox, oy + h - (g - b0) * k, ox + w, oy + h - (g - b0) * k], fill=(214, 214, 208))
page.save(out)
