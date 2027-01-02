"""acne.py : the same foot with and without shadows: are the dark dots shadows of the renderer?"""
import sys
sys.path.insert(0, "/home/user/mesozoic-skins/tools")
import mujoco, numpy as np
from PIL import Image
m = mujoco.MjModel.from_xml_path("/tmp/claude-0/s/175075497205/scratchpad/rig/allosaurus/build/final/adult.xml"); d = mujoco.MjData(m); mujoco.mj_resetDataKeyframe(m, d, 0); mujoco.mj_forward(m, d)
m.vis.global_.offwidth, m.vis.global_.offheight = 700, 500; out = []
with mujoco.Renderer(m, 500, 700) as r:
    for shadow in (1, 0):
        cam = mujoco.MjvCamera(); cam.lookat[:] = d.body("left_toe_3").xpos + (.02, 0, .0); cam.distance = .9; cam.azimuth = -100; cam.elevation = -15
        r.update_scene(d, cam); r.scene.flags[mujoco.mjtRndFlag.mjRND_SHADOW] = shadow; out.append(r.render().copy())
Image.fromarray(np.hstack(out)).save("/tmp/claude-0/s/175075497205/scratchpad/rig/allosaurus/pics/acne.png")
