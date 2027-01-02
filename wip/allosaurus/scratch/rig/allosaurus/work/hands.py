"""hands.py OUT POSE ... : the left hand close up in the named poses."""
import sys
sys.path.insert(0, "/tmp/claude-0/s/175075497205/scratchpad/rig/allosaurus/work")
from walked import *
from look import Stage, page
stage = Stage((560, 480)); out = []; poses = dict(np.load(R / "build/stills.npz")); data = mujoco.MjData(stage.model)
for name in sys.argv[2:]:
    q = poses[name]; data.qpos[:] = q; mujoco.mj_kinematics(stage.model, data); spot = data.body("left_hand").xpos + (0, 0, -.06)
    for way, up in ((90, 5), (150, 20), (30, 5), (-60, 10)): out.append((f"{name} {way}", stage.shot(q, spot, 1.3, way, up, 24)))
page(out, 4, R / f"pics/{sys.argv[1]}.png"); stage.renderer.close()
