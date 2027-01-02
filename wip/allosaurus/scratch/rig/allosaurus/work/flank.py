"""flank.py : the shares along lines on the flank behind the arm."""
import sys
sys.path.insert(0, "/tmp/claude-0/s/175075497205/scratchpad/rig/allosaurus/work")
from walked import *
made, w, bones = rigged(); v = made["hide"][0]; names = list(bones); tree = cKDTree(v)
for label, line in {"along x at z 1.36": [(x, .29, 1.36) for x in np.arange(.70, 1.02, .02)], "up at x .865": [(.865, .30, z) for z in np.arange(1.20, 1.56, .02)]}.items():
    print(label)
    for p in line:
        i = tree.query(p)[1]; print("  ", np.round(v[i], 3), {names[j]: round(float(w["hide"][i, j]), 3) for j in np.argsort(-w["hide"][i]) if w["hide"][i, j] > 0})
