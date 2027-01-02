"""crest_cuts.py OUT.png MESH.npz ...: upright cuts through the left crest and the skin beside it, one row per mesh."""
import sys
sys.path[:0] = ["/home/user/mesozoic-skins/allosaurus_fragilis/sculpt", "/home/user/mesozoic-skins/tools"]
import numpy as np
from PIL import Image, ImageDraw
from adult import head_frame
frame, rows = head_frame(), []
for file in sys.argv[2:]:
    d, row = np.load(file), []
    for x in (340, 325, 300, 275, 245, 205, 185, 168, 160):
        pic = Image.new("RGB", (300, 330), "white"); draw = ImageDraw.Draw(pic); draw.text((4, 4), f"x {x}", fill="black")
        for name, tone in (("hide", "black"), ("crests", (230, 120, 0))):
            v, f = frame.back(d[f"{name}_v"].astype(float)), d[f"{name}_f"]
            s = v[f][:, :, 0] - (x + 0.013); hit = (s.min(1) < 0) & (s.max(1) > 0)
            for t, a in zip(v[f[hit]], s[hit]):
                ends = [t[i] + (t[j] - t[i]) * a[i] / (a[i] - a[j]) for i, j in ((0, 1), (1, 2), (2, 0)) if a[i] * a[j] < 0]
                if len(ends) == 2 and ends[0][1] > 20 and ends[0][2] > 225: draw.line([(3 * (p[1] - 35), 3 * (345 - p[2])) for p in ends], fill=tone, width=2)
        row.append(np.array(pic))
    rows.append(np.hstack(row))
Image.fromarray(np.vstack(rows)).save(sys.argv[1])
