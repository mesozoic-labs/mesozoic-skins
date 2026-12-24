import sys, time, hashlib
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, sys.argv[1])
from examples.keuppia_levante import build
t = time.time(); out = Path(sys.argv[2]); build.write_model(out)
a, b = out.read_bytes(), build.MODEL_PATH.read_bytes()
print("write_model s", round(time.time() - t, 2), "bytes", len(a), len(b), "identical", a == b, "sha256", hashlib.sha256(b).hexdigest())
