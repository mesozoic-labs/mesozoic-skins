"""skullskin.py FORM: the places of the skull with the least skin over them."""
import sys
sys.path[:0] = ["/home/user/mesozoic-skins/tools", "/home/user/mesozoic-skins/allosaurus_fragilis/sculpt"]
import numpy as np, check
from adult import head_frame
from sculptkit import mesh
d = np.load(sys.argv[1]); made = {n: (d[f"{n}_v"], d[f"{n}_f"]) for n in ("hide", "mouth", "crests")}
skin = check.Skin(made)
rows = np.array(check.EVIDENCE["head_bones"]["rows"], float); rows = rows[rows[:, 3] > 0]
places = head_frame()(rows[:, :3]); v, f = made["crests"]
depth = np.maximum(skin.depth(places), -mesh.Solid(v.astype(float), f, 1.5)(places))
for i in depth.argsort()[:16]: print(rows[i].tolist(), "got", round(float(depth[i]), 1), "crest", round(float(-mesh.Solid(v.astype(float), f, 1.5)(places[i:i+1])[0]), 1))
