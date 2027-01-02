"""trial.py OUT.pkl [--part head|body] [--box x0,x1,y0,y1,z0,z1]: the scales of one region of the hide (without a box: head and neck), kept so
that colors and relief can be tried quickly with eyeball.py. FORM=MESH.npz takes another mesh than form/form.npz."""
import argparse, os, pickle, sys, time
sys.path[:0] = ["/home/user/mesozoic-skins/allosaurus_fragilis/sculpt", "/home/user/mesozoic-skins/tools"]
from pathlib import Path
import numpy as np
import skin
W, t0 = Path(__file__).parent, time.time()
say = lambda *w: print(f"{time.time() - t0:6.1f} s ", *w, flush=True)
if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("out"); a.add_argument("--part", default="head"); a.add_argument("--box", default="1480,3000,-500,500,1500,2500"); a = a.parse_args()
    mesh = Path(os.environ.get("FORM", W.parent / "form/form.npz")); form, kept = dict(np.load(mesh)), W / f"kept/facts_{mesh.stem}.npz"
    if not kept.exists():
        lines, seen = skin.facts(form, say)
        np.savez(kept, seen=seen, lines=np.vstack(lines), ends=np.cumsum([len(l) for l in lines])[:-1])
    d = np.load(kept); seen, lines = d["seen"], np.split(d["lines"], d["ends"])
    v, f = form["hide_v"], form["hide_f"]; middle, box = v[f].mean(1), np.array([float(k) for k in a.box.split(",")]).reshape(3, 2)
    keep = ((middle > box[:, 0]) & (middle < box[:, 1])).all(1)
    used, corner = np.unique(f[keep], return_inverse=True)
    some = {"hide_v": v[used], "hide_f": corner.reshape(-1, 3), "hide_jaw": form["hide_jaw"][used]}
    low, high = v[used].min(0) - 60, v[used].max(0) + 60
    lines = [line for line in lines if ((line > low) & (line < high)).all(1).any()]
    made = skin.prepare(some, lines, seen[used], a.part, say)
    with open(a.out, "wb") as out: pickle.dump(made, out)
    say("kept")
