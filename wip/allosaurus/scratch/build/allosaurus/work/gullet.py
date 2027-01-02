"""python gullet.py FORM.npz OUT.png: cuts across the lining of the mouth at several x of the head, shut (black) and open by 30 degrees (red)."""
import sys
import numpy as np
sys.path[:0] = ["/home/user/mesozoic-skins/tools", "/home/user/mesozoic-skins/allosaurus_fragilis/sculpt"]
from adult import head_frame
from sculptkit import jaws, mesh
from PIL import Image, ImageDraw
d = np.load(sys.argv[1]); H = head_frame()
v, f, s = H.back(d["mouth_v"].astype(float)), d["mouth_f"], d["mouth_jaw"]
w = v + s[:, None] * (jaws.turned(v, np.zeros(3), 30) - v)
xs = list(map(float, sys.argv[3:])) or [50, 60, 75, 90, 110, 130, 150, 180, 220]
k, size = 3.2, 420
page = Image.new("RGB", (3 * size, size * ((len(xs) + 2) // 3)), "white")
def segments(p, x):
    c = p[f]
    side = c[:, :, 0] > x + 0.013
    out = []
    for t in np.flatnonzero(side.any(1) & ~side.all(1)):
        q = []
        for a, b in ((0, 1), (1, 2), (2, 0)):
            if side[t, a] != side[t, b]:
                u = (x + 0.013 - c[t, a, 0]) / (c[t, b, 0] - c[t, a, 0]); q.append(c[t, a] + u * (c[t, b] - c[t, a]))
        out.append(q)
    return out
for i, x in enumerate(xs):
    pic = Image.new("RGB", (size, size), "white"); draw = ImageDraw.Draw(pic)
    for p, color in ((w, (220, 60, 60)), (v, (0, 0, 0))):
        for a, b in segments(p, x):
            draw.line([(size / 2 + k * a[1], size / 2 - k * (a[2] - 20)), (size / 2 + k * b[1], size / 2 - k * (b[2] - 20))], fill=color)
    draw.text((8, 8), f"x {x:.0f}", fill=(0, 0, 0)); page.paste(pic, ((i % 3) * size, (i // 3) * size))
page.save(sys.argv[2])
