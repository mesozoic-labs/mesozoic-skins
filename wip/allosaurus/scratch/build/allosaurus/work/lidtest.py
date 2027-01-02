"""Which part makes the spike on the upper lid: the same place without one part after another."""
import copy, sys
from quick import *
import clay, face
from adult import SPEC
from sculptkit import surface, studio
from PIL import Image
c = np.array((2380., 92, 2180.)); views = [((2380, 92, 2180), 330, 78, 8, 92)]
keep = copy.deepcopy(SPEC["eye"]["folds"]); brow = copy.deepcopy(SPEC["brow"]["rows"]); strap = copy.deepcopy(SPEC["head_forms"]["fold_of_the_brow"])
def shot(name):
    f = animal.hide(0.5); v, t = surface.carve(f, tuple(c - 46), tuple(c + 46), 1.0)
    studio.clay_page(f"pics/{name}.png", {"hide": (v, t, clay.COLORS["hide"])}, [((640, 520), views)], 8); return Image.open(f"pics/{name}.png").convert("RGB")
pics = [shot("t0")]
SPEC["eye"]["folds"] = keep[1:]; pics.append(shot("t1")); SPEC["eye"]["folds"] = keep
SPEC["brow"]["rows"] = brow[:1]; pics.append(shot("t2")); SPEC["brow"]["rows"] = brow
page = Image.new("RGB", (640 * len(pics), 520))
for i, im in enumerate(pics): page.paste(im, (640 * i, 0))
page.save("pics/lid.png"); say("done")
