"""Cones of horn, such as horns and spikes: their surface, their mesh, the skin at their foot, and what they hide of it.

A horn is described by its Cone in the frame of the part that carries it, in mm of that frame. Its sheath dips into the
skin at its foot. There the skin climbs a little way up the horn, thins out and ends in a soft uneven roll, never the
same on the left and on the right: collar(). The numbers of that skin come as a dictionary, c in here:

edge, tilt, saddle, highest: where the skin ends, in mm along the horn. That line lies higher by tilt at the angle
    highest round the horn, in degrees from ahead over up, and by saddle there and opposite. uneven is how far it
    strays from that.
length, height, blend: how far down the horn the roll reaches from its edge, how thick it is and how softly it ends
    below.
flare, flare_blend: rows of mm from the edge, up the horn positive, and how far outside the horn the flesh lies there
    that swells round the root and carries it. Let the first row lie so deep that the horn is in the body there on every
    side. Otherwise a gap may stay open.
wrinkles: rows of mm below the edge, half width and depth. follows: how far outside the horn the skin may lie where
    they begin to fade and where they are gone. Without it they follow the skin as far as it is looked for. seed: which
    of all uneven lines this is.

A plate is a horn as well. In its Cone at is the height over its foot, center and long follow its outline, and high is
half its thickness. Let high go down to almost nothing over the last tenth of the height. Then the rim is as thin at the
top as in front and behind.
"""

import numpy as np

from . import surface


class Cone:
    """The surface of a horn: at a distance along it, at an angle round it, and so many mm outside it.

    at holds rising distances along its axis from the root to the tip, and center the place of the axis at each of them.
    ahead and up are two directions square to each other in which each section lies, one for all sections or one for
    each. long is half the width of the horn along ahead, high its height over the axis along up and low its depth below
    it. An angle round the horn is in radians, 0 toward ahead and a quarter turn toward up.
    """

    def __init__(self, at, center, long, high, ahead, up, low=None):
        rows = (at, center, long, high, high if low is None else low)
        self.at, self.center, self.long, self.high, self.low = (np.asarray(a, float) for a in rows)
        self.ahead, self.up = (np.broadcast_to(np.asarray(a, float), self.center.shape) for a in (ahead, up))

    def there(self, name, at):
        """One of the arrays at other distances along the horn."""
        rows = getattr(self, name)
        if rows.ndim == 1:
            return np.interp(at, self.at, rows)
        return np.stack([np.interp(at, self.at, rows[:, k]) for k in range(3)], -1)

    def __call__(self, at, turn, out=0.0):
        at, turn, out = np.broadcast_arrays(np.asarray(at, float), turn, out)
        cos, sin = np.cos(turn)[..., None], np.sin(turn)[..., None]
        long = self.there("long", at)[..., None]
        high = np.where(sin > 0, self.there("high", at)[..., None], self.there("low", at)[..., None])
        ahead, up = self.there("ahead", at), self.there("up", at)
        normal = cos / long * ahead + sin / high * up
        normal /= np.linalg.norm(normal, axis=-1, keepdims=True)
        return self.there("center", at) + long * cos * ahead + high * sin * up + out[..., None] * normal

    def find(self, p):
        """Where places on a horn lie: how far along it, ahead of its axis and above it, and half its width there."""
        near, share = surface.from_segments(p, self.center[:-1], self.center[1:])
        which = near.argmin(1)
        row, index = which + share[np.arange(len(p)), which], np.arange(len(self.at))
        at = np.interp(row, index, self.at)
        center, ahead, up = (
            np.stack([np.interp(row, index, a[:, i]) for i in range(3)], 1) for a in (self.center, self.ahead, self.up)
        )
        away = p - center
        wide = np.interp(at, self.at, (self.long + self.high) / 2)
        return at, (away * ahead).sum(1), (away * up).sum(1), wide


def bent(base, rise, outward, diameter, oval, count=49):
    """The Cone of a horn that leaves its base in one direction and bends to another.

    The other four are rows of a distance from the base along the horn, less than 0 inside the flesh, and a value there.
    rise is an angle in degrees from straight ahead up, 180 straight back, and outward one to the left. diameter is that
    of a round horn with a section as large, and oval the height as a share of the width, which lies level. So the horn
    is diameter / sqrt(oval) wide. It may not bend through straight up: there its left and its right would change
    places. Give a Cone of your own for that.
    """
    diameter, oval = np.array(diameter, float), np.array(oval, float)
    at = np.linspace(diameter[0, 0], diameter[-1, 0], count)

    def direction(s):
        up, out = (np.deg2rad(np.interp(s, *np.array(rows, float).T)) for rows in (rise, outward))
        return np.column_stack([np.cos(out) * np.cos(up), np.sin(out), np.cos(out) * np.sin(up)])

    steps = np.diff(at)[:, None] * direction((at[1:] + at[:-1]) / 2)
    path = np.vstack([[0, 0, 0], np.cumsum(steps, axis=0)])
    path += np.array(base, float) - [np.interp(0, at, path[:, k]) for k in range(3)]
    side = np.cross((0, 0, 1), direction(at))
    side /= np.linalg.norm(side, axis=1, keepdims=True)
    radius, oval = np.interp(at, *diameter.T) / 2, np.sqrt(np.interp(at, *oval.T))
    return Cone(at, path, radius / oval, radius * oval, side, np.cross(direction(at), side))


def uneven(rng, turn, waves, size):
    """A smooth irregular swing round a full turn. waves lists how often its parts go up and down in it. creases.wavy()
    draws the same, with a choice of how much weaker the finer parts are."""
    return size * sum(rng.normal(0, k**-0.5) * np.cos(k * turn + rng.uniform(0, 2 * np.pi)) for k in waves)


def line(c, turn):
    """Where the skin ends on a horn, in mm along it, without its small swings."""
    away = turn - np.deg2rad(c["highest"])
    return c["edge"] + c["tilt"] * np.cos(away) + c["saddle"] * np.cos(2 * away)


def lowest(c):
    """Where the edge of the skin comes nearest to the root of a horn, in mm along it."""
    return line(c, np.linspace(0, 2 * np.pi, 49)).min()


def _skin_edge(c, side):
    """The wavering end line of the skin at the foot of a horn on one side of the animal, and how thick its roll is."""
    rng, turn = np.random.default_rng(c["seed"] + 50 * (side < 0)), np.linspace(0, 2 * np.pi, 49)
    edge = line(c, turn) + uneven(rng, turn, (3, 4, 5, 7), c["uneven"])
    return rng, turn, edge, c["height"] * (1 + uneven(rng, turn, (2, 3, 4, 6), 0.16))


def collar(h, cone, c, sides, sheet=None):
    """The skin at the foot of a horn. sides is (1, -1) for a horn on the left and its twin on the right, and (1,) for a
    single one, wherever it stands.

    The flesh that swells round the root is a solid whose sections stand square to the axis of the horn. On a blunt horn
    where the skin ends askew, on a plate that leans or a spike that leaves the body at a slant it has to follow the
    surface of the horn instead. Then sheet makes it a layer so many mm thick: more than the flare is high, or a gap
    stays under it, and no more than flare and horn together. In a plate the layers of both faces have to meet. If a
    pocket of a few mm stays between them, the mesh cannot follow it, and the edge of the skin crumbles.
    """
    turn, where = np.linspace(0, 2 * np.pi, 49), 0 if len(sides) > 1 else sides[0]
    # Bone and flesh swell round the root and carry the horn.
    away, more = np.array(c["flare"], float).T
    if sheet:
        layer = cone(line(c, turn) + away[:, None], turn, more[:, None] - sheet / 2)
        h.sheet(layer, sheet, blend=c["flare_blend"], side=where)
    else:
        at = c["edge"] + away
        path, ahead, up = (cone.there(name, at) for name in ("center", "ahead", "up"))
        # The up of a sweep is square to its path and to its sideways. Which of the two half heights lies there depends
        # on how ahead and up stand to the way of the horn.
        over = np.cross(path[-1] - path[0], ahead[0]) @ up[0] > 0
        names = ("long", "low", "high") if over else ("long", "high", "low")
        sections = np.column_stack([cone.there(name, at) + more for name in names] + [2 + 0 * at])
        h.sweep(path, sections, c["flare_blend"], -ahead, side=where)
    for side in sides:
        _, turn, edge, full = _skin_edge(c, side)
        behind = np.array([1.0, 0.70, 0.44, 0.24, 0.10, 0.03, 0.0])[:, None] * c["length"]
        out = np.array([-0.9, 0.0, 0.5, 0.85, 1.0, 0.75, 0.2])[:, None] * full
        rows = np.array([2.6, 2.6, 2.6, 2.5, 2.2, 1.8, 1.0])[:, None] * full
        h.sheet(cone(edge - behind, turn, out - rows / 2), rows, blend=c["blend"], side=side)


def wrinkles(h, cone, c, sides, inside, reach, middle=None):
    """Skin bunches up behind its edge, in rings that fade and break up, and end where the skin leaves the horn.

    The skin is looked for from so many mm inside the horn, less than half its thickness, up to reach mm outward. Where
    the rings of a pair of horns would cross each other, middle gives two distances from the midline: they are gone at
    the first and full at the second.
    """
    for side in sides:
        rng, turn, edge, _ = _skin_edge(c, side)
        near, far = c.get("follows", (reach, reach + reach / 15))
        for back, width, depth in c["wrinkles"]:
            at = edge - back + uneven(rng, turn, (2, 3, 5), 0.16 * back)
            fade = np.clip(0.65 + uneven(rng, turn, (1, 2, 3), 0.42), 0, 1.2)
            fade[[0, -1]] = 0.5 * (fade[0] + fade[-1])
            inner, outer = cone(at, turn, -inside), cone(at, turn)
            points = np.array([h.edge(p, q - p, reach) for p, q in zip(inner, outer)])
            off = np.linalg.norm(points - outer, axis=1)
            points = outer + (points - outer) * np.minimum(1, far / np.maximum(off, 1))[:, None]
            fade = fade * (1 - surface.step(off, near, far)) * (surface.step(points[:, 1], *middle) if middle else 1)
            h.crease(points, width, depth * fade, side, sharp=0.25)


def sheath(cone, frame, seen, hidden, around, apart, below):
    """A horn as a mesh of rings laid on its known surface, which ends in a round tip.

    A grid would show as lumps along the shaft and miss the form of the thin tip. The horn comes out of the skin at
    seen, in mm along it, and the mesh begins hidden mm before that. Each ring has so many vertices around. Two rings
    lie apart by a third of half the thickness of the horn, but by no less and no more than the two numbers of apart,
    and by below in the root, which nobody sees. frame takes the vertices to the animal.
    """
    end = cone.at[-1]
    covered, at = seen - below, [seen - hidden]
    while at[-1] < end - 1:
        thin = min(cone.there(name, at[-1]) for name in ("long", "high", "low"))
        at.append(at[-1] + (below if at[-1] < covered else np.clip(0.32 * thin, *apart)))
    at = at[0] + (np.array(at) - at[0]) * (end - at[0]) / (at[-1] - at[0])
    rings = cone(at[:, None], np.linspace(0, 2 * np.pi, around, endpoint=False))
    middle, before = rings[[-1, -2]].mean(1)
    ahead, step_on = (middle - before) / np.linalg.norm(middle - before), np.linalg.norm(middle - before)
    wide, wider = (np.linalg.norm(ring - ring.mean(0), axis=1).mean() for ring in rings[[-1, -2]])
    # The tip is a part of a ball that begins as steep as the horn ends.
    lean = np.arctan2(wider - wide, step_on)
    bend = np.linspace(lean, np.pi / 2, 6)[1:-1, None, None]
    ball = wide / np.cos(lean)
    cap = middle + np.cos(bend) / np.cos(lean) * (rings[-1] - middle) + (np.sin(bend) - np.sin(lean)) * ball * ahead
    rings = np.concatenate([rings, cap])
    rows = len(rings)
    v = np.vstack([rings.reshape(-1, 3), rings[0].mean(0), middle + (1 - np.sin(lean)) * ball * ahead])
    here = np.arange(rows * around).reshape(rows, around)
    beside = np.roll(here, -1, axis=1)
    f = [np.stack([here[:-1], beside[:-1], here[1:]], -1), np.stack([beside[:-1], beside[1:], here[1:]], -1)]
    root = np.stack([beside[0], here[0], np.full(around, len(v) - 2)], -1)
    tip = np.stack([here[-1], beside[-1], np.full(around, len(v) - 1)], -1)
    f = np.vstack([*(part.reshape(-1, 3) for part in f), root, tip])
    v = frame(v)
    volume = (v[f[:, 0]] * np.cross(v[f[:, 1]], v[f[:, 2]])).sum()
    return v, f if volume > 0 else f[:, ::-1]


def depth(points, pieces, jaw=None):
    """How many mm deep each point lies in horn. Below 0 it is free.

    pieces holds for each sheath or beak its field, the low and the high corner of a box round it, whether there is only
    this one and no twin on the right, and whether it goes with the lower jaw. mesh.Solid() makes the field of a sheath,
    and the box needs a few mm more than the sheath on every side.

    jaw tells how much each point goes with the lower jaw. Then the lower beak covers only what moves with it, and the
    upper beak only what does not: the mouth opens.
    """
    out = np.full(len(points), -1e3)
    for side in (1, -1):
        for field, low, high, single, moves in pieces:
            p = points * (1, side, 1)
            near = ((p > low) & (p < high)).all(1)
            if jaw is not None:
                near &= (jaw > 0.5) == moves
            near = np.flatnonzero(near)
            if len(near) and not (single and side < 0):
                out[near] = np.maximum(out[near], -field(p[near]))
    return out


def visible(v, f, deep, hidden, strip, rounds=12):
    """The vertices of a skin that can be seen. Nobody sees what horn covers. deep comes from depth().

    What lies deeper than hidden mm is covered. Every triangle stays of which a part comes out of the horn, and behind
    it a narrow strip that runs on under the horn, down to the depth strip and over no more than so many rounds of
    triangles. On a part that bends, such as a back with plates, let the skin close to the horn move with the bone of
    the horn. Otherwise the edge of this strip comes out.
    """
    covered = deep > hidden
    seen = np.isin(np.arange(len(v)), f[~covered[f].any(1)])  # Beside the lower beak these are several pieces.
    out = seen.copy()
    for _ in range(rounds):
        seen |= np.isin(np.arange(len(v)), f[seen[f].any(1)]) & covered & (deep < strip)
    return np.isin(np.arange(len(v)), f[seen[f].all(1) | out[f].any(1)])
