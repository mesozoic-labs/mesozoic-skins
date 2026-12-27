"""The folds of the skin, each side a little different, and the loose skin that hangs from the body to the legs.

Only seven folds of the trunk are large. Between them the skin lies smooth, as on a rhinoceros. Fine rings lie under the
neck, round the root of the tail and above the feet, short folds in the bends of knee and elbow.
"""

import numpy as np
from scipy.ndimage import gaussian_filter1d

import feet
from adult import SPEC, joint
from sculptkit import folding, limbs

#: Which sides the kit counts as left and right, and the row of random numbers of each.
SIDES = {1: 41, -1: 57}


def webs(f):
    """Soft pads in the bends and the skin that hangs from the belly to the thigh and from the chest to the upper arm."""
    c = SPEC["folds"]
    for center, radii, blend in c["pads"]:
        f.ellipsoid(center, radii, blend=blend)
    for web in c["webs"]:
        f.sheet(web["grid"], np.array(web["thick"], float)[:, None], blend=web["blend"])


def _furrow(f, rng, c, side):
    """A soft wave of skin: a hollow with a narrow bottom that fades at both ends, and a rounded crest beside it."""
    line = np.array(c["line"], float)
    way = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
    share = np.linspace(0, 1, 15)
    x, z = (np.interp(share * way[-1], way, line[:, k]) for k in (0, 1))
    x = x + gaussian_filter1d(rng.normal(0, 2.2 * c["waver"], 15), 2.0, mode="nearest")
    fade = np.interp(share, (0, 0.22, 0.75, 1), (0, 1, 1, 0)) * (1 + 0.10 * np.sin(2 * np.pi * (share + rng.uniform())))
    width, depth = rng.uniform(0.92, 1.1) * c["width"], rng.uniform(0.85, 1.1) * c["depth"]
    toward, high = c["crest"]
    inside = np.column_stack([x, np.full(15, c.get("inside", 60.0)), z])
    crest = f.trace(inside + (toward * 1.9 * width, 0, 0), (0, 1, 0), reach=900)
    f.crease(f.trace(inside, (0, 1, 0), reach=900), width * (0.7 + 0.3 * fade), depth * fade, side, sharp=c["sharp"])
    f.crease(crest, 1.15 * width, -high * depth * fade, side)


def add(f):
    c = SPEC["folds"]
    for side, seed in SIDES.items():
        rng = np.random.default_rng(seed)
        for one in c["furrows"].values():
            _furrow(f, rng, one, side)
        for name, ahead in (("knee", -1), ("elbow", 1)):
            own = c[name]
            folding.bend(
                f, rng, joint(name), own["left" if side > 0 else "right"], own["tilt"], own["fan"], side, ahead, 330
            )
        fore = c["forearm"]
        center = np.array(fore["center"], float) + (0, 0, rng.normal(0, 4))
        line = {"sag": fore["sag"], "slope": fore["slope"][0 if side > 0 else 1]}
        folding.fold(f, rng, center, *fore["turn"], fore["width"], fore["depth"], reach=300, side=side, **line)
        for part in ("neck", "tail"):  # The angles count from below.
            for own in c[part]:
                more = {k: v for k, v in own.items() if k != "path"}
                folding.rings(
                    f, rng, own["path"], side=side, reach=600, front=(0, 0, -1), sharp=0.35, wave=0.28, **more
                )
    for part in feet.PARTS:
        limbs.ankle(feet.frame(part).on(f), SPEC[part]["column"], c[part]["rings"], c[part]["seed"])
        for side, seed in SIDES.items():
            rng = np.random.default_rng(seed + 5)
            for pad in c[part]["slack"]:
                limbs.slack(feet.frame(part).on(f), rng, side, *pad, size=0.7)
    folding.vent(f, np.random.default_rng(31), c["vent"], down=(-0.3, 0, -0.95))
