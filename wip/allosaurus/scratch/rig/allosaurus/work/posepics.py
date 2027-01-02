"""posepics.py OUT.png : the named poses as they stand in build/final/adult.xml, from the side and from ahead, with what carries them."""
import sys
sys.path.insert(0, "/tmp/claude-0/s/175075497205/scratchpad/rig/allosaurus/work")
from bench import *
from PIL import Image, ImageDraw
import mujoco
m = rig.load(R / "build/final/adult.xml"); d = mujoco.MjData(m); W, H = 960, 540; m.vis.global_.offwidth, m.vis.global_.offheight = W, H; out = []
lim = np.degrees(m.jnt_range[1:])
with mujoco.Renderer(m, H, W, max_geom=2000) as r:
    for k in range(m.nkey):
        name = m.key(k).name; mujoco.mj_resetDataKeyframe(m, d, k); mujoco.mj_forward(m, d); hips = d.body("trunk").xpos * (1, 1, 0); q = np.degrees(d.qpos[7:]); over = np.maximum(lim[:, 0] - q, q - lim[:, 1]).max()
        r.update_scene(d); low = {}
        for s in range(r.scene.nskin):
            a, n = r.scene.skinvertadr[s], r.scene.skinvertnum[s]; x = np.array(r.scene.skinvert[3 * a : 3 * (a + n)]).reshape(-1, 3); low[m.skin(s).name] = round(1000 * float(x[:, 2].min()), 1)
        feet = [np.round(d.body(f"{s}_toe_3").xpos[:2] - hips[:2], 2).tolist() for s in ("left", "right")]
        print(f"{name:13} center of mass {np.round(d.subtree_com[1] - hips, 2).tolist()}, toe bases {feet}, lowest {low}, beyond a limit {max(over, 0):.2f} degrees, mouth {np.degrees(d.joint('jaw_open').qpos[0]):.0f}")
        for way, far, up in ((90, 15.5, 3), (30, 13, 7)):
            c = mujoco.MjvCamera(); c.lookat[:] = hips + ((-1.0, 0, 1.15) if way == 90 else (.35, 0, 1.15)); c.distance, c.azimuth, c.elevation = far, way + 180, -up; m.vis.global_.fovy = 19.5 if way == 90 else 17; r.update_scene(d, c); im = Image.fromarray(r.render()); ImageDraw.Draw(im).text((10, 8), name, fill=(0, 0, 0), font_size=24); out.append(im)
sheet = Image.new("RGB", (4 * W // 2, -(-len(out) // 4) * H // 2))
for i, im in enumerate(out): sheet.paste(im.resize((W // 2, H // 2), 1), (i % 4 * W // 2, i // 4 * H // 2)); im.save(R / "report" / f"pose_{m.key(i // 2).name}{'_ahead' if i % 2 else ''}.png")
sheet.save(sys.argv[1]); print(sys.argv[1], sheet.size)
