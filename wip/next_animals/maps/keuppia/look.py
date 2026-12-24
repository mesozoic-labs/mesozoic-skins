"""Pictures of the model in a checkout from a few cameras. usage: look.py REPO OUT.png"""
import sys, os
repo, out = sys.argv[1:3]; sys.path.insert(0, repo); os.chdir(repo)
import mujoco, numpy as np
from PIL import Image
from tools.render_turntables import studio, set_background
from environments.shared.review_media import keep_ramps
spec = mujoco.MjSpec.from_file(repo + "/examples/keuppia_levante/model.xml")
spec.add_texture(type=mujoco.mjtTexture.mjTEXTURE_SKYBOX, builtin=mujoco.mjtBuiltin.mjBUILTIN_FLAT, name="s", width=4, height=24)
m = spec.compile(); d = mujoco.MjData(m); mujoco.mj_forward(m, d); o = studio(m); set_background(m, (234, 236, 224))
m.vis.global_.offwidth, m.vis.global_.offheight, m.vis.map.znear = 900, 600, 0.002
views = [("above", 90, -89, .75, (.01, 0, .01)), ("three quarter", 135, -25, .5, (-.05, 0, .02)), ("rear low", 60, -8, .45, (-.06, 0, .02)), ("card view", 113, -32, 1.0, (0, 0, .01))]
sheet = Image.new("RGB", (1800, 1200))
with mujoco.Renderer(m, width=900, height=600) as r:
    keep_ramps(r)
    for k, (_, az, el, dist, at) in enumerate(views):
        c = mujoco.MjvCamera(); c.azimuth, c.elevation, c.distance = az, el, dist; c.lookat[:] = at
        r.update_scene(d, camera=c, scene_option=o); sheet.paste(Image.fromarray(r.render()), (900 * (k % 2), 600 * (k // 2)))
sheet.save(out); print("saved", out)
