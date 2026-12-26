"""The folds of the body, each side a little different, and the loose skin that hangs from it.

Ribs and muscles that show through the skin are here too. The folds above the feet are in feet.py.
"""

import numpy as np

from sculptkit import folding
from spec import SPEC, joint


def add(f):
    c = SPEC["folds"]
    _relief(f)
    low = {"front": (0, 0, -1), "sharp": 0.35, "wave": 0.28}  # Round the neck and the tail angles count from below.
    f.tube(c["throat"]["path"], c["throat"]["radii"], blend=130)
    _webs(f, c)
    for side in (1, -1):
        rng = np.random.default_rng(31 + side)
        for name, reach in (("neck", 640), ("tail", 520)):
            part = {k: v for k, v in c[name].items() if k != "path"}
            folding.rings(f, rng, c[name]["path"], side=side, reach=reach, **part, **low)
        _bend(f, rng, "elbow", c["elbow"], side, 1)
        _bend(f, rng, "knee", c["knee"], side, -1)
        _flank(f, rng, c["flank"], side)
    folding.vent(f, np.random.default_rng(31), c["vent"], down=(-0.35, 0, -0.94))


def _relief(f):
    """What shows through the skin of a lean, strong animal: the ribs, faintly, and the soft furrows between muscles."""
    c = SPEC["relief"]
    for line in SPEC["skeleton"]["ribs_outside"].values():
        points = f.trace(1000 * np.array(line) * (1, 0.6, 1), (0, 1, 0), reach=900)
        f.crease(points, c["ribs"]["width"], -c["ribs"]["height"] * np.array([0, 0.6, 1, 1, 1, 0.7, 0]))
    for side in (1, -1):
        folding.furrows(f, np.random.default_rng(71 + side), c["grooves"].values(), side, waver=9, reach=900)


def _webs(f, c):
    """Loose skin hangs from the belly to the front of the knee, and a shorter piece behind the upper arm.

    The longer one hangs free of the belly. Its folds spread from the knee, and its edge differs from left to right.
    """
    f.sheet(c["arm_web"]["grid"], np.array(c["arm_web"]["thickness"], float)[:, None], blend=70)
    web = c["knee_web"]
    f.tube(web["free"]["path"], web["free"]["radii"], blend=45, cut=True)
    for side, name in ((1, "left"), (-1, "right")):
        edge = np.array(web["edges"][name], float)
        f.sheet([*web["grid"], edge], np.array(web["thickness"], float)[:, None], blend=45, side=side)
        rng = np.random.default_rng(5 + side)
        folding.spread(f, rng, edge, web["fan"][name], side, above=34, waver=2.2, reach=900)


def _bend(f, rng, name, c, side, ahead):
    """Loose skin at a joint: a broad soft corner, and folds in the bend. ahead: see folding.bend()."""
    own = c["left" if side > 0 else "right"]
    if "pad" in own:
        f.ellipsoid(own["pad"], c["pad"], blend=70, side=side)
    if "knob" in c:  # Bone lies right under the skin on the outside of the knee.
        f.bump(**c["knob"], side=side)
    folding.bend(f, rng, joint(name), own["folds"], c["bend"], c["fan"], side, ahead, c["reach"])


def _flank(f, rng, c, side):
    """A few long shallow folds down the side, behind the shoulder and in front of the hip."""
    for x in c["behind_shoulder"] + c["before_hip"]:
        z = np.linspace(rng.uniform(1880, 2050), rng.uniform(1150, 1300), 7)
        bow = 45 * np.linspace(-1, 1, 7) ** 2
        line = np.stack([x + rng.normal(0, 18) + bow + rng.normal(0, 9, 7), 0 * z + 200, z], 1)
        points = f.trace(line, (0, 1, 0), reach=900)
        f.crease(
            points, rng.uniform(*c["width"]), rng.uniform(*c["depth"]) * np.array([0, 0.5, 0.9, 1, 0.9, 0.5, 0]), side
        )
