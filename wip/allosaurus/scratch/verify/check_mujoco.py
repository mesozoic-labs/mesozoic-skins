"""Check a finished animal in MuJoCo. check_mujoco.py FOLDER [OUT_DIR]

Reads adult.xml, demo_skin/ and the recorded motion, and prints every figure with OK or a complaint. No repository file is
written. The script needs about half a minute.
"""
import json, struct, sys, time
from pathlib import Path

import mujoco
import numpy as np

ROOT = Path(sys.argv[1]).resolve()
OUT = Path(sys.argv[2]) if len(sys.argv) > 2 else None
bad = []


def note(ok, text):
    print(("ok   " if ok else "BAD  ") + text)
    if not ok:
        bad.append(text)


def read_skn(path):
    raw = path.read_bytes()
    nv, nt, nf, nb = struct.unpack_from("<4i", raw, 0)
    at = 16
    points = np.frombuffer(raw, "<f4", 3 * nv, at).reshape(-1, 3); at += 12 * nv
    uv = np.frombuffer(raw, "<f4", 2 * nt, at).reshape(-1, 2); at += 8 * nt
    faces = np.frombuffer(raw, "<i4", 3 * nf, at).reshape(-1, 3); at += 12 * nf
    bones = []
    for _ in range(nb):
        name = raw[at:at + 40].split(b"\0")[0].decode(); at += 40
        frame = np.frombuffer(raw, "<f4", 7, at); at += 28
        n = struct.unpack_from("<i", raw, at)[0]; at += 4
        ids = np.frombuffer(raw, "<i4", n, at); at += 4 * n
        w = np.frombuffer(raw, "<f4", n, at); at += 4 * n
        bones.append((name, frame, ids, w))
    note(at == len(raw), f"{path.name}: read to the last byte")
    return points, uv, faces, bones


def posed(skin, model, data):
    """Linear blend skinning, as MuJoCo does it."""
    points, _, _, bones = skin
    out = np.zeros((len(points), 3))
    for name, frame, ids, w in bones:
        b = model.body(name).id
        r0 = np.zeros(9); mujoco.mju_quat2Mat(r0, frame[3:].astype(float))
        r = data.xmat[b].reshape(3, 3) @ r0.reshape(3, 3).T
        out[ids] += w[:, None] * ((points[ids] - frame[:3]) @ r.T + data.xpos[b])
    return out


t0 = time.time()
model = mujoco.MjModel.from_xml_path(str(ROOT / "adult.xml"))
data = mujoco.MjData(model)
print(f"adult.xml: {model.nbody - 1} bodies, {model.njnt} joints, {model.nq} positions, {model.nskin} skins")
note((model.opt.gravity == 0).all() and model.nu == 0, "a display model: no gravity, no motors")
note(model.body_mass.sum() > 0, f"mass {model.body_mass.sum():.1f} kg")
manifest = json.loads((ROOT / "demo_skin/skin.json").read_text())
note(manifest["species"] == ROOT.name, f"skin.json names {manifest['species']}, {manifest.get('embodiment')}")
note(len(manifest["skins"]) == model.nskin, f"{len(manifest['skins'])} skins in skin.json")
listed = {"skin.json"} | {s[k] for s in manifest["skins"] for k in ("file", "texture") if k in s}
extra = sorted(p.name for p in (ROOT / "demo_skin").iterdir() if p.name not in listed)
note(not extra, f"no stray file in demo_skin {extra or ''}")

mujoco.mj_resetData(model, data)  # The skins are bound in the model's zero pose.
mujoco.mj_forward(model, data)
skins, faces_total, verts_total = {}, 0, 0
for s in manifest["skins"]:
    path = ROOT / "demo_skin" / s["file"]
    skin = skins[s["name"]] = read_skn(path)
    points, uv, faces, bones = skin
    faces_total += len(faces); verts_total += len(points)
    total = np.zeros(len(points)); count = np.zeros(len(points), int)
    for name, frame, ids, w in bones:
        total[ids] += w; count[ids] += 1
        b = model.body(name).id
        off = np.linalg.norm(data.xpos[b] - frame[:3]); q = abs(np.dot(data.xquat[b], frame[3:]))
        if off > 2e-3 or q < 0.99999:
            note(False, f"{s['name']}: bone {name} is bound {off * 1000:.1f} mm from its place in the zero pose")
    note(np.isfinite(points).all() and np.isfinite(uv).all(), f"{s['name']}: finite numbers")
    note(abs(total - 1).max() < 2e-3, f"{s['name']}: weights add up to 1 (largest error {abs(total - 1).max():.1e}), at most {count.max()} bones per vertex")
    if len(uv):
        note(uv.min() > -1e-4 and uv.max() < 1 + 1e-4, f"{s['name']}: UV from {uv.min():.4f} to {uv.max():.4f}")
    else:  # A skin of one color needs none.
        note("texture" not in s, f"{s['name']}: no UV" + (", but it has an image" if "texture" in s else ""))
    a, b_, c = (points[faces[:, i]].astype(float) for i in range(3))
    area = np.linalg.norm(np.cross(b_ - a, c - a), axis=1) / 2
    volume = np.einsum("ij,ij->i", a, np.cross(b_, c)).sum() / 6
    note((area < 1e-12).mean() < 0.02, f"{s['name']}: {(area < 1e-12).sum()} triangles without area")
    print(f"     {s['name']}: {len(points):,} vertices, {len(faces):,} triangles, {path.stat().st_size / 1e6:.1f} MB, volume {volume:.4f} m3")
    if "texture" in s:
        from PIL import Image
        Image.MAX_IMAGE_PIXELS = None
        with Image.open(ROOT / "demo_skin" / s["texture"]) as im:
            note(max(im.size) <= 4096, f"{s['name']}: image {im.size}, {im.mode}, {(ROOT / 'demo_skin' / s['texture']).stat().st_size / 1e6:.1f} MB")
size = sum(p.stat().st_size for p in (ROOT / "demo_skin").iterdir()) / 1e6
print(f"all skins: {verts_total:,} vertices, {faces_total:,} triangles, demo_skin {size:.1f} MB")

zero = max(abs(posed(s, model, data) - s[0]).max() for s in skins.values())
note(zero < 1e-3, f"in the zero pose the skins keep their bound shape (largest difference {zero * 1000:.3f} mm)")
mujoco.mj_resetDataKeyframe(model, data, 0)
mujoco.mj_forward(model, data)
standing = {n: posed(s, model, data) for n, s in skins.items()}
everything = np.concatenate(list(standing.values()))
lo, hi = everything.min(0), everything.max(0)
print(model.key(0).name + ": x %.3f to %.3f, y %.3f to %.3f, z %.3f to %.3f m; size %.3f x %.3f x %.3f m" % (lo[0], hi[0], lo[1], hi[1], lo[2], hi[2], *(hi - lo)))
rest = max(abs(standing[n] - skins[n][0]).max() for n in skins)
print(f"     the first key moves the bound shape by at most {rest * 1000:.1f} mm")

# The recorded motion.
npz = next(iter(sorted(ROOT.glob("*.npz"))), None)
note(npz is not None, f"recorded motion: {npz.name if npz else 'missing'}")
if npz:
    with np.load(npz) as f:
        qpos, times = f["qpos"], f["times"]
    sys.path.insert(0, str(Path(__file__).parent))
    from skins import opened
    qpos, way = opened(qpos)
    times = times[:len(qpos)]
    note(way is not None, f"the recording ends with its first pose, {None if way is None else way.round(4)} m farther on, as the website needs it")
    step = np.diff(times)
    note(qpos.shape[1] == model.nq and np.isfinite(qpos).all(), f"{len(qpos)} frames of {qpos.shape[1]} positions, {1 / step[0]:.2f} per second, {times[-1] + step[0]:.2f} s")
    note(abs(step - step[0]).max() < 1e-6, "even time steps")
    over = []
    for j in range(model.njnt):
        if model.jnt_type[j] in (mujoco.mjtJoint.mjJNT_HINGE, mujoco.mjtJoint.mjJNT_SLIDE) and model.jnt_limited[j]:
            q = qpos[:, model.jnt_qposadr[j]]; a, b_ = model.jnt_range[j]
            if q.min() < a - 1e-4 or q.max() > b_ + 1e-4:
                k = 1000 if model.jnt_type[j] == mujoco.mjtJoint.mjJNT_SLIDE else np.degrees(1)  # mm or degrees
                over.append(f"{model.joint(j).name} {k * q.min():.1f}..{k * q.max():.1f} of {k * a:.1f}..{k * b_:.1f}")
    note(not over, f"every joint stays in its range {over or ''}")
    still = [model.joint(j).name for j in range(model.njnt) if model.jnt_type[j] in (mujoco.mjtJoint.mjJNT_HINGE, mujoco.mjtJoint.mjJNT_SLIDE) and np.ptp(qpos[:, model.jnt_qposadr[j]]) < (np.radians(0.05) if model.jnt_type[j] == mujoco.mjtJoint.mjJNT_HINGE else 5e-4)]
    print(f"     joints that do not move in it: {still or 'none'}")
    jump = qpos[0].copy() - (qpos[-1] + (qpos[-1] - qpos[-2]))
    hinge = [model.jnt_qposadr[j] for j in range(model.njnt) if model.jnt_type[j] == mujoco.mjtJoint.mjJNT_HINGE]
    largest = np.degrees(abs(jump[hinge]).max())
    typical = np.degrees(abs(np.diff(qpos[:, hinge], axis=0)).max())
    note(largest <= 1.5 * typical + 0.2, f"the motion closes: {largest:.2f} deg between its end and its start, {typical:.2f} deg between frames at most")
    slide = [model.jnt_qposadr[j] for j in range(model.njnt) if model.jnt_type[j] == mujoco.mjtJoint.mjJNT_SLIDE]
    if slide:
        largest, typical = 1000 * abs(jump[slide]).max(), 1000 * abs(np.diff(qpos[:, slide], axis=0)).max()
        note(largest <= 1.5 * typical + 0.5, f"its {len(slide)} slides close too: {largest:.2f} mm between its end and its start, {typical:.2f} mm between frames at most")
    # Cameras that stand in the world travel evenly with the animal, as viewer.py moves them.
    onward = qpos[-1, :3] - qpos[0, :3] + (qpos[1, :3] - qpos[0, :3] + qpos[-1, :3] - qpos[-2, :3]) / 2
    if way is not None:
        note(np.abs(onward - way).max() < 0.002, f"the way of the loop fits its first and last step: {way.round(4)} against {onward.round(4)} m")
        onward = way
    free, stand = model.cam_bodyid == 0, model.cam_pos.copy()
    print(f"     cameras that travel evenly: {[model.camera(c).name for c in np.flatnonzero(free)] or 'none'}; one loop goes {onward.round(3)} m")
    travel = qpos[-1, :3] - qpos[0, :3]
    print(f"     the root travels {travel.round(3)} m, {np.linalg.norm(travel[:2]) / (times[-1] - times[0]):.3f} m/s")
    low, stretch, edges = [], {}, {}
    for n, (points, _, faces, _) in skins.items():
        e = np.unique(np.sort(np.concatenate([faces[:, [0, 1]], faces[:, [1, 2]], faces[:, [2, 0]]]), axis=1), axis=0)
        edges[n] = e; stretch[n] = np.ones(len(e))
    picks = np.linspace(0, len(qpos) - 1, 16).astype(int)
    for k in picks:
        data.qpos[:] = qpos[k]; mujoco.mj_forward(model, data)
        z = []
        for n, s in skins.items():
            p = posed(s, model, data); z.append(p[:, 2].min()); e = edges[n]
            now = np.linalg.norm(p[e[:, 0]] - p[e[:, 1]], axis=1); was = np.linalg.norm(s[0][e[:, 0]].astype(float) - s[0][e[:, 1]], axis=1)
            stretch[n] = np.maximum(stretch[n], np.where(was > 5e-4, now / np.maximum(was, 1e-9), 1))
        low.append(min(z))
    print("     lowest point of the skin over 16 frames: %.1f to %.1f mm" % (1000 * min(low), 1000 * max(low)))
    for n, r in stretch.items():
        print(f"     {n}: edges stretch by at most {r.max():.2f}, 99.9 % of them below {np.quantile(r, 0.999):.2f}")

if OUT:
    import imageio.v2 as imageio
    OUT.mkdir(parents=True, exist_ok=True)
    with mujoco.Renderer(model, 720, 1280) as r:
        for c in range(model.ncam):
            mujoco.mj_resetDataKeyframe(model, data, 0)
            if npz: model.cam_pos[:] = stand
            mujoco.mj_forward(model, data)
            r.update_scene(data, camera=c); imageio.imwrite(OUT / f"stand_{model.camera(c).name}.png", r.render())
            if npz:
                for k in picks[1::4]:
                    data.qpos[:] = qpos[k]; model.cam_pos[free] = stand[free] + onward * k / len(qpos); mujoco.mj_forward(model, data)
                    r.update_scene(data, camera=c); imageio.imwrite(OUT / f"move_{model.camera(c).name}_{k:03d}.png", r.render())
print(f"\n{len(bad)} complaints, {time.time() - t0:.0f} s")
for b in bad:
    print("  -", b)
sys.exit(bool(bad))
