"""The funnel: a soft tube of flesh that comes out from under the edge of the mantle and narrows to an open tip.

It has a coordinate system of its own: how far along its middle line a point lies, and how far beside it.
"""

from functools import cache

import numpy as np
from scipy.interpolate import PchipInterpolator, RegularGridInterpolator
from scipy.spatial import cKDTree

import adult
from sculptkit.surface import step

_TIP = adult.value("funnel", "stations")[-1]
#: The tube is only looked at in this box: low and high in mm. It reaches beyond the tip, wherever that lies.
BOX = np.array([[-48.0, -13.0, _TIP[1] - 10.0], [_TIP[0] + 6.5, 13.0, 0.0]])
#: Where the hollow of the tube ends, and where the tube lets go of the head, in mm along x.
HOLLOW, FREE = -46.0, -36.5
#: Where the edge of the mantle lies on the tube, in mm along it, and how far its middle hangs down.
PRESSED, BOW = 17.0, 0.5


@cache
def line():
    """The middle line in steps of 0.1 mm: how far along it, x and z, and half the width and height there."""
    x, z, wide, tall = adult.value("funnel", "stations").T
    way = np.concatenate([[0], np.cumsum(np.hypot(np.diff(x), np.diff(z)))])
    s = np.arange(-4, way[-1] + 4, 0.1)
    inner = np.clip(s, 0, way[-1])
    place = [PchipInterpolator(way, c)(inner) for c in (x, z)]
    place[1] = place[1] - BOW * np.sin(np.pi * np.clip((s - 14) / (way[-1] - 14), 0, 1)) ** 2
    # Beyond both ends the line goes straight on.
    for column in place:
        slope = np.gradient(column, s)
        first, last = np.searchsorted(s, [0.15, way[-1] - 0.15])
        column[:first] = column[first] + slope[first] * (s[:first] - s[first])
        column[last:] = column[last] + slope[last] * (s[last:] - s[last])
    return (
        s,
        np.column_stack(place),
        PchipInterpolator(way, wide / 2)(inner),
        PchipInterpolator(way, tall / 2)(inner),
        way[-1],
    )


@cache
def _table():
    """Along and above the middle line for a grid of places in the plane of symmetry, in which it lies."""
    s, place, *_ = line()
    x, z = (np.arange(BOX[0, i] - 2, BOX[1, i] + 2.01, 0.2) for i in (0, 2))
    grid = np.stack(np.meshgrid(x, z, indexing="ij"), -1)
    near = cKDTree(place).query(grid.reshape(-1, 2))[1]
    travel = np.gradient(place, axis=0)[near]
    travel /= np.linalg.norm(travel, axis=1, keepdims=True)
    offset = grid.reshape(-1, 2) - place[near]
    along = s[near] + (offset * travel).sum(1)
    above = offset[:, 1] * travel[:, 0] - offset[:, 0] * travel[:, 1]
    return RegularGridInterpolator(
        (x, z), np.column_stack([along, above]).reshape(*grid.shape[:2], 2), bounds_error=False, fill_value=None
    )


def beside(points):
    """How far along the tube points lie, and how far to the left of its middle line and above it."""
    along, above = _table()(points[:, [0, 2]]).T
    return along, points[:, 1], above


def _round(along, left, above, less=0.0):
    """How far points are from the skin of the tube, less so many mm inside it."""
    s, _, wide, tall, end = line()
    # Soft flesh: its open end draws together a little, it is pressed flat where the edge of the mantle lies on it, and
    # has a few low folds that run out toward the tip.
    neck = 0.2 * np.exp(-(((along - end + 7.0) / 3.5) ** 2)) + 0.15 * step(along, end - 2.0, end + 0.8) ** 1.5
    pressed = 0.5 * np.exp(-(((along - PRESSED) / 4.5) ** 2)) * (above < 0)
    turn = np.arctan2(above, left)
    folds = 0.13 * np.sin(5 * turn + 0.9 + 0.05 * along) * step(end - along, 2, 9)
    wide, tall = (np.interp(along, s, half) - less - neck + folds for half in (wide, tall))
    tall = tall - pressed
    u, v = left / wide, above / tall
    size = np.sqrt(u * u + v * v)
    slope = np.sqrt((u / wide) ** 2 + (v / tall) ** 2)
    return np.where(size > 1e-6, size * (size - 1) / np.maximum(slope, 1e-9), -np.minimum(wide, tall))


def outside(points):
    """How far points are from the outer skin of a tube that has no end."""
    return _round(*beside(points))


def tube(points):
    """The distance to the flesh of the tube: a wall round the hollow that gets thinner toward its soft edge, and
    massive at its root."""
    along, left, above = beside(points)
    wall, (*_, end) = adult.value("funnel", "wall"), line()
    # The edge is not quite even: slightly slanting, with three soft waves.
    turn = np.arctan2(above, left)
    end = end + 0.45 * np.sin(turn) + 0.16 * np.sin(3 * turn + 0.6)
    half = 0.5 * wall
    middle = _round(along, left, above, half)
    # The end of the wall is half an ellipse, twice as long as thick.
    long = 2.2 * half
    beyond = np.maximum(along - (end - long), 0) * half / long
    return np.minimum(np.hypot(middle, beyond) - half, np.maximum(middle - half, points[:, 0] - HOLLOW))


def hollow(points):
    """The distance to the hollow of the tube, which is open at the tip."""
    along, left, above = beside(points)
    inside = _round(along, left, above, adult.value("funnel", "wall"))
    return np.maximum(inside, HOLLOW - points[:, 0])


def apart(points):
    """How wide the gap between the tube and the head above it is: none at the root, half a millimeter where it is
    free."""
    return np.clip(1.2 * (points[:, 0] - FREE), -2.5, 0.55)
