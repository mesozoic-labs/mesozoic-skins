"""pulled.py : where the walk pulls the hide most, over one stride: length of the edges against the sculpture, and how large the skin is that is pulled more than 2 and 3 times."""
import sys
sys.path.insert(0, "/tmp/claude-0/s/175075497205/scratchpad/rig/allosaurus/work")
from bench import *
import mujoco
from pathlib import Path; F = Path(sys.argv[1]) if len(sys.argv) > 1 else R / "build/final"; m = rig.load(F / "adult.xml"); d = mujoco.MjData(m); q = np.load(F / "walk.npz")["qpos"]; s = m.skin("hide").id
scene = mujoco.MjvScene(m, 100); cam, opt = mujoco.MjvCamera(), mujoco.MjvOption(); a, n = m.skin_vertadr[s], m.skin_vertnum[s]; rest = m.skin_vert[3 * a if m.skin_vert.ndim == 1 else a :][: 3 * n if m.skin_vert.ndim == 1 else n].reshape(-1, 3)
f = m.skin_face[m.skin_faceadr[s] : m.skin_faceadr[s] + m.skin_facenum[s]]; e = np.unique(np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1), axis=0); long = np.linalg.norm(rest[e[:, 0]] - rest[e[:, 1]], axis=1); most = np.zeros(len(e)); when = np.zeros(len(e), int)
area = np.linalg.norm(np.cross(rest[f[:, 1]] - rest[f[:, 0]], rest[f[:, 2]] - rest[f[:, 0]]), axis=1) / 2; wide = np.zeros(len(f))
for k in range(0, int(sys.argv[2]) if len(sys.argv) > 2 else 36, 3):
    d.qpos[:] = q[k]; mujoco.mj_forward(m, d); mujoco.mjv_updateScene(m, d, opt, None, cam, mujoco.mjtCatBit.mjCAT_ALL, scene); mujoco.mjv_updateActiveSkin(m, d, scene, opt) if hasattr(mujoco, "mjv_updateActiveSkin") else None
    x = np.array(scene.skinvert[3 * scene.skinvertadr[s] : 3 * (scene.skinvertadr[s] + n)]).reshape(-1, 3); r = np.linalg.norm(x[e[:, 0]] - x[e[:, 1]], axis=1) / np.maximum(long, 1e-6); up = r > most; most[up] = r[up]; when[up] = k
middle = rest[e].mean(1)
for lo, hi in ((2, 3), (3, 4), (4, 99)):
    i = (most > lo) & (most <= hi) & (middle[:, 1] > 0); print(f"{lo}-{hi} times: {i.sum()} edges on the left, mean length {1000 * long[i].mean() if i.any() else 0:.1f} mm")
    if i.any():
        p = middle[i]; cell = np.round(p / .08).astype(int); u, c = np.unique(cell, axis=0, return_counts=True); o = np.argsort(-c)[:7]; print("    ", [(np.round(u[j] * .08, 2).tolist(), int(c[j]), int(np.median(when[i][(cell == u[j]).all(1)]))) for j in o])
