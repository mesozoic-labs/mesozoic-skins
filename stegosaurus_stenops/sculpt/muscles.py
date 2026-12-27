"""The muscles that show through the skin, from origin to insertion, all on the left side. The kit mirrors them.

There are three kinds. A path is a round belly or the padded edge of a bone, with a radius at each place. A grid is a
broad sheet that spans freely from one bone to another: the places of its outside, row by row from its upper edge down
and in each row from the front to the back. A line is a band that lies on the body: the skin is looked for from there in
the direction out, half is half its width at each place, and rise how high its middle stands over the core there. Its
cross-section is a low arch that sinks in at both ends. Soft blends stand for skin and fat.
"""

import numpy as np
from scipy.interpolate import PchipInterpolator, make_interp_spline

from adult import entries

#: Places along a band and across it, and how far in mm from its line the skin is looked for.
ALONG, ACROSS, REACH = 13, np.linspace(-1, 1, 9), 500
#: The bands are layers of this thickness in mm. Their inner side stays inside the core.
THICK = 36.0


def _smooth(rows):
    """ALONG places on a smooth line through the given ones, at even distances. The first three columns are the place."""
    way = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(rows[:, :3], axis=0), axis=1))])
    at = np.linspace(0, way[-1], ALONG)
    line = make_interp_spline(way, rows[:, :3], k=min(3, len(rows) - 1))(at)
    return np.column_stack([line, PchipInterpolator(way, rows[:, 3:])(at)])


def _unit(a):
    return a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-9)


def _landed(base, places, out):
    """Places on the skin over the given ones. Beside the outline of a leg, where no skin lies over them, the nearest."""
    made = []
    for p in places:
        try:
            made.append(base.trace(p[None], out, reach=REACH)[0])
        except ValueError:
            made.append(base.project(p[None], rounds=12, limit=60)[0])
    return np.array(made)


def _band(f, base, c):
    """One muscle on the body. base is the field on which it lies, without the other muscles.

    Its outside dives into the body at its edges and ends, deeper than the blend reaches. Else a step would run round it.
    """
    out, blend = _unit(np.array(c["out"], float)), c["blend"]
    rows = _smooth(np.column_stack([c["line"], c["half"], c["rise"]]).astype(float))
    middle = _landed(base, rows[:, :3], out)
    normal = base.normal(middle)
    across = _unit(np.cross(normal, np.gradient(middle, axis=0)))
    grid = middle[:, None] + ACROSS[None, :, None] * rows[:, None, 3:4] * across[:, None]
    grid = base.project(grid.reshape(-1, 3), rounds=6, limit=60)
    ends = np.sin(np.pi * np.linspace(0, 1, ALONG)) ** 0.5
    full = ends[:, None] * (1 - np.abs(ACROSS) ** 2.0)
    high = full * (rows[:, 4:5] + blend) - blend
    grid += (high - THICK / 2).reshape(-1, 1) * base.normal(grid)
    f.sheet(grid.reshape(ALONG, len(ACROSS), 3), THICK, blend=blend, spacing=45)


def _skin(base, x, z, y):
    """How far out the skin of the body lies at places seen from the left, from y inward, and where it has flesh at all."""
    y = np.arange(y, 0, -6.0)
    x, z = (np.repeat(a[:, None], len(y), 1) for a in (x, z))
    inside = base(np.stack([x, np.broadcast_to(y, x.shape), z], -1).reshape(-1, 3)).reshape(x.shape) < 0
    return y[inside.argmax(1)], inside.any(1)


def _dived(grid, base, deep):
    """A grid with one more row and column all round, so many mm under the skin of the body there: no edge shows.

    Where a leg ends and no flesh lies beyond the edge, the sheet turns round the leg instead of standing out as a fin.
    """
    near = np.pad(grid, ((1, 1), (1, 1), (0, 0)), mode="edge")
    away = np.zeros_like(near)
    away[0] += near[1] - near[2]
    away[-1] += near[-2] - near[-3]
    away[:, 0] += near[:, 1] - near[:, 2]
    away[:, -1] += near[:, -2] - near[:, -3]
    edge = np.ones(near.shape[:2], bool)
    edge[1:-1, 1:-1] = False
    p, away = near[edge], away[edge] * (1, 0, 1)
    out, found = p - (0, 2.5 * deep, 0), np.zeros(len(p), bool)
    for share in (0.8, 0.5, 0.25, 0.0, -0.3, -0.6):
        q = p + share * away
        y, flesh = _skin(base, q[:, 0], q[:, 2], p[:, 1].max() + 150)
        new = flesh & ~found
        out[new] = np.column_stack([q[:, 0], np.minimum(p[:, 1], y - deep), q[:, 2]])[new]
        found |= flesh
    near[edge] = out
    # A corner follows from its two neighbors. One that falls onto a neighbor would stand out like a button.
    for row, inner in ((0, 1), (-1, -2)):
        for column, beside in ((0, 1), (-1, -2)):
            near[row, column] = near[row, beside] + near[inner, column] - near[inner, beside]
    return near


def _middle(grid, thick):
    """The middle layer of a sheet whose outside runs through the places of a grid."""
    normal = _unit(np.cross(np.gradient(grid, axis=0), np.gradient(grid, axis=1)))
    # One direction for the whole sheet. Where it turns round a leg, its outside may well look inward.
    return grid - np.sign(normal[..., 1].mean()) * thick[..., None] / 2 * normal


def add_free(f, base):
    """Bellies and sheets that have places of their own. The bands lie on them.

    facets is the size in mm of the flat pieces of a sheet: 24, less where it bends round a limb.
    """
    for c in entries("muscles").values():
        if "path" in c:
            f.tube(c["path"], c["radii"], blend=c["blend"])
        elif "grid" in c:
            grid = _dived(np.array(c["grid"], float), base, c["dive"])
            thick = np.pad(np.broadcast_to(c["thick"], len(c["grid"])).astype(float), 1, mode="edge")[:, None]
            thick = np.broadcast_to(thick, grid.shape[:2])
            f.sheet(_middle(grid, thick), thick, blend=c["blend"], spacing=c.get("facets", 24))


def add_bands(f, base):
    """The bands on the field base, which has everything but them."""
    for c in entries("muscles").values():
        if "line" in c:
            _band(f, base, c)
