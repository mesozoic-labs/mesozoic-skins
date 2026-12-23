"""The beak: two horny jaws in the round mass of muscle behind the lips.

The lower jaw is the only part of the animal that has ever been found. Its outer plate follows the outlines of the real,
worn fossil. The upper jaw is a stand-in with the shape of a living relative's. The lower jaw closes outside the upper one,
with its point and its rounded hood below and its wings rising beside the mouth.
"""

import numpy as np

import adult
import skeleton

JAWS = adult.SPEC["jaws"]
#: Where the worn point of the lower jaw lies.
POINT = skeleton.MOUTH + (15.0, 0.0, -11.0)
#: Rows from the biting edge back and columns from the ridge out to one side.
ROWS, COLUMNS = 8, 28
#: How round the ridge along the middle of a jaw is, in mm.
KEEL = 7.0


def _outline(name):
    return np.array(JAWS[name]["value"], float)


def _half_width(name, up, inside=False):
    """Half the width of a jaw at heights in its front view, the mean of its two sides."""
    line = _outline(name)
    sides = [line[line[:, 0] * sign > 0] * (sign, 1) for sign in (1, -1)]
    found = []
    for side in sides:
        side = side[np.argsort(side[:, 1])]
        level = np.unique(side[:, 1])
        wide = np.array([side[side[:, 1] == y, 0].max() for y in level])
        found.append(
            np.interp(up, level, np.minimum.accumulate(wide[::-1])[::-1] if inside else np.maximum.accumulate(wide))
        )
    return np.mean(found, 0)


def _along(points, at, ease=2):
    """Places at shares of the length of a line, with the small steps of the tracing smoothed away."""
    points = np.asarray(points, float)
    run = np.concatenate([[0], np.linalg.norm(np.diff(points, axis=0), axis=1).cumsum()])
    fine = np.linspace(0, run[-1], 160)
    line = np.column_stack([np.interp(fine, run, points[:, i]) for i in range(points.shape[1])])
    for _ in range(4 * ease):
        line[1:-1] = 0.25 * line[:-2] + 0.5 * line[1:-1] + 0.25 * line[2:]
    return np.column_stack([np.interp(at, fine / run[-1], line[:, i]) for i in range(points.shape[1])])


def _plate(ridge, edge, rear, top, thick, worn=None):
    """A bent plate with a left and a right half. Its four sides are lines of (back, up, half width).

    ridge runs from the point to the rear, edge from the point to the tip of the wing, rear and top close the outline.
    thick gives the thickness at (back, up). The outer face follows the lines and the thickness lies within.
    """
    u = np.linspace(0, 1, ROWS)
    u = 0.5 * u + 0.5 * (0.5 - 0.5 * np.cos(np.pi * u))
    v = np.linspace(0, 1, COLUMNS) ** 1.45
    halves = []
    for side in (1, -1):
        front = _along(edge, v)
        if worn is not None:
            front = worn(front, side)
        a, b = u[:, None, None], v[None, :, None]
        lines = _along(ridge, u), _along(rear, v), _along(top, u)
        p = (1 - a) * front[None] + a * lines[1][None] + (1 - b) * lines[0][:, None] + b * lines[2][:, None]
        p -= (1 - a) * ((1 - b) * front[0] + b * front[-1]) + a * ((1 - b) * lines[1][0] + b * lines[1][-1])
        # The ridge is not a sharp keel: near it the two halves meet in a round curve.
        z, full = np.maximum(p[..., 2], 0), p[:, -1:, 2]
        p[..., 2] = np.sqrt(z**2 + 2 * KEEL * z) * full / np.sqrt(full**2 + 2 * KEEL * full)
        halves.append(p * (1, 1, side))
    outer = np.concatenate([halves[1][:, :0:-1], halves[0]], 1)
    normal = np.cross(np.gradient(outer, axis=1), np.gradient(outer, axis=0))
    normal /= np.maximum(np.linalg.norm(normal, axis=-1, keepdims=True), 1e-9)
    # Inward is toward the axis of the jaw.
    inward = np.array([outer[..., 0].mean(), outer[..., 1].mean(), 0]) - outer
    normal *= np.sign((normal * inward).sum(-1).mean())
    size = thick(outer[..., 0], outer[..., 1])
    gap = np.minimum.reduce(
        [_run(outer, 0), _run(outer[::-1], 0)[::-1], _run(outer, 1), _run(outer[:, ::-1], 1)[:, ::-1]]
    )
    inner = outer + (size * np.sqrt(1 - (1 - np.clip(gap / np.maximum(0.7 * size, 1), 0, 1)) ** 2))[..., None] * normal
    # Both faces share the vertices along the edges.
    rows, columns = outer.shape[:2]
    top_at = np.arange(rows * columns).reshape(rows, columns)
    low_at = top_at.copy()
    low_at[1:-1, 1:-1] = rows * columns + np.arange((rows - 2) * (columns - 2)).reshape(rows - 2, columns - 2)
    faces = []
    for index, turned in ((top_at, False), (low_at, True)):
        a, b, c, d = index[:-1, :-1], index[:-1, 1:], index[1:, 1:], index[1:, :-1]
        one, two = np.stack([a, b, c], -1), np.stack([a, c, d], -1)
        for i, j in ((0, -1), (-1, 0)):
            # A corner cell is split so that the two faces do not get the same triangle.
            one[i, j], two[i, j] = (a[i, j], b[i, j], d[i, j]), (b[i, j], c[i, j], d[i, j])
        part = np.concatenate([one.reshape(-1, 3), two.reshape(-1, 3)])
        faces.append(part[:, ::-1] if turned else part)
    v, f = np.vstack([outer.reshape(-1, 3), inner[1:-1, 1:-1].reshape(-1, 3)]), np.vstack(faces)
    a, b, c = (v[f[:, i]] - v.mean(0) for i in range(3))
    return v, f if (a * np.cross(b, c)).sum() > 0 else f[:, ::-1]


def _run(p, axis):
    """The distance walked over the plate from its first row or column."""
    step = np.linalg.norm(np.diff(p, axis=axis), axis=-1).cumsum(axis)
    return np.concatenate([np.zeros_like(np.take(step, [0], axis)), step], axis)


def _worn(line, side):
    """An old animal's biting edge: chipped, and ground down more on its left."""
    run = np.concatenate([[0], np.linalg.norm(np.diff(line, axis=0), axis=1).cumsum()])
    lost = (2.1 if side > 0 else 0.3) * np.exp(-(((run - 22) / 13) ** 2))
    chips = {
        1: ((17, 1.6, 2.0), (28, 2.0, 2.6), (32.5, 1.2, 1.6), (45, 1.5, 2.4)),
        -1: ((20, 1.4, 2.2), (36, 1.9, 2.8), (40.5, 1.2, 1.6)),
    }
    for place, deep, wide in chips[side]:
        lost = lost + deep * np.exp(-(np.abs((run - place) / wide) ** 3))
    # What is lost goes from the edge toward the hood, back and down.
    way = np.gradient(line[:, :2], axis=0)
    away = np.column_stack([np.abs(way[:, 1]), -np.abs(way[:, 0])]) / np.linalg.norm(way, axis=1, keepdims=True)
    return line + np.column_stack([lost[:, None] * away, np.zeros(len(line))])


def lower():
    """The lower jaw: the outer plate with hood and wings, and the inner plate with crest and side walls."""
    plate, deep = _outline("lower_outer_plate"), 12.0
    ridge, rear, wing = plate[:32], plate[31:42], plate[49:40:-1]
    edge = np.vstack([plate[:1], plate[:49:-1], plate[49:50]])
    edge_wide = np.interp(
        edge[:, 1], [0, 2, 4, 8, 12, 18, 24, 29, 37, 46, 58, 80], [0, 7, 11, 17, 21, 25, 28, 31, 36, 39, 42, 44]
    )
    rear_wide = _half_width("lower_front", rear[:, 1] + 3)
    rear_wide[0] = 0
    top_wide = np.interp(wing[:, 0], [wing[0, 0], wing[-1, 0]], [edge_wide[-1], rear_wide[-1]])
    side, point = JAWS["plate_thickness"]["value"][1], JAWS["plate_thickness"]["value"][0]

    def thick(x, y):
        away = np.hypot(x, y)
        return side + (point - side) * np.exp(-((away / 45) ** 2)) + 6.0 * np.exp(-((away / 11) ** 2))

    outer = _plate(
        np.column_stack([ridge, 0 * ridge[:, 0]]), np.column_stack([edge, edge_wide]), np.column_stack([rear, rear_wide]),
        np.column_stack([wing, top_wide]), thick, _worn,
    )  # fmt: skip
    wall = _outline("lower_inner_plate")
    crest = np.vstack([[(12, 1), (25, -4.5), (42, deep - 20.5)], wall[1:16] + (0, 2)])
    front = np.array(
        [(12, 1, 0), (16, 12, 13), (18, 28, 21), (26, 46, 28), (44, 62, 33), (62, 72, 36), (80, 77, 37)], float
    )
    back = np.column_stack(
        [wall[15:32], np.interp(wall[15:32, 1], [1, 5, 14, 23, 33, 46, 59], [0, 9, 17, 25, 30, 34, 36])]
    )
    over = np.column_stack([wall[:30:-1], np.interp(wall[:30:-1, 0], [80, 111, 132], [37, 38, 36])])
    inner = _plate(np.column_stack([crest, 0 * crest[:, 0]]), front, back, over, lambda x, y: side + 0 * x)
    return outer, inner


def upper():
    """The upper jaw: a steep hood over the point, and the inner plate with its high crest."""
    plate = _outline("upper_side")
    # The very point is the lowest corner of the outline.
    ridge, edge = np.vstack([plate[65:67], plate[:16]]), plate[65:52:-1]
    edge_wide = np.interp(
        edge[:, 0], [4, 7, 11, 17, 24, 32, 43, 49, 57, 67, 72], [0, 4.5, 8, 13, 17, 20.5, 24, 27, 30, 33, 35]
    )
    rear = np.vstack([plate[15:24], [(64, 38), (62, 26), (62, 13), (63, -2), (66, -15), (69, -27), (73, -35)]])
    run = np.concatenate([[0], np.linalg.norm(np.diff(rear, axis=0), axis=1).cumsum()])
    rear_wide = _half_width("upper_front", np.minimum(rear[:, 1], 80)) * np.sqrt(1 - (1 - np.clip(run / 26, 0, 1)) ** 2)
    end = np.array([[*edge[-1], edge_wide[-1]], [*rear[-1], rear_wide[-1]]])
    hood = _plate(
        np.column_stack([ridge, 0 * ridge[:, 0]]), np.column_stack([edge, edge_wide]), np.column_stack([rear, rear_wide]), end,
        lambda x, y: 1.4 + 1.6 * np.exp(-((np.hypot(x, y) / 40) ** 2)) + 5.0 * np.exp(-((np.hypot(x, y) / 10) ** 2)),
    )  # fmt: skip
    crest = np.vstack([[(14, 10), (30, 21), (48, 31)], plate[24:35]])
    front = np.array(
        [(14, 10, 0), (18, 6, 8), (26, 5, 13), (36, 0, 18), (46, -10, 22), (58, -22, 27), (72, -36, 31)], float
    )
    back = np.column_stack(
        [plate[34:47], np.interp(-plate[34:47, 1], [-57, -47, -35, -24, -10, 4, 33], [0, 16, 24, 29, 32, 33, 32])]
    )
    below = np.column_stack([plate[53:45:-1], np.interp(plate[53:45:-1, 0], [72, 96, 130], [31, 33, 32])])
    return hood, _plate(np.column_stack([crest, 0 * crest[:, 0]]), front, back, below, lambda x, y: 1.2 + 0 * x)


def jaws():
    """Both jaws in the body, each as one mesh of two closed plates: (vertices, triangles) of the lower and the upper one."""
    back, up, turn = JAWS["upper_place"]["value"]
    a = np.deg2rad(turn)
    out = []
    for plates, upward in ((lower(), False), (upper(), True)):
        v = np.vstack([p[0] for p in plates])
        f = np.vstack([plates[0][1], plates[1][1] + len(plates[0][0])])
        if upward:
            x, y = v[:, 0] * np.cos(a) - v[:, 1] * np.sin(a), v[:, 0] * np.sin(a) + v[:, 1] * np.cos(a)
            v = np.column_stack([x + back, y + up, v[:, 2]])
        # From (back, up, left) to the frame of the body.
        out.append((POINT + v[:, [0, 2, 1]], f[:, ::-1]))
    return out
