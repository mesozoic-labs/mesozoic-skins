"""page.py OUT.png name=picture ...: my bend pictures below each other, each with its name, at most 2400 wide."""
import sys
from PIL import Image, ImageDraw
rows = [one.split("=", 1) for one in sys.argv[2:]]
pics = [(name, Image.open(path).convert("RGB")) for name, path in rows]
pics = [(name, im if im.width <= 2400 else im.resize((2400, round(im.height * 2400 / im.width)), Image.LANCZOS)) for name, im in pics]
wide, gap = max(im.width for _, im in pics), 44
page = Image.new("RGB", (wide, sum(im.height + gap for _, im in pics)), (60, 64, 70)); pen = ImageDraw.Draw(page); y = 0
for name, im in pics:
    pen.text((14, y + 8), name, fill=(235, 235, 235), font_size=24); page.paste(im, (0, y + gap)); y += im.height + gap
page.save(sys.argv[1]); print(page.size)
