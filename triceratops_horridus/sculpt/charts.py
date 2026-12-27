"""Cut the finished meshes into pieces that lie flat, and lay these out in their images: one step, without handwork.

The hide has two images, one for the body and one for head and neck. They meet round the base of the neck, where both
have the same number of pixels, so that nothing shows. Cuts run where few people look: along the middle of back and
belly, down the insides of the limbs, round the soles and under the horn.
"""

import numpy as np

import animal
import regions
from sculptkit import atlas, horns

#: Where the image of the head ends, in mm: x at the height z, on a line that leans with the front of the shoulder.
SEAM_X, SEAM_Z, SEAM_LEAN = 2080.0, 1450.0, 0.12
#: The skin deeper than this in horn is covered, and the strip that runs on under the horn ends at this depth, in mm.
HIDDEN = 1.5, 9.0
#: Pixels to a millimeter of each piece against the finest of its image.
FINE = {
    "body": {
        "flank": 1.0,
        "belly": 0.68,
        "tail": 0.95,
        "leg outside": 1.0,
        "leg inside": 0.74,
        "foot": 1.25,
        "sole": 0.7,
    },
    "head": {"face": 1.0, "jaw": 0.8, "frill": 0.88, "frill rear": 0.62, "neck": 0.55, "hidden": 0.12},
}


def of_head(points):
    """Whether a place belongs to the image of the head."""
    return points[:, 0] > SEAM_X + SEAM_LEAN * (points[:, 2] - SEAM_Z)


def under_horn(points, jaw=None):
    """How many mm deep each point lies in horn. jaw tells how much each point goes with the lower jaw."""
    return horns.depth(points, animal.horn_fields(), jaw)


def visible(v, f, jaw):
    """The vertices that can be seen, whether the mouth is closed or open."""
    return horns.visible(v, f, under_horn(v, jaw), *HIDDEN)


def body(v, f, q, share):
    """A name for each triangle of the body's image."""
    names, m = regions.NAMES, share[f].mean(1)

    def part(*wanted):
        return sum(m[:, names.index(name)] for name in wanted)

    place, n = q.p[f].mean(1), q.n[f].mean(1)
    left = v[f].mean(1)[:, 1] > 0
    side = np.where(left, "left ", "right ").astype("U24")
    sole = part("sole") > 0.5
    feet = part("top of the foot and toes", "back of the hand") > 0.5
    arm = place[:, 0] > 900
    limb = (
        part(
            "shin",
            "knee",
            "ankle",
            "forearm",
            "web before thigh and groin",
            "armpit and inside of the elbow",
            "upper arm",
        )
        > 0.5
    )
    inside = n[:, 1] < -0.15
    tail = place[:, 0] < -1230
    belly = (part("belly", "round the vent") > 0.5) | ((n[:, 2] < -0.6) & (place[:, 2] > 700) & ~tail)
    kind = np.full(len(f), "flank", "U24")
    kind[belly] = "belly"
    kind[tail] = "tail"
    kind[limb & (place[:, 2] < 1050) & ~inside] = "leg outside"
    kind[limb & (place[:, 2] < 1500) & inside & (place[:, 1] > 120)] = "leg inside"
    kind[feet] = "foot"
    kind[sole] = "sole"
    which = np.where(np.isin(kind, ("leg outside", "leg inside", "foot", "sole")), np.where(arm, " fore", " hind"), "")
    side[kind == "belly"] = ""
    return kind, np.char.add(np.char.add(side, kind), which)


def head(v, f, q, share):
    """A name for each triangle of the head's image."""
    names, m = regions.NAMES, share[f].mean(1)

    def part(*wanted):
        return sum(m[:, names.index(name)] for name in wanted)

    n = q.n[f].mean(1)
    side = np.where(v[f].mean(1)[:, 1] > 0, "left ", "right ").astype("U24")
    over, under = part("frill, upper surface"), part("frill, under side")
    edge = part("frill edge")
    lean = q.over[f].mean(1)
    kind = np.full(len(f), "neck", "U24")
    face = part(*regions.FACE)
    jaw = part("throat and lower jaw")
    kind[face + jaw > 0.5] = "face"
    kind[(jaw > 0.5) & (n[:, 2] < -0.62)] = "jaw"
    kind[(over + edge * (lean > 0) > 0.5)] = "frill"
    kind[(under + edge * (lean <= 0) > 0.5)] = "frill rear"
    kind[under_horn(v)[f].min(1) > 3] = "hidden"
    side[kind != "neck"] = ""
    return kind, np.char.add(side, kind)


def lay_out(v, f, kind, name, image, least=0.35):
    """UVs for the corners of the triangles f, and the charts they lie in."""
    names, label = np.unique(name, return_inverse=True)
    fine = [FINE[image][kind[name == n][0]] for n in names]
    uv, label = atlas.lay_out(v, f, label, fine, smallest=260, share=0.05, rounds=14, margin=0.0012, least=least)
    return uv, names[label]
