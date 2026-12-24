"""Horn: the sheaths of the brow horns and the nose horn, the beak and the caps of the cheek horns, all in the skull frame.

Each piece dips into the skin at its foot. The skin climbs a little way up the horn, thins out and ends in a soft uneven
roll, never the same on the left and on the right: collar().
"""

from functools import cache

import numpy as np

import bones
import mesh
from frames import Frame
from sculptkit.field import Field
from sculptkit.surface import step
from spec import SPEC, turned_jaw

#: The roll at the edge of the skin on the lower beak: its radius in mm, and how far its middle lies below the horn.
HEM = 7.5, 4.5
#: Thickness in mm of the flesh that is laid round the root of a horn.
FLARE = 44.0


def _rounded(outline, rounds=3):
    """A closed outline with its corners cut off again and again until it runs smoothly."""
    a = np.array(outline, float)
    for _ in range(rounds):
        b = np.roll(a, -1, axis=0)
        a = np.stack([0.75 * a + 0.25 * b, 0.25 * a + 0.75 * b], 1).reshape(-1, 2)
    return a


#: The rostral bone in side view, a little beyond its seam with the premaxilla, and the predentary likewise.
_ROSTRAL = [(-258, 23), (-226, 35), (-192, 46), (-154, 62), (-122, 90), (-106, 126), (-107, 166), (-118, 206), (-124, 242), (-114, 270),
         (-72, 290), (80, 290), (80, -160), (-258, -160)]  # fmt: skip
#: On the lower beak the skin ends in one smooth line from the lips to the chin, which the horn runs in under.
_CHIN = [(-332, 44), (-325, 18), (-312, -8), (-298, -36), (-288, -68), (-285, -100), (-291, -130), (-306, -158),
         (-324, -184)]  # fmt: skip
UPPER, LOWER = _rounded(_ROSTRAL), _rounded([*_CHIN, (-334, -260), (0, -260), (0, 60)])
#: The part of these outlines where skin meets horn.
SEAMS = np.array(_ROSTRAL[:11], float), np.array(_CHIN, float)
#: Cutting edges of the bony beak from the front to the rear: x, y and z, and the share of the full reach of the horn there.
UPPER_EDGE = np.array(
    [
        (-50, 12, -50, 0.42), (-60, 34, -40, 0.55), (-74, 54, -28, 0.57), (-94, 69, -8, 0.8),
        (-120, 84, 9, 1), (-160, 99, 27, 1), (-200, 110, 36, 1), (-242, 117, 42, 0.55),
    ], float
)  # fmt: skip
LOWER_EDGE = np.array(
    [
        (-134, 8, 34, 0.45),
        (-160, 32, 14, 0.8),
        (-200, 55, 2, 1),
        (-250, 80, 0, 1),
        (-300, 101, 3, 0.9),
        (-336, 104, 8, 0.45),
    ],
    float,
)


class Cone:
    """The surface of a horn: at a distance along it, at an angle round it, and so many mm outside it.

    long is half its width along ahead, high its height over the center line and low its depth below it.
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


def _brow_cone():
    """The horn leaves the brow steeply and bends forward. Its angles count from the level of the skull frame."""
    c = SPEC["brow_horn"]
    diameter, oval = (np.array(c[k], float) for k in ("diameter", "oval"))
    at = np.linspace(diameter[0, 0], diameter[-1, 0], 49)

    def direction(s):
        rise, out = (np.deg2rad(np.interp(s, *np.array(c[k], float).T)) for k in ("rise", "outward"))
        return np.column_stack([np.cos(out) * np.cos(rise), np.sin(out), np.cos(out) * np.sin(rise)])

    steps = np.diff(at)[:, None] * direction((at[1:] + at[:-1]) / 2)
    path = np.vstack([[0, 0, 0], np.cumsum(steps, axis=0)])
    path += np.array(c["base"], float) - [np.interp(0, at, path[:, k]) for k in range(3)]
    side = np.cross((0, 0, 1), direction(at))
    side /= np.linalg.norm(side, axis=1, keepdims=True)
    radius, oval = np.interp(at, *diameter.T) / 2, np.sqrt(np.interp(at, *oval.T))
    return Cone(at, path, radius / oval, radius * oval, side, np.cross(direction(at), side))


def _nose_cone():
    c = SPEC["nose_horn"]
    z, front, rear, half = np.array(
        c["profile"], float
    ).T  # Height over the snout, front and rear edge in x, half width.
    center = np.column_stack([(front + rear) / 2, 0 * z, c["snout_line"] + z])
    return Cone(z, center, (front - rear) / 2, half, (1, 0, 0), (0, 1, 0))


def _cheek_cone():
    """A blunt triangle that points outward and down: its tip lies near the lower edge of its broad root."""
    rows = np.array(SPEC["cheek_horn"]["profile"], float)  # x, y, z, half length, height above and depth below z.
    path = rows[:, :3]
    at = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))])
    tangent = np.gradient(path, axis=0)
    tangent /= np.linalg.norm(tangent, axis=1, keepdims=True)
    up = np.cross((1, 0, 0), tangent)
    up /= np.linalg.norm(up, axis=1, keepdims=True)
    return Cone(at, path, rows[:, 3], rows[:, 4], np.cross(tangent, up), up, rows[:, 5])


CONES = {"brow_horn": _brow_cone, "nose_horn": _nose_cone, "cheek_horn": _cheek_cone}


def foot(name, count=60):
    """The ring on a horn where the skin ends, without its small swings, in the skull frame."""
    turn = np.linspace(0, 2 * np.pi, count)
    return CONES[name]()(_line(SPEC[name]["collar"], turn), turn)


def _uneven(rng, turn, waves, size):
    """A smooth irregular swing round a full turn."""
    return size * sum(rng.normal(0, k**-0.5) * np.cos(k * turn + rng.uniform(0, 2 * np.pi)) for k in waves)


def _sides(name):
    """Which sides a horn has: the one on the midline is laid as it is."""
    return (1,) if name == "nose_horn" else (1, -1)


def _line(c, turn):
    """Where the skin ends on a horn, in mm along it: a saddle that lies higher at the angle highest."""
    away = turn - np.deg2rad(c["highest"])
    return c["edge"] + c["tilt"] * np.cos(away) + c["saddle"] * np.cos(2 * away)


def _lowest(name):
    """Where the skin's edge comes nearest to the root of a horn, in mm along it."""
    return _line(SPEC[name]["collar"], np.linspace(0, 2 * np.pi, 49)).min()


def _skin_edge(name, side):
    """The end line of the skin at the foot of a horn, wavering, on one side of the head."""
    c = SPEC[name]["collar"]
    rng, cone = np.random.default_rng(c["seed"] + 50 * (side < 0)), CONES[name]()
    turn = np.linspace(0, 2 * np.pi, 49)
    edge = _line(c, turn) + _uneven(rng, turn, (3, 4, 5, 7), c["uneven"])
    full = c["height"] * (1 + _uneven(rng, turn, (2, 3, 4, 6), 0.16))
    return c, rng, cone, turn, edge, full


def collar(h, name):
    """The skin at the foot of a horn."""
    c, cone, turn = SPEC[name]["collar"], CONES[name](), np.linspace(0, 2 * np.pi, 49)
    # Bone and flesh swell round the root and carry the horn.
    away, more = np.array(c["flare"], float).T
    if abs(c["tilt"]) > 15:  # Where the skin ends askew on a blunt horn, they follow its edge.
        h.sheet(cone(_line(c, turn) + away[:, None], turn, more[:, None] - FLARE / 2), FLARE, blend=c["flare_blend"])
    else:
        at = c["edge"] + away
        sections = [cone.there(name, at) + more for name in ("long", "high", "low")] + [2 + 0 * at]
        h.sweep(cone.there("center", at), np.column_stack(sections), c["flare_blend"], -cone.there("ahead", at))
    for side in _sides(name):
        _, _, _, turn, edge, full = _skin_edge(name, side)
        behind = np.array([1.0, 0.70, 0.44, 0.24, 0.10, 0.03, 0.0])[:, None] * c["length"]
        out = np.array([-0.9, 0.0, 0.5, 0.85, 1.0, 0.75, 0.2])[:, None] * full
        thick = np.array([2.6, 2.6, 2.6, 2.5, 2.2, 1.8, 1.0])[:, None] * full
        h.sheet(cone(edge - behind, turn, out - thick / 2), thick, blend=c["blend"], side=side)


def wrinkles(h, name):
    """Skin bunches up behind its edge, in rings that fade and break up, and end where the skin leaves the horn.

    Those of a pair of horns also end before the midline, where they would cross each other.
    """
    for side in _sides(name):
        c, rng, cone, turn, edge, _ = _skin_edge(name, side)
        near, far = c.get("follows", (150, 160))
        for back, width, depth in c["wrinkles"]:
            line = edge - back + _uneven(rng, turn, (2, 3, 5), 0.16 * back)
            fade = np.clip(0.65 + _uneven(rng, turn, (1, 2, 3), 0.42), 0, 1.2)
            fade[[0, -1]] = 0.5 * (fade[0] + fade[-1])
            inner, outer = cone(line, turn, -14), cone(line, turn)
            points = np.array([h.edge(p, q - p, 150) for p, q in zip(inner, outer)])
            off = np.linalg.norm(points - outer, axis=1)
            points = outer + (points - outer) * np.minimum(1, far / np.maximum(off, 1))[:, None]
            fade = fade * (1 - step(off, near, far)) * (1 if name == "nose_horn" else step(points[:, 1], 35, 105))
            h.crease(points, width, depth * fade, side, sharp=0.25)


def _smooth(x, y, z):
    return 1.0 + 0 * (x + y + z)


def _blade(h, edge, drop, thick):
    """The horn runs drop mm up past the bone, or down if negative, and thins a little to a worn, blunt edge."""
    inner, up = edge[:, :3] + (0, -7, -0.9 * np.sign(drop)), np.array((0, 0, 1.0))
    reach = drop * edge[:, 3:] * up
    root = np.sign(drop) * np.minimum(0.9 * np.abs(reach), 15)
    grid = np.stack([inner - root, inner + (0, 3, 0), inner + (0, 5, 0) + 0.55 * reach, inner + (0, 5, 0) + reach])
    layers = np.array([1.0, 1.0, 1.0, 0.96])[:, None] * np.broadcast_to(thick, len(edge))
    h.sheet(grid, layers, blend=10)


def beak_shell(bone, outline):
    """The bony beak inside its outline under a layer of horn, thicker along the keel in front.

    Toward the skin of the chin the layer thins out, so that the lower beak dives under it.
    """
    c = SPEC["beak"]
    stored = bones.outlined(bones.softened(bones.load(bone, seam=12), _smooth), outline, 6)

    def layer(x, y, z):
        run = 1 - step(-x, 250, 330)
        return c["side"] - 5 * (1 - run) + c["front"] * run * np.exp(-((y / 26) ** 2)) + 0 * z

    return bones.covered(stored, layer)


def _box(frame, low, high):
    """The lowest and the highest corner in the animal's axes of a box given in the skull frame."""
    corners = frame([[x, y, z] for x in (low[0], high[0]) for y in (low[1], high[1]) for z in (low[2], high[2])])
    return corners.min(0), corners.max(0)


def upper_beak(frame):
    f = Field(grain=1.5)
    h = frame.on(f)
    c = SPEC["beak"]
    h.volume(beak_shell("skull", UPPER), 4.0, blend=0)
    _blade(h, UPPER_EDGE, -c["edge"][0], np.array([10, 13, 16, 17, 17, 17, 14, 8.0]))
    tip = -55 - c["tip"]
    path = [(-26, 0, 40), (-28, 0, -8), (-31, 0, -40), (-39, 0, tip + 13), (-50, 0, tip - 2)]
    h.tube(path, (30, 28, 25, 19, 9), blend=16, flat=(22, 21, 18, 14, 8))
    h.volume(_way_of_the_lower_beak(), 4.0, grow=2.2, blend=6, cut=True)
    return f, *_box(frame, (-250, -130, -95), (20, 130, 300))


@cache
def _lower():
    return lower_beak(Frame((0, 0, 0)))[0]


def hem(h):
    """The soft roll in which the skin ends on the lower beak, from the lips round the chin, a little uneven on each side."""
    line, turn = np.array(_CHIN, float)[::-1], np.deg2rad(np.linspace(-90, 31, 34))
    out, place = np.column_stack([0 * turn, np.cos(turn), np.sin(turn)]), np.tile((-300.0, 0, -60), (len(turn), 1))
    for _ in range(6):  # Rays from inside the jaw. Each meets the horn where its height fits the line in side view.
        path = _lower().trace(place, out, HEM[1], 240)
        place[:, 0] = np.interp(path[:, 2], line[:, 1], line[:, 0]) - 3
    path = np.vstack([path, path[-1] + [(-4, 0, 10), (-9, 1, 20)]])  # It runs on between the lips.
    beside = step(path[:, 1], 5, 45)  # Both sides meet in the middle of the chin.
    for side in (1, -1):
        rng, along = np.random.default_rng(83 + side), np.linspace(0, 2 * np.pi, len(path))
        swing, swell = (beside * _uneven(rng, along, (3, 4, 6, 8), size) for size in (1.4, 0.08))
        h.tube(path + np.outer(swing, (1, 0, 0)), (HEM[0] - 2 + 2 * beside) * (1 + swell), blend=8, side=side)


def lower_beak(frame):
    f = Field(grain=1.5)
    h = frame.on(f)
    c = SPEC["beak"]
    h.volume(beak_shell("jaw", LOWER), 4.0, blend=0)
    _blade(h, LOWER_EDGE, c["edge"][1], np.array([15, 15, 15, 14, 11, 6.5]))
    h.tube([(-190, 0, -46), (-150, 0, -8), (-128, 0, 34), (-122, 0, 52)], (26, 20, 11, 5), blend=14)
    return f, *_box(frame, (-366, -130, -190), (-100, 130, 66))


@cache
def _way_of_the_lower_beak():
    """All places that the lower beak passes while the mouth opens. The upper beak is hollow there."""
    field = lower_beak(Frame((0, 0, 0)))[0]
    low, high, spacing = np.array((-400, 0, -260.0)), np.array((8, 148, 132.0)), 4.0
    grid = np.stack(np.meshgrid(*(np.arange(a, b + 1, spacing) for a, b in zip(low, high)), indexing="ij"), -1)
    points = grid.reshape(-1, 3)
    near = np.full(len(points), np.inf)
    for angle in np.linspace(0, SPEC["mouth"]["opens"], 6):
        near = np.minimum(near, field(turned_jaw(points, -angle)))
    near = near.reshape(grid.shape[:3]).astype(np.float32)
    return {"distance": near, "origin": low, "spacing": spacing, "half": True}


def sheath(name, frame):
    """The distance to the finished surface of a horn on the left or in the middle, and the box it lies in."""
    v, f = sheath_mesh(name, frame)
    return mesh.Solid(v, f), v.min(0) - 12, v.max(0) + 12


def sheath_mesh(name, frame):
    """A horn as a mesh of rings laid on its known surface, which ends in a round tip.

    A grid would show as lumps along the shaft and miss the form of the thin tip. The rings lie close together where the
    horn is thin, and far apart in the root, which nobody sees.
    """
    c, cone = SPEC[name], CONES[name]()
    end = cone.at[-1]
    hidden, at = _lowest(name) - 24, [_lowest(name) - c["hidden"]]
    while at[-1] < end - 1:
        thin = min(cone.there(name, at[-1]) for name in ("long", "high", "low"))
        at.append(at[-1] + (24 if at[-1] < hidden else np.clip(0.32 * thin, 1.6, 18)))
    at = at[0] + (np.array(at) - at[0]) * (end - at[0]) / (at[-1] - at[0])
    around = c["around"]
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


#: The beaks, and the edge length of their triangles in mm.
BEAKS = {"upper_beak": (upper_beak, 8.5), "lower_beak": (lower_beak, 8.5)}
