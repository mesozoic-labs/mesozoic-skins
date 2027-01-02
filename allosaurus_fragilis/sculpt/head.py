"""What shapes the head over its cuts: the rough rims along the nose, bone and muscle under the skin, and the two crests,
which are blades of horn with a mesh of their own.

All numbers are in the frame of the head: x forward from the joints of the jaw, y to the left, z up from the upper teeth.
"""

from functools import cache

import numpy as np
from scipy.interpolate import PchipInterpolator

from adult import SIDES, SPEC, entries, head_frame
from sculptkit import parts

#: Rows of vertices along a crest, and places up its outer side, over its edge, down its inner side and under it.
ROWS, ROUND = 72, (11, 6, 11, 3)


def add(f):
    """Lay bone, muscle and rims on the head."""
    h = head_frame().on(f)
    for c in entries("head_forms").values():
        if "at" in c:
            h.bump(h.trace([c["at"]], c["out"], reach=60)[0], c["radii"], c["height"], pitch=c["pitch"])
        else:
            out = np.array(c["out"], float)
            line = h.trace(c["line"], out, reach=60)
            half, rise = np.array(c["half"], float), np.array(c["rise"], float)
            h.tube(
                line + (rise - c["thick"])[:, None] * out,
                half,
                c["blend"],
                flat=np.full(len(line), c["thick"]),
                flat_axis=out,
            )
    _rims(h)
    _bed(h)
    for c in entries("head_furrows").values():
        h.crease(h.trace(c["line"], c["out"], reach=60), c["width"], c["depth"])


def _rims(h):
    """The edge of the roof from the crest to over the nostril. It hangs over the side of the snout and carries a row of
    low, rough lumps, not the same on both sides."""
    c = SPEC["nose_rims"]
    x, y, z, radius = np.array(c["line"], float).T
    h.tube(np.column_stack([x, y, z]), radius, c["blend"], flat=c["flat"] * radius, flat_axis=(0, 0.35, 0.94))
    for side, name in SIDES:
        for at, long, high in c["lumps"][name]:
            place = [np.interp(-at, -x, k) for k in (y, z)]
            h.bump((at, place[0] + 2, place[1] + 3), (0.55 * long, 9, 8), high, side=side)


def _outer(x):
    """How far from the midline the outer side of a crest lies at its edge."""
    return np.interp(-np.asarray(x), *(np.array(SPEC["crests"]["outer"], float) * (-1, 1)).T)


def _bed(h):
    """The step in the skin along the lower border of the horn. Without it the skin would cover the foot of the crest."""
    c = SPEC["crests"]
    x, top = np.array(c["edge"], float).T
    at = np.linspace(*c["bed"]["where"], 12)
    z = c["foot"] + c["bed"]["over_the_foot"]
    y = _outer(at) - np.tan(np.deg2rad(c["lean"])) * np.maximum(np.interp(-at, -x, top) - z, 0) - 2
    radius = c["bed"]["radius"] * np.interp(np.arange(12), (0, 4, 10, 11), (0.3, 1, 1, 0.7))
    h.tube(np.column_stack([at, y, np.full(12, z + 1.0) + radius]), radius, 3, cut=True)


def _crest(name, side):
    """One crest: rows of places round it, from its front end to its steep rear edge, where both sides meet in a round."""
    c = SPEC["crests"]
    edge = np.array(c["edge"], float)
    way = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(edge, axis=0), axis=1))])
    at = np.linspace(0, way[-1], ROWS)
    x, smooth = PchipInterpolator(way, edge)(at).T
    top = smooth
    for place, wide, deep in c["chips"][name]:
        top = top - deep * np.exp(-(((x - place) / wide) ** 4))
    long, high, turn = c["waves"][name]
    grow = np.clip((smooth - c["foot"]) / c["full"], 0, 1)
    top = top + high * grow * np.sin(2 * np.pi * at / long + turn + 1.3 * np.sin(at / 31))
    outer = _outer(x)
    tall = np.maximum(top - c["foot"], 2.0)
    closing = np.sqrt(1 - np.clip(1 - (x - x[-1]) / c["rounded"], 0, 1) ** 2)
    rows = []
    for i in range(ROWS):
        round_ = c["blunt"] * (0.45 + 0.55 * grow[i])
        share = np.linspace(0, 1, ROUND[0])
        lean = np.tan(np.deg2rad(c["lean"]))
        up = c["foot"] - c["sunk"] + share * (tall[i] + c["sunk"] - round_)
        side_y = outer[i] - lean * (smooth[i] - round_ - up) - c["hollow"] * grow[i] * np.sin(np.pi * share)
        a = np.linspace(0, np.pi, ROUND[1] + 2)[1:-1]
        over = np.column_stack([side_y[-1] - round_ + round_ * np.cos(a), up[-1] + round_ * np.sin(a)])
        # The worn edge is uneven, but its waves do not run down the sides.
        level = np.clip((up - c["foot"]) / max(smooth[i] - c["foot"], 2.0), -0.2, 1)
        thick = 2 * round_ + c["ramp"] * grow[i] * closing[i] * (1 - level) ** c["steep"]
        inner = np.column_stack([side_y - thick, up])[::-1]
        under = np.linspace(inner[-1], (side_y[0], up[0]), ROUND[3] + 2)[1:-1]
        rows.append(np.vstack([np.column_stack([side_y, up]), over, inner, under]))
    rows = np.array(rows)
    v = np.concatenate([np.repeat(x[:, None, None], rows.shape[1], 1), rows], -1)
    v[..., 1] *= side
    return v


@cache
def crests():
    """Both crests as closed meshes in mm of the animal."""
    made = []
    for side, name in SIDES:
        v = _crest(name, side)
        count, around = v.shape[:2]
        n = np.arange(count * around).reshape(count, around)
        beside = np.roll(n, -1, 1)
        f = np.concatenate([np.stack([n[:-1], n[1:], beside[:-1]], -1), np.stack([beside[:-1], n[1:], beside[1:]], -1)])
        ends = np.full(around, count * around)
        f = np.vstack(
            [f.reshape(-1, 3), np.stack([n[0], beside[0], ends], -1), np.stack([beside[-1], n[-1], ends + 1], -1)]
        )
        v = np.vstack([v.reshape(-1, 3), v[0].mean(0), v[-1].mean(0)])
        made.append((head_frame()(v), f if side > 0 else f[:, ::-1]))
    return parts.joined(*made)
