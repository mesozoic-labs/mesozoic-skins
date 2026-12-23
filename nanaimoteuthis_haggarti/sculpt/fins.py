"""The pair of fins: a stiff, muscular root and a thin outer half that bends in the water.

Like the web, the blade is laid out rather than meshed from voxels, because its edge is only a centimeter thick. Its rows
follow each other from the root to the tip and its columns from the front to the rear edge. The root also goes into the field,
which blends it into the mantle, and the two are sewn together there.
"""

from functools import cache

import numpy as np
from scipy.interpolate import splev, splprep
from scipy.spatial import cKDTree

import adult
import skeleton

#: How each fin is held at rest: rise toward the tip, extra rise near it, how far the rear edge lags behind the front edge, and
#: the phase of the ripple along the rear edge, in mm and turns. The two sides differ a little.
HELD = {1: (55, 95, 150, 0.10), -1: (20, 120, 120, 0.45)}
#: Rows from root to tip and columns over each face.
ROWS, COLUMNS = 38, 24
#: Where the front and the rear edge of the left fin meet the body, half of it inside, in mm.
FRONT = [[985, 330], [992, 430], [999, 520], [998, 600]]
REAR = [[368, 602], [415, 553], [445, 500], [462, 430], [475, 330]]
#: The part of the outline, on both sides of the tip, that the last row of the mesh runs along, in mm.
TIP_ARC = 250.0


@cache
def _outline():
    """The edge from the front of the root round the tip to the rear of the root, every 2 mm or so, and where the tip is."""
    outline = adult.mm("fin", "outline")
    tip = outline[outline[:, 1].argmax()]
    # Beside the body both edges run in a little more steeply than in the outline, which leaves no narrow groove behind the fin.
    free = np.flatnonzero(outline[:, 1] > 600)
    outline = np.vstack([FRONT, outline[free[0] : free[-1] + 1], REAR])
    tck, _ = splprep(outline.T, s=len(outline) * 5.0**2)
    line = np.array(splev(np.linspace(0, 1, 1600), tck)).T
    return line, int(np.linalg.norm(line - tip, axis=1).argmin())


@cache
def _axes():
    """The middle of the root, the way to the tip and the way to the rear edge. Both are one fin long and one chord wide."""
    line, last = _outline()
    root = np.array([skeleton.TIP - adult.mm("fin", "root_back"), adult.mm("body", "mantle_width") / 2])
    way = line[last] - root
    aside = np.array([-way[1], way[0]]) / np.linalg.norm(way) * adult.mm("fin", "chord")
    return root, way, aside


def _place(flat):
    """How far out a point of the outline's plane lies, 0 to 1, and how far behind the middle of the fin, about -0.5 to 0.5."""
    root, way, aside = _axes()
    return np.clip((flat - root) @ way / (way @ way), 0, 1), (flat - root) @ aside / (aside @ aside)


def _raised(side, flat):
    """The outline's plane bent into the shape of the fin at rest."""
    out, back = _place(flat)
    rise, lift, lag, phase = HELD[side]
    z = adult.mm("fin", "root_height") + rise * out + lift * out**2.4 + lag * out**1.3 * (back + 0.15)
    # The jelly sinks a little between its edges, and the thin rear edge and the tip hang in soft waves.
    z = z - 18 * out * np.cos(np.pi * np.clip(back, -0.5, 0.5))
    z = z + 26 * out * np.clip(back + 0.5, 0, 1) ** 2 * np.sin(2 * np.pi * (1.25 * out + phase))
    rim = np.clip(np.maximum(5 * back - 1.1, 4.5 * out - 3.4), 0, 1) ** 1.5
    z = z + 9 * rim * out * np.sin(2 * np.pi * (3.1 * out + 0.9 * back + 2 * phase))
    return np.stack([flat[..., 0], side * flat[..., 1], z], -1)


def _thickness(flat, across):
    """How thick the fin is, without the rounding of its edge. across runs from the front edge (0) to the rear edge (1)."""
    out, _ = _place(flat)
    line, last = _outline()
    thick = np.interp(out, np.linspace(0, 1, 11), adult.mm("fin", "thickness"))
    # Thickest along the cartilage, which follows the front edge, and drawn out thin toward the rear and the tip.
    middle = 0.36 + 0.1 * (1 - out)
    lens = np.where(across < middle, across / middle, (1 - across) / (1 - middle))
    lens = np.clip(np.sin(0.5 * np.pi * lens), 0, 1) ** np.where(across < middle, 0.75, 1.2)
    lens = lens * np.sin(0.5 * np.pi * np.clip(np.linalg.norm(flat - line[last], axis=-1) / 260, 0, 1)) ** 0.7
    # At the root even the edges are thick, the front one a little more than the rear one.
    edge = 9 * (1.3 - 0.5 * across) + 48 * (1 - 0.2 * across) * (1 - skeleton.step((out - 0.1) / 0.42))
    return edge + np.maximum(thick - edge, 0) * lens


def corners(end):
    """The front and the rear edge of the left fin where they leave the body, as far out as end."""
    line, last = _outline()
    low = (line[:, 1] > 500) & (line[:, 1] < end)
    return [_raised(1, line[part & low][::12]) for part in (np.arange(len(line)) < last, np.arange(len(line)) > last)]


def _across(count):
    return 0.5 - 0.5 * np.cos(np.pi * np.linspace(0, 1, count))


def add(f, blend=58):
    """The roots, as far out as they are needed to shape the mantle. Their front and rear edges meet it in a narrow curve."""
    line, last = _outline()
    y, c = np.linspace(330, 1150, 22), _across(19)
    front = np.interp(y, line[:last, 1], line[:last, 0])
    rear = np.interp(y, line[last:][::-1, 1], line[last:][::-1, 0])
    # A sheet has a round edge that sticks out by half its thickness, so its grid ends that much earlier.
    wide, room = (front - rear)[:, None], np.zeros((len(y), 2))
    for _ in range(4):
        across = (room[:, :1] + c * (wide - room.sum(1, keepdims=True))) / wide
        flat = np.stack([front[:, None] - across * wide, np.repeat(y[:, None], len(c), 1)], -1)
        thick = _thickness(flat, across)
        room = 0.5 * thick[:, [0, -1]]
    for side in (1, -1):
        f.sheet(_raised(side, flat), thick, blend=blend, side=1, smooth=False)


def skin(side, start):
    """The blade from a distance start from the midline to the tip: vertices, triangles and the first row."""
    line, last = _outline()
    run = np.concatenate([[0], np.linalg.norm(np.diff(line, axis=0), axis=1).cumsum()])
    begin, end = np.interp(start, line[:last, 1], run[:last]), np.interp(start, line[last:][::-1, 1], run[last:][::-1])
    corners = run[last] - TIP_ARC, run[last] + TIP_ARC
    u, c = np.linspace(0, 1, ROWS), _across(COLUMNS)
    u = 0.35 * u + 0.65 * np.sin(0.5 * np.pi * u)

    def on(at):
        return np.stack([np.interp(at, run, line[:, i]) for i in (0, 1)], -1)

    # Fill the outline from its four sides.
    front, rear = on(begin + u * (corners[0] - begin)), on(end + u * (corners[1] - end))
    root, tip = on(begin)[None] * (1 - c[:, None]) + on(end) * c[:, None], on(corners[0] + c * 2 * TIP_ARC)
    a, b = u[:, None, None], c[None, :, None]
    flat = (1 - a) * root[None] + a * tip[None] + (1 - b) * front[:, None] + b * rear[:, None]
    flat -= (1 - a) * ((1 - b) * root[0] + b * root[-1]) + a * ((1 - b) * tip[0] + b * tip[-1])
    across = np.broadcast_to(c, flat.shape[:2])
    half = 0.5 * _thickness(flat, across)
    # The edge itself is round.
    gap = cKDTree(line).query(flat)[0]
    gap[:, [0, -1]], gap[-1] = 0, 0
    half = half * np.sqrt(1 - (1 - np.clip(gap / half, 0, 1)) ** 2)
    grid = _raised(side, flat)
    normal = np.cross(np.gradient(grid, axis=1), np.gradient(grid, axis=0))
    normal /= np.maximum(np.linalg.norm(normal, axis=-1, keepdims=True), 1e-9)
    normal *= np.sign(normal[..., 2:])
    upper, lower = grid + half[..., None] * normal, grid - half[..., None] * normal

    # Both faces share the vertices along the edge.
    top = np.arange(ROWS * COLUMNS).reshape(ROWS, COLUMNS)
    low = top.copy()
    low[:-1, 1:-1] = ROWS * COLUMNS + np.arange((ROWS - 1) * (COLUMNS - 2)).reshape(ROWS - 1, COLUMNS - 2)
    f = []
    for index, turned in ((top, side < 0), (low, side > 0)):
        a, b, d, e = index[:-1, :-1], index[:-1, 1:], index[1:, 1:], index[1:, :-1]
        one, two = np.stack([a, d, b], -1), np.stack([a, e, d], -1)
        # In this corner of the tip both faces would get the same triangle.
        one[-1, 0], two[-1, 0] = (a[-1, 0], e[-1, 0], b[-1, 0]), (e[-1, 0], d[-1, 0], b[-1, 0])
        part = np.stack([one, two]).reshape(-1, 3)
        f.append(part[:, ::-1] if turned else part)
    v = np.vstack([upper.reshape(-1, 3), lower[:-1, 1:-1].reshape(-1, 3)])
    return v, np.vstack(f), np.concatenate([top[0], low[0, -2:0:-1]])


def around(points, side):
    """Where points of a section lie on the way round it: 0 to 1 over the upper face, 1 to 2 back over the lower one."""
    x = points[:, 0]
    share = (x.max() - x) / (x.max() - x.min())
    ends = points[x.argmax()], points[x.argmin()]
    middle = ends[0][2] + share * (ends[1][2] - ends[0][2])
    return np.where(points[:, 2] >= middle, share, 2 - share) % 2
