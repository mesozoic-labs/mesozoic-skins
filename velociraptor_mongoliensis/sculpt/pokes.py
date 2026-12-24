"""Feathers that come up through another one. There the upper one seems to have a hole with sharp corners.

layers.py bends feathers apart, but each only as a whole, so a corner that sticks through may be left. What shows only
inside the outline of another feather is left out here.
"""

import numpy as np
from scipy.ndimage import find_objects, label

import backs

#: Where viewers stand, in degrees: how high above the animal, and around it. And how many millimeters a pixel takes.
VIEWS = (
    (5, 90), (35, 90), (65, 90), (20, 115), (20, 65), (5, 270), (35, 270), (65, 270), (20, 245), (20, 295),
    (-25, 90), (-25, 270), (89, 0), (10, 0), (10, 180),
)  # fmt: skip
SPACING = 0.45
#: Feathers narrower than this many millimeters are not looked at, nor are holes of fewer square millimeters. From how
#: many on a hole is large.
WIDTH, LEAST, LARGE = 5.0, 2.0, 4.0


def _single(out):
    """Which triangles of the coat are single barbs. Their points come after those of the feathers and before backs."""
    owner, at = out["plumage_owner"], out["plumage_f"][:, 0]
    first, last = np.flatnonzero(np.diff(owner) < 0)[0] + 1, len(owner) - len(out.get("plumage_back", ()))
    return (at >= first) & (at < last)


def look(out):
    """What of the coat shows inside the outline of another feather. Single barbs are left out of the picture.

    Returns how many pixels of each triangle are seen in all views together, how many of them inside another feather
    and how many in large holes there, and the largest size in which each hole is seen, in square millimeters.
    """
    whole, wide = np.flatnonzero(~_single(out)), out["feather_width"] >= WIDTH
    f, count = out["plumage_f"][whole], len(whole)
    coat = out | {"plumage_f": f}
    owner = np.where(wide, np.arange(len(wide)) + 1, 0)[out["plumage_owner"][f[:, 0]]]
    middle = out["plumage_v"][f].mean(1)
    (seen, inside, gaping), holes = np.zeros((3, count), int), {}
    for _, face, *_ in backs.views(coat, VIEWS, SPACING):
        ours = (face >= 0) & (face < count)
        names = np.where(ours, owner[np.where(ours, face, 0)], 0)
        hole, large = np.zeros((2, *face.shape), bool)
        for i, box in enumerate(find_objects(names), start=1):
            if box is None:
                continue
            # What the outline of this feather closes in: every piece of the rest but the one that reaches the frame.
            rest = np.pad(names[box] != i, 1, constant_values=True)
            pieces, number = label(rest)
            if number < 2:
                continue
            closed = (rest & (pieces != pieces[0, 0]))[1:-1, 1:-1]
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


def leave_out(out, share=0.6, large=0.03, turns=3):
    """Leave out the triangles of the coat that show for the most part inside another feather.

    For a large hole a smaller share of what one sees of a triangle is enough. out["plumage_gone"] keeps them for the
    painter, who needs the whole outline of each feather. Returns their number.
    """
    gone = []
    for _ in range(turns):
        seen, inside, gaping, _ = look(out)
        bad = ((inside > 0) & (inside >= share * seen)) | ((gaping > 0) & (gaping >= large * seen))
        gone.append(out["plumage_f"][bad])
        out["plumage_f"] = out["plumage_f"][~bad]
    out["plumage_gone"] = np.vstack(gone)
    return len(out["plumage_gone"])
