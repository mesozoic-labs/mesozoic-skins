"""Volume of the visible surfaces against the masses: python volumes.py MODEL.xml"""
import sys
import mujoco, numpy as np

m = mujoco.MjModel.from_xml_path(sys.argv[1]); d = mujoco.MjData(m); mujoco.mj_forward(m, d)
scene = mujoco.MjvScene(m, maxgeom=m.ngeom + 100)
mujoco.mjv_updateScene(m, d, mujoco.MjvOption(), None, mujoco.MjvCamera(), mujoco.mjtCatBit.mjCAT_DYNAMIC, scene)
V = scene.skinvert.reshape(-1, 3).astype(float)


def skin(i):
    a, n = m.skin_vertadr[i], m.skin_vertnum[i]
    f0, fn = m.skin_faceadr[i], m.skin_facenum[i]
    return V[a : a + n], m.skin_face[f0 : f0 + fn]


def volume(v, f):
    return float(np.einsum("ij,ij->i", v[f[:, 0]], np.cross(v[f[:, 1]], v[f[:, 2]])).sum() / 6)


def edges(f):
    e = np.sort(np.concatenate((f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]])), axis=1)
    _, c = np.unique(e, axis=0, return_counts=True)
    return {int(k): int((c == k).sum()) for k in np.unique(c)}


names = [mujoco.mj_id2name(m, mujoco.mjtObj.mjOBJ_SKIN, i) for i in range(m.nskin)]
for i, n in enumerate(names):
    v, f = skin(i)
    print(f"{n:12s} {len(v)} vertices {len(f)} faces, faces per edge {edges(f)}, volume {volume(v, f):+.4f} m3, x {v[:,0].min():.3f}..{v[:,0].max():.3f} y {v[:,1].min():.3f}..{v[:,1].max():.3f} z {v[:,2].min():.3f}..{v[:,2].max():.3f}")

# Slice the axial hide by x with cross sections: area of the ring polygon at each station
v, f = skin(names.index("axial_hide"))
tri = v[f]


def section(x):
    """Area of the cut at x by the shoelace rule over the cut segments, seen along x."""
    out = 0.0
    s = tri[:, :, 0] - x
    for t, k in zip(tri, s):
        side = k > 0
        if side.all() or not side.any():
            continue
        pts = []
        for a, b in ((0, 1), (1, 2), (2, 0)):
            if side[a] != side[b]:
                w = k[a] / (k[a] - k[b])
                pts.append((t[a] + w * (t[b] - t[a]), side[a]))
        # orient: from the crossing that leaves to the one that enters
        (p, pa), (q, _) = pts
        if not pa:
            p, q = q, p
        out += 0.5 * (p[1] * q[2] - q[1] * p[2])
    return abs(out)


xs = np.linspace(-3.73, 1.996, 230)
A = np.array([section(x) for x in xs])
cuts = {"tail_4": (-3.73, -3.121), "tail_3": (-3.121, -2.623), "tail_2": (-2.623, -1.86), "tail_1": (-1.86, -1.195), "torso": (-1.195, 1.058), "neck+head": (1.058, 1.996)}
total = np.trapezoid(A, xs)
print(f"axial hide by sections: {total:.4f} m3")
for name, (lo, hi) in cuts.items():
    grid = np.linspace(lo, hi, 60)
    vol = np.trapezoid(np.interp(grid, xs, A), grid)
    body = name.split("+")[0]
    if body in ("head",): continue
    mass = m.body(body).mass[0]
    print(f"  {name:10s} {vol:.4f} m3, own mass {mass:7.1f} kg, {mass / vol:6.0f} kg/m3")
for leg in ("lf", "lh"):
    v2, f2 = skin(names.index(leg + "_hide")); vol = abs(volume(v2, f2)); mass = sum(m.body(f"{leg}_{p}").mass[0] for p in ("upper", "lower", "foot"))
    print(f"  {leg} leg     {vol:.4f} m3 (part of it inside the trunk), mass {mass:.0f} kg, {mass / vol:.0f} kg/m3")
print("trunk proxies:")
for n in ("pelvis", "ribs", "chest"):
    g = m.geom("axial_collision_" + n).id; size = m.geom_size[g]; vol = 4 / 3 * np.pi * size.prod()
    print(f"  {n:7s} {vol:.4f} m3, center {np.round(d.geom_xpos[g],3)}, half axes {size}")
i = np.argmax(A); print(f"largest section {A[i]:.3f} m2 at x {xs[i]:.2f}")
