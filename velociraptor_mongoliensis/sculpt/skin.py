"""Give the finished meshes their UV maps and images: coat, flight feathers, bare skin, claws and eyes.

Each mesh gets one color image and one image of its fine relief. The color holds a little of the shading of overlaps and
folds, because MuJoCo and the website show nothing but the color.
"""

import numpy as np
from mathutils.bvhtree import BVHTree
from PIL import Image
from scipy.spatial import cKDTree

import bare
import horn
import markings
import plumage
import vanes
from adult import FOOT, number
from sculptkit import atlas, parts, surface
from sculptkit.surface import step

SIZE = {"plumage": 4096, "quills": 4096, "hide": 4096, "claws": 2048, "eyes": 1024}
#: How much of the relief's own shading goes into the color.
SHADED = 0.40


def solid(form):
    """All meshes of the animal in one tree, to cast rays at."""
    vs, fs, start = [], [], 0
    for name in ("hide", "plumage", "quills", "claws", "eyes"):
        v, f = form[f"{name}_v"], form[f"{name}_f"]
        vs.append(v), fs.append(f + start)
        start += len(v)
    return BVHTree.FromPolygons(np.vstack(vs).tolist(), np.vstack(fs).tolist())


def openness(tree, points, normals, reach=26.0, rays=14, lift=0.35, seed=3):
    """How much of the sky each place sees past what lies close to it, from 0 to 1. Far parts do not count."""
    rng = np.random.default_rng(seed)
    # Directions spread evenly over the half sphere, more of them toward the middle, turned at random for each place.
    k = np.arange(rays) + 0.5
    up, turn = np.sqrt(1 - k / rays * 0.96), np.pi * (1 + 5**0.5) * k
    across = np.sqrt(1 - up**2)
    side = np.cross(normals, np.where(np.abs(normals[:, 2:]) < 0.8, [[0.0, 0.0, 1.0]], [[1.0, 0.0, 0.0]]))
    side /= np.maximum(np.linalg.norm(side, axis=1, keepdims=True), 1e-9)
    other = np.cross(normals, side)
    spin = rng.uniform(0, 2 * np.pi, len(points))
    start = (points + lift * normals).tolist()
    seen = np.zeros(len(points))
    cast = tree.ray_cast
    for i in range(rays):
        way = up[i] * normals + across[i] * (
            np.cos(turn[i] + spin)[:, None] * side + np.sin(turn[i] + spin)[:, None] * other
        )
        far = [cast(a, b, reach)[3] for a, b in zip(start, way.tolist())]
        seen += np.array([1.0 if d is None else (d / reach) ** 1.2 for d in far])
    return (seen / rays).astype(np.float32)


def even_normals(v, own, soft, neighbors=28, reach=16.0):
    """Normals that lean toward the ones around them, so that light runs on over the edges of soft feathers."""
    distance, near = cKDTree(v).query(v, k=neighbors, distance_upper_bound=reach, workers=2)
    near = np.where(np.isfinite(distance), near, np.arange(len(v))[:, None])
    around = own[near]
    share = np.clip(np.einsum("nki,ni->nk", around, own), 0, None)
    mean = (around * share[..., None]).sum(1)
    mean /= np.maximum(np.linalg.norm(mean, axis=1, keepdims=True), 1e-9)
    out = own + (mean - own) * soft[:, None]
    return out / np.maximum(np.linalg.norm(out, axis=1, keepdims=True), 1e-9)


def finished(images):
    """The color with a little of its relief's shading in it, and the relief."""
    return {"color": images["color"] + SHADED * (images["lit"] - images["color"]), "relief": images["relief"]}


def coat(form, body, tree, size, rng):
    """The plumage: one place in the image for each feather. Its single barbs take their color from the same place."""
    v, f, owner = form["plumage_v"], form["plumage_f"], form["plumage_owner"]
    across, along = form["plumage_across"], form["plumage_along"]
    length, width, tract, loose = (form[f"feather_{k}"] for k in ("length", "width", "tract", "loose"))
    single = f[:, 0] >= vane_count(f, owner)  # The barbs come after all feathers.
    whole = v[: f[~single].max() + 1]
    own = surface.normals(v, f)
    on_body = tract == "body"
    soft = np.where(on_body, np.interp(length, [12, 40], [0.90, 0.50]) + 0.20 * loose, 0.30)
    normal = own.copy()
    normal[: len(whole)] = even_normals(whole, own[: len(whole)], np.clip(soft, 0, 0.92)[owner[: len(whole)]])
    # A barb takes the light like the edge of the feather it belongs to.
    _, near = cKDTree(whole).query(v[len(whole) :], workers=2)
    normal[len(whole) :] = normal[near]
    back = form["plumage_back"]
    normal[len(v) - len(back) :] = -normal[back]

    seen = np.zeros(len(v), np.float32)
    use = np.flatnonzero(along[: len(whole)] > 0.3)
    seen[use] = openness(tree, v[use], normal[use])

    middle = np.zeros((len(length), 3))
    tips = np.flatnonzero((along[: len(whole)] > 0.9) & (np.abs(across[: len(whole)]) < 0.5))
    count = np.maximum(np.bincount(owner[tips], minlength=len(length)), 1)
    way = np.zeros((len(length), 3))
    for axis in range(3):
        middle[:, axis] = np.bincount(owner[tips], v[tips, axis], len(length)) / count
        way[:, axis] = np.bincount(owner[tips], normal[tips, axis], len(length)) / count
    pale = markings.coat(body, middle, way)[0].mean(1)
    grown = plumage.growth(form["feather_root"])[0]
    shown = np.where(on_body, grown[:, 1] / grown[:, 0], 0.38)
    # The small feathers of the face are seen from closest by. Those that lie under others need the least.
    detail = np.interp(length, [4, 11, 26, 45], [2.8, 2.3, 1.45, 1.0]) * np.where(on_body, 1.0, 1.2)
    free = np.bincount(owner[tips], seen[tips], len(length)) / count
    detail *= np.interp(free, [0.02, 0.15], [0.5, 1.0])
    corner, span, scale = vanes.lay_out(width, length, detail, np.round(pale * 12) + 0.01 * middle[:, 0] / 1000, size)
    uv = corner[owner] + np.stack([0.5 + 0.5 * across, vanes.height(along)], -1) * span[owner]
    painter = vanes.Coat(body, form, shown, rng)
    images = atlas.bake(
        v, f[~single], uv[f[~single]], size, painter, normal,
        carry={"across": across, "along": along, "owner": owner.astype(float), "open": seen},
    )  # fmt: skip
    close = vanes.Close()
    barbs = close.place(length, width, loose, owner, across, along, rng)
    # The barbs carry the relief, so the coat needs no relief image of its own.
    return {"uv": uv, "n": normal, "barbs": barbs, "scale": scale}, {
        "color": finished(images)["color"],
        "barbs": close.image,
    }


def vane_count(f, owner):
    """The first vertex that belongs to a single barb: the owners start over there."""
    fall = np.flatnonzero(np.diff(owner) < 0)
    return fall[0] + 1 if len(fall) else len(owner)


def flight(form, tree, size, rng):
    """The feathers of the wings and the tail. Upper and under side each have their own place in the image."""
    v, f, owner, old = form["quills_v"], form["quills_f"], form["quills_owner"], form["quills_uv"]
    below = old[:, 0] > 0.5
    x, t = (old[:, 0] - 0.25 - 0.5 * below) / 0.24, old[:, 1]
    count = owner.max() + 1
    length, ahead, behind, place = np.empty(count), np.empty(count), np.empty(count), np.empty(count)
    for k in range(count):
        own = np.flatnonzero((owner == k) & ~below)
        shaft, front, back = (v[own[np.abs(x[own] - a) < 0.1]] for a in (0, 1, -1))
        length[k] = np.linalg.norm(np.diff(shaft, axis=0), axis=1).sum()
        ahead[k], behind[k] = (np.linalg.norm(a - shaft, axis=1).max() for a in (front, back))
        place[k] = shaft[:, 0].mean()
    width, lean = ahead + behind, ahead / (ahead + behind)
    kind = np.where(place < -60, "tail", "wing")
    normal = surface.normals(v, f)
    # At the closed edges the two faces share their normals with the rim. Take each face's own direction instead.
    for side in (False, True):
        inner = np.flatnonzero((below == side) & (np.abs(x) < 0.9))
        rim = np.flatnonzero((below == side) & (np.abs(x) >= 0.9))
        _, near = cKDTree(np.column_stack([v[inner], 1e4 * owner[inner]])).query(
            np.column_stack([v[rim], 1e4 * owner[rim]])
        )
        normal[rim] = normal[inner[near]]
    seen = openness(tree, v, normal)
    side = np.where(x > 0, x * lean[owner], x * (1 - lean[owner])) + 1 - lean[owner]
    corner, span, scale = vanes.lay_out(
        np.tile(width, 2), np.tile(length, 2), np.repeat([1.0, 0.7], count), np.arange(2 * count), size, margin=4
    )
    # The triangles that close a feather's edge lie between both faces. They take the color of the upper one's edge.
    under = below[f].all(1)[:, None]
    row = owner[f] + count * under
    uv = corner[row] + np.stack([side, vanes.height(t)], -1)[f] * span[row]
    painter = vanes.Flight(length, width, lean, kind, rng)
    carry = {"across": x, "along": t, "owner": owner.astype(float), "below": below.astype(float), "open": seen,
             "run": folded(v, owner, kind, x, t)}  # fmt: skip
    images = atlas.bake(v, f, uv, size, painter, normal, carry=carry)
    return {"uv": uv, "n": normal, "scale": scale}, finished(images)


def hide_charts(form):
    """Cut the hide into pieces that lie flat: a label for each triangle, and how finely each one is to be painted."""
    v, f = form["hide_v"], form["hide_f"]
    part, middle, normal = (
        form["hide_part"][f[:, 0]],
        v[f].mean(1),
        np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]),
    )
    normal /= np.maximum(np.linalg.norm(normal, axis=1, keepdims=True), 1e-12)
    label, fine = np.zeros(len(f), int), np.ones(len(f))
    start = {name: np.flatnonzero(form["hide_part"] == name)[0] for name in bare.PARTS}
    for i, name in enumerate(bare.PARTS):
        own, kind = part == name, name.split("_")[-1]
        n, p = normal[own], middle[own] * (1, -1 if name.startswith("r_") else 1, 1)
        n = n * (1, -1 if name.startswith("r_") else 1, 1)
        if name == "under":
            # Nobody sees it. It only has to be dark.
            piece = 2 * (np.abs(n[:, 2]) > np.abs(n[:, 1])) + (
                np.where(np.abs(n[:, 2]) > np.abs(n[:, 1]), n[:, 2], n[:, 1]) > 0
            )
            piece = piece + 4 * ((np.abs(p[:, 1]) > 58) & (p[:, 0] > 60)) * (1 + (p[:, 1] > 0))
            fine[own] = 0.12
        elif kind == "head":
            piece, fine[own] = (p[:, 1] > 0).astype(int), 1.35
        elif kind == "foot":
            ahead = step(p[:, 2], 22, 60)[:, None]
            piece = ((n * (ahead * FOOT.front + (1 - ahead) * (0, 0, 1))).sum(1) > 0).astype(int)
        elif kind == "hand":
            piece = (n[:, 1] > 0).astype(int)
        else:
            # Rolled edges, each a cord of points in rings: cut along its outer and inner side, and across.
            across, around = 7, {"cuticle": 40, "lid": 72}[kind]
            at = f[own][:, 0] - start[name]
            piece = 6 * (at // (across * around)) + 3 * (at % across > 3) + at // across % around * 3 // around
            fine[own] = 1.2
        label[own] = 1000 * i + piece
    loose = np.isin(np.char.rpartition(part.astype(str), "_")[:, 2], ("head", "foot", "hand", "under"))
    f_, label_ = f[loose], label[loose]
    label[loose] = atlas.straighten(f_, atlas.tidy(f_, label_, len(v), smallest=400), len(v), rounds=6)
    # Every triangle of a chart gets the same share of pixels.
    names, first = np.unique(label, return_index=True)
    return label, fine[first][np.searchsorted(names, label)]


def hide(form, body, tree, size, rng):
    """The bare skin."""
    v, f = form["hide_v"], form["hide_f"]
    label, fine = hide_charts(form)
    uv = atlas.unwrap(v / 1000, f, label, density=fine, margin=0.0015)
    normal = surface.normals(v, f)
    part = np.array([bare.PARTS.index(name) for name in form["hide_part"]])
    seen = np.ones(len(v), np.float32)
    seen[part > 0] = openness(tree, v[part > 0], normal[part > 0], reach=20.0, lift=0.5)
    carry = {"hollow": bare.cavities(v, f), "open": seen, "part": part.astype(float)}
    images = atlas.bake(v, f, uv, size, bare.Bare(body, form, rng), normal, carry=carry)
    scale = np.sqrt(atlas.covered(uv[part[f[:, 0]] > 0]) / _area(v, f[part[f[:, 0]] > 0])) * size
    return {"uv": uv, "scale": scale}, finished(images)


def _area(v, f):
    return np.linalg.norm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), axis=1).sum() / 2


def claws(form, tree, size, rng):
    """The horn of the claws."""
    v, f = form["claws_v"], form["claws_f"]
    uv, claw, length, scale = horn.lay_out(form, size)
    normal = surface.normals(v, f)
    around, along = form["claws_uv"].T
    # The painter needs a turn around the claw that does not jump where the ring closes, so it gets every corner singly.
    corners = np.arange(f.size).reshape(-1, 3)
    turn = around[f]
    turn = np.where((np.ptp(turn, axis=1) > 0.5)[:, None] & (turn < 0.5), turn + 1, turn)
    carry = {"claw": claw.astype(float), "along": along, "open": openness(tree, v, normal, lift=0.6)}
    carry = {name: values[f].ravel() for name, values in carry.items()} | {"around": turn.ravel()}
    images = atlas.bake(
        v[f].reshape(-1, 3), corners, uv, size, horn.Horn(length, rng), normal[f].reshape(-1, 3), carry=carry
    )
    return {"uv": uv, "scale": scale}, finished(images)


def eyes(form, size):
    """The eyes, both from one picture."""
    color = parts.eye_image(**horn.iris(), pupil=number("eye", "pupil"), iris=number("eye", "iris"), size=size) / 255
    return {"uv": form["eyes_uv"], "scale": size / (np.pi * number("head", "eye_radius"))}, {"color": color}


def folded(v, owner, kind, across, along):
    """How far in from the folded wing's farthest tip places lie, measured from where its feathers fan out."""
    shaft = np.abs(across) < 0.1
    wing = [k for k in np.unique(owner) if kind[k] == "wing"]
    root, tip = (
        [v[shaft & (owner == k) & (np.abs(along - a) < 1e-6)].mean(0)[[0, 2]] for k in wing] for a in (0.0, along.max())
    )
    root, tip = np.array(root), np.array(tip)
    way = (tip - root) / np.linalg.norm(tip - root, axis=1, keepdims=True)
    # The point closest to all their lines.
    flat = np.eye(2) - way[:, :, None] * way[:, None]
    middle = np.linalg.solve(flat.sum(0), np.einsum("nij,nj->i", flat, root))
    return np.linalg.norm(tip - middle, axis=1).max() - np.linalg.norm(v[:, [0, 2]] - middle, axis=1)


def paint(form, out, scale=1.0, only=None, say=print):
    """Paint the meshes of form and write their images to out/textures. Returns the arrays for skin.npz."""
    rng = np.random.default_rng(11)
    folder = out / "textures"
    folder.mkdir(parents=True, exist_ok=True)
    body, tree = markings.Body(form["hull_v"]), solid(form)
    work = {
        "hide": lambda size: hide(form, body, tree, size, rng),
        "plumage": lambda size: coat(form, body, tree, size, rng),
        "quills": lambda size: flight(form, tree, size, rng),
        "claws": lambda size: claws(form, tree, size, rng),
        "eyes": lambda size: eyes(form, size),
    }
    skin = {}
    for name, job in work.items():
        if only and name not in only:
            continue
        size = int(SIZE[name] * scale)
        arrays, images = job(size)
        skin |= {f"{name}_{key}": value for key, value in arrays.items()}
        skin[f"{name}_depth"] = write(folder, name, images)
        say(f"{name}: {size} pixels, {arrays['scale']:.2f} to a millimetre")
    return skin


def write(folder, name, images):
    """Save the images of one mesh. Returns the height in metres that black to white spans in the relief."""
    save(folder / f"{name}_color.jpg", images["color"])
    if "barbs" in images:
        save(folder / "barbs.png", images["barbs"])
    if "relief" not in images:
        return 0.0
    low, high = np.percentile(images["relief"], [0.02, 99.98])
    high = max(high, low + 1e-6)
    save(folder / f"{name}_relief.png", np.clip((images["relief"] - low) / (high - low), 0, 1))
    return (high - low) / 1000


def save(path, image):
    """Colors become JPEG files, which keeps the .blend small. Heights must not lose anything."""
    Image.fromarray(atlas.as_bytes(image)).save(
        path, **({"quality": 93, "subsampling": 0} if path.suffix == ".jpg" else {})
    )
