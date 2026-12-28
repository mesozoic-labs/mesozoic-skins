"""same.py OLD NEW [NAME...]: my own comparison of two build folders. Arrays with numpy.array_equal, all else byte by byte.
Pictures that differ: in how many pixels and by how much. A motion that got its closing frame: are all the others equal?"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

Image.MAX_IMAGE_PIXELS = None
old, new, only = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3:]
names = {p.relative_to(d).as_posix() for d in (old, new) for p in d.rglob("*") if p.is_file() and p.suffix not in (".log", ".blend")}
bad, seen = 0, 0
for name in sorted(names):
    if only and name not in only:
        continue
    seen += 1
    a, b = old / name, new / name
    if not (a.exists() and b.exists()):
        print("ONLY IN ONE", name, a.exists(), b.exists()); bad += 1; continue
    if name.endswith(".npz"):
        x, y = np.load(a), np.load(b)
        off = [k for k in sorted(set(x.files) | set(y.files)) if k not in x.files or k not in y.files or x[k].dtype != y[k].dtype
               or not (np.array_equal(x[k], y[k]) or (x[k].dtype.kind == "f" and np.array_equal(x[k], y[k], equal_nan=True)))]
        note = ""
        for k in off:
            if k in x.files and k in y.files and x[k].shape[1:] == y[k].shape[1:]:
                n = min(len(x[k]), len(y[k]))
                note += f"; {k} {x[k].shape} {y[k].shape}, the first {n} rows equal: {np.array_equal(x[k][:n], y[k][:n])}"
            else:
                note += f"; {k}"
        print("DIFFERENT" if off else "same     ", name, len(x.files), "arrays", sum(x[k].size for k in x.files), "numbers", note)
        bad += bool(off)
    else:
        same = a.read_bytes() == b.read_bytes()
        note = ""
        if not same and name.endswith((".jpg", ".png")):
            p, q = (np.asarray(Image.open(f)).astype(int) for f in (a, b))
            d = np.abs(p - q).reshape(len(p), p.shape[1], -1).max(-1)
            note = f"{(d > 0).sum()} of {d.size} pixels, by at most {d.max()}, more than 8 in {(d > 8).sum()}"
        print("same     " if same else "DIFFERENT", name, a.stat().st_size, note)
        bad += not same
print(f"{seen} files, " + ("ALL THE SAME" if not bad else f"{bad} DIFFER"))
sys.exit(bool(bad) or not seen)
