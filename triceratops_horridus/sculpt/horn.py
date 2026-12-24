"""Horn: the sheaths of the brow horns and the nose horn, the beak and the caps of the cheek horns, all in the skull frame.

Each piece is its own small field that dips into the skin at its foot. The skin climbs a little way up the horn, thins out
and ends in a soft uneven roll: collar().
"""

import numpy as np

import bones
from sculptkit.field import Field
from sculptkit.surface import step
from spec import SPEC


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
_PREDENTARY = [
    (-356, 60),
    (-344, 0),
    (-290, -44),
    (-272, -78),
    (-296, -122),
    (-338, -160),
    (-338, -260),
    (0, -260),
    (0, 60),
]
UPPER, LOWER = _rounded(_ROSTRAL), _rounded(_PREDENTARY)
#: The part of these outlines where skin meets horn.
SEAMS = np.array(_ROSTRAL[:11], float), np.array(_PREDENTARY[:7], float)
#: Cutting edges of the bony beak from the front to the rear: x, y and z, and the share of the full reach of the horn there.
UPPER_EDGE = np.array(
    [
        (-50, 12, -50, 0.75), (-60, 34, -40, 0.66), (-74, 54, -28, 0.57), (-94, 69, -8, 0.8),
        (-120, 84, 9, 1), (-160, 99, 27, 1), (-200, 110, 36, 1), (-242, 117, 42, 0.55),
    ], float
)  # fmt: skip
LOWER_EDGE = np.array(
    [
        (-134, 8, 34, 0.45),
        (-160, 32, 14, 0.8),
        (-200, 55, 2, 1),
        (-250, 80, 0, 1),
        (-300, 103, 4, 1),
        (-344, 109, 12, 1),
    ],
    float,
)


class Cone:
    """The surface of a horn: at a distance along it, at an angle round it, and so many mm outside it."""

    def __init__(self, at, center, long, high, ahead, up):
        self.at, self.center, self.long, self.high = (np.asarray(a, float) for a in (at, center, long, high))
        self.ahead, self.up = (np.broadcast_to(np.asarray(a, float), self.center.shape) for a in (ahead, up))

    def after(self, start):
        """The same horn without its root."""
        at = np.concatenate([[start], self.at[self.at > start + 5]])
        rows = [[np.interp(at, self.at, a[:, k]) for k in range(3)] for a in (self.center, self.ahead, self.up)]
        center, ahead, up = (np.stack(r, 1) for r in rows)
        return Cone(at, center, np.interp(at, self.at, self.long), np.interp(at, self.at, self.high), ahead, up)

    def sections(self, less=0.0):
        """Half widths for a sweep along the center line."""
        long, high = np.maximum(self.long - less, 3), np.maximum(self.high - less, 3)
        return np.column_stack([long, high, high, np.full(len(long), 2.0)])

    def __call__(self, at, turn, out=0.0):
        at, turn, out = np.broadcast_arrays(np.asarray(at, float), turn, out)

        def there(rows):
            return np.stack([np.interp(at, self.at, rows[:, k]) for k in range(3)], -1)

        long, high = np.interp(at, self.at, self.long), np.interp(at, self.at, self.high)
        ahead, up, cos, sin = there(self.ahead), there(self.up), np.cos(turn)[..., None], np.sin(turn)[..., None]
        normal = cos / long[..., None] * ahead + sin / high[..., None] * up
        normal /= np.linalg.norm(normal, axis=-1, keepdims=True)
        return there(self.center) + long[..., None] * cos * ahead + high[..., None] * sin * up + out[..., None] * normal


def _brow_cone():
    """The horn leaves the brow steeply and bends forward. Its angles count from the line of the upper teeth."""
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
    rows = np.array(SPEC["cheek_horn"]["profile"], float)  # x, y, z, half length fore and aft, half thickness.
    path = rows[:, :3]
    at = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))])
    tangent = np.gradient(path, axis=0)
    tangent /= np.linalg.norm(tangent, axis=1, keepdims=True)
    up = np.cross((1, 0, 0), tangent)
    return Cone(at, path, rows[:, 3], rows[:, 4], np.cross(tangent, up), up)


CONES = {"brow_horn": _brow_cone, "nose_horn": _nose_cone, "cheek_horn": _cheek_cone}


def _uneven(rng, turn, waves, size):
    """A smooth irregular swing round a full turn."""
    return size * sum(rng.normal(0, k**-0.5) * np.cos(k * turn + rng.uniform(0, 2 * np.pi)) for k in waves)


def _foot(name):
    """The end line of the skin at the foot of a horn: a saddle, high in front and behind and low at the sides."""
    c = SPEC[name]["collar"]
    rng, cone = np.random.default_rng(c["seed"]), CONES[name]()
    turn = np.linspace(0, 2 * np.pi, 49)
    edge = (
        c["edge"]
        + c["tilt"] * np.cos(turn - np.deg2rad(c["highest"]))
        + c["saddle"] * np.cos(2 * (turn - np.deg2rad(c["highest"])))
    )
    edge = edge + _uneven(rng, turn, (3, 4, 5, 7), c["uneven"])
    full = c["height"] * (1 + _uneven(rng, turn, (2, 3, 4, 6), 0.16))
    return c, rng, cone, turn, edge, full


def collar(h, name):
    """The skin at the foot of a horn."""
    c, _, cone, turn, edge, full = _foot(name)
    # Bone and flesh swell round the root and carry the horn.
    at, more = c["edge"] + np.array(c["flare"], float)[:, 0], np.array(c["flare"], float)[:, 1]
    middle, ahead = (
        np.stack([np.interp(at, cone.at, a[:, k]) for k in range(3)], 1) for a in (cone.center, cone.ahead)
    )
    wide, high = np.interp(at, cone.at, cone.long) + more, np.interp(at, cone.at, cone.high) + more
    h.sweep(middle, np.column_stack([wide, high, high, 2 + 0 * at]), blend=c["flare_blend"], sideways=ahead)
    behind = np.array([1.0, 0.70, 0.44, 0.24, 0.10, 0.03, 0.0])[:, None] * c["length"]
    out = np.array([-0.9, 0.0, 0.5, 0.85, 1.0, 0.75, 0.2])[:, None] * full
    thick = np.array([2.6, 2.6, 2.6, 2.5, 2.2, 1.8, 1.0])[:, None] * full
    h.sheet(cone(edge - behind, turn, out - thick / 2), thick, blend=c["blend"])


def wrinkles(h, name):
    """Skin bunches up behind its edge, in rings that fade and break up, and end where the skin leaves the horn."""
    c, rng, cone, turn, edge, _ = _foot(name)
    near, far = c.get("follows", (150, 160))
    for back, width, depth in c["wrinkles"]:
        line = edge - back + _uneven(rng, turn, (2, 3, 5), 0.16 * back)
        fade = np.clip(0.65 + _uneven(rng, turn, (1, 2, 3), 0.42), 0, 1.2)
        fade[[0, -1]] = 0.5 * (fade[0] + fade[-1])
        inner, outer = cone(line, turn, -14), cone(line, turn)
        points = np.array([h.edge(p, q - p, 150) for p, q in zip(inner, outer)])
        off = np.linalg.norm(points - outer, axis=1)
        points = outer + (points - outer) * np.minimum(1, far / np.maximum(off, 1))[:, None]
        h.crease(points, width, depth * fade * (1 - step(off, near, far)), sharp=0.25)


def _smooth(x, y, z):
    return 1.0 + 0 * (x + y + z)


def _blade(h, edge, drop, thick):
    """The horn runs drop mm up past the bone, or down if negative, and thins a little to a worn, blunt edge."""
    inner, up = edge[:, :3] + (0, -7, -0.9 * np.sign(drop)), np.array((0, 0, 1.0))
    reach = drop * edge[:, 3:] * up
    root = np.sign(drop) * np.minimum(0.9 * np.abs(reach), 15)
    grid = np.stack([inner - root, inner + (0, 3, 0), inner + (0, 5, 0) + 0.55 * reach, inner + (0, 5, 0) + reach])
    layers = np.array([1.0, 1.0, 0.88, 0.72])[:, None] * np.broadcast_to(thick, len(edge))
    h.sheet(grid, layers, blend=10)


def beak_shell(bone, outline):
    """The bony beak inside its outline under a layer of horn, thicker along the keel in front."""
    c = SPEC["beak"]
    stored = bones.outlined(bones.softened(bones.load(bone, seam=12), _smooth), outline, 6)
    return bones.covered(stored, lambda x, y, z: c["side"] + c["front"] * np.exp(-((y / 26) ** 2)) + 0 * x + 0 * z)


def upper_beak(frame):
    f = Field(grain=3.0)
    h = frame.on(f)
    c = SPEC["beak"]
    h.volume(beak_shell("skull", UPPER), 4.0, blend=0)
    _blade(h, UPPER_EDGE, -c["edge"][0], np.array([10, 13, 16, 17, 17, 17, 17, 14.0]))
    tip = -55 - c["tip"]
    path = [(-26, 0, 40), (-30, 0, -8), (-40, 0, -46), (-52, 0, tip)]
    h.tube(path, (30, 27, 19, 7), blend=16, flat=(22, 21, 15, 6))
    return f, frame, ((-250, 0, -95), (20, 0, 300)), 130


def lower_beak(frame):
    f = Field(grain=3.0)
    h = frame.on(f)
    c = SPEC["beak"]
    h.volume(beak_shell("jaw", LOWER), 4.0, blend=0)
    _blade(h, LOWER_EDGE, c["edge"][1], 15)
    h.tube([(-190, 0, -46), (-150, 0, -8), (-128, 0, 34), (-122, 0, 52)], (26, 20, 11, 5), blend=14)
    return f, frame, ((-366, 0, -190), (-100, 0, 66)), 130


def _swept(frame, name, margin, half=None, sideways=None):
    """A horn as a sweep along its line, with the box it lies in."""
    f = Field(grain=3.0)
    cone = CONES[name]().after(SPEC[name]["collar"]["edge"] - SPEC[name]["hidden"])
    frame.on(f).sweep(cone.center, cone.sections(), blend=0, sideways=cone.ahead if sideways is None else sideways)
    size = np.maximum(cone.long, cone.high).max()
    return f, frame, (cone.center.min(0) - size - margin, cone.center.max(0) + size + margin), half


def brow_horn(frame):
    return _swept(frame, "brow_horn", 12)


def brow_mesh(frame, around=44, longest=15.0):
    """The same brow horn as a mesh of rings along its line, ending in a round tip.

    The tip is only 2 cm thick, so a grid that suits the rest of the horn would miss its form.
    """
    c, cone = SPEC["brow_horn"], CONES["brow_horn"]()
    round_from = cone.at[-1] - np.interp(cone.at[-1], cone.at, cone.high)
    at = [c["collar"]["edge"] - c["hidden"]]
    while at[-1] < round_from - 4:  # The rings lie closer together toward the tip.
        at.append(min(at[-1] + np.interp(at[-1], (300, round_from), (longest, 5)), round_from))
    turn = np.linspace(0, 2 * np.pi, around, endpoint=False)
    rings = cone(np.array(at)[:, None], turn)
    middle, before = rings[[-1, -2]].mean(1)
    ahead = (middle - before) / np.linalg.norm(middle - before)
    reach = np.linalg.norm(rings[-1] - middle, axis=1).mean()
    bend = np.deg2rad([20, 40, 60, 78])[:, None, None]
    cap = middle + np.cos(bend) * (rings[-1] - middle) + np.sin(bend) * reach * ahead
    rings = np.concatenate([rings, cap])
    rows = len(rings)
    v = np.vstack([rings.reshape(-1, 3), rings[0].mean(0), middle + reach * ahead])
    here = np.arange(rows * around).reshape(rows, around)
    beside = np.roll(here, -1, axis=1)
    f = [np.stack([here[:-1], beside[:-1], here[1:]], -1), np.stack([beside[:-1], beside[1:], here[1:]], -1)]
    root = np.stack([beside[0], here[0], np.full(around, len(v) - 2)], -1)
    tip = np.stack([here[-1], beside[-1], np.full(around, len(v) - 1)], -1)
    return frame(v), np.vstack([*(part.reshape(-1, 3) for part in f), root, tip])


def nose_horn(frame):
    return _swept(frame, "nose_horn", 12, half=CONES["nose_horn"]().high.max() + 12)


def cheek_horn(frame):
    return _swept(frame, "cheek_horn", 12)


#: What makes each piece, and the edge length of its triangles in mm.
PIECES = {
    "brow_horn": (brow_horn, 13.0),
    "nose_horn": (nose_horn, 9.0),
    "upper_beak": (upper_beak, 8.0),
    "lower_beak": (lower_beak, 8.0),
    "cheek_horn": (cheek_horn, 8.0),
}
