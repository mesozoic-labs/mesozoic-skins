"""compare.py OLD NEW [NAMES...]: every array of the .npz files, and every other file byte by byte."""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

old, new = Path(sys.argv[1]), Path(sys.argv[2])
only = sys.argv[3:]
bad = 0


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


names = sorted(p.relative_to(old).as_posix() for p in old.rglob("*") if p.is_file() and p.suffix != ".log")
more = sorted(p.relative_to(new).as_posix() for p in new.rglob("*") if p.is_file() and p.suffix != ".log")
for name in names:
    if only and not any(name == n or name.startswith(n) for n in only):
        continue
    a, b = old / name, new / name
    if not b.exists():
        print(f"MISSING    {name}"); bad += 1; continue
    if name.endswith(".npz"):
        with np.load(a, allow_pickle=False) as x, np.load(b, allow_pickle=False) as y:
            if set(x.files) != set(y.files):
                print(f"DIFFERENT  {name}: arrays {set(x.files) ^ set(y.files)}"); bad += 1; continue
            off = []
            for key in x.files:
                p, q = x[key], y[key]
                same = p.dtype == q.dtype and p.shape == q.shape and np.array_equal(p, q, equal_nan=p.dtype.kind == "f")
                if not same:
                    off.append(key)
            print(f"{'DIFFERENT ' if off else 'same      '} {name}: {len(x.files)} arrays{', off: ' + ', '.join(off) if off else ''}")
            bad += bool(off)
    elif name.endswith(".blend"):
        print(f"(blend)    {name}: see same_blend.py; bytes {'equal' if digest(a) == digest(b) else 'not equal'}")
    else:
        same = digest(a) == digest(b)
        print(f"{'same      ' if same else 'DIFFERENT '} {name} ({a.stat().st_size} bytes)")
        bad += not same
for name in more:
    if name not in names and not only:
        print(f"only new   {name}")
print("ALL THE SAME" if not bad else f"{bad} DIFFER")
sys.exit(bool(bad))
