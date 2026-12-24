import sys
from PIL import Image, ImageChops, ImageSequence
import numpy as np
a, b = Image.open(sys.argv[1]), Image.open(sys.argv[2])
print("size", a.size, b.size, "frames", a.n_frames, b.n_frames, "duration", a.info.get("duration"), b.info.get("duration"))
m = []
for i in range(min(a.n_frames, b.n_frames)):
    a.seek(i); b.seek(i)
    x = np.asarray(a.convert("RGB")).astype(int); y = np.asarray(b.convert("RGB")).astype(int)
    d = np.abs(x - y); m.append((d.mean(), d.max(), (d.max(2) > 8).mean()))
m = np.array(m); print("mean abs diff per frame", m[:, 0].mean().round(4), "largest pixel diff", m[:, 1].max(), "share of pixels off by >8/255", m[:, 2].mean().round(5), "worst frame", m[:, 2].max().round(5))
