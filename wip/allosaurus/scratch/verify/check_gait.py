"""How a rigged animal walks. check_gait.py FOLDER [--tol MM] [--strip FILE.png] [--steps N]

FOLDER holds adult.xml, demo_skin/ and the motion, from the finished animal or from quickpack.pack(). It prints for every foot
when it is on the ground, how far the skin that touches slides, and how deep it sinks. In a whole step it follows all skin that
lies lower than 12 mm at rest, as long as it is no higher than there: so an edge that hangs on the wrong leg shows too. In
brackets stands what stays on the ground for most of the step. Then come stride, step width, footfalls and speed, the balance
(where the ground must push so that this motion is possible, against the area that the feet cover) and how
the body, the head and the joints move. --strip draws eight moments of the first stride and the track from above.
"""
import argparse
import sys
import time
from pathlib import Path

import mujoco
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from skins import below, load, motion, posed  # noqa: E402

p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument("folder", type=Path)
p.add_argument("--tol", type=float, help="skin lower than this many mm touches the ground (default: 0.15 %% of the leg)")
p.add_argument("--strip", type=Path)
p.add_argument("--feet", nargs="*", help="body from which a foot begins, one for each foot (found by name otherwise)")
a = p.parse_args()
start = time.time()
model, skins = load(a.folder)
data = mujoco.MjData(model)
q, dt = motion(a.folder)
n = len(q)
# From one round of the loop to the next: the recorded way and one more step, the mean of the first and the last.
travel = q[-1, :3] - q[0, :3] + (q[1, :3] - q[0, :3] + q[-1, :3] - q[-2, :3]) / 2
if abs(travel[2]) > 2e-3:
    print(f"BAD  the loop climbs {1000 * travel[2]:.1f} mm from round to round")
travel[2] = 0
bodies = [model.body(i).name for i in range(model.nbody)]
feet = a.feet or [b for b in bodies if b.endswith(("_metatarsus", "_pes", "_manus"))]
if not feet:
    sys.exit("No feet found. Name them with --feet")


def sole(foot):
    """The skin of a foot that can touch the ground: of each mesh the vertices that move with it and lie low at rest."""
    mine = below(model, foot)
    out = []
    for s in skins:
        columns = [i for i, b in enumerate(s.bones) if model.body(b).id in mine]
        if columns:
            out.append((s, np.flatnonzero(s.w[:, columns].sum(1) > 0.5)))
    low = min(s.v[ids, 2].min() for s, ids in out if len(ids))
    high = max(s.v[ids, 2].max() for s, ids in out if len(ids))
    return [(s, ids[s.v[ids, 2] < low + 0.45 * (high - low)]) for s, ids in out]


soles = {foot: sole(foot) for foot in feet}
rest = {foot: np.concatenate([s.v[ids, 2] for s, ids in parts]) for foot, parts in soles.items()}
count = {foot: sum(len(i) for _, i in parts) for foot, parts in soles.items()}
track = {foot: np.empty((n, count[foot], 3), np.float32) for foot in feet}
at, turn, com = np.empty((n, model.nbody, 3)), np.empty((n, model.nbody, 3, 3)), np.empty((n, model.nbody, 3))
for k in range(n):
    data.qpos[:] = q[k]
    mujoco.mj_kinematics(model, data)
    mujoco.mj_comPos(model, data)
    at[k], turn[k], com[k] = data.xpos, data.ximat.reshape(-1, 3, 3), data.xipos
    for foot, parts in soles.items():
        track[foot][k] = np.concatenate([posed(s, model, data, ids) for s, ids in parts])
hip = float(np.median(at[:, 1, 2]))
tol = a.tol / 1000 if a.tol else 1.5e-3 * hip
print(f"{a.folder}: {n} frames, {1 / dt:g} a second, loop of {n * dt:.3f} s, {np.linalg.norm(travel[:2]):.4f} m, speed {np.linalg.norm(travel[:2]) / (n * dt):.3f} m/s")
print(f"skin below {1000 * tol:.1f} mm touches the ground; height of the first body {1000 * at[:, 1, 2].min():.0f} to {1000 * at[:, 1, 2].max():.0f} mm")

landings, on = {}, {}


def way(path, counts):
    """The farthest that a point goes aside or ahead in the frames that count, in meters."""
    seen = counts.any(0)
    path = np.where(counts[:, seen, None], path[:, seen], np.nan)
    return float(np.max(np.nanmax(path, 0) - np.nanmin(path, 0))) if seen.any() else 0.0


for foot in feet:
    z = track[foot][:, :, 2]
    lowest = z.min(1)
    down = on[foot] = lowest < tol
    land = np.flatnonzero(down & ~np.roll(down, 1))
    landings[foot] = land
    slides, whole, stays, low = [], [], [], rest[foot] < 0.012
    for k in range(n):
        j = (k + 1) % n
        if down[k] and down[j]:
            both = (z[k] < tol) & (z[j] < tol)
            if both.any():
                move = track[foot][j, both, :2] + (travel[:2] if j < k else 0) - track[foot][k, both, :2]
                slides.append(np.linalg.norm(np.median(move, axis=0)))
    for first in land:
        run = 0
        while down[(first + run) % n] and run < n:
            run += 1
        ks = (first + np.arange(run)) % n
        if run:
            path, high = track[foot][ks][..., :2] + ((first + np.arange(run)) // n)[:, None, None] * travel[:2], z[ks]
            whole.append(way(path[:, low], high[:, low] < rest[foot][low] + tol))
            stays.append(way(path, (high < tol) & ((high < tol).mean(0) > 0.6)))
    lift = lowest.max()
    print(
        f"  {foot:18s} down {down.mean() * 100:5.1f} % of the time, {len(land)} landings; slides {1000 * max(slides or [0]):.2f} mm in a frame at most,"
        f" {1000 * max(whole or [0]):.1f} mm in a whole step ({1000 * max(stays or [0]):.1f}); lowest {1000 * lowest.min():.1f} mm, highest lift of its lowest point {1000 * lift:.0f} mm"
    )
first = feet[0]
period = n * dt / max(len(landings[first]), 1)
print(f"stride: {np.linalg.norm(travel[:2]) / max(len(landings[first]), 1):.4f} m in {period:.4f} s ({period / dt:g} frames)")
for foot in feet:
    if len(landings[foot]) and len(landings[first]):
        phase = ((landings[foot][0] - landings[first][0]) * dt / period) % 1
        middle = []
        for k in np.flatnonzero(on[foot]):
            touching = track[foot][k][track[foot][k][:, 2] < tol]
            middle.append(touching[:, 1].mean())
        print(f"  {foot:18s} lands at {phase:.3f} of the stride, its print lies {1000 * np.mean(middle):+.0f} mm from the midline of the path")

# Balance. The ground can only push where the feet touch it. Everything is periodic, so the differences wrap around.
mass = model.body_mass
total = mass.sum()


def around(x, moved=None):
    """Central difference in time of a periodic row, whose values shift by moved from round to round."""
    ahead, back = np.roll(x, -1, 0).copy(), np.roll(x, 1, 0).copy()
    if moved is not None:
        ahead[-1] += moved
        back[0] -= moved
    return (ahead - back) / (2 * dt)


moved = np.broadcast_to(travel, (model.nbody, 3))
v = around(com, moved)
spin = np.empty((n, model.nbody, 3))
for k in range(n):
    r = np.einsum("bij,bkj->bik", turn[(k + 1) % n], turn[(k - 1) % n])
    spin[k] = np.stack([r[:, 2, 1] - r[:, 1, 2], r[:, 0, 2] - r[:, 2, 0], r[:, 1, 0] - r[:, 0, 1]], 1) / (4 * dt)
own = np.einsum("kbij,bj,kblj,kbl->kbi", turn, model.body_inertia, turn, spin)
middle = np.einsum("b,kbi->ki", mass, com) / total
push = np.einsum("b,kbi->ki", mass, around(v))
force = push + np.array([0, 0, 9.81 * total])
rel = com - middle[:, None]
moment = around((np.cross(rel, v * mass[None, :, None]) + own).sum(1))  # About the center of mass.
zmp = np.stack([middle[:, 0] - (moment[:, 1] + middle[:, 2] * force[:, 0]) / force[:, 2], middle[:, 1] + (moment[:, 0] - middle[:, 2] * force[:, 1]) / force[:, 2]], 1)


def outside(point, cloud):
    """How far a point lies outside the hull of a cloud, negative inside."""
    from scipy.spatial import ConvexHull

    hull = ConvexHull(cloud)
    return float((hull.equations[:, :2] @ point + hull.equations[:, 2]).max())


miss, still = [], []
for k in range(n):
    cloud = np.concatenate([track[f][k][track[f][k][:, 2] < tol][:, :2] for f in feet])
    if len(cloud) > 3 and np.ptp(cloud, 0).min() > 1e-4:
        miss.append(outside(zmp[k], cloud))
        still.append(outside(middle[k, :2], cloud))
print(f"mass {total:.1f} kg, its center {1000 * (middle[:, 0] - at[:, 1, 0]).mean():+.0f} mm ahead of the first body and {1000 * middle[:, 2].mean():.0f} mm high")
print(f"ground force {force[:, 2].min() / total / 9.81:.2f} to {force[:, 2].max() / total / 9.81:.2f} of the weight, forward push up to {abs(force[:, 0]).max() / total / 9.81:.2f}")
if miss:
    print(f"the ground would have to push up to {1000 * max(miss):.0f} mm outside the feet ({np.mean(np.array(miss) > 0) * 100:.0f} % of the time outside, on average {1000 * np.mean(miss):.0f} mm);"
          f" the center of mass itself lies up to {1000 * max(still):.0f} mm outside")
print(f"the center of mass sways {1000 * np.ptp(middle[:, 1]):.0f} mm sideways and {1000 * np.ptp(middle[:, 2]):.0f} mm up and down")


def angles(name):
    r = turn_of(name)
    pitch = np.degrees(np.arctan2(-r[:, 2, 0], np.hypot(r[:, 0, 0], r[:, 1, 0])))
    yaw = np.degrees(np.arctan2(r[:, 1, 0], r[:, 0, 0]))
    roll = np.degrees(np.arctan2(r[:, 2, 1], r[:, 2, 2]))
    return pitch, yaw, roll


def turn_of(name):
    b = model.body(name).id
    out = np.empty((n, 3, 3))
    for k in range(n):
        data.qpos[:] = q[k]
        mujoco.mj_kinematics(model, data)
        out[k] = data.xmat[b].reshape(3, 3)
    return out


for name in [bodies[1]] + [b for b in bodies if b in ("skull", "head")]:
    pitch, yaw, roll = angles(name)
    z = at[:, model.body(name).id, 2]
    print(f"  {name:10s} pitch {pitch.min():+.1f} to {pitch.max():+.1f}, yaw {yaw.min():+.1f} to {yaw.max():+.1f}, roll {roll.min():+.1f} to {roll.max():+.1f} degrees, height varies by {1000 * np.ptp(z):.1f} mm")
hinges = [j for j in range(model.njnt) if model.jnt_type[j] == mujoco.mjtJoint.mjJNT_HINGE]
h = np.degrees(q[:, model.jnt_qposadr[hinges]])
speed = (np.roll(h, -1, 0) - h) / dt
jerk = np.abs(np.roll(h, -2, 0) - 3 * np.roll(h, -1, 0) + 3 * h - np.roll(h, 1, 0)).max(0)
scale = np.maximum(np.ptp(h, axis=0), 1.0)
order = np.argsort(-jerk / scale)[:5]
print("fastest joints: " + ", ".join(f"{model.joint(hinges[i]).name} {np.abs(speed[:, i]).max():.0f} deg/s" for i in np.argsort(-np.abs(speed).max(0))[:4]))
print("least smooth (third difference as a share of its range): " + ", ".join(f"{model.joint(hinges[i]).name} {jerk[i] / scale[i]:.2f}" for i in order))
near = [(min(h[:, i].min() - np.degrees(model.jnt_range[j, 0]), np.degrees(model.jnt_range[j, 1]) - h[:, i].max()), model.joint(j).name) for i, j in enumerate(hinges)]
print("closest to their limits: " + ", ".join(f"{name} {gap:.1f}" for gap, name in sorted(near)[:5]) + " degrees left")

if a.strip:
    from PIL import Image, ImageDraw

    span = np.ptp(np.concatenate([s.v for s in skins]), axis=0)
    middle_rest = np.concatenate([s.v for s in skins]).mean(0)
    wide, tall = 640, 420
    sheet = Image.new("RGB", (4 * wide, 4 * tall + 260), (240, 240, 236))
    draw = ImageDraw.Draw(sheet)
    with mujoco.Renderer(model, tall, wide) as renderer:
        for i in range(8):
            k = int(round(i * period / dt / 8))
            data.qpos[:] = q[k]
            mujoco.mj_forward(model, data)
            for row, (azimuth, elevation, far) in enumerate(((90, -4, 1.3), (155, -8, 0.95))):
                camera = mujoco.MjvCamera()
                camera.lookat[:] = (q[k, 0] + middle_rest[0], q[k, 1], 0.5 * span[2])
                camera.distance = far * span[0]
                camera.azimuth, camera.elevation = azimuth, elevation
                renderer.update_scene(data, camera=camera)
                x, y = i % 4 * wide, (i // 4 + 2 * row) * tall
                sheet.paste(Image.fromarray(renderer.render()), (x, y))
                draw.text((x + 6, y + 4), f"{i / 8:.3f} of a stride", fill=(0, 0, 0))
    # The track from above: every print, the center of mass and where the ground pushes.
    x0, y0 = min(track[f][:, :, 0].min() for f in feet), 4 * tall + 130
    scale_ = (4 * wide - 40) / (max(track[f][:, :, 0].max() for f in feet) - x0)
    dot = lambda x, y, r, c: draw.ellipse([20 + (x - x0) * scale_ - r, y0 - y * scale_ - r, 20 + (x - x0) * scale_ + r, y0 - y * scale_ + r], fill=c)  # noqa: E731
    for foot, color in zip(feet, ((150, 90, 60), (70, 100, 150), (200, 150, 110), (130, 160, 200))):
        for k in range(0, n, max(1, int(period / dt / 24))):
            touching = track[foot][k][track[foot][k][:, 2] < 2.5 * tol]
            for x, y, _ in touching[:: max(1, len(touching) // 400)]:
                dot(x, y, 1, color)
    for k in range(n):
        dot(*middle[k, :2], 2, (0, 0, 0)), dot(*zmp[k], 2, (220, 40, 40))
    draw.text((20, 4 * tall + 6), "prints from above, black: center of mass, red: where the ground has to push", fill=(0, 0, 0))
    a.strip.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(a.strip)
print(f"{time.time() - start:.0f} s")
