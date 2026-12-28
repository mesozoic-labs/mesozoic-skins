"""land.py MODEL.xml WALK.npz STRIDE STRIDES DOWN: the last frames before each landing of the left foot, from the poses
and the times: steps ahead and down of the joint of the leading toe, mm, and the joints of the leg."""
import sys, numpy as np, mujoco
def told(xml, walk, stride, strides, share_down, toe="left_toe_3"):
    w = np.load(walk); q = w[[k for k in ("poses", "qpos") if k in w.files][0]]; along = stride * strides; n = len(q); F = n // strides
    m = mujoco.MjModel.from_xml_path(str(xml)); d = mujoco.MjData(m); b = m.body(toe).id; p = np.empty((n, 3))
    for i, x in enumerate(q):
        d.qpos[:] = x; mujoco.mj_kinematics(m, d); p[i] = d.xpos[b]
    t = np.arange(n) / F; t = t + 0.03 * strides / (2 * np.pi) * (np.sin(2 * np.pi * t / strides + 1) - np.sin(1))
    count = np.floor(t + 1e-9); down = (t - count) / share_down <= 1
    land = np.flatnonzero(down & ~np.roll(down, 1)); body = 1000 * along / n
    P = np.vstack([p - (along, 0, 0), p, p + (along, 0, 0)])
    rows = []
    for l in land:
        i = l + n; s = np.diff(P[i - 7 : i + 2], axis=0) * 1000
        rows.append(s)
    s = np.mean(rows, 0)
    hinge = [m.joint(j).name for j in range(1, m.njnt)]; ang = np.degrees(q[:, 7:]); st = np.diff(np.vstack([ang, ang[:1]]), axis=0); ac = st - np.roll(st, 1, 0)
    pick = [f"left_{x}" for x in ("thigh_swing", "shin_knee", "foot_ankle")]; ids = [hinge.index(x) for x in pick]
    near = np.unique((land[:, None] + np.arange(-3, 2)) % n)
    lift = np.flatnonzero(~down & np.roll(down, 1)); off = np.unique((lift[:, None] + np.arange(-1, 3)) % n)
    print("   ahead, last 7 steps:", s[:7, 0].round(0).astype(int).tolist(), f"= {s[6, 0] / body:.2f} of the body;  down:", (-s[:7, 2]).round(0).astype(int).tolist())
    print("   largest step a frame: " + ", ".join(f"{x[5:]} {np.abs(st[:, j]).max():.1f}" for x, j in zip(pick, ids)) + ";  largest change of it, at the landing: " + ", ".join(f"{np.abs(ac[near, j]).max():.1f}" for j in ids) + ";  at the take-off: " + ", ".join(f"{np.abs(ac[off, j]).max():.1f}" for j in ids) + ";  anywhere: " + ", ".join(f"{np.abs(ac[:, j]).max():.1f}" for j in ids))
if __name__ == "__main__":
    told(sys.argv[1], sys.argv[2], float(sys.argv[3]), int(sys.argv[4]), float(sys.argv[5]))
