"""Mantle and head: one smooth bag without a neck, the free edge of the mantle below and at the sides with a dark pocket
behind it, and the domes of the eyes with their lids."""

from functools import cache

import numpy as np

import adult
import funnel
import skeleton
from sculptkit.dense import Field
from sculptkit.surface import ease, step

#: The size of the finest detail in mm.
GRAIN = 0.15
#: The bag ends between the bases of the arms: x, half width, half height. The arms carry the outline on from there.
FRONT = ((2.5, 15.7, 15.5), (5.5, 14.2, 14.2), (8.0, 11.5, 11.5))
#: The free wall of the mantle stands so many mm over the head and the funnel.
GAP = adult.value("body", "lip_over_funnel") - adult.value("body", "lip")
#: So far in front of the edge of the mantle, in mm, the head comes back to the outline of the body: in the middle of
#: the belly, and at the sides where the opening ends.
RETURN = 14.0, 5.0
#: In degrees from the middle of the belly: where the opening is shut, where the edge of the mantle sinks into the
#: flank, by how many mm it bends back there, and where a shallow fold begins and ends that goes on beyond it. One
#: degree is 0.3 mm. Gaps end bluntly, because the grid would lose one that gets thinner and thinner.
SHUT, ENDS, BACK, FOLD = (84, 90), (74, 100), 3.0, (90, 104, 108, 134)
#: On the left all this lies so many degrees lower than on the right.
UNLIKE = 6.0
#: The mantle ends in an ellipsoid: its middle and half axes in mm, and between which x it takes over from the loft. The
#: loft alone would end in a flat cone, because its sections stand 0.9 mm apart.
ROUND_END, CAP = np.array([(-107.4, 0.0, 0.0), (20.6, 21.0, 17.65)]), (-124.0, -114.0)
#: The hole between the lids ends so many mm in front of the middle of the eyeball. That is well behind the line where
#: ball and skin meet, so that this line runs along the straight wall of the hole and not through its bottom.
HOLE = 3.9
#: Over so many mm the edge of the lids rounds down to the eyeball.
ROUNDED = 0.8


@cache
def bag():
    """Mantle and head as one body. Their skin over the root of the funnel is raised by what the funnel needs."""
    rows = np.vstack([adult.stations(), FRONT])
    rows[0, 1:] = 0.3
    x, wide, tall = rows.T
    f = Field(GRAIN)
    return f.loft(np.column_stack([x, wide, -tall, tall, 0 * x, 0 * x + 2.0]), 8)


def smallest(a, b, soft):
    """The nearer of two bodies, which flow into each other over a length in mm."""
    share = np.maximum(soft - np.abs(a - b), 0) / soft
    return np.minimum(a, b) - 0.25 * soft * share * share


def largest(a, b, soft):
    return -smallest(-a, -b, soft)


def outline(points):
    """How far points are from the closed bag, before the mantle is cut open, and how much higher than the head and neck
    alone it lies there: its edge bulges over the root of the funnel."""
    plain = bag()(points)
    near = np.flatnonzero(points[:, 0] < CAP[1])
    half = ROUND_END[1] * (1, *2 * (adult.wider(-128.0),))
    q = (points[near] - ROUND_END[0]) / half
    size = np.linalg.norm(q, axis=1)
    cap = size * (size - 1) / np.maximum(np.linalg.norm(q / half, axis=1), 1e-6)
    plain[near] += (1 - step(points[near, 0], *CAP)) * (cap - plain[near])
    d = plain.copy()
    some = np.flatnonzero(
        (points[:, 2] < 0) & (points[:, 0] > -60) & (points[:, 0] < -22) & (np.abs(points[:, 1]) < 18)
    )
    p = points[some]
    # Both flow into each other below, which alone raises the wall by a part of a millimeter.
    lifted = funnel.outside(p) - GAP - adult.value("body", "lip") + 0.6
    # The bulge begins softly inside the mantle and ends at its edge.
    lifted += 6 * (1 - step(p[:, 0], -58, -44)) + 6 * step(p[:, 0], -33, -23)
    d[some] = smallest(d[some], lifted, 4.0)
    return d, plain - d


@cache
def _edge():
    x, y, z = adult.value("body", "opening").T
    wide, tall = adult.curve(adult.stations())(x).T
    angle = np.rad2deg(np.arctan2(y / wide, -z / tall))
    order = np.argsort(angle)
    return adult.curve(np.column_stack([angle, x])[order])


def beside_edge(points):
    """How far in front of the edge of the mantle points lie, along x, and how many degrees from the middle of the
    belly."""
    x, y, z = points.T
    wide, tall = adult.curve(adult.stations())(x).T
    angle = np.rad2deg(np.arctan2(np.abs(y) / np.maximum(wide, 1), -z / np.maximum(tall, 1)))
    # A soft edge is not quite even, and the left differs from the right.
    turn = np.deg2rad(angle * np.sign(y))
    loose = 0.8 * np.sin(2.3 * turn + 0.8) + 0.45 * np.sin(5.1 * turn - 0.4)
    ahead = x - _edge()(angle) - loose
    angle = angle + 0.5 * UNLIKE * np.sign(y) * step(angle, 45, 75)
    return ahead + BACK * step(angle, 78, 115) ** 1.5, angle


def opened(points, d, lifted):
    """The two bodies that the skin forms where the mantle is open, from what outline() gives: how much deeper than the
    closed bag the flesh of head and neck lies, and the distance to the wall of the mantle, which ends in a round lip
    and stands free over that flesh with a narrow gap. The third value says how far below the wall points lie. In front
    of its edge that wall is thought to go on and to rise, slowly at first."""
    lower, wall, below = np.zeros(len(points)), np.full(len(points), 99.0), np.full(len(points), 99.0)
    ahead, angle = beside_edge(points)
    deep = adult.value("body", "pocket")
    some = np.flatnonzero((ahead > -deep - 2) & (ahead < RETURN[0] + 1) & (angle < ENDS[1]) & (d > -9) & (d < 9))
    a, t, wide = ahead[some], -d[some], 1 - step(angle[some], *ENDS)
    # Toward its ends the lip gets thinner, and the step from the mantle down to the head lower.
    lip = adult.value("body", "lip") * (1 - 0.6 * step(angle[some], 66, 92))
    low = (lip + GAP) * wide
    thick = lip + (adult.value("body", "wall") - lip) * step(-a, 0, deep)
    # In front of the edge the head comes back to the outline. Behind it a gap goes on under the wall, up to its blunt
    # end.
    way = RETURN[0] + (RETURN[1] - RETURN[0]) * step(angle[some], 25, ENDS[1])
    ends = np.maximum(step(-a, deep - 2, deep), step(angle[some], *SHUT) * step(-a, 0, 1.5))
    under = thick + (low - lip) * (1 - ends) - 0.6 * ends
    under = np.where(a > 0, low * (1 - ease(a / way)), np.maximum(under, 0.5 * thick * step(-a, 0, 1.5)))
    # Only the wall bulges over the funnel. The two depths pass softly into each other.
    lower[some] = (under**4 + (lifted[some] * (1 - step(-a, deep - 6, deep - 2))) ** 4) ** 0.25
    half = 0.5 * thick
    wall[some] = np.hypot(t - half, np.maximum(a + 0.5 * lip, 0)) - half
    below[some] = t - thick + 0.12 * (np.hypot(a, 1) + a) + 0.13 * np.maximum(a, 0) ** 2
    return lower, wall, below


def fold(points):
    """How much deeper the skin lies where the edge of the mantle runs on as a soft fold beyond the end of the
    opening."""
    out, some = np.zeros(len(points)), np.flatnonzero((points[:, 0] > -46) & (points[:, 0] < -24) & (points[:, 2] > -9))
    ahead, angle = beside_edge(points[some])
    along = step(angle, *FOLD[:2]) * (1 - step(angle, *FOLD[2:]))
    out[some] = along * (0.32 * np.exp(-(((ahead - 0.5) / 1.3) ** 2)) - 0.12 * np.exp(-(((ahead + 2.2) / 1.6) ** 2)))
    return out


def rolled(points):
    """The edge of the mantle is a soft roll of muscle: its lip stands out a little, and the skin sinks in behind it.
    Over the funnel, where the wall bulges anyway, it does not."""
    out, some = np.zeros(len(points)), np.flatnonzero((points[:, 0] > -50) & (points[:, 0] < -27))
    ahead, angle = beside_edge(points[some])
    here = (1 - step(angle, 74, 104)) * (0.75 + 0.25 * np.sin(3.1 * np.deg2rad(angle * np.sign(points[some, 1])) + 1))
    out[some] = here * 0.30 * np.exp(-(((ahead + 5.5) / 2.6) ** 2))
    out[some] -= here * step(angle, 12, 34) * 0.20 * np.exp(-(((ahead + 0.9) / 1.4) ** 2))
    return out


def domes(points):
    """How far points are from the round tops of the bulges of both eyes. The skin on the ball gets thicker from the
    edge of the opening to the end of the ring round it."""
    dome, ball, cover = (adult.value("eye", name) for name in ("dome", "ball", "cover"))
    more = (cover - 0.5 * (dome - ball)) * step(lids(points)[3], 0.2, adult.value("eye", "ring"))
    return from_eye(points) - 0.5 * dome - more


def from_eye(points):
    """How far points are from the middle of the eyeball on their side."""
    return np.linalg.norm(points * (1, 0, 1) + np.abs(points) * (0, 1, 0) - skeleton.EYE, axis=1)


@cache
def sight():
    """The left eye: forward, up its face, and the way it looks."""
    up = np.deg2rad(adult.value("eye", "looks_up"))
    look = np.array([0.0, np.cos(up), np.sin(up)])
    ahead = np.array([1.0, 0, 0])
    return ahead, np.cross(ahead, look) * (1 if np.cross(ahead, look)[2] > 0 else -1), look


def lids(points):
    """Where points lie as the eye on their side sees them, forward, up its face and along the way it looks, and how far
    they are from the hole between the lids."""
    p = np.column_stack([points[:, 0], np.abs(points[:, 1]), points[:, 2]]) - skeleton.EYE
    u, v, w = (p @ way for way in sight())
    wide, tall = adult.value("eye", "opening") / 2
    # A little flatter below than above.
    high = np.where(v > 0, 1.04 * tall, 0.96 * tall)
    size = ((np.abs(u) / wide) ** 2.15 + (np.abs(v) / high) ** 2.15) ** (1 / 2.15)
    slope = np.hypot(np.abs(u) / wide**2, np.abs(v) / high**2) / np.maximum(size, 1e-6)
    away = (size - 1) / np.maximum(slope, 1e-6)
    away = np.where(size < 0.05, -tall, away)
    return u, v, w, away


def beside_lids(points):
    """How far points in front of the eyes lie from the edge of the lids. Below the front of the eyeball, where nobody
    sees the skin, the depth counts more than twice."""
    *_, w, away = lids(points)
    deep = np.maximum(0.5 * adult.value("eye", "ball") - 0.2 - from_eye(points), 0)
    return np.where(w > 1, np.hypot(away, 2.5 * deep), np.inf)


def rims(points):
    """The smooth ring of skin round the opening of the eye: a thin rolled edge, and a soft fold where the ring ends.
    The fold is deepest below and behind, where the lid slides, and hardly there above."""
    u, v, w, away = lids(points)
    ring, turn = adult.value("eye", "ring"), np.arctan2(v, u)
    near = step(w, 1, 4) * (np.hypot(u, v) < 12)
    low = (0.5 - 0.5 * np.sin(turn + 0.45)) ** 1.5
    roll = -0.07 * np.exp(-(((away - 0.45) / 0.5) ** 2))
    fold = (0.015 + 0.15 * low) * np.exp(-(((away - ring - 0.1 - 0.5 * low) / (0.4 + 0.2 * low)) ** 2))
    beyond = -0.07 * low * np.exp(-(((away - ring - 1.6) / 0.8) ** 2))
    return near * (roll + fold + beyond)


def cut_eyes(points, d):
    """Open the lids down to the eyeball."""
    some = np.flatnonzero(np.linalg.norm(points * (1, 0, 1) - skeleton.EYE * (1, 0, 1), axis=1) < 9)
    some = some[np.abs(points[some, 1]) > 12]
    _, _, w, away = lids(points[some])
    d[some] = largest(d[some], -np.maximum(away, HOLE - w), ROUNDED)
    return d


def uneven(points):
    """Soft living flesh is nowhere quite even: slow swells of a tenth of a millimeter or two, different on both sides.
    On the slim arms they would look like waists, and over the eyeballs the skin is too thin for them."""
    rng, out = np.random.default_rng(7), np.zeros(len(points))
    for _ in range(9):
        way = rng.normal(size=3)
        way *= 2 * np.pi / rng.uniform(16, 38) / np.linalg.norm(way)
        out += np.sin(points @ way + rng.uniform(0, 7))
    return 0.055 * out * (1 - step(points[:, 0], 8, 28)) * step(from_eye(points), 9, 15)


def flat_end(points):
    """Over the two shell blades the end of the back is a little flatter than round."""
    x, y, z = points.T
    long = adult.value("body", "flat_end")
    back = step(z, 2, 9) * (1 - step(np.abs(y), 9, 17))
    return 0.45 * back * step(x, -128, -123) * (1 - step(x, -128 + 0.7 * long, -128 + 1.5 * long))


def softened(points):
    """How much deeper the skin of mantle and head lies than their plain outline, by all that makes it look soft."""
    return uneven(points) + flat_end(points) + rims(points) + fold(points) + rolled(points)
