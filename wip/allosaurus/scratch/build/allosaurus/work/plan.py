"""plan.py OUT.png VIEW ... [--size 1500x560] [--columns 1]: the colors of the whole hide as a camera sees them, worked out for every pixel without scales."""
import os, sys
sys.path[:0] = ["/home/user/mesozoic-skins/allosaurus_fragilis/sculpt", "/home/user/mesozoic-skins/tools", "."]
import numpy as np
from PIL import Image
import colors, regions
from eyeball import camera, display, linear, seen, toward
from sculptkit import scales, surface
args = sys.argv[1:]
def option(name, default):
    if name in args: i = args.index(name); value = args[i + 1]; del args[i:i + 2]; return value
    return default
size, columns = tuple(int(k) for k in option("--size", "1500x560").split("x")), int(option("--columns", "1"))
VIEWS = {"left": (-1000, 0, 1180, 20500, 90, 3, 85), "right": (-1000, 0, 1180, 20500, -90, 3, 85), "top": (-1000, 0, 1180, 20500, 90, 65, 85), "front": (900, 0, 1250, 9000, 18, 5, 85), "ahead": (300, 0, 1250, 12000, 48, 6, 85),
         "behind": (-1400, 0, 1250, 13000, 140, 8, 85), "leg": (60, 200, 900, 5200, 78, 4, 85), "foot": (150, 210, 180, 2000, 62, 12, 85), "foot_in": (150, 210, 180, 2000, -100, 12, 85), "arm": (1220, 200, 1050, 2000, 75, 4, 85), "hand": (1260, 200, 880, 1100, 70, 5, 85),
         "palm": (1260, 200, 880, 1100, -95, 5, 85), "trunk": (600, 0, 1500, 7000, 88, 4, 85), "hip": (-500, 0, 1500, 7000, 92, 4, 85), "tail": (-3000, 0, 1600, 9000, 92, 6, 85), "tip": (-4400, 0, 1650, 3200, 92, 6, 85), "under": (500, 0, 1200, 7000, 70, -30, 85)}
d = np.load(os.environ.get("FORM", "../form/form.npz")); v, f = d["hide_v"].astype(float), d["hide_f"]
n, kept = surface.normals(v, f), "kept/plan_share.npy"
if not os.path.exists(kept) or max(os.path.getmtime(regions.__file__), os.path.getmtime(os.environ.get("FORM", "../form/form.npz"))) > os.path.getmtime(kept): np.save(kept, regions.shares(regions.Places(v, n)).astype(np.float32))
share = np.load(kept)
TONE = {"claws": (0.10, 0.08, 0.065), "crests": (0.10, 0.08, 0.06), "eyes": (0.5, 0.36, 0.1), "teeth": (0.7, 0.62, 0.45)}
def scattered(p):
    """Random numbers that stay the same within cells as large as a scale."""
    cell = np.floor(p / 4.2).astype(np.int64); k = (cell @ np.array([73856093, 19349663, 83492791])) & 0xFFFFFFFF; out = []
    for s in range(scales.CHANCES): h = (k * (2654435761 + 2 * s) + 1013 * s) & 0xFFFFFFFF; h ^= h >> 15; h = (h * 2246822519) & 0xFFFFFFFF; out.append(((h ^ (h >> 13)) & 0xFFFFFF) / 0xFFFFFF)
    return np.column_stack(out)
shots = []
for name in args[1:]:
    view = VIEWS[name] if name in VIEWS else tuple(float(k) for k in name.split(","))
    light = toward(48, view[4] - 35 * (1 if view[4] >= 0 else -1))
    pic, far = np.ones((size[1], size[0], 3)) * linear(np.array((0.6, 0.62, 0.64))), np.full((size[1], size[0]), 1e8)
    which, depth, bary, _ = seen(v, f, view, size); own = depth < far
    t, b = f[which[own]], bary[own]; w = np.column_stack([1 - b.sum(1), b])[..., None]
    p, m = (v[t] * w).sum(1), (n[t] * w).sum(1); m /= np.linalg.norm(m, axis=1, keepdims=True)
    tone = colors.pattern(regions.Places(p, m), (share[t] * w).sum(1), scattered(p), np.zeros(len(p), int))
    pic[own] = linear(tone) * (1.9 * np.clip(m @ light, 0, 1) + 0.75 * (0.55 + 0.45 * m[:, 2]))[:, None]; far[own] = depth[own]
    for part, c in TONE.items():
        pv, pf = d[f"{part}_v"].astype(float), d[f"{part}_f"]; pn = surface.normals(pv, pf); which, depth, bary, _ = seen(pv, pf, view, size); own = depth < far - 0.5
        if own.any(): m = pn[pf[which[own]][:, 0]]; pic[own] = np.array(c) * (1.9 * np.clip(m @ light, 0, 1) + 0.5)[:, None]; far[own] = depth[own]
    shots.append((255 * display(pic)).astype(np.uint8))
rows = [np.hstack(shots[i:i + columns]) for i in range(0, len(shots), columns)]
Image.fromarray(np.vstack(rows)).save(args[0])
