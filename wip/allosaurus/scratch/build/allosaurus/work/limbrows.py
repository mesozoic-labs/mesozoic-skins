import sys
sys.path[:0] = ["/home/user/mesozoic-skins/tools", "/home/user/mesozoic-skins/allosaurus_fragilis/sculpt"]
import numpy as np, check
with np.load(sys.argv[1]) as d: made = {n[:-2]: (d[n], d[f"{n[:-2]}_f"]) for n in d if n.endswith("_v")}
skin = check.Skin(made)
print("want / got: front rear inner outer")
for name, share, want, got in check.limbs(skin): print(f"{name:10s} {share:5.3f}", np.round(want).tolist(), np.round(got).tolist())
# Behind the metatarsus and the foot, square to nothing: how far back the skin reaches at each height.
for z in (20, 40, 60, 80, 100, 120, 140, 160, 180, 200, 230, 260, 300, 350, 400): 
    c = skin.cut(2, z); c = c[(c[:, 1] > 60) & (c[:, 1] < 340) & (c[:, 0] < 420)]
    b = c[c[:, 0].argmin()]
    print("z", z, "rearmost x", round(b[0]), "at y", round(b[1]), " y from", round(c[c[:, 0] < b[0] + 90][:, 1].min()), "to", round(c[c[:, 0] < b[0] + 90][:, 1].max()))
