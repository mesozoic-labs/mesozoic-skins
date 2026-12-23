"""Mantle, head, eyes and funnel.

A finned octopus has no neck and hardly a hard part: a blunt cone of jelly runs into a head of the same width and then into the
arms. It keeps its shape like a filled bag, a little heavy below, with broad soft folds wherever something pulls on the skin. On
the underside the funnel leaves through a narrow slit in the mantle.
"""

import numpy as np

import adult
import skeleton

EYE, TIP, MOUTH = skeleton.EYE, skeleton.TIP, skeleton.MOUTH
OPENING_X = TIP - adult.mm("body", "opening_back")
LANDMARKS = {}

#: Broad soft folds: how wide and deep they are, and the places they run through as x in mm and the angle round the body in
#: degrees (0 is its left, 90 its back). They run from the roots of the fins, along the belly, across the soft end of the mantle
#: and from the eyes to the arms. Left and right are not alike.
FOLDS = (
    (50, 10, ((1035, 24), (1110, 42), (1175, 64), (1200, 88))),
    (46, 9, ((455, 24), (385, 41), (330, 62), (310, 84))),
    (54, 9, ((1010, -8), (870, -25), (670, -29), (470, -15))),
    (62, 9, ((980, -52), (700, -60), (450, -61), (270, -57))),
    (48, 9, ((1050, 158), (1150, 139), (1240, 118), (1270, 98))),
    (50, 11, ((470, 156), (370, 137), (280, 119), (240, 98))),
    (52, 8, ((1030, 187), (890, 207), (690, 212), (490, 197))),
    (66, 8, ((1080, 233), (780, 241), (500, 240), (290, 238))),
    (80, 7, ((1540, -84), (1590, -42), (1650, 4), (1680, 52))),
    (74, 8, ((1330, 196), (1410, 232), (1440, 274), (1400, 312))),
    (90, 6, ((1250, 70), (1420, 82), (1600, 100), (1720, 128))),
)


def _trunk():
    """Upright sections: x, half width, bottom, top, height of the widest place, squareness."""
    rows, full = [], adult.curve(adult.value("body", "soft_end"))
    for back, wide, tall in adult.mm("body", "stations")[1:]:
        x, wide, tall = TIP - back, wide * full(back / 1000), tall * full(back / 1000)
        wide -= 20 * np.exp(-(((x - EYE[0]) / 300) ** 2))  # The eyes stand out by this much.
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
    return rows


def add_trunk(f):
    # The very tip is a small dome that fits inside the first section. The sections lie close together, or it shows rings.
    grain, f.grain = f.grain, 0.5
    f.loft(_trunk(), blend=0)
    f.grain = grain
    f.ellipsoid((TIP - 100, 0, -29), (100, 150, 132), blend=14)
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
#: height in mm. It swings a little to one side.
FUNNEL = np.array(
    [[-0.45, 0, -292], [-0.2, 0, -326], [0, 0, -357], [0.25, 2, -403], [0.5, 8, -449], [0.75, 18, -489], [1, 30, -518]],
    float,
)
WALL = 23.0


def _funnel():
    length, base, tip = (adult.mm("funnel", n) for n in ("length", "width_base", "width_tip"))
    path = np.column_stack([OPENING_X - FUNNEL[:, 0] * length, FUNNEL[:, 1:]])
    return path, np.interp(FUNNEL[:, 0], [-0.45, 0, 1], [0.5 * base, 0.5 * base, 0.5 * tip])


def add_funnel(f):
    """A soft cone that leaves the mantle on the underside. Its last part is free of the head, over a shallow bed."""
    f.bump((OPENING_X - 210, 10, -450), (230, 150, 110), -20, side=1)
    path, radius = _funnel()
    f.tube(path, radius, blend=30, side=1)
    # Its mouth is open, with a thick wall that rolls outward a little.
    end = path[-1] - path[-2]
    end /= np.linalg.norm(end)
    one = np.cross(end, (0, 0, 1))
    one /= np.linalg.norm(one)
    turn = np.linspace(0, 2 * np.pi, 25)
    ring = one * np.cos(turn)[:, None] + np.cross(end, one) * np.sin(turn)[:, None]
    bore = radius[-1] - WALL
    f.tube(path[-1] + 30 * end + ring * (bore + 0.55 * WALL), 0.56 * WALL, blend=22, side=1)
    f.tube(
        [path[-1] + d * end for d in (80, 38, 10, -40, -100)],
        [bore + 14, bore + 5, bore, 0.85 * bore, 0.5 * bore],
        blend=12,
        cut=True,
        side=1,
    )
    LANDMARKS["funnel"], LANDMARKS["funnel_mouth"] = path, path[-1] + 25 * end


def add_opening(f):
    """The free edge of the mantle: one narrow slit that curves round the root of the funnel, under a soft cuff."""
    half = adult.mm("body", "opening_width") / 2
    share = np.linspace(-2.3, 2.3, 47)
    y, away = share * half, np.abs(share)
    x = OPENING_X + 4 - 16 * np.clip(1 - away, 0, 1) + 95 * np.clip(away - 0.95, 0, None) ** 1.3
    skin = f.trace(np.column_stack([x + 110, y, 0 * y - 250]), (0, 0, -1), reach=350)[:, 2]
    path, radius = _funnel()
    order = np.argsort(path[:, 0])

    def slit(at):
        """The middle of the slit at distances at from the edge: just under the skin, and bowed out round the funnel."""
        place = x + at
        middle, wide = (np.interp(place, path[order, 0], v[order]) for v in (path[:, 2], radius))
        room = wide + 10
        z = np.minimum(
            skin + 11,
            middle - np.sqrt(np.clip(room**2 - (y - np.interp(place, path[order, 0], path[order, 1])) ** 2, 0, None)),
        )
        for _ in range(14):
            z[1:-1] = np.minimum(0.25 * z[:-2] + 0.5 * z[1:-1] + 0.25 * z[2:], z[1:-1] + 0.6)
        return z

    fade = skeleton.step((2.25 - away) / 1.35)
    edge = np.column_stack([x, y, slit(0) - 27 * fade + 34 * (1 - fade)])
    rows = [
        edge + np.column_stack([0 * y + d, 0 * y, (skin + 12 - edge[:, 2]) * t])
        for d, t in ((0, 0), (50, 0.04), (130, 0.4), (250, 1.0), (400, 1.5))
    ]
    f.sheet(
        np.array(rows),
        np.array([[34.0], [38.0], [50.0], [50.0], [30.0]]) * (0.2 + 0.8 * fade),
        blend=50,
        side=1,
        smooth=False,
    )
    # The slit runs forward under the cuff. Behind the edge it stays open, so that the cuff stands free of the funnel. Toward both
    # ends the pocket becomes less and less deep, and it ends round.
    open_ = away < 1.12
    deep = 0.1 + 0.9 * np.sqrt(1 - (away[open_] / 1.12) ** 2)
    rows = [
        np.column_stack([x[open_] + d * deep, y[open_], slit(0)[open_] + (slit(d) - slit(0))[open_] * deep + up * deep])
        for d, up in ((-74, -16), (-36, -5), (0, 0), (45, 4), (95, 14))
    ]
    thick = np.array([[14.0], [20.0], [20.0], [17.0], [14.0]])
    thick = thick + (14 - thick) * (1 - deep)
    f.sheet(np.array(rows), thick, blend=22, cut=True, side=1, smooth=False)
    # Beyond the slit the edge is only a soft line in the skin, up toward the eye.
    for turn in (1, -1):
        places = [
            (OPENING_X + 14, 270 + turn * 23, 2),
            (OPENING_X + 40, 270 + turn * 33, 8),
            (OPENING_X + 76, 270 + turn * 45, 8),
            (OPENING_X + 104, 270 + turn * 60, 4),
            (OPENING_X + 115, 270 + turn * 75, 0.3),
        ]
        f.crease(_over(f, [p[:2] for p in places]), 30, [p[2] for p in places], side=1)
    LANDMARKS["mantle_edge"] = edge[away < 1.4]


def _ring(half, wobble, center=EYE, count=48):
    """An uneven oval round the eye. half is half its width and height, the same all round or for each point."""
    turn = np.linspace(0, 2 * np.pi, count + 1)
    r = 1 + wobble * np.sin(2 * turn + 0.7) + 0.6 * wobble * np.sin(3 * turn + 2.1)
    wide, tall = np.broadcast_to(half, (count + 1, 2)).T
    return np.column_stack(
        [center[0] + wide * r * np.cos(turn), np.full(count + 1, center[1]), center[2] + tall * r * np.sin(turn)]
    )


def add_eyes(f):
    """The ball makes a low swelling. The skin over it has an upright oval hole with a thick soft rim that can close over it."""
    ball, hole = adult.mm("eye", "ball") / 2, adult.mm("eye", "opening") / 2
    f.ellipsoid(EYE - (0, ball + 38, 0), (ball + 70, ball + 38, ball + 55), blend=150)
    turn = np.linspace(0, 2 * np.pi, 49)
    for side in (1, -1):
        # The lid is one thick fold, heaviest above and behind the eye. The skin has sunk in round it, more in some places.
        above = 0.5 + 0.5 * np.sin(turn - 0.25)
        behind = 0.5 + 0.5 * np.cos(turn + 2.4 * side)
        f.crease(
            f.trace(_ring(hole + 26 + 5 * above[:, None], 0.03), (0, 1, 0), reach=120),
            21 + 5 * above,
            -(10 + 8 * above),
            side=side,
        )
        f.crease(
            f.trace(_ring(hole + 80, 0.07), (0, 1, 0), reach=130), 26, 3 + 7 * above * behind + 3 * behind, side=side
        )
        # A slack second fold hangs over it from the brow.
        brow = np.linspace(0.12, 0.72, 15) * np.pi + (0.1 if side > 0 else 0.0)
        fade = np.sin(np.linspace(0, np.pi, 15))
        arc = EYE + np.column_stack([(hole[0] + 86) * np.cos(brow), 0 * brow, (hole[1] + 74) * np.sin(brow)])
        f.crease(f.trace(arc, (0, 1, 0), reach=140), 30, -11 * fade, side=side)
        f.crease(
            f.trace(arc + 48 * np.column_stack([np.cos(brow), 0 * brow, np.sin(brow)]), (0, 1, 0), reach=160),
            30,
            6 * fade,
            side=side,
        )
        f.ellipsoid(EYE + (0, 14, 0), (1.06 * hole[0], 76, 1.06 * hole[1]), blend=22, cut=True, side=side)
    LANDMARKS["eye"] = EYE - (0, ball + 6, 0)
