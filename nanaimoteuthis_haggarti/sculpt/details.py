"""Suckers, cirri, eyes and beak. Each kind has a small image of its own, and none of their meshes has to be cut for it: every
sucker is a round picture seen from above, every cirrus a line of pixels, every eye a picture seen from the front."""

import numpy as np

import adult
import eyes
import tones
from sculptkit.surface import step

#: Pictures of suckers to a side of their image, and pixels to a side of each picture.
TILES, TILE = 8, 160
#: Lines and pixels to a line in the image of the cirri.
CIRRI = 128, 256
#: Pixels to a side of the picture of one eye, and how many mm of it that shows, from the line of sight out.
EYE, SEEN = 512, 108.0
BEAK = 256


def _wavy(turn, rng, orders, falling=1.0):
    """Smooth random values round a circle, or along anything else that turn counts from 0 to 2 pi."""
    out = np.zeros_like(turn)
    for n in orders:
        out += rng.normal(0, 1) * np.cos(n * turn + rng.uniform(0, 6.3)) / n**falling
    return out


def _ramp(at, stops):
    """Colors between stops, rows of (place, L*a*b* color)."""
    place = np.array([s[0] for s in stops], float)
    return np.stack([np.interp(at, place, [s[1][i] for s in stops]) for i in range(3)], -1)


def suckers(form, seed=3):
    """Where each vertex lies in the image of the suckers, and that image."""
    row, count = form["suckers_row"], int(form["suckers_row"].max()) + 1
    key = form["suckers_part"].astype(int) * 1000 + form["suckers_number"].astype(int)
    start = np.concatenate([[0], np.flatnonzero(np.diff(key)) + 1, [len(key)]])
    rng, uv = np.random.default_rng(seed), np.empty((len(key), 2))
    order = np.concatenate([rng.permutation(TILES**2) for _ in range(len(start) // TILES**2 + 1)])
    for i, (a, b) in enumerate(zip(start[:-1], start[1:])):
        # Rings of vertices from the pit to the foot, and one in the middle of the floor.
        around = (b - a - 1) // count
        turn = 2 * np.pi * (np.arange(b - a) % around) / around + rng.uniform(0, 6.3)
        away = 0.47 * (row[a:b] + 1) / count
        away[-1] = 0
        tile = np.array(divmod(order[i], TILES))
        uv[a:b] = (tile + 0.5 + away[:, None] * np.column_stack([np.cos(turn), np.sin(turn)])) / TILES

    dish, rim, pit, skin = (tones.own(n) for n in ("sucker_dish", "sucker_rim", "sucker_pit", "beside_suckers"))
    y, x = (np.mgrid[:TILE, :TILE] + 0.5) / TILE - 0.5
    ring, turn = np.hypot(x, y) / 0.47 * count - 1, np.arctan2(y, x)
    image = np.empty((TILES * TILE, TILES * TILE, 3))
    for tile in range(TILES**2):
        tone = (rng.normal(0, 3), rng.normal(0, 1.3), rng.normal(0, 1.2))
        red = np.clip(rng.normal(0.55, 0.25), 0.1, 1)
        # The small pit in the middle stays round.
        at = ring + 0.10 * np.minimum((ring + 1) / 2, 1) * _wavy(turn, rng, range(1, 9), 0.8)
        # From the floor of the pit over the lip to the foot.
        color = _ramp(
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
            np.cos(ribs * turn + 1.4 * _wavy(turn, rng, range(1, 6)))
            * step(ring, -0.2, 0.8)
            * (1 - step(ring, 3.9, 5.2))
        )
        blotch = _wavy(turn, rng, range(1, 7), 0.5) * np.sin(1.1 * ring + rng.uniform(0, 6))
        color = color + np.multiply.outer(2.6 * rib + 1.3 * blotch, (1, -0.25, -0.1)) + tone
        a, b = divmod(tile, TILES)
        image[b * TILE : (b + 1) * TILE, a * TILE : (a + 1) * TILE] = color
    return uv, tones.srgb(image)[::-1]


def cirri(form, seed=4):
    place = form["cirri_place"]
    # The vertices of one cirrus follow each other, from its foot to its tip.
    new = np.concatenate([[True], np.diff(place) < -0.5])
    number, (lines, long) = np.cumsum(new) - 1, CIRRI
    rng = np.random.default_rng(seed)
    line = rng.permutation(number.max() + 1)[number] % lines
    uv = np.column_stack([(0.5 + place * (long - 1)) / long, (line + 0.5) / lines])

    own, skin, pale = tones.own("cirri"), tones.own("beside_suckers"), np.array([62.0, 22.0, 15.0])
    at = np.linspace(0, 1, long)
    image = np.empty((lines, long, 3))
    for i in range(lines):
        tip = rng.uniform(0.66, 0.84)
        color = _ramp(at, [(0, skin), (0.05, 0.5 * (skin + own)), (0.14, own), (tip, own + (5, 0, 0)), (1, pale)])
        uneven = 1.6 * _wavy(2 * np.pi * at, rng, range(1, 12), 0.6) + 0.7 * np.cos(
            2 * np.pi * at * rng.uniform(34, 46)
        )
        image[i] = color + np.outer(uneven, (1, 0.2, 0.1)) + rng.normal(0, 1, 3) * (3.2, 2.0, 1.4)
    return uv, tones.srgb(image)[::-1]


def eye(form, highlight, seed=6):
    """The left half of the image is the left eye, the right half the right one, as they look at the viewer. highlight paints the
    reflection of a lamp, for a renderer that shows none."""
    v = form["eyes_v"]
    side = np.where(v[:, 1] > 0, 1, -1)
    uv = np.empty((len(v), 2))
    for s, shift in ((1, 0.0), (-1, 0.5)):
        own = side == s
        middle, look = eyes.place(s)
        ahead = np.array([1.0, 0, 0]) - look[0] * look
        ahead /= np.linalg.norm(ahead)
        up = np.cross(ahead, look) * (1 if np.cross(ahead, look)[2] > 0 else -1)
        offset = v[own] - middle
        # Behind the widest place of the ball the picture is folded back, out of everyone's sight.
        spot = np.column_stack([offset @ ahead, offset @ up]) / SEEN
        uv[own] = np.column_stack(
            [shift + 0.25 + 0.245 * np.clip(spot[:, 0], -1, 1), 0.5 + 0.49 * np.clip(spot[:, 1], -1, 1)]
        )

    dark, skin = tones.own("eye"), tones.own("eye_edge")
    disc, lens = (adult.mm("eye", n) / 2 for n in ("disc", "lens"))
    y, x = -((np.mgrid[:EYE, :EYE] + 0.5) / EYE - 0.5) * SEEN / 0.49
    x = -x
    r, turn, rng, image = np.hypot(x, y), np.arctan2(y, x), np.random.default_rng(seed), np.empty((EYE, 2 * EYE, 3))
    for s in (0, 1):
        c = np.broadcast_to(dark, (EYE, EYE, 3)).copy()
        # The clear lens is a ball in a black cup. Light from above gathers low in it, as in a glass marble.
        low = np.hypot(x / 0.92, y + 4) / lens
        glow = (
            step(low, 0.35, 0.93)
            * (1 - step(np.hypot(x, y) / lens, 0.90, 1.02))
            * step(-np.sin(turn - 0.2 + 0.3 * s), 0.05, 1.0)
        )
        c += glow[..., None] * (17, -2.5, -9.0)
        c += (step(r / lens, 0.2, 1.0) * (1 - step(r / lens, 0.96, 1.05)))[..., None] * (2.2, 0, -2.2)
        # Its edge shows as a soft line, and round it lies a narrow collar. In living eyes no pattern can be seen in it.
        collar = step(r, lens - 1, lens + 3) * (1 - step(r, disc - 5, disc + 1))
        fibers = 0.8 * _wavy(turn, rng, range(3, 24), 0.4)
        c += collar[..., None] * (3.0, 2.5, 1.5) + (collar * fibers)[..., None] * (1, 0.3, 0.2)
        # Beyond the disc the ball is as dark as the edge of the lid that lies on it.
        beyond = step(r, disc - 6, disc + 14)
        c = c * (1 - beyond[..., None]) + beyond[..., None] * (skin * (0.22, 0.42, 0.30))
        if highlight:
            # One soft spot, high up and a little ahead.
            spot = np.hypot(x - (13, 8)[s], (y - 21) / 1.15) / 6.4
            spot = 0.95 * np.exp(-(spot**2.4))[..., None]
            c = c * (1 - spot) + spot * (88, -2, -4)
        # The right eye is seen from the other side, with the front to the other hand.
        image[:, s * EYE : (s + 1) * EYE] = c
    return uv, tones.srgb(image)


def horn(form):
    """The two jaws, from black at the biting edge to amber at the rear."""
    v, first = form["beak_v"], int(form["beak_first"])
    u = np.empty(len(v))
    for own in (slice(0, first), slice(first, len(v))):
        x = v[own][:, 0]
        u[own] = (x - x.min()) / np.ptp(x)
    turn = np.arctan2(np.abs(v[:, 1]), v[:, 2] - v[:, 2].mean())
    uv = np.column_stack([0.02 + 0.96 * u, 0.02 + 0.96 * turn / np.pi])
    front, rear, rng = tones.own("beak"), tones.own("beak_rear"), np.random.default_rng(8)
    at = np.linspace(0, 1, BEAK)
    lines = _wavy(2 * np.pi * at, rng, range(2, 40), 0.3)[:, None]
    growth = np.cos(2 * np.pi * (at * 23 + 0.4 * _wavy(2 * np.pi * at, rng, range(1, 6))))[None]
    share = step(at[None] + 0.010 * lines, 0.66, 1.0)[..., None]
    image = front * (1 - share) + rear * share + (0.7 * lines + 0.8 * growth)[..., None] * (1, 0.3, 0.5)
    return uv, tones.srgb(image)[::-1]


def paint(form):
    """The places in the images for every vertex, {name: (n, 2)}, and the images, {name: rows of sRGB colors}."""
    out, images = {}, {}
    for name, make in (("suckers", suckers), ("cirri", cirri), ("beak", horn)):
        out[name], images[f"{name}_color"] = make(form)
    out["eyes"], images["eyes_color"] = eye(form, False)
    images["eyes_mujoco"] = eye(form, True)[1]
    return out, images
