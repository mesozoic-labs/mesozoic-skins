"""The join of neck and frill.

The muscles of the neck end on the back of the skull, and skin runs from the neck onto the rear face of the frill. At
the top a broad rim of the frill stays free: on a skull of T. prorsus (YPM 1822) the marks of blood vessels cover 20 cm
of its rear face, and only what lies further in was covered by muscle. Narrowing it down the sides is chosen. Above, the
skin crosses in a wide round hollow. Down the side the hollow narrows to a valley, and a loose fold of the neck closes
it inside the free lower corner. Below, the skin of the throat runs on softly from the jaws to the neck.

Everything here is in the animal's own axes, because the join belongs to the neck as much as to the head.
"""

import numpy as np
from scipy.ndimage import distance_transform_edt, gaussian_filter, zoom
from scipy.spatial import cKDTree

import bones
import head
from sculptkit.surface import step
from spec import SPEC, head_frame

#: Spacing in mm of the grid on which the balls roll, and how much finer the finished filling is stored.
GRID, FINER = 10.0, 2
#: How deep in mm the filling goes under the skin.
LAYER = 30.0


def add(f):
    """Fill the slot between the finished neck and the finished head, round the corner under the jaws, lay a few folds."""
    c = SPEC["nape"]
    for side, name in ((1, "left"), (-1, "right")):
        roll = np.array(c[name]["roll"], float)
        f.tube(roll[:, :3], roll[:, 3], blend=46, side=side)
    _put(f, *_slot(f, c))
    _put(f, *_throat(f, c["throat"]))
    _put(f, *_edge(f, c["throat"]), cut=True)
    for side, name in ((1, "left"), (-1, "right")):
        for fold in c[name]["folds"]:
            _across(f, fold, side)


def _put(f, skin, more, cut=False):
    """Lay on the skin what fills it, in mm at each place of a grid, or shave as much off it."""
    layer = _layer(-skin["distance"] if cut else skin["distance"], more)
    finer = [(FINER * (n - 1) + 1) / n for n in layer.shape]
    f.volume(zoom(layer, finer, order=3), skin["origin"], GRID / FINER, blend=3, cut=cut)


def _turn(y, z, middle):
    """The place round the neck in degrees: 0 above, 90 at the side."""
    return np.rad2deg(np.arctan2(np.abs(y), z - middle))


def _wander(points, seed, length):
    """A smooth random number for every place, about -2 to 2, that changes over some length mm."""
    rng = np.random.default_rng(seed)
    ways = rng.normal(size=(14, 3))
    ways *= 2 * np.pi / (length * rng.uniform(1.6, 3.4, 14) * np.linalg.norm(ways, axis=1))[:, None]
    waves = np.cos(np.tensordot(points, ways, (-1, 1)) + rng.uniform(0, 2 * np.pi, 14))
    return waves.sum(-1) / np.sqrt(7)


def _away(points, line):
    """The distance in mm of every place to a line that runs down both sides of the animal."""
    at = np.linspace(0, len(line) - 1, 900)
    left = np.stack([np.interp(at, np.arange(len(line)), line[:, k]) for k in range(3)], 1)
    return cKDTree(np.vstack([left, left * (1, -1, 1)])).query(points.reshape(-1, 3))[0].reshape(points.shape[:3])


def _behind(stored):
    """How far every place lies behind the rear face of a bone. Beside the bone the nearest known depth counts."""
    solid = stored["distance"] < 0
    face = np.where(solid.any(0), stored["origin"][0] + stored["spacing"] * solid.argmax(0), np.nan)
    known = distance_transform_edt(np.isnan(face), return_distances=False, return_indices=True)
    return gaussian_filter(face[tuple(known)], 15 / stored["spacing"])[None] - bones.points(stored)[0]


def _layer(d, fill):
    """The filled skin as a thin layer. It ends level with the skin and sinks below the finer skin of the sculpt beyond."""
    beyond = GRID * distance_transform_edt(fill < 0.5)
    # A grid runs on beyond its faces as deep as it is there. The boxes cut through the neck, so only a layer is kept.
    return np.maximum(d - fill + 10 * step(beyond, 12, 70), -LAYER).astype(np.float32)


def _within(skin, c):
    """1 inside the box of the throat, falling to 0 toward its faces."""
    out = 1.0
    for place, low, high in zip(bones.points(skin), *c["box"]):
        out = out * step(place - low, 5, c["fades"]) * step(high - place, 5, c["fades"])
    return out


def _throat(f, c):
    """The skin on a grid, and what fills the corner between jaws and neck from below: the bed of a rolling ball.

    The skin of the throat spans the corner in a wide bow. Out at the corners of the jaws a smaller ball keeps their form.
    """
    skin = bones.sampled(f, *c["box"], GRID, half=False)
    d, share = skin["distance"], step(np.abs(bones.points(skin)[1]), *c["narrows"])
    wide, narrow = (np.maximum(d - bones.closed(skin, reach), 0) for reach in c["balls"])
    return skin, gaussian_filter(((1 - share) * wide + share * narrow) * _within(skin, c), 12 / GRID)


def _edge(f, c):
    """The skin on a grid, and what a ball rolling inside it cannot reach: the edge from one corner of the jaws to the other."""
    skin = bones.sampled(f, *c["box"], GRID, half=False)
    d, (x, y, z) = skin["distance"], bones.points(skin)
    # The hollow of the closed mouth lies close above. For the ball everything from there on up is solid.
    solid = np.minimum(d, np.interp(x, *np.array(c["solid_from"], float).T) - z).astype(np.float32)
    over = np.maximum(-bones.closed(skin | {"distance": -solid}, c["edge"]) - d, 0)
    return skin, gaussian_filter((1 - step(np.abs(y), *c["narrows"])) * over * _within(skin, c), 8 / GRID)


def _slot(f, c):
    """The skin on a grid, and how many mm fill the slot at each place.

    Two balls roll over neck and frill, a large one above and a smaller one down the side. The slot is filled where they
    cannot enter, but no nearer to the rim of the frill than c["free"] tells for each place round the neck.
    """
    frame, skin = head_frame(), bones.sampled(f, *c["box"], GRID, half=False)
    d = skin["distance"]
    points = np.stack(np.broadcast_arrays(*bones.points(skin)), -1).astype(float)
    turn = _turn(points[..., 1], points[..., 2], c["middle"])
    skull = head.skull()
    bone = bones.at(skull, frame.back(points.reshape(-1, 3))).reshape(d.shape)
    behind = _behind(skin | {"distance": bone})
    rim = np.minimum(
        _away(points, np.vstack([frame(head.rim(skull)), c["corner"]])),
        _away(points, np.array(c["lower_border"], float)) + c["lower_closer"],
    )
    free = np.interp(turn, *np.array(c["free"], float).T) * np.exp(c["uneven"] * _wander(points, 9, 110))

    above = np.interp(turn, (30, 72), (1, 0))
    wide, narrow = (bones.closed(skin, reach) for reach in c["balls"])
    ball = above * wide + (1 - above) * narrow
    limit, soft = free - rim, 50.0
    round_off = np.maximum(soft - np.abs(ball - limit), 0) ** 2 / (4 * soft)
    filled = np.minimum(d, np.maximum(ball, limit) + round_off)
    filled = skin | {"distance": np.where(behind > -14, filled, d).astype(np.float32)}
    # The bottom of the hollow is round. Down the side only a small ball fits between frill and neck.
    above = np.interp(turn, (70, 92), (1, 0))
    wide, narrow = (bones.closed(filled, reach) for reach in c["rounded"])
    fill = np.maximum(d - above * wide - (1 - above) * narrow, 0)
    fill *= step(behind, -14, 10) * step(rim, 45, 95) * (1 - step(points[..., 0], *c["ends"]))
    fill *= 1 - step(bone, *c["reaches"])  # The balls do not enter the folds of the neck either. These stay open.
    fill *= step(points[..., 0] - c["box"][0][0], 5, 80) * step(points[..., 2] - c["box"][0][2], 5, 100)
    return skin, gaussian_filter(fill, 17 / GRID)


def _across(f, fold, side):
    """A shallow fold from the neck onto the frill, drawn on the skin from outside and behind."""
    line = np.array(fold["line"], float)
    turn = np.deg2rad(_turn(line[:, 1], line[:, 2], SPEC["nape"]["middle"]).mean())
    points = f.trace(line * (1, side, 1), (-0.7, side * np.sin(turn), np.cos(turn)), reach=300)
    fade = np.sin(np.linspace(0.1, np.pi - 0.1, len(line)))
    f.crease(points * (1, side, 1), fold["width"], fold["depth"] * fade, side)  # The kit takes both sides as left.
