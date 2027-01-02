"""lowest.py POSE ... : the lowest skin of every bone in a pose of build/final, in mm."""
import sys
sys.path.insert(0, "/tmp/claude-0/s/175075497205/scratchpad/rig/allosaurus/work")
from bench import *
import mujoco
m = rig.load(R / "build/final/adult.xml"); d = mujoco.MjData(m)
def most(s):
    a, n = m.skin_boneadr[s], m.skin_bonenum[s]; best = np.zeros(m.skin_vertnum[s]); own = np.zeros(m.skin_vertnum[s], int)
    for b in range(a, a + n):
        i = slice(m.skin_bonevertadr[b], m.skin_bonevertadr[b] + m.skin_bonevertnum[b]); v, w = m.skin_bonevertid[i], m.skin_bonevertweight[i]; more = w > best[v]; best[v[more]] = w[more]; own[v[more]] = m.skin_bonebodyid[b]
    return own
owners = [most(s) for s in range(m.nskin)]; scene = mujoco.MjvScene(m, 100); cam, opt = mujoco.MjvCamera(), mujoco.MjvOption()
for name in sys.argv[1:]:
    mujoco.mj_resetDataKeyframe(m, d, m.key(name).id); mujoco.mj_forward(m, d); mujoco.mjv_updateScene(m, d, opt, None, cam, mujoco.mjtCatBit.mjCAT_ALL, scene); mujoco.mjv_updateSkin(m, d, scene) if hasattr(mujoco, "mjv_updateSkin") else None; low = {}
    for s, own in enumerate(owners):
        a, n = scene.skinvertadr[s], scene.skinvertnum[s]; z = np.array(scene.skinvert[3 * a : 3 * (a + n)]).reshape(-1, 3)[:, 2] * 1000
        for b in np.unique(own): low[f"{m.body(b).name} {m.skin(s).name}"] = round(float(z[own == b].min()), 1)
    print(name, dict(sorted(low.items(), key=lambda r: r[1])[:14]))
