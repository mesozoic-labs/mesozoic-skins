"""eyeball.py PKL OUT.png VIEW ... [--size 1200x800] [--plain relief|color|way|share:NAME]: the painted skin as a camera would see it,
without UV map, images or Blender. VIEW: a name of VIEWS or x,y,z,distance,azimuth,elevation,lens."""
import argparse, os, pickle, sys, time
sys.path[:0] = ["/home/user/mesozoic-skins/allosaurus_fragilis/sculpt", "/home/user/mesozoic-skins/tools"]
from pathlib import Path
from types import SimpleNamespace
import numpy as np
from numba import njit
from PIL import Image

VIEWS = {
    "head": (2560, 0, 2085, 2300, 88, 4, 85), "front": (2600, 0, 2075, 2300, 38, 6, 85), "eye": (2400, 90, 2150, 620, 78, 6, 85), "snout": (2760, 40, 2010, 760, 70, 4, 85),
    "jaw": (2380, 90, 1960, 760, 88, -6, 85), "neck": (1950, 60, 2000, 2300, 88, 4, 70), "top": (2520, 0, 2150, 1700, 60, 48, 85), "right": (2560, 0, 2085, 2300, -88, 4, 85),
    "crest": (2420, 60, 2210, 520, 70, 12, 85), "nape": (2100, 0, 2120, 1500, 120, 40, 85), "whole": (2230, 0, 2000, 4200, 80, 3, 85), "lips": (2640, 70, 1975, 420, 80, 0, 85)}


@njit(cache=True)
def raster(s, f, high, wide, which, depth, bary):
    for t in range(len(f)):
        a, b, c = s[f[t, 0]], s[f[t, 1]], s[f[t, 2]]
        if a[2] <= 1 or b[2] <= 1 or c[2] <= 1: continue
        area = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        if abs(area) < 1e-12: continue
        x0, x1 = max(int(np.ceil(min(a[0], b[0], c[0]))), 0), min(int(max(a[0], b[0], c[0])), wide - 1)
        y0, y1 = max(int(np.ceil(min(a[1], b[1], c[1]))), 0), min(int(max(a[1], b[1], c[1])), high - 1)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                u = ((x - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (y - a[1])) / area
                v = ((b[0] - a[0]) * (y - a[1]) - (x - a[0]) * (b[1] - a[1])) / area
                if u < -1e-7 or v < -1e-7 or u + v > 1 + 1e-7: continue
                w = (1 - u - v) / a[2] + u / b[2] + v / c[2]
                z = 1 / w
                if z < depth[y, x]:
                    depth[y, x], which[y, x] = z, t
                    bary[y, x, 0], bary[y, x, 1] = u / b[2] * z, v / c[2] * z


def toward(e, a):
    e, a = np.deg2rad(e), np.deg2rad(a)
    return np.array([np.cos(a) * np.cos(e), np.sin(a) * np.cos(e), np.sin(e)])


def camera(view, size):
    target, (far, azimuth, rise, lens) = np.array(view[:3], float), view[3:]
    back = toward(rise, azimuth)
    right = np.cross((0, 0, 1), back); right /= np.linalg.norm(right)
    return target + far * back, np.stack([right, -np.cross(back, right), -back]), lens / 36 * size[0]


def seen(v, f, view, size):
    eye, axes, scale = camera(view, size)
    q = (v - eye) @ axes.T
    s = np.column_stack([q[:, 0] / q[:, 2] * scale + size[0] / 2, q[:, 1] / q[:, 2] * scale + size[1] / 2, q[:, 2]])
    which, depth, bary = np.full(size[::-1], -1, np.int64), np.full(size[::-1], 1e9), np.zeros((*size[::-1], 2))
    raster(s, f.astype(np.int64), size[1], size[0], which, depth, bary)
    return which, depth, bary, scale


def linear(c): return np.where(c < 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
def display(c): c = np.clip(c / (1 + 0.18 * c), 0, 1); return np.where(c < 0.0031308, 12.92 * c, 1.055 * c ** (1 / 2.4) - 0.055)


def slope(a, axis):
    d = np.zeros_like(a); cut = [slice(None)] * a.ndim; lo, hi = list(cut), list(cut)
    cut[axis], lo[axis], hi[axis] = slice(1, -1), slice(None, -2), slice(2, None)
    d[tuple(cut)] = (a[tuple(hi)] - a[tuple(lo)]) / 2
    return d


def layer(one, view, size, plain, light_way):
    """Colors in linear light and depths of one mesh."""
    near = (np.linalg.norm(one.v - np.array(view[:3]), axis=1) < 2.2 * view[3])[one.f].any(1)
    f = one.f[near]
    which, depth, bary, scale = seen(one.v, f, view, size)
    good = which >= 0
    out = np.zeros((*good.shape, 3))
    if not good.any(): return out, depth
    t, b = f[which[good]], bary[good]
    share = np.column_stack([1 - b.sum(1), b])
    spot = SimpleNamespace(**{k: ((np.asarray(a)[t] * (share[..., None] if np.ndim(a) == 2 else share)).sum(1)).astype(np.float32) for k, a in one.carry.items()})
    spot.p, spot.n = ((a[t] * share[..., None]).sum(1).astype(np.float32) for a in (one.v, one.n))
    spot.n /= np.linalg.norm(spot.n, axis=1, keepdims=True)
    eye = camera(view, size)[0]
    back = eye - spot.p; back /= np.linalg.norm(back, axis=1, keepdims=True)
    spot.pixel = (depth[good] / scale / np.clip(np.abs((back * spot.n).sum(1)), 0.25, 1) ** 0.5).astype(np.float32)
    here, straight = spot.p, spot.n
    if hasattr(one, "wide"):  # The hide is painted with its mouth open.
        spot.p, spot.n = ((a[t] * share[..., None]).sum(1).astype(np.float32) for a in (one.wide, one.turned))
        spot.n /= np.linalg.norm(spot.n, axis=1, keepdims=True)
    images = one.painter(spot)
    spot.p, spot.n = here, straight
    lit = (one.open[t] * share).sum(1) * images.get("hollow", 1)
    relief, place, normal = np.full(good.shape, np.nan), np.full((*good.shape, 3), np.nan), np.zeros((*good.shape, 3))
    relief[good], place[good], normal[good] = images["relief"], spot.p, spot.n
    rx, ry, px, py = slope(relief, 1), slope(relief, 0), slope(place, 1), slope(place, 0)
    c1, c2 = np.cross(py, normal), np.cross(normal, px)
    det = (px * c1).sum(-1)
    jump = ~np.isfinite(rx + ry + det) | (np.abs(det) < 1e-9)
    grad = (rx[..., None] * c1 + ry[..., None] * c2) / np.where(jump, 1, det)[..., None]
    grad[jump] = 0
    grad *= np.minimum(1, 1.5 / np.maximum(np.linalg.norm(grad, axis=-1), 1e-6))[..., None]
    n = (normal - grad)[good]; n /= np.linalg.norm(n, axis=1, keepdims=True)
    key, sky = np.clip(n @ light_way, 0, 1) * (0.25 + 0.75 * np.clip(1.6 * lit - 0.3, 0, 1)), (0.5 + 0.5 * n[:, 2]) * lit
    half = light_way + back; half /= np.linalg.norm(half, axis=1, keepdims=True)
    rough = images["rough"]; power = 2 / np.clip(rough, 0.1, 1) ** 4 - 2 + 1
    shine = 0.035 * (power + 2) / 8 * np.clip((n * half).sum(1), 0, 1) ** power * key
    color = linear(images["color"])
    if plain == "relief": color = np.full_like(color, 0.3)
    if plain == "color": out[good] = color
    else: out[good] = color * (2.3 * key[:, None] * np.array((1.0, 0.95, 0.87)) + 0.75 * sky[:, None] * np.array((0.86, 0.94, 1.05)) + 0.05) + np.minimum(shine, 0.8)[:, None]
    return out, depth


def shot(made, painter, others, view, size, plain=None, sun=(38, None)):
    light_way = toward(sun[0], view[4] + 42 if sun[1] is None else sun[1])
    made.painter = painter
    out, far = np.ones((size[1], size[0], 3)) * linear(np.array((0.62, 0.64, 0.66))), np.full((size[1], size[0]), 1e8)
    for one in (made, *others):
        color, depth = layer(one, view, size, plain, light_way)
        own = depth < far - (0 if one is made else 0.3)
        out[own], far[own] = color[own], depth[own]
    return Image.fromarray((255 * display(out)).astype(np.uint8))


def load(path):
    """The trial part, and where its scales lie, kept beside it because that takes a minute."""
    import hide, regions
    made, kept = pickle.load(open(path, "rb")), Path(path).with_suffix(".places")
    if not kept.exists() or kept.stat().st_mtime < Path(path).stat().st_mtime or kept.stat().st_mtime < Path(regions.__file__).stat().st_mtime:
        import skin
        pickle.dump(skin.spots(made), open(kept, "wb"))
    made.spots = pickle.load(open(kept, "rb"))
    made.carry = hide.carried(made.places, made.skin, made.share, made.open)
    return made


def painter(made):
    """skin.painter() with the places that load() has kept."""
    import skin
    return skin.painter(made, made.spots)


def more():
    """Crests, claws, eyes, teeth and mouth with their own painters."""
    import colors, face, keratin, lining, talons
    from sculptkit import parts, surface
    d = np.load(os.environ.get("FORM", Path(__file__).parent.parent / "form/form.npz"))
    image = np.asarray(colors.eye_image(1024), np.float32) / 255
    def eye(spot):
        x, y = np.clip((spot.uv[:, 0] * 1024).astype(int), 0, 1023), np.clip(((1 - spot.uv[:, 1]) * 1024).astype(int), 0, 1023)
        return {"color": image[y, x], "relief": np.zeros(len(x)), "rough": np.full(len(x), 0.12)}
    uv = np.tile(parts.eyeball(np.zeros(3), 1.0, np.array((1.0, 0, 0)), 1.0, 0.1, *face.BALL)[2], (2, 1))
    made = []
    for name, paint, carry in (("crests", keratin.Crests(), {}), ("claws", keratin.claw_painter(), keratin.claw_places(d["claws_v"].astype(float), talons.horn()[2])), ("eyes", eye, {"uv": uv}), ("teeth", keratin.Teeth(), keratin.tooth_places()),
                               ("mouth", lining.Lining(), lining.places(d["mouth_v"].astype(float), d["mouth_f"], d["mouth_jaw"]))):
        v, f = d[f"{name}_v"].astype(float), d[f"{name}_f"]
        made.append(SimpleNamespace(v=v, f=f, n=surface.normals(v, f), carry=carry, painter=paint, open=np.full(len(v), 0.03 if name in ("mouth", "teeth") else 0.9)))
    return made


if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("pkl"); a.add_argument("out"); a.add_argument("views", nargs="+"); a.add_argument("--size", default="1100x760"); a.add_argument("--plain"); a.add_argument("--columns", type=int, default=2); a.add_argument("--sun", type=float, default=38)
    a = a.parse_args()
    t0 = time.time(); made = load(a.pkl); paint = painter(made); print(f"{time.time() - t0:.0f} s painter", flush=True)
    size, others, shots = tuple(int(k) for k in a.size.split("x")), more(), []
    for name in a.views:
        view = VIEWS[name] if name in VIEWS else tuple(float(k) for k in name.split(","))
        shots.append(shot(made, paint, others, view, size, a.plain, (a.sun, None))); print(f"{time.time() - t0:.0f} s {name}", flush=True)
    rows = [shots[i:i + a.columns] for i in range(0, len(shots), a.columns)]
    page = Image.new("RGB", (size[0] * max(len(r) for r in rows), size[1] * len(rows)))
    for j, r in enumerate(rows):
        for i, s in enumerate(r): page.paste(s, (i * size[0], j * size[1]))
    page.save(a.out)
