"""Crop and enlarge parts of pictures into one sheet: mv_crop.py OUT zoom IN x0 y0 x1 y1 [IN x0 y0 x1 y1 ...]"""
import sys
from PIL import Image, ImageDraw
out, zoom, rest = sys.argv[1], float(sys.argv[2]), sys.argv[3:]
parts = []
for i in range(0, len(rest), 5):
    im = Image.open(rest[i]).convert("RGB")
    x0, y0, x1, y1 = map(int, rest[i + 1:i + 5])
    c = im.crop((x0, y0, x1, y1)).resize((round((x1 - x0) * zoom), round((y1 - y0) * zoom)), Image.LANCZOS)
    d = ImageDraw.Draw(c)
    # a light grid every 10 source pixels helps reading coordinates
    for x in range((x0 // 20 + 1) * 20, x1, 20):
        d.line([((x - x0) * zoom, 0), ((x - x0) * zoom, 6)], fill=(255, 0, 0)); d.text(((x - x0) * zoom + 1, 6), str(x), fill=(255, 0, 0))
    for y in range((y0 // 20 + 1) * 20, y1, 20):
        d.line([(0, (y - y0) * zoom), (6, (y - y0) * zoom)], fill=(255, 0, 0)); d.text((8, (y - y0) * zoom - 5), str(y), fill=(255, 0, 0))
    parts.append(c)
cols = 2 if len(parts) > 1 else 1
rows = [parts[i:i + cols] for i in range(0, len(parts), cols)]
W = max(sum(p.width + 8 for p in r) for r in rows); H = sum(max(p.height for p in r) + 8 for r in rows)
o = Image.new("RGB", (W, H), "white"); y = 0
for r in rows:
    x = 0
    for p in r: o.paste(p, (x, y)); x += p.width + 8
    y += max(p.height for p in r) + 8
o.save(out); print(o.size)
