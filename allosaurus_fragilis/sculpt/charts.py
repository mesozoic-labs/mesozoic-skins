"""Cut the finished meshes into pieces that lie flat, and lay these out in their images: one step, without handwork.

The hide has two images: one for trunk, tail, thighs, shanks and upper arms, and a finer one for all that one looks at
from close by, which is head, neck, hands and feet. They meet in the folds at the foot of the neck, over the ankle and
above the wrist. Other cuts run where few people look: along the middle of back and belly, down the insides of the limbs
and round the soles.
"""

import numpy as np

import regions
from adult import joint
from sculptkit import atlas

#: The neck belongs to the finer image ahead of this place in mm, square to its axis: in the folds at its foot.
NECK, NECK_AXIS = (1585.0, 0.0, 1826.0), (0.95, 0.0, 0.31)
#: The foot belongs to it below this height in mm, and the arm beyond this share of the way from elbow to wrist.
ANKLE, WRIST = 395.0, 0.62
#: What lies ahead of this x in mm belongs to the arm and not to the leg.
MIDDLE = 760.0
#: Pixels to a millimeter of each piece against the finest of its image.
FINE = {
    "body": {"flank": 1.0, "belly": 0.8, "tail": 1.0, "leg outside": 1.0, "leg inside": 0.75, "arm": 1.0},
    "head": {"face": 1.0, "neck": 0.70, "foot": 0.72, "sole": 0.40, "hand": 0.80, "palm": 0.66},
}


def close_by(points, margin=0.0):
    """Whether a place belongs to the finer image, or lies no more than margin mm outside of it."""
    left = points * np.where(points[:, 1:2] < 0, (1, -1, 1), (1, 1, 1))
    elbow, wrist = joint("elbow"), joint("wrist")
    way = wrist - elbow
    arm = (left[:, 0] > MIDDLE) & (left[:, 1] > 60) & (left[:, 2] < elbow[2] + 40)
    hand = arm & ((left - elbow) @ way / (way @ way) > WRIST - margin / np.linalg.norm(way))
    foot = (left[:, 0] < MIDDLE) & (left[:, 2] < ANKLE + margin)
    return ((points - NECK) @ NECK_AXIS > -margin) | foot | hand


def body(q, f, share):
    """The kind of piece of each triangle of the coarser image, and the name of the piece."""
    place, n = q.p[f].mean(1), q.n[f].mean(1)
    leg, arm = (own[f].mean(1) > 0.5 for own in regions.limbs(q))
    kind = np.where(q.tail[f].mean(1) > 0.06, "tail", "flank").astype("U24")
    kind[(regions.of(share, "belly")[f].mean(1) > 0.5) & (n[:, 2] < -0.5)] = "belly"
    kind[leg] = np.where(n[leg, 1] > -0.1, "leg outside", "leg inside")
    kind[arm & (place[:, 0] > MIDDLE)] = "arm"
    return kind, _named(kind, q, f, np.where(n[:, 1] > 0, " outside", " inside"), kind == "arm")


def head(q, f, share):
    """The same for the finer image."""
    place, n = q.p[f].mean(1), q.n[f].mean(1)
    kind = np.full(len(f), "neck", "U24")
    kind[q.head[f].mean(1)[:, 0] > -60] = "face"
    low = place[:, 2] < ANKLE + 60
    kind[low] = np.where(regions.of(share, "soles")[f].mean(1)[low] > 0.5, "sole", "foot")
    hand = (place[:, 0] > MIDDLE) & (place[:, 2] < joint("elbow")[2]) & ~low
    kind[hand] = np.where(n[hand, 1] > 0, "hand", "palm")
    # The cut through a foot runs behind it and on its inner side.
    turned = np.where(n @ (0.45, 0.89, 0) > -0.1, " outside", " inside")
    return kind, _named(kind, q, f, turned, kind == "foot")


def _named(kind, q, f, half, halved):
    """Names of the pieces: each kind on its own side, and some of them in two halves."""
    side = np.where(q.side[f].sum(1) > 0, "left ", "right ").astype("U24")
    return np.char.add(np.char.add(side, kind), np.where(halved, half, ""))


def lay_out(v, f, kind, name, image, least=0.35):
    """UVs for the corners of the triangles f, and the charts they lie in."""
    names, label = np.unique(name, return_inverse=True)
    fine = [FINE[image][kind[name == n][0]] for n in names]
    uv, label = atlas.lay_out(v, f, label, fine, smallest=160, share=0.05, rounds=14, margin=0.0012, least=least)
    return uv, names[label]
