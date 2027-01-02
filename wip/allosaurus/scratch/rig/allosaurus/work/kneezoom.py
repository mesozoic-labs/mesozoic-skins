"""kneezoom.py OUT POSE FOLDER ... : the left knee close up in one pose, for several packs."""
import sys
sys.path.insert(0, "/tmp/claude-0/s/175075497205/scratchpad/rig/allosaurus/work")
from bench import *
from PIL import Image, ImageDraw
import mujoco
W, H, out = 600, 500, []
for folder in sys.argv[3:]:
    m = rig.load(R / "build" / folder / "adult.xml"); d = mujoco.MjData(m); q = np.load(R / "build" / folder / "walk.npz")["qpos"]; m.vis.global_.offwidth, m.vis.global_.offheight, m.vis.global_.fovy = W, H, 24; k = sys.argv[2]
    for g in range(m.ngeom):
        if m.geom_type[g] == mujoco.mjtGeom.mjGEOM_PLANE: m.geom_rgba[g, 3] = 0; m.geom_matid[g] = -1
    d.qpos[:] = q[int(k)] if k.isdigit() else m.key(k).qpos; mujoco.mj_forward(m, d)
    with mujoco.Renderer(m, H, W) as r:
        for way, up in ((20, -5), (60, 0), (95, 0), (-30, -15)):
            c = mujoco.MjvCamera(); c.lookat[:] = d.body("left_shin").xpos + (-.03, 0, -.06); c.distance, c.azimuth, c.elevation = 1.35, way + 180, -up; r.update_scene(d, c); r.scene.flags[mujoco.mjtRndFlag.mjRND_SHADOW] = 0; im = Image.fromarray(r.render()); ImageDraw.Draw(im).text((8, 6), f"{folder} {k} from {way}, {up}", fill=(0, 0, 0), font_size=18); out.append(im)
sheet = Image.new("RGB", (4 * W, len(out) // 4 * H))
for i, im in enumerate(out): sheet.paste(im, (i % 4 * W, i // 4 * H))
sheet.save(R / f"pics/{sys.argv[1]}.png")
