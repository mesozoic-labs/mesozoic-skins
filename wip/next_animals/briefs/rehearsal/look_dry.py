"""How the straight arm comes back in the dry trial. usage: look_dry.py"""
import sys
sys.argv = ["x"]
exec(open("try_dry.py").read().split("for label, kw in [")[0])
times = [2.6, 3.0, 3.2, 3.5, 3.9, 4.0, 4.15, 4.4, 4.8, 5.4, 6.0, 9.0]
def curve(label, model, curl=.32, reopen=.15):
    d = mujoco.MjData(model); tip = d.site("arm0_tip"); mujoco.mj_forward(model, d); out = []; it = iter(times); t = next(it)
    def ramp(t, a, b): return min(1, max(0, (t - a) / (b - a)))
    while True:
        q = d.time; c = curl * ramp(q, .5, 1.75) * (1 - ramp(q, 2.6, 3.9)); r = reopen * ramp(q, 3.2, 4) * (1 - ramp(q, 4.15, 4.8))
        d.ctrl[:] = c, r, r; mujoco.mj_step(model, d)
        if d.time >= t - 1e-9:
            j = [model.joint(f"arm0_{i}_yaw").qposadr[0] for i in range(10)]
            out.append((t, 1000 * (tip.xpos[1] - (0.00689 if model.body("arm0_root").pos[1] > .001 else 0)), np.degrees(d.qpos[j])))
            t = next(it, None)
            if t is None: break
    print(f"{label}\n   " + "  ".join(f"{a:.2f}s {b:+.1f}" for a, b, _ in out)); print("   joint angles at the end:", np.round(out[-1][2], 1), " at the hold:", np.round(out[0][2], 1))
base = build(); curve("present", base); curve("present without the reopening pull", base, reopen=0)
short = build(length=.172, pairs=True); curve("0.172", short); curve("0.172 without reopening", short, reopen=0)
st = build(length=.172, pairs=True, stiff=True); curve("0.172, stiffness 1/L", st); curve("0.172, stiffness 1/L, pulls x 1.174", st, .32 * 1.174, .15 * 1.174); curve("0.172, stiffness 1/L, reopen 0.17", st, .32, .17)
curve("0.172, pulls x .85", short, .32*.85, .15*.85); curve("0.172, reopen .17", short, .32, .17); curve("0.172, reopen .18", short, .32, .18)
curve("0.172, reopen .2", short, .32, .2)
