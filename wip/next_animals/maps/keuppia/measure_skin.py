"""Measure the drawn animal of model.xml in the home pose. Usage: measure_skin.py [REPO]"""
import sys
sys.dont_write_bytecode = True
REPO = sys.argv[1] if len(sys.argv) > 1 else "/home/user/mesozoic-labs/proportions"
sys.path.insert(0, REPO)
import mujoco, numpy as np
from examples.keuppia_levante import build, surface, swim
np.set_printoptions(precision=3, suppress=True, linewidth=180)
def posed(m, key=None):
    d = mujoco.MjData(m)
    if key: mujoco.mj_resetDataKeyframe(m, d, m.key(key).id)
    mujoco.mj_forward(m, d)
    scene = mujoco.MjvScene(m, maxgeom=3000)
    mujoco.mjv_updateScene(m, d, mujoco.MjvOption(), None, mujoco.MjvCamera(), mujoco.mjtCatBit.mjCAT_ALL, scene)
    return d, scene.skinvert.reshape(-1, 3)[: m.nskinvert].copy() * 1000
m = mujoco.MjModel.from_xml_path(str(build.MODEL_PATH)); d, V = posed(m)
s = swim.load_swimmer(); sd, SV = posed(s, "home")
print("largest difference dry/swimmer skin at home (mm)", np.abs(V - SV).max())
def part(name):
    i = m.skin(name).id; a, n = m.skin_vertadr[i], m.skin_vertnum[i]; return V[a:a + n]
print("skins", m.nskin, "vertices", m.nskinvert, "faces", m.nskinface)
print("ALL min", V.min(0), "max", V.max(0), "size x y z mm", np.ptp(V, axis=0))
for i in range(m.nskin):
    n = m.skin(i).name; v = part(n)
    print(f"{n:32s} verts {len(v):6d} faces {m.skin_facenum[i]:6d} bones {m.skin_bonenum[i]:3d} min {v.min(0)} max {v.max(0)} size {np.ptp(v, axis=0)}")
b = part("mantle_head_and_crown_mantle").reshape(-1, 120, 3)
o = d.body("arm_crown").xpos * 1000
print("\nBODY SKIN rings: x (crown frame) | width | z low | z high | height   (mm)")
for r in b[:: 5]:
    print(f"{r[0,0]-o[0]:8.1f}  w {np.ptp(r[:,1]):6.2f}  z {r[:,2].min()-o[2]:7.2f} .. {r[:,2].max()-o[2]:6.2f}  h {np.ptp(r[:,2]):6.2f}")
w = np.array([np.ptp(r[:,1]) for r in b]); h = np.array([np.ptp(r[:,2]) for r in b]); x = b[:, 0, 0]
print("widest", w.max(), "at x", x[w.argmax()], " deepest", h.max(), "at x", x[h.argmax()], " length", np.ptp(b[:, :, 0]))
sel = (x > -30) & (x < -5); print("neck/head region: narrowest width between -45 and -5:", w[(x>-45)&(x<-5)].min(), "at", x[(x>-45)&(x<-5)][w[(x>-45)&(x<-5)].argmin()])
print("\nEYES / FUNNEL (crown frame mm)")
for n in ("orbital_folds_mantle", "irises_iris", "horizontal_pupils_eye", "funnel_mantle"):
    v = part(n) - o
    if n != "funnel_mantle":
        for side in (-1, 1):
            q = v[np.sign(v[:, 1]) == side]; print(f"{n:24s} side {side:+d} center {q.mean(0)} size {np.ptp(q, axis=0)}")
    else: print(f"{n:24s} min {v.min(0)} max {v.max(0)}")
print("\nARMS: drawn radius by station (mean of ring distances) and length")
stations = np.r_[-9.0, -7.0, -5.0, -3.0, -1.0, np.linspace(0, 202, 104)]
for a in range(8):
    A = part(f"arm{a}_mantle").reshape(-1, 18, 3); c = A.mean(1); L = np.linalg.norm(np.diff(c, axis=0), axis=1).sum()
    rad = np.linalg.norm(A - c[:, None], axis=2).mean(1)
    print(f"arm{a} rings {len(A)} center-line length {L:.2f} buried {L-202:.2f}; diameters at s=0,20,50,100,150,200:", [round(2 * float(np.interp(q, stations, rad)), 2) for q in (0, 20, 50, 100, 150, 200)])
print("physics diameters at s=0,20,50,100,150,200:", [round(2000 * build.arm_radius(q / 1000), 2) for q in (0, 20, 50, 100, 150, 200)])
print("\nSUCKERS")
S = part("arm0_suckers_cup").reshape(-1, 6, 10, 3)
print("per arm", len(S), "rows of two:", len(S) // 2, "total", 8 * len(S))
c = S[:, 1].mean(1); dia = np.array([np.ptp(q[1][:, 0]) for q in S])
r0 = S[::2]; x0 = c[::2, 0]
print("distance from the arm base mm", x0[:8].round(2), "...", x0[-3:].round(2)); print("outer diameter mm", dia[::2][:8].round(2), "...", dia[::2][-3:].round(2))
print("spacing along the arm mm", np.diff(x0)[:6].round(2), "...", np.diff(x0)[-3:].round(2)); print("spacing / diameter", (np.diff(x0) / dia[::2][:-1])[:6].round(3), "...", (np.diff(x0) / dia[::2][:-1])[-3:].round(3))
print("distance between the two rows mm (centers)", np.linalg.norm(c[::2] - c[1::2], axis=1)[:5].round(2)); print("row pair side", (c[:2] - o).round(2))
print("sucker lowest z mm", part("arm0_suckers_cup")[:, 2].min(), "arm skin lowest z", part("arm0_mantle")[:, 2].min(), "deck top 0")
