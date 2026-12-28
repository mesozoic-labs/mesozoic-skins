"""How the skin of a rigged animal bends. check_bend.py FOLDER [--sheets DIR] [--joints WORD ...] [--together FILE.json] [--part 1/2]

FOLDER holds adult.xml and demo_skin/, from the finished animal or from quickpack.pack(). Every joint goes to both limits, one
after the other, and the skin around it is measured there:

  folded     share of the moving skin whose triangles look the other way than the bone they lie on, in cm2 and as a count
  stretched  how much longer the skin gets: the 99.5th percentile by area, and the area beyond 1.6 times in cm2
  squeezed   how short the skin gets: the 0.5th percentile by area
  volume     what the closed meshes gain or lose, in liters

--sheets draws each limit in MuJoCo, seen across the joint. --joints takes only those with one of the words in their names.
--together takes a JSON file {label: [joint, ...]} of joints that go to their limits at the same time. A minus before a name
  lets that joint go the other way. Slides are printed in millimeters, hinges in degrees.
--part 1/2 and --part 2/2, started side by side, share out the joints. The T. rex takes 50 s in two parts.
"""
import argparse
import json
import sys
import time
from pathlib import Path

import mujoco
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from skins import below, load, moves, posed  # noqa: E402

p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument("folder", type=Path)
p.add_argument("--sheets", type=Path)
p.add_argument("--joints", nargs="*")
p.add_argument("--together", type=Path, help="JSON file {label: [joint, ...]}")
p.add_argument("--size", type=int, nargs=2, default=[460, 380])
p.add_argument("--part", default="1/1")
a = p.parse_args()
start = time.time()
model, skins = load(a.folder)
data = mujoco.MjData(model)
hinges = [model.joint(j).name for j in range(model.njnt) if model.jnt_type[j] != mujoco.mjtJoint.mjJNT_FREE]
groups = json.loads(a.together.read_text()) if a.together else {name: [name] for name in hinges}
if a.joints:
    groups = {k: v for k, v in groups.items() if any(word in k for word in a.joints)}
part, parts = map(int, a.part.split("/"))
labels = np.array_split(np.array(list(groups), dtype=object), parts)[part - 1]
groups = {k: groups[k] for k in labels}


def cross(a, b):
    """np.cross() for rows of three, without its detours."""
    return np.stack([a[:, 1] * b[:, 2] - a[:, 2] * b[:, 1], a[:, 2] * b[:, 0] - a[:, 0] * b[:, 2], a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]], 1)


class Rest:
    """What a skin looks like where it was bound."""

    def __init__(self, skin):
        self.skin = skin
        f, v = skin.f, skin.v
        self.e1, self.e2 = v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]
        n = cross(self.e1, self.e2)
        self.area = np.linalg.norm(n, axis=1) / 2
        self.n = n / np.maximum(2 * self.area, 1e-18)[:, None]
        self.owner = (skin.w[f[:, 0]] + skin.w[f[:, 1]] + skin.w[f[:, 2]]).argmax(1)
        self.fine = self.area > 1e-10


rests = [Rest(s) for s in skins]


def percentile(values, weights, share):
    order = np.argsort(values)
    total = np.cumsum(weights[order])
    return float(values[order][np.searchsorted(total, share * total[-1]).clip(0, len(values) - 1)])


def measure(names, q):
    """The figures for one pose, and the place where most skin is folded."""
    data.qpos[:] = q
    mujoco.mj_forward(model, data)
    moving = set()
    for name in names:
        moving |= below(model, int(model.jnt_bodyid[model.joint(name.removeprefix("-")).id]))
    out = {"folded": 0.0, "count": 0, "far": 0.0, "volume": 0.0, "where": None}
    stretch, squeeze, areas, worst, box = [], [], [], 0.0, []
    for rest in rests:
        s = rest.skin
        columns = [i for i, b in enumerate(s.bones) if model.body(b).id in moving]
        if not columns:
            continue
        near = s.w[:, columns].max(1) > 1e-3
        near_f = near[s.f].any(1) & rest.fine
        if not near_f.any():
            continue
        faces = s.f[near_f]
        ids, local = np.unique(faces, return_inverse=True)
        local = local.reshape(-1, 3)
        v = posed(s, model, data, ids)
        d1, d2 = v[local[:, 1]] - v[local[:, 0]], v[local[:, 2]] - v[local[:, 0]]
        e1, e2, area = rest.e1[near_f], rest.e2[near_f], rest.area[near_f]
        n = cross(d1, d2)
        n /= np.maximum(np.linalg.norm(n, axis=1), 1e-18)[:, None]
        r, _ = moves(s, model, data)
        turned = np.einsum("nij,nj->ni", r[rest.owner[near_f]], rest.n[near_f])
        folded = (n * turned).sum(1) < 0
        g0 = (e1 * e1).sum(1), (e1 * e2).sum(1), (e2 * e2).sum(1)
        g1 = (d1 * d1).sum(1), (d1 * d2).sum(1), (d2 * d2).sum(1)
        det0 = np.maximum(g0[0] * g0[2] - g0[1] ** 2, 1e-30)
        trace = (g0[2] * g1[0] - 2 * g0[1] * g1[1] + g0[0] * g1[2]) / det0
        det = np.maximum(g1[0] * g1[2] - g1[1] ** 2, 0) / det0
        root = np.sqrt(np.maximum(trace * trace / 4 - det, 0))
        big, small = np.sqrt(np.maximum(trace / 2 + root, 0)), np.sqrt(np.maximum(trace / 2 - root, 0))
        stretch.append(big), squeeze.append(small), areas.append(area)
        out["folded"] += float(area[folded].sum()) * 1e4
        out["count"] += int(folded.sum())
        out["far"] += float(area[big > 1.6].sum()) * 1e4
        if area[folded].sum() > worst:
            worst = area[folded].sum()
            middle = v[local].mean(1)[folded]
            out["where"] = f"{s.name} near ({', '.join(f'{x:.3f}' for x in np.median(middle, axis=0))})"
        before = np.einsum("ij,ij->i", s.v[faces[:, 0]], cross(e1, e2)).sum() / 6
        after = np.einsum("ij,ij->i", v[local[:, 0]], cross(d1, d2)).sum() / 6
        # The part that moves is open where it meets the rest, so close it with the same rim before and after.
        out["volume"] += 0.0 if abs(before) < 1e-12 else after - before
        box.append(np.stack([v.min(0), v.max(0)]))
    if not areas:
        return None
    stretch, squeeze, areas = (np.concatenate(x) for x in (stretch, squeeze, areas))
    out |= {"stretched": percentile(stretch, areas, 0.995), "squeezed": percentile(squeeze, areas, 0.005), "area": float(areas.sum()) * 1e4}
    box = np.array(box)
    return out | {"box": (box[:, 0].min(0), box[:, 1].max(0))}


def view(names, box, near):
    """A camera across the first joint of the group, close to where the skin bends."""
    j = model.joint(names[0].removeprefix("-")).id
    axis, at = data.xaxis[j].copy(), data.xanchor[j].copy()
    low, high = box
    size = float(np.clip(np.linalg.norm(np.minimum(high, at + near) - np.maximum(low, at - near)), 0.25 * near, 2.5 * near))
    out = np.array([0, np.sign(at[1]) or 1.0, 0.25]) if abs(axis[1]) > 0.7 else np.array([0.55, np.sign(at[1]) or 1.0, 0.75])
    if abs(axis[0]) > 0.7:
        out = np.array([1.0, 0.35 * (np.sign(at[1]) or 1.0), 0.3])
    if abs(axis[2]) > 0.7 and (low[2] + high[2]) / 2 < FLOOR_LINE:
        out[2] = -out[2]  # A part under the belly, such as an octopus's funnel, is only seen from below.
    out /= np.linalg.norm(out)
    camera = mujoco.MjvCamera()
    camera.type = mujoco.mjtCamera.mjCAMERA_FREE
    camera.lookat[:] = 0.6 * at + 0.4 * np.clip((low + high) / 2, at - near, at + near)
    camera.distance = 1.15 * size / np.tan(np.radians(model.vis.global_.fovy / 2)) / 1.6
    camera.azimuth = np.degrees(np.arctan2(-out[1], -out[0]))
    camera.elevation = -np.degrees(np.arcsin(out[2]))
    return camera


print(f"{a.folder}: {model.nbody - 1} bodies, {len(hinges)} joints, {sum(len(s.f) for s in skins):,} triangles")
print(f"{'joint':34s} {'limit':>7s} {'folded cm2':>11s} {'count':>6s} {'stretch':>8s} {'>1.6 cm2':>9s} {'squeeze':>8s} {'liters':>8s}  worst folds")
rows, pictures = [], []
span = np.ptp(np.concatenate([s.v for s in skins]), axis=0).max()
FLOOR_LINE = np.percentile(np.concatenate([s.v for s in skins])[:, 2], 20)
with (mujoco.Renderer(model, a.size[1], a.size[0]) if a.sheets else open("/dev/null")) as renderer:
    for label, names in groups.items():
        for end in (0, 1):
            q = model.qpos0.copy()
            limits = []
            for name in names:
                j = model.joint(name.removeprefix("-")).id
                limit = model.jnt_range[j, 1 - end if name.startswith("-") else end]
                q[model.jnt_qposadr[j]] += limit
                limits.append(1000 * limit if model.jnt_type[j] == mujoco.mjtJoint.mjJNT_SLIDE else np.degrees(limit))
            if max(map(abs, limits)) < 1e-4:
                continue
            m = measure(names, q)
            if m is None:
                print(f"{label:34s} moves no skin")
                break
            rows.append((label, limits[0], m))
            print(
                f"{label:34s} {limits[0]:7.1f} {m['folded']:11.2f} {m['count']:6d} {m['stretched']:8.2f} {m['far']:9.1f}"
                f" {m['squeezed']:8.2f} {m['volume'] * 1000:8.2f}  {m['where'] or ''}", flush=True,
            )
            if a.sheets:
                low, high = m["box"]
                if low[2] < 0 and model.jnt_type[0] == mujoco.mjtJoint.mjJNT_FREE:  # The floor must not hide it.
                    lift = np.array([0, 0, 0.02 * span - low[2]])
                    data.qpos[2] += lift[2]
                    mujoco.mj_forward(model, data)
                    low, high = low + lift, high + lift
                renderer.update_scene(data, camera=view(names, (low, high), 0.13 * span))
                pictures.append((f"{label} {limits[0]:.0f}", renderer.render().copy()))
print(f"\nworst folds:   " + "; ".join(f"{r[0]} {r[1]:.0f}: {r[2]['folded']:.2f} cm2" for r in sorted(rows, key=lambda r: -r[2]["folded"])[:6]))
print("worst stretch: " + "; ".join(f"{r[0]} {r[1]:.0f}: {r[2]['stretched']:.2f}" for r in sorted(rows, key=lambda r: -r[2]["stretched"])[:6]))
if a.sheets:
    from PIL import Image, ImageDraw

    a.sheets.mkdir(parents=True, exist_ok=True)
    wide, tall = a.size
    for n in range(0, len(pictures), 20):
        some = pictures[n : n + 20]
        sheet = Image.new("RGB", (5 * wide, -(-len(some) // 5) * tall))
        draw = ImageDraw.Draw(sheet)
        for i, (text, image) in enumerate(some):
            x, y = i % 5 * wide, i // 5 * tall
            sheet.paste(Image.fromarray(image), (x, y))
            draw.rectangle([x, y, x + 8 * len(text) + 8, y + 16], fill=(0, 0, 0))
            draw.text((x + 4, y + 2), text, fill=(255, 255, 120))
        sheet.save(a.sheets / f"bend_{'abcdefgh'[part - 1]}{n // 20 + 1}.png")
    print(f"{-(-len(pictures) // 20)} sheets in {a.sheets}")
print(f"{time.time() - start:.0f} s")
