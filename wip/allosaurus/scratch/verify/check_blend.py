"""Check a finished animal's .blend. check_blend.py FOLDER WORK_DIR

Contents and private paths, a second export compared with the committed demo_skin byte for byte, and the same moments of the
recorded motion in Blender and in MuJoCo. Nothing in the repository is written.
"""
import json, os, subprocess, sys, time
from pathlib import Path

import bpy
import mujoco
import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).parent))
ROOT, WORK = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
WORK.mkdir(parents=True, exist_ok=True)
REPO = ROOT.parent
bad = []


def note(ok, text):
    print(("ok   " if ok else "BAD  ") + text, flush=True)
    if not ok:
        bad.append(text)


t0 = time.time()
path = ROOT / f"{ROOT.name}.blend"
note(path.is_file(), f"{path.name}: {path.stat().st_size / 1e6:.1f} MB")
note(path.stat().st_size < 100e6, "smaller than 100 MB")
# A second export, in its own process, while this one looks at the file.
again = WORK / "demo_skin"
if again.exists():
    for f in again.iterdir():
        f.unlink()
code = ("import bpy,sys,runpy;bpy.ops.wm.open_mainfile(filepath=sys.argv[1]);"
        "sys.argv=['x','--','--output',sys.argv[2]];runpy.run_path(sys.argv[0] if False else %r,run_name='__main__')" % str(REPO / "tools/export_skin.py"))
export = subprocess.Popen([sys.executable, "-c", code, str(path), str(again)], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, cwd=WORK)

bpy.ops.wm.open_mainfile(filepath=str(path))
scene = bpy.context.scene
names = [c.name for c in bpy.data.collections]
note(all(n in names for n in ("Rig", "Skin", "Reference", "Stage")), f"collections: {names}")
note(not bpy.data.libraries, "no linked library")
rigs = [o for o in scene.objects if o.type == "ARMATURE"]
note(len(rigs) == 1, f"one rig: {[r.name for r in rigs]}, {len(rigs[0].data.bones)} bones")
rig = rigs[0]
actions = {a.name: tuple(a.frame_range) for a in bpy.data.actions}
note({"range_of_motion", "recorded_motion"} <= set(actions), f"actions: {actions}")
note(rig.animation_data and rig.animation_data.action and rig.animation_data.action.name == "range_of_motion", f"active when opened: {rig.animation_data.action.name if rig.animation_data and rig.animation_data.action else None}")
markers = [m.name for m in scene.timeline_markers]
print(f"     {len(markers)} markers: {markers[:60]}")
print(f"     scene {scene.name}: frames {scene.frame_start}-{scene.frame_end} at {scene.render.fps}, camera {scene.camera.name if scene.camera else None}, engine {scene.render.engine}, {scene.cycles.samples if scene.render.engine == 'CYCLES' else ''} samples, {scene.render.resolution_x}x{scene.render.resolution_y}, writes to {scene.render.filepath!r}")
note(scene.render.threads_mode == "AUTO", f"renders on all cores: {scene.render.threads_mode}")
tris = 0
for o in bpy.data.collections["Skin"].all_objects:
    if o.type == "MESH":
        o.data.calc_loop_triangles(); tris += len(o.data.loop_triangles)
        print(f"     {o.name}: {len(o.data.vertices):,} vertices, {len(o.data.loop_triangles):,} triangles, modifiers {[m.type for m in o.modifiers]}, materials {[m.name for m in o.data.materials]}, UV maps {[u.name for u in o.data.uv_layers]}, smooth {o.data.polygons[0].use_smooth}")
print(f"     Skin: {tris:,} triangles; the whole file has {len(bpy.data.objects)} objects")
large = 0
for im in bpy.data.images:
    if im.source in ("GENERATED", "VIEWER") or im.name == "Render Result":
        continue
    large += max(im.size) >= 4096
    note(im.packed_file is not None or not im.filepath, f"image {im.name}: {im.size[0]}x{im.size[1]}, {im.file_format}, {im.colorspace_settings.name}, {'packed ' + format(im.packed_file.size / 1e6, '.1f') + ' MB' if im.packed_file else 'NOT PACKED ' + im.filepath}, users {im.users}")
paths = {im.filepath for im in bpy.data.images if im.filepath} | {scene.render.filepath} | {t.filepath for t in bpy.data.texts if t.filepath}
print(f"     paths stored in the file: {sorted(paths)}")
raw = path.read_bytes()
if raw[:4] == b"\x28\xb5\x2f\xfd":
    import zstandard
    raw = zstandard.ZstdDecompressor().stream_reader(raw, read_across_frames=True).read()
hits = {}
for word in (b"/tmp/", b"/home/", b"/root/", b"claude", b"scratchpad", *os.environ.get("PRIVATE_WORDS", "").encode().split()):
    n = raw.lower().count(word)
    if n:
        at = raw.lower().find(word); hits[word.decode()] = (n, raw[max(0, at - 30):at + 90].split(b"\0")[-1 if raw[at - 1] == 0 else 0][:110])
note(not hits, f"no private path in the file {hits or ''}")
print(f"     texts: {[t.name for t in bpy.data.texts]}; unused data: {[b.name for k in (bpy.data.meshes, bpy.data.images, bpy.data.materials) for b in k if b.users == 0]}")

# The recorded motion in both programs.
model = mujoco.MjModel.from_xml_path(str(ROOT / "adult.xml")); data = mujoco.MjData(model)
npz = next(iter(sorted(ROOT.glob("*.npz"))))
with np.load(npz) as f:
    qpos = f["qpos"]
sys.path.insert(0, str(Path(__file__).parent))
from skins import opened  # noqa: E402
qpos, way = opened(qpos)
note(way is not None, "the recording ends with its first pose, as the website needs it")
sys.argv = ["x", str(ROOT)]
import importlib.util
src = (Path(__file__).parent / "check_mujoco.py").read_text().split("t0 = time.time()")[0]
ns = {}
exec(compile(src, "check_mujoco", "exec"), ns)
import contextlib, io
with contextlib.redirect_stdout(io.StringIO()):
    skins = {s["name"]: ns["read_skn"](ROOT / "demo_skin" / s["file"]) for s in json.loads((ROOT / "demo_skin/skin.json").read_text())["skins"]}
action = bpy.data.actions["recorded_motion"]
rig.animation_data.action = action
if hasattr(rig.animation_data, "action_slot") and action.slots:
    rig.animation_data.action_slot = action.slots[0]
rig.data.pose_position = "POSE"
first = int(round(action.frame_range[0]))
note(int(round(action.frame_range[1])) - first + 1 == len(qpos), f"recorded_motion has {int(round(action.frame_range[1])) - first + 1} frames, the .npz {len(qpos)}")
worst = {}
for k in np.linspace(0, len(qpos) - 1, 5).astype(int):
    scene.frame_set(first + int(k))
    graph = bpy.context.evaluated_depsgraph_get()
    data.qpos[:] = qpos[k]; mujoco.mj_forward(model, data)
    for o in bpy.data.collections["Skin"].all_objects:
        if o.type != "MESH":
            continue
        ev = o.evaluated_get(graph); me = ev.to_mesh()
        co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", co)
        m = np.array(o.matrix_world); co = co.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]
        ev.to_mesh_clear()
        there = ns["posed"](skins[o.name], model, data)
        d, _ = cKDTree(co).query(there[:: max(1, len(there) // 40000)])
        worst[o.name] = max(worst.get(o.name, 0), d.max())
note(max(worst.values()) < 1e-3, "the same moments in Blender and MuJoCo differ by at most " + ", ".join(f"{n} {1000 * v:.3f} mm" for n, v in worst.items()))

out, _ = export.communicate()
print("     export: " + " | ".join(line.strip() for line in out.splitlines() if line.strip())[-600:])
note(export.returncode == 0, "the skin exports again")
if export.returncode == 0:
    here = {p.name: p.read_bytes() for p in (ROOT / "demo_skin").iterdir()}
    new = {p.name: p.read_bytes() for p in again.iterdir()}
    note(set(here) == set(new), f"the same files: {sorted(new)}")
    different = [n for n in here if n in new and here[n] != new[n] and not (n.endswith(".json") and json.loads(here[n]) == json.loads(new[n]))]
    note(not different, f"equal to the committed files byte for byte {different or ''}")
print(f"\n{len(bad)} complaints, {time.time() - t0:.0f} s")
for b in bad:
    print("  -", b)
sys.stdout.flush()
import os
os._exit(bool(bad))
