"""Volume of the drawn Keuppia (posed) against the physics shapes. Usage: measure_volume.py [grid mm] [REPO]"""
import sys
sys.dont_write_bytecode = True
H = float(sys.argv[1]) if len(sys.argv) > 1 else 0.5
REPO = sys.argv[2] if len(sys.argv) > 2 else "/home/user/mesozoic-labs/proportions"
sys.path.insert(0, REPO); sys.argv = sys.argv[:1]
import mujoco, numpy as np
from examples.keuppia_levante import build, swim
m = mujoco.MjModel.from_xml_path(str(build.MODEL_PATH)); d = mujoco.MjData(m); mujoco.mj_forward(m, d)
scene = mujoco.MjvScene(m, maxgeom=3000); mujoco.mjv_updateScene(m, d, mujoco.MjvOption(), None, mujoco.MjvCamera(), mujoco.mjtCatBit.mjCAT_ALL, scene)
V = scene.skinvert.reshape(-1, 3)[: m.nskinvert].astype(float) * 1000
def tris(name):
    i = m.skin(name).id; v = V[m.skin_vertadr[i]:m.skin_vertadr[i] + m.skin_vertnum[i]]
    return v[m.skin_face[m.skin_faceadr[i]:m.skin_faceadr[i] + m.skin_facenum[i]]]
signed = lambda t: float(np.einsum("ij,ij->i", t[:, 0], np.cross(t[:, 1], t[:, 2])).sum() / 6)
lo = V.min(0) - 2 * H; n = np.ceil((V.max(0) + 2 * H - lo) / H).astype(int); xs = lo[0] + (np.arange(n[0]) + .5) * H
def fill(tri):
    hits = {}
    ty, tz = (tri[:, :, 1] - lo[1]) / H - .5 + 1e-7, (tri[:, :, 2] - lo[2]) / H - .5 + 1.3e-7
    for a, y, z in zip(tri, ty, tz):
        j0, j1, k0, k1 = int(np.ceil(y.min())), int(np.floor(y.max())), int(np.ceil(z.min())), int(np.floor(z.max()))
        if j1 < j0 or k1 < k0: continue
        D = (y[1] - y[0]) * (z[2] - z[0]) - (y[2] - y[0]) * (z[1] - z[0])
        if abs(D) < 1e-14: continue
        for j in range(j0, j1 + 1):
            for k in range(k0, k1 + 1):
                p = ((j - y[0]) * (z[2] - z[0]) - (y[2] - y[0]) * (k - z[0])) / D; q = ((y[1] - y[0]) * (k - z[0]) - (j - y[0]) * (z[1] - z[0])) / D
                if p >= 0 and q >= 0 and p + q <= 1: hits.setdefault((j, k), []).append(a[0, 0] + p * (a[1, 0] - a[0, 0]) + q * (a[2, 0] - a[0, 0]))
    out = np.zeros(n, bool); odd = 0
    for (j, k), x in hits.items():
        x = sorted(x)
        if len(x) % 2: odd += 1; x = [x[0], x[-1]]
        for a, c in zip(x[::2], x[1::2]): out[(xs >= a) & (xs < c), j, k] = True
    return out, odd, len(hits)
cell = H ** 3; union = np.zeros(n, bool); arms = np.zeros(n, bool)
names = ["mantle_head_and_crown_mantle"] + [f"arm{a}_mantle" for a in range(8)] + ["funnel_mantle"]
grids = {}
for name in names:
    g, o, h = fill(tris(name)); grids[name] = g; before = union.sum(); union |= g
    if name.startswith("arm"): arms |= g
    print(f"{name:32s} mesh volume {signed(tris(name))/1000:9.3f} cm3  grid {g.sum()*cell/1000:8.3f} cm3  adds {(union.sum()-before)*cell/1000:8.3f} cm3 (open columns {o} of {h})")
body = grids[names[0]]
cc = lambda g: g.sum() * cell / 1000
yy = np.indices(n)
print(f"arms together {cc(arms):.3f} cm3, inside the body {cc(arms & body):.3f} cm3; outside {cc(arms & ~body):.3f}")
print(f"drawn animal {cc(union):.3f} cm3 = {cc(union)*1.025:.1f} g at 1025 kg/m3")
def centroid(g):
    i = np.argwhere(g); return lo + (i.mean(0) + .5) * H
print("drawn centroid (crown frame mm)", (centroid(union) - d.body('arm_crown').xpos * 1000).round(2), " body alone", (centroid(body) - d.body('arm_crown').xpos * 1000).round(2))
# drawn body behind and in front of the eyes / the physics mantle's front
c = d.body("arm_crown").xpos * 1000; col = body.sum((1, 2)) * cell / 1000; X = xs - c[0]
for cut in (-34, -24, -16.5, -2, 0): print(f"drawn body in front of x={cut}: {col[X > cut].sum():.2f} cm3")
s = swim.load_swimmer(); sd = mujoco.MjData(s); mujoco.mj_forward(s, sd)
G = np.stack(np.meshgrid(xs, lo[1] + (np.arange(n[1]) + .5) * H, lo[2] + (np.arange(n[2]) + .5) * H, indexing="ij"), -1).astype(np.float32)
i = s.geom("mantle").id
ell = (((G - sd.geom_xpos[i] * 1000) / (s.geom_size[i] * 1000)) ** 2).sum(-1) <= 1
phys = ell.copy(); caps = np.zeros(n, bool)
for g in range(s.ngeom):
    if s.geom_type[g] != mujoco.mjtGeom.mjGEOM_CAPSULE: continue
    r, hl = s.geom_size[g][:2] * 1000; ax = sd.geom_xmat[g].reshape(3, 3)[:, 2]; q = G - sd.geom_xpos[g] * 1000
    t = np.clip(q @ ax, -hl, hl); caps |= ((q - t[..., None] * ax) ** 2).sum(-1) <= r * r
phys |= caps
print(f"physics mantle ellipsoid {cc(ell):.3f} cm3 (formula {4/3*np.pi*np.prod(s.geom_size[i])*1e6:.3f}); capsules {cc(caps):.3f} cm3, inside the ellipsoid {cc(caps & ell):.3f}; union {cc(phys):.3f}")
capv = sum(np.pi * s.geom_size[g][0] ** 2 * 2 * s.geom_size[g][1] + 4 / 3 * np.pi * s.geom_size[g][0] ** 3 for g in range(s.ngeom) if s.geom_type[g] == mujoco.mjtGeom.mjGEOM_CAPSULE) * 1e6
print(f"sum of the capsule volumes {capv:.3f} cm3; arm mass {1000*(s.body_mass.sum()-s.body_mass[1]):.3f} g = {1000*(s.body_mass.sum()-s.body_mass[1])/1.05:.3f} cm3 at 1050 kg/m3")
print(f"drawn body not covered by the physics {cc(body & ~phys):.2f} cm3; ellipsoid outside the drawn body {cc(ell & ~body):.2f} cm3")
print(f"mass: swimmer {1000*s.body_mass.sum():.2f} g; drawn {cc(union)*1.025:.1f} g; ratio {cc(union)*1.025/(1000*s.body_mass.sum()):.3f}")
