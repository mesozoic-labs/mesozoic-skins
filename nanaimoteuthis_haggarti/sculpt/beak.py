"""The beak: two horny jaws in the round mass of muscle behind the lips.

The lower jaw is the only part of the animal that has ever been found. Its hood, its biting edge and its crest follow the
real, worn fossil. The tips of the wings and the rear of the side walls are broken off there and follow the restoration in
Ikegami et al. 2026. Nobody has found an upper jaw, so that one is a stand-in with the shape of a living relative's, made to
fit. It bites inside the lower one, whose point and rounded hood lie below and whose wings rise beside the mouth.

Each jaw is one piece of horn, an outer and an inner plate that meet along the biting edge like a folded leaf.
"""

from functools import cache

import numpy as np
from scipy.spatial import cKDTree

import adult
import skeleton
from sculptkit.surface import step

JAWS = adult.SPEC["jaws"]
#: Where the worn point of the lower jaw lies.
POINT = skeleton.MOUTH + (15.0, 0.0, -11.0)
#: Columns from the ridge out to one side, of the lower and of the upper jaw.
COLUMNS = 32, 26
#: Where the rows of a plate lie between the place where the two plates part and the rear edge.
ROWS = np.array([0.14, 0.32, 0.52, 0.72, 0.89])
#: How round the ridge along the middle of a jaw is, in mm.
KEEL = 7.0


def _outline(name):
    return np.array(JAWS[name]["value"], float)


def _half_width(name, up):
    """Half the width of a jaw at heights in its front view, the mean of its two sides."""
    line = _outline(name)
    found = []
    for sign in (1, -1):
        side = line[line[:, 0] * sign > 0] * (sign, 1)
        level = np.unique(side[:, 1])
        wide = np.array([side[side[:, 1] == y, 0].max() for y in level])
        found.append(np.interp(up, level, np.maximum.accumulate(wide)))
    return np.mean(found, 0)


def _line(points, worn=None):
    """A traced line without its small steps, as a function of the share of its length."""
    points = np.asarray(points, float)
    run = np.concatenate([[0], np.linalg.norm(np.diff(points, axis=0), axis=1).cumsum()])
    share = np.linspace(0, 1, 160)
    line = np.column_stack([np.interp(share * run[-1], run, column) for column in points.T])
    for _ in range(8):
        line[1:-1] = 0.25 * line[:-2] + 0.5 * line[1:-1] + 0.25 * line[2:]
    if worn is not None:
        line = worn(line)
    return lambda at: np.stack([np.interp(at, share, column) for column in line.T], -1)


def _plate(edge, ridge, rear, top, sharp):
    """The bent outer face of a plate between four lines of (back, up, half width), as functions of the share of their length.

    ridge runs along the middle from the biting edge to the rear, top does the same at the outer end. The plate is a function of
    two shares: from the edge back, and from the ridge out to the left. Below zero the second leads to the right half. Over the
    first part of its length, sharp, the ridge gets round: at the edge it keeps the outline.
    """

    def flat(u, v, side):
        a, b = u[..., None], v[..., None]
        one, none = np.ones_like(v), np.zeros_like(v)
        corners = (1 - a) * ((1 - b) * edge(none, side) + b * edge(one, side)) + a * (
            (1 - b) * rear(none) + b * rear(one)
        )
        return (1 - a) * edge(v, side) + a * rear(v) + (1 - b) * ridge(u) + b * top(u) - corners

    def at(u, v):
        u, v = np.broadcast_arrays(np.clip(u, 0, 1), np.asarray(v, float))
        side = np.where(v < 0, -1.0, 1.0)
        p = flat(u, np.minimum(np.abs(v), 1), side)
        # The ridge is not a sharp keel: behind the biting edge the two halves meet there in a round curve.
        z, full, soft = np.maximum(p[..., 2], 0), flat(u, np.ones_like(v), side)[..., 2], 2 * KEEL * step(u, 0, sharp)
        p[..., 2] = side * np.sqrt(z**2 + soft * z) * full / np.sqrt(full**2 + soft * full)
        return p

    return at


def _within(plate, deep):
    """The inner face of a plate: deep mm below its outer face, on the side of the jaw's axis."""

    def normal(u, v, h=0.012):
        n = np.cross(plate(u, v + h) - plate(u, v - h), plate(u + h, v) - plate(u - h, v))
        n /= np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-9)
        # Of the two sides the one is meant that looks from the outer end of the plate toward the other half.
        end = np.cross(plate(0.5, 0.92) - plate(0.5, 0.9), plate(0.52, 0.91) - plate(0.5, 0.91))
        return n * -np.sign(end[..., 2])

    def at(u, v):
        p = plate(u, v)
        # Toward both outer ends the plate gets thin.
        thin = np.sqrt(1 - np.clip((np.abs(v) - 0.84) / 0.16, 0, 1) ** 2)
        return p + (thin * (deep(p) if callable(deep) else deep))[..., None] * normal(u, v)

    return at


def _apart(plate, wall, gap, grows=0.0):
    """The same plate, moved where it has to so that it keeps a gap to the inner face of another one that lies round it.

    grows is the share of its length in which the gap opens, for a plate that starts on that wall.
    """
    u, v = np.meshgrid(np.linspace(0, 1, 90), np.linspace(-1, 1, 180), indexing="ij")
    p = wall(u, v)
    normal = np.cross(np.gradient(p, axis=1), np.gradient(p, axis=0)).reshape(-1, 3)
    normal /= np.maximum(np.linalg.norm(normal, axis=1, keepdims=True), 1e-9)
    p = p.reshape(-1, 3)
    normal *= np.sign((normal * ([p[:, 0].mean(), p[:, 1].max(), 0] - p)).sum(1).mean())
    tree = cKDTree(p)

    def at(u, v):
        q = plate(u, v)
        away, near = tree.query(q)
        deep = ((q - p[near]) * normal[near]).sum(-1)
        open_ = np.clip(u / grows, 0, 1) if grows else 1.0
        short = open_ * gap - deep
        push = 0.5 * (short + np.sqrt(short**2 + (1.5 * open_) ** 2))
        # Behind the rim of the other plate it has its own shape again.
        return q + (push * (1 - step(np.sqrt(np.maximum(away**2 - deep**2, 0)), 2, 14)))[..., None] * normal[near]

    return at


def _jaw(outer, inner, across, leaves, gap, between, thick, lost=0.0):
    """One closed mesh of a jaw. Across it lie the columns, from the right end to the left one.

    leaves is the share of the outer plate at which the inner plate leaves its inner face, and gap how far behind that, in mm,
    the space between them opens. It is at least between mm wide. thick gives the thickness of the outer plate at places on it and that of the inner one.
    inner makes the inner plate from the line where it leaves. lost is what is chipped off the biting edge, in mm. Returned
    with the mesh is the face toward the mouth.
    """
    v, size = across, thick[1]
    under = _within(outer, thick[0])
    line = under(leaves, v)

    def front(at, side):
        """The line where the inner plate leaves, as a function of the share of one half."""
        p = np.stack([np.interp(np.where(side > 0, at, -at), v, column) for column in line.T], -1)
        return p * np.stack([np.ones_like(at), np.ones_like(at), side], -1)

    second = _apart(inner(front), under, between, 0.12)
    mouth = _within(second, size)

    def length(plate, start):
        steps = plate(start + (1 - start) * np.linspace(0, 1, 24)[:, None], v[None])
        return np.linalg.norm(np.diff(steps, axis=0), axis=-1).sum(0)

    open_ = leaves + gap / length(outer, leaves) * (1 - leaves)
    apart = gap / length(second, 0 * v)
    rows, back = (x + (1 - x) * ROWS[:, None] for x in (open_, apart))
    parts = [
        outer(np.stack([0 * v, 0.45 * open_, open_]), v),  # the outer face
        outer(rows, v),
        outer(np.ones((1, 1)), v),
        under(rows, v)[::-1],  # its inner face
        0.5 * (under(open_, v) + second(apart, v))[None],
        second(back, v),  # the outer face of the inner plate
        second(np.ones((1, 1)), v),
        mouth(back, v)[::-1],  # and the face toward the mouth
        mouth(0 * v, v)[None],
        _within(outer, lambda p: 0.55 * (thick[0](p) + size))(0.5 * leaves, v)[None],
    ]
    p = np.concatenate(parts)
    chipped = outer(lost / length(outer, 0 * v), v) - p[0]
    p[0], p[-1] = p[0] + chipped, p[-1] + 0.5 * chipped
    count, wide, n = len(p), len(v), len(ROWS)
    index = np.arange(count * wide).reshape(count, wide)
    # At both ends the two faces of each plate meet: there they share their vertices.
    crotch = 4 + 2 * n
    for end in (0, -1):
        index[4 + n : crotch, end] = index[3 : 3 + n, end][::-1]
        index[crotch, end] = index[-2, end] = index[2, end]
        index[crotch + n + 2 : -2, end] = index[crotch + 1 : crotch + 1 + n, end][::-1]
        index[-1, end] = index[1, end]
    a, b = index, np.roll(index, -1, axis=0)
    a, b, c, d = a[:, :-1], a[:, 1:], b[:, 1:], b[:, :-1]
    # The cells are split alike on both halves. Where a rim meets an end, both of its cells are split toward that corner.
    row, column = np.ogrid[:count, : wide - 1]
    corner = np.isin(row, (0, 3 + n, crotch + n + 1)) & ((column == 0) | (column == wide - 2))
    other = ((column < wide // 2) ^ corner)[..., None]
    one = np.where(other, np.stack([a, b, d], -1), np.stack([a, b, c], -1))
    two = np.where(other, np.stack([b, c, d], -1), np.stack([a, c, d], -1))
    used, f = np.unique(np.concatenate([one, two]).reshape(-1, 3), return_inverse=True)
    p, f = p.reshape(-1, 3)[used], f.reshape(-1, 3)
    a, b, c = (p[f[:, i]] - p.mean(0) for i in range(3))
    return p, f if (a * np.cross(b, c)).sum() > 0 else f[:, ::-1], mouth


def _worn(line):
    """An old animal's biting edge, ground down more on its right as it swims, mantle first."""
    run = np.concatenate([[0], np.linalg.norm(np.diff(line, axis=0), axis=1).cumsum()])
    # What is lost goes from the edge toward the hood, back and down.
    way = np.gradient(line[:, :2], axis=0)
    away = np.column_stack([np.abs(way[:, 1]), -np.abs(way[:, 0])]) / np.linalg.norm(way, axis=1, keepdims=True)
    return line + np.column_stack([2.1 * np.exp(-(((run - 22) / 13) ** 2))[:, None] * away, 0 * run])


def _chips(run, side):
    """How much of the edge has splintered off, by the distance from the point along it, all in mm."""
    chips = {
        1: ((17, 1.4, 2.4), (28, 1.8, 3.0), (33, 1.1, 2.0), (45, 1.3, 2.8)),
        -1: ((20, 1.3, 2.6), (36, 1.7, 3.2), (41, 1.1, 2.0)),
    }
    return sum(deep * np.exp(-(np.abs((run - place) / wide) ** 3)) for place, deep, wide in chips[side])


def _wide(line, places, widths, by=1):
    """Points of a side view, each with half the width of the jaw there: widths at places in height (by=1) or behind the point."""
    line = np.array(line, float)
    return np.column_stack([line, np.interp(line[:, by], places, widths)])


def _middle(line):
    return np.column_stack([line, np.zeros(len(line))])


def _across(columns):
    half = np.linspace(0, 1, columns) ** 1.45
    return np.concatenate([-half[:0:-1], half])


@cache
def lower():
    """The lower jaw: hood and wings outside, crest and side walls inside."""
    hood, bite, crest = (_outline(f"lower_{name}") for name in ("hood_line", "biting_edge", "crest"))
    wing, rear, wall = (_outline(f"lower_{name}") for name in ("wing", "hood_rear", "side_wall"))
    # How far apart the biting edges stand is the mean of two photographs, from the mouth and from below.
    edge = _wide(
        np.vstack([bite, wing[1:8]]),
        [0, 2, 4, 8, 12, 18, 24, 29, 37, 46, 58, 80],
        [0, 5.5, 9.4, 15, 20, 25, 28, 31, 36, 39, 42, 44],
    )
    behind = np.column_stack([rear, _half_width("lower_front", rear[:, 1] + 3)])
    behind[0, 2] = 0
    left, right = _line(edge), _line(edge, _worn)
    outer = _plate(
        lambda at, side: np.where(side[..., None] > 0, left(at), right(at)),
        _line(_middle(np.vstack([hood[:31], rear[:1]]))),
        _line(behind),
        _line(_wide(wing[7:], wing[[7, -1], 0], [edge[-1, 2], behind[-1, 2]], by=0)),
        0.2,
    )

    def inner(front):
        start, last = front(np.zeros(1), np.ones(1)), front(np.ones(1), np.ones(1))
        # Under the hood the crest is hidden. It lies close above it, and comes out behind it where the fossil shows it.
        hidden = [(14, -0.8), (25, -4.4), (42, -8.3), (59, -5.8), (70, -3.9), (77, -2.4), (80.3, -2.1), (86.5, 0.2)]
        end = _wide(np.vstack([crest[3:], wall[1:11]]), [0.6, 5, 14, 23, 33, 46, 59], [0, 11, 21, 29, 34, 38, 40])
        over = np.vstack([[(20, 79.4), (50, 78)], wall[:9:-1]])
        over = _wide(over, [20, 50, 80, 111, 132], [39.6, 40.4, 41, 41.5, 40], by=0)
        ridge = np.vstack([start, _middle(np.vstack([hidden, crest[3:4]]))])
        return _plate(front, _line(ridge), _line(end), _line(np.vstack([last, over])), 0.2)

    v = _across(COLUMNS[0])
    run = np.abs(v) * np.linalg.norm(np.diff(edge, axis=0), axis=1).sum()
    lost = np.where(v > 0, _chips(run, 1), _chips(run, -1))
    leaves = np.interp(np.abs(v), [0, 0.3, 0.6, 1], [0.06, 0.06, 0.11, 0.6])
    point, side = JAWS["plate_thickness"]["value"]

    def thick(p):
        return side + (point - side) * np.exp(-((np.hypot(p[..., 0], p[..., 1]) / 45) ** 2))

    return _jaw(outer, inner, v, leaves, 4 + 8 * np.exp(-((v / 0.12) ** 2)), 1.0, (thick, side), lost)


@cache
def upper():
    """The upper jaw: a steep hood over the point, and below it the inner plate with its high crest.

    Its widths are cut to the bed that the lower jaw makes, and the lower ends of the hood and of the side walls, which reach
    deeper in the living relative, stop where there is no more room.
    """
    back, up, turn = JAWS["upper_place"]["value"]
    a, bed, room = np.deg2rad(turn), lower()[2], 2.2

    def placed(line):
        x, y, wide = np.array(line, float).T
        return np.column_stack([x * np.cos(a) - y * np.sin(a) + back, x * np.sin(a) + y * np.cos(a) + up, wide])

    side = _outline("upper_side")
    # The very point is the lowest corner of the outline.
    edge = np.vstack([side[65:57:-1], [(49, -13), (54, -15.5)]])
    edge = placed(_wide(edge, [4, 5, 7, 11, 17, 24, 32, 43, 54], [0, 3, 6, 10, 14, 18, 21, 23.5, 24.5], by=0))
    rear = np.vstack([side[15:24], [(63.7, 37.5), (62, 26), (61.6, 13), (62.3, 0), (64, -13)]])
    wide = _half_width("upper_front", np.minimum(rear[:, 1], 80))
    wide = np.minimum(wide, np.interp(rear[:, 1], [-13, 0, 15, 35], [26, 31, 34, 31]))
    run = np.concatenate([[0], np.linalg.norm(np.diff(rear, axis=0), axis=1).cumsum()])
    rear = placed(np.column_stack([rear, wide * np.sqrt(1 - (1 - np.clip(run / 26, 0, 1)) ** 2)]))
    front, ridge = _line(edge), placed(_middle(np.vstack([side[65:67], side[:16]])))
    hood = _plate(lambda at, side: front(at), _line(ridge), _line(rear), _line(np.vstack([edge[-1:], rear[-1:]])), 0.06)

    def inner(front):
        start, last = front(np.zeros(1), np.ones(1)), front(np.ones(1), np.ones(1))
        crest = placed(_middle(np.vstack([[(14, 10), (30, 21), (48, 31)], side[24:35]])))
        end = np.vstack([side[34:46], [(136, -24)]])
        end = placed(_wide(end, [-24, -4, 10, 24, 35, 47, 57], [32, 33, 32, 29, 24, 16, 0]))
        below = placed([(78, -14, 25), (96, -18, 28.5), (122, -23, 31.5), (136, -24, 32)])
        plate = _plate(front, _line(np.vstack([start, crest])), _line(end), _line(np.vstack([last, below])), 0.2)
        return _apart(plate, bed, room)

    v = _across(COLUMNS[1])
    leaves = np.interp(np.abs(v), [0, 0.5, 1], [0.045, 0.1, 0.4])

    def thick(p):
        return 1.2 + 1.3 * np.exp(-((np.hypot(p[..., 0] - back, p[..., 1] - up) / 40) ** 2))

    return _jaw(_apart(hood, bed, room), inner, v, leaves, 4 + 14 * np.exp(-((v / 0.16) ** 2)), 2.5, (thick, 1.2))


def _placed(p):
    """From (back, up, left) to the frame of the body."""
    return POINT + p[..., [0, 2, 1]]


def jaws():
    """Both jaws in the body, the lower and the upper one, each as vertices and triangles."""
    return [(_placed(v), f[:, ::-1]) for v, f, _ in (lower(), upper())]


def gape():
    """The dark gap between the open jaws. In front of the lower one it is a grid of points in its middle, with its thickness
    there, and under the hood of the upper one a hollow: its middle line with half its width and half its height."""
    face, v = lower()[2], np.linspace(-0.5, 0.5, 25)
    middle = face(np.linspace(0, 1, 30), 0.0)
    share = 44 / np.linalg.norm(np.diff(middle, axis=0), axis=1).sum()
    u = np.linspace(0, share, 10)[:, None]
    thick = 19 * (1 - 0.68 * (2 * v) ** 2) * (1 - 0.3 * (u / share) ** 2)
    # It begins just inside the horn.
    grid = _placed(_within(face, lambda p: 0.5 * thick - 0.7)(u, v))
    high = np.array([3.0, 4.0, 4.0, 3.0])
    line = _within(upper()[2], lambda p: high + 0.8)(np.array([0.02, 0.08, 0.17, 0.25]), np.zeros(4))
    return grid, thick, (_placed(line), np.array([5.0, 9.0, 11.0, 9.0]), high)
