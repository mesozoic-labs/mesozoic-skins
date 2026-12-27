"""The larger scales that this animal has in rows on its head and over its toes, and the course of the layout."""

import numpy as np

import face
from sculptkit import layout, scales
from sculptkit.limbs import behind
from spec import SPEC, foot_frame, head_frame

#: Kinds of scales beside the ordinary and the large ones of layout.py in the kit, which carry a cone. Those in the rows
#: of the head and over the toes, and the single one on the snout, are flat.
ROW, TOE, SNOUT = 2, 3, 4
#: How wide the scales at the border of one of the larger scales on the head are, against that one's own width.
BESIDE = 0.2
#: How much longer than wide those are along the skull. None is quite round.
OVAL = (0.72, 1.45)
#: How wide a large scale of the back is in mm.
BROAD = 115.0
SEED = 40


def _on_head(ground, line):
    """The skin along a line that is given in the skull frame as x and z in side view, or along the midline."""
    frame = head_frame()
    local = frame.back(ground.v)
    facing = frame.back(ground.v + ground.n) - local
    out = []
    for x, z in line:
        if z is None:
            near = np.flatnonzero((np.abs(local[:, 1]) < 9) & (np.abs(local[:, 0] - x) < 12) & (facing[:, 2] > 0.1))
            out.append((x, 0, local[near, 2].max()))
        else:
            near = np.flatnonzero(np.hypot(local[:, 0] - x, local[:, 2] - z) < 14)
            out.append((x, local[near, 1].max(), z))
    return np.array(out, float)


def head_rows(ground):
    """The larger scales of the head, estimated from skulls of relatives: over the eye, behind it and on the frill."""
    c, frame = SPEC["skin"]["rows"], head_frame()
    places, widths = [], []
    for side in (1, -1):
        rng = np.random.default_rng(SEED + 5 + side)

        def add(points, width, side=side):
            points = np.asarray(points, float) * (1, side, 1)
            places.append(frame(points)), widths.append(np.asarray(width, float) * frame.scale)

        turn, away, width = np.array(c["eye"], float).T
        turn = np.deg2rad(turn + rng.normal(0, 3, len(turn)))
        xz = face.EYE[[0, 2]] + (away * np.stack([np.cos(turn), np.sin(turn)])).T
        add(_on_head(ground, xz), width * rng.uniform(0.94, 1.06, len(width)))
        width = np.array(c["side"]["widths"], float) * rng.uniform(0.93, 1.07, len(c["side"]["widths"]))
        gaps = rng.uniform(*c["side"]["gaps"], len(width) - 1)
        row = layout.in_row(_on_head(ground, c["side"]["line"]), width, gaps)
        row[:, 2] += rng.normal(0, 9, len(row))
        add(row, width)
    rng = np.random.default_rng(SEED + 7)
    width = np.array(c["middle"]["widths"], float) * rng.uniform(0.95, 1.05, len(c["middle"]["widths"]))
    line = _on_head(ground, [(x, None) for x in np.arange(*c["middle"]["from"])])
    row = layout.in_row(line, width, rng.uniform(*c["middle"]["gaps"], len(width) - 1))
    row[:, 1] += rng.normal(0, 6, len(row))
    places.append(frame(row)), widths.append(width * frame.scale)
    places.append(frame([c["snout"]["at"]])), widths.append(np.array([c["snout"]["width"]]) * frame.scale)
    place, normal, _, near = ground.foot(np.vstack(places))
    return place, normal, near, np.concatenate(widths), np.r_[np.full(len(place) - 1, ROW), SNOUT]


def toe_rows(ground):
    """A row of larger scales over each toe of the hind feet."""
    c, places, widths = SPEC["skin"]["rows"]["toes"], [], []
    frame = foot_frame("hind_foot")
    for side in (1, -1):
        rng = np.random.default_rng(SEED + 9 + side)
        for digit in SPEC["hind_foot"]["digits"].values():
            width = rng.uniform(*c["width"], c["count"]) * min(digit["width"] / 140, 1)
            back = digit["length"] + 6 + np.cumsum(0.86 * width) - 0.43 * width
            top = digit["height"] + (back - digit["length"]) * 0.42 * digit["rise"]
            points = np.array([behind(digit, b, z + 30, rng.normal(0, 3)) for b, z in zip(back, top)])
            places.append(frame(points) * (1, side, 1)), widths.append(width)
    place, normal, _, near = ground.foot(np.vstack(places))
    return place, normal, near, np.concatenate(widths), np.full(len(place), TOE)


def lay(ground, skin, lines, say=print):
    """The layout of all scales of the hide. lines are the folds."""
    rng = np.random.default_rng(SEED)
    head = head_rows(ground)
    layout.graded(ground, skin, head[0], head[3], BESIDE)
    rows = [(*some, rng.random((len(some[0]), scales.CHANCES))) for some in (head, toe_rows(ground))]
    place, normal, near, width, kind, chance = (np.concatenate(some) for some in zip(*rows))
    longer = np.where(kind == ROW, np.interp(chance[:, 3], (0, 1), OVAL), skin.long[near])
    longer[kind == SNOUT] = SPEC["skin"]["rows"]["snout"]["long"]
    own = layout.Placed(place, normal, near, width, kind, chance, longer)
    return layout.lay(ground, skin, lines, own, BROAD, rng, SEED, say=say)
