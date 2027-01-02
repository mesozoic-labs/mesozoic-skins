"""Lay a mesh out flat and paint it pixel by pixel. Sculpts are in millimeters, finished meshes in meters."""

from pathlib import Path
from types import SimpleNamespace

import bpy
import numpy as np
from numba import njit, prange
from PIL import Image
from scipy.ndimage import distance_transform_edt
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components


def make_mesh(name, v, f, collection=None, uv=None, normals=None):
    """A smooth-shaded Blender mesh. uv has one row per corner of each triangle, or one per vertex.

    normals has one row per vertex. They keep the light even where two meshes meet.
    """
    mesh = bpy.data.meshes.new(name)
    mesh.vertices.add(len(v))
    mesh.vertices.foreach_set("co", np.asarray(v, np.float32).ravel())
    mesh.loops.add(3 * len(f))
    mesh.loops.foreach_set("vertex_index", np.asarray(f, np.int32).ravel())
    mesh.polygons.add(len(f))
    mesh.polygons.foreach_set("loop_start", np.arange(0, 3 * len(f), 3, dtype=np.int32))
    mesh.update(calc_edges=True)
    mesh.shade_smooth()
    obj = bpy.data.objects.new(name, mesh)
    (collection or bpy.context.scene.collection).objects.link(obj)
    if uv is not None:
        uv = uv[f] if uv.ndim == 2 else uv
        mesh.uv_layers.new(name="UVMap").uv.foreach_set("vector", uv.astype(np.float32).ravel())
    if normals is not None:
        mesh.normals_split_custom_set_from_vertices(np.asarray(normals, np.float32))
    return obj


def _shared_edges(f, count):
    """Pairs of triangles that share an edge."""
    edges = np.sort(np.stack([f, np.roll(f, -1, 1)], -1).reshape(-1, 2), 1)
    key = edges[:, 0] * count + edges[:, 1]
    order = np.argsort(key, kind="stable")
    same = np.flatnonzero(key[order][1:] == key[order][:-1])
    return order[same] // 3, order[same + 1] // 3


def tidy(f, label, count, smallest=1500, share=0.08, rounds=30):
    """Let stray triangles join the chart around them: patches under smallest, or under a share of their chart."""
    a, b = _shared_edges(f, count)
    label = np.asarray(label, int).copy()
    for _ in range(rounds):
        keep = label[a] == label[b]
        links = coo_matrix((np.ones(keep.sum()), (a[keep], b[keep])), shape=(len(f), len(f)))
        _, piece = connected_components(links, directed=False)
        size = np.bincount(piece)
        biggest = np.zeros(label.max() + 1, int)
        np.maximum.at(biggest, label, size[piece])
        small = (size[piece] < smallest) | (size[piece] < share * biggest[label])
        if not small.any():
            break
        edge = ~keep
        before = label.copy()
        for p, q in ((a[edge], b[edge]), (b[edge], a[edge])):
            take = small[p] & ~small[q]
            label[p[take]] = label[q[take]]
        if (label == before).all():
            break
    return label


def straighten(f, label, count, rounds=12):
    """Smooth the lines between charts: each triangle joins the chart that most of its surroundings belong to."""
    a, b = _shared_edges(f, count)
    names, label = np.unique(label, return_inverse=True)
    score = np.zeros((len(f), len(names)), np.float32)
    score[np.arange(len(f)), label] = 1
    links = coo_matrix((np.ones(2 * len(a), np.float32), (np.r_[a, b], np.r_[b, a])), shape=(len(f), len(f))).tocsr()
    for _ in range(rounds):
        score = 0.5 * score + (links @ score) / 6
    return names[score.argmax(1)]


def unwrap(v, f, label, density=None, margin=0.002, least=0.4, iterations=12):
    """Per-corner UVs, shape (triangles, 3, 2), for a surface in meters cut into charts by a label per triangle.

    density gives some charts more pixels than others: a number per triangle, of which each chart takes the mean of its
    own. least is the share of the image that must end up used. iterations says how many times the stretch is evened
    out. The more triangles lie along a chart, the more it needs: one side of a thin arm with 16,000 of them about 60, or
    its tip gets several times as many pixels as its root. See pixels().
    """
    obj = make_mesh("unwrap", v, f)
    mesh = obj.data
    loop_edge = np.empty(len(mesh.loops), np.int32)
    mesh.loops.foreach_get("edge_index", loop_edge)
    low, high = np.full(len(mesh.edges), 10**9), np.full(len(mesh.edges), -1)
    np.minimum.at(low, loop_edge, np.repeat(label, 3))
    np.maximum.at(high, loop_edge, np.repeat(label, 3))
    mesh.edges.foreach_set("use_seam", low != high)
    mesh.uv_layers.new(name="UVMap")
    bpy.ops.object.select_all(action="DESELECT")  # Edit Mode would unwrap any other selected mesh too.
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.unwrap(method="MINIMUM_STRETCH", iterations=iterations, margin=margin)
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.average_islands_scale()
    uv = np.empty(2 * len(mesh.loops), np.float32)
    if density is not None:
        # A chart holds together only if all of it grows alike.
        density = (np.bincount(label, density) / np.maximum(np.bincount(label), 1))[label]
        bpy.ops.object.mode_set(mode="OBJECT")
        layer = mesh.uv_layers["UVMap"].uv
        layer.foreach_get("vector", uv)
        layer.foreach_set("vector", uv * np.repeat(density, 6).astype(np.float32))
        bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.uv.pack_islands(margin=margin, rotate=True, scale=True)
    bpy.ops.object.mode_set(mode="OBJECT")
    mesh.uv_layers["UVMap"].uv.foreach_get("vector", uv)
    data = obj.data
    bpy.data.objects.remove(obj)
    bpy.data.meshes.remove(data)
    uv = uv.reshape(-1, 3, 2)
    if (used := covered(uv)) < least:
        raise RuntimeError(f"The charts fill only {used:.0%} of the image")
    return uv


def lay_out(v, f, label, fine, smallest, share, rounds, margin, least, iterations=12):
    """UVs for the corners of some triangles of a mesh in mm, and the chart that each of them lies in at last.

    label is the number of the chart that a triangle should go to, fine how many pixels to a millimeter each of the
    charts gets against the others. Scraps with fewer triangles than smallest, or than that share of the largest piece
    of their chart, go to their neighbors, and the borders are straightened over some rounds before the charts are laid
    flat. margin, least and iterations are those of unwrap().
    """
    used, corner = np.unique(f, return_inverse=True)
    corner = corner.reshape(-1, 3)
    label = tidy(corner, label, len(used), smallest=smallest, share=share)
    label = straighten(corner, label, len(used), rounds=rounds)
    label = tidy(corner, label, len(used), smallest=smallest, share=share)
    density = np.array(fine)[label]
    return unwrap(v[used] / 1000, corner, label, density, margin, least, iterations), label


def covered(uv):
    """The share of the image that lies under triangles."""
    e = uv[:, 1:] - uv[:, :1]
    return np.abs(e[:, 0, 0] * e[:, 1, 1] - e[:, 0, 1] * e[:, 1, 0]).sum() / 2


def pixels(v, f, uv, size):
    """How many mm of skin one pixel covers on each triangle."""
    e1, e2 = v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]
    d1, d2 = (uv[:, 1] - uv[:, 0]) * size, (uv[:, 2] - uv[:, 0]) * size
    skin = np.linalg.norm(np.cross(e1, e2), axis=1)
    return np.sqrt(skin / np.maximum(np.abs(d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]), 1e-9))


def pixels_at(v, f, uv, size):
    """How many mm of skin one pixel covers round each vertex: the mean of the triangles there, as pixels() gives it."""
    own = np.repeat(pixels(v, f, uv, size), 3)
    return np.bincount(f.ravel(), own, len(v)) / np.maximum(np.bincount(f.ravel(), minlength=len(v)), 1)


@njit(cache=True, parallel=True)
def rasterize(uv, size, face, bary):
    """The triangle under each pixel center and the weights of its last two corners. Row 0 is the image top."""
    for f in prange(len(uv)):
        x0, y0 = uv[f, 0, 0] * size - 0.5, (1 - uv[f, 0, 1]) * size - 0.5
        x1, y1 = uv[f, 1, 0] * size - 0.5, (1 - uv[f, 1, 1]) * size - 0.5
        x2, y2 = uv[f, 2, 0] * size - 0.5, (1 - uv[f, 2, 1]) * size - 0.5
        area = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
        if abs(area) < 1e-9:
            continue
        for y in range(max(int(np.ceil(min(y0, y1, y2))), 0), min(int(max(y0, y1, y2)), size - 1) + 1):
            for x in range(max(int(np.ceil(min(x0, x1, x2))), 0), min(int(max(x0, x1, x2)), size - 1) + 1):
                b = ((x1 - x) * (y2 - y) - (x2 - x) * (y1 - y)) / area
                c = ((x2 - x) * (y0 - y) - (x0 - x) * (y2 - y)) / area
                if b >= -1e-6 and c >= -1e-6 and b + c <= 1 + 1e-6:
                    face[y, x] = f
                    bary[y, x, 0], bary[y, x, 1] = c, 1 - b - c


def _slopes(v, f, uv, size):
    """For each triangle, how fast the place in the image moves to the right and up, in pixels per mm of skin."""
    e1, e2 = v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]
    d1, d2 = (uv[:, 1] - uv[:, 0]) * size, (uv[:, 2] - uv[:, 0]) * size
    det = d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]
    det = np.where(np.abs(det) < 1e-9, 1e-9, det)[:, None]
    tu, tv = (e1 * d2[:, 1:] - e2 * d1[:, 1:]) / det, (e2 * d1[:, :1] - e1 * d2[:, :1]) / det
    uu, vv, both = (tu * tu).sum(1), (tv * tv).sum(1), (tu * tv).sum(1)
    scale = np.maximum(uu * vv - both**2, 1e-9)[:, None]
    return (tu * vv[:, None] - tv * both[:, None]) / scale, (tv * uu[:, None] - tu * both[:, None]) / scale


def bake(v, f, uv, size, painter, normal, carry=None, openness=None, depth=0.55, chunk=2_000_000):
    """Paint a mesh into square images. Lengths, and so the relief, are in millimeters.

    painter(spot) gets arrays with one row per pixel: spot.p is the place on the surface and spot.n its normal, and each
    entry of carry, an array with one row per vertex, comes along under its own name. It returns a dict with "color"
    (rows of 3, sRGB from 0 to 1), "relief" (mm, positive is raised) and any other single-channel images it likes.

    Returns the same images, and "lit": the color with the relief's shading and the shadows in folds painted in, for
    MuJoCo, whose renderer has no bump maps. depth is how strong that shading is, and with None there is no "lit".
    openness comes from surface.shelter(). Only "lit" uses it, because Blender works shadows out by itself. chunk is how
    many pixels are painted at once.
    """
    face, bary = np.full((size, size), -1, np.int32), np.zeros((size, size, 2), np.float32)
    rasterize(np.asarray(uv, np.float64), size, face, bary)
    where = np.flatnonzero(face.ravel() >= 0)
    carry = {"p": v, "n": normal, **(carry or {})}
    carry = {name: np.asarray(values, np.float32) for name, values in carry.items()}
    images = {}
    for start in range(0, len(where), chunk):
        index = where[start : start + chunk]
        tri, b = f[face.ravel()[index]], bary.reshape(-1, 2)[index]
        share = np.column_stack([1 - b.sum(1), b]).astype(np.float32)
        spot = SimpleNamespace(
            **{k: (a[tri] * (share[..., None] if a.ndim == 2 else share)).sum(1) for k, a in carry.items()}
        )
        spot.n /= np.maximum(np.linalg.norm(spot.n, axis=1, keepdims=True), 1e-9)
        for name, values in painter(spot).items():
            values = np.asarray(values, np.float32)
            if name not in images:
                images[name] = np.zeros((size * size, *values.shape[1:]), np.float32)
            images[name][index] = values
    # Fill the gaps between charts from the nearest painted pixel.
    bare = face < 0
    nearest = distance_transform_edt(bare, return_distances=False, return_indices=True)[:, bare]
    nearest, bare = np.ravel_multi_index(nearest, bare.shape), bare.ravel()
    for image in images.values():
        image[bare] = image[nearest]
    images = {name: image.reshape(size, size, *image.shape[1:]) for name, image in images.items()}
    images.setdefault("relief", np.zeros((size, size), np.float32))
    if depth is None:
        return images

    # Tilt the normal by the relief and compare the light it catches with the smooth skin's.
    relief = images["relief"]
    gu, gv = _slopes(v, f, uv, size)
    slope_u, slope_v = np.zeros_like(relief), np.zeros_like(relief)
    slope_u[:, 1:-1], slope_v[1:-1] = (relief[:, 2:] - relief[:, :-2]) / 2, (relief[:-2] - relief[2:]) / 2
    light, shade = np.array([0.35, 0.0, 0.94], np.float32), np.ones(size * size, np.float32)
    openness = np.ones(len(v), np.float32) if openness is None else np.asarray(openness, np.float32)
    for start in range(0, len(where), chunk):
        index = where[start : start + chunk]
        t, b = face.ravel()[index], bary.reshape(-1, 2)[index]
        lean = gu[t] * slope_u.ravel()[index, None] + gv[t] * slope_v.ravel()[index, None]
        lean *= np.minimum(1, 1.2 / np.maximum(np.linalg.norm(lean, axis=1, keepdims=True), 1e-6))
        lit = (openness[f[t]] * np.column_stack([1 - b.sum(1), b])).sum(1)
        shade[index] = np.clip(1 - depth * (lean @ light), 0.55, 1.4) * (0.62 + 0.38 * lit)
    del face, bary, slope_u, slope_v  # To make room for one more image.
    shade[bare] = shade[nearest]
    images["lit"] = images["color"] * shade.reshape(size, size, 1)
    return images


def as_bytes(image):
    """An image from 0 to 1 in 256 grays, strip by strip to save memory."""
    out = np.empty(image.shape, np.uint8)
    for row in range(0, len(image), 256):
        out[row : row + 256] = np.clip(image[row : row + 256], 0, 1) * 255 + 0.5
    return out


def save_images(folder, name, images):
    """Write NAME_color.png, NAME_relief.png (16-bit), NAME_mujoco.png and any extra channels.

    Returns how much height in meters black to white spans in the relief.
    """
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    low, high = np.percentile(images["relief"], [0.01, 99.99])
    high = max(high, low + 1e-6)
    for key, image in images.items():
        if key == "relief":
            gray = np.clip((image - low) / (high - low), 0, 1)
            Image.fromarray((gray * 65535 + 0.5).astype(np.uint16)).save(folder / f"{name}_relief.png")
        else:
            Image.fromarray(as_bytes(image)).save(folder / f"{name}_{'mujoco' if key == 'lit' else key}.png")
    return (high - low) / 1000


def save_small(folder, name, images, step, quality=93):
    """Write what save_images() writes in smaller files, for the large images of a large animal: NAME_color.jpg,
    NAME_mujoco.jpg, NAME_rough.jpg at half the size, and NAME_relief.png (16-bit) in steps of so many mm.

    Returns how much height in meters black to white spans in the relief. In the end images is empty, because the next
    ones need the memory: those of 4,096 pixels take half a GB.

    The relief images look nearly black when opened: one step of the relief is one gray, so a few thousand of the 65,535
    grays are all they use. Spread over all grays the same steps would fill much larger files.
    """
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    if other := set(images) - {"color", "lit", "rough", "relief"}:
        raise ValueError(f"save_small() has no file for {', '.join(sorted(other))}")
    relief = np.round(images.pop("relief") / step)
    for key, stem in (("color", "color"), ("lit", "mujoco")):
        if key in images:
            image = Image.fromarray(as_bytes(images.pop(key)))
            image.save(folder / f"{name}_{stem}.jpg", quality=quality, subsampling=0)
    rough = images.pop("rough", None)
    if rough is not None:  # It changes slowly, so half the pixels do.
        half = Image.fromarray(as_bytes(rough)).resize((rough.shape[1] // 2, rough.shape[0] // 2), Image.BOX)
        half.save(folder / f"{name}_rough.jpg", quality=90)
    low, high = np.round(np.percentile(relief, [0.01, 99.99]))
    Image.fromarray((relief.clip(low, high) - low).astype(np.uint16)).save(folder / f"{name}_relief.png")
    return 65535 * step / 1000
