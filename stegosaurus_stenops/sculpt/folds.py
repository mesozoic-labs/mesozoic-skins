"""The folds of the skin, each side a little different, and the loose skin that hangs from the body to the legs.

Only a few folds of the trunk are large. Between them the skin lies smooth, as on a rhinoceros. Fine rings lie under the
neck, round the root of the tail and above the feet, short folds in the bends of knee and elbow.
"""

import copy

import numpy as np
from scipy.ndimage import gaussian_filter1d

import feet
from adult import SPEC, joint
from sculptkit import folding, limbs

#: The seed of the random numbers of each side: 1 is the left one, -1 the right one.
SEEDS = {1: 41, -1: 57}
#: How far in mm from a place inside the body its skin is looked for.
REACH = {"trunk": 900, "ring": 600, "bend": 330, "forearm": 300}


class Unfolded:
    """A field that looks for the skin as it was before the first fold, and takes the folds itself.

    Everything is drawn on the left side, the folds of the right side too. There they would sink into those of the left
    one and come out up to twice as deep.
    """

    def __init__(self, field):
        self.field, before = field, copy.deepcopy(field)
        self.edge, self.trace = before.edge, before.trace

    def __getattr__(self, name):
        return getattr(self.field, name)


def webs(f):
    """Soft pads in the bends and the skin that hangs from the belly to the thigh and from the chest to the upper arm."""
    c = SPEC["folds"]
    for center, radii, blend in c["pads"]:
        f.ellipsoid(center, radii, blend=blend)
    for web in c["webs"]:
        f.sheet(web["grid"], np.array(web["thick"], float)[:, None], blend=web["blend"])


def _furrow(f, rng, c, side):
    """A soft wave of skin: a hollow with a narrow bottom that fades at both ends, and a rounded crest beside it.

    ends: over what share of its length it fades in and out, and what share of its depth is left at its lower end. A
    fold that runs on into a web of skin does not end there.
    """
    line = np.array(c["line"], float)
    way = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
    share = np.linspace(0, 1, 15)
    x, z = (np.interp(share * way[-1], way, line[:, k]) for k in (0, 1))
    x = x + gaussian_filter1d(rng.normal(0, 2.2 * c["waver"], 15), 2.0, mode="nearest")
    first, last, low = c.get("ends", (0.22, 0.25, 0.0))
    fade = np.interp(share, (0, first, 1 - last, 1), (0, 1, 1, low))
    fade *= 1 + 0.10 * np.sin(2 * np.pi * (share + rng.uniform()))
    width, depth = rng.uniform(0.92, 1.1) * c["width"], rng.uniform(0.85, 1.1) * c["depth"]
    toward, high = c["crest"]
    inside, reach = np.column_stack([x, np.full(15, 60.0), z]), REACH["trunk"]
    crest = f.trace(inside + (toward * 1.9 * width, 0, 0), (0, 1, 0), reach=reach)
    f.crease(f.trace(inside, (0, 1, 0), reach=reach), width * (0.7 + 0.3 * fade), depth * fade, side, sharp=c["sharp"])
    f.crease(crest, 1.15 * width, -high * depth * fade, side)


def add(field):
    """All folds. The rows of random numbers run on from one to the next, so a change of one moves those after it."""
    c, f = SPEC["folds"], Unfolded(field)
    for side, seed in SEEDS.items():
        rng = np.random.default_rng(seed)
        for one in c["furrows"].values():
            _furrow(f, rng, one, side)
        for name, ahead in (("knee", -1), ("elbow", 1)):
            own, rows = c[name], c[name]["left" if side > 0 else "right"]
            folding.bend(f, rng, joint(name), rows, own["tilt"], own["fan"], side, ahead, REACH["bend"])
        fore = c["forearm"]
        center = np.array(fore["center"], float) + (0, 0, rng.normal(0, 4))
        line = {"sag": fore["sag"], "slope": fore["slope"][0 if side > 0 else 1]}
        how = {"reach": REACH["forearm"], "side": side}
        folding.fold(f, rng, center, *fore["turn"], fore["width"], fore["depth"], **how, **line)
        for part in ("neck", "tail"):  # The angles count from below.
            for own in c[part]:
                more = {k: v for k, v in own.items() if k != "path"}
                folding.rings(
                    f, rng, own["path"], side=side, reach=REACH["ring"], front=(0, 0, -1), sharp=0.35, wave=0.28, **more
                )
    for part in feet.PARTS:
        limbs.ankle(feet.frame(part).on(f), SPEC[part]["column"], c[part]["rings"], c[part]["seed"])
        for side, seed in SEEDS.items():
            rng = np.random.default_rng(seed + 5)
            for pad in c[part]["slack"]:
                # size only scales by how much a pad moves by chance, on both feet alike.
                limbs.slack(feet.frame(part).on(f), rng, side, *pad, size=0.7)
    folding.vent(field, np.random.default_rng(31), c["vent"], down=(0, 0, -1))  # So from and to hold on the skin.
