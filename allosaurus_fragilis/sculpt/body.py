"""The core of the body: tail, trunk, neck and head in one skin, without limbs, crests and muscles.

Tail, trunk and neck come from upright cuts, the stations of adult.json. The head comes from cuts of its own, which
stand square to the upper row of teeth. Both are lines of places round the left half of the body, from the middle of the
back to the middle of the belly. One skin runs through all of them, so nothing marks the place where the head begins.
"""

from functools import cache

import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import distance_transform_edt, gaussian_filter1d

from adult import SPEC, head_frame
from sculptkit import mesh
from sculptkit.surface import step

#: How many steps there are on the five lines of a cut through the head: roof, side, lip, jaw and throat.
STEPS = 26, 60, 16, 46, 22
#: Mm between two cuts through tail and trunk, and through the neck where it meets the head.
STEP, CLOSE = 12.0, 4.5
#: The cuts through the head stand closer toward the round snout: they are even in the square root of the distance to a
#: place just ahead of it.
SNOUT, ROOT = 1.5, 0.08
#: Over this stretch in mm of the animal the outline of the neck takes on that of the head.
BECOMES = 1900.0, 2185.0
#: The body is stored on a coarse grid and the head on a fine one: mm between the places of a grid, and how far from the
#: skin its distances are true. No blend may reach farther.
GRID, TRUE_TO = {"body": 12.0, "head": 4.0}, {"body": 130.0, "head": 44.0}
#: The grid of the head begins at this x of the animal, and that of the body ends at this x of the head.
HEAD_FROM, BODY_TO = 2010.0, 40.0


def _even(line, steps):
    """So many equal steps along a line of places."""
    line = np.array(line, float)
    way = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
    keep = np.concatenate([[True], np.diff(way) > 1e-9])
    at = np.linspace(0, way[-1], steps + 1)
    return np.column_stack([np.interp(at, way[keep], line[keep, k]) for k in range(2)])


def _rounded(rows, soft):
    """Rows of places without the corners between their straight pieces. Both ends lie on the midline and stay there."""
    y, z = np.moveaxis(rows, -1, 0)
    n = rows.shape[1]
    y = np.concatenate([-y[:, :0:-1], y, -y[:, -2::-1]], 1)
    z = np.concatenate([z[:, :0:-1], z, z[:, -2::-1]], 1)
    own = slice(n - 1, 2 * n - 1)
    y, z = (gaussian_filter1d(k, soft, axis=1)[:, own] for k in (y, z))
    # Rounding takes a little off every side. Each cut gets its height and its width back.
    y *= (rows[..., 0].max(1) / np.maximum(y.max(1), 1e-6))[:, None]
    top, low = rows[:, :1, 1], rows[:, -1:, 1]
    z = low + (z - z[:, -1:]) * (top - low) / (z[:, :1] - z[:, -1:])
    return np.stack([y, z], -1)


@cache
def head_cuts():
    """The skin of the head in its own frame: x from the snout backward, and for each the y and z of the same places."""
    rows = SPEC["head"]["cuts"]
    x = np.array([row["x"] for row in rows], float)
    lines = []
    for row in rows:
        parts = [_even(row[name], steps) for name, steps in zip(("roof", "side", "lip", "jaw", "throat"), STEPS)]
        lines.append(np.vstack([parts[0], *(part[1:] for part in parts[1:])]))
    lines = _rounded(np.array(lines), 1.6)
    root = np.sqrt(x[0] + SNOUT - x)
    at = np.arange(root[0], root[-1], ROOT)
    lines = PchipInterpolator(root, lines)(at)
    soft = gaussian_filter1d(lines, 3.2, axis=0, mode="nearest")
    ends = np.clip((at - at[0]) / 1.2, 0, 1)[:, None, None]  # Else the round snout would shrink.
    return x[0] + SNOUT - at**2, lines + ends * (soft - lines)


def _outline(x, half, widest, top, bottom):
    """The left half of an upright cut through tail, trunk or neck, y and z of many places."""
    c = SPEC["stations"]
    a = np.linspace(0, np.pi, 721)
    u = np.sign(np.cos(a)) * np.abs(np.cos(a)) ** (2 / c["exponent"])
    y, z = half * np.sin(a) ** (2 / c["exponent"]), widest + u * np.where(u > 0, top - widest, widest - bottom)
    # The spines carry a blunt ridge, and the boot of the pubis a keel.
    for name, way, power in (("ridge", 1, 1.5), ("keel", -1, 1.9)):
        ends = c[name]
        share = np.interp(x, *np.array(ends["where"], float).T) * ends["narrower"]
        y *= 1 - share * np.clip((way * u - ends["from"]) / (1 - ends["from"]), 0, 1) ** power
    return np.column_stack([y, z])


def _neck_and_trunk(last):
    """Rows of places through tail, trunk and neck. last is the rearmost cut of the head, to which the neck leads."""
    rows = np.array(SPEC["stations"]["rows"], float)
    end = [last[:, 0].mean(), last[:, 2].max(), last[:, 2].min(), last[:, 1].max(), last[last[:, 1].argmax(), 2]]
    rows = np.vstack([rows[rows[:, 0] < end[0] - 30], end])
    x = [rows[0, 0]]
    while x[-1] < end[0]:
        x.append(x[-1] + np.interp(x[-1], BECOMES, (STEP, CLOSE)))
    x = np.array(x[:-1])
    top, bottom, half, widest = PchipInterpolator(rows[:, 0], rows[:, 1:])(x).T
    at, beside, below = np.array(SPEC["stations"]["under_the_muscles"], float).T
    half, bottom = half - np.interp(x, at, beside), bottom + np.interp(x, at, below)
    # Each place round a cut has the same share of the way as on the last cut of the head.
    marks = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(last[:, 1:], axis=0), axis=1))])
    marks /= marks[-1]
    level = (last[:, 2] - end[2]) / (end[1] - end[2])
    out = []
    for i, share in enumerate(step(x, *BECOMES)):
        line = _outline(x[i], half[i], widest[i], top[i], bottom[i])
        way = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
        line = np.column_stack([np.interp(marks * way[-1], way, line[:, k]) for k in range(2)])
        like = np.column_stack([last[:, 1] / end[3] * half[i], bottom[i] + level * (top[i] - bottom[i])])
        lean = share * (last[:, 0] - end[0])  # The head's cuts lean by the few degrees that its snout points down.
        out.append(np.column_stack([x[i] + lean, line + share * (like - line)]))
    return np.array(out)


@cache
def cuts():
    """The skin of the whole core as rows of places in mm of the animal, from the tail to the snout."""
    x, lines = head_cuts()
    head = head_frame()(np.concatenate([np.broadcast_to(x[:, None, None], (*lines.shape[:2], 1)), lines], -1))[::-1]
    rows = _neck_and_trunk(head[0])
    whole, near = np.concatenate([rows, head]), len(rows)
    # Even out the cuts, most where the neck becomes the head. The thin tip of the tail and the snout keep their form.
    index = np.arange(len(whole))
    for soft, share in (
        (2.6, np.clip(index / 12, 0, 1) * np.clip((near + 60 - index) / 40, 0, 1)),
        (5.0, step(index, near - 40, near - 8) * (1 - step(index, near + 2, near + 24))),
    ):
        whole = whole + share[:, None, None] * (gaussian_filter1d(whole, soft, axis=0, mode="nearest") - whole)
    return whole


def closed(rows):
    """A closed mesh through rows of places on the left half, with their mirror images."""
    whole = np.concatenate([rows, (rows * (1, -1, 1))[:, -2:0:-1]], 1)
    count, around = whole.shape[:2]
    n = np.arange(count * around).reshape(count, around)
    beside = np.roll(n, -1, 1)
    f = [np.stack([n[:-1], beside[:-1], n[1:]], -1), np.stack([beside[:-1], beside[1:], n[1:]], -1)]
    f = np.concatenate([part.reshape(-1, 3) for part in f])
    v = np.vstack([whole.reshape(-1, 3), whole[0].mean(0), whole[-1].mean(0)])
    ends = np.full(around, count * around)
    f = np.vstack([f, np.stack([beside[0], n[0], ends], -1), np.stack([n[-1], beside[-1], ends + 1], -1)])
    inside_out = np.einsum("ij,ij->", v[f[:, 0]], np.cross(v[f[:, 1]], v[f[:, 2]])) < 0
    return v, f[:, ::-1] if inside_out else f


class Edged(mesh.Solid):
    """The distance to a closed mesh with edges. Beside a sharp edge the nearest place may belong to its other side and
    would take what lies outside for inside. So of several near places the one counts that a point stands most square
    to."""

    def __call__(self, points):
        away, near = self.tree.query(points, k=8, workers=2)
        along = ((points[:, None] - self.places[near]) * self.normals[near]).sum(-1)
        close = away < away[:, :1] + 1.5 * self.apart
        best = np.where(close, np.abs(along) / np.maximum(away, 1e-9), -1).argmax(1)[:, None]
        away, along = away[:, 0], np.take_along_axis(along, best, 1)[:, 0]
        return np.where(along < 0, -1.0, 1.0) * np.maximum(np.minimum(np.abs(along), away), away - self.apart)


def stored(v, f, low, high, grid, reach):
    """The distance to a closed mesh on a grid between two corners: the grid and its lowest corner. Its left half is
    worked out and mirrored."""
    low = np.array([np.floor(low[0] / grid), 0, np.floor(low[2] / grid)]) * grid
    count = np.ceil((np.asarray(high) - low) / grid).astype(int) + 1
    marked = np.zeros(count, bool)
    corners = np.round((v[f].mean(1) - low) / grid).astype(int)
    corners[:, 1] = np.abs(corners[:, 1])
    marked[tuple(corners[((corners >= 0) & (corners < count)).all(1)].T)] = True
    away = distance_transform_edt(~marked)
    near = np.flatnonzero(away.ravel() * grid <= reach)
    places = np.stack(np.unravel_index(near, count), 1) * grid + low
    out = np.empty(count, np.float32)
    out.ravel()[near] = Edged(v, f[(v[f][:, :, 1] > -3 * grid).any(1)], 0.6 * grid)(places)
    # A place far from the skin is as much inside or outside as the nearest one that is known.
    far = away * grid > reach
    _, index = distance_transform_edt(far, return_indices=True)
    out = np.where(far, np.sign(out[tuple(index)]) * grid * away, out).astype(np.float32)
    return np.concatenate([out[:, :0:-1], out], 1), low - (0, grid * (count[1] - 1), 0)


@cache
def grids():
    """The core as two stored grids of distances, a coarse one of the body and a fine one of the head."""
    rows = cuts()
    middle, made = rows.mean(1), {}
    to = np.flatnonzero(head_frame().back(middle)[:, 0] < BODY_TO)[-1]
    for name, part in (("body", rows[:to]), ("head", rows[middle[:, 0] > HEAD_FROM])):
        v, f = closed(part)
        reach = TRUE_TO[name]
        low, high = v.min(0) - reach, v.max(0) + reach
        if name == "head":  # Its own rear end lies hidden in the neck and must not show in the grid.
            low[0] = HEAD_FROM + 60
        made[name] = (*stored(v, f, low, high, GRID[name], reach), GRID[name])
    return made


def add(f):
    """Lay the core on the field. Both grids hold the same skin where they meet, so nothing has to blend."""
    for grid, low, spacing in grids().values():
        f.volume(grid, low, spacing, blend=0, side=1)


def add_head(f):
    """Lay only the head on the field, with the part of the neck behind it."""
    f.volume(*grids()["head"], blend=0, side=1)


def kept(f, low, high, spacing):
    """The distances of a field on a grid between two corners: the grid and its lowest corner. Near the skin each place
    is worked out, far from it only every fourth one. The left half is mirrored."""
    ratio, low = 4, np.array(low, float)
    blocks = np.ceil((np.array(high) - low) / (ratio * spacing)).astype(int)
    grid = np.moveaxis(np.indices(blocks + 1), 0, -1) * ratio * spacing + low
    rough = f(grid.reshape(-1, 3)).reshape(blocks + 1).astype(np.float32)
    near = np.zeros(blocks, bool)
    for shift in np.ndindex(2, 2, 2):
        near |= np.abs(rough[tuple(slice(s, n + s) for s, n in zip(shift, blocks))]) < 1.7 * ratio * spacing
    out = rough
    for axis in range(3):
        out = np.repeat(out, ratio, axis)[
            tuple(slice(0, blocks[k] * ratio + 1) if k == axis else slice(None) for k in range(3))
        ]
    wanted = np.zeros(blocks * ratio + 1, bool)
    for shift in np.ndindex(2, 2, 2):  # Every place in a block near the skin, and those on its far sides.
        part = near
        for axis in range(3):
            part = np.repeat(part, ratio, axis)
        wanted[tuple(slice(s, s + n * ratio) for s, n in zip(shift, blocks))] |= part
    index = np.argwhere(wanted)
    out[wanted] = f(low + spacing * index)
    return np.concatenate([out[:, :0:-1], out], 1), low * (1, -1, 1) - (0, spacing * (out.shape[1] - 1), 0)
