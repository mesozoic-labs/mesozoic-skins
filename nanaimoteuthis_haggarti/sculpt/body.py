"""Mantle, head, eyes and funnel.

This animal is given no neck, like the living ones that were traced, and it has little that is hard: a blunt cone of jelly runs
into a head of the same width and then into the arms. It keeps its shape like a filled bag, a little heavy below, with broad
soft folds wherever something pulls on the skin. On the underside the funnel leaves through a narrow slit in the mantle.
"""

import numpy as np
from scipy.interpolate import UnivariateSpline
from scipy.ndimage import gaussian_filter1d

import adult
import skeleton

EYE, TIP, MOUTH = skeleton.EYE, skeleton.TIP, skeleton.MOUTH
OPENING_X = TIP - adult.mm("body", "opening_back")
LANDMARKS = {}

#: Broad soft folds: how wide and deep they are, and the places they run through as x in mm and the angle round the body in
#: degrees (0 is its left, 90 its back). They run from the roots of the fins and along the belly. Left and right are not alike, and
#: the back and the end of the mantle stay smooth.
FOLDS = (
    (56, 5, ((1035, 22), (1100, 36), (1150, 50), (1175, 64))),
    (54, 9, ((1010, -8), (870, -25), (670, -29), (470, -15))),
    (62, 7, ((980, -52), (700, -60), (450, -61), (270, -57))),
    (58, 5, ((470, 158), (380, 141), (310, 128), (280, 119))),
    (52, 8, ((1030, 187), (890, 207), (690, 212), (490, 197))),
    (66, 6, ((1080, 233), (780, 241), (500, 240), (290, 238))),
)


def _trunk():
    """Upright sections: x, half width, bottom, top, height of the widest place, squareness."""
    rows, full = [], adult.curve(adult.value("body", "soft_end"))
    for back, wide, tall in adult.mm("body", "stations")[1:]:
        x, wide, tall = TIP - back, wide * full(back / 1000), tall * full(back / 1000)
        wide -= 5 * np.exp(-(((x - EYE[0]) / 300) ** 2))  # The eyes stand out by this much.
        # The jelly is a little heavy: the belly hangs, the back flattens and the soft end droops.
        sag, droop = np.exp(-(((x - 1080) / 460) ** 2)), 30 * skeleton.step((x - 1250) / 700)
        low, high = -tall - 26 * sag - droop, tall - 15 * sag - droop
        rows.append(
            (
                x,
                wide,
                low,
                high,
                -droop - 0.13 * tall * skeleton.step(back / 400) * skeleton.step((x + 100) / 500),
                2.0 + 0.16 * sag,
            )
        )
    # Behind the last station it goes on as the round outline of the bundle of arms.
    for back in (480.0, 650.0, 800.0, 950.0):
        wide, tall = 1000 * adult.curve(adult.value("pose", "outline"))(back / 1000)
        middle = skeleton.axis(back)[2]
        rows.append((MOUTH[0] - back, wide, middle - tall, middle + tall, middle, 2.0))
    # Straight through the stations every one of them would show as a faint ring. So a smooth line runs by them, at most a few
    # millimeters away. The tip is round, and toward it the steps get smaller.
    rows = np.array(rows)
    from_tip, near = np.sqrt(TIP - rows[:, 0]), np.array([0.3, 1.6, 1.6, 1.6, 100])
    line = [
        UnivariateSpline(from_tip, column, 1 / (width + 1e-9 * from_tip), s=len(rows))
        for column, width in zip(rows[:, 1:].T, near)
    ]
    even = np.sqrt(
        np.concatenate([(5, 12, 22, 36, 54, 76, 102, 132), np.arange(166, TIP - rows[-1, 0], 36), [TIP - rows[-1, 0]]])
    )
    return np.column_stack([TIP - even**2, *(curve(even) for curve in line)])


def add_trunk(f):
    # The very tip is a small dome that fits inside the first section and leaves it in the same direction. Blended with it, or
    # with the sections farther apart, it would show rings.
    grain, f.grain = f.grain, 0.5
    f.loft(_trunk(), blend=0)
    f.grain = grain
    f.ellipsoid((TIP - 99.5, 0, -30), (100, 156, 140), blend=0)
    # The muscle at the root of each fin sits on the inner shell and lifts the skin above and below the fin.
    root = TIP - adult.mm("fin", "root_back"), adult.mm("fin", "root_height")
    f.ellipsoid((root[0] - 30, 385, root[1] + 6), (190, 240, 170), blend=205)
    # No bag of jelly is the same all round.
    for center, radii, height in (
        ((1330, 70, 370), (330, 330, 260), -19), ((1090, -60, 440), (300, 330, 200), 14), ((1430, -250, -200), (360, 280, 260), 20),
        ((1560, 240, -120), (260, 220, 240), -20), ((1250, 330, -260), (330, 240, 230), 16), ((640, -120, -430), (330, 280, 200), 17),
        ((330, 170, 390), (260, 300, 220), -15), ((-60, -250, 340), (330, 240, 220), 15), ((-90, 330, -260), (300, 230, 220), 14),
        ((820, -330, -300), (260, 240, 220), -13), ((300, -470, -190), (240, 200, 180), -11), ((290, 480, -200), (240, 200, 170), -9),
    ):  # fmt: skip
        f.bump(center, radii, height, side=1)


def _over(f, places):
    """Places on the skin from x and the angle round the body."""
    places = np.asarray(places, float)
    turn = np.deg2rad(places[:, 1])
    return f.trace(
        np.column_stack([places[:, 0], 0 * turn, 0 * turn]),
        np.column_stack([0 * turn, np.cos(turn), np.sin(turn)]),
        reach=900,
    )


def add_folds(f):
    """The broad folds of the skin. Each has a soft roll of skin beside it."""
    for wide, deep, places in FOLDS:
        places = np.asarray(places, float)
        way = np.linspace(0, 1, 9)
        places = np.column_stack([np.interp(way, np.linspace(0, 1, len(places)), places[:, i]) for i in (0, 1)])
        fade = np.sin(np.pi * np.clip(way, 0.03, 0.97)) ** 0.7
        path = _over(f, places)
        f.crease(path, wide * (0.6 + 0.4 * fade), deep * fade, side=1)
        along = np.gradient(path, axis=0)
        aside = np.cross(along, path * (0, 1, 1))
        aside /= np.linalg.norm(aside, axis=1, keepdims=True)
        f.crease(path + 1.7 * wide * aside, wide, -0.6 * deep * fade, side=1)


#: The funnel from its root inside the mantle: how far it has come from the mantle edge as a share of its length, sideways and
#: height in mm. It swings a little to one side, and at its end it lies on the head.
FUNNEL = np.array(
    [[-0.45, 0, -300], [-0.2, 0, -339], [0, 0, -372], [0.25, 2, -404], [0.5, 8, -436], [0.75, 18, -465], [1, 30, -485]],
    float,
)
#: How thick the wall of the funnel is at its mouth and the free edge of the mantle, and how far the edge stands off the funnel
#: and off the head beside it, in mm.
WALL, LIP, GAP = 12.0, 12.0, (8.0, 11.0)
#: How far the pockets under the edge reach forward, and how far from the midline they begin, in mm. Between them lies the funnel.
POCKET, BESIDE = 80.0, 86.0


def funnel():
    """Its middle line, and half its width and height."""
    length, base, tip = (adult.mm("funnel", n) for n in ("length", "width_base", "width_tip"))
    path = np.column_stack([OPENING_X - FUNNEL[:, 0] * length, FUNNEL[:, 1:]])
    size = [
        np.interp(FUNNEL[:, 0], [-0.45, 0, 1], [a * base, a * base, b * tip]) for a, b in ((0.5, 0.5), (0.43, 0.39))
    ]
    return path, *size


def _add_funnel(f):
    """A soft cone that leaves the mantle on the underside. Its last part is free, but it stays pressed to the head."""
    path, wide, tall = funnel()
    up = {"flat_axis": (0, 0, 1), "side": 1}
    f.tube(path[:-1], wide[:-1] - 1, flat=tall[:-1] - 1, blend=34, **up)
    # Its free end is a thin wall round a wide bore, and no knife has cut its edge.
    share = np.array([0.4, 0.55, 0.7, 0.82, 0.92, 1.0])
    turn = np.linspace(0, 2 * np.pi, 48, endpoint=False)
    uneven = 6 * np.sin(turn + 0.6) + 4 * np.sin(2 * turn + 1.9) + 1.5 * np.sin(5 * turn)
    middle, along = (
        np.array([np.interp(share, FUNNEL[:, 0], v) for v in p.T]).T for p in (path, np.gradient(path, axis=0))
    )
    along /= np.linalg.norm(along, axis=1, keepdims=True)
    side = np.cross(along, (0, 0, 1))
    side /= np.linalg.norm(side, axis=1, keepdims=True)
    wall = np.interp(share, (0.4, 1), (20, WALL))
    a, b = (np.interp(share, FUNNEL[:, 0], v) - 0.5 * wall - [9, 2, 0, 0, 0, 0] for v in (wide, tall))
    tube = (
        middle[:, None]
        + (a[:, None] * np.cos(turn))[..., None] * side[:, None]
        + (b[:, None] * np.sin(turn))[..., None] * np.cross(side, along)[:, None]
        + (np.clip(share * 2 - 1, 0, 1)[:, None] * uneven)[..., None] * along[:, None]
    )
    index = np.arange(tube[..., 0].size).reshape(tube.shape[:2])
    corners = index[:-1], np.roll(index[:-1], -1, 1), np.roll(index[1:], -1, 1), index[1:]
    faces = np.concatenate(
        [np.stack([corners[k] for k in three], -1).reshape(-1, 3) for three in ((0, 1, 2), (0, 2, 3))]
    )
    f.plate(tube.reshape(-1, 3), faces, np.repeat(wall, len(turn)), blend=20, side=1)
    # Slack skin lies in a few long soft folds on it.
    for turn, deep in ((200, 3.5), (262, 2.5), (318, 3.5)):
        turn = np.deg2rad(turn)
        aside = np.column_stack([0 * wide, wide * np.cos(turn), tall * np.sin(turn)])
        f.crease((path + aside)[2:], 13, deep * np.array([0.2, 0.8, 1, 0.8, 0.4]), side=1)
    inside, deep = (
        np.array([0.9, 0.87, 0.8, 0.58, 0.3]),
        1 - np.array([28, 60, 105, 150, 185]) / adult.mm("funnel", "length"),
    )
    f.tube(
        np.array([np.interp(deep, FUNNEL[:, 0], v) for v in path.T]).T,
        (wide[-1] - WALL) * inside,
        flat=(tall[-1] - WALL) * inside,
        blend=7,
        cut=True,
        **up,
    )
    LANDMARKS["funnel"], LANDMARKS["funnel_mouth"] = path, path[-1]


def mantle_edge(y):
    """How far along the body the free edge of the mantle runs on the underside, at these places across it."""
    away = np.abs(y) / (adult.mm("body", "opening_width") / 2)
    x = OPENING_X + 4 - 16 * np.clip(1 - away, 0, 1) + 95 * np.clip(away - 0.95, 0, None) ** 1.3
    return x + (3.5 * np.sin(y / 41 + 1.0) + 2 * np.sin(y / 19 + 0.4))


def add_opening(f):
    """The free edge of the mantle, a thin soft lip that hugs the root of the funnel, and the funnel. On both sides of it a narrow
    slit under the lip leads forward into a pocket."""
    half = adult.mm("body", "opening_width") / 2
    y = np.linspace(-1.7, 1.7, 137) * half
    away = np.abs(y) / half
    x = mantle_edge(y)

    def below(places):
        """The skin on the underside at these distances from the edge, forward."""
        at = np.broadcast_to(np.asarray(places, float), (len(y), np.shape(places)[-1])).T
        start = np.stack([x + at, np.broadcast_to(y, at.shape), np.full(at.shape, -250.0)], -1)
        return f.trace(start.reshape(-1, 3), (0, 0, -1), reach=380).reshape(start.shape)

    behind = np.array([-230, -190, -140, -95, -55, -25, 0, 22.0])
    bare = below(behind)
    # The mantle is stretched over the root of the funnel.
    path, wide, tall = funnel()
    room = LIP + GAP[0]
    f.tube(path[:3], wide[:3] + room, flat=tall[:3] + room, flat_axis=(0, 0, 1), blend=70, side=1)
    out = np.array([0, 9, 20, 35, 50, 75, 105, 145.0])
    slot = away < 0.985
    wide = np.sqrt(np.clip(1.2 - away**2, 0, 1) * (0.2 + 0.8 * skeleton.step((np.abs(y) - BESIDE) / 60)))
    under = 12 + np.outer(POCKET * wide, [0, 0.25, 0.5, 0.75, 1])
    roof, lip = below(under), below(out)
    lean = np.sqrt(1 + np.gradient(gaussian_filter1d(lip[0, :, 2], 3), y) ** 2)
    # Behind the edge the head lies deeper by the lip and the slit. Toward both ends the slit closes, the lip rests on the head,
    # and farther on only a soft line in the skin is left of it.
    gap = GAP[0] + (GAP[1] - GAP[0]) * skeleton.step((np.abs(y) - 70) / 45)
    deep = (gap + LIP - 7.5) * skeleton.step((1.13 - away) / 0.14) + 4.5 * skeleton.step((1.6 - away) / 0.45)
    sunk = lip[0, :, 2] + deep * lean - bare[-2, :, 2]
    soft = gaussian_filter1d(sunk, 9)
    for row, d in zip(bare, -behind):
        row[:, 2] += (sunk + (soft - sunk) * skeleton.step(d / 60)) * (1 - skeleton.step(d / 190)) - 12 * skeleton.step(
            (d - 95) / 95
        )
    bare[-1, :, 2] = below(np.array([22.0]))[0, :, 2] + deep * lean
    bare[..., 2] -= 25 * lean + 12 * skeleton.step((away - 1.45) / 0.2)
    f.sheet(bare, 50, blend=5, cut=True, side=1, smooth=False)
    _add_funnel(f)
    roof[..., 2] += (LIP - 3 + 0.06 * under.T + 0.5 * gap) * lean
    for turn in (1, -1):
        own = slot & (turn * y > BESIDE)
        f.sheet(roof[:, own], np.broadcast_to(gap, roof.shape[:2])[:, own], blend=3, cut=True, side=1, smooth=False)
    # The lip is a soft roll that stands out a little and fades into the mantle.
    thick = np.full(len(out), LIP)[:, None] + 5 * skeleton.step((away - 1.04) / 0.08)
    lip[..., 2] += (0.5 * thick + np.array([-3, -3, -3, -3, -2.7, -1.2, 1.5, 6])[:, None]) * lean
    lip[..., 2] += 11 * skeleton.step((away - 1.45) / 0.2)
    f.sheet(lip, thick, blend=4, side=1, smooth=False)
    # Over the funnel it lies tight, and a fine line is all that shows of the slit. At both ends it grows onto the head.
    shut = np.concatenate([roof[:1] - (13, 0, 0), roof])
    for part in (np.abs(y) < BESIDE - 8, *((1.03 < turn * y / half) & (turn * y / half < 1.2) for turn in (1, -1))):
        f.sheet(shut[:, part], 10, blend=8, side=1, smooth=False)
    line = np.flatnonzero(np.abs(y) < BESIDE + 4)[::5]
    foot = f.trace(np.column_stack([x - 8, y, 0 * y - 250])[line], (0, 0, -1), reach=380)
    f.crease(foot, 9, 3.5, side=1)
    # Beyond the slit the edge is only a soft line in the skin, up toward the eye.
    for turn in (1, -1):
        places = [
            (OPENING_X + 14, 270 + turn * 26, 1),
            (OPENING_X + 40, 270 + turn * 35, 6),
            (OPENING_X + 76, 270 + turn * 46, 8),
            (OPENING_X + 104, 270 + turn * 60, 4),
            (OPENING_X + 115, 270 + turn * 75, 0.3),
        ]
        f.crease(_over(f, [p[:2] for p in places]), 30, [p[2] for p in places], side=1)
    LANDMARKS["mantle_edge"] = lip[0][away < 1.25]


def oval(aside, turn, uneven=0.0):
    """Places round the opening of the eye, aside mm outside its edge, at the angles turn: 0 is in front, 90 above."""
    half = adult.mm("eye", "opening") / 2 + np.broadcast_to(aside, turn.shape)[:, None]
    half = half * (1 + uneven * np.sin(2 * turn + 0.7) + 0.6 * uneven * np.sin(3 * turn + 2.1))[:, None]
    return EYE + np.column_stack([half[:, 0] * np.cos(turn), 0 * turn, half[:, 1] * np.sin(turn)])


#: The folds round each eye, left and right: where each begins and ends as an angle, how far outside the edge of the opening, and
#: its depth. They come and go and never close to a ring.
LIDS = (
    ((38, 128, 27, 4.0), (140, 214, 31, 4.5), (72, 168, 47, 3.0), (222, 268, 26, 2.0)),
    ((60, 150, 30, 4.5), (158, 226, 26, 3.5), (28, 104, 49, 3.0), (150, 200, 48, 2.5)),
)


def add_eyes(f):
    """The eyes lie flush in the skin. Over each ball it has an upright oval hole, and the lid is only its thin soft edge."""
    turn, hole = np.linspace(0, 2 * np.pi, 49), adult.mm("eye", "opening") / 2
    for side, folds in zip((1, -1), LIDS):
        # Above, the head curves away from the ball, and there and behind the lid is heaviest.
        f.bump(EYE + (-10 - 6 * side, 0, 52), (98, 190, 86), 15 + 1.5 * side, side=side)
        heavy = (0.5 + 0.5 * np.cos(turn - np.deg2rad(122 + 9 * side))) ** 1.3
        f.crease(
            f.trace(oval(13 + 2 * heavy, turn, 0.02), (0, 1, 0), reach=120),
            13 + 3 * heavy,
            -(3.8 + 3.0 * heavy),
            side=side,
        )
        for start, end, aside, deep in folds:
            way = np.linspace(0, 1, 13)
            path = oval(aside + 6 * np.sin(2.6 * way + aside), np.deg2rad(start + (end - start) * way))
            f.crease(
                f.trace(path, (0, 1, 0), reach=120),
                7.5 + 2.5 * np.sin(np.pi * way),
                deep * np.sin(np.pi * way) ** 0.8,
                side=side,
            )
        f.tube(
            EYE + np.array([[0, -12, 0], [0, 130, 0]]),
            hole[0],
            flat=hole[1],
            flat_axis=(0, 0, 1),
            blend=8,
            cut=True,
            side=side,
        )
        LANDMARKS["left_lid" if side > 0 else "right_lid"] = f.trace(
            oval(6, turn) * (1, side, 1), (0, side, 0), reach=120
        )
