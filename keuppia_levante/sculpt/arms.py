"""The eight arms: their section with its low relief, their bases in the crown, and the free tubes that run out to the
tips.

Near the mouth the arms melt into each other and into the head, so there they are shapes in the field of the body. From
the edge of the web on each of them is a tube of its own, laid out in rows round its middle line. Both take their form
from skin(), so that nobody sees where one ends and the other begins.
"""

import numpy as np
from scipy.interpolate import make_smoothing_spline
from scipy.spatial import cKDTree

import adult
import skeleton
import suckers
from sculptkit.surface import step

#: The web hangs on the arm this many degrees from its side toward its back. Its edge comes in at a lower angle, and
#: from there it goes on as a crest: at which angle, how many mm before the end of the web, how much higher than farther
#: out it begins and over how many mm that is lost, and half its width in mm.
WEB, CREST = 25.0, 13.0
TAKES_OVER, HIGHER, LOST, HALF = 5.0, 0.2, 7.0, 0.9
#: The ellipse that stands for an arm in the field reaches this far down, in shares of the width of the arm.
DOWN = 0.444


def _section():
    """How far the skin lies from the middle of an arm that is 1 mm wide, over the angle from its side, from the suckers
    to the back. The outline is mirrored at both ends, so that the curve has no corner there."""
    half = adult.value("arms", "section")
    angle, reach = np.arctan2(half[:, 1], half[:, 0].clip(0)), np.hypot(*half.T)
    order = np.argsort(angle)
    angle, reach = angle[order], reach[order]
    angle = np.concatenate([-np.pi - angle[1:6][::-1], angle, np.pi - angle[-6:-1][::-1]])
    reach = np.concatenate([reach[1:6][::-1], reach, reach[-6:-1][::-1]])
    # The points of the outline are rounded to a hundredth of the width, which would show as stripes.
    return make_smoothing_spline(angle, reach, lam=4e-5)


_outline = _section()


def web_at(k, way):
    """How far from the mouth the edge of the web meets arm number k, on the side of the next arm (way 1) or the
    last."""
    sector = skeleton.SECTORS[k if way > 0 else k - 1]
    return adult.value("web", "beside")["ABCDE".index(sector)]


def _crest(k, arm, s, angle, reach):
    """The low fold of skin that runs on from the edge of the web on both sides of an arm and fades out half way. It
    begins just where that edge has come down to its height, so that one flows into the other."""
    high, end, out = adult.value("arms", "crest"), 0.5 * arm.length, np.zeros_like(s)
    for way in (1, -1):
        start, at = web_at(k, way), np.deg2rad(CREST if way > 0 else 180 - CREST)
        beyond = s - start + TAKES_OVER
        rise = (1 - np.clip((s - start) / (end - start), 0, 1)) ** 1.3 + HIGHER * np.exp(-np.maximum(beyond, 0) / LOST)
        gap = np.abs((angle - at + np.pi) % (2 * np.pi) - np.pi) * reach
        out += high * rise * step(beyond, -4.5, 0) / (1 + (gap / HALF) ** 2) ** 1.6
    return out


class Relief:
    """What stands out from the plain round of one arm: a soft mound under every sucker, between which the skin sinks in
    a shallow zigzag, and the crest."""

    def __init__(self, name):
        self.k, self.arm, row = skeleton.ARMS.index(name), skeleton.arms()[name], suckers.rows(name)
        self.size, self.tree = row.size, cKDTree(np.column_stack([row.s, row.stalk]))
        self.high = adult.value("arms", "valley") / row.size.max()

    def __call__(self, s, angle, reach):
        # The mounds run out toward the sides of the arm.
        aside, below = reach * np.cos(angle), step(-np.sin(angle), 0, 0.4)
        out = _crest(self.k, self.arm, s, angle, reach)
        some = np.flatnonzero(below)
        away, near = self.tree.query(np.column_stack([s[some], aside[some]]), k=3)
        size = self.size[near]
        mound = np.exp(-((away / (0.56 * size)) ** 4))
        high = self.high * size * mound
        out[some] += below[some] * high.max(1)
        return out


def plain(arm, s, angle):
    """How far the skin of an arm lies from its middle line without any relief, at angles from its side, 0, to its back,
    90 degrees, and its suckers, -90, in radians."""
    turn = np.arcsin(np.clip(np.sin(angle), -1, 1))
    return arm.at(s, "wide") * _outline(turn)


def skin(name):
    """How far the skin of an arm lies from its middle line, as a function of the distance from the mouth and the
    angle."""
    arm, relief = skeleton.arms()[name], Relief(name)

    def at(s, angle):
        reach = plain(arm, s, angle)
        return reach + relief(s, angle, reach)

    return at


#: The free tubes: how many vertices go round an arm, how far apart its rows are in shares of its width (where the
#: mounds under the suckers show and where they do not), but at least so many mm, and over how many mm behind the ring
#: that it is sewn to a tube takes on its own form. From so many mm on, where an arm is thinner than 4 mm, only every
#: second vertex round it is left.
ROUND, ROWS, LEAST, JOINING, SLIM = 32, (0.125, 0.30), 0.28, 6.0, 140.0


def _columns():
    """The angles at which the vertices of a tube stand, close together at both crests."""
    fine = np.linspace(0, 2 * np.pi, 721)
    dense = 1 + sum(3.0 * np.exp(-(((fine - np.deg2rad(at)) / 0.13) ** 2)) for at in (CREST, 180 - CREST))
    total = np.concatenate([[0], np.cumsum(0.5 * (dense[1:] + dense[:-1]))])
    return np.interp(np.linspace(0, total[-1], ROUND, endpoint=False), total, fine)


def _rows(arm, start):
    """How far from the mouth the rows of a tube lie, from start to the last one before the tip."""
    s, end = [start], arm.length - 0.06
    while s[-1] < end:
        near, far = ROWS
        share = near + (far - near) * step(s[-1], 95, 140)
        s.append(s[-1] + max(share * float(arm.at(s[-1], "wide")), LEAST * (1 - 0.6 * step(s[-1], end - 1.2, end))))
    s = np.array(s)
    return start + (s - start) * (end - start) / (s[-1] - start)


def tube(name, ring):
    """The free part of an arm, from the ring of vertices at the open edge of the mesh of the body to the tip: its own
    vertices, how far from the mouth and at which angle each lies, and its triangles, which count the vertices of the
    ring first."""
    arm, skin_, turn = skeleton.arms()[name], skin(name), _columns()
    s0, angle0, reach0 = arm.beside(ring)
    order = np.argsort(angle0 % (2 * np.pi))
    first, extra = angle0[order] % (2 * np.pi), (reach0 - skin_(s0, angle0))[order]
    stop, extra = (np.interp(turn, first, line, period=2 * np.pi) for line in (s0[order], extra))
    rows = _rows(arm, stop.mean() + 0.9)
    # The ring lies aslant on the arm. The rows straighten up over their first quarter.
    s = rows[:, None] + (stop - stop.mean()) * (1 - step(rows, rows[0], rows[0] + 25))[:, None]
    extra = extra * (1 - step(rows, rows[0] - 1, rows[0] + JOINING))[:, None]
    # The first of these vertices, row by row, and then every second one of the others.
    kept = np.ones(s.shape, bool)
    kept[rows > SLIM, 1::2] = False
    s, angle, extra = s[kept], np.broadcast_to(turn, s.shape)[kept], extra[kept]
    reach = skin_(s, angle) + extra
    # The end is round.
    radius = 0.5 * float(arm.at(arm.length, "wide"))
    cap = np.sqrt(np.clip(radius**2 - np.clip(s - (arm.length - radius), 0, None) ** 2, 1e-4, None))
    reach = np.minimum(reach, np.where(s > arm.length - radius, cap, np.inf))
    way = np.cos(angle)[:, None] * arm.at(s, "side") + np.sin(angle)[:, None] * arm.at(s, "out")
    v = np.vstack([arm.at(s) + reach[:, None] * way, arm.at(arm.length)])
    index, full = len(ring) + np.arange(len(s)), int((rows <= SLIM).sum())
    f, last = [], (order, first)
    for grid, round_ in (
        (index[: full * ROUND].reshape(full, ROUND), turn), (index[full * ROUND :].reshape(-1, ROUND // 2), turn[::2]),
    ):  # fmt: skip
        f.append(_sewn(*last, grid[0], round_))
        a, b, c, d = grid[:-1], np.roll(grid[:-1], -1, 1), np.roll(grid[1:], -1, 1), grid[1:]
        f += [np.stack(t, -1).reshape(-1, 3) for t in ((a, b, c), (a, c, d))]
        last = grid[-1], round_
    f.append(np.column_stack([last[0], np.roll(last[0], -1), np.full(len(last[0]), index[-1] + 1)]))
    return v, np.append(s, arm.length), np.append((angle + np.pi) % (2 * np.pi) - np.pi, 0.0), np.vstack(f)


def _sewn(one, a, two, b):
    """Triangles between two rings of vertices that both go round in the same way, at angles a and b from 0 to a full
    turn."""
    b = np.append(b, b[0] + 2 * np.pi)
    a, one, two = np.append(a, a[0] + 2 * np.pi), np.append(one, one[0]), np.append(two, two[0])
    i, j, out = 0, 0, []
    while i < len(one) - 1 or j < len(two) - 1:
        if j == len(two) - 1 or (i < len(one) - 1 and a[i + 1] < b[j + 1]):
            out.append((one[i], one[i + 1], two[j]))
            i += 1
        else:
            out.append((one[i], two[j + 1], two[j]))
            j += 1
    return np.array(out)


def ellipse(arm, s, angle):
    """What plain() gives, for the shape that stands for the arm in the field."""
    wide = arm.at(s, "wide")
    tall = np.where(np.sin(angle) > 0, 0.5, DOWN) * wide
    return 1 / np.hypot(np.cos(angle) / (0.5 * wide), np.sin(angle) / tall)
