"""Cut the finished meshes into pieces that lie flat, and lay these out in their images: one step, without handwork.

The hide has two images: one for trunk, tail, thighs and upper arms, and a finer one for all that one looks at from
close by, which is head, neck and the legs below knee and elbow. They meet in the fold at the foot of the neck and in
those of knee and elbow, where both have about the same number of pixels, so that nothing shows. Other cuts run where
few people look: between the two rows of plates, along the belly, down the insides of the limbs, behind the thighs,
round the soles and under the horn.
"""

import numpy as np

import animal
import regions
from adult import SPEC
from sculptkit import atlas, horns

#: The feet end at these heights in mm: in the lowest folds of knee and elbow. What is ahead of MIDDLE belongs to the arm.
KNEE, ELBOW, MIDDLE = 600.0, 455.0, 700.0
#: The tail is cut off the trunk behind the thighs, at this x in mm.
TAIL_X = -430.0
#: The skin deeper than this in horn is covered, and the strip that runs on under the horn ends at this depth, in mm.
HIDDEN = 2.0, 26.0
#: Pixels to a millimeter of each piece against the finest of its image.
FINE = {
    "body": {"flank": 1.0, "tail": 1.0, "belly": 0.72, "leg outside": 1.0, "leg inside": 0.72},
    "near": {
        "face": 1.0,
        "jaw": 0.8,
        "neck": 0.60,
        "leg outside": 0.62,
        "leg inside": 0.44,
        "foot outside": 0.74,
        "foot inside": 0.60,
        "sole": 0.36,
    },
}


def close_by(points):
    """Whether a place belongs to the finer image. The border runs in the fold at the foot of the neck, which is straight
    enough for a line."""
    x, _, z = points.T
    fold = np.array(SPEC["folds"]["furrows"]["foot_of_the_neck"]["line"], float)
    return (x > np.polyval(np.polyfit(fold[:, 1], fold[:, 0], 1), z)) | (z < np.where(x > MIDDLE, ELBOW, KNEE))


def under_horn(points, jaw=None):
    """How many mm deep each point lies in horn. jaw tells how much each point goes with the lower jaw."""
    return horns.depth(points, animal.covers(), jaw)


def visible(v, f, jaw):
    """The vertices that can be seen, whether the mouth is closed or open."""
    return horns.visible(v, f, under_horn(v, jaw), *HIDDEN)


def _pieces(v, f, q, share):
    """Per triangle: its middle and its direction on the left side, and a function that adds up shares of regions."""
    middle = share[f].mean(1)
    return q.p[f].mean(1), q.n[f].mean(1), lambda *names: regions.of(middle, *names), v[f].mean(1)[:, 1] > 0


def body(v, f, q, share):
    """The kind of piece of each triangle of the coarser image, and the name of the piece."""
    place, n, part, left = _pieces(v, f, q, share)
    side = np.where(left, "left ", "right ").astype("U24")
    limb = part(*regions.HIND, *regions.FORE, "groin and web before the thigh", "behind the arm and armpit") > 0.5
    kind = np.where(place[:, 0] < TAIL_X, "tail", "flank").astype("U24")
    kind[(part("belly", "under side of the tail and vent") > 0.5) | ((n[:, 2] < -0.62) & ~limb)] = "belly"
    kind[limb & (n[:, 1] > -0.15) & (place[:, 2] < 900)] = "leg outside"
    kind[limb & (n[:, 1] <= -0.15) & (place[:, 1] > 60)] = "leg inside"
    which = np.where(np.char.startswith(kind, "leg"), np.where(place[:, 0] > MIDDLE, " fore", " hind"), "").astype(
        "U24"
    )
    which[(kind == "belly") & (place[:, 0] < TAIL_X)] = " of the tail"
    side[kind == "belly"] = ""
    return kind, np.char.add(np.char.add(side, kind), which)


def near(v, f, q, share):
    """The same for the finer image."""
    place, n, part, left = _pieces(v, f, q, share)
    side = np.where(left, "left ", "right ").astype("U24")
    hx, low = q.head[f].mean(1)[:, 0], place[:, 2] < 640
    leg = low & (place[:, 0] < 1560)
    kind = np.full(len(f), "neck", "U24")
    kind[hx > -330] = "face"
    kind[(part("throat under the lower jaw") > 0.5) & (hx > -330)] = "jaw"
    kind[leg & (n[:, 1] > -0.15)] = "leg outside"
    kind[leg & (n[:, 1] <= -0.15)] = "leg inside"
    foot = leg & (place[:, 2] < 235)
    # The cuts through a foot lie behind it and on its inner side.
    turned = n @ (np.sin(np.deg2rad(35)), np.cos(np.deg2rad(35)), 0)
    kind[foot] = np.where(turned[foot] > -0.1, "foot outside", "foot inside")
    kind[part("sole and edge of the hind foot", "sole and edge of the fore foot") > 0.5] = "sole"
    which = np.where(leg, np.where(place[:, 0] > MIDDLE, " fore", " hind"), "")
    side[np.isin(kind, ("face", "jaw"))] = ""
    return kind, np.char.add(np.char.add(side, kind), which)


def lay_out(v, f, kind, name, image, least=0.35):
    """UVs for the corners of the triangles f, and the charts they lie in."""
    names, label = np.unique(name, return_inverse=True)
    fine = [FINE[image][kind[name == n][0]] for n in names]
    uv, label = atlas.lay_out(v, f, label, fine, smallest=160, share=0.05, rounds=14, margin=0.0012, least=least)
    return uv, names[label]
