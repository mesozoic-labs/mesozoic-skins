"""Suckers and eyes. Each kind has a small image of its own, and none of their meshes has to be cut for it: every sucker
is a round picture seen from above, and so is the front of the eye. The fins are cut along their rims."""

import numpy as np

import adult
import suckers
from sculptkit import atlas, creases, tones
from sculptkit.creases import wavy
from sculptkit.surface import step

#: Pictures of suckers to a side of their image, and pixels to a side of each picture.
TILES, TILE = 8, 256
#: The color cells on the rim of a sucker do not grow with it. So every size has pictures of its own: from which
#: diameter in mm on, and for which diameter they are made. Each kind has a quarter of all pictures.
KINDS = ((3.5, 4.4), (2.0, 2.6), (1.15, 1.5), (0.0, 0.8))
#: How far from the middle of its picture each of suckers.ROWS lies, as a share of the way to its edge: about as far as
#: along the skin, from the floor of the hole over the dish and the lip and down to the foot.
WAY = dict(zip(suckers.ROWS, (
    0.0, 0.10, 0.14, 0.31, 0.44, 0.49, 0.55, 0.61, 0.67, 0.74, 0.82, 0.87, 0.92, 0.96, 1.0,
)))  # fmt: skip
#: Color cells stand on the outer side of the lip: so many on a mm2, and how large they are in mm.
DOTS = 38, 0.10
#: Pixels to a side of the picture of an eye, and how many degrees from the line of sight its edge lies.
EYE, SEEN = 1024, 58.0


def tone(name):
    """One of the animal's colors, as L*a*b*."""
    return tones.lab(adult.value("colors", name) / 255)


def sucker_places(form, seed=5):
    """Where each vertex of the suckers lies in their image."""
    part, number, row, turn = (form[f"suckers_{name}"] for name in ("part", "number", "row", "turn"))
    own = part.astype(int) * 1000 + number
    names, which = np.unique(own, return_inverse=True)
    size = np.concatenate([suckers.rows(name).size for name in suckers.skeleton.ARMS])
    kind = np.array([next(k for k, (least, _) in enumerate(KINDS) if one >= least) for one in size])
    rng, tile, each = np.random.default_rng(seed), np.empty(len(names), int), TILES**2 // len(KINDS)
    for k in range(len(KINDS)):
        some = np.flatnonzero(kind == k)
        # Neighbors never have the same picture.
        order = np.concatenate([rng.permutation(each) for _ in range(len(some) // each + 1)])[: len(some)]
        tile[some] = k * each + order
    turn = turn + rng.uniform(0, 2 * np.pi, len(names))[which]
    away = 0.47 * np.array(list(WAY.values()))[row]
    corner = np.column_stack(np.divmod(tile[which], TILES)) + 0.5
    return (corner + away[:, None] * np.column_stack([np.cos(turn), np.sin(turn)])) / TILES


def _sucker(rng, wide):
    """The picture of one sucker so many mm wide, in L*a*b*."""
    y, x = (np.mgrid[:TILE, :TILE] + 0.5) / TILE - 0.5
    away, turn = np.hypot(x, y) / 0.47, np.arctan2(y, x)
    dish, rim, hole, stalk, skin = (tone(f"sucker_{name}") for name in ("dish", "rim", "hole", "stalk", "side"))
    # Nothing on it is quite round, but the hole in the middle.
    at = away + 0.012 * np.minimum(away / 0.3, 1) * wavy(turn, rng, range(1, 8), 0.8)
    red = np.clip(rng.normal(0.8, 0.2), 0.4, 1.1)
    edge = dish + red * (rim - dish)
    # The flesh of the dish is thick and white round the hole, and thin and clear toward the lip.
    clear = dish - (7, -0.8, 1.6)
    color = tones.ramp(at, [
        (0.0, 0.9 * hole), (0.09, hole), (0.15, 0.4 * hole + 0.6 * dish), (0.21, dish + (2, 0, 0)), (0.29, dish),
        (0.40, clear), (0.46, clear + (3, 0, 0)), (0.51, clear + 0.5 * (edge - clear)), (0.56, edge),
        (0.63, edge + 0.4 * (stalk - edge)), (0.76, stalk), (0.90, 0.5 * (stalk + skin)), (0.985, skin), (1.2, skin),
    ])  # fmt: skip
    # Faint streaks run from the hole over the dish to the lip, no two alike, and shallow rings cross them.
    round_ = rng.uniform(3.2, 4.6) * np.array([np.cos(turn), np.sin(turn)])
    streak = np.stack([*round_, 2.6 * at + rng.uniform(0, 90)], -1).reshape(-1, 3)
    streak = creases.grain(streak, 1.0, 11) + 0.6 * creases.grain(streak, 0.45, 12)
    streak = streak.reshape(at.shape) * step(at, 0.15, 0.24) * (1 - step(at, 0.42, 0.52))
    ring = np.sin(2 * np.pi * at / 0.055 + 1.5 * wavy(turn, rng, range(2, 9))) * step(at, 0.2, 0.3)
    ring *= 1 - step(at, 0.40, 0.46)
    color = color + np.multiply.outer(1.5 * streak + 0.4 * ring, (1, -0.15, -0.1))
    # Single color cells stand on the lip and thinly down the stalk, closer on one side than on the other.
    many, each = DOTS[0], DOTS[1] / 0.6
    mm = np.column_stack([(x / 0.47).ravel(), (y / 0.47).ravel(), np.full(x.size, 3.1 + rng.uniform(0, 40))])
    mm[:, :2] *= 1.25 * wide
    # One layer of them holds 0.6 where each has its square.
    share = np.full(x.size, min(0.5 * many * each**2 / 0.6, 1))
    dots = np.maximum(*(creases.dots(mm, each, share, int(rng.integers(1000))) for _ in range(2))).reshape(at.shape)
    dots = dots * step(at + 0.012 * wavy(turn, rng, range(1, 5)), 0.445, 0.50) * (1 - 0.8 * step(at, 0.62, 0.74))
    color += 0.8 * (dots * (1 - step(at, 0.80, 0.95)))[..., None] * (tone("sucker_dots") - color)
    # Each has a tone of its own, but all end in that of the skin on which they stand.
    blotch = creases.grain(mm, 0.6, 8).reshape(at.shape) * (1 - step(at, 0.80, 0.97))
    own = np.multiply.outer(1 - step(at, 0.80, 0.97), rng.normal(0, 1, 3) * (1.4, 0.7, 0.8))
    return color + np.multiply.outer(0.8 * blotch, (1, -0.2, 0.1)) + own


def sucker_image(seed=3):
    rng = np.random.default_rng(seed)
    image, each = np.empty((TILES * TILE, TILES * TILE, 3)), TILES**2 // len(KINDS)
    for tile in range(TILES**2):
        a, b = np.multiply(divmod(tile, TILES), TILE)
        image[b : b + TILE, a : a + TILE] = _sucker(rng, KINDS[tile // each][1])
    return tones.srgb(image)[::-1]


def fin_places(form, normal):
    """The upper and the lower side of each fin laid out flat, a place for every corner of every triangle."""
    f = form["fins_f"]
    below = normal[f].mean(1)[:, 2] < 0
    return atlas.lay_out(form["fins_v"], f, 2 * form["fins_side"][f[:, 0]] + below, np.ones(4), 60, 0.2, 8, 0.01, 0.2)[
        0
    ]


def eye_places(form):
    """The front of the eyeballs fills their image, and what lies farther round is drawn together on its edge. In the
    kit's places the whole ball fills it, with 180 degrees from the line of sight at its edge."""
    way = form["eyes_uv"] - 0.5
    far = np.maximum(np.linalg.norm(way, axis=1, keepdims=True), 1e-9)
    return 0.5 + 0.5 * way / far * np.minimum(360 * far / SEEN, 0.98)


def eye_image(highlight, seed=6):
    """The eye from the front: a level black bar in a thin layer that shines like brass above and paler below, with fine
    dark lines and cells in it. highlight paints the reflection of a lamp, for a renderer that shows none."""
    y, x = 1 - (np.mgrid[:EYE, :EYE] + 0.5) / EYE * 2
    x, rng = -x, np.random.default_rng(seed)
    # Where each pixel lies on the ball, in mm seen from the front.
    angle, turn = np.deg2rad(SEEN) * np.hypot(x, y), np.arctan2(y, x)
    ball = 0.5 * adult.value("eye", "ball")
    r = ball * np.sin(np.minimum(angle, 0.5 * np.pi))
    u, v = r * np.cos(turn), r * np.sin(turn)
    p = np.column_stack([u.ravel(), v.ravel(), np.full(u.size, 2.2)])

    def grain(size, number):
        return creases.grain(p, size, number).reshape(u.shape)

    wide, middle, ends = 0.5 * adult.value("eye", "pupil")
    top, low, black = tone("iris_top"), tone("iris_low"), tone("pupil")
    share = step(v + 0.35 * grain(1.6, 2), -1.6, 2.2)[..., None]
    color = low * (1 - share) + top * share
    # Fibers run out from the bar, and the cells of the skin go on over them.
    off = np.hypot(np.maximum(np.abs(u) - 0.75 * wide, 0), v)
    fiber = np.sin(34 * turn + 1.2 * wavy(turn, rng, range(1, 9), 0.6) + 1.5 * grain(0.8, 3))
    color = color + np.multiply.outer(2.2 * fiber * step(off, 0.4, 1.4) + 2.0 * grain(0.45, 4), (1, 0.1, 0.4))
    dots = np.maximum(*(
        creases.dots(p, size, 0.8 * step(off, 0.8, 2.6).ravel(), number).reshape(u.shape)
        for size, number in ((0.17, 5), (0.23, 7))
    ))  # fmt: skip
    color = color + (0.45 * dots)[..., None] * (tone("eye_bar") - color)
    # Darker toward the lids, above all under the upper one.
    broad, tall = adult.value("eye", "opening") / 2
    dim = step(np.hypot(u / (broad + 0.35), (v + 0.35) / (tall + 0.7)), 0.72, 1.12)
    color = color * (1 - 0.72 * dim[..., None])
    # The bar is higher at its ends. A bright line runs round it.
    across = np.clip(np.abs(u) / wide, 0, 1)
    high = middle + (1.03 * ends - middle) * step(across, 0.05, 0.95) ** 1.3
    high = high * (1 - np.clip((across - 0.84) / 0.16, 0, 1) ** 3.0) ** 0.5 + 0.03 * grain(1.1, 9)
    beyond = np.where(np.abs(u) < wide, np.abs(v) - high, np.hypot(np.abs(u) - wide, v))
    color = color + (0.9 * np.exp(-(((beyond - 0.16) / 0.12) ** 2)))[..., None] * (6, 0, 6)
    inside = 1 - step(beyond, -0.07, 0.07)
    color = color * (1 - inside[..., None]) + inside[..., None] * black
    if highlight:
        spot = np.hypot(u + 1.3, v - 2.3) / 0.62
        spot = 0.92 * np.exp(-(spot**2.6))[..., None]
        color = color * (1 - spot) + spot * (93, -1, -3)
    return tones.srgb(color)


def paint(form):
    """The places in the images for every vertex, {name: (n, 2)}, and the images, {name: rows of sRGB colors}."""
    images = {"suckers_color": sucker_image(), "eyes_color": eye_image(False), "eyes_mujoco": eye_image(True)}
    return {"suckers": sucker_places(form), "eyes": eye_places(form)}, images
