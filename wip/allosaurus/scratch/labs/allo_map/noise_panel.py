"""White action noise on the Hold stage: how many of N episodes reach the horizon.
Usage: PYTHONPATH=<tree> python noise_panel.py N SIGMA [SIGMA ...]"""
import sys, time
import numpy as np
from environments.shared.config import build_env
from environments.shared.model_id import ModelId
import environments
M = ModelId("allosaurus_fragilis", "anatomical")
n = int(sys.argv[1])
env = build_env(M, "hold")
print(environments.__path__[0])
for sigma in map(float, sys.argv[2:]):
    t0 = time.time(); up, rewards = 0, []
    for seed in range(3042, 3042 + n):
        env.reset(seed=seed); rng = np.random.default_rng(seed); r = 0.0
        while True:
            a = np.clip(rng.normal(0.0, sigma, env.action_space.shape), -1, 1).astype(np.float32)
            _, reward, term, trunc, info = env.step(a); r += reward
            if term or trunc: break
        up += bool(trunc and not term); rewards.append(r)
    print(f"  sigma {sigma:.2f}: reaches the horizon {up}/{n}, reward {np.mean(rewards):.1f} +- {np.std(rewards):.1f}, {time.time()-t0:.1f} s", flush=True)
env.close()
