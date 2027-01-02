import sys; sys.path[:0] = ["work", "dev/allosaurus_fragilis/sculpt", "dev/tools"]
import numpy as np
from sections import cut
from PIL import Image, ImageDraw
import skeleton
B = skeleton.bodies()
px = 560; x0, x1, z0, z1 = -1.2, 2.95, .0, 2.35
im = Image.new("RGB", (int((x1-x0)*px), int((z1-z0)*px)), "white"); dr = ImageDraw.Draw(im)
at = lambda x, z: ((x-x0)*px, (z1-z)*px)
for g in np.arange(-1.2, 3, .1): dr.line([*at(g, z0), *at(g, z1)], fill=(215,215,240) if abs(g) > 1e-6 else (120,120,220)); dr.text(at(g, .03), f"{g:.1f}", fill=(90,90,160))
for g in np.arange(0, 2.4, .1): dr.line([*at(x0, g), *at(x1, g)], fill=(215,215,240)); dr.text(at(x0, g), f"{g:.1f}", fill=(90,90,160))
for y, c in ((0.0, "black"), (0.19, (200,120,60)), (0.26, (60,140,60))):
    for p in cut(1, y)[:, :, [0, 2]]: dr.line([*at(*p[0]), *at(*p[1])], fill=c, width=2)
for n, b in B.items():
    if b.at[1] < 0: continue
    x, z = at(b.at[0], b.at[2]); dr.ellipse([x-4, z-4, x+4, z+4], fill="red")
    if not any(k in n for k in ("finger", "claw", "middle", "toe", "tip")): dr.text((x+6, z-14), n.replace("left_", ""), fill="red")
im.save("pics/outline.png")
