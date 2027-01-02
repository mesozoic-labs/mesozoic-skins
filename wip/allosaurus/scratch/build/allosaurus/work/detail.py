"""detail.py FORM.npz: where the measures of check.py that lie outside come from."""
import sys
sys.path[:0] = ["/home/user/mesozoic-skins/tools", "/home/user/mesozoic-skins/allosaurus_fragilis/sculpt"]
import numpy as np
import check
from adult import head_frame
with np.load(sys.argv[1]) as d:
    made = {n[:-2]: (d[n], d[f"{n[:-2]}_f"]) for n in d if n.endswith("_v")}
    shares = {n[:-4]: d[n] for n in d if n.endswith("_jaw")}
skin = check.Skin(made); what = sys.argv[2:] or ["digits", "bones", "eye", "teeth", "cross"]
if "digits" in what:
    for name, i, want, got in check.digits(skin): print(name, i, "wanted", np.round(want, 1), "got", np.round(got, 1), "off", np.round(got - want, 1))
if "bones" in what:
    E = check.EVIDENCE
    names = [r[0] for r in E["bony_points"]["rows"]]
    for name, (least, place, depth) in check.bones(made, skin).items():
        k = np.argsort(depth)[:8]
        places = np.array(E["head_bones"]["rows"], float)[:, :3] if name.startswith("skull") else None
        if name == "bony points": print(name, [(names[i], round(float(depth[i]), 1)) for i in k])
        elif places is not None: print(name, [(places[i].tolist(), round(float(depth[i]), 1), E["head_bones"]["rows"][i][3:]) for i in k])
        else: print(name, round(float(least), 1), np.round(place).tolist(), np.round(np.sort(depth)[:6], 1).tolist())
if "eye" in what: print("eye", check.eye(made))
if "teeth" in what:
    rows, loose, least = check.tooth(made, shares); print("teeth", loose, least)
    for r in rows: print("  ", r[0], np.round(r[1:], 1).tolist())
if "cross" in what:
    from sculptkit import crossing
    e = crossing.itself(skin.v, skin.f); print("crossings", len(e))
    for a, b in np.array(e).reshape(-1, 2): print("   head", np.round(head_frame().back(skin.v[[a, b]]), 1).tolist())
