"""Does the drawn web stand where it was meant to, at rest and with arm 0 bent? usage: webcheck.py REPO"""
import sys
sys.path.insert(0, sys.argv[1])
import mujoco, numpy as np
from examples.keuppia_levante import build, surface
from environments.shared.skin_builder import SkinBuilder
m = mujoco.MjModel.from_xml_path(str(build.MODEL_PATH)); d = mujoco.MjData(m)
def web():
    mujoco.mj_forward(m, d); scene = mujoco.MjvScene(m, maxgeom=3000)
    mujoco.mjv_updateScene(m, d, mujoco.MjvOption(), None, mujoco.MjvCamera(), mujoco.mjtCatBit.mjCAT_ALL, scene)
    i = m.skin("web_mantle").id; a, n = m.skin_vertadr[i], m.skin_vertnum[i]; return scene.skinvert.reshape(-1, 3)[a:a + n].copy() * 1000
v = web(); print("vertices", len(v), "min", v.min(0).round(1), "max", v.max(0).round(1))
sheet = v.reshape(8, 2, 13, 12, 3); up, down = sheet[:, 0], sheet[:, 1]
print("thickness at the root", np.abs(up[:, :, 0] - down[:, :, 0])[..., 2].mean().round(3), "largest sideways offset between both sides", np.abs(up - down)[..., :2].max().round(4), "height above the arm axis (z 10)", (sheet[..., 2].min().round(3), sheet[..., 2].max().round(3)))
rest = np.linalg.norm(np.diff(up, axis=1), axis=-1)
for q in (0.3, 0.8):
    d.qpos[:] = 0
    for i in range(3): d.qpos[m.joint(f"arm0_{i}_yaw").qposadr[0]] = q
    w = web().reshape(8, 2, 13, 12, 3)[:, 0]; now = np.linalg.norm(np.diff(w, axis=1), axis=-1); print("arm 0 bent by", q, "rad at three joints: stretch of the web", (now / rest).min().round(2), "to", (now / rest).max().round(2), "; largest shift", np.linalg.norm(w - up, axis=-1).max().round(1), "mm")
