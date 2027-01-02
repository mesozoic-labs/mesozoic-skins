"""kneepics.py OUT FILE ... : close pictures of knees and belly for poses saved by kneeout.py."""
import sys
sys.path.insert(0, "/tmp/claude-0/s/175075497205/scratchpad/rig/allosaurus/work")
from walked import *
from look import Stage, page
stage = Stage((640, 480)); out = []
for name in sys.argv[2:]:
    q = np.load(R / f"build/{name}.npz")["q"]; hips = q[:3] * (1, 1, 0); low = "resting" in name; spot = hips + ((.5, 0, .55) if low else (.35, 0, .95))
    for way, up in ((90, 4), (55, 4), (20, 2), (35, -12 if not low else 25), (130, 8)): out.append((f"{name} {way}", stage.shot(q, spot, 4.2, way, up, 24)))
page(out, 5, R / f"pics/{sys.argv[1]}.png"); stage.renderer.close()
