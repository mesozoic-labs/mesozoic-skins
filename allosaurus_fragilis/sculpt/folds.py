"""The folds of the skin, each side a little different, the webs of loose skin, and the one healed injury of this animal.

Folds lie where skin is pushed together or hangs: before the thigh, behind the arm, in the bends of the joints, on the
nape, under the throat, round the root of the tail. Between them the skin is smooth. They are drawn last, on the skin as
it was before the first of them, so that no fold sinks into another.
"""

import numpy as np

import arms
import feet
from adult import SIDES, SPEC, entries, joint
from sculptkit import folding
from sculptkit.field import smooth_path
from sculptkit.joints import unit

#: How far in mm from the line of a fold or from the place of the injury the skin is looked for.
REACH = 150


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
    for web in entries("webs").values():
        f.tube(web["line"], web["radii"], web["blend"])


def injury(f):
    """The healed lump on the outer side of the left shin: it rises slowly from above and ends below in a soft step."""
    for at, radii, height, pitch in SPEC["injury"]["rows"]:
        f.bump(f.trace([at], (0, 1, 0), reach=REACH)[0], radii, height, pitch=pitch, side=1)


def _along(f, rng, c, side):
    """One fold along its own line: a rounded hollow that has half its width and its depth at each place of the line."""
    line, values = np.array(c["line"], float), [np.broadcast_to(c[k], len(c["line"])) for k in ("half", "deep")]
    line, values = smooth_path(line, np.column_stack(values), 6.0)
    few = np.linspace(0, len(line) - 1, 13).round().astype(int)
    line, (half, deep) = line[few], values[few].T
    out = unit(np.array(c["out"], float))
    beside = np.cross(unit(np.gradient(line, axis=0)), out)
    stray = np.interp(np.arange(13), np.linspace(0, 12, 5), rng.normal(0, c["waver"], 5))
    line = line + (stray + rng.normal(0, c["waver"]))[:, None] * beside
    half, deep = half * rng.uniform(0.9, 1.12), deep * rng.uniform(0.85, 1.1)
    f.crease(f.trace(line, out, reach=REACH), half, deep, side)


def _rings(f, rng, c, name, side):
    """Rings of loose skin round neck, tail or belly, or behind a knee. Each runs round a part of it, sinks back or bows
    on its way and fades slowly at both ends. Some send out a branch or take one in.
    """
    path = np.array(c["path"], float)
    marks = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))])

    def skin(at, turn):
        """The skin so many mm along the path, and by so many degrees round it from below over the left side."""
        middle, ahead, behind = (np.array([np.interp(at + k, marks, one) for one in path.T]) for k in (0, 20, -20))
        way = unit(ahead - behind)
        down, a = np.array((way[2], 0, -way[0])), np.radians(turn)
        return f.edge(middle, np.cos(a) * down + np.sin(a) * np.array((0, 1, 0)), c["reach"])

    share = np.linspace(0, 1, 13)
    fade = np.interp(share, (0, 0.18, 0.4, 0.6, 0.82, 1), (0, 0.45, 1, 1, 0.45, 0))
    drawn = []
    for at, first, last, sinks, bows, half, deep in c[name]["rings"]:
        stray = np.interp(share, np.linspace(0, 1, 5), rng.normal(0, c["waver"], 5))
        ats = at + sinks * share**2 + bows * np.sin(np.pi * share) + stray
        turns = first + (last - first) * share
        drawn.append((ats, turns))
        f.crease([skin(*one) for one in zip(ats, turns)], half * (0.75 + 0.25 * fade), deep * fade, side)
    for number, where, last, apart, half, deep in c[name]["branches"]:
        ring = [one[::-1] if drawn[number][1][0] > drawn[number][1][-1] else one for one in drawn[number]]
        start = np.array([np.interp(where, share, one) for one in drawn[number]])
        end = np.array((np.interp(last, ring[1], ring[0]) + apart, last))
        ats, turns = start[:, None] + (end - start)[:, None] * share
        ats = ats + 0.18 * apart * np.sin(np.pi * share) + rng.normal(0, 0.3 * c["waver"], 13)
        f.crease([skin(*one) for one in zip(ats, turns)], half * (0.75 + 0.25 * fade), deep * fade, side)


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
        for one in c["bends"].values():
            how = {"side": side, "ahead": one["ahead"], "reach": one["reach"]}
            folding.bend(f, rng, joint(one["joint"]), one[name], one["tilt"], one["fan"], **how)
        for one in c["rings"].values():
            _rings(f, rng, one, name, side)
        for one in c["lines"].values():
            if one["side"] in (name, "both"):
                _along(f, rng, one, side)
        for places, half, high in arms.fingers().values():
            _over_the_joints(f, rng, places, half, high, arms.frames(places), SPEC["hand"]["folds"], side)
        for places, half, high in feet.toes().values():
            _over_the_joints(f, rng, places, half, high, feet.frames(places), SPEC["foot"]["folds"], side)
    return f.drawn
