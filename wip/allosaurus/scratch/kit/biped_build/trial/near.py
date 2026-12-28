"""How close the two legs come to each other, measured between capsules with the thickness of real flesh, and close-ups."""
import os
os.environ.setdefault("MUJOCO_GL", "egl")
import sys
import mujoco, numpy as np
from PIL import Image, ImageDraw
from look import solid, HERE

folder = HERE / (sys.argv[1] if len(sys.argv) > 1 else "one")
model, q = solid(folder), np.load(folder / "walk.npz")["qpos"]
data = mujoco.MjData(model)
def geoms(side): return [i for i in range(model.ngeom) if model.body(model.geom_bodyid[i]).name.startswith(side)]
best = {}
for i, pose in enumerate(q):
    data.qpos[:] = pose; mujoco.mj_forward(model, data)
    for a in geoms("left"):
        for b in geoms("right"):
            far = mujoco.mj_geomDistance(model, data, a, b, 0.5, None)
            key = tuple(model.body(model.geom_bodyid[x]).name.split("_", 1)[1] for x in (a, b))
            if far < best.get(key, (9, 0))[0]: best[key] = (far, i)
for key, (far, i) in sorted(best.items(), key=lambda x: x[1][0])[:8]:
    print("closest", *key, f"{1000 * far:.0f} mm at frame {i}")
# Close-ups of the left foot over one stride, seen from its outer side.
height, width = 300, 400
model.vis.global_.offwidth, model.vis.global_.offheight = width, height
renderer, frames = mujoco.Renderer(model, height, width), range(48, 96, 2)
for g in geoms("right"): model.geom_rgba[g, 3] = 0.15
sheet = Image.new("RGB", (6 * width, 4 * height))
for k, i in enumerate(frames):
    data.qpos[:] = q[i]; mujoco.mj_forward(model, data)
    cam = mujoco.MjvCamera(); root = data.xpos[model.body("left_toe_3").id]
    cam.lookat[:] = root[0] + 0.05, root[1], 0.22
    cam.distance, cam.azimuth, cam.elevation = 1.35, -90, -3
    renderer.update_scene(data, cam)
    image = Image.fromarray(renderer.render()); ImageDraw.Draw(image).text((8, 8), f"frame {i}", fill=(20, 20, 20))
    sheet.paste(image, ((k % 6) * width, (k // 6) * height))
sheet.save(folder / "foot.png")
