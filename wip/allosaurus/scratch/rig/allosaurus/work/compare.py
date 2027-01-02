"""compare.py NAME [air] : the legs of build/NAME/walk.npz beside the table of the evidence, mean of all strides, and the rules of the brief."""
import sys, json
sys.path.insert(0, "/tmp/claude-0/s/175075497205/scratchpad/rig/allosaurus/work")
from bench import *
W = json.load(open(R.parents[1] / "evidence/allosaurus/evidence.json"))["recommendation"]["walk"]["hind_leg"]; T = np.array(W["rows"], float); col = {n: i for i, n in enumerate(W["columns"])}
folder = R / "build" / sys.argv[1]; model = rig.load(folder / "adult.xml"); data = mujoco.MjData(model); q = np.load(folder / "walk.npz")["qpos"][:-1]; strides = 4; frames = len(q) // strides
angle = lambda a, b: np.degrees(np.arctan2((b - a)[0], (a - b)[2])); out = {}; body = []
names = ["thigh from vertical", "shank from vertical", "metatarsus from vertical", "knee bend", "ankle bend", "hip joint height m", "toe base height m", "toe base ahead of the hips m", "toe base beside the middle line m", "knee beside the middle line m", "ankle beside the middle line m"]
deg = {n: np.degrees(q[:, model.joint(n).qposadr[0]]) for n in (model.joint(j).name for j in range(1, model.njnt))}
for side, late, way in (("left", 0, 1), ("right", 0.5, -1)):
    for i in range(len(q)):
        data.qpos[:] = q[i]; mujoco.mj_kinematics(model, data); mujoco.mj_comPos(model, data); at = lambda n: data.body(n).xpos
        hip, knee, ankle, toe = (at(f"{side}_{n}").copy() for n in ("thigh", "shin", "foot", "toe_3")); thigh, shank, foot = angle(hip, knee), angle(knee, ankle), angle(ankle, toe)
        out.setdefault(round(((i / frames) - late) % 1 * frames) % frames, []).append([thigh, shank, foot, thigh - shank, foot - shank, hip[2], toe[2], toe[0] - hip[0], way * toe[1], way * knee[1], way * ankle[1]])
        if side == "left":
            m = data.xmat[model.body("trunk").id].reshape(3, 3); h = data.xmat[model.body("skull").id].reshape(3, 3); body.append([*data.body("trunk").xpos, *data.subtree_com[1], *data.body("skull").xpos, np.degrees(np.arcsin(-m[2, 0])), np.degrees(np.arctan2(m[1, 0], m[0, 0])), np.degrees(np.arctan2(m[2, 1], m[2, 2])), np.degrees(np.arcsin(-h[2, 0])), np.degrees(np.arctan2(h[1, 0], h[0, 0])), *data.body("tail_11").xpos])
share = np.array(sorted(out)) / frames; mean = np.array([np.mean(out[k], 0) for k in sorted(out)]); every = np.array([r for k in out for r in out[k]])
SHOW = np.arange(0.7, 1.001, 0.05) if "air" in sys.argv else np.arange(0, 1, 0.1)
print("percent of stride:", *(f"{100 * s:6.0f}" for s in SHOW))
for j, name in enumerate(names):
    mine = np.interp(SHOW, share, mean[:, j], period=1); theirs = np.interp(SHOW, T[:, 0] / 100, T[:, col[name]]); k, digits = (1, 1) if j < 5 else (1000, 0)
    print(f"{name[:33]:34}mine  ", *(f"{k * x:6.{digits}f}" for x in mine)); print(f"{'':34}theirs", *(f"{k * x:6.{digits}f}" for x in theirs))
B = np.array(body); n = len(q); x = B[:, 0] - np.linspace(0, 1, n, endpoint=False) * 8
print(f"knee: least bend {every[:, 3].min():.1f} (inside angle at most {180 - every[:, 3].min():.1f}), thigh from the vertical {every[:, 0].min():.1f} to {every[:, 0].max():.1f}")
print(f"hips: height {B[:, 2].min():.3f} to {B[:, 2].max():.3f}, sway {1000 * np.ptp(B[:, 1]):.0f} mm in all, forward and back {1000 * np.ptp(x):.0f} mm; highest at {[int(k) for k in np.argsort(-B[:36, 2])[:2]]}, lowest at {[int(k) for k in np.argsort(B[:36, 2])[:2]]}, farthest left {int(B[:36, 1].argmax())}")
print(f"pelvis pitch {B[:, 9].min():.1f} to {B[:, 9].max():.1f}, yaw {B[:, 10].min():.1f} to {B[:, 10].max():.1f}, roll {B[:, 11].min():.1f} to {B[:, 11].max():.1f}")
print(f"head: pitch {B[:, 12].min():.1f} to {B[:, 12].max():.1f}, yaw {B[:, 13].min():.1f} to {B[:, 13].max():.1f}, height {1000 * np.ptp(B[:, 8]):.0f} mm in all; tail end {B[:, 16].min():.2f} to {B[:, 16].max():.2f} high, {1000 * np.ptp(B[:, 15]):.0f} mm sideways; jaw {deg['jaw_open'].min():.1f} to {deg['jaw_open'].max():.1f}")
