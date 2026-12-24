"""Give the finished meshes their UV maps and images: coat, flight feathers, bare skin, claws and eyes.

Each mesh gets one color image and one image of its fine relief. The color holds a little of the shading of overlaps and
folds, because MuJoCo and the website show nothing but the color.
"""

import numpy as np
from PIL import Image
from scipy.spatial import cKDTree

import backs
import bare
import eyes
import head
import horn
import markings
import plumage
import vanes
from adult import FOOT, number
from sculptkit import atlas, surface
from sculptkit.surface import step
from shade import Surroundings

SIZE = {"plumage": 4096, "quills": 3072, "hide": 4096, "claws": 2048, "eyes": 1024}
#: The relief of the skin is saved this much smaller than its color.
HALVED = ("hide",)
#: How much of the relief's own shading goes into the color.
SHADED = 0.40
#: A tuft of single threads has this many triangles, and none of them share a point.
THREADS = 5


def solid(form):
    """All meshes of the animal, as what can stand in the way of light."""
    vs, fs, start = [], [], 0
    for name in ("hide", "plumage", "quills", "claws", "eyes"):
        v, f = form[f"{name}_v"], form[f"{name}_f"]
        vs.append(v), fs.append(f + start)
        start += len(v)
    return Surroundings(np.vstack(vs), np.vstack(fs))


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


def strips(form, own, threads):
    """Where the points of the plumage lie across the places of their feathers in the image, from -1 to 1.

    Each thread of a tuft gets a strip of the tuft's place to itself, and each lash gets a width. They are so thin that
    no pixel would fall on them otherwise, and they would take the color of whatever lies beside them. own says which
    feather the points before the single barbs belong to.
    """
    across, back = form["plumage_across"].copy(), form["plumage_back"]
    tuft = np.flatnonzero(threads[own])
    strip, corner = np.divmod(np.arange(len(tuft)) % (3 * THREADS), 3)
    across[tuft] = (2 * strip + np.array([0.1, 1.9, 1.0])[corner]) / THREADS - 1
    lash = np.flatnonzero(form["feather_tract"][own] == "lash")
    across[lash] = np.resize([0, -1, 1, 0, -1, 1, 0], len(lash))
    across[len(across) - len(back) :] = across[back]
    return across


def coat(form, body, around, size, rng):
    """The plumage: one place in the image for each feather. Its single barbs and its back take their color from it."""
    v, f, owner = form["plumage_v"], form["plumage_f"], form["plumage_owner"]
    along = form["plumage_along"]
    length, width, tract, loose = (form[f"feather_{k}"] for k in ("length", "width", "tract", "loose"))
    # The single barbs and the backs come after all feathers, and their owners start over there.
    count = len(length)
    first = np.flatnonzero(np.diff(owner) < 0)[0] + 1
    whole, own, vane = v[:first], owner[:first], f[:, 0] < first
    points, faces = np.bincount(own, minlength=count), np.bincount(owner[f[vane, 0]], minlength=count)
    threads = (faces == THREADS) & (points == 3 * THREADS)
    across = strips(form, own, threads)

    flat = surface.normals(v, f)
    on_body = tract == "body"
    soft = np.where(on_body, np.interp(length, [12, 40], [0.90, 0.50]) + 0.20 * loose, 0.30)
    normal = flat.copy()
    normal[:first] = even_normals(whole, flat[:first], np.clip(soft, 0, 0.92)[own])
    # A barb takes the light like the edge of the feather it belongs to, and a back from the other side.
    normal[first:] = normal[cKDTree(whole).query(v[first:], workers=2)[1]]
    back = form["plumage_back"]
    normal[len(v) - len(back) :] = -normal[back]

    seen = np.zeros(len(v), np.float32)
    use = np.flatnonzero(along[:first] > 0.3)
    seen[use] = around.openness(v[use], normal[use])

    # What shows of each feather is its outer half.
    outer = np.flatnonzero(along[:first] > 0.55)
    share = 1 / np.maximum(np.bincount(own[outer], minlength=count), 1)

    def mean(values):
        return share * np.bincount(own[outer], values[outer], count)

    middle, way = (np.column_stack([mean(a[:first, k]) for k in range(3)]) for a in (v, normal))
    pale = markings.coat(body, middle, way)[0].mean(1)
    grown = plumage.growth(form["feather_root"])[0]
    shown = np.where(on_body, grown[:, 1] / grown[:, 0], 0.38)
    # The small feathers of the face are seen from closest by. Those that others cover in this pose need the least.
    detail = np.interp(length, [4, 11, 26, 45], [2.5, 1.8, 1.2, 1.0])
    detail *= np.select([on_body, tract == "arm"], [1.0, 0.85], 1.15)
    free = backs.shown(form, vane) / np.maximum(0.8 * length * width, 1)
    detail *= np.interp(free, [0.0, 0.02, 0.12], [0.35, 0.5, 1.0])
    detail[tract == "lash"] = 8.0
    near = np.round(pale * 12) + 0.01 * middle[:, 0] / 1000
    corner, span, scale = vanes.lay_out(width, length, detail, near, size, margin=1)
    uv = corner[owner] + np.stack([0.5 + 0.5 * across, vanes.height(along)], -1) * span[owner]
    outline = vanes.Outline(uv[f[vane]], size, scale * detail)
    painter = vanes.Coat(body, form, shown, threads, outline, (middle, way, mean(along)), rng)
    images = atlas.bake(
        v, f[vane], uv[f[vane]], size, painter, normal,
        carry={"across": across, "along": along, "owner": owner.astype(float), "open": seen, "place": uv},
    )  # fmt: skip
    close = vanes.Close()
    barbs = close.place(length, width, loose, painter.kind(), owner, across, along, rng)
    # The barbs carry the relief, so the coat needs no relief image of its own.
    return {"uv": uv, "n": normal, "barbs": barbs, "scale": scale}, {
        "color": finished(images)["color"],
        "barbs": close.image,
    }


def flight(form, around, size, rng):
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
    seen = around.openness(v, normal)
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
        elif kind == "lid":
            # The rolled edge in pieces, and the bare ring around it as a whole.
            row, turn = np.divmod(f[own] - start[name], len(head.ROLL) + len(head.ROWS))[::-1]
            sector = np.where(np.ptp(turn, axis=1) > 1, head.AROUND - 1, turn.min(1)) * 6 // head.AROUND
            piece, fine[own] = np.where(row.min(1) < len(head.ROLL) - 1, sector, 6), 1.7
        else:
            # The rolled edges at the claws, each a cord of points in rings: cut along its outer and inner side, and
            # across.
            across, around = 7, 40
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


def hide(form, body, around, size, rng):
    """The bare skin."""
    v, f = form["hide_v"], form["hide_f"]
    label, fine = hide_charts(form)
    uv = atlas.unwrap(v / 1000, f, label, density=fine, margin=0.0015)
    normal = surface.normals(v, f)
    part = np.array([bare.PARTS.index(name) for name in form["hide_part"]])
    seen = np.ones(len(v), np.float32)
    seen[part > 0] = around.openness(v[part > 0], normal[part > 0], reach=20.0, lift=0.5)
    carry = {"hollow": bare.cavities(v, f), "open": seen, "part": part.astype(float)}
    images = atlas.bake(v, f, uv, size, bare.Bare(body, form, rng), normal, carry=carry)
    scale = np.sqrt(atlas.covered(uv[part[f[:, 0]] > 0]) / _area(v, f[part[f[:, 0]] > 0])) * size
    return {"uv": uv, "scale": scale}, finished(images)


def _area(v, f):
    return np.linalg.norm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), axis=1).sum() / 2


def claws(form, surroundings, size, rng):
    """The horn of the claws."""
    v, f = form["claws_v"], form["claws_f"]
    uv, claw, length, scale = horn.lay_out(form, size)
    normal = surface.normals(v, f)
    around, along = form["claws_uv"].T
    # The painter needs a turn around the claw that does not jump where the ring closes, so it gets every corner singly.
    corners = np.arange(f.size).reshape(-1, 3)
    turn = around[f]
    turn = np.where((np.ptp(turn, axis=1) > 0.5)[:, None] & (turn < 0.5), turn + 1, turn)
    carry = {"claw": claw.astype(float), "along": along, "open": surroundings.openness(v, normal, lift=0.6)}
    carry = {name: values[f].ravel() for name, values in carry.items()} | {"around": turn.ravel()}
    images = atlas.bake(
        v[f].reshape(-1, 3), corners, uv, size, horn.Horn(length, rng), normal[f].reshape(-1, 3), carry=carry
    )
    return {"uv": uv, "scale": scale}, finished(images)


def balls(form, size):
    """The eyes, both from one picture."""
    return {"uv": form["eyes_uv"], "scale": size / (np.pi * number("head", "eye_radius"))}, eyes.picture(size)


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
    body, around = markings.Body(form["hull_v"]), solid(form)
    work = {
        "hide": lambda size: hide(form, body, around, size, rng),
        "plumage": lambda size: coat(form, body, around, size, rng),
        "quills": lambda size: flight(form, around, size, rng),
        "claws": lambda size: claws(form, around, size, rng),
        "eyes": lambda size: balls(form, size),
    }
    skin = {}
    for name, job in work.items():
        if only and name not in only:
            continue
        size = int(SIZE[name] * scale)
        arrays, images = job(size)
        skin |= {f"{name}_{key}": value for key, value in arrays.items()}
        skin[f"{name}_depth"] = write(folder, name, images)
        say(f"{name}: {size} pixels, {arrays['scale']:.2f} to a millimeter")
    return skin


def write(folder, name, images):
    """Save the images of one mesh. Returns the height in meters that black to white spans in the relief."""
    save(folder / f"{name}_color.jpg", images["color"])
    if "barbs" in images:
        save(folder / "barbs.png", images["barbs"])
    if "mujoco" in images:
        save(folder / f"{name}_mujoco.jpg", images["mujoco"])
    if "relief" not in images:
        return 0.0
    relief = images["relief"]
    if name in HALVED:
        relief = (relief[::2, ::2] + relief[1::2, ::2] + relief[::2, 1::2] + relief[1::2, 1::2]) / 4
    low, high = np.percentile(relief, [0.02, 99.98])
    high = max(high, low + 1e-6)
    save(folder / f"{name}_relief.png", np.clip((relief - low) / (high - low), 0, 1))
    return (high - low) / 1000


def save(path, image):
    """Colors become JPEG files, which keeps the .blend small. Heights must not lose anything."""
    Image.fromarray(atlas.as_bytes(image)).save(
        path, **({"quality": 93, "subsampling": 0} if path.suffix == ".jpg" else {})
    )
