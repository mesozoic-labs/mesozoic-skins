"""Zero action on 40 seeds of one stage: how many episodes stay up, the reward, and the push that Recover derives.
Usage: PYTHONPATH=<tree> python statue_panel.py STAGE [N] [key=value ...]   (extra env settings, for sweeps)"""
import sys, time, json
import numpy as np
from environments.shared.config import build_env
from environments.shared.model_id import ModelId
import environments

stage = sys.argv[1]
n = int(sys.argv[2]) if len(sys.argv) > 2 else 40
extra = {k: float(v) for k, v in (a.split("=") for a in sys.argv[3:])}
M = ModelId("allosaurus_fragilis", "anatomical")
t0 = time.time()
env = build_env(M, stage, **extra)
total, up, steps = [], 0, []
tilt = 0.0
for seed in range(3042, 3042 + n):
    env.reset(seed=seed)
    r, k = 0.0, 0
    a = np.zeros(env.action_space.shape, np.float32)
    while True:
        _, reward, term, trunc, info = env.step(a)
        r += reward; k += 1
        tilt = max(tilt, info.get("tilt_angle", 0.0))
        if term or trunc:
            break
    total.append(r); steps.append(k); up += bool(trunc and not term)
total = np.array(total)
push = env.perturbation_manifest()
print(environments.__path__[0], stage, extra)
print(f"  stays up {up}/{n}; reward {total.mean():.2f} +- {total.std():.2f} (min {total.min():.1f}, max {total.max():.1f}); "
      f"shortest episode {min(steps)} steps; largest tilt {tilt:.4f} rad; {time.time()-t0:.1f} s")
if push:
    print("  push", {k: (round(v, 4) if isinstance(v, float) else v) for k, v in push.items() if not isinstance(v, (list, dict))})
env.close()
