"""The mouth: where the lips part, the palate, the gums, the tongue and the way down the throat.

How a mouth opens and closes is in jaws.py of the kit. It wants the roof and the floor of the hollow as heights over the
plane of the mouth. Both are worked out here from the rows of teeth, because everything in this mouth stands beside
them: gums, lips, the pocket behind the lower lip that takes the tips of the upper teeth, and the tongue between the
rows. All numbers are in the frame of the head.
"""

# Unfinished: adult.json has no sections "mouth" and "teeth" yet, so nothing in this module has run. _sections() measures
# along y and is wrong ahead of the first teeth, where their row runs across the snout.

from functools import cache

import numpy as np
from scipy.interpolate import PchipInterpolator

import teeth
from adult import SPEC, head_frame
from sculptkit.field import Field
from sculptkit.jaws import Mouth, Opened
from sculptkit.surface import step

#: Outside this box the jaw moves nothing, whether the mouth is open or closed. Its mm are those of the head.
BOX = (-70, -182, -520), (690, 182, 180)
#: Half the width in mm of the slit between the closed lips, and how round their edges are.
SLIT, ROUND = 0.15, 3.0
#: The mesh is laid with the mouth open by so many degrees, however far the jaw opens in the end.
LAID = 30
#: Mm between two sections of roof and floor. The ridges of the palate need at least four of them each.
APART = 2.0


def _through(rows, column=1):
    """A smooth line through rows of an x and values, level beyond both ends."""
    rows = np.array(sorted(rows), float)
    line = PchipInterpolator(rows[:, 0], rows[:, column])
    return lambda x: line(np.clip(x, rows[0, 0], rows[-1, 0]))


@cache
def lip():
    """The line where the lips meet: x, y and z from the front end to the corner of the mouth. It lies just under the
    skin of the core."""
    import body

    rows = np.array(SPEC["mouth"]["line"], float)
    x = np.linspace(rows[0, 0], rows[-1, 0], 80)
    z = _through(rows)(x)
    f, skull = Field(1.0), head_frame()
    body.add(f)
    skin = skull.back(f.trace(skull(np.column_stack([x, 0 * x, z])), (0, 1, 0), reach=300))
    return np.column_stack([x, skin[:, 1] - 0.5, z])


def _scallops(x, row):
    """How far the edge of the gum reaches over a row of teeth, from -1 in the middle of a tooth to 1 between two."""
    at = np.sort(row[:, 0])
    i = np.clip(np.searchsorted(at, x), 1, len(at) - 1)
    share = np.clip((x - at[i - 1]) / (at[i] - at[i - 1]), 0, 1)
    return -np.cos(2 * np.pi * share)


def _sections():
    """Roof and floor as rows for Mouth: an x and pairs of y and height, from the midline outward."""
    c, line = SPEC["mouth"], lip()
    side, seam = _through(line[:, :2]), _through(line[:, ::2])
    rows = {name: teeth.row(name) for name in ("upper", "lower")}
    y, edge, half = {}, {}, {}
    for name, row in rows.items():
        more = c["behind_the_teeth"][name]  # Bone and gum go on behind the last tooth.
        y[name] = _through([*row[:, :2], *[r[:2] for r in more]])
        edge[name] = _through([*row[:, [0, 2]], *[r[::2] for r in more]])
        half[name] = _through(np.column_stack([row[:, 0], row[:, 4] / 2]))
    palate, tongue = _through(c["palate"]["height"]), np.array(c["tongue"]["sections"], float)
    wide, top, low = (_through(tongue, k) for k in (1, 2, 3))
    roof, floor = [], []
    last = {name: row[:, 0].min() for name, row in rows.items()}
    for x in np.arange(c["throat_from"], line[0, 0] - 1.0, APART):
        out, z = float(side(x)), float(seam(x))
        # Roof: palate, gum round the teeth, and the inner face of the lip.
        a, b, w = (float(k["upper"](x)) for k in (y, edge, half))
        on = float(step(x, last["upper"] - 22, last["upper"] - 4))  # The gum runs out behind the last tooth.
        a = min(a, out - 9 - w)
        gum = b - on * (c["gums"]["upper"] + c["gums"]["scallop"] / 2 * _scallops(x, rows["upper"]))
        ridge = c["palate"]["ridge"] * np.sin(2 * np.pi * x / c["palate"]["apart"]) * step(x, *c["palate"]["ridges"][0])
        ridge *= 1 - step(x, *c["palate"]["ridges"][1])
        high = b + float(palate(x))
        inner = max(a - w - 12, 3.0)
        roof.append(
            [
                x,
                [
                    [0, high + 0.5 * ridge],
                    [0.35 * inner, high - 1.5 + ridge],
                    [0.72 * inner, high - 8 + ridge],
                    [inner, 0.55 * high + 0.45 * gum],
                    [a - w - 3.5, gum + 4],
                    [a - w, gum],
                    [a + w, gum],
                    [out - 7.5, max(z + 5, min(gum + 2, z + 16))],
                    [out - 6, z + 0.6],
                    [out - 2.5, z],
                ],
            ]
        )
        # Floor: tongue, gum, the pocket for the tips of the upper teeth, and the lower lip.
        a, b, w = (float(k["lower"](x)) for k in (y, edge, half))
        on = float(step(x, last["lower"] - 22, last["lower"] - 4))
        lipped = out - c["lower_lip"]["thick"]
        a = min(a, lipped - 9 - w)
        gum = b + on * (c["gums"]["lower"] + c["gums"]["scallop"] / 2 * _scallops(x, rows["lower"]))
        gum = min(gum, z - 1)
        t, up, down = float(wide(x)), float(top(x)), float(low(x))
        deep = min(float(edge["lower"](x)) - c["pocket"]["deep"] * float(step(x, *c["pocket"]["from"])), z - 8)
        t = min(t, a - w - 6)
        bed = down + 0.4 * (up - down)
        if t > 5:
            middle = [[0, up - 1.5], [0.45 * t, up], [0.82 * t, up - 3], [t, up - 11], [t + 1.5, bed]]
        else:
            middle = [[0, gum - 9], [max(0.5 * (a - w), 1.0), gum - 8]]
        rim = [[a - w - 2.5, gum - 3], [a - w, gum], [a + w, gum], [a + w + 2, gum - 4], [a + w + 6, deep]]
        rim = [p for p in rim if p[0] > middle[-1][0] + 0.8]
        floor.append(
            [x, [*middle, *rim, [lipped - 1, deep + 6], [lipped + 2.5, z - 5], [out - 6, z - 0.6], [out - 2.5, z]]]
        )
    return [_ordered(row) for row in roof], [_ordered(row) for row in floor]


def _ordered(row):
    """A section without places that lie closer to the midline than the one before."""
    x, line = row
    kept = [line[0]]
    for place in line[1:]:
        if place[0] > kept[-1][0] + 0.4:
            kept.append(place)
        elif place is line[-1]:
            kept[-1] = place
    return [float(x), kept]


@cache
def mouth():
    c = SPEC["mouth"]
    roof, floor = _sections()
    more = {"roof": roof, "floor": floor, "lower_lip_from": lip()[0, 0]}
    (rear, *_), (front, wide, _) = BOX
    maps = {"start": (rear - 6.0, 0.0), "spacing": (2.0, 1.0), "count": (int((front - rear) // 2) + 7, wide + 6)}
    return Mouth(c | more, lip(), (0, 0, 0), slit=SLIT, **maps)


def opened(field, angle=LAID):
    """The field of the animal with its mouth wide open. The mesh is laid on it."""
    return Opened(field, mouth(), head_frame(), angle, BOX, ROUND)


def rim(points, moved):
    """How many mm the hide runs in over the edges of the lips before the lining of the mouth begins."""
    return np.full(len(points), 3.0)
