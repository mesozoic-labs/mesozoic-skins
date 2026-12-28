"""Zero action on the Recover stage, judged as the Recover gate judges it: does each push count as recovered?
The judge's posture limits come from the quiet stand of a certified Hold policy, which this animal does not have yet.
So one set of episodes is judged under several limits. Uses the repository's own judge (recovery_evaluation.py).
Usage: PYTHONPATH=<tree> python recover_panel.py [MULTIPLE] [EPISODES]"""
import sys, time
import numpy as np
import environments
from environments.shared.config import build_env
from environments.shared.model_id import ModelId
from environments.shared.recovery_evaluation import (
    judge_recovery_episode, judgeable_pushes, posture_sample, quiet_posture_thresholds, safe_posture)

multiple = float(sys.argv[1]) if len(sys.argv) > 1 else 0.75
n = int(sys.argv[2]) if len(sys.argv) > 2 else 40
M = ModelId("allosaurus_fragilis", "anatomical")
T_RECOVER, DWELL, SETTLE = 100, 50, 200          # configs/recover_defaults.toml; settle as in the brace panel
t0 = time.time()

# 1. The statue's own quiet stand on Hold: height reference and 1.5 x p99.9 limits.
env = build_env(M, "hold")
quiet = []
for seed in range(1042, 1050):
    env.reset(seed=seed)
    for k in range(env.max_episode_steps):
        _, _, term, trunc, _ = env.step(np.zeros(env.action_space.shape, np.float32))
        if k >= SETTLE:
            quiet.append(posture_sample(env))
        if term or trunc:
            break
env.close()
reference, _, own = quiet_posture_thresholds(np.array(quiet))
ratio = reference / 0.2444567                    # against the Compsognathus' calibrated height


def limits(h, t, v):
    return {"height_error_max_m": h, "tilt_max_rad": t, "planar_speed_max_mps": v, "min_foot_force_n": 0.0}


SETS = {
    "own quiet stand": own,
    "2 mm, 0.02 rad, 0.03 m/s": limits(0.002, 0.02, 0.03),
    "Compsognathus: 5 mm, 0.08 rad, 0.08 m/s": limits(0.005, 0.08, 0.08),
    f"Compsognathus scaled: {5 * ratio:.0f} mm, 0.08 rad, {0.08 * ratio ** 0.5:.2f} m/s": limits(0.005 * ratio, 0.08, 0.08 * ratio ** 0.5),
}
# 2. The pushed episodes, sampled once.
env = build_env(M, "recover", perturbation_capture_velocity_multiple=multiple)
wins = dict.fromkeys(SETS, 0)
up = pushes = 0
back = dict.fromkeys(SETS, 0)
for i in range(n):
    env.reset(seed=3042 + i)
    schedule = judgeable_pushes(env, dwell_steps=DWELL)
    samples, total = [], 0.0
    while True:
        _, r, term, trunc, info = env.step(np.zeros(env.action_space.shape, np.float32))
        total += float(r)
        samples.append(posture_sample(env))
        if term or trunc:
            break
    up += bool(trunc and not term)
    pushes += len(schedule)
    for name, lim in SETS.items():
        episode, shoves = judge_recovery_episode(
            controller_id="zero_action", episode=i + 1, panel_seed=3042 + i, schedule=schedule,
            safe_mask=[safe_posture(s, lim, reference) for s in samples], reward=total, terminated=bool(term),
            truncated=bool(trunc), termination_reason=str(info.get("termination_reason") or ""),
            horizon=int(env.max_episode_steps), t_recover_steps=T_RECOVER, dwell_steps=DWELL)
        wins[name] += bool(episode.success)
        back[name] += sum(s.recovered for s in shoves)
force = env.perturbation_manifest()["force_n"]
env.close()
print(environments.__path__[0])
print(f"  multiple {multiple}, {force:.0f} N; settled height {reference:.4f} m; stays up {up}/{n}; {pushes} judged pushes; {time.time() - t0:.0f} s")
print("  own quiet limits: " + ", ".join(f"{k} {v:.5f}" for k, v in own.items() if k != "min_foot_force_n"))
for name in SETS:
    print(f"  recovered episodes {wins[name]:2d}/{n}, single pushes {back[name]:3d}/{pushes}  [{name}]")
