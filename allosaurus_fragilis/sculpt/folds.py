"""The folds of the skin, each side a little different, the webs of loose skin, and the one healed injury of this animal.

Folds lie where skin is pushed together or hangs: before the thigh, behind the arm, in the bends of the joints, on the
nape, under the throat, round the root of the tail. Between them the skin is smooth. They are drawn last, on the skin as
it was before the first of them, so that no fold sinks into another.
"""

import numpy as np

import arms
import feet
from adult import SIDES, SPEC, joint
from sculptkit import folding
from sculptkit.field import smooth_path
from sculptkit.joints import unit

#: How far in mm from a place inside the body its skin is looked for.
REACH = {"trunk": 900, "ring": 600, "bend": 330, "line": 150}


class Rolled(folding.Unfolded):
    """Takes the folds and gives them soft lips: each hollow lies on a low, broad roll of skin. Skin that is pushed
    together swells beside its folds, and a hollow without that looks like a cut.

    drawn lists the hollows for the mesh, which needs small triangles there: (side, line, half width along it).
    """

    def __init__(self, field):
        super().__init__(field)
        self.drawn = []

    def crease(self, points, width, depth, side=0, sharp=0.0):
        """See Field.crease(). From the lips to the bottom the hollow is about as deep as depth says."""
        width, depth = np.asarray(width, float), np.asarray(depth, float)
        if np.max(depth) > 0:
            self.drawn.append((side, np.asarray(points, float), np.broadcast_to(width, len(points))))
            self.field.crease(points, 2.7 * width, -0.35 * depth, side)
            depth = 1.2 * depth
        self.field.crease(points, width, depth, side, sharp)


def webs(f):
    """Soft strands of loose skin that run from the flank to the knee and from the chest to the upper arm."""
    for web in SPEC["webs"].values():
        f.tube(web["line"], web["radii"], web["blend"])


def injury(f):
    """The healed lump on the outer side of the left shin: it rises slowly from above and ends below in a soft step."""
    for at, radii, height, pitch in SPEC["injury"]:
        f.bump(f.trace([at], (0, 1, 0), reach=REACH["line"])[0], radii, height, pitch=pitch, side=1)


def _loose(f, rng, c, side):
    """One fold along its own line: a rounded hollow that fades at both ends."""
    line, _ = smooth_path(c["line"], np.zeros((len(c["line"]), 1)), 6.0)
    line = line[np.linspace(0, len(line) - 1, 13).round().astype(int)]
    out = unit(np.array(c["out"], float))
    way = unit(np.gradient(line, axis=0))
    beside = np.cross(way, out)
    stray = np.interp(np.arange(13), np.linspace(0, 12, 5), rng.normal(0, c["waver"], 5))
    line = line + (stray + rng.normal(0, c["waver"]))[:, None] * beside
    first, last = c["ends"]
    fade = np.interp(np.linspace(0, 1, 13), (0, first, 1 - last, 1), (0, 1, 1, 0))
    half, deep = c["half"] * rng.uniform(0.85, 1.15), c["deep"] * rng.uniform(0.75, 1.15)
    f.crease(f.trace(line, out, reach=REACH["line"]), half * (0.7 + 0.3 * fade), deep * fade, side, sharp=0.2)


def _around(f, place, axis, up, turn, reach):
    """Places on the skin round a joint. turn runs from 0 on its back to 180 degrees on the side of the palm."""
    a = np.radians(turn)[:, None]
    return f.trace(np.tile(place, (len(turn), 1)), np.cos(a) * up + np.sin(a) * axis, reach=reach)


def _over_the_joints(f, rng, places, half, high, frames, c, side):
    """Three fine folds over each joint of a finger or a toe, and, with creases, one on the side of the palm."""
    ways, axis, backs = frames
    size, count = np.sqrt(half[0] / 28), len(places) - 1
    arc = np.linspace(-1, 1, 9)
    for i in range(count):
        reach, last = max(half[i], high[i]) + 14, i == count - 1
        if not last:  # Behind the claw lie the wrinkles of its root.
            for k in range(-1, 2):
                away = (k * c["apart"] + rng.normal(0, 0.1 * c["apart"])) * size
                turn = rng.normal(0, 8) + arc * c["span"] * rng.uniform(0.75, 1.1)
                line = _around(f, places[i] + away * ways[i], axis, backs[i], turn, reach)
                line = line + (rng.normal(0, 0.7, 9) + 0.12 * away * arc**2)[:, None] * ways[i]
                fade = rng.uniform(0.7, 1.2) * np.sin(np.linspace(0, np.pi, 9)) ** 0.7
                f.crease(line, c["half"] * size, c["deep"] * size * fade, side, 0.3)
        if "creases" in c:
            own = c["creases"]
            turn = 180 + arc * own["span"] * rng.uniform(0.85, 1.05)
            away = rng.normal(0, 1.5) - (0.35 * high[i] if last else 0)
            line = _around(f, places[i] + away * ways[i], axis, backs[i], turn, reach)
            fade = rng.uniform(0.8, 1.15) * np.sin(np.linspace(0, np.pi, 9))
            f.crease(line, own["half"] * size, own["deep"] * size * fade, side, 0.4)


def add(field):
    """All folds. The rows of random numbers run on from one to the next, so a change of one moves those after it.
    Returns where they lie, see Rolled.drawn."""
    c, f = SPEC["folds"], Rolled(field)
    for side, name in SIDES:
        rng = np.random.default_rng(c["seed"][name])
        for one in c["flank"].values():
            folding.flank(f, rng, one, side, inside=20, reach=REACH["trunk"])
        for one in c["bends"].values():
            how = {"side": side, "ahead": one["ahead"], "reach": REACH["bend"]}
            folding.bend(f, rng, joint(one["joint"]), one[name], one["tilt"], one["fan"], **how)
        for one in c["rings"].values():
            more = {k: v for k, v in one.items() if k != "path"}
            how = {"side": side, "reach": REACH["ring"], "front": (0, 0, -1), "sharp": 0.3, "wave": 0.28, "pieces": [1]}
            folding.rings(f, rng, one["path"], **how, **more)
        for one in c["loose"].values():
            _loose(f, rng, one, side)
        for places, half, high in arms.fingers().values():
            _over_the_joints(f, rng, places, half, high, arms.frames(places), SPEC["hand"]["folds"], side)
        for places, half, high in feet.toes().values():
            _over_the_joints(f, rng, places, half, high, feet.frames(places), SPEC["foot"]["folds"], side)
    return f.drawn
