"""How many square meters of hide lie in each part, and how fine a picture of 4096 can be."""
import sys
sys.path[:0] = ["/home/user/mesozoic-skins/allosaurus_fragilis/sculpt", "/home/user/mesozoic-skins/tools"]
import numpy as np
from adult import head_frame, SPEC, joint
d = np.load("../form/form.npz"); v, f = d["hide_v"].astype(float), d["hide_f"]
c = v[f]; area = np.linalg.norm(np.cross(c[:, 1] - c[:, 0], c[:, 2] - c[:, 0]), axis=1) / 2e6
m = c.mean(1); hx = head_frame().back(m)[:, 0]; x, y, z = m.T
print({k: np.round(joint(k)) for k in ("hip", "knee", "ankle", "toes", "shoulder", "elbow", "wrist", "skull")})
parts = {
 "all": x > -1e9, "head x>-60": hx > -60, "head x>-110": hx > -110, "neck -110 to x 1560": (hx <= -110) & (x > 1560), "neck to x 1500": (hx <= -110) & (x > 1500),
 "foot z<430": (z < 430) & (x < 700), "foot z<380": (z < 380) & (x < 700), "sole z<2": z < 2, "shank 380..1000": (z > 380) & (z < 1000) & (x < 600) & (np.abs(y) > 60),
 "hand z<1110 x>1050": (z < 1110) & (x > 1050), "arm z<1300 x>980 y>150": (z < 1330) & (x > 960) & (np.abs(y) > 190)}
for k, own in parts.items(): print(f"{k:28} {area[own].sum():6.2f} m2  {own.sum():,} triangles")
for n in ("hide", "mouth", "teeth", "claws", "crests", "eyes"):
    v, f = d[n + "_v"].astype(float), d[n + "_f"]; c = v[f]
    print(n, len(f), round(np.linalg.norm(np.cross(c[:, 1] - c[:, 0], c[:, 2] - c[:, 0]), axis=1).sum() / 2e6, 3), "m2")
