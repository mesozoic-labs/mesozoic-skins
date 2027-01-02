"""Muscles and tendons as volumes with an origin and an insertion, the furrows between them, and the places where bone
lies right under the skin.

A muscle spans between two lines on the body, its edges, from its origin to its insertion. It arches from one to the
other as if it were full of flesh, so what lies under it shows no more than through a real one. Two muscles that share
an edge meet in a furrow. An edge that stands higher than the skin beside it makes a step: there one muscle passes over
another. A cord, such as a tendon, is a flat strap along one line.
"""

import numpy as np
from scipy.ndimage import gaussian_filter1d

from adult import SPEC, entries
from sculptkit.field import smooth_path
from sculptkit.joints import unit

#: Rows of places along a muscle and across it, and mm between the facets of its sheet.
ALONG, ACROSS, FACETS = 25, np.linspace(-1, 1, 13), 42.0
#: How far in mm from its line the skin is looked for.
REACH = 300.0
#: Mm between two places at which a cord takes its direction from the skin under it.
NEAR = 40.0


def _even(line, values, count):
    """So many places at even steps on a smooth line, with their values."""
    line, values = smooth_path(line, values, 8.0)
    way = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
    at = np.linspace(0, way[-1], count)
    return tuple(np.column_stack([np.interp(at, way, a[:, k]) for k in range(a.shape[1])]) for a in (line, values))


def _muscle(f, bare, c, lines):
    """Lay one muscle between its two edges. high holds, from origin to insertion, how many mm the first edge, the
    middle and the second edge lie over the bare form, and thick how deep the flesh reaches from there."""
    out = unit(np.array(c["out"], float))
    edges = []
    for one in (lines[name] for name in c["between"]):
        line, values = _even(one["line"], np.column_stack([np.array(c["high"], float), c["thick"]]), ALONG)
        edges.append(bare.trace(line, one["out"], reach=REACH))
    a, b = edges
    middle = bare.trace((a + b) / 2, out, reach=REACH)
    side_a, top, side_b, thick = values.T
    top = top + ((middle - (a + b) / 2) * out).sum(1)  # Over the straight way from edge to edge.
    top = gaussian_filter1d(top, 1.5, mode="nearest")
    share = (ACROSS + 1) / 2
    edges = side_a[:, None] * (1 - share) + side_b[:, None] * share
    # With 1 a muscle rises from its edge like an arch, with 2 so slowly that no edge shows.
    full = (1 - np.abs(ACROSS) ** c["flat"]) ** np.where(ACROSS < 0, *c["slow"])
    high = edges + (top[:, None] - (side_a + side_b)[:, None] / 2) * full
    deep = c["edge"] + (thick[:, None] - c["edge"]) * full
    grid = a[:, None] + share[:, None] * (b - a)[:, None] + (high - deep / 2)[..., None] * out
    f.sheet(grid, deep, c["blend"], spacing=FACETS)


def _cord(f, bare, c):
    """Lay a flat strap along one line: half its width and its thickness, and by how much it rises over the skin. It
    begins and ends inside the flesh."""
    values = np.column_stack([c["half"], c["thick"], c["rise"]])
    line, values = smooth_path(c["line"], values, NEAR)
    half, thick, rise = values.T
    line = bare.trace(line, c["out"], reach=REACH)
    up = gaussian_filter1d(bare.normal(line), 1.5, axis=0, mode="nearest")
    way = unit(np.gradient(gaussian_filter1d(line, 1.0, axis=0, mode="nearest"), axis=0))
    up = unit(up - (up * way).sum(1, keepdims=True) * way)
    line = line - (thick - rise)[:, None] * up
    f.sweep(
        line, np.column_stack([half, thick, thick, np.full(len(line), 2.0)]), c["blend"], sideways=np.cross(up, way)
    )


def add(f, bare):
    """Lay all muscles on the field, then the cords and the bones that show, and then the furrows. bare holds the same
    body without muscles, "whole", and its two parts alone, "trunk" and "limbs"."""
    for c in entries("muscles").values():
        _muscle(f, bare[c["on"]], c, SPEC["muscle_edges"])
    for c in entries("cords").values():
        _cord(f, bare[c["on"]], c)
    for c in entries("bony").values():
        f.bump(f.trace([c["at"]], c["out"], reach=80)[0], c["radii"], c["height"])
    furrows = []
    for c in entries("furrows").values():
        furrows.append((f.trace(c["line"], c["out"], reach=REACH), c["width"], c["depth"]))
    for line, width, depth in furrows:
        f.crease(line, width, depth)
