"""What opens in the skin of the head: eyes, nostrils, ears and the line of the mouth, in the frame of the head."""

import numpy as np

import mouth
from adult import SPEC
from sculptkit import parts
from sculptkit.eyes import Eye

#: The two sides as the kit counts them, and the names of their rows in adult.json.
SIDES = (1, "left"), (-1, "right")
#: The left eye.
EYE = Eye(SPEC["eye"])


def _brow(h):
    """A low ridge over each eye, and on it rough scales: low domes, each with a fine groove round it."""
    c = SPEC["brow"]
    h.tube(c["ridge"], c["radii"], blend=c["blend"])
    way = np.array(c["way"], float) / np.linalg.norm(c["way"])
    up, turn, rng = np.cross((1, 0, 0), way), np.linspace(0, 2 * np.pi, 29), np.random.default_rng(c["seed"])
    up = -up if up[2] < 0 else up
    cos, sin = np.cos(turn), np.sin(turn)
    corner = (np.abs(cos) ** 2.8 + np.abs(sin) ** 2.8) ** (-1 / 2.8)  # Between an oval and a box.
    ragged = 1 + 0.03 * np.cos(3 * turn + 1) + 0.03 * np.cos(5 * turn)
    made = []
    for x, z, long, high, tilt, stand in c["scales"]:
        root = h.trace([(x, 40, z)], way, reach=120)[0] - 22 * way
        s, slant = np.array((0, 0.25, 0.5, 0.7, 0.86, 1.0, 1.16))[:, None], np.deg2rad(tilt)
        a, b = s * corner * ragged * long * cos, s * corner * ragged * high * sin
        a, b = a * np.cos(slant) - b * np.sin(slant), a * np.sin(slant) + b * np.cos(slant)
        grid = h.trace((root + a[..., None] * np.array((1, 0, 0)) + b[..., None] * up).reshape(-1, 3), way, reach=70)
        grid, waves = grid.reshape(*a.shape, 3), rng.uniform(0, 2 * np.pi, 3)
        rough = np.sin(a / 1.5 + waves[0]) * np.sin(b / 1.3 + waves[1]) + 0.6 * np.sin((a + b) / 1.1 + waves[2])
        thick = 2 * stand * (0.25 + 0.95 * (1 - s**2) + 0.10 * rough * (1 - s**2))
        made.append((grid[:-1], thick[:-1]))
        h.crease(grid[-1], 2.6, 0.45 * stand, sharp=0.3)
    for grid, thick in made:
        h.sheet(grid, thick, blend=2.0, spacing=2.5)


def _eye(h):
    """Thick lids on an eyeball about as wide as the bony socket is high. The upper one comes from under the brow."""
    EYE.lids(h)
    c = SPEC["eye"]
    for side, name in SIDES:
        EYE.folds(h, c["folds"][name], np.random.default_rng(c["seed"] + side), side)


def _nostril(h):
    """A slit-like opening low in front, right behind the horn. A soft fold lies over its upper and rear edge."""
    c = SPEC["nostril"]
    (long, high), slope = c["opening"], np.deg2rad(c["slope"])
    ahead, up = np.array((np.cos(slope), 0, np.sin(slope))), np.array((-np.sin(slope), 0, np.cos(slope)))
    middle = h.trace([c["center"]], (0, 1, 0), reach=80)[0]
    turn = np.deg2rad(np.arange(0, 361, 20))  # 0 in front, 90 above, 180 behind.
    thin, more = c["ring"]
    thick = thin + more * (0.5 + 0.5 * np.cos(turn - np.deg2rad(130))) ** 1.8
    ring = middle + ((long / 2 + 0.8 * thick) * np.cos(turn))[:, None] * ahead
    ring += ((high / 2 + 0.8 * thick) * np.sin(turn))[:, None] * up
    h.tube(h.trace(ring, (0, 1, 0), sink=0.9, reach=60), thick, blend=5)
    inward = np.array((-0.55, -0.80, 0.12))
    line = middle + np.array([-5, 1, 5, 9.0])[:, None] * inward
    h.tube(
        line,
        long / 2 - np.array([0, 0.6, 2.4, 5]),
        blend=2,
        flat=high / 2 - np.array([0, 0.4, 1.6, 3]),
        flat_axis=up,
        cut=True,
    )


def _ear(h):
    """A shallow oval dent with a dull drum of skin. There is no outer ear."""
    c = SPEC["ear"]
    place = h.trace([c["place"]], (0, 1, 0), reach=80)[0]
    long, high, deep = c["size"]
    h.bump(place, (1.5 * long, 1.5 * long, 1.5 * high), -0.35 * deep)
    h.ellipsoid(
        place + (0, 0.45 * deep, 0), (long / 2 + 1, 1.45 * deep, high / 2 + 1), blend=2.5, cut=True, pitch=c["lean"]
    )


def _mouth(h):
    """A fine groove where the lips meet, a low soft edge along each, and short folds behind the corner."""
    c = SPEC["mouth"]
    lip = np.array(c["lip"], float)
    lip = lip[lip[:, 0] < mouth.LIPS]
    seam = h.trace(lip, (0, 1, 0), reach=80)
    s = np.linspace(0, 1, len(seam))
    soft = np.sin(np.pi * np.clip(0.08 + s, 0, 1)) ** 0.6
    for off, size, high in c["edges"]:
        h.crease(h.trace(lip + (0, 0, off), (0, 1, 0), reach=80), size, -high * soft)
    h.crease(
        seam,
        np.interp(s, (0, 1), c["groove"][0]),
        c["groove"][1] * np.interp(s, (0, 0.1, 0.9, 1), (0.5, 1, 1, 0.5)),
        sharp=0.5,
    )
    for side, name in SIDES:
        for points, width, depth in c["creases"][name]:
            path = h.trace([(x, 40, z) for x, z in points], (0, 1, 0), reach=90)
            h.crease(path, width, depth * np.sin(np.linspace(0.15, np.pi - 0.1, len(path))) ** 0.7, side, sharp=0.35)


def add(h):
    _brow(h)
    _eye(h)
    _nostril(h)
    _ear(h)
    _mouth(h)


def eyes(frame):
    """Both eyeballs as one mesh in the animal's axes, and the places of the vertices of the left one in the image."""
    v, f, uv = parts.eyeball(frame(EYE.center), EYE.radius, frame.turn(EYE.out), rings=30, around=56)
    return parts.mirrored(v, f), uv
