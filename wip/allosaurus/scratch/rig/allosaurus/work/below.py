"""below.py OUT NAME FRAME ... : belly and knees from below and inside, without the ground."""
import sys
sys.path.insert(0, "/tmp/claude-0/s/175075497205/scratchpad/rig/allosaurus/work")
from walked import *
from look import Stage, page
stage = Stage((640, 480)); stage.model.geom("ground").rgba[3] = 0 if any(stage.model.geom(i).name == "ground" for i in range(stage.model.ngeom)) else 1; out = []
walk = np.load(R / f"build/{sys.argv[2]}.npz")["poses"]
for k in map(int, sys.argv[3:]):
    q = walk[k]; hips = q[:3] * (1, 1, 0)
    for way, up, far in ((30, -22, 2.6), (-20, -25, 2.6), (60, -30, 2.6), (-40, -12, 2.6)): out.append((f"frame {k} from {way}, {up}", stage.shot(q, hips + (.45, .1, 1.12), far, way, up, 24)))
page(out, 4, R / f"pics/{sys.argv[1]}.png"); stage.renderer.close()
