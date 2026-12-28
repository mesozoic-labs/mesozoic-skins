"""Allosaurus only: the state probes and reward summary of the digest harness on the tree in PYTHONPATH."""
import sys, time
from environments.shared.harnesses import digest_snapshot as D
from environments.shared.model_id import ModelId
from environments.shared.stage_manifest import load_stage_manifest
from environments.shared.config import build_env
import environments, numpy as np
print(environments.__path__)
M = ModelId("allosaurus_fragilis", "anatomical")
for e in load_stage_manifest(M).stages:
    t = time.time()
    env = build_env(M, e.id)
    try:
        cap = D._capture(env, D._stage_parts(env) + D._state_parts())
        print(e.id, "|", D._summary(cap), "|", D._poses(cap), "| %.1f s" % (time.time() - t))
    except Exception as x:
        print(e.id, "ERR", type(x), x)
    finally:
        env.close()
