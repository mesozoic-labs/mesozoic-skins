"""The web between the arms, a thin sheet that is gathered like a curtain.

In a gliding cirrate the web is far wider than the tube that its arms form. It stands in round ridges with sharp valleys between
them, which begin softly behind the head and run back unbroken. The backs of the eight arms are ridges too. Where the tube opens
toward the rim, the ridges run together and the web hangs in a few broad folds.

Everything here is drawn row by row, as the lines in which a cut across the bundle meets the skin. The line outside comes first.
The line inside follows it at the thickness of the web and runs down the sides of the arms and over their suckers' side.
"""

from dataclasses import dataclass
from functools import cache

import numpy as np
from scipy.ndimage import gaussian_filter1d

import adult
import arms
import mouth
import skeleton
from sculptkit.pattern import noise
from sculptkit.surface import step

#: Where the bundle is open, the web leaves an arm this far above its middle, as a share of its height, and lower if the arm is
#: turned with its back to the web.
SHOULDER = 0.24, 0.08
#: Flesh joins the arms round the mouth. Between these distances from the mouth, in mm, it gives way to the web alone.
FILLED = 900.0, 1250.0
#: Free arms leave at least this much room between them, in mm.
SLOT = 28.0
#: Between which shares of its length the web ends at an arm.
LAST = 0.87, 0.95
#: How far at most the rim runs out along an arm, as a share of the width of the web there.
NARROW = 0.15
#: Skin closes a crevice between the web and a thick arm that is narrower than this, in mm.
CREVICE = 6.0
#: Points on each line: over the back of an arm, across the web, and in the finished line.
BACK, WEB, LINE = 41, 241, 481
#: How round the ridges of the folds are, and at the rim all folds, in mm.
RIDGE, RIM = 25.0, 30.0


@dataclass
class Row:
    """The rows of one sector at distances s from the mouth. Each has a plane of its own: from the place where the web leaves one
    arm, straight across to where it leaves the other, and out."""

    s: np.ndarray
    start: np.ndarray
    across: np.ndarray
    out: np.ndarray
    width: np.ndarray
    #: How round the bundle is, and for both arms how far beside its middle the web leaves it and how deep below the ridges.
    radius: np.ndarray
    aside: np.ndarray
    deep: np.ndarray

    def flat(self, points):
        """Where points of every row lie in its plane."""
        away = points - self.start[:, None]
        return (away * self.across[:, None]).sum(-1), (away * self.out[:, None]).sum(-1)

    def place(self, u, y):
        return self.start[:, None] + u[..., None] * self.across[:, None] + y[..., None] * self.out[:, None]


def _dip(t, valleys, others=()):
    """How far a gathered web lies below its ridges at t: round ridges between valleys. valleys holds the places, depths and
    sharpness of all that are always there, others the same and a share from 0 to 1 for each that comes and goes."""
    if others:
        (*one, share), *rest = others
        without = _dip(t, valleys, rest)
        valleys = [np.column_stack([have, new]) for have, new in zip(valleys, one)]
        order = np.argsort(valleys[0], axis=1)
        more = _dip(t, [np.take_along_axis(x, order, 1) for x in valleys], rest)
        return without + share[:, None] * (more - without)
    places, depths, powers = (x[..., None] for x in valleys)
    out = np.zeros(np.broadcast_shapes(t.shape, (len(places), 1)))
    for i in range(places.shape[1] - 1):
        low, high = places[:, i], places[:, i + 1]
        p = np.clip((t - low) / np.maximum(high - low, 1e-6), 0, 1)
        power = np.where(p < 0.5, powers[:, i], powers[:, i + 1])
        ridge = (depths[:, i] * (1 - p) + depths[:, i + 1] * p) * (1 - (4 * p * (1 - p)) ** power)
        out = np.where((t >= low) & (t <= high), ridge, out)
    return out


def _soften(line, wide):
    """Round the corners of lines with even steps. wide is about how far each point is mixed with those around it, in mm."""
    size = np.linalg.norm(np.diff(line, axis=1), axis=2).mean(1)[:, None]
    left, count = (np.asarray(wide) / size) ** 2, line.shape[1]
    left = np.where((np.arange(count) == 0) | (np.arange(count) == count - 1), 0, left)
    index, plan = np.arange(count), []
    for far, rounds in ((1, 8), (3, 6), (7, 12)):
        most = 0.5 * far**2 * rounds
        plan.append((far, rounds, np.minimum(left / most, 1)[..., None]))
        left = np.maximum(left - most, 0)
    for far, rounds, weight in reversed(plan):
        before, after = np.maximum(index - far, 0), np.minimum(index + far, count - 1)
        for _ in range(rounds):
            line = line + 0.25 * weight * (line[:, before] + line[:, after] - 2 * line)
    return line


def _ridges(u, y):
    """How far each point of lines in a plane belongs to a ridge, from 0 to 1, and not to a valley."""
    du, dy = (np.gradient(gaussian_filter1d(x, 3, axis=1), axis=1) for x in (u, y))
    ddu, ddy = np.gradient(du, axis=1), np.gradient(dy, axis=1)
    return np.clip(2 * gaussian_filter1d((du * ddy < dy * ddu).astype(float), 4, axis=1) - 0.6, 0, 1)


def hanging(outer, at, inner, places):
    """From which place across the web to which it hangs free, for each row. Between them and the arms its outer side lies on the
    flank of an arm, and there is no inner side to it."""
    out = []
    for end in (0, 1):
        join = np.take_along_axis(inner, np.abs(places - end).argmin(1)[:, None, None], 1)
        gap = np.linalg.norm(outer - join, axis=2) + 1e6 * ((at < 0) | (at > 1) | (np.abs(at - end) > 0.4))
        out.append(np.take_along_axis(at, gap.argmin(1)[:, None], 1)[:, 0])
    return out


def _even(line, where):
    """The same lines with even steps, and the values of where there."""
    run = np.linalg.norm(np.diff(line, axis=1), axis=2).cumsum(1)
    run = np.column_stack([np.zeros(len(line)), run])
    share = np.linspace(0, 1, LINE)
    index = np.array([np.interp(share * r[-1], r, np.arange(len(r))) for r in run])
    low = np.minimum(index.astype(int), line.shape[1] - 2)
    part, i = index - low, np.arange(len(line))[:, None]
    return (
        line[i, low] * (1 - part)[..., None] + line[i, low + 1] * part[..., None],
        where[i, low] * (1 - part) + where[i, low + 1] * part,
        run[:, -1],
    )


class Sector:
    """The web between one arm and the next in skeleton.ARMS."""

    def __init__(self, index):
        names, pose = skeleton.ARMS, adult.SPEC["pose"]
        self.index = index
        self.both = [skeleton.arms()[names[(index + i) % len(names)]] for i in (0, 1)]
        letter = skeleton.SECTORS[index]
        self.depth = adult.mm("web", "depth")["ABCDE".index(letter)]
        look = pose["web"][letter if letter in "AE" else f"{letter}_{names[index].split('_')[0]}"]
        self.folds, self.deep, self.lean, self.hang = (adult.curve(look[k]) for k in ("folds", "deep", "lean", "hang"))
        self.valleys, self.open = [adult.curve(v) for v in look["valleys"]], look["open"]
        self.pleat, self.power = (adult.curve(pose["pleats"][k]) for k in ("depth", "power"))
        self.early = pose["pleats"]["early"][index]
        self.edge = adult.mm("web", "rim")
        # The rim hangs between two arms like a slack rope, so it is fastened farther out than it reaches in the middle.
        ends = [adult.value("web", "attached") * a.length for a in self.both]
        slack = adult.value("web", "sag") * np.linalg.norm(self.both[0].at(ends[0]) - self.both[1].at(ends[1]))
        self.ends = [np.clip(self.depth + slack, LAST[0] * a.length, LAST[1] * a.length) for a in self.both]
        self.free, self.out = np.array([0.0, 1.0]), [(0.0, 1.0), (0.0, 1.0)]
        lean = np.random.default_rng(60 + index).uniform(24, 34, 2)
        for i in (0, 1) * 5:
            self._run_out(i, lean[i])

    def rim(self, t):
        """How far from the mouth the web reaches, from one arm (t = 0) to the other (t = 1)."""
        t = np.clip((t - self.free[0]) / (self.free[1] - self.free[0]), 0, 1)
        drop = 0.5 * sum(self.ends) - self.depth
        hang = self.ends[0] + t * (self.ends[1] - self.ends[0]) - drop * (4 * t * (1 - t)) ** 0.85
        return hang + sum(far * np.maximum(1 - x / reach, 0) ** 2 for x, (far, reach) in zip((t, 1 - t), self.out))

    def _run_out(self, end, lean, near=60.0, reach=130.0):
        """The rim never ends square at an arm but runs out along it at the angle lean, in degrees. Find how far that takes it
        beyond the slack rope, and over which share of the way across."""
        (line, at), inside = self.lines(self.rim(self.free[end : end + 1]) - 10)
        self.free[end] = hanging(line, at, *inside)[end][0]
        run = np.append(0, np.linalg.norm(np.diff(line[0], axis=0), axis=1).cumsum())
        away = np.interp(self.free[end], at[0], run) + (1 - 2 * end) * np.array([near, reach])
        one, all_ = np.abs(np.interp(away, run, at[0]) - self.free[end]) / (self.free[1] - self.free[0])
        self.out[end] = 0.0, all_
        missing = near / np.tan(np.deg2rad(lean)) - (
            self.rim(self.free[end]) - self.rim(np.interp(away[0], run, at[0]))
        )
        most = min(130, NARROW * np.ptp(np.interp(self.free, at[0], run)))
        self.out[end] = np.clip(missing / (1 - (1 - one / all_) ** 2), 0, most), all_
        # The tip of an arm is free, and it curls.
        self.ends[end] -= max(self.rim(self.free[end]) - LAST[1] * self.both[end].length, 0)

    def opened(self, s):
        """How far the pleats have run together into the broad folds of the open end."""
        return step((s / 1000 - self.open[0]) / (self.open[1] - self.open[0]))

    def _deep(self, s, line, early):
        """The depth of one of the valleys round the bundle. Each begins at a place of its own and has its own slow waves.
        From one meter behind the mouth on they are all alike."""
        a, b, c, d = np.random.default_rng(700 + line).uniform(0, 1, 4)
        waves = 0.08 * np.sin(2 * np.pi * (s / (900 + 500 * a) + b)) + 0.05 * np.sin(2 * np.pi * (s / 430 + c))
        early = early * (1 - step((s - 250) / 750))
        return 1000 * self.pleat((s - 90 * (d - 0.5)) / 1000 + early) * (1 + waves)

    def inner(self, s):
        """The valleys between those beside the arms: the place across the web, the depth, the sharpness and the share of each."""
        found = []
        for i, valley in enumerate(self.valleys):
            place, share = valley(s / 1000).T
            place = place + 0.03 * np.sin(s / 310 + 2.1 * self.index + i) * (1 - self.opened(s))
            # A new valley begins as a soft hollow in the back of a ridge.
            power = self.power(s / 1000)
            deep = self._deep(s, 20 + 3 * self.index + i, self.early[1] * (i == 0))
            found.append((place, deep, power + (1.5 - power) * (1 - share), share))
        return found

    def _side(self, arm, s, ahead):
        """The way from the middle of an arm to its side that faces some way."""
        side = arm.at(s, "side")
        return side * np.sign((side * ahead).sum(1, keepdims=True))

    def row(self, s):
        s = np.asarray(s, float)
        backs = [a.at(s) + 0.5 * a.at(s, "tall")[:, None] * a.at(s, "out") for a in self.both]
        axis, apart = skeleton.axis(np.clip(s, -300, 3000)), np.linalg.norm(backs[1] - backs[0], axis=1)
        radius = np.clip(0.5 * sum(np.linalg.norm((b - axis)[:, 1:], axis=1) for b in backs), 400, 900)
        ahead = (backs[1] - backs[0]) / apart[:, None]
        roots, asides, depths = [], [], []
        for i, arm in enumerate(self.both):
            turn, tall, out = 1 - 2 * i, 0.5 * arm.at(s, "tall"), arm.at(s, "out")
            # Behind the head the ridges are all alike: each takes the same share of the way from one arm to the next.
            alike = 0.5 * apart / (2 + sum(v(s / 1000)[:, 1] for v in self.valleys))
            turned = step((np.rad2deg(np.arcsin(-turn * (out * ahead).sum(1))) - 12) / 28)
            shoulder = SHOULDER[0] + turned * (SHOULDER[1] - SHOULDER[0])
            deep = self._deep(s, 2 * ((self.index + i) % 8) + 1 - i, self.early[2 * i])
            deep = deep + self.opened(s) * ((1 - 2 * shoulder) * tall - deep)
            aside = alike
            for _ in range(4):
                height = tall - aside**2 / (2 * radius) - deep
                aside = alike + step((s - 200) / 1000) * (arms.back(arm, s, height) - alike)
            roots.append(arm.at(s) + aside[:, None] * self._side(arm, s, turn * ahead) + height[:, None] * out)
            asides.append(aside), depths.append(deep)
        across = roots[1] - roots[0]
        width = np.linalg.norm(across, axis=1)
        across = across / width[:, None]
        out = sum(arm.at(s, "out") for arm in self.both)
        out -= (out * across).sum(1, keepdims=True) * across
        out /= np.linalg.norm(out, axis=1, keepdims=True)
        return Row(s, roots[0], across, out, width, radius, np.array(asides), np.array(depths))

    def height(self, row, t):
        """How far the outer skin of the web lies outside the straight way across, at shares t of it."""
        s, wide, radius, open_ = (x[:, None] for x in (row.s, row.width, row.radius, self.opened(row.s)))
        # The pleats: every ridge reaches up to the round outline of the bundle.
        top = row.deep - row.aside**2 / (2 * row.radius)
        outline = top[0][:, None] * (1 - t) + top[1][:, None] * t + wide**2 / (2 * radius) * t * (1 - t)
        ends, power = np.zeros((len(s), 2)) + (0, 1), self.power(s / 1000) + (0, 0)
        pleats = _dip(t, (ends, top.T * (1 - open_), power), self.inner(row.s))
        # The broad folds of the open end. Some of the pleats run on across them.
        share = np.clip(s / self.depth, 0, 1.2)
        count, place = self.folds(share), t + self.lean(share) * np.sin(np.pi * t)
        wave = np.sqrt(np.sin(np.pi * (count * (place - 0.5) + 0.5)) ** 2 + 0.03)
        beside = step(np.minimum(t, 1 - t) / 0.16)
        sink = np.minimum(1000 * self.deep(share), 0.5 * wide / count) * (1.1 - wave) * beside
        sink += np.clip(1000 * self.hang(share), -0.35 * wide, 0.45 * wide) * np.sin(np.pi * t) ** 1.3
        return outline + open_ * (0.5 * self.thick(s, t) * beside - sink - outline) - pleats

    def thick(self, s, t):
        """How thick the web is. It is thickest beside the arms."""
        thick = (
            1000
            * np.interp(s / self.depth, *adult.value("web", "thickness").T)
            * (1.24 - 0.3 * step(np.minimum(t, 1 - t) / 0.16))
        )
        return np.maximum(thick, self.edge * step(1 - (self.rim(t) - s) / 60))

    def _drift(self, row, t, y, ends):
        """Nothing in soft tissue is ruled with a straightedge. The drift begins where the web has left both arms, at the shares
        ends of the way across."""
        size = 1000 * adult.curve([[0, 0], [0.25, 0.004], [0.7, 0.018], [1, 0.035]])(
            (row.s[:, None] + 120) / (self.rim(t) + 120)
        )
        spot = row.place(row.width[:, None] * t, y).reshape(-1, 3) / 420
        drift = np.stack([noise(spot, 1, 2, 31 + self.index + 7 * k).reshape(y.shape) for k in range(3)], -1)
        free = np.minimum(t - np.maximum(ends[:, :1], 0), np.minimum(ends[:, 1:], 1) - t)
        return drift * (size * step(free / 0.2))[..., None]

    def _backs(self, row):
        """The skin over the backs of both arms, from their middle to where the web leaves them."""
        s, x = row.s[:, None], np.sin(0.5 * np.pi * np.linspace(0, 1, BACK))
        for i, arm in enumerate(self.both):
            tall, wide = (0.5 * arm.at(row.s, n)[:, None] for n in ("tall", "wide"))
            aside, deep = row.aside[i][:, None], row.deep[i][:, None]
            # Near the head it is a ridge like all others, farther out it has the shape of the arm.
            pleat = (
                tall - (x * aside) ** 2 / (2 * row.radius[:, None]) - deep * (1 - (1 - x**2) ** self.power(s / 1000))
            )
            free = tall * np.sqrt(1 - np.minimum(x * aside / (arms.BACK * wide), 1) ** 2)
            high = pleat + step((s - 700) / 700) * (free - pleat)
            side = self._side(arm, row.s, (1 - 2 * i) * row.across)[:, None]
            yield (
                arm.at(row.s)[:, None] + (x * aside)[..., None] * side + high[..., None] * arm.at(row.s, "out")[:, None]
            )

    def _under(self, row, outer, where, count=361):
        """The underside of the web, everywhere at its thickness from the outer skin: places across, and how far out it lies."""
        u, y = row.flat(outer)
        thick = self.thick(row.s[:, None], np.clip(where, 0, 1))
        at, low = np.linspace(u.min(1), u.max(1), count, axis=1), np.empty((len(u), count))
        for i in range(len(at)):
            room = thick[i] ** 2 - (at[i][:, None] - u[i]) ** 2
            low[i] = np.where(room > 0, y[i] - np.sqrt(np.maximum(room, 0)), np.inf).min(1)
        # Round the mouth flesh fills the space between the arms, down to the round hollow in their middle.
        filled = 1 - step((row.s - FILLED[0]) / (FILLED[1] - FILLED[0]))
        room = mouth.cavity(row.s)
        out = row.out[:, 1:] / room
        away = (row.place(at, 0 * at) - skeleton.axis(row.s)[:, None])[..., 1:] / room[:, None]
        a, b, c = (out**2).sum(1)[:, None], (away * out[:, None]).sum(-1), (away**2).sum(-1) - 1
        flesh = np.minimum(low, (np.sqrt(np.maximum(b**2 - a * c, 0.2 * a)) - b) / a)
        return at, low + filled[:, None] * (flesh - low)

    def _flanks(self, row, soft=36.0):
        """The skin of both arms from the middle of their suckers' side up to their backs, with places in the plane of the row."""
        s, angle = row.s, np.deg2rad(np.arange(-90, 81))
        middles = [row.flat(arm.at(s)[:, None])[0][:, 0] for arm in self.both]
        for i, arm in enumerate(self.both):
            turn = 1 - 2 * i
            side = self._side(arm, s, turn * row.across)[:, None]
            x, y = arms.section(arm, s[:, None], angle[None])
            points = arm.at(s)[:, None] + x[..., None] * side + y[..., None] * arm.at(s, "out")[:, None]
            u, high = row.flat(points)
            # Where the arms are crowded they press each other flat.
            room = turn * (0.5 * sum(middles)[:, None] - u) - 0.5 * SLOT
            give = turn * (np.minimum(room, 0) - np.maximum(soft - np.abs(room), 0) ** 2 / (4 * soft))
            yield points + give[..., None] * row.across[:, None], u + give, high

    def _inside(self, row, outer, where):
        """The line inside: over the suckers' side of one arm, up its flank, along the web and down the other arm. Also the
        shares of the way across at which the web begins and ends there."""
        at, low = self._under(row, outer, where)
        flanks = list(self._flanks(row))
        lines, places, web_ends = [], [], []
        for i in range(len(row.s)):
            ends = []
            for points, u, high in flanks:
                # Follow the arm to where it passes into the web, from its lowest place on: an arm may be rolled so far that its
                # suckers' side begins above the web. Skin closes a gap too narrow for a hand.
                thick = np.ptp(high[i])
                over = high[i] - np.interp(u[i], at[i], low[i]) + 0.05 * thick + CREVICE * step((thick - 45) / 45)
                first = int(high[i].argmin()) + 1
                k = int(np.argmax(np.append(over[first:] > 0, True))) + first
                k = min(k, len(over) - 1)
                stop = k - 1 + np.clip(over[k - 1] / min(over[k - 1] - over[k], -1e-9), 0, 1)
                ends.append(
                    np.column_stack(
                        [np.interp(np.linspace(0, stop, 161), np.arange(len(over)), c) for c in points[i].T]
                    )
                )
            u0, u1 = ((e[-1] - row.start[i]) @ row.across[i] for e in ends)
            u = u0 + (u1 - u0) * np.linspace(0, 1, WEB)[1:-1]
            web = row.start[i] + u[:, None] * row.across[i] + np.interp(u, at[i], low[i])[:, None] * row.out[i]
            lines.append(np.vstack([ends[0], web, ends[1][::-1]]))
            on = np.linspace(-1, 0, 161)
            places.append(np.concatenate([on, np.linspace(0, 1, WEB)[1:-1], 1 - on[::-1]]))
            web_ends.append((u0, u1))
        return np.array(lines), np.array(places), np.array(web_ends) / row.width[:, None]

    def lines(self, s):
        """The lines outside and inside at distances s from the mouth, from the middle of one arm to the middle of the next.

        Both come as points in even steps, with how far across the web each lies: 0 to 1, and beyond that over the arms.
        """
        row = self.row(s)
        t = np.linspace(0, 1, WEB)
        t = 0.5 * (t + 0.5 - 0.5 * np.cos(np.pi * t))[None]
        web = self.height(row, t)
        one, two = self._backs(row)
        outer = np.concatenate([one[:, :-1], row.place(row.width[:, None] * t, web), two[:, -2::-1]], 1)
        on = np.linspace(-1, 0, BACK)[:-1]
        where = np.concatenate([on, t[0], 1 - on[::-1]])[None] + 0 * row.s[:, None]
        s = row.s[:, None]
        small = np.minimum(1, sum(arm.at(s, "tall") for arm in self.both) / 400)

        def corner(at, long, wide, base):
            """How soft a line is: skin runs from the arm into the web in a round corner."""
            return small * (base + (wide - base) * np.exp(-0.5 * (self._gap(at, long) / (2.2 * wide)) ** 2))

        outer, where, long = _even(outer, where)
        soft = np.maximum(
            corner(where, long, 4 + 9.5 * step((s - 2300) / 1100), 4.0), RIDGE * _ridges(*row.flat(outer))
        )
        # At its free rim every fold of the web opens into a wave.
        free = (
            step(1 - (self.rim(where) - s) / 700)
            * step((self._gap(where, long) - 15) / 90)
            * ((where > 0) & (where < 1))
        )
        outer = _soften(outer, np.maximum(soft, RIM * free))
        inner, places, ends = self._inside(row, outer, where)
        inner, places, long = _even(inner, places)
        inner = _soften(inner, corner(places, long, 14.0, 6.0))
        drift = self._drift(row, t[:, ::8], web[:, ::8], ends)
        out = []
        for line, at in ((outer, where), (inner, places)):
            # Both sides of the web drift alike, the arms stay where they are.
            across = np.where((at > 0) & (at < 1), row.flat(line)[0] / row.width[:, None], 0)
            index = np.array([np.interp(a, t[0, ::8], np.arange(drift.shape[1])) for a in across])
            lower = np.minimum(index.astype(int), drift.shape[1] - 2)
            part, i = (index - lower)[..., None], np.arange(len(line))[:, None]
            line = line + drift[i, lower] * (1 - part) + drift[i, lower + 1] * part
            out.append((line, at))
        return out

    @staticmethod
    def _gap(at, long):
        """How far each point is along its line from the nearer of the two places where web and arm meet, in mm."""
        run = np.linspace(0, 1, LINE)[None] * long[:, None]
        joins = [np.take_along_axis(run, np.abs(at - end).argmin(1)[:, None], 1) for end in (0, 1)]
        return np.minimum(*(np.abs(run - j) for j in joins))


@cache
def sectors():
    return [Sector(i) for i in range(len(skeleton.ARMS))]


@cache
def _round_the_head():
    """For each sector the ridges and valleys behind the head, as angles round the axis at distances from the mouth."""
    s = np.arange(-400.0, 901, 25)
    axis, out = skeleton.axis(s)[:, None], []
    for sector in sectors():
        row, inner = sector.row(s), sector.inner(s)
        t = np.column_stack([0 * s, *(place for place, *_ in inner), 0 * s + 1])
        backs = [a.at(s) + 0.5 * a.at(s, "tall")[:, None] * a.at(s, "out") for a in sector.both]
        web = row.place(row.width[:, None] * t, sector.height(row, t))
        points = np.concatenate([backs[0][:, None], web, backs[1][:, None]], 1) - axis
        out.append(
            (np.unwrap(-np.arctan2(points[..., 2], points[..., 1]), axis=1), row.deep, inner, sector.power(s / 1000))
        )
    return s, out


def dents(points):
    """How deep the pleats lie below the round outline of the body at points near it, for the part of the skin that is meshed from
    a field. They are the same pleats as in Sector.lines()."""
    out = np.zeros(len(points))
    s, table = _round_the_head()
    back = skeleton.MOUTH[0] - points[:, 0]
    away = points - skeleton.axis(back)
    near = np.flatnonzero((back > s[0]) & (np.linalg.norm(away[:, 1:], axis=1) > 300))
    if not len(near):
        return out
    at, turn = np.clip(back[near], s[0], s[-1]), -np.arctan2(away[near, 2], away[near, 1])

    def here(column):
        return np.interp(at, s, column)

    for angle, deep, inner, power in table:
        first, *between, last = (here(a) for a in angle.T)
        t = first + (turn - first) % (2 * np.pi)
        own = np.flatnonzero(t <= last)
        if not len(own):
            continue
        # The backs of the arms are ridges too: each goes on to the valley on its other side.
        one, *middle, two = between
        places = np.column_stack([2 * first - one, one, two, 2 * last - two])
        depths, sharp = np.column_stack([here(deep[i]) for i in (0, 0, 1, 1)]), here(power)[:, None] + np.zeros(4)
        others = [[place[own], *(here(x)[own] for x in more)] for place, (_, *more) in zip(middle, inner)]
        out[near[own]] = _dip(t[own, None], (places[own], depths[own], sharp[own]), others)[:, 0]
    # Those that run to the eyes end at the lids.
    lid = np.linalg.norm(np.column_stack([points[:, 0], np.abs(points[:, 1]), points[:, 2]]) - skeleton.EYE, axis=1)
    return out * step((np.linalg.norm(away[:, 1:], axis=1) - 300) / 80) * step((lid - 118) / 90)
