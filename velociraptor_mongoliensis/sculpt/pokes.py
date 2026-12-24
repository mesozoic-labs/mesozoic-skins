"""Feathers that come up through another one. There the upper one seems to have a hole with sharp corners.

layers.py bends feathers apart, but each only as a whole, so a corner that sticks through may be left. What shows only
inside the outline of another feather is left out here.
"""

import numpy as np
from numba import njit
from scipy.ndimage import find_objects, label

import backs

#: Where those who search for such places stand: how high above the animal, in degrees, and how many around it.
RINGS = ((-25, 4), (2, 8), (20, 8), (42, 6), (65, 4))
#: How many millimeters a pixel takes.
SPACING = 0.45
#: Feathers narrower than this many millimeters are not looked at, nor are holes of fewer square millimeters. From how
#: many on a hole is large.
WIDTH, LEAST, LARGE = 5.0, 2.0, 4.0
#: A spot that reaches the edge of the upper feather is a hole too if this share of its border lies in that feather.
ENCLOSED = 0.9
#: The four pixels beside one.
BESIDE = np.array([(-1, 0), (1, 0), (0, -1), (0, 1)])


def _single(out):
    """Which triangles of the coat are single barbs. Their points come after those of the feathers and before backs."""
    owner, at = out["plumage_owner"], out["plumage_f"][:, 0]
    first, last = np.flatnonzero(np.diff(owner) < 0)[0] + 1, len(owner) - len(out.get("plumage_back", ()))
    return (at >= first) & (at < last)


@njit(cache=True)
def _pieces(names):
    """Give every connected piece of equal names in a picture a number of its own."""
    high, wide = names.shape
    piece, stack = np.full(names.shape, -1), np.empty(names.size, np.int64)
    count = 0
    for start in range(names.size):
        if piece[start // wide, start % wide] >= 0:
            continue
        piece[start // wide, start % wide], stack[0], depth = count, start, 1
        while depth:
            depth -= 1
            y, x = stack[depth] // wide, stack[depth] % wide
            for k in range(4):
                b, a = y + BESIDE[k, 0], x + BESIDE[k, 1]
                if 0 <= b < high and 0 <= a < wide and piece[b, a] < 0 and names[b, a] == names[y, x]:
                    piece[b, a], stack[depth] = count, b * wide + a
                    depth += 1
        count += 1
    return piece


def _within(names):
    """For each pixel the feather that has nearly all of the border of the piece that the pixel belongs to, or 0."""
    piece = _pieces(names)
    size, many = np.bincount(piece.ravel()) * SPACING**2, names.max() + 1
    mine, other = [], []
    for one, two in ((np.s_[:, 1:], np.s_[:, :-1]), (np.s_[1:], np.s_[:-1])):
        cut = piece[one] != piece[two]
        mine += [piece[one][cut], piece[two][cut]]
        other += [names[two][cut], names[one][cut]]
    mine, other = np.concatenate(mine), np.concatenate(other)
    border = np.bincount(mine, minlength=len(size))
    # How much of it each feather beside the piece has.
    pair, length = np.unique(mine * many + other, return_counts=True)
    mine, other = np.divmod(pair, many)
    most = (other > 0) & (length >= ENCLOSED * border[mine]) & (size[mine] >= LEAST)
    within = np.zeros(len(size), int)
    within[mine[most]] = other[most]
    return within[piece]


def look(out, places):
    """What of the coat shows inside the outline of another feather. Single barbs are left out of the picture.

    places are heights and turns in degrees, for backs.views(). Returns how many pixels of each triangle are seen in all
    views together, how many of them inside another feather and how many in large holes there, and the largest size in
    which each hole is seen, in square millimeters.
    """
    whole, wide = np.flatnonzero(~_single(out)), out["feather_width"] >= WIDTH
    f, count = out["plumage_f"][whole], len(whole)
    coat = out | {"plumage_f": f}
    owner = np.where(wide, np.arange(len(wide)) + 1, 0)[out["plumage_owner"][f[:, 0]]]
    middle = out["plumage_v"][f].mean(1)
    (seen, inside, gaping), holes = np.zeros((3, count), int), {}
    for _, face, *_ in backs.views(coat, places, SPACING):
        ours = (face >= 0) & (face < count)
        names = np.where(ours, owner[np.where(ours, face, 0)], 0)
        within = _within(names)
        hole, large = np.zeros((2, *face.shape), bool)
        for i, box in enumerate(find_objects(names), start=1):
            if box is None:
                continue
            # What the outline of this feather closes in: every piece of the rest but the one that reaches the frame.
            pieces, _ = label(np.pad(names[box] != i, 1, constant_values=True))
            closed = (pieces > 1)[1:-1, 1:-1] | (within[box] == i)
            if not closed.any():
                continue
            hole[box] |= closed
            pieces, number = label(closed, np.ones((3, 3)))
            size = np.bincount(pieces.ravel(), minlength=number + 1)[1:] * SPACING**2
            large[box] |= closed & (np.append(0, size)[pieces] >= LARGE)
            for k in np.flatnonzero(size >= LEAST):
                triangle = face[box][pieces == k + 1][0]
                if triangle < count:
                    # The same hole from another side lies at nearly the same place.
                    name = (i, *np.rint(middle[triangle][[0, 2]] / 12).astype(int))
                    holes[name] = max(holes.get(name, 0), size[k])
        seen += np.bincount(face[ours], minlength=count)
        inside += np.bincount(face[ours & hole], minlength=count)
        gaping += np.bincount(face[ours & large], minlength=count)
    every = np.zeros((3, len(out["plumage_f"])), int)
    every[:, whole] = seen, inside, gaping
    return *every, np.array(sorted(holes.values(), reverse=True))


def leave_out(out, share=0.6, large=0.06, turns=3):
    """Leave out the triangles of the coat that show for the most part inside another feather.

    For a large hole a smaller share of what one sees of a triangle is enough. In every turn the viewers stand in other
    places, because many a hole shows only from a few. out["plumage_gone"] keeps the triangles for the painter, who
    needs the whole outline of each feather. Returns their number.
    """
    gone = []
    for turn in range(turns):
        places = [(height, 360 * (k + turn / turns) / count) for height, count in RINGS for k in range(count)]
        seen, inside, gaping, _ = look(out, places)
        bad = ((inside > 0) & (inside >= share * seen)) | ((gaping > 0) & (gaping >= large * seen))
        gone.append(out["plumage_f"][bad])
        out["plumage_f"] = out["plumage_f"][~bad]
    out["plumage_gone"] = np.vstack(gone)
    return len(out["plumage_gone"])
