"""poses.py [NAME ...] : the named poses from gait.py, their distance to the limits, what touches the ground, and pictures pics/pose_*.png."""
import sys
sys.path.insert(0, "/tmp/claude-0/s/175075497205/scratchpad/rig/allosaurus/work")
from walked import *
from look import Stage, page
made, w, bones = rigged(); model = model_of(bones); walked = gait.prepared(model, bones, made, w); only = [a for a in sys.argv[1:] if not a.startswith("-")]
if only: gait.MOVES = {k: x for k, x in gait.MOVES.items() if k in only}
still = gait.stills(walked); old = dict(np.load(R / "build/stills.npz")) if (R / "build/stills.npz").exists() else {}; np.savez(R / "build/stills.npz", **(old | still))
data = mujoco.MjData(model); names = [model.joint(j).name for j in range(1, model.njnt)]; lim = np.degrees(model.jnt_range[1:]); stage = Stage((960, 540)); v = np.vstack([made["hide"][0], made["claws"][0], made["teeth"][0]])[::3]; t = np.vstack([w["hide"], w["claws"], w["teeth"]])[::3]; main = t.argmax(1); poser = Poser(bones)
angle = lambda a, b: np.degrees(np.arctan2((b - a)[0], (a - b)[2])); out = []
for name, q in still.items():
    data.qpos[:] = q; mujoco.mj_kinematics(model, data); mujoco.mj_comPos(model, data); d = np.degrees(q[7:]); room = np.minimum(d - lim[:, 0], lim[:, 1] - d); at = lambda n: data.body(n).xpos.copy()
    print(f"\n{name}: nearest to a limit", {names[j]: round(float(room[j]), 1) for j in np.argsort(room)[:5]}, "center of mass", np.round(data.subtree_com[1], 3), "hips", np.round(at("trunk"), 3))
    for s in ("left", "right"): h, k, a, b = (at(f"{s}_{n}") for n in ("thigh", "shin", "foot", "toe_3")); print(f"   {s:5} thigh {angle(h, k):5.1f} shank {angle(k, a):5.1f} metatarsus {angle(a, b):5.1f}, base of toe III {np.round(b[:2] - at('trunk')[:2] * (1, 0), 2)}")
    now = poser.places(v, t, q); low = {list(bones)[i]: round(1000 * now[main == i, 2].min()) for i in np.unique(main)}; print("   lowest skin, mm", dict(sorted(low.items(), key=lambda r: r[1])[:9]), "snout", np.round(now[now[:, 0].argmax()], 2))
    hips = at("trunk")
    for way, far, up in ((90, 15.5, 3), (30, 13, 7)): out.append((f"{name} from {way}", stage.shot(q, hips * (1, 1, 0) + ((-1.0, 0, 1.15) if way == 90 else (.35, 0, 1.15)), far, way, up, 19.5 if way == 90 else 17)))
page(out, 2, R / f"pics/poses{'_' + only[0] if only else ''}.png")
