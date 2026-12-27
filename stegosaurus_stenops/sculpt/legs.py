"""The flesh round the long bones of the left legs, from the cuts in limb_slices of adult.json. The kit mirrors it."""

import numpy as np

from adult import SPEC, joint
from sculptkit import limbs

#: Each long bone: its joints, and which cuts belong to its leg.
BONES = {
    "thigh": ("hip", "knee", "hind"),
    "shank": ("knee", "ankle", "hind"),
    "upper_arm": ("shoulder", "elbow", "fore"),
    "forearm": ("elbow", "wrist", "fore"),
}


def _out(border, z, start, way, reach=420):
    """How far a line in side view runs from the bone to a border of the leg, given as its x at the heights z."""
    far = np.arange(5.0, reach)
    x, height = start[0] + far * way[0], start[2] + far * way[2]
    beyond = (x - np.interp(height, z, border)) * np.sign(way[0]) > 0
    return far[beyond.argmax()] if beyond.any() else reach


def rows(name):
    """Sections square to a long bone, for limbs.limb(), out of the level cuts of the leg.

    Their middles lie on the bone and the two thicknesses do the rest, or the inner side of a bend would get ribs. They
    lie under the cuts by as much as adult.json says for the upper and the lower end: there the muscles come on top. In a
    bend a section would run on into the next part of the leg: most limits it behind and in front, above and below. The
    ends are thinner still. They are hidden in the next part.
    """
    start, end, leg = BONES[name]
    c, shaft = SPEC["limbs"][name], limbs.Shaft(joint(start), joint(end))
    z, rear, front, inner, outer, _ = np.array(SPEC["limb_slices"][leg], float)[::-1].T
    out = []
    for share in np.linspace(*c["from_to"], 9):
        p = shaft(share)
        low, high = np.interp(p[2], z, inner), np.interp(p[2], z, outer)
        thick = _out(rear, z, p, -shaft.front), _out(front, z, p, shaft.front)
        out.append((share, 0, ((low + high) / 2 - p[1]) / shaft.out[1], (high - low) / 2, *thick))
    out = np.array(out)
    out[:, 2] = np.polyval(np.polyfit(out[:, 0], out[:, 2], 2), out[:, 0])
    down = np.clip(out[:, :1], 0, 1)
    above, below = np.array(c["most"], float)
    out[:, 4:] = np.minimum(out[:, 4:], above + down * (below - above))
    above, below = np.array(c["under"], float)  # On its outer side alone, on both sides, behind and in front.
    under = above + down * (below - above)
    out[:, 2] -= under[:, 0] / 2
    out[:, 3] -= under[:, 0] / 2
    out[:, 3:] -= under[:, 1:]
    out[[0, -1], 3:] *= 0.6
    return out


def add(f):
    for name, (start, end, _) in BONES.items():
        limbs.limb(f, joint(start), joint(end), rows(name), SPEC["limbs"][name]["blend"])
