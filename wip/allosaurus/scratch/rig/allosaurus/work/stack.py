"""stack.py OUT A B ... : pictures of pics/ below each other."""
import sys
from PIL import Image
P = "/tmp/claude-0/s/175075497205/scratchpad/rig/allosaurus/pics/"
ims = [Image.open(P + n + ".png") for n in sys.argv[2:]]; w = max(i.width for i in ims); out = Image.new("RGB", (w, sum(i.height for i in ims))); y = 0
for i in ims: out.paste(i, (0, y)); y += i.height
out.save(P + sys.argv[1] + ".png"); print(out.size)
