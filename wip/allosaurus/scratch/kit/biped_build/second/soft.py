"""soft.py MODEL.xml WALK.npz STRIDE STRIDES [NAME]: how a foot lands and swings, from the poses alone.
For each landing of the left foot: its last steps in the air (mm a frame, joint of the leading toe), the last step over the
way of the body in a frame, the largest steps and changes of step of the joints in the air and at the landing."""
import sys, numpy as np, mujoco
from pathlib import Path
def measured(xml, q, along, toe="left_toe_3", fps=24, show=True):
    m = mujoco.MjModel.from_xml_path(str(xml)); d = mujoco.MjData(m); b = m.body(toe).id; n = len(q); p = np.empty((n, 3))
    for i, x in enumerate(q):
        d.qpos[:] = x; mujoco.mj_kinematics(m, d); p[i] = d.xpos[b]
    nxt = np.roll(p, -1, 0).copy(); nxt[-1, 0] += along
    step = 1000 * np.hypot(*(nxt - p)[:, :2].T); body = 1000 * along / n
    # it lands where the longest swing ends: the first frame after a run of quick steps in which it stays
    quick = step > 0.35 * body
    out = []
    for i in range(n):
        if quick[i - 1] and not quick[i] and not quick[(i + 1) % n] and step[(np.arange(i - 8, i)) % n].max() > 2 * body:
            out.append(i)
    hinge = [m.joint(j).name for j in range(1, m.njnt)]; ang = np.degrees(q[:, 7:])
    st = np.diff(np.vstack([ang, ang[:1]]), axis=0); ac = st - np.roll(st, 1, 0)
    legs = [j for j, x in enumerate(hinge) if x.startswith("left_") and any(k in x for k in ("thigh", "shin", "foot"))]
    big = {hinge[j][5:]: round(float(np.abs(st[:, j]).max()), 1) for j in legs}
    kink = {hinge[j][5:]: round(float(max(np.abs(ac[[i % n, (i + 1) % n, (i - 1) % n], j]).max() for i in out)), 1) for j in legs} if out else {}
    ends = [step[(np.arange(l - 6, l + 2)) % n].round(0).astype(int).tolist() for l in out]
    share = [round(float(step[l - 1] / body), 2) for l in out]
    high = [(1000 * p[(np.arange(l - 5, l + 1)) % n, 2]).round(0).astype(int).tolist() for l in out]
    if show:
        print("  lands at", out, "last steps, mm a frame", ends[:2], "share of the body's speed", share)
        print("  height of the joint of the toe before", high[:2])
        print("  largest steps, degrees", big)
        print("  largest change of the step within a frame of the landing", kink)
    return share, big, kink
if __name__ == "__main__":
    w = np.load(sys.argv[2]); q = w[[k for k in ("poses", "qpos") if k in w.files][0]]
    measured(sys.argv[1], q, float(sys.argv[3]) * int(sys.argv[4]))
