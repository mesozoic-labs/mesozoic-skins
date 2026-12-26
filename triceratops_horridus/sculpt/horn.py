"""Horn: the sheaths of the brow horns and the nose horn, the beak and the caps of the cheek horns, all in the skull frame.

Each piece dips into the skin at its foot. The skin climbs a little way up the horn and ends in a soft uneven roll: see
horns.py of the kit.
"""

from functools import cache

import numpy as np

import bones
from sculptkit import horns, mesh
from sculptkit.field import Field
from sculptkit.frames import Frame
from sculptkit.surface import step
from spec import SPEC, turned_jaw

#: The roll at the edge of the skin on the lower beak: its radius in mm, and how far its middle lies below the horn.
HEM = 7.5, 4.5
#: Round the cheek horn, where the skin ends askew, the flesh is laid as a sheet so many mm thick.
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


def _brow_cone():
    """The horn leaves the brow steeply and bends forward. Its angles count from the level of the skull frame."""
    return horns.bent(*(SPEC["brow_horn"][name] for name in ("base", "rise", "outward", "diameter", "oval")))


def _nose_cone():
    c = SPEC["nose_horn"]
    z, front, rear, half = np.array(
        c["profile"], float
    ).T  # Height over the snout, front and rear edge in x, half width.
    center = np.column_stack([(front + rear) / 2, 0 * z, c["snout_line"] + z])
    return horns.Cone(z, center, (front - rear) / 2, half, (1, 0, 0), (0, 1, 0))


def _cheek_cone():
    """A blunt triangle that points outward and down: its tip lies near the lower edge of its broad root."""
    rows = np.array(SPEC["cheek_horn"]["profile"], float)  # x, y, z, half length, height above and depth below z.
    path = rows[:, :3]
    at = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))])
    tangent = np.gradient(path, axis=0)
    tangent /= np.linalg.norm(tangent, axis=1, keepdims=True)
    up = np.cross((1, 0, 0), tangent)
    up /= np.linalg.norm(up, axis=1, keepdims=True)
    return horns.Cone(at, path, rows[:, 3], rows[:, 4], np.cross(tangent, up), up, rows[:, 5])


CONES = {"brow_horn": _brow_cone, "nose_horn": _nose_cone, "cheek_horn": _cheek_cone}


def foot(name, count=60):
    """The ring on a horn where the skin ends, without its small swings, in the skull frame."""
    turn = np.linspace(0, 2 * np.pi, count)
    return CONES[name]()(horns.line(SPEC[name]["collar"], turn), turn)


def _sides(name):
    """Which sides a horn has: the one on the midline is laid as it is."""
    return (1,) if name == "nose_horn" else (1, -1)


def collar(h, name):
    """The skin at the foot of a horn."""
    horns.collar(h, CONES[name](), SPEC[name]["collar"], _sides(name), FLARE if name == "cheek_horn" else None)


def wrinkles(h, name):
    """The rings of skin behind its edge. Those of a pair of horns end before the midline."""
    middle = None if name == "nose_horn" else (35, 105)
    horns.wrinkles(h, CONES[name](), SPEC[name]["collar"], _sides(name), inside=14, reach=150, middle=middle)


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
        swing, swell = (beside * horns.uneven(rng, along, (3, 4, 6, 8), size) for size in (1.4, 0.08))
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
    """The mesh of a horn, with small triangles where it is thin and large ones in the root, which nobody sees."""
    c = SPEC[name]
    seen = horns.lowest(c["collar"])
    return horns.sheath(CONES[name](), frame, seen, c["hidden"], c["around"], apart=(1.6, 18), below=24)


#: The beaks, and the edge length of their triangles in mm.
BEAKS = {"upper_beak": (upper_beak, 8.5), "lower_beak": (lower_beak, 8.5)}
