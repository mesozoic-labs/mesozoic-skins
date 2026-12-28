"""folds_trial.py OUT.png: the folds of the evidence on the rough Allosaurus of form.py with its muscles: four large ones
down each side (folding.flank), three in the bend of the knee, rings at the root of the tail and on the nape, and where
their bottoms lie on the finished skin (layout.bottoms). Places are read from body_coordinates of the evidence."""
import contextlib, io, os, sys, time
from pathlib import Path
import numpy as np
HERE, PICTURE = Path(__file__).parent, str(Path(sys.argv[1]).resolve())
sys.argv = ["form.py", str(HERE / "runs")]
os.environ["MUSCLES"] = "1"
with contextlib.redirect_stdout(io.StringIO()):
    exec(compile((HERE / "form.py").read_text().split("# 5. MESH.")[0], "form.py", "exec"))
from sculptkit import folding, layout, studio, surface

rows = np.array(sorted((s["x"], s["bottom"], s["top"]) for s in pack.STATIONS))
def at(x, h):
    """A place on the side: x in m, and h, the share of the height of the body there."""
    low, high = (np.interp(x, rows[:, 0], rows[:, k]) for k in (1, 2))
    return [1000 * x, 1000 * (low + h * (high - low))]
trunk, tail = lambda t: 1.31 * (1 - t), lambda a: -4.62 * a
def bow(a, b, c):
    """A line from a to c that bends toward b."""
    s = np.linspace(0, 1, 5)[:, None]
    return ((1 - s) ** 2 * np.array(a) + 2 * s * (1 - s) * np.array(b) + s**2 * np.array(c)).tolist()
usual = {"crest": [-1, 0.25], "waver": 4, "sharp": 0.2}
FLANK = [  # width is half that of the hollow, about a third of what the evidence calls the width of the hollow.
    usual | {"line": bow(at(trunk(0.80), 0.62), [370, 1450], [375, 1190]), "width": 11, "depth": 20, "ends": [0.3, 0.35, 0.0]},  # fold_01
    usual | {"line": bow(at(trunk(0.74), 0.55), [410, 1480], at(trunk(0.70), 0.25)), "width": 6, "depth": 8},  # fold_02
    usual | {"line": bow(at(trunk(0.08), 0.62), [1175, 1530], at(trunk(0.14), 0.30)), "width": 7, "depth": 6},  # fold_04
    usual | {"line": bow(at(tail(0.05), 0.70), [-190, 1650], at(tail(0.02), 0.25)), "width": 13, "depth": 16, "crest": [1, 0.25]},  # fold_13
]
KNEE = {1: [[40, 0, 100, 5.5, 9], [0, 8, 110, 6, 11], [-42, -6, 90, 5.5, 8]], -1: [[46, 6, 92, 5.5, 10], [3, -8, 110, 6, 9], [-38, 10, 62, 5, 8]]}  # fold_09
RINGS = [  # fold_14 and fold_06. Their angles count from below.
    {"path": [[-280, 0, 1690], [-700, 0, 1690], [-1150, 0, 1680]], "spacing": [30, 55], "middle": 80, "span": 90, "width": [4, 5.5], "depth": [2, 4], "pieces": [1]},
    {"path": [[1560, 0, 1800], [1700, 0, 1850], [1900, 0, 1990]], "spacing": [60, 110], "middle": 120, "span": 70, "width": [6, 8], "depth": [6, 10], "pieces": [1]},
]
t0, folded = time.time(), folding.Unfolded(f)
for side, seed in ((1, 41), (-1, 57)):
    rng = np.random.default_rng(seed)
    for one in FLANK:
        folding.flank(folded, rng, one, side, inside=20, reach=900)
    folding.bend(folded, rng, AT["knee"], KNEE[side], tilt=8, fan=0.3, side=side, ahead=-1, reach=330)
    for one in RINGS:
        folding.rings(folded, rng, side=side, reach=600, front=(0, 0, -1), sharp=0.35, wave=0.28, **one)
f.floor(0, 6)
print(f"folds in {time.time() - t0:.1f} s")
v, t = mesh.carve(f, [((-1500, -480, 700), (2100, 480, 2300), 12.0)], lambda p: np.full(len(p), 9.0), lambda p: np.full(len(p), 0.3), 2.0)
print(f"{len(t):,} triangles, {time.time() - t0:.0f} s")
lines = layout.folds(f, 0.8, 20)
t0, normal = time.time(), surface.normals(v, t)
low = layout.bottoms(f, lines, v, normal, deepest=45)
where = {"line": np.vstack(lines), "bottom": np.vstack(low)}
print(f"{len(lines)} lines, {len(low)} bottoms in {time.time() - t0:.1f} s")
for name, p in where.items():
    p = p[(p[:, 0] > -1400) & (p[:, 0] < 2000) & (p[:, 2] > 760)]
    off = f(p)
    print(f"   {name}: over the finished skin, mm: median {np.median(off):.1f}, from {off.min():.1f} to {off.max():.1f}, highest near {p[off.argmax()].round().tolist()}, lowest near {p[off.argmin()].round().tolist()}")
studio.clay_page(PICTURE, {"skin": (v, t, (0.42, 0.36, 0.30))}, [((1800, 900), [((350, 0, 1530), 3700, 90, 6, 60)]), ((900, 640), [((330, 200, 1400), 1300, 70, 8, 60), ((250, 200, 1150), 900, 140, 0, 60)])], samples=16)
