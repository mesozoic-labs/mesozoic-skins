"""curves.py NAME JOINT ... : angles of these joints over one stride, in degrees."""
import sys
sys.path.insert(0, "/tmp/claude-0/s/175075497205/scratchpad/rig/allosaurus/work")
from walked import *
q = np.load(R / f"build/{sys.argv[1]}.npz")["poses"]; model = model_of(skeleton.bodies()); adr = {model.joint(j).name: int(model.jnt_qposadr[j]) for j in range(1, model.njnt)}
print("frame".ljust(20), *(f"{i:5d}" for i in range(36)))
for n in sys.argv[2:]: print(n.ljust(20), *(f"{x:5.1f}" for x in np.degrees(q[36:72, adr[n]])))
