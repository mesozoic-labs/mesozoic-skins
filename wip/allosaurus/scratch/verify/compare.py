"""compare.py NEW OLD: how far two builds of one animal differ. Both are folders with adult.xml, demo_skin/, NAME.blend and a loop."""
import json
import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).parent))
from skins import read_skn

Image.MAX_IMAGE_PIXELS = None
NEW, OLD = Path(sys.argv[1]), Path(sys.argv[2])
bad = []


def note(ok, text):
    print(("ok   " if ok else "BAD  ") + text, flush=True)
    if not ok:
        bad.append(text)


def away(a, b):
    """The distance of each point of a from the nearest point of b, both ways, in millimeters."""
    d = np.concatenate([cKDTree(b).query(a)[0], cKDTree(a).query(b)[0]]) * 1000
    return f"{d.max():.3f} mm at most, {d.mean():.4f} on average", d.max()


number = re.compile(r"-?\d+\.?\d*(?:e-?\d+)?")
new, old = (NEW / "adult.xml").read_text(), (OLD / "adult.xml").read_text()
same_words = number.sub("#", new) == number.sub("#", old)
note(same_words, "adult.xml: the same words" if same_words else "adult.xml: other words")
if same_words:
    a, b = (np.array([float(x) for x in number.findall(t)]) for t in (new, old))
    note(np.abs(a - b).max() < 2e-3, f"adult.xml: {len(a):,} numbers, {np.count_nonzero(a != b)} differ, by {np.abs(a - b).max():.2g} at most")
for path in sorted(OLD.glob("*.npz")):
    a, b = np.load(NEW / path.name, allow_pickle=False), np.load(path, allow_pickle=False)
    note(sorted(a.files) == sorted(b.files), f"{path.name}: {', '.join(b.files)}")
    for name in b.files:
        x, y = a[name], b[name]
        if x.shape != y.shape:
            note(False, f"{path.name} {name}: {x.shape} instead of {y.shape}")
        elif x.dtype.kind in "fiu" and x.size:
            note(np.abs(x.astype(float) - y).max() < 5e-3, f"{path.name} {name}: {x.shape}, differs by {np.abs(x.astype(float) - y).max():.2g} at most")
        else:
            note((x == y).all(), f"{path.name} {name}: equal")
for path in sorted((OLD / "demo_skin").iterdir()):
    other = NEW / "demo_skin" / path.name
    if not other.exists():
        note(False, f"{path.name} is missing")
    elif path.suffix == ".skn":
        a, b = read_skn(other), read_skn(path)
        text, far = away(a.v, b.v)
        note(far < 2 and a.bones == b.bones, f"{path.name}: {len(a.v):,} / {len(b.v):,} points, {len(a.f):,} / {len(b.f):,} triangles, {text}")
        if a.w.shape == b.w.shape:
            note(np.abs(a.w - b.w).max() < 0.05, f"{path.name}: weights differ by {np.abs(a.w - b.w).max():.2g} at most")
        note(abs(a.w.sum(1) - 1).max() < 1e-3, f"{path.name}: weights sum to 1 within {abs(a.w.sum(1) - 1).max():.1g}")
    elif path.suffix == ".png":
        a, b = Image.open(other), Image.open(path)
        if a.size != b.size or a.mode != b.mode:
            note(False, f"{path.name}: {a.size} {a.mode} instead of {b.size} {b.mode}")
        else:
            d = np.abs(np.asarray(a, np.int16) - np.asarray(b, np.int16))
            note(d.mean() < 2, f"{path.name}: {a.size[0]} x {a.size[1]}, differs by {d.mean():.3f} of 255 on average, {np.percentile(d, 99.9):.0f} at 99.9 %")
    else:
        a, b = other.read_text(), path.read_text()
        try:
            a, b = json.loads(a), json.loads(b)
        except ValueError:
            pass
        note(a == b, f"{path.name}: " + ("equal" if a == b else f"differs\n     new {str(a)[:400]}\n     old {str(b)[:400]}"))
for path in sorted((NEW / "demo_skin").iterdir()):
    if not (OLD / "demo_skin" / path.name).exists():
        note(False, f"{path.name} is new")


def contents(path):
    """What a .blend holds: meshes with points and weights, bones, materials, images and movements."""
    import bpy

    bpy.ops.wm.open_mainfile(filepath=str(path))
    out = {"frames": (bpy.context.scene.frame_start, bpy.context.scene.frame_end, bpy.context.scene.render.fps)}
    for o in bpy.data.objects:
        if o.type == "MESH":
            v = np.empty(3 * len(o.data.vertices), np.float32)
            o.data.vertices.foreach_get("co", v)
            groups = sorted(g.name for g in o.vertex_groups)
            out[f"mesh {o.name}"] = (v.reshape(-1, 3), len(o.data.polygons), [m.name for m in o.data.materials if m], groups, [m.type for m in o.modifiers])
        elif o.type == "ARMATURE":
            out[f"bones {o.name}"] = {b.name: (tuple(b.head_local), tuple(b.tail_local)) for b in o.data.bones}
        else:
            out[f"{o.type.lower()} {o.name}"] = tuple(np.round(np.array(o.matrix_world).ravel(), 4))
    out["images"] = {i.name: (tuple(i.size), i.depth, bool(i.packed_file)) for i in bpy.data.images}
    out["movements"] = {a.name: tuple(a.frame_range) for a in bpy.data.actions}
    return out


a, b = contents(NEW / f"{NEW.name}.blend"), contents(OLD / f"{OLD.name}.blend")
note(sorted(a) == sorted(b), f".blend: {len(b)} things" if sorted(a) == sorted(b) else f".blend: {sorted(set(a) ^ set(b))}")
for key in sorted(set(a) & set(b)):
    x, y = a[key], b[key]
    if key.startswith("mesh "):
        text, far = away(x[0], y[0])
        note(far < 2 and x[2:] == y[2:], f".blend {key}: {len(x[0]):,} / {len(y[0]):,} points, {x[1]:,} / {y[1]:,} faces, {text}")
    elif key.startswith("bones "):
        far = max(np.abs(np.array(x[n]) - np.array(y[n])).max() for n in y) if sorted(x) == sorted(y) else np.inf
        note(far < 1e-3, f".blend {key}: {len(y)} bones, moved by {far:.2g} m at most")
    else:
        note(x == y, f".blend {key}: " + ("equal" if x == y else f"{x} instead of {y}"))
print("different in", len(bad), "points" if len(bad) != 1 else "point")
sys.exit(bool(bad))
