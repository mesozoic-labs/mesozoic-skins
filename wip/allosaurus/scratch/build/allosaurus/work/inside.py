"""inside.py FORM.npz OUT.png: the evidence's bones drawn inside the finished body, from the left, the front, above, and the head, with a line 1 m long."""
import sys
from quick import *
import clay, drawn
from sculptkit import studio
from PIL import Image, ImageDraw
made = {n: (*m, clay.COLORS[n]) for n, m in clay.load(sys.argv[1]).items()}
bones = drawn.bones()
V = clay.VIEWS
rows = [("the evidence's bones in the finished body, from the left", (2400, 800), [V["side"]]),
        ("", (800, 700), [((900, 0, 1180), 14500, 0, 2, 158), ((420, 0, 1530), 8200, 90, 2, 92), ((2480, 0, 2080), 2700, 90, 2, 92)]),
        ("from above", (2400, 420), [((-1080, 0, 1240), 16800, 90, 89, 68)])]
studio.clay_page(sys.argv[2], made, [(size, views) for _, size, views in rows], 10, bones=bones)
im = Image.open(sys.argv[2]).convert("RGB"); pen = ImageDraw.Draw(im); y = 0
for name, size, views in rows:
    for i, t in enumerate([name] if name else ["from the front", "trunk, hips and arms", "head"]):
        pen.text((14 + i * size[0], y + 10), t, fill=(30, 34, 40), font_size=24)
    y += size[1]
im.save(sys.argv[2]); say("saved")
