"""Measure both Keuppia models. Usage: measure.py [REPO]"""
import sys
sys.dont_write_bytecode = True
REPO = sys.argv[1] if len(sys.argv) > 1 else "/home/user/mesozoic-labs/proportions"
sys.path.insert(0, REPO)
import mujoco, numpy as np
from examples.keuppia_levante import build, swim
np.set_printoptions(precision=6, suppress=True, linewidth=190)
MM = 1000

def show(title, m, key=None):
    d = mujoco.MjData(m)
    if key: mujoco.mj_resetDataKeyframe(m, d, m.key(key).id)
    mujoco.mj_forward(m, d)
    print("=" * 30, title)
    print("nbody", m.nbody, "njnt", m.njnt, "nq", m.nq, "nv", m.nv, "nu", m.nu, "ntendon", m.ntendon, "ngeom", m.ngeom, "nskin", m.nskin,
          "nsite", m.nsite, "nsensor", m.nsensor, "nkey", m.nkey, "ncam", m.ncam, "nlight", m.nlight, "nmat", m.nmat, "ntex", m.ntex)
    print("opt: timestep", m.opt.timestep, "integrator", mujoco.mjtIntegrator(m.opt.integrator).name, "cone", mujoco.mjtCone(m.opt.cone).name,
          "impratio", m.opt.impratio, "density", m.opt.density, "viscosity", m.opt.viscosity, "wind", m.opt.wind, "gravity", m.opt.gravity)
    print("stat: center", m.stat.center, "extent", m.stat.extent, "meanmass", m.stat.meanmass, "meansize", m.stat.meansize)
    root = 1
    print("total mass kg", mujoco.mj_getTotalmass(m), "COM world mm", d.subtree_com[root] * MM, " COM rel crown origin mm", (d.subtree_com[root] - d.xpos[root]) * MM)
    print("net weight N", float(-m.opt.gravity[2] * (m.body_mass @ (1 - m.body_gravcomp))), "weight N", float(-m.opt.gravity[2] * m.body_mass.sum()))
    print("\nBODIES name <- parent | world pos mm | mass g | COM world mm | principal inertia kg m2 | gravcomp")
    for b in range(1, m.nbody):
        print(f"{m.body(b).name:12s} <- {m.body(m.body_parentid[b]).name:12s} {d.xpos[b]*MM} m {m.body_mass[b]*1000:10.5f} g  com {d.xipos[b]*MM} I {m.body_inertia[b]} gc {m.body_gravcomp[b]:.4f}")
    print("\nJOINTS name body | anchor mm | axis | range deg | stiffness | damping | armature")
    for j in range(m.njnt):
        a = m.jnt_dofadr[j]
        print(f"{m.joint(j).name:14s} t{m.jnt_type[j]} {m.body(m.jnt_bodyid[j]).name:9s} {d.xanchor[j]*MM} {d.xaxis[j]} {np.degrees(m.jnt_range[j])} k {m.jnt_stiffness[j]:.6g} c {m.dof_damping[a]:.6g} arm {m.dof_armature[a]:.3g} M0 {m.dof_M0[a]:.4g}")
    print("\nGEOMS name type body | size mm | center mm | group | con | mass by volume at 1025 | fluid")
    for g in range(m.ngeom):
        s = m.geom_size[g]
        t = mujoco.mjtGeom(m.geom_type[g]).name
        print(f"{m.geom(g).name:14s} {t:16s} {m.body(m.geom_bodyid[g]).name:10s} {s*MM} {d.geom_xpos[g]*MM} gr{m.geom_group[g]} con {m.geom_contype[g]}/{m.geom_conaffinity[g]} fluid {m.geom_fluid[g]}")
    print("\nSITES mm")
    for s in range(m.nsite):
        print(f"{m.site(s).name:14s} {m.body(m.site_bodyid[s]).name:10s} local {m.site_pos[s]*MM} world {d.site_xpos[s]*MM}")
    print("\nTENDONS")
    for t in range(m.ntendon):
        print(m.tendon(t).name, "length mm", d.ten_length[t] * MM, "stiffness", m.tendon_stiffness[t], "damping", m.tendon_damping[t], "frictionloss", m.tendon_frictionloss[t])
    print("\nACTUATORS")
    for u in range(m.nu):
        print(m.actuator(u).name, "gear", m.actuator_gear[u], "ctrl", m.actuator_ctrlrange[u], "limited", m.actuator_ctrllimited[u], "forcelimited", m.actuator_forcelimited[u], "force", m.actuator_forcerange[u], "gain", m.actuator_gainprm[u, 0])
    print("\nSEGMENTS joint center to joint center (mm)")
    for a in range(8):
        pts = [d.body(f"arm{a}_{i}").xpos.copy() for i in range(build.LINKS)] + [d.site(f"arm{a}_tip").xpos.copy()]
        seg = [np.linalg.norm(q - p) * MM for p, q in zip(pts, pts[1:])]
        print(f"arm{a}: root {pts[0]*MM} tip {pts[-1]*MM} segments {np.round(seg, 5)} sum {sum(seg):.4f} straight {np.linalg.norm(pts[-1]-pts[0])*MM:.3f} mantle_rear to tip {np.linalg.norm(pts[-1]-d.site('mantle_rear').xpos)*MM:.3f}")
    print("\nMASS by group g: crown", m.body_mass[1]*1000, "arms", [round(1000*sum(m.body(f'arm{a}_{i}').mass[0] for i in range(build.LINKS)), 5) for a in range(8)])
    print("contacts at rest", d.ncon)
    return m, d

m, d = show("DRY model.xml", mujoco.MjModel.from_xml_path(str(build.MODEL_PATH)))
s, sd = show("SWIMMER load_swimmer()", swim.load_swimmer(), "home")
np.set_printoptions(precision=8, suppress=False, linewidth=190)
print("swimmer mantle inertia", s.body_inertia[1], "crown-frame ipos", s.body_ipos[1])
print("arm radii mm at segment centers", [round(1000 * build.arm_radius((i + .5) * build.LENGTH), 4) for i in range(10)])
