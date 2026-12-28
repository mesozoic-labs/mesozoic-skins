"""Derive the numbers that build_anatomy.py carries by hand from a built model file.

    python derive_numbers.py MODEL.xml

* left_hold: torque of the five left leg servos that holds the home pose, N m. Static inverse dynamics with half of the
  weight on each foot, applied straight up under the whole animal's center of mass (x) at the width of the toe base
  joint (y). On physics r3 this gives the committed tuple to every printed digit.
* kv: critical damping 2 sqrt(kp I), I = diagonal of the mass matrix at home (free root, armature included), rounded to
  three figures as in the script.
"""
import sys
import mujoco
import numpy as np

JOINTS = ("hip_roll", "hip_pitch", "knee", "ankle", "mtp")


def derive(xml):
    m = mujoco.MjModel.from_xml_path(str(xml))
    d = mujoco.MjData(m)
    mujoco.mj_resetDataKeyframe(m, d, m.key("home").id)
    mujoco.mj_forward(m, d)
    total = m.body("pelvis").subtreemass[0]
    half = -total * m.opt.gravity[2] / 2
    com = d.subtree_com[m.body("pelvis").id]
    q = d.qfrc_bias.copy()
    for side in "lr":
        jac = np.zeros((3, m.nv))
        point = np.array([com[0], d.xanchor[m.joint(f"{side}_mtp").id][1], 0.0])
        mujoco.mj_jac(m, d, jac, None, point, m.body(f"{side}_foot").id)
        q -= jac[2] * half
    assert np.abs(q[:6]).max() < 1e-6, q[:6]  # the root is in balance
    mass = np.zeros((m.nv, m.nv))
    mujoco.mj_fullM(m, d, mass)
    dof = [m.joint(f"l_{n}").dofadr[0] for n in JOINTS]
    kp = np.array([m.actuator(f"l_{n}").gainprm[0] for n in JOINTS])
    inertia = mass[dof, dof]
    kv = 2 * np.sqrt(kp * inertia)
    return dict(hold=q[dof], inertia=inertia, kp=kp, kv=kv, kv3=[float(f"{v:.3g}") for v in kv], mass=total, com=com,
                mgh=total * 9.81 * com[2], hip=d.xanchor[m.joint("l_hip_pitch").id][2])


if __name__ == "__main__":
    out = derive(sys.argv[1])
    np.set_printoptions(suppress=True, precision=6)
    for k, v in out.items():
        print(f"{k:8s}", v)
