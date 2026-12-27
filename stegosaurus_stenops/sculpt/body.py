"""Trunk, neck and tail: the core of the body, on which the muscles lie.

The evidence gives upright cuts through the body. They tell how much flesh there is, not how it is formed. The muscles of
the trunk swell from the core. It stays under the cuts by as much as these swells and all that lies on it add to it.
"""

from functools import cache

import numpy as np
from scipy.interpolate import PchipInterpolator, RegularGridInterpolator
from scipy.ndimage import distance_transform_edt, gaussian_filter1d
from scipy.spatial import cKDTree

from adult import SPEC
from sculptkit import mesh, surface

#: Places round one half of a cut, from the middle of the back to the middle of the belly, and mm between two cuts.
AROUND, STEP = 97, 10.0
#: Mm between two points of the grid that holds the core, and how far from its skin the distances there are true. No blend
#: may reach farther.
GRID, REACH = 12.0, 90.0


@cache
def cuts():
    """The left half of the skin of the stations as rows of places: x, and for each x the y and z of AROUND places.

    The corners that bones make in the cuts are rounded, along the skin and from cut to cut.
    """
    c = SPEC["stations"]
    heights, share = np.array(c["heights"], float), np.linspace(0, 1, AROUND)
    halves = np.array(c["half_widths"], float)
    # The neck runs on into the head, in the form of its last cut.
    more = np.array(SPEC["core"]["into_the_head"], float)
    halves = np.vstack([halves, halves[-1] / halves[-1].max() * more[:, 3:]])
    x, bottom, top = np.vstack([np.array(c["rows"], float)[:, :3], more[:, :3]]).T
    lines, fine = [], 400
    for low, high, half in zip(bottom, top, halves):
        # From the back down to the belly, both ends on the midline.
        y, z = np.array([0, *half[::-1], 0]), high - (high - low) * np.array([0, *(1 - heights[::-1]), 1])
        way = np.concatenate([[0], np.cumsum(np.hypot(np.diff(y), np.diff(z)))])
        even = np.linspace(0, way[-1], fine)
        y, z = np.interp(even, way, y), np.interp(even, way, z)
        # The other half goes on at both ends, or the midline would get an edge.
        soft, own = min(24.0, 0.05 * way[-1]) / (way[-1] / (fine - 1)), slice(fine - 1, 2 * fine - 1)
        y = gaussian_filter1d(np.concatenate([-y[:0:-1], y, -y[-2::-1]]), soft)[own]
        z = gaussian_filter1d(np.concatenate([z[:0:-1], z, z[-2::-1]]), soft)[own]
        # Rounding takes a little off every side. The cut gets its height and its width back.
        y, z = y * half.max() / y.max(), low + (z - z[-1]) * (high - low) / (z[0] - z[-1])
        lines.append(np.column_stack([np.interp(share, even / way[-1], y), np.interp(share, even / way[-1], z)]))
    at = np.arange(x[0], x[-1] + 0.5 * STEP, STEP)
    lines = PchipInterpolator(x, np.array(lines))(at)
    soft = gaussian_filter1d(lines, 30 / STEP, axis=0, mode="nearest")
    ends = np.clip(np.minimum(at - at[0], at[-1] - at) / 90, 0, 1)[:, None, None]  # Else the thin tip would shrink.
    return at, lines + ends * (soft - lines)


def place(x, share):
    """Places on the skin of the stations: at x, and at a share of the way from the back to the belly."""
    at, lines = cuts()
    look = RegularGridInterpolator((at, np.linspace(0, 1, AROUND)), lines, bounds_error=False, fill_value=None)
    x, share = np.broadcast_arrays(np.asarray(x, float), np.asarray(share, float))
    return np.concatenate([x[..., None], look(np.stack([x, share], -1))], -1)


def _row(at, lines, x):
    """The places of a cut between two others."""
    i = np.clip(np.searchsorted(at, x), 1, len(at) - 1)
    part = (x - at[i - 1]) / (at[i] - at[i - 1])
    return (1 - part) * lines[i - 1] + part * lines[i]


def _under(at, share):
    """How many mm the core lies under the stations."""
    c = SPEC["core"]
    look = RegularGridInterpolator((c["x"], c["share"]), np.array(c["under"], float), method="linear")
    x, share = np.meshgrid(np.clip(at, c["x"][0], c["x"][-1]), share, indexing="ij")
    return gaussian_filter1d(gaussian_filter1d(look(np.stack([x, share], -1)), 6, axis=0), 5, axis=1)


def _swells(p):
    """How many mm the muscles of the trunk raise its skin, and the furrows between them lower it.

    Each has a line of places on the left side, how far to both sides it reaches there, and how high it stands.
    """
    out, near = np.zeros(len(p)), cKDTree(p)
    for c in SPEC["core"]["swells"].values():
        line = np.array(c["line"], float)
        share = np.linspace(0, len(line) - 1, 8 * len(line) - 7)
        fine = [np.interp(share, np.arange(len(line)), row) for row in (*line.T, c["wide"], c["rise"])]
        soft = gaussian_filter1d(np.array(fine), 3, axis=1, mode="nearest")
        line = p[near.query(soft[:3].T)[1]]  # The skin itself decides how far out the line lies.
        line[:, 1:] = gaussian_filter1d(line[:, 1:], 2, axis=0, mode="nearest")
        away, along = surface.from_segments(p, line[:-1], line[1:])
        which = away.argmin(1)
        row, index = which + along[np.arange(len(p)), which], np.arange(len(line))
        wide, rise = (np.interp(row, index, k) for k in soft[3:])
        out += rise * np.exp(-((away.min(1) / wide) ** 2))
    return out


@cache
def core_mesh():
    """The skin of the core as a closed mesh, both sides."""
    at, lines = cuts()
    # The round tip of the tail reaches as far behind its last place as it is thick there.
    tip = SPEC["core"]["tail_tip"]
    first = tip["path"][-1][0] + 0.2 * tip["radii"][-1]
    at, lines = np.append(first, at[at > first]), np.vstack([_row(at, lines, first)[None], lines[at > first]])
    share = np.linspace(0, 1, AROUND)
    p = np.concatenate([np.broadcast_to(at[:, None, None], (len(at), AROUND, 1)), lines], -1)
    along, round_ = np.gradient(p, axis=0), np.gradient(p, axis=1)
    normal = np.cross(along, round_)  # Outward.
    normal[:, [0, -1], 1] = 0
    normal /= np.maximum(np.linalg.norm(normal, axis=-1, keepdims=True), 1e-9)
    p = p + (_swells(p.reshape(-1, 3)).reshape(p.shape[:2]) - _under(at, share))[..., None] * normal
    whole = np.concatenate([p, (p * (1, -1, 1))[:, -2:0:-1]], 1)
    rows, count = whole.shape[:2]
    n = np.arange(rows * count).reshape(rows, count)
    beside = np.roll(n, -1, 1)
    f = np.concatenate(
        [np.stack([n[:-1], beside[:-1], n[1:]], -1), np.stack([beside[:-1], beside[1:], n[1:]], -1)]
    ).reshape(-1, 3)
    v = np.vstack([whole.reshape(-1, 3), whole[0].mean(0), whole[-1].mean(0)])
    f = np.vstack(
        [
            f,
            np.stack([beside[0], n[0], np.full(count, rows * count)], -1),
            np.stack([n[-1], beside[-1], np.full(count, rows * count + 1)], -1),
        ]
    )
    volume = np.einsum("ij,ij->", v[f[:, 0]], np.cross(v[f[:, 1]], v[f[:, 2]]))
    return v, f if volume > 0 else f[:, ::-1]


@cache
def core():
    """The core as a stored distance grid: the grid and its lowest corner."""
    v, f = core_mesh()
    low = np.array([np.floor((v[:, 0].min() - REACH) / GRID), 0, np.floor((v[:, 2].min() - REACH) / GRID)]) * GRID
    count = np.ceil((v.max(0) + REACH - low) / GRID).astype(int) + 1
    v, f = v / GRID, f[(v[f][:, :, 1] > -GRID).any(1)]
    marked = np.zeros(count, bool)
    corners = np.round(v[f].mean(1) - low / GRID).astype(int)
    corners[:, 1] = np.abs(corners[:, 1])
    marked[tuple(np.clip(corners, 0, count - 1).T)] = True
    away = distance_transform_edt(~marked)
    near = np.flatnonzero(away.ravel() * GRID <= REACH)
    out = np.empty(count, np.float32)
    grid = np.stack(np.unravel_index(near, count), 1) * GRID + low
    out.ravel()[near] = mesh.Solid(v * GRID, f, 8.0)(grid)
    # A place far from the skin is as much inside or outside as the nearest one that is known.
    _, index = distance_transform_edt(away * GRID > REACH, return_indices=True)
    sign = np.sign(out[tuple(index)])
    out = np.where(away * GRID > REACH, sign * GRID * away, out).astype(np.float32)
    return np.concatenate([out[:, :0:-1], out], 1), low - (0, GRID * (count[1] - 1), 0)


def add(f):
    f.volume(*core(), GRID, blend=0, side=1)
    tip = SPEC["core"]["tail_tip"]
    f.tube(tip["path"], tip["radii"], blend=tip["blend"])
