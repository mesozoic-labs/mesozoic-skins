"""groin.py FOLDER OUT FRAME|POSE ... : belly, groin and the inside of the thigh of build/final without ground and shadows, with the skin that is pulled most in red."""
import sys
sys.path.insert(0, "/tmp/claude-0/s/175075497205/scratchpad/rig/allosaurus/work")
from bench import *
from PIL import Image, ImageDraw
import mujoco
m = rig.load(R / "build" / sys.argv[1] / "adult.xml"); d = mujoco.MjData(m); q = np.load(R / "build" / sys.argv[1] / "walk.npz")["qpos"]; W, H = 640, 480; m.vis.global_.offwidth, m.vis.global_.offheight, m.vis.global_.fovy = W, H, 24; out = []
for g in range(m.ngeom):
    if m.geom_type[g] == mujoco.mjtGeom.mjGEOM_PLANE: m.geom_rgba[g, 3] = 0; m.geom_matid[g] = -1
with mujoco.Renderer(m, H, W) as r:
    for k in sys.argv[3:]:
        d.qpos[:] = q[int(k)] if k.isdigit() else m.key(k).qpos; mujoco.mj_forward(m, d); hips = d.body("trunk").xpos * (1, 1, 0)
        for way, up, far in ((30, -22, 2.6), (-20, -25, 2.6), (75, -20, 2.6), (150, -20, 2.6)):
            c = mujoco.MjvCamera(); c.lookat[:] = hips + (.35, .1, 1.08); c.distance, c.azimuth, c.elevation = far, way + 180, -up; r.update_scene(d, c); r.scene.flags[mujoco.mjtRndFlag.mjRND_SHADOW] = 0; im = Image.fromarray(r.render()); ImageDraw.Draw(im).text((8, 6), f"frame {k} from {way}, {up}", fill=(0, 0, 0), font_size=18); out.append(im)
sheet = Image.new("RGB", (4 * W, len(out) // 4 * H))
for i, im in enumerate(out): sheet.paste(im, (i % 4 * W, i // 4 * H))
sheet.save(R / f"pics/{sys.argv[2]}.png")
