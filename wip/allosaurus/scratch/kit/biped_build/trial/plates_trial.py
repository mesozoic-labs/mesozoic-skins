"""plates_trial.py FORM.npz OUT.png: plates in one row on each toe and bands under the neck, as chosen scales of layout.py.

Above the left foot from above and the neck from below, first with every region of the skin map laid at random as its
numbers stand, then in rows. Only these two pieces of the skin are laid, so it takes a few seconds. Lengths in mm.
"""
import json, os, sys, time
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
from pathlib import Path
from types import SimpleNamespace
import numpy as np
from PIL import Image
S = Path("/tmp/claude-0/s/175075497205/scratchpad")
sys.path[:0] = [os.environ.get("KIT", str(S / "kit/biped/tools"))]
from sculptkit import atlas, layout, scales, surface

E = S / "evidence/allosaurus"
import pack
MAP = {r["number"]: r["for_adult_json"] for r in pack.SKIN}
mm = lambda x: 1000 * np.array(x, float)
unit = lambda a: a / np.linalg.norm(a, axis=-1, keepdims=True)
d = np.load(sys.argv[1])
V, F = d["hide_v"].astype(float), d["hide_f"]


def piece(chosen):
    """The part of the skin whose triangles lie wholly in chosen vertices."""
    f = F[chosen[F].all(1)]
    used = np.unique(f)
    new = np.full(len(V), -1)
    new[used] = np.arange(len(used))
    return V[used], new[f]


def row(ground, line, long, wide, rng, gap=0.4, uneven=0.12):
    """Plates one behind the other on the skin beside a line. long and wide are how far each reaches along the line and
    across it. Returns a layout.Placed whose `longer` counts along the way of the skin, which has to follow the line."""
    way = np.linalg.norm(np.diff(line, axis=0), axis=1).sum()
    count = int(way / (long + gap))
    along = long * (1 + uneven * rng.uniform(-1, 1, count))
    at = layout.in_row(line, along, np.full(count - 1, gap))
    place, normal, _, near = ground.foot(at)
    across = np.interp(np.linspace(0, 1, count), np.linspace(0, 1, len(wide)), wide)
    return layout.Placed(place, normal, near, np.sqrt(along * across / scales.ROUND), np.full(count, 2), rng.random((count, scales.CHANCES)), along / across)


def together(rows):
    return layout.Placed(*(np.concatenate(some) for some in zip(*rows)))


NONE = layout.Placed(np.zeros((0, 3)), np.zeros((0, 3)), np.zeros(0, int), np.zeros(0), np.zeros(0, int), np.zeros((0, scales.CHANCES)), np.zeros(0))


def skin_of(number, way):
    """The numbers of a region for each vertex. number: the region at each vertex."""
    rows = {k: np.array([MAP[i].get(k, MAP[i]["size"] if k in ("large", "apart") else usual) for i in number]) for k, usual in
            (("size", 0), ("plate", 0.5), ("dome", 0.5), ("groove", 0.5), ("large", 0), ("apart", 0), ("domes", 0.0), ("dense", 0.0), ("long", 1.0))}
    return SimpleNamespace(**rows, way=way, rows=None)


def seen(v, t, low, high, flip, pixel=0.25):
    """The skin at each pixel, seen straight from above, or from below with flip: places, directions and which count."""
    side = max(high - low)
    size = int(side / pixel)
    f = t[(surface.normals(v, t)[t][:, :, 2] * (-1 if flip else 1) > 0.02).all(1)]
    # Far triangles first, so that near ones cover them: one after the other, with one thread.
    f = f[np.argsort(v[f][:, :, 2].mean(1) * (-1 if flip else 1))]
    uv = (v[f][:, :, :2] - low) / side
    face, bary = np.full((size, size), -1, np.int64), np.zeros((size, size, 2))
    atlas.rasterize(uv, size, face, bary)
    good = face >= 0
    b = bary[good]
    corner = v[f[face[good]]]
    p = corner[:, 0] * (1 - b.sum(1))[:, None] + corner[:, 1] * b[:, :1] + corner[:, 2] * b[:, 1:]
    return p, good


def picture(ground, skin, chosen, view, seed=11):
    mosaic = layout.lay(ground, skin, [], chosen, 6.0, np.random.default_rng(3), seed, say=lambda line: None)
    relief = scales.Relief(mosaic, skin)
    p, good = view
    _, normal, _, close = ground.foot(p)
    which, edge, _, inward = mosaic(scales.bent(p, skin.size[close]), normal)
    high, away = relief(which, edge, inward, np.maximum(relief.groove[which], 0.1))
    sheet = np.zeros(good.shape)
    sheet[good] = high
    gy, gx = np.gradient(sheet, 0.25)
    light = np.clip(1 + 0.8 * gx + 0.8 * gy, 0.35, 1.6)[good]
    tone = np.array((0.42, 0.36, 0.26)) * (0.85 + 0.3 * mosaic.chance[which][:, :1]) * ((0.45 + 0.55 * np.clip(away / 0.4, 0, 1)) * light * (0.55 + 0.45 * np.abs(normal[:, 2])))[:, None]
    out = np.ones((*good.shape, 3))
    out[good] = np.clip(tone, 0, 1) ** (1 / 2.2)
    big = mosaic.kind > 1  # 1 are the large ones that lie at random.
    return out, mosaic, big


rng, start = np.random.default_rng(5), time.time()
pages = []
# The left foot. The way of the skin runs along the toe that is nearest.
v, t = piece((V[:, 1] > 40) & (V[:, 2] < 150) & (V[:, 0] < 460) & (V[:, 0] > -120))
ground = scales.Ground(v, t)
toes = {k: [(mm(r["centre"]), 1000 * r["half_width"], 1000 * r["above"]) for r in pack.TOES[k]][:-1] for k in ("II", "III", "IV")}
lines = {k: np.array([c + (0, 0, a) for c, _, a in rows]) for k, rows in toes.items()}
beside = np.array([surface.from_segments(v, line[:-1], line[1:])[0].min(1) for line in lines.values()])
ways = np.array([unit((line[-1] - line[0]) * (1, 1, 0)) for line in lines.values()])
way = ways[beside.argmin(0)]
up = surface.normals(v, t)[:, 2]
number = np.where(up > 0.55, 43, np.where((v[:, 2] < 40) & (up < -0.3), 45, 44))
low, high = np.array((30.0, 50.0)), np.array((370.0, 390.0))
view = seen(v, t, low, high, False)
pages.append(picture(ground, skin_of(number, way), NONE, view)[0])
plates = []
for k, wide in (("II", (24, 34, 30, 24)), ("III", (34, 45, 40, 30)), ("IV", (24, 34, 30, 24))):
    line = np.vstack([a + (b - a) * s for a, b in zip(lines[k][:-1], lines[k][1:]) for s in np.linspace(0, 1, 9)[:-1]] + [lines[k][-1]])
    line = ground.foot(line)[0]
    plates.append(row(ground, line, 12.0, wide, rng))
plates = together(plates)
number = np.where((v[:, 2] < 40) & (up < -0.3), 45, 44)
after, mosaic, big = picture(ground, skin_of(number, way), plates, view)
pages.append(after)
# How large the plates came out: the pixels of each, seen from above.
p, good = view
which = mosaic(p, ground.foot(p)[1])[0]
many = np.bincount(which, minlength=len(mosaic.kind))
rows_ = np.flatnonzero(big)
a = ways[1]
for name, some in (("III", rows_[(mosaic.way[rows_] @ a) > 0.999]),):
    reach = []
    for i in some:
        q = p[which == i]
        if len(q) > 50:
            along, across = q @ np.array(a), q @ np.array((-a[1], a[0], 0))
            reach.append((np.ptp(along), np.ptp(across)))
    print(f"toe {name}: {len(some)} plates, along the toe {np.mean([r[0] for r in reach]):.1f} mm, across {np.mean([r[1] for r in reach]):.1f} (wanted 12 and 30 to 45)")
print(f"{len(plates.place)} plates on three toes, {len(mosaic.kind):,} scales on the foot, {time.time() - start:.0f} s", flush=True)

# The neck from below. The way of the skin runs along the neck.
slices = pack.NECK[::-1]
middle = np.array([mm(s["centre"]) for s in slices])
v, t = piece((V[:, 0] > middle[2, 0] - 40) & (V[:, 0] < middle[2, 0] + 300) & (V[:, 2] > middle[:, 2].min() - 260))
ground = scales.Ground(v, t)
going = unit(np.gradient(middle, axis=0))
down = unit(np.cross(np.cross(going, (0, 0, -1.0)), going))
under = ground.foot(np.array([m + g * 1000 * s["below"] for m, g, s in zip(middle, down, slices)]))[0]
way = going[((v[:, None] - middle[None]) ** 2).sum(2).argmin(1)]
n = surface.normals(v, t)
number = np.where((n * down[((v[:, None] - middle[None]) ** 2).sum(2).argmin(1)]).sum(1) > 0.8, 18, 17)
low, high = np.array((middle[2, 0], -130.0)), np.array((middle[2, 0] + 260, 130.0))
view = seen(v, t, low, high, True)
side_way = unit(np.cross(way, n))
pages.append(picture(ground, skin_of(number, np.where((number == 18)[:, None], side_way, way)), NONE, view)[0])
fine = np.vstack([a + (b - a) * s for a, b in zip(under[:-1], under[1:]) for s in np.linspace(0, 1, 60)[:-1]])
fine = fine[(fine[:, 0] > v[:, 0].min() + 10) & (fine[:, 0] < v[:, 0].max() - 10)]
bands = row(ground, ground.foot(fine)[0], 4.5, (90, 90), rng, gap=0.2)
skin = skin_of(np.full(len(v), 17), way)  # The size of the scales beside the bands, also where the bands lie.
ends = fine[np.linspace(0, len(fine) - 1, 12).astype(int)]
skin.dense[surface.from_segments(v, ends[:-1], ends[1:])[0].min(1) < 45 + 15] = 0  # No large ones at random near them.
after, mosaic, big = picture(ground, skin, bands, view)
pages.append(after)
p, good = view
which = mosaic(p, ground.foot(p)[1])[0]
wide = [np.ptp(p[which == i][:, 1]) for i in np.flatnonzero(big) if (which == i).sum() > 200]
print(f"bands: {len(wide)} in the picture, across {np.mean(wide):.0f} mm, from {np.min(wide):.0f} to {np.max(wide):.0f} (wanted 90)")
print(f"{len(bands.place)} bands under the neck, {time.time() - start:.0f} s")
size = 900
sheets = [np.array(Image.fromarray((255 * p).astype(np.uint8)[::1]).resize((size, size), Image.LANCZOS)) for p in pages]
gap = np.full((size, 10, 3), 255, np.uint8)
top, bottom = np.hstack([sheets[0], gap, sheets[1]]), np.hstack([sheets[2], gap, sheets[3]])
Image.fromarray(np.vstack([top, np.full((10, top.shape[1], 3), 255, np.uint8), bottom])).save(sys.argv[2])
