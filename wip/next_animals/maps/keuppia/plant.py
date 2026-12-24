"""Fingerprint, mass, trim and hydrodynamic centres of the Keuppia swimmer in a checkout. usage: plant.py REPO OUT.json"""
import json, sys, os
repo, out = sys.argv[1], sys.argv[2]
sys.path.insert(0, repo); os.chdir(repo)
import mujoco, numpy as np
from examples.keuppia_levante.swim import load_swimmer, JET_N, NET_WEIGHT_FRACTION
from examples.shared.hydrodynamics import AddedMass
from examples.shared.marine_plant import current_plant
r = {}
try:
    p = current_plant("keuppia_levante")
    r["sha256"], r["components"] = p["sha256"], p["components"]
except Exception as e:
    r["plant_error"] = repr(e)[:300]
m = load_swimmer(); d = mujoco.MjData(m)
mujoco.mj_resetDataKeyframe(m, d, m.key("home").id); mujoco.mj_forward(m, d)
crown = d.body("mantle").xpos.copy(); R = d.body("mantle").xmat.reshape(3, 3).copy()
mass = mujoco.mj_getTotalmass(m); com = R.T @ (d.body("mantle").subtree_com - crown)
g = -m.opt.gravity[2]
r.update(nbody=m.nbody, njnt=m.njnt, nv=m.nv, nu=m.nu, ngeom=m.ngeom, nskin=m.nskin, mass_kg=mass,
         mantle_body_mass_g=1000 * m.body("mantle").mass[0], com_mm=(1000 * com).round(4).tolist(),
         weight_N=mass * g, net_weight_mN=1000 * mass * g * NET_WEIGHT_FRACTION, hover_ceiling_pct=100 * JET_N / (mass * g),
         trim_action=mass * g * NET_WEIGHT_FRACTION / JET_N,
         sites={n: (1000 * m.site(n).pos).round(3).tolist() for n in ("jet_forward", "jet_lateral", "jet_vertical")})
# observation size used by the policy
r["observation"] = m.nq - 7 + m.nv - 6 + 20
# passive fluid force on a uniform tow of the rigid body, and where its line of action passes (crown frame)
def tow(axis, speed=0.05):
    d2 = mujoco.MjData(m); mujoco.mj_resetDataKeyframe(m, d2, m.key("home").id)
    d2.qvel[axis] = speed; mujoco.mj_forward(m, d2)
    f = d2.qfrc_fluid[:3].copy(); t = d2.qfrc_fluid[3:6].copy()
    # point p with p x f = t (least squares, the part of t perpendicular to f)
    p = np.cross(f, t) / (f @ f)
    return f, t, p
r["drag_5cm_s"] = {}
for axis, name in enumerate("xyz"):
    f, t, p = tow(axis)
    r["drag_5cm_s"][name] = dict(force_mN=(1000 * f).round(4).tolist(), torque_mNm=(1000 * t).round(5).tolist(), line_point_mm=(1000 * p).round(3).tolist())
# wet inertia
s = AddedMass(m)
d3 = mujoco.MjData(m); mujoco.mj_resetDataKeyframe(m, d3, m.key("home").id); s.forward(d3)
try:
    full = np.zeros((m.nv, m.nv)); mujoco.mj_fullM(m, full, d3.qM); 
    r["dry_root_diag"] = np.diag(full)[:6].tolist()
except Exception as e:
    r["dry_err"] = repr(e)
for name in dir(s):
    pass
r["added_attrs"] = [n for n in dir(s) if not n.startswith("__")]
json.dump(r, open(out, "w"), indent=1)
print(json.dumps({k: v for k, v in r.items() if k not in ("components",)}, indent=1))
