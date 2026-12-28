"""mouth_trial.py OUT_FOLDER [OPEN]: the mouth of the rough Allosaurus with the kit's jaws.py, all teeth of the table in it.

The mesh is laid on the mouth open by OPEN degrees (default 30) and closed again. Prints how far the edges of the skin are
drawn out at three openings, and shows the head closed, open by 28 degrees and open by 55 degrees.
"""
import json, os, resource, sys, time
from pathlib import Path
import numpy as np
from scipy.interpolate import PchipInterpolator

HERE, OUT, OPEN = Path(__file__).parent, Path(sys.argv[1]), float(sys.argv[2]) if len(sys.argv) > 2 else 30.0
sys.argv = ["form.py", str(OUT)]
exec(compile((HERE / "form.py").read_text().split("# 2. LEGS AND ARMS")[0], "form.py", "exec"))  # Trunk, neck and head as the field f.
from sculptkit import jaws, studio, surface
from teeth_trial import Tooth, tooth
import pack

axes = rotation(pitch=-place["snout_down_deg"])
HINGE = here - ball @ axes  # The zero of the tables of the head: the middle between the joints of the jaw.
FRAME = Frame(HINGE, axes)
FRONT = 638.0  # Where the lips begin. The rough snout ends at 641, the one of the evidence at 656.
T, LIPS = pack.TEETH, np.array(HEAD["lips"]["line_mouth_shut_xz"], float)
x = np.linspace(FRONT, LIPS[-1, 0], 66)
z = np.interp(x, LIPS[::-1, 0], LIPS[::-1, 1])
lip = np.column_stack([x, FRAME.back(f.trace(FRAME(np.column_stack([x, 0 * x, z])), (0, 1, 0), reach=300))[:, 1] - 0.5, z])
say("lips from", lip[0].round(1).tolist(), "to the corner", lip[-1].round(1).tolist())


def along(row, key):
    return PchipInterpolator(*np.array(sorted((r["x"], r[key]) for r in row)).T, extrapolate=True)


up_y, up_z, low_y, low_z = along(T["upper"], "y"), along(T["upper"], "z_bone_edge"), along(T["lower"], "y"), along(T["lower"], "z_bone_edge")
skin_at = lambda s, z: float(FRAME.back(f.trace(FRAME(np.array([[s, 0.0, z]])), (0, 1, 0), reach=300))[0, 1])  # Half the width of the head there.
tongue = np.array(HEAD["tongue"]["sections_x_halfwidth_topz_bottomz"], float)[::-1]
roof, floor = [], []
for s in (628, 616, 600, 570, 530, 490, 450, 410, 370, 330, 300):
    side, z = np.interp(s, x[::-1], lip[::-1, 1]), np.interp(s, x[::-1], lip[::-1, 2])
    y, edge = float(up_y(min(s, 640))), float(up_z(min(s, 640)))
    vault = 45 * np.clip((656 - s) / 120, 0.1, 1)  # The palate is highest on the midline.
    y = min(y, side - 18)
    roof.append([s, [[0, edge + vault], [0.5 * y, edge + 0.8 * vault], [y - 7, edge + 6], [y + 5, edge - 4], [side - 8, z + 3], [side - 3, z]]])
    y, edge = float(low_y(np.clip(s, 379, 621))), float(low_z(np.clip(s, 379, 621))) + max(379 - s, 0) * 0.2
    wide, top = np.interp(s, tongue[:, 0], tongue[:, 1]), np.interp(s, tongue[:, 0], tongue[:, 2])
    lipped = min(side - 1, skin_at(s, edge - 14)) - 11  # The lower lip is about 10 mm thick, also where the tips of the upper teeth lie behind it.
    y = min(y, lipped - 14)
    pocket = [[y + 6, edge + 2], [lipped - 2, edge - 14], [side - 8, z - 5], [side - 3, z]] if y > 12 else []
    inner = [[0, min(top, edge - 6)], [0.6 * min(wide, y - 8), min(top, edge - 6) - 2]] if y > 24 else [[0, edge - 4]]
    floor.append([s, [*inner, [y - 7, edge - 2], *pocket]] if y > 12 else [s, [[0, edge - 4], [max(y, 4), edge]]])
lips_end = [[0, lip[0, 2] - 0.0], [max(lip[0, 1] - 3, 4), lip[0, 2] - 0.0]]
roof.append([FRONT, [[a, b + 0.4] for a, b in lips_end]])
floor.append([FRONT, [[a, b - 0.4] for a, b in lips_end]])
roof += [[250, [[0, 108], [40, 100], [80, 78]]], [215, [[0, 85], [40, 76], [70, 62]]], [180, [[0, 52], [30, 48]]]]
floor += [[250, [[0, 30], [40, 26], [80, 40]]], [215, [[0, 26], [40, 24], [70, 36]]], [180, [[0, 30], [30, 30]]]]
c = {"roof": roof, "floor": floor, "lower_lip_from": FRONT, "rim": [[235, 92], [205, 66], [182, 34], [172, 0]], "corner": 60,
     "cheek": [[262, 64, 60, 60], [215, 50, 75, 70], [150, 34, 80, 75], [80, 18, 70, 70], [0, 5, 60, 60], [-60, -5, 50, 50]], "throat": [-60, 130]}
mouth = jaws.Mouth(c, lip, (0, 0, 0), (-70.0, 0.0), (2.0, 1.0), (370, 180), slit=0.15)
wide = jaws.Opened(f, mouth, FRAME, OPEN, ((-65, -178, -520), (690, 178, 175)), soft=3.0)
corners = FRAME([(a, b, d) for a in (-70, 700) for b in (-176, 176) for d in (-440, 372)])
low, high = corners.min(0), corners.max(0)
low[1], high[1] = -176, 176
made, shares = jaws.skin(wide, [(low, high, 4.0)], lambda p, hollow: np.where(hollow > -12, 4.5, 9.0), lambda p, hollow: np.full(len(p), 0.2), 1.5,
                         lambda p, moved: np.full(len(p), 3.0), (7.0, 0.4), lambda *a: None)
v, t = made["hide"]
m, mt = made["mouth"]
n = surface.normals(v, t)
wrong = int((np.einsum("ij,ij->i", np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]), n[t].sum(1)) < 0).sum())
say(f"skin {len(t):,}, lining {len(mt):,} triangles, wrongly facing {wrong}")


def opened(p, s, a):
    return FRAME(jaws.turned(FRAME.back(p), (0, 0, 0), a * s))


e = np.unique(np.sort(np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]), 1), axis=0)
rest = np.linalg.norm(v[e[:, 0]] - v[e[:, 1]], axis=1)
for a in (8, 28, 55):
    o = opened(v, shares["hide"], a)
    r = np.linalg.norm(o[e[:, 0]] - o[e[:, 1]], axis=1) / rest
    worst = FRAME.back(v[e[r.argmax(), 0]][None])[0]
    say(f"open by {a}: edges {np.percentile(r, 0.1):.2f} to {np.percentile(r, 99.9):.2f} times as long as closed, longest {r.max():.2f} near {worst.round().tolist()} of the head")
TEETH = {"upper": [], "lower": []}
for name, row, up in (("upper", T["upper"], -1.0), ("lower", T["lower"], 1.0)):
    for r in row:
        middle, tip = np.array((r["x"], r["y"], r["z_bone_edge"])), np.array(r["tip_xyz"], float)
        a = np.deg2rad(r.get("outer_face_turned_forward_degrees", 0))
        ahead = np.array((np.cos(a), -np.sin(a), 0))
        full = r["length_out_of_bone_full_grown"] / r["length_out_of_bone_now"]
        end = middle + full * (tip - middle)
        p, q, _ = tooth(Tooth, middle, end, ahead, np.array((0, 0, up)), r["base_length"], r["base_width"], 0.10).mesh(10, 12)
        TEETH[name].append(parts.mirrored(p - (1 - 1 / full) * (end - middle), q))
TEETH = {k: parts.joined(*v) for k, v in TEETH.items()}
sticks = {k: float((f(FRAME(p)) > 0).mean()) for k, (p, _) in TEETH.items()}
say("share of the teeth's vertices outside the closed head:", {k: round(x, 3) for k, x in sticks.items()})
np.savez(OUT / "mouth.npz", hide_v=v, hide_f=t, hide_s=shares["hide"], mouth_v=m, mouth_f=mt, mouth_s=shares["mouth"], **{f"{k}_{i}": x for k, one in TEETH.items() for i, x in zip("vf", one)}, hinge=HINGE, axes=axes)
meshes = {}
for i, a in enumerate((0, 28, 55)):
    move = np.array((0, 0, -i * 900.0))
    meshes[f"hide{i}"] = (opened(v, shares["hide"], a) + move, t, (0.46, 0.42, 0.33))
    meshes[f"mouth{i}"] = (opened(m, shares["mouth"], a) + move, mt, (0.62, 0.32, 0.30))
    for k, (p, q) in TEETH.items():
        meshes[f"{k}{i}"] = (FRAME(jaws.turned(p, (0, 0, 0), a if k == "lower" else 0)) + move, q, (0.80, 0.74, 0.60))
shut = {k: v for k, v in meshes.items() if k.endswith("0")}
studio.clay(f"{OUT}/shut.png", shut, [(tuple(FRAME((430, 0, 60))), 1500, 75, 2, 85)], size=(1700, 900), samples=16)
middle = FRAME((330, 0, -40)) - (0, 0, 900)
studio.clay_page(f"{OUT}/mouth.png", meshes, [((820, 1500), [(tuple(middle), 7600, 90, 0, 90), (tuple(middle), 7600, 40, 5, 90)])], samples=10)
say("done")
