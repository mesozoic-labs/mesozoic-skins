"""tailfit.py : the tail's end for several settings, without the legs."""
import sys, itertools
sys.path.insert(0, "/tmp/claude-0/s/175075497205/scratchpad/rig/allosaurus/work")
from walked import *
q = np.load(R / "build/walk1.npz")["poses"]; model = model_of(skeleton.bodies()); data = mujoco.MjData(model)
adr = {model.joint(j).name: int(model.jnt_qposadr[j]) for j in range(1, model.njnt)}
walked = object.__new__(gait.Walk); c = json.loads(json.dumps(gait.WALK)); walked.c = c; walked.names = gait.NAMES; walked.t = np.arange(144) / 36
from sculptkit import walk as kit
TURN = 2 * np.pi; m = np.array([(lambda o: (mujoco.mju_quat2Mat(o, x), o)[1])(np.zeros(9)).reshape(3, 3) for x in q[:, 3:7]]); pitch = np.degrees(np.arcsin(-m[:, 2, 0])); t = walked.t
def tail(aside, up, by, level, lift, drift):
    n = len(aside); loop = TURN * t / 4; top, share = lift; out = {}
    for i, (a, u, b) in enumerate(zip(aside, up, by), 1):
        far = 3 * i / n; slow = np.sin(loop + .8 - .5 * far), np.sin(loop + 1.9 - .4 * far)
        out[f"tail_{i}_yaw"] = a * np.cos(TURN * (t - c["body"]["yaw"][1] - b)) + drift[0] * slow[0]
        late = np.interp(t - share * b, np.r_[t - 4, t, t + 4], np.r_[pitch - pitch.mean()] .repeat(1) if False else np.tile(pitch - pitch.mean(), 3))
        out[f"tail_{i}_pitch"] = u * np.cos(2 * TURN * (t - top - share * b)) + drift[1] * slow[1] - level / n * late
    return out
def ends(a):
    spots = []
    for k in range(144):
        x = q[k].copy()
        for name, v in a.items(): x[adr[name]] = np.deg2rad(v[k])
        data.qpos[:] = x; mujoco.mj_kinematics(model, data)
        row = [data.body(f"tail_{i}").xpos.copy() for i in (5, 8)]; b = data.body("tail_11"); row.append(b.xpos + b.xmat.reshape(3, 3) @ (-.55, 0, 0)); row.append(data.body("trunk").xpos.copy()); spots.append(row)
    return np.array(spots)
def show(label, *args):
    p = ends(tail(*args)); z = p[:, :, 2]; y = p[:, :, 1]; f = np.fft.rfft(z, axis=0); amp = 2 * np.abs(f) / 144; ph = (-np.angle(f) / TURN) % 1
    say = " ".join(f"{n}: z {1000 * np.ptp(z[:, i]):4.0f} (twice a stride +-{1000 * amp[8, i]:3.0f}, highest at {100 * ph[8, i] / 2:3.0f}%) y {1000 * np.ptp(y[:, i]):4.0f};" for i, n in enumerate(("tail_5", "tail_8", "end", "hips")))
    print(f"{label:34} {say}")
T = gait.WALK["tail"]; aside, up, by = zip(*T["swing"]); print("now", T, c["body"]["yaw"]); show("now", aside, up, by, T["level"], T["lift"], T["drift"])

side = [.82] * 4 + [.45] * 3 + [.3] * 4
for level in (.8, 1.3):
    for top in (.36, .4):
        for front, mid, rear in ((.25, .2, .1), (.15, .12, .1), (.2, .1, 0), (.1, .1, .1)):
            show(f"level {level} top {top} up {front, mid, rear}", side, [front] * 4 + [mid] * 3 + [rear] * 4, by, level, (top, .5), (.1, .03))
