"""skin_trial.py FORM.npz OUT_FOLDER: all scales of the rough Allosaurus at the sizes of the evidence, to see what they cost.

First the 51 regions of the skin map go through patches.mixed as they are. Then each vertex takes the numbers of a region
by a rough rule of where it lies. Saves nothing but a picture of the flank and one of a foot, each pixel 0.25 mm.
"""
import json, os, resource, sys, time
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
from pathlib import Path
import numpy as np
from PIL import Image
S = Path("/tmp/claude-0/s/175075497205/scratchpad")
sys.path[:0] = [os.environ.get("KIT", str(S / "kit/biped/tools"))]
from sculptkit import layout, patches, scales, surface
import large_quick
if not os.environ.get("SLOW"):  # The kit's own way takes about 20 minutes for the large scales.
    scales.large = large_quick.large

OUT, t0 = Path(sys.argv[2]), time.time()
OUT.mkdir(parents=True, exist_ok=True)
say = lambda *line: print(f"{time.time() - t0:5.0f} s, {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024:5.0f} MB: ", *line, flush=True)
from pack import SKIN as MAP
rows = [r["for_adult_json"] for r in MAP]
lengths, others = ("size", "plate", "dome", "groove", "large", "apart"), {"domes": 0.0, "dense": 0.0, "long": 1.0}
own = [i for i, r in enumerate(rows) if "size" in r]  # The crest is horn and has none.
say("regions without a size:", [MAP[i]["region"] for i in range(len(rows)) if i not in own])
d = np.load(sys.argv[1])
v, t = d["hide_v"].astype(float), d["hide_f"]
n = surface.normals(v, t)
x, y, z = v.T
number = {r["region"]: k for k, r in enumerate(MAP[i] for i in own)}
up = n[:, 2]
part = np.full(len(v), number["side of the chest"])
def put(name, where):
    part[where] = number[name]
put("lower flank", (z < 1300) & (x > 200))
put("belly", (z < 1300) & (up < -0.6))
put("upper flank", z > 1600)
put("hip and rump", (x < 250) & (x > -400) & (z > 1300))
put("side of the tail base", (x < -400) & (x > -1700))
put("side of the tail, middle", (x < -1700) & (x > -3300))
put("side of the tail, end", x < -3300)
put("under side of the tail", (x < -900) & (up < -0.85))
put("ridge of the back", (np.abs(y) < 40) & (up > 0.5) & (x > -300))
put("ridge of the tail", (np.abs(y) < 30) & (up > 0.5) & (x < -300))
put("side of the neck", (x > 1500) & (z > 1500))
put("nape", (x > 1500) & (up > 0.7))
put("cheek and temple", x > 2200)
put("side of the snout", x > 2500)
put("side of the lower jaw", (x > 2300) & (z < 1970))
put("outer side of the thigh", (z < 1300) & (z > 1000) & (x < 500) & (x > -400) & (np.abs(y) > 60))
put("front and outside of the shin", (z < 1000) & (z > 470) & (x < 700))
put("front of the metatarsus", (z < 420) & (z > 130) & (x < 700) & (n[:, 0] > 0.3))
put("inner and rear face of the metatarsus", (z < 420) & (z > 130) & (x < 700) & (n[:, 0] <= 0.3))
put("sides of the toes", (z < 130))
put("top of the toes", (z < 130) & (up > 0.5))
put("soles", (z < 60) & (up < -0.3))
put("forearm", (x > 1000) & (z < 1290) & (np.abs(y) > 190))
share = np.zeros((len(v), len(own)), np.float32)
share[np.arange(len(v)), part] = 1
skin = patches.mixed(share, [rows[i] for i in own], lengths, others)
skin.way, skin.rows = np.tile((1.0, 0, 0), (len(v), 1)), None
size = np.minimum(skin.size, 16)
corner = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]])
area = np.linalg.norm(corner, axis=1) / 2e6
say(f"{area.sum():.1f} square meters, by the rule of the evidence {(area / (1.085e-6 * size[t].mean(1) ** 2)).sum():,.0f} scales, longest edge {np.linalg.norm(v[t[:, 0]] - v[t[:, 1]], axis=1).max():.0f} mm")
ground = scales.Ground(v, t)
none = layout.Placed(np.zeros((0, 3)), np.zeros((0, 3)), np.zeros(0, int), np.zeros(0), np.zeros(0, int), np.zeros((0, scales.CHANCES)), np.zeros(0))
rng = np.random.default_rng(3)
skin.dense = np.where(skin.large > skin.size, skin.dense, 0)
mosaic = layout.lay(ground, skin, [], none, 6.0, rng, 11)  # 6 mm is the usual width of a large scale of this animal.
say(f"{len(mosaic.kind):,} scales, kinds {np.bincount(mosaic.kind).tolist()}")
relief = scales.Relief(mosaic, skin)


def picture(name, places, shape, pixel):
    p, normal, _, close = ground.foot(places)
    q = scales.bent(p, skin.size[close])
    which, edge, _, inward = mosaic(q, normal)
    high, away = relief(which, edge, inward, np.maximum(relief.groove[which], 0.4 * pixel))
    high = high.reshape(shape)
    gy, gx = np.gradient(high, pixel)
    light = np.clip(1 + 0.9 * gx + 0.9 * gy, 0.35, 1.6)[..., None]
    color = np.array((0.42, 0.36, 0.26)) * (0.85 + 0.3 * mosaic.chance[which][:, :1]) * (0.45 + 0.55 * np.clip(away / 0.4, 0, 1))[:, None]
    Image.fromarray((255 * np.clip(color.reshape(*shape, 3) * light, 0, 1) ** (1 / 2.2)).astype(np.uint8)).save(OUT / f"{name}.png")
    say(f"picture of the {name}")


def grid(x0, x1, z0, z1, out, pixel=0.25):
    a, b = np.meshgrid(np.arange(x0, x1, pixel), np.arange(z1, z0, -pixel))
    return np.column_stack([a.ravel(), 0 * a.ravel() + out, b.ravel()]), a.shape, pixel


picture("flank", *grid(700, 900, 1420, 1560, 420))
picture("tail", *grid(-2100, -1900, 1500, 1640, 300))
picture("foot", *grid(20, 260, 20, 200, 400))
