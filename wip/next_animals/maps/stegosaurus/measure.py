"""Measure a compiled Stegosaurus model: python measure.py model.xml"""
import json, sys
import numpy as np, mujoco

path = sys.argv[1]
m = mujoco.MjModel.from_xml_path(path)
d = mujoco.MjData(m)
mujoco.mj_forward(m, d)
print("file", path)
print("nq nv nu nbody njnt ngeom nmesh nskin nsite nkey ntex nmat neq ntendon", m.nq, m.nv, m.nu, m.nbody, m.njnt, m.ngeom, m.nmesh, m.nskin, m.nsite, m.nkey, m.ntex, m.nmat, m.neq, m.ntendon)
print("timestep", m.opt.timestep, "integrator", m.opt.integrator, "cone", m.opt.cone, "gravity", m.opt.gravity, "solver", m.opt.solver, m.opt.iterations)
print()
print("BODIES world x y z (m) | parent | body mass kg | subtree mass | body COM world (xipos) | diag inertia")
for i in range(1, m.nbody):
    b = m.body(i)
    print(f"{i:2d} {b.name:10s} {d.xpos[i][0]:9.5f} {d.xpos[i][1]:9.5f} {d.xpos[i][2]:9.5f} | {m.body(m.body_parentid[i]).name:8s} | {m.body_mass[i]:9.4f} | {m.body_subtreemass[i]:9.4f} | {d.xipos[i][0]:8.4f} {d.xipos[i][1]:8.4f} {d.xipos[i][2]:8.4f} | {np.array2string(m.body_inertia[i], precision=4)}")
print("total mass", mujoco.mj_getTotalmass(m), "COM", d.subtree_com[0], d.subtree_com[m.body('torso').id])
print()
print("JOINTS world anchor | axis world | range rad | range deg | stiffness | damping | armature | actuator range")
act = {m.actuator(i).trnid[0]: m.actuator(i) for i in range(m.nu)}
for j in range(m.njnt):
    J = m.joint(j)
    r = m.jnt_range[j]
    a = act.get(j)
    dof = m.jnt_dofadr[j]
    print(f"{j:2d} {J.name:14s} {d.xanchor[j][0]:9.5f} {d.xanchor[j][1]:9.5f} {d.xanchor[j][2]:9.5f} | {np.round(d.xaxis[j],4)} | {r[0]:.4f} {r[1]:.4f} | {np.rad2deg(r[0]):.1f} {np.rad2deg(r[1]):.1f} | k {m.jnt_stiffness[j]:.1f} | c {m.dof_damping[dof]:.1f} | arm {m.dof_armature[dof]:.2f} | {a.ctrlrange if a is not None else 'passive'}")
print()
print("SEGMENTS joint centre to joint centre")
def dist(a, b): return float(np.linalg.norm(d.body(a).xpos - d.body(b).xpos))
for leg in ("lf", "rf", "lh", "rh"):
    u, l, f = d.body(leg + "_upper").xpos, d.body(leg + "_lower").xpos, d.body(leg + "_foot").xpos
    s = d.site(leg + "_sole").xpos
    p, q = l - u, f - l
    inc = lambda v: np.rad2deg(np.arctan2(v[0], -v[2]))
    inner = np.rad2deg(np.arccos(np.dot(-p, q) / np.linalg.norm(p) / np.linalg.norm(q)))
    print(f"{leg}: upper {np.linalg.norm(p):.5f} lower {np.linalg.norm(q):.5f} foot (ankle/wrist to sole site) {np.linalg.norm(f - s):.5f} | hip/shoulder z {u[2]:.5f} knee/elbow {np.round(l,5)} ankle/wrist {np.round(f,5)} | inclination from vertical toward nose upper {inc(p):.2f} lower {inc(q):.2f} deg | inner angle {inner:.2f} | sole {np.round(s,5)} | sum {np.linalg.norm(p)+np.linalg.norm(q)+np.linalg.norm(f-s):.4f}")
S, H = d.body("lf_upper").xpos, d.body("lh_upper").xpos
print("shoulder to hip dx, dy, dz, dist", S - H, float(np.linalg.norm((S - H)[[0, 2]])))
print("fore/hind lengths: upper", 0 if dist('lh_upper','lh_lower')==0 else dist('lf_upper','lf_lower')/dist('lh_upper','lh_lower'), "lower", dist('lf_lower','lf_foot')/dist('lh_lower','lh_foot'))
for a, b in (("torso", "neck"), ("neck", None), ("tail_1", "tail_2"), ("tail_2", "tail_3"), ("tail_3", "tail_4")):
    if b: print(a, "->", b, d.body(b).xpos - d.body(a).xpos, dist(a, b))
print("SITES")
for i in range(m.nsite): print("  ", m.site(i).name, np.round(d.site_xpos[i], 5))

print()
print("EXTENTS")
scene = mujoco.MjvScene(m, maxgeom=m.ngeom + m.nskin + 100)
opt = mujoco.MjvOption()
mujoco.mjv_updateScene(m, d, opt, None, mujoco.MjvCamera(), mujoco.mjtCatBit.mjCAT_ALL, scene)
sv = scene.skinvert.reshape(-1, 3).copy()
points = {}
for i in range(m.nskin):
    a, n = m.skin_vertadr[i], m.skin_vertnum[i]
    points["skin:" + m.skin(i).name if hasattr(m, 'skin') else "skin" + str(i)] = sv[a:a + n]
for g in range(m.ngeom):
    if m.geom_bodyid[g] == 0: continue
    if m.geom_type[g] == mujoco.mjtGeom.mjGEOM_MESH:
        k = m.geom_dataid[g]
        v = m.mesh_vert[m.mesh_vertadr[k]: m.mesh_vertadr[k] + m.mesh_vertnum[k]]
        points["mesh:" + m.geom(g).name] = v @ d.geom_xmat[g].reshape(3, 3).T + d.geom_xpos[g]
    elif m.geom_type[g] == mujoco.mjtGeom.mjGEOM_ELLIPSOID and m.geom_group[g] != 3:
        R = d.geom_xmat[g].reshape(3, 3); s = m.geom_size[g]
        e = np.sqrt(((R * s) ** 2).sum(1))
        points["ell:" + m.geom(g).name] = np.array([d.geom_xpos[g] - e, d.geom_xpos[g] + e])
allv = np.vstack(list(points.values()))
print("all visible  min", allv.min(0), "max", allv.max(0), "size", np.ptp(allv, axis=0))
for key in points:
    v = points[key]
    if key.startswith("skin") or "plate" in key or "spike" in key or "beak" in key or "dentary" in key:
        print(f"  {key:28s} min {np.round(v.min(0),4)} max {np.round(v.max(0),4)} size {np.round(np.ptp(v,axis=0),4)} n {len(v)}")
body = np.vstack([v for k, v in points.items() if k.startswith('skin')])
print("skins only min", body.min(0), "max", body.max(0), "size", np.ptp(body, axis=0))

print()
print("COLLIDERS")
floor = m.geom("ground").id
for g in range(m.ngeom):
    if g == floor: continue
    if (m.geom_contype[g] & m.geom_conaffinity[floor]) or (m.geom_conaffinity[g] & m.geom_contype[floor]) or m.geom_group[g] == 3:
        print(f"  {m.geom(g).name:28s} body {m.body(m.geom_bodyid[g]).name:9s} type {mujoco.mjtGeom(m.geom_type[g]).name[7:]:10s} size {np.round(m.geom_size[g],4)} pos {np.round(d.geom_xpos[g],4)} contype {m.geom_contype[g]} conaff {m.geom_conaffinity[g]} group {m.geom_group[g]}")
print()
print("FEET plan-view rectangle of the oriented sole ellipsoids")
for leg in ("lf", "rf", "lh", "rh"):
    body = m.body(leg + "_foot").id
    ids = np.flatnonzero((m.geom_bodyid == body) & (m.geom_contype != 0))
    axis = d.geom_xmat[ids].reshape(-1, 3, 3)
    radius = np.linalg.norm(axis * m.geom_size[ids, None, :], axis=-1)
    c = d.geom_xpos[ids]
    lo, hi = (c - radius).min(0), (c + radius).max(0)
    print(leg, [m.geom(i).name for i in ids], "x", lo[0], hi[0], "y", lo[1], hi[1], "z", lo[2], hi[2], "length", hi[0]-lo[0], "width", hi[1]-lo[1], "area", (hi[0]-lo[0])*(hi[1]-lo[1]))
