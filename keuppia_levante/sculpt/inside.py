"""What lies inside the body, as plain shapes for pictures that look through the skin: the two shell blades in the back
with their rayed crusts, the eyeballs, ink sac, gills and mouth, the middle lines of arms and funnel, and the joints of
the rig.

Only the blades, the crusts, the capsules of the eyes, the ink sac, the gills and the mouth are seen in the fossil.
Nothing of this is part of the model.
"""

import numpy as np

import adult
import body
import eyes
import funnel
import skeleton
from sculptkit.parts import joined, lathe, mirrored

#: The shell blades lie under so many mm of skin and muscle.
DEEP = 2.0
#: The crusts on them: how thick they are, how deep the furrows between their rays are, in mm, and how many rays there
#: are.
CRUST, FURROW, RAYS = 0.5, 0.13, 26


def _under(points, deep):
    """The places nearest to some points that lie so many mm under the outline of the body."""
    for _ in range(4):
        way = np.stack([body.outline(points + s)[0] - body.outline(points - s)[0] for s in 0.1 * np.eye(3)], 1)
        way /= np.linalg.norm(way, axis=1, keepdims=True)
        points = points - (body.outline(points)[0] + deep)[:, None] * way
    return points


def _blob(center, size, around=24):
    """An ellipsoid, given by its middle and its full size along the three axes."""
    turn = np.linspace(0, np.pi, 13)[1:-1]
    v, f, *_ = lathe(np.column_stack([np.sin(turn), np.cos(turn)]) * 0.5, around=around)
    return v * np.asarray(size, float) + np.asarray(center, float), f


def _wire(points, radius, around=8):
    """A thin round thread along points. radius is one number or one for each of them."""
    points = np.asarray(points, float)
    way = np.gradient(points, axis=0)
    way /= np.linalg.norm(way, axis=1, keepdims=True)
    side = np.cross(way, (0.3, 0.2, 0.93))
    side /= np.linalg.norm(side, axis=1, keepdims=True)
    turn = np.linspace(0, 2 * np.pi, around, endpoint=False)
    round_ = np.cos(turn)[None, :, None] * side[:, None] + np.sin(turn)[None, :, None] * np.cross(way, side)[:, None]
    v = (points[:, None] + np.reshape(radius, (-1, 1, 1)) * round_).reshape(-1, 3)
    index = np.arange(len(v)).reshape(len(points), around)
    a, b, c, d = index[:-1], np.roll(index[:-1], -1, 1), np.roll(index[1:], -1, 1), index[1:]
    return v, np.vstack([np.stack(t, -1).reshape(-1, 3) for t in ((a, b, c), (a, c, d))])


def blades():
    """Both blades of the shell. Each is a thin leaf from its narrow rear end to its wide front one, bent round the back
    of the mantle."""
    tip, middle, inner, _, outer, front = adult.value("inside", "blade")
    _, wide, thick = adult.value("inside", "blade_size")
    across = (outer - inner) / np.linalg.norm(outer - inner)
    share = np.linspace(0, 1, 15)
    line = (1 - share)[:, None] ** 2 * tip + (2 * share * (1 - share))[:, None] * (2 * middle - 0.5 * (tip + front))
    line = line + share[:, None] ** 2 * front
    half = 0.5 * wide * np.sin(np.pi * np.clip(0.06 + 0.72 * share, 0, 1)) ** 0.8
    leaf = line[:, None] + (half[:, None] * np.linspace(-1, 1, 9))[..., None] * across
    n, m = leaf.shape[:2]
    v = np.vstack([_under(leaf.reshape(-1, 3), deep) for deep in (DEEP, DEEP + thick)])
    index = np.arange(n * m).reshape(n, m)
    a, b, c, d = (g.ravel() for g in (index[:-1, :-1], index[:-1, 1:], index[1:, 1:], index[1:, :-1]))
    f = np.vstack([np.column_stack(t) for t in ((a, b, c), (a, c, d))])
    edge = np.concatenate([index[0], index[1:, -1], index[-1, -2::-1], index[-2:0:-1, 0]])
    next_ = np.roll(edge, -1)
    rim = np.vstack(
        [np.column_stack([edge, next_, edge + n * m]), np.column_stack([next_, next_ + n * m, edge + n * m])]
    )
    return mirrored(v, np.vstack([f[:, ::-1], f + n * m, rim]))


def crusts():
    """The crust on the front outer part of each blade, a round plate with rays that fan out from its inner rear corner.
    Read as cartilage at the base of a fin, the two are the only trace of fins in the fossil itself."""
    _, _, inner, center, outer, _ = adult.value("inside", "blade")
    long, wide = 0.5 * adult.value("inside", "crust")
    across, turn = (outer - inner) / np.linalg.norm(outer - inner), np.linspace(0, 2 * np.pi, 4 * RAYS, endpoint=False)
    ring = np.cos(turn)[:, None] * (long, 0, 0) + wide * np.sin(turn)[:, None] * across
    hub = center - 0.45 * long * np.array([1.0, 0, 0]) - 0.45 * wide * across
    share, high = np.array([[0.06, 0.25, 0.5, 0.75, 0.95, 1.0], [0.4, 0.8, 1.0, 0.9, 0.7, 0.3]])
    high = CRUST * high[:, None] - FURROW * np.outer(share > 0.2, np.cos(RAYS * turn))
    plate = np.vstack([hub, (hub + share[:, None, None] * (center + ring - hub)).reshape(-1, 3)])
    v = np.vstack([_under(plate, deep) for deep in (DEEP - np.append(0.4 * CRUST, high), DEEP)])
    index = 1 + np.arange(high.size).reshape(high.shape)
    a, b, c, d = index[:-1], np.roll(index[:-1], -1, 1), np.roll(index[1:], -1, 1), index[1:]
    f = [np.stack(t, -1).reshape(-1, 3) for t in ((a, c, b), (a, d, c))]
    f = np.vstack([*f, np.column_stack([0 * turn, index[0], b[0]]).astype(int)])
    edge, next_, below = d[-1], c[-1], len(plate)
    rim = [np.column_stack(t) for t in ((edge, edge + below, next_), (next_, edge + below, next_ + below))]
    return mirrored(v, np.vstack([f, f[:, ::-1] + below, *rim]))


def organs():
    """Ink sac, gills and the mass of the mouth."""
    inside = {name: entry["value"] for name, entry in adult.SPEC["inside"].items() if isinstance(entry, dict)}
    (rear, front), (right, left), high = inside["ink_sac"]
    parts = [_blob(((rear + front) / 2, (right + left) / 2, high), (front - rear, left - right, left - right))]
    (rear, front), aside = inside["gills"]
    parts += [_blob(((rear + front) / 2, side * (aside - 2.5), 0), (front - rear, 3.5, 7)) for side in (1, -1)]
    long, wide = inside["mouth_mass"]
    return joined(*parts, _blob((-0.5 * long - 3, 0, 0), (long, wide, wide)))


def lines():
    """The middle lines of the arms and of the funnel, and a ball at every joint."""
    parts = []
    for name, arm in skeleton.arms().items():
        s = np.arange(0, arm.length, 2.0)
        parts.append(_wire(arm.at(s), 0.35 * np.clip(arm.at(s, "wide") / 5, 0.35, 1)))
        for at in skeleton.starts(name):
            parts.append(_blob(arm.at(at), np.full(3, 0.6 + 0.16 * float(arm.at(at, "wide"))), 12))
    s, place, *_ = funnel.line()
    inner = (s >= 0) & (s <= s[-1] - 4)
    parts.append(_wire(np.column_stack([place[inner, 0], 0 * s[inner], place[inner, 1]])[::10], 0.35))
    for name, (_, place, _) in skeleton.bodies().items():
        if "section" not in name:
            parts.append(_blob(place, np.full(3, 2.2 if "eye" not in name else 1.2), 12))
    return joined(*parts)


def eyeballs():
    return eyes.both()[:2]
