"""claylook.py OUT.png MESH.npz [MESH2.npz] -- VIEW ... [--size 700x520]: quick clay pictures of finished meshes by my own rasterizer, one row per mesh."""
import sys
sys.path[:0] = ["/home/user/mesozoic-skins/allosaurus_fragilis/sculpt", "/home/user/mesozoic-skins/tools", "."]
import numpy as np
from PIL import Image
from eyeball import VIEWS, camera, display, linear, seen, toward
from sculptkit import surface
size = (700, 520)
args = sys.argv[1:]
if "--size" in args: i = args.index("--size"); size = tuple(int(k) for k in args[i + 1].split("x")); del args[i:i + 2]
cut = args.index("--"); out, files, names = args[0], args[1:cut], args[cut + 1:]
MORE = {"crest_front": (2470, 95, 2235, 420, 20, 14, 85), "crest_behind": (2420, 95, 2235, 420, 160, 22, 85), "crest_side": (2450, 95, 2225, 520, 88, 10, 85), "crest_above": (2440, 90, 2230, 600, 60, 55, 85),
        "under_eye": (2420, 90, 2080, 900, 70, 2, 85), "right_crest": (2450, -95, 2225, 520, -70, 20, 85), "rim": (2640, 60, 2200, 700, 50, 12, 85), "crest_rear": (2400, 95, 2230, 330, 120, 12, 85)}
TONE = {"hide": (0.66, 0.63, 0.58), "crests": (0.62, 0.48, 0.34), "eyes": (0.25, 0.22, 0.2), "mouth": (0.3, 0.2, 0.2)}
rows = []
for file in files:
    d = np.load(file); parts = []
    for name in TONE:
        v, f = d[f"{name}_v"].astype(float), d[f"{name}_f"]
        if name == "hide" and len(f) > 2e5: keep = v[f].mean(1)[:, 0] > 1480; f = f[keep]
        parts.append((name, v, f, surface.normals(v, f)))
    row = []
    for name in names:
        view = MORE[name] if name in MORE else VIEWS[name] if name in VIEWS else tuple(float(k) for k in name.split(","))
        light, eye = toward(42, view[4] - 48), camera(view, size)[0]
        pic, far = np.ones((size[1], size[0], 3)) * linear(np.array((0.6, 0.62, 0.64))), np.full((size[1], size[0]), 1e8)
        for part, v, f, n in parts:
            which, depth, bary, _ = seen(v, f, view, size)
            own = depth < far
            if not own.any(): continue
            t, b = f[which[own]], bary[own]
            m = (n[t] * np.column_stack([1 - b.sum(1), b])[..., None]).sum(1); m /= np.linalg.norm(m, axis=1, keepdims=True)
            pic[own] = linear(np.array(TONE[part])) * (1.5 * np.clip(m @ light, 0, 1) + 0.55 * (0.5 + 0.5 * m[:, 2]) + 0.05)[:, None]
            far[own] = depth[own]
        row.append((255 * display(pic)).astype(np.uint8))
    rows.append(np.hstack(row))
Image.fromarray(np.vstack(rows)).save(out)
