import sys
exec(open("try_dry.py").read().split("for label, kw in [")[0])
def ramp(t, a, b): return min(1, max(0, (t - a) / (b - a)))
def with_pull(f):
    def command(time):
        curl = f * 0.32 * ramp(time, .5, 1.75) * (1 - ramp(time, 2.6, 3.9)); r = f * 0.15 * ramp(time, 3.2, 4) * (1 - ramp(time, 4.15, 4.8)); return curl, r, r
    return command
for length in (.170, .1715, .172, .1725, .174, .180):
    f = .202 / length; validate.tension_command = with_pull(f)
    report(f"pairs, {length}, stiffness and pulls x {f:.3f}", build(length=length, pairs=True, stiff=True))
for name in ("tree", "tree_0.172"): pass
sys.path.insert(0, str(ROOT))
from examples.keuppia_levante.swim import load_swimmer
print("present swimmer", mujoco.mj_getTotalmass(load_swimmer()))
