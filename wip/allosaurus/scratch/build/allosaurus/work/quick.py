"""Shared by my trial scripts: paths, and the stored grids kept on disk as long as what they are made of is the same."""
import hashlib, json, sys, time
from functools import cache
from pathlib import Path
A = Path("/home/user/mesozoic-skins/allosaurus_fragilis/sculpt")
sys.path[:0] = ["/home/user/mesozoic-skins/tools", str(A), str(Path(__file__).parent)]
import numpy as np
import animal, body
START = time.time()
KEPT = Path(__file__).parent / "kept"
KEPT.mkdir(exist_ok=True)
def say(line): print(f"{time.time() - START:5.1f} s  {line}", flush=True)
_grids, _flesh = body.grids.__wrapped__, animal.flesh.__wrapped__
def stored(kind, key, make):
    file = KEPT / f"{kind}_{hashlib.md5(key).hexdigest()[:12]}.npz"
    if not file.exists():
        made = make()
        old = sorted(KEPT.glob(f"{kind}_*.npz"), key=lambda p: p.stat().st_mtime)
        for one in old[:-2]: one.unlink()
        np.savez(file, **{f"{n}_{k}": a for n, one in made.items() for k, a in zip(("grid", "low", "step"), one)})
        say(f"{kind} worked out")
    d = np.load(file)
    return {n: (d[f"{n}_grid"], d[f"{n}_low"], float(d[f"{n}_step"])) for n in sorted({k.rsplit("_", 1)[0] for k in d.files})}
def grids(): return stored("core", body.cuts().tobytes() + (A / "body.py").read_bytes(), _grids)
def flesh():
    from adult import SPEC
    parts = [SPEC[k] for k in ("limbs", "bends", "muscles", "muscle_edges", "cords", "furrows", "bony", "joints")]
    key = json.dumps(parts).encode() + body.cuts().tobytes() + b"".join((A / f"{n}.py").read_bytes() for n in ("legs", "muscles", "body")) + str((animal.FLESH, animal.FLESH_TO)).encode()
    return stored("flesh", key, lambda: {"flesh": _flesh()})["flesh"]
body.grids, animal.flesh = cache(grids), cache(flesh)
