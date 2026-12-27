"""Suckers: the skin they stand on, their places on an arm, their shape, room for each, and their pictures.

A sucker is turned from half a section through it: rows of radius and height above the skin, from the floor of its pit
up over the round lip and down to a collar that ends a little under the skin. Its rows are counted from the floor.
Lengths are in mm.
"""

from dataclasses import dataclass

import numpy as np
from scipy.spatial import cKDTree

from . import tones
from .creases import wavy
from .crossing import meets
from .surface import normals, step

#: Pictures of suckers to a side of their image, and pixels to a side of each picture.
TILES, TILE = 8, 160


class Skin:
    """One side of a skin, for setting things down on it. inside says which vertices belong to that side. The other side
    of a thin web would only confuse.

    reach is how far the middle of a triangle can lie from the places that hit() is asked about. Nearer to the skin than
    flat, gap() lets the triangle itself say which way the skin faces.
    """

    def __init__(self, v, f, inside, reach, flat):
        self.v, self.normal, self.reach, self.flat = v, normals(v, f), reach, flat
        self.f = f = f[inside[f].sum(1) > 1]
        self.corners, self.middles = v[f], cKDTree(v[f].mean(1))

    def first(self, p, way, tri):
        """The first of some triangles that a straight line meets: how far away and the way it faces, or None."""
        u, r, t = meets(p, way, *(self.corners[tri, i] for i in range(3)))
        good = np.flatnonzero((u >= -1e-6) & (r >= -1e-6) & (u + r <= 1 + 1e-6) & (t > 1e-6))
        if not len(good):
            return None
        i = good[t[good].argmin()]
        face = np.array([1 - u[i] - r[i], u[i], r[i]]) @ self.normal[self.f[tri[i]]]
        return t[i], face / np.linalg.norm(face)

    def hit(self, start, way, around):
        """Where straight lines first leave the skin and the way it faces there. around are points near all of the
        lines."""
        tri = np.unique(np.concatenate(self.middles.query_ball_point(around, self.reach)).astype(int))
        found = [self.first(p, w, tri) for p, w in zip(start, way)]
        if None in found:
            raise RuntimeError(f"No skin to stand on at {np.round(start[found.index(None)])}")
        return start + np.array([t for t, _ in found])[:, None] * way, np.array([face for _, face in found])

    def gap(self, p, k=8):
        """How far points are from the skin, negative inside, and the way the skin faces at the place nearest to each.
        It is looked for in the k triangles with the nearest middles."""
        _, tri = self.middles.query(p, k=k)
        a, b, c = (self.corners[tri, i] for i in range(3))
        p = p[:, None]
        n = np.cross(b - a, c - a)
        n /= np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-12)
        flat = p - ((p - a) * n).sum(-1, keepdims=True) * n
        inside = np.ones(tri.shape, bool)
        best, away = flat.copy(), np.full(tri.shape, np.inf)
        for one, two in ((a, b), (b, c), (c, a)):
            edge = two - one
            inside &= (np.cross(edge, flat - one) * n).sum(-1) >= 0
            t = np.clip(((p - one) * edge).sum(-1) / np.maximum((edge * edge).sum(-1), 1e-12), 0, 1)
            spot = one + t[..., None] * edge
            far = np.linalg.norm(p - spot, axis=-1)
            best = np.where((far < away)[..., None], spot, best)
            away = np.minimum(away, far)
        best = np.where(inside[..., None], flat, best)
        away = np.where(inside, np.linalg.norm(p - flat, axis=-1), away)
        i = away.argmin(1)[:, None]
        spot, n = (np.take_along_axis(x, i[..., None], 1)[:, 0] for x in (best, n))
        way = p[:, 0] - spot
        high = np.linalg.norm(way, axis=1)
        side = np.where((way * n).sum(1) >= 0, 1.0, -1.0)
        smooth = np.where(high[:, None] > self.flat, side[:, None] * way / np.maximum(high, 1e-9)[:, None], n)
        return side * high, smooth


def places(skin, arm, s, own, aside=0.0):
    """Where a row of suckers stands on an Arm: the points on the skin, the ways they face, and the ways they lie,
    toward the mouth.

    s are their distances from the mouth, and aside is how far they stand to the side of the middle of the arm, toward
    its side, as one number or one for each. A sucker faces away from the back of the arm, whatever the bumps of the
    skin beside it do, but to a share own the way the skin does.
    """
    out, side = arm.at(s, "out"), arm.at(s, "side")
    start = arm.at(s) + np.reshape(aside, (-1, 1)) * side
    spot, normal = skin.hit(start, -out, start)
    face = (1 - own) * -out + own * normal
    face /= np.linalg.norm(face, axis=1, keepdims=True)
    along = np.cross(side, face)
    return spot, face, along / np.linalg.norm(along, axis=1, keepdims=True)


def _turned(profile, around):
    """A sucker turned from half its section: vertices, triangles and for each vertex its row in the section. The
    vertices go round row by row, and the last one is the middle of the floor. parts.lathe() makes the same mesh, but
    it needs Blender."""
    turn, rows = np.linspace(0, 2 * np.pi, around, endpoint=False), len(profile)
    ring = np.column_stack([np.cos(turn), np.sin(turn)])
    v = np.concatenate([(profile[:, :1, None] * ring), np.repeat(profile[:, 1:, None], around, 1)], 2).reshape(-1, 3)
    index = np.arange(rows * around).reshape(rows, around)
    a, b, c, d = index[:-1], np.roll(index[:-1], -1, 1), np.roll(index[1:], -1, 1), index[1:]
    floor = np.column_stack([index[0], np.roll(index[0], -1), np.full(around, len(v))])
    f = np.concatenate([np.stack(t, -1).reshape(-1, 3) for t in ((a, c, b), (a, d, c))] + [floor])
    return np.vstack([v, [0, 0, profile[0, 1]]]), f, np.append(np.repeat(np.arange(rows), around), 0)


@dataclass
class Cup:
    """One living sucker: its section in mm, where it stands, and the ways it faces and lies.

    lean says how far to the side its top stands for each mm of height: along the way it lies, and square to that. For
    the places that places() gives, that is toward the mouth and toward the side of the arm. 0.21 are 12 degrees. oval
    is the share by which it is longer than round, and turn the angle in radians between that direction and the way it
    lies.
    """

    profile: np.ndarray
    spot: np.ndarray
    face: np.ndarray
    along: np.ndarray
    lean: np.ndarray
    oval: float
    turn: float

    def set_down(self, p):
        """The vertices of a turned sucker on the arm. The foot stays where it is, the cup leans."""
        across = np.cross(self.face, self.along)
        axis = self.face + self.lean[0] * self.along + self.lean[1] * across
        axis /= np.linalg.norm(axis)
        p = p.copy()
        p[:, :2] *= 1 + self.oval * np.cos(2 * (np.arctan2(p[:, 1], p[:, 0]) - self.turn))[:, None]
        one = self.along - (self.along @ axis) * axis
        one /= np.linalg.norm(one)
        straight = p @ np.array([self.along, across, self.face])
        leaning = p @ np.array([one, np.cross(axis, one), axis])
        share = np.clip(p[:, 2:] / self.profile[:, 1].max(), 0, 1)
        return self.spot + straight * (1 - share) + leaning * share


def make_room(cups, place, apart, ahead=1):
    """Neighbors lean away from each other until their rims are at least apart mm from each other. Where that is not
    enough they get rounder and a little smaller. This changes the cups.

    place holds two numbers for each cup, how far it stands along the way that all of them lie and how far across it:
    for cups from places() the distance from the mouth with a minus, and aside. apart is one number or one for each cup,
    of which the smaller one of two neighbors counts. Only corners are held against corners, so two cups may still touch
    if it is less than 0.08 of their width. The neighbors of a cup are the next ones in the list, as many as ahead says:
    1 in a single row, 3 in two rows side by side that are listed by their distance from the mouth.
    """

    def rim(cup):
        return cup.set_down(_turned(cup.profile[1:-2], 36)[0][:-1])

    pairs = [(i, j) for i in range(len(cups)) for j in range(i + 1, min(i + ahead + 1, len(cups)))]
    pairs = np.reshape(pairs, (-1, 2)).astype(int)
    away = place[pairs[:, 1]] - place[pairs[:, 0]]
    away = away / np.linalg.norm(away, axis=1, keepdims=True)
    least = np.broadcast_to(apart, len(cups))[pairs].min(1)
    rims, close = [rim(cup) for cup in cups], np.arange(len(pairs))
    for _ in range(60):
        gaps = np.array([cKDTree(rims[i]).query(rims[j])[0].min() for i, j in pairs[close]])
        close = close[gaps < least[close]]
        if not len(close):
            return
        for (i, j), way in zip(pairs[close], away[close]):
            for cup, toward in ((cups[i], way), (cups[j], -way)):
                if cup.lean @ toward > -0.05:
                    cup.lean -= 0.02 * toward
                else:
                    cup.oval, cup.profile = 0.8 * cup.oval, cup.profile * (0.99, 1)
        changed = np.unique(pairs[close])
        for k in changed:
            rims[k] = rim(cups[k])
        close = np.flatnonzero(np.isin(pairs, changed).any(1))
    raise RuntimeError(f"Suckers {np.unique(pairs[close]) + 1} have no room")


def meshed(cups, around):
    """All suckers as one mesh, each divided so many times round as around says: vertices, triangles, and for each
    vertex the number of its cup and its row in the section.

    The last row is the collar, which still has to be set into the skin. Skin.gap() tells how high above it each of its
    vertices is and which way is up. A small sucker needs fewer rows: leave some out of its profile after make_room().
    """
    v, f, number, row, count = [], [], [], [], 0
    for i, (cup, times) in enumerate(zip(cups, around)):
        p, t, own = _turned(cup.profile, times)
        v.append(cup.set_down(p)), f.append(t + count), row.append(own)
        number.append(np.full(len(p), i))
        count += len(p)
    return np.vstack(v), np.vstack(f), np.concatenate(number), np.concatenate(row)


def picture(number, row, dish, rim, pit, skin, seed=3):
    """Where each vertex of the suckers lies in their image, and that image. In there every sucker is a round picture
    seen from above, one of 64 that all differ a little.

    number and row are those of meshed(). dish, rim, pit and skin are L*a*b* colors: most of the sucker, the edge of its
    lip, the floor of its pit and the skin it stands on. They are made for a section of ten rows with the top of the lip
    at row 3, its widest place at row 4 and the collar at row 9. If some rows of a sucker were left out, row has to hold
    the numbers that the others have in the whole section.
    """
    count = int(row.max()) + 1
    start = np.concatenate([[0], np.flatnonzero(np.diff(number)) + 1, [len(number)]])
    rng, uv = np.random.default_rng(seed), np.empty((len(number), 2))
    order = np.concatenate([rng.permutation(TILES**2) for _ in range(len(start) // TILES**2 + 1)])
    for i, (a, b) in enumerate(zip(start[:-1], start[1:])):
        # Rings of vertices from the pit to the foot, all as long as the first one, and one in the middle of the floor.
        around = (row[a:b] != row[a]).argmax()
        turn = 2 * np.pi * (np.arange(b - a) % around) / around + rng.uniform(0, 6.3)
        away = 0.47 * (row[a:b] + 1) / count
        away[-1] = 0
        tile = np.array(divmod(order[i], TILES))
        uv[a:b] = (tile + 0.5 + away[:, None] * np.column_stack([np.cos(turn), np.sin(turn)])) / TILES

    y, x = (np.mgrid[:TILE, :TILE] + 0.5) / TILE - 0.5
    ring, turn = np.hypot(x, y) / 0.47 * count - 1, np.arctan2(y, x)
    image = np.empty((TILES * TILE, TILES * TILE, 3))
    for tile in range(TILES**2):
        tone = (rng.normal(0, 3), rng.normal(0, 1.3), rng.normal(0, 1.2))
        red = np.clip(rng.normal(0.55, 0.25), 0.1, 1)
        # The small pit in the middle stays round.
        at = ring + 0.10 * np.minimum((ring + 1) / 2, 1) * wavy(turn, rng, range(1, 9), 0.8)
        # From the floor of the pit over the lip to the foot.
        color = tones.ramp(
            at,
            [
                (-1, pit), (-0.6, pit), (-0.1, 0.5 * (pit + dish)), (0.6, dish - (15, -5, -1)),
                (2.2, dish - (6, -2, 0)), (3.2, dish + (3, 0, 0)),
                (3.9, dish), (4.35, dish + red * (rim - dish)), (4.9, dish + 0.35 * red * (rim - dish)),
                (5.8, dish - (5, -2, -1)), (7.2, dish - (13, -6, -2)), (8.2, 0.45 * dish + 0.55 * skin), (9.2, skin),
            ],
        )  # fmt: skip
        # Fine ribs run from the pit over the lip.
        ribs = int(rng.integers(34, 52))
        rib = (
            np.cos(ribs * turn + 1.4 * wavy(turn, rng, range(1, 6)))
            * step(ring, -0.2, 0.8)
            * (1 - step(ring, 3.9, 5.2))
        )
        blotch = wavy(turn, rng, range(1, 7), 0.5) * np.sin(1.1 * ring + rng.uniform(0, 6))
        color = color + np.multiply.outer(2.6 * rib + 1.3 * blotch, (1, -0.25, -0.1)) + tone
        a, b = divmod(tile, TILES)
        image[b * TILE : (b + 1) * TILE, a * TILE : (a + 1) * TILE] = color
    return uv, tones.srgb(image)[::-1]
