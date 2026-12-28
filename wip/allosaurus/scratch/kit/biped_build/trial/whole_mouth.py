"""whole_mouth.py OUT_FOLDER [GRID]: the whole rough Allosaurus with a mouth that opens, in one mesh with jaws.skin.

GRID is the grid of the head in mm (default 4). With 10 the head shares the box of the neck, as in form.py without a mouth.
Prints what the mesh costs, whether it is closed and whether triangles face wrongly, and shows the head shut and open.
"""
import json, os, resource, sys, time
from pathlib import Path
import numpy as np
from scipy.interpolate import PchipInterpolator

HERE, OUT, GRID = Path(__file__).parent, Path(sys.argv[1]), float(sys.argv[2]) if len(sys.argv) > 2 else 4.0
OUT.mkdir(parents=True, exist_ok=True)
sys.argv = ["form.py", str(OUT)]
exec(compile((HERE / "form.py").read_text().split("v, t = mesh.carve(")[0], "form.py", "exec"))  # The whole field f, boxes, size and error.
whole_size, whole_error, whole_boxes = size, error, boxes
from sculptkit import jaws, studio, surface
import pack
source = (HERE / "mouth_trial.py").read_text()
OPEN = 30.0
exec(compile(source[source.index("axes = rotation("):source.index("corners = FRAME(")], "mouth_trial.py", "exec"))  # The mouth, and the body with it open.
if GRID < 10:
    CUT = CHEST + 10 + 40 * 28  # 2086: behind all that the jaw moves.
    whole_boxes = [*boxes[:2], ((CHEST + 10, LOW[1], FEET), (CUT, *HIGH[1:]), 10), ((CUT + GRID, -200, LOW[2] + 80 * 17), (HIGH[0], 200, HIGH[2]), GRID), boxes[3]]
made, shares = jaws.skin(wide, whole_boxes, lambda p, hollow: np.where(hollow > -12, 4.5, whole_size(p)), lambda p, hollow: np.where(hollow > -12, 0.2, whole_error(p)), 1.5,
                         lambda p, moved: np.full(len(p), 3.0), (7.0, 0.4), say)
v, t = made["hide"]
m, mt = made["mouth"]
n = surface.normals(v, t)
wrong = np.einsum("ij,ij->i", np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]), n[t].sum(1)) < 0
head = v[t].mean(1)[:, 0] > 2090
both = np.vstack([t, mt + len(v)])
say(f"grid {GRID:g}: skin {len(t):,} ({head.sum():,} on the head), lining {len(mt):,} triangles, wrongly facing {wrong[head].sum()} on the head and {wrong[~head].sum()} elsewhere, open edges of the skin {len(mesh._open(t))} and of the lining {len(mesh._open(mt))}")
if wrong.any():
    say("   wrongly facing near", v[t[wrong]].mean(1).round()[:12].tolist())


def opened(p, s, a):
    return FRAME(jaws.turned(FRAME.back(p), (0, 0, 0), a * s))


e = np.unique(np.sort(np.concatenate([t[head][:, [0, 1]], t[head][:, [1, 2]], t[head][:, [2, 0]]]), 1), axis=0)
rest = np.linalg.norm(v[e[:, 0]] - v[e[:, 1]], axis=1)
for a in (8, 28, 55):
    o = opened(v, shares["hide"], a)
    r = np.linalg.norm(o[e[:, 0]] - o[e[:, 1]], axis=1) / rest
    say(f"open by {a}: 999 of 1,000 edges up to {np.percentile(r, 99.9):.2f} times as long as shut, longest {r.max():.2f}")
np.savez(OUT / "whole_mouth.npz", hide_v=v, hide_f=t, hide_s=shares["hide"], mouth_v=m, mouth_f=mt, mouth_s=shares["mouth"])
meshes = {}
for i, a in enumerate((0, 28)):
    move = np.array((0, 0, -i * 900.0))
    keep = opened(v, shares["hide"], a)[t].mean(1)[:, 0] > 1500
    meshes[f"hide{i}"] = (opened(v, shares["hide"], a) + move, t[keep], (0.46, 0.42, 0.33))
    meshes[f"mouth{i}"] = (opened(m, shares["mouth"], a) + move, mt, (0.62, 0.32, 0.30))
middle = FRAME((330, 0, -40)) - (0, 0, 450)
studio.clay_page(f"{OUT}/whole_mouth.png", meshes, [((900, 1100), [(tuple(middle), 5200, 90, 0, 90), (tuple(middle), 5200, 40, 5, 90)])], samples=10)
say("done")
