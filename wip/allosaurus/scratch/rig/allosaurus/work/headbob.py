"""headbob.py NAME : how head, chest and hips go up and down: the part of every step (8 in the loop), of every stride (4) and the slow rest."""
import sys
sys.path.insert(0, "/tmp/claude-0/s/175075497205/scratchpad/rig/allosaurus/work")
from bench import *
import mujoco
m = rig.load(R / "build" / sys.argv[1] / "adult.xml"); d = mujoco.MjData(m); q = np.load(R / "build" / sys.argv[1] / "walk.npz")["qpos"][:-1]; out = {n: [] for n in ("trunk", "back_3", "neck_3", "skull", "snout")}; pitch = []
for x in q:
    d.qpos[:] = x; mujoco.mj_kinematics(m, d); mujoco.mj_comPos(m, d)
    for n in out: out[n].append(d.body(n).xpos[2] if n != "snout" else (d.body("skull").xpos + d.body("skull").xmat.reshape(3, 3) @ (.75, 0, 0))[2])
for n, z in out.items():
    z = 1000 * np.array(z); f = np.fft.rfft(z - z.mean()) / len(z) * 2; a = np.abs(f); print(f"{n:7} {z.max() - z.min():5.1f} mm in all, each step +-{a[8]:4.1f} (at {(-np.angle(f[8]) / (2 * np.pi)) % 1:.2f}), each stride +-{a[4]:4.1f}, slow +-{np.sqrt((a[1:4] ** 2).sum()):4.1f}, twice a step +-{a[16]:4.1f}")
