"""The scanned skull and lower jaw as distance grids: half of each, in millimeters of the real skull.

head_bones.npz comes from the Smithsonian's scan of the Triceratops "Hatcher" (USNM PAL 500000, CC0). The right half of
the skull is the better one and is mirrored. The museum had enlarged the skull by 15 percent; that is undone here. The
lower jaw is closed, its rear ends are moved outward to meet the skull, and the brow horns are turned inward by 5
degrees. The skull frame is that of about.skull_frame in adult.json.
"""

from functools import cache
from pathlib import Path

import numpy as np
from scipy.ndimage import distance_transform_edt, gaussian_filter, map_coordinates, maximum_filter

from sculptkit.surface import step

HERE = Path(__file__).resolve().parent


@cache
def _file():
    with np.load(HERE / "head_bones.npz", allow_pickle=False) as stored:
        return dict(stored)


def load(name, seam=24.0):
    """skull or jaw: distances in mm (negative inside), the corner of the grid and the spacing of its points.

    The two mirrored halves would meet in a crease. It is rounded off over seam mm on each side of the midline.
    """
    stored = _file()
    origin, spacing = stored[f"{name}_origin"], float(stored[f"{name}_spacing"])
    distance = stored[name].astype(np.float32) * float(stored["unit"])
    y = np.abs(origin[1] + spacing * np.arange(distance.shape[1]))
    at = (np.where(y < seam, y * y / (2 * seam) + seam / 2, y) - origin[1]) / spacing
    row = np.minimum(at.astype(int), len(y) - 2)
    part = (at - row).astype(np.float32)[None, :, None]
    distance = distance[:, row] * (1 - part) + distance[:, row + 1] * part
    return {"distance": distance, "origin": origin, "spacing": spacing, "half": True}


def points(stored):
    """The x, y and z of every point of a grid, ready to broadcast."""
    axes = [stored["origin"][i] + stored["spacing"] * np.arange(n) for i, n in enumerate(stored["distance"].shape)]
    return np.meshgrid(*axes, indexing="ij", sparse=True)


def at(stored, places):
    """The stored distance at any places, on both sides of the animal."""
    p = np.array(places, float)
    p[:, 1] = np.abs(p[:, 1])
    return map_coordinates(stored["distance"], ((p - stored["origin"]) / stored["spacing"]).T, order=1, mode="nearest")


def covered(stored, flesh):
    """The same bone under a layer that flesh(x, y, z) gives in mm for every place."""
    return stored | {"distance": stored["distance"] - np.asarray(flesh(*points(stored)), np.float32)}


def in_front(stored, gap, floor):
    """The space from gap mm behind the rear face of a bone forward, above the height floor. Muscles end there."""
    d, s = stored["distance"], stored["spacing"]
    x, _, z = points(stored)
    met = (d < 0).any(0)
    first = np.maximum(np.argmax(d < 0, axis=0), 1)
    a, b = (np.take_along_axis(d, (first - i)[None], 0)[0] for i in (1, 0))
    face = stored["origin"][0] + s * (first - a / np.minimum(b - a, -1e-3) - 1)
    # Where no bone lies in the way there is no limit. The limit changes softly at the edge of the bone.
    weight = gaussian_filter(met.astype(float), 2)
    face = gaussian_filter(np.where(met, face, 0), 2) / np.maximum(weight, 1e-6)
    face = np.where(met, face, stored["origin"][0] + s * len(d))
    slope = np.sqrt(1 + sum(g * g for g in np.gradient(np.where(met, face, np.nan), s)))
    slope = np.nan_to_num(slope, nan=1.0)
    beyond = (face[None] - gap - x) / slope[None]
    return stored | {"distance": np.maximum(beyond, floor - z).astype(np.float32)}


def cut(stored, point, normal, where=None):
    """The same bone without what lies beyond a plane, only in the region where(x, y, z) if that is given."""
    x, y, z = points(stored)
    beyond = (x - point[0]) * normal[0] + (y - point[1]) * normal[1] + (z - point[2]) * normal[2]
    trimmed = np.maximum(stored["distance"], beyond)
    if where is not None:
        trimmed = np.where(where(x, y, z), trimmed, stored["distance"])
    return stored | {"distance": trimmed.astype(np.float32)}


def bent(stored, source):
    """The same bone bent. source(x, y, z) tells from which place of the old shape each new place comes."""
    x, y, z = points(stored)
    places = zip(np.broadcast_arrays(*source(x, y, z)), stored["origin"], stored["distance"].shape)
    at = [np.clip((p - o) / stored["spacing"], 0, n - 1) for p, o, n in places]
    return stored | {"distance": map_coordinates(stored["distance"], at, order=1, output=np.float32)}


def swing(x, y, z):
    """How far a place moves when the cheek horns swing in, 1 at their ends and 0 on the rest of the skull."""
    return step(-z, -378, -78) * step(np.abs(y), 250, 450) * step(x, -1075, -1015) * step(-x, 645, 745)


def swung(stored, inward, down):
    """The skull with the lower ends of its cheek horns moved inward and down by so many mm at most.

    In the four other skulls that were compared the cheek horns do not stand as wide as in the scanned one.
    """

    def source(x, y, z):
        a, b = y, z
        for _ in range(6):
            share = swing(x, a, b)
            a, b = y + np.sign(y) * inward * share, z + down * share
        return x, a, b

    return bent(stored, source)


def _fitted(values, known, blur):
    """A map smoothed by fitting a small plane round each of its points, so that it keeps its slope up to its edge.

    The map covers the left half and is mirrored for the fit, so that nothing creases on the midline.
    """

    def mean(a):
        wide = np.concatenate([a[:0:-1], a])
        return gaussian_filter(wide, blur, mode="nearest")[len(a) - 1 :]

    def odd(a):
        wide = np.concatenate([-a[:0:-1], a])
        return gaussian_filter(wide, blur, mode="nearest")[len(a) - 1 :]

    i, k = np.meshgrid(*(np.arange(n, dtype=float) for n in values.shape), indexing="ij")
    w = known.astype(float) + 1e-9
    v = np.where(known, values, 0.0)
    total = mean(w)
    a, b, c = odd(w * i) / total - i, mean(w * k) / total - k, mean(w * v) / total
    aa = mean(w * i * i) / total - 2 * i * odd(w * i) / total + i * i
    bb = mean(w * k * k) / total - 2 * k * mean(w * k) / total + k * k
    ab = odd(w * i * k) / total - k * odd(w * i) / total - i * mean(w * k) / total + i * k
    av, bv = odd(w * i * v) / total - i * c, mean(w * k * v) / total - k * c
    rows = np.stack([np.stack([1 + 0 * a, a, b], -1), np.stack([a, aa, ab], -1), np.stack([b, ab, bb], -1)], -2)
    rows[..., 1, 1] += 0.02 * blur**2
    rows[..., 2, 2] += 0.02 * blur**2
    return np.linalg.solve(rows, np.stack([c, av, bv], -1)[..., None])[..., 0, 0]


def evened(stored, scan, view, center, blur, edge_blur, thinnest, thickest, over, cover, tent, share):
    """The skull with an even frill made from the scan. Seams, pits and repairs do not show through the living skin.

    Seen from view degrees above the level line in front, no part of the frill hides another. Its upper and lower surface
    and its outline are therefore smoothed as maps, over blur and edge_blur mm. share(across, up) tells where in this
    view the smooth frill replaces the scanned one: 1 there and 0 on the rest of the skull. The smooth surfaces rest on
    the bumps of the bone: they lie over times the mean height of the bumps above the middle of the bone's surface. Where
    less than cover mm is left over a bump, they rise to it from tent mm around.
    """
    s, a = stored["spacing"], np.deg2rad(view)
    look, up = np.array((np.cos(a), 0, np.sin(a))), np.array((-np.sin(a), 0, np.cos(a)))
    across, height, deep = s * np.arange(125), s * np.arange(-95, 140), np.arange(560.0, -560, -4)
    grid = np.meshgrid(across, height, deep, indexing="ij", sparse=True)
    place = [center[i] + grid[1] * up[i] + grid[2] * look[i] + (grid[0] if i == 1 else 0) for i in range(3)]
    at = np.broadcast_arrays(*((p - o) / s for p, o in zip(place, scan["origin"])))
    solid = map_coordinates(scan["distance"], at, order=1, cval=99.0, output=np.float32) < 0
    known = solid.any(-1)
    first = solid.argmax(-1)
    behind = ~solid & (np.arange(len(deep)) > first[..., None])
    last = np.where(behind.any(-1), behind.argmax(-1), len(deep) - 1)

    def resting(surface):
        smooth = _fitted(surface, known, blur / s)
        smooth = smooth + over * _fitted(np.maximum(surface - smooth, 0), known, blur / s)
        # Where a bump still stands out, the skin rises to it from far around, like a tent.
        out = np.where(known, np.maximum(surface + cover - smooth, 0), 0)
        return smooth + gaussian_filter(maximum_filter(out, footprint=near), 0.45 * tent / s)

    near = np.hypot(*np.mgrid[-(tent // s) : tent // s + 1, -(tent // s) : tent // s + 1]) <= tent / s

    top = resting(deep[first])
    low = -resting(-np.maximum(deep[last], deep[first] - thickest))
    thick = np.maximum(top - low, thinnest)
    wide = np.concatenate([known[:0:-1], known])
    edge = s * (distance_transform_edt(~wide) - distance_transform_edt(wide))
    edge = gaussian_filter(edge, edge_blur / s)[len(across) - 1 :]
    slope = np.sqrt(1 + sum(g * g for g in np.gradient(top, s)))

    x, y, z = np.broadcast_arrays(*points(stored))
    region = x[:, 0, 0] < -880
    x, y, z = x[region] - center[0], np.abs(y[region]), z[region] - center[2]
    rise, far = x * up[0] + z * up[2], x * look[0] + z * look[2]
    where = [y / s, (rise - height[0]) / s]
    top, thick, slope, edge = (map_coordinates(m, where, order=1, mode="nearest") for m in (top, thick, slope, edge))
    even = np.maximum(np.maximum(far - top, top - thick - far) / slope, edge)
    out = stored["distance"].copy()
    part = share(y, rise)
    out[region] = out[region] * (1 - part) + even * part
    # The skin still lies over the few bumps that would break through it otherwise, and softens them.
    bump, soft = gaussian_filter(scan["distance"], 13 / s) + 0.7 * cover, 16
    out = np.minimum(out, bump) - np.maximum(soft - np.abs(out - bump), 0) ** 2 / (4 * soft)
    return stored | {"distance": out.astype(np.float32)}


def _from_outline(stored, outline):
    """Distance in mm of every place to a closed outline in side view, given as (x, z) points. Negative inside."""
    x, _, z = points(stored)
    a = np.asarray(outline, float)
    b = np.roll(a, -1, axis=0)
    px, pz = np.broadcast_arrays(x[:, 0, :], z[0, 0, :][None])
    inside, near = np.zeros(px.shape, bool), np.full(px.shape, np.inf)
    for (ax, az), (bx, bz) in zip(a, b):
        dx, dz = bx - ax, bz - az
        t = np.clip(((px - ax) * dx + (pz - az) * dz) / (dx * dx + dz * dz), 0, 1)
        near = np.minimum(near, np.hypot(px - ax - t * dx, pz - az - t * dz))
        crosses = (az > pz) != (bz > pz)
        inside ^= crosses & (px < ax + (pz - az) * dx / (dz if dz else 1e-9))
    return np.where(inside, -near, near)[:, None, :]


def outlined(stored, outline, round=0.0):
    """The part of a bone that lies inside a closed outline in side view."""
    edge = _from_outline(stored, outline) - round
    return stored | {"distance": np.maximum(stored["distance"], edge).astype(np.float32)}


def ending(stored, outline, roll=0.0):
    """Skin on a bone up to a closed outline in side view, inside which the bone wears horn.

    Along the edge of the horn the skin swells by roll mm, one number or one for each place. Then it dives steeply under
    the horn and ends there. So the two surfaces cross in a clean line.
    """
    edge = _from_outline(stored, outline)
    swell = roll * np.exp(-(((edge - 8) / 15) ** 2))
    dive = 21 * (1 - step(edge, -10, 3))
    return stored | {"distance": np.maximum(stored["distance"] - swell + dive, -edge - 24).astype(np.float32)}


def prism(outline, low, high, spacing=6.0):
    """A closed outline in side view drawn out sideways: a block for cutting."""
    shape = np.ceil((np.array(high, float) - low) / spacing).astype(int) + 1
    empty = {"distance": np.zeros(shape, np.float32), "origin": np.array(low, float), "spacing": spacing, "half": True}
    return empty | {"distance": np.broadcast_to(_from_outline(empty, outline), shape).astype(np.float32)}


def sampled(field, low, high, spacing, half=True):
    """A finished field, or only its left half, as a stored grid."""
    low = np.array([low[0], 0 if half else low[1], low[2]], float)
    axes = [np.arange(a, b + spacing / 2, spacing) for a, b in zip(low, high)]
    grid = np.stack(np.meshgrid(*axes, indexing="ij"), -1)
    distance = field(grid.reshape(-1, 3)).reshape(grid.shape[:3]).astype(np.float32)
    return {"distance": distance, "origin": low, "spacing": spacing, "half": half}


def _away(distance, spacing):
    """The true distance in mm to the surface for all places outside a body, from distances that hold only near it."""
    far, near = distance_transform_edt(distance > 0, return_indices=True)
    return spacing * far.astype(np.float32) + distance[tuple(near)]


def closed(stored, reach):
    """The body with every hollow filled that a ball of radius reach cannot enter."""
    d, s, n = stored["distance"], stored["spacing"], int(reach / stored["spacing"]) + 3
    mirrored = d[:, :0:-1] if stored["half"] else d[:, :0]
    grown = _away(np.pad(np.concatenate([mirrored, d], 1), n, mode="edge"), s) - reach
    return (reach - _away(-grown, s))[n:-n, n + mirrored.shape[1] : -n, n:-n]


def softened(stored, blur):
    """The bone with its small bumps and seams smoothed away. blur(x, y, z) is 0 to 1; 1 means a blur of 11 mm."""
    d, s, margin = stored["distance"], stored["spacing"], 8
    zero = int(round(-stored["origin"][1] / s))  # The row on the midline.
    wide = np.concatenate([d[:, zero + margin : zero : -1], d[:, zero:]], axis=1)
    smooth = gaussian_filter(wide, 11 / s, mode="nearest")[:, margin - zero :]
    share = np.asarray(blur(*points(stored)), np.float32)
    return stored | {"distance": d + (smooth - d) * share}
