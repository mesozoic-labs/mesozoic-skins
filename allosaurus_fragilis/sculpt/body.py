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

#: How many steps there are on the five lines of a cut through the head: roof, side, lip, jaw and throat.
STEPS = 26, 60, 16, 46, 22
AROUND = sum(STEPS) + 1
#: Mm between two cuts through the body, and how the cuts through the head stand closer toward the round snout: they are
#: even in the square root of the distance to a place just ahead of it.
STEP, SNOUT, ROOT = 12.0, 1.5, 0.08
#: The body is stored on a coarse grid and the head on a fine one: mm between the places of a grid, and how far from the
#: skin its distances are true. No blend may reach farther.
GRID, REACH = {"body": 12.0, "head": 4.0}, {"body": 130.0, "head": 44.0}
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
    """The skin of the head in its own frame: x from the snout backward, and for each the y and z of AROUND places."""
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


def _marks():
    """Which share of the way round the last cut of the head each of its AROUND places has. The neck takes them over."""
    lines = head_cuts()[1][-1]
    way = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(lines, axis=0), axis=1))])
    return way / way[-1]


def _upright(row, marks):
    """The left half of an upright cut through tail, trunk or neck, from its row of the stations."""
    x, top, bottom, half, widest = row
    c = SPEC["stations"]
    a = np.linspace(0, np.pi, 721)
    power, u = 2 / c["exponent"], np.sign(np.cos(a)) * np.abs(np.cos(a)) ** (2 / c["exponent"])
    y, z = half * np.sin(a) ** power, widest + u * np.where(u > 0, top - widest, widest - bottom)
    # The spines carry a blunt ridge, so the uppermost quarter is narrower.
    ridge, keel = c["ridge"], c["keel"]
    share = np.interp(x, *np.array(ridge["where"], float).T)
    y *= 1 - share * ridge["narrower"] * np.clip((u - ridge["from"]) / (1 - ridge["from"]), 0, 1) ** 1.5
    share = np.interp(x, *np.array(keel["where"], float).T)
    y *= 1 - share * keel["narrower"] * np.clip((-u - keel["from"]) / (1 - keel["from"]), 0, 1) ** 1.2
    way = np.concatenate([[0], np.cumsum(np.hypot(np.diff(y), np.diff(z)))])
    return np.column_stack([np.interp(marks * way[-1], way, y), np.interp(marks * way[-1], way, z)])


@cache
def cuts():
    """The skin of the whole core as rows of places in mm of the animal, from the tail to the snout. The second value
    tells how many rows belong to tail, trunk and neck."""
    skull, marks = head_frame(), _marks()
    x, lines = head_cuts()
    head = skull(np.concatenate([np.broadcast_to(x[:, None, None], (*lines.shape[:2], 1)), lines], -1))[::-1]
    rows = np.array(SPEC["stations"]["rows"], float)
    body = np.array([_upright(row, marks) for row in rows])
    body = np.concatenate([np.broadcast_to(rows[:, :1, None], (*body.shape[:2], 1)), body], -1)
    # The neck runs on into the head: the first cuts of the head follow as if they were cuts of the neck.
    more = head[:: len(head) // 24][:4]
    keys = np.concatenate([body, more])
    way = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(keys.mean(1), axis=0), axis=1))])
    last = way[len(body)]
    at = np.linspace(0, last, int(last / STEP) + 1)[:-1]
    fine = PchipInterpolator(way, keys)(at)
    whole = np.concatenate([fine, head])
    # Even out the cuts, most where the neck becomes the head. The thin tip of the tail and the snout keep their form.
    soft = gaussian_filter1d(whole, 2.6, axis=0, mode="nearest")
    index = np.arange(len(whole))
    ends = np.clip(index / 12, 0, 1) * np.clip((len(fine) + 10 - index) / 10, 0, 1)
    return whole + ends[:, None, None] * (soft - whole), len(fine)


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
    out.ravel()[near] = mesh.Solid(v, f[(v[f][:, :, 1] > -grid).any(1)], 0.6 * grid)(places)
    # A place far from the skin is as much inside or outside as the nearest one that is known.
    far = away * grid > reach
    _, index = distance_transform_edt(far, return_indices=True)
    out = np.where(far, np.sign(out[tuple(index)]) * grid * away, out).astype(np.float32)
    return np.concatenate([out[:, :0:-1], out], 1), low - (0, grid * (count[1] - 1), 0)


@cache
def grids():
    """The core as two stored grids of distances, a coarse one of the body and a fine one of the head."""
    rows, count = cuts()
    middle, made = rows.mean(1), {}
    to = np.flatnonzero(head_frame().back(middle)[:, 0] < BODY_TO)[-1]
    for name, part in (("body", rows[:to]), ("head", rows[middle[:, 0] > HEAD_FROM])):
        v, f = closed(part)
        reach = REACH[name]
        low, high = v.min(0) - reach, v.max(0) + reach
        if name == "head":  # Its own rear end lies hidden in the neck and must not show in the grid.
            low[0] = HEAD_FROM + 60
        made[name] = (*stored(v, f, low, high, GRID[name], reach), GRID[name])
    return made


def add(f):
    """Lay the core on the field. Both grids hold the same skin where they meet, so nothing has to blend."""
    for grid, low, spacing in grids().values():
        f.volume(grid, low, spacing, blend=0, side=1)
