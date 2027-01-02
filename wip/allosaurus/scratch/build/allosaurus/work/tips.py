"""tips.py FORM.npz OUT.png: cuts along the last joints of the three fingers, in the plane in which they bend."""
import sys
sys.path[:0] = ["/home/user/mesozoic-skins/tools", "/home/user/mesozoic-skins/allosaurus_fragilis/sculpt"]
import numpy as np, talons
from adult import SPEC
from PIL import Image, ImageDraw
d = np.load(sys.argv[1]); v, f = d["hide_v"].astype(float), d["hide_f"]; cv, cf = d["claws_v"].astype(float), d["claws_f"]
page = Image.new("RGB", (1800, 620), (240, 240, 236)); pen = ImageDraw.Draw(page); k = 3.4
for n, (name, (kind, claw, own, knuckle, s, skin)) in enumerate([(a, b) for a, b in talons.claws().items() if b[0] == "finger"]):
    places = np.array(SPEC["fingers"][name.removeprefix("finger_")]["joints"], float)
    V, C = own.back(v), own.back(cv); near = np.abs(V).max(1) < 260; nc = np.abs(C).max(1) < 200
    ox, oy = 600 * n + 330, 260
    for g in range(-100, 81, 20): pen.line([ox + k * g, 20, ox + k * g, 620], fill=(216, 216, 210)); pen.line([600 * n, oy - k * g, 600 * n + 596, oy - k * g], fill=(216, 216, 210))
    for (vv, ff, ok, col) in ((V, f, near, (30, 30, 30)), (C, cf, nc, (190, 90, 30))):
        t = vv[ff][ok[ff].all(1)]; q = t[:, :, 1] - 0.0123; m = (q.min(1) < 0) & (q.max(1) > 0)
        for tri, r in zip(t[m], q[m]):
            p = [tri[i] + (tri[j] - tri[i]) * r[i] / (r[i] - r[j]) for i, j in ((0, 1), (1, 2), (2, 0)) if r[i] * r[j] < 0]
            if len(p) == 2: pen.line([ox + k * p[0][0], oy - k * p[0][2], ox + k * p[1][0], oy - k * p[1][2]], fill=col, width=2)
    for a in own.back(places): pen.ellipse([ox + k * a[0] - 4, oy - k * a[2] - 4, ox + k * a[0] + 4, oy - k * a[2] + 4], outline=(0, 90, 200), width=2)
    pen.text((600 * n + 8, 6), f"{name}: x along the finger, z back; grid 20 mm", fill=(120, 0, 0))
page.save(sys.argv[2])
