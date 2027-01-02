"""bake_trial.py PKL OUT SIZE [names]: the images of the trial part and of crests, eyes, teeth and mouth, as the step skin writes them."""
import os, pickle, sys, time
sys.path[:0] = ["/home/user/mesozoic-skins/allosaurus_fragilis/sculpt", "/home/user/mesozoic-skins/tools"]
from pathlib import Path
import numpy as np
import skin
from sculptkit import atlas
t0 = time.time()
say = lambda *w: print(f"{time.time() - t0:6.1f} s ", *w, flush=True)
W = Path(__file__).parent
out, size, names = Path(sys.argv[2]), int(sys.argv[3]), sys.argv[4:] or ["head", "crests", "teeth", "mouth", "eyes"]
form = dict(np.load(os.environ.get("FORM", W.parent / "form/form.npz")))
file = out / "skin.npz"
out.mkdir(parents=True, exist_ok=True)
kept = dict(np.load(file)) if file.exists() else {}
if "head" in names:
    made = pickle.load(open(sys.argv[1], "rb"))
    uv, images = skin.paint_hide(made, "head", size, say)
    kept |= {"head_v": made.v, "head_f": made.f, "head_n": made.n, "head_uv": uv, "head_used": made.used, "head_jaw": made.jaw, "head_depth": atlas.save_small(out / "textures", "head", images, skin.STEP)}
    say("head painted")
    del made, images
others = [n for n in names if n != "head"]
if others: kept |= skin.paint(form, out, 1.0, others, say)
np.savez(file, **kept)
