"""The skeleton inside the flesh, for the check that it fits and for the picture that shows it.

bones.npz holds 16 outlines that were traced from published figures, in millimeters:

femur_front, femur_out   thigh bone of IGM 100/986 from the outer side and the front: Norell & Makovicky 1999, fig. 10D
                         and 10C, 12.7 pixels to the millimeter by the printed bar.
tibia_front, tibia_out   shin bone of IGM 100/986, the same: fig. 11B and 11A, 10.05 pixels to the millimeter.
ilium, pubis, ischium    hip bones of IGM 100/985 from the side: Norell & Makovicky 1997, fig. 12, 11.4 pixels to the
                         millimeter, so that the ilium has the 132.8 mm of the paper's table. All were enlarged to the
                         lengths in IGM 100/986: ilium and pubis by 145.8/132.8, the ischium by 115.1/97.7. Above the
                         hip socket the ilium is made higher by 42/37.1, because in IGM 100/986 it rises 42 mm above the
                         middle of the socket (Norell & Makovicky 1999, fig. 17A). The pubis is not drawn from its
                         outline: pelvis() builds it from tubes.
skull_top, skull_low, jaw_low, orbit, naris, antorbital_fenestra, maxillary_fenestra, infratemporal_fenestra,
mandibular_fenestra      skull and lower jaw of MPC-D 100/25 from the right side: Turner 2012, fig. 28A, 9.125 pixels
                         to the millimeter by the printed bar. Not scaled: its thigh bone is as long as in IGM 100/986.

Limb bones run from their upper end to the lower one, hip bones start in the middle of the hip socket and the skull at
the jaw joint. Three widths of the skull are measured too, the others follow its picture (see WIDE). The other bones are
simple shapes with the lengths of adult.json, many of which are estimated. Ribs, belly ribs and the details of the
vertebrae are only drawn to complete the picture.
"""

from pathlib import Path

import numpy as np
from scipy.ndimage import gaussian_filter1d

import head
from adult import (
    FINGERS,
    FOOT,
    FOREARM,
    HAND,
    HEAD,
    JOINTS,
    PELVIS,
    SHANK,
    SPEC,
    SPINE,
    THIGH,
    TOES,
    UPPER_ARM,
    number,
    way,
)
from arms import blade
from body import rounded, rows
from sculptkit import surface
from sculptkit.field import Field

OUTLINES = dict(np.load(Path(__file__).resolve().parent / "bones.npz"))
#: Half the width of the skull at places ahead of the jaw joint: along its lower edge, at mid height, and along the
#: edges of its roof, then how far below the roof's middle these edges lie. It is 52 mm wide across the outer corners of
#: the lacrimals, which form a shelf level with the roof ahead of the eyes, 77 across the temples and 22 across the
#: snout in front of the eyes (MPC-D 100/25, Barsbold & Osmolska 1999, table 1). The places between follow its picture
#: from above (Turner 2012, fig. 28C), and the heights are estimated.
WIDE = np.array([
    [-14, 24.0, 30.0, 12.0, 6.0], [-10, 31.0, 34.5, 15.0, 7.0], [0, 33.0, 36.0, 21.0, 8.0], [6, 33.6, 37.2, 24.0, 9.0],
    [12, 34.0, 38.5, 26.0, 9.6], [20, 33.8, 37.0, 26.0, 9.2], [27, 33.0, 33.5, 26.0, 8.8], [40, 30.8, 30.0, 24.6, 7.0],
    [50, 29.5, 28.0, 24.0, 5.0], [60, 27.2, 25.6, 23.6, 3.8], [70, 23.4, 22.0, 23.0, 2.4], [77, 21.4, 20.6, 24.4, 1.4],
    [82, 20.2, 19.8, 26.0, 1.0], [87, 18.8, 18.4, 21.6, 1.4], [92, 17.4, 16.6, 16.4, 1.8], [100, 15.4, 14.0, 11.6, 2.0],
    [110, 14.0, 12.4, 10.8, 2.0], [130, 12.1, 11.3, 9.8, 1.8], [150, 11.2, 10.4, 9.2, 1.6], [170, 10.0, 9.4, 8.4, 1.6],
    [190, 9.0, 8.4, 7.2, 2.0], [200, 7.9, 7.2, 5.6, 2.4], [206, 5.9, 5.4, 4.0, 2.4], [211.4, 1.6, 1.6, 1.0, 1.0],
])  # fmt: skip
#: The same for the lower jaw, which closes inside the upper teeth, and how much farther in its lower edge lies.
JAW = np.array([
    [-11, 31.0, 2.5], [0, 32.0, 2.5], [20, 31.0, 2.5], [40, 28.0, 2.5], [67, 22.0, 2.5], [90, 15.6, 1.8],
    [110, 11.8, 1.0], [150, 8.4, 0.6], [180, 6.6, 0.6], [195, 4.6, 0.4], [200, 1.2, 0.0],
])  # fmt: skip


def spans(outline, at):
    """How far a closed outline reaches across at places along it: the lowest and the highest crossing."""
    p = np.vstack([outline, outline[:1]])
    low, high = np.full(len(at), np.inf), np.full(len(at), -np.inf)
    for (x0, y0), (x1, y1) in zip(p[:-1], p[1:]):
        if x0 != x1:
            y = np.where((at - x0) * (at - x1) <= 0, y0 + (at - x0) / (x1 - x0) * (y1 - y0), np.nan)
            low, high = np.fmin(low, y), np.fmax(high, y)
    return low, high


def within(outline, x, y):
    """Signed distance of places in the plane to a closed outline, negative inside."""
    p = np.vstack([outline, outline[:1]]).astype(float)
    best, inside = np.full(x.shape, np.inf), np.zeros(x.shape, bool)
    for a, b in zip(p[:-1], p[1:]):
        d = b - a
        t = np.clip(((x - a[0]) * d[0] + (y - a[1]) * d[1]) / max(d @ d, 1e-9), 0, 1)
        best = np.minimum(best, np.hypot(x - a[0] - t * d[0], y - a[1] - t * d[1]))
        if a[1] != b[1]:
            inside ^= ((a[1] > y) != (b[1] > y)) & (x < a[0] + (y - a[1]) / d[1] * d[0])
    return np.where(inside, -best, best)


def shaft(f, part, front, out, first, last, at, center, beside=None):
    """Sweep a limb bone along its segment. center gives the joints' places in both outlines, front then out.

    beside is how much of the outline's outer edge belongs to a second bone there. Returns the outer edge's place.
    """
    fine = np.arange(at[0], at[-1] + 0.5, 0.5)
    edges = np.array([*spans(front, fine), *spans(out, fine)])
    b, a, i, o = (
        np.interp(at, fine, e) for e in gaussian_filter1d(edges, 6, axis=1, mode="nearest")
    )  # Traced lines tremble.
    t = (at - first) / (last - first)
    middle = [(low + high) / 2 - (c[0] + (c[1] - c[0]) * t) for low, high, c in ((b, a, center[0]), (i, o, center[1]))]
    half, shift = (o - i) / 2, 0.0
    if beside is not None:
        shift = np.interp(t, *beside) / 2
        half = half - shift
    size = np.column_stack([half, (a - b) / 2, (a - b) / 2, np.full(len(at), 2.1)])
    f.sweep(*rounded(part(t, middle[0], middle[1] - shift), size, start=4, end=4), blend=3, sideways=part.out)
    return t, middle[0], middle[1] + (o - i) / 2


def thigh_and_shank(f):
    front, out = OUTLINES["femur_front"], OUTLINES["femur_out"]
    first, last = 10.6, 178.6  # The centers of the hip and the knee, from the bone's upper end.
    mid = [np.mean(spans(front, np.array([x]))) for x in (first + 6, last)]
    shaft(
        f,
        THIGH,
        front,
        out,
        first,
        last,
        np.arange(18, 184.5, 4.0),
        (mid, (-14.0, np.mean(spans(out, np.array([last]))))),
    )
    f.ellipsoid(JOINTS["hip"], (8.8, 8.8, 8.8), blend=3)
    f.tube([JOINTS["hip"], THIGH(0.05, 1, 15)], [6.6, 8.0], blend=5)
    front, out = OUTLINES["tibia_front"], OUTLINES["tibia_out"]
    first, last = -10.0, 218.0
    knee = float(spans(front, np.array([6.0]))[0][0]) + 18
    ends = [np.mean(spans(out, np.array([x]))) for x in (6.0, 218.0)]
    # The outline takes in the splint bone, the fibula, which runs along the outer side of the shin.
    splint = ([0.0, 0.16, 0.30, 0.66, 0.80], [0, 4.0, 5.4, 5.4, 0])
    t, ahead, edge = shaft(
        f,
        SHANK,
        front,
        out,
        first,
        last,
        np.arange(4, 224, 4.0),
        ((knee, np.mean(spans(front, np.array([last])))), ends),
        splint,
    )
    s = np.array([0.03, 0.10, 0.22, 0.40, 0.60, 0.78, 0.92])
    r = np.array([5.2, 4.2, 2.9, 2.4, 2.2, 1.8, 1.5])
    f.tube(SHANK(s, np.interp(s, t, ahead) + 1.5, np.interp(s, t, edge) - r + 0.4), r, blend=1.2)


def feet(f):
    f.ellipsoid(FOOT(0.075), (12, 13, 5), blend=3, pitch=-number("leg", "metatarsus_from_upright"))
    for toe, radii in ((2, (5.6, 3.9, 4.1, 6.4)), (3, (3.2, 3.6, 4.8, 7.4)), (4, (5.8, 3.8, 3.9, 6.2))):
        a, b = FOOT(0.10, 0, {2: -9.5, 3: 0, 4: 9.5}[toe]), TOES[toe][0]
        line = np.array([a + s * (b - a) for s in (0, 0.35, 0.72, 1)])
        line[1:3] += np.outer({2: (2.4, 1.6), 3: (0, 0), 4: (-3.6, -4.8)}[toe], FOOT.out)  # Packed tight in the middle.
        f.tube(line, radii, blend=1.5)
    f.tube([FOOT(0.10, -5.4, 12.6), FOOT(0.50, -7.2, 10.2)], [2.0, 1.1], blend=1)
    f.tube([TOES[1][0] - 26 * FOOT.axis + 8 * FOOT.out, TOES[1][0]], [1.8, 4.2], blend=1)
    for toe, places in TOES.items():
        size = np.array(SPEC["foot"]["bone_depth"]["value"][toe - 1], float) / 2
        knuckles(f, places[:-1], size * 0.94)


def knuckles(f, joints, size, waist=0.62):
    """Bones between joints: thick at both ends and slim between them."""
    for a, b, ra, rb in zip(joints[:-1], joints[1:], size[:-1], size[1:]):
        gap = 0.9 * (b - a) / np.linalg.norm(b - a)
        f.tube(
            [a + gap, a + 0.25 * (b - a), a + 0.62 * (b - a), b - gap],
            [ra, waist * ra + 0.5, waist * rb + 0.5, rb],
            blend=0.6,
        )


def slab(f, outline, out, thick, spacing=1.5):
    """A flat bone of the pelvis from its outline in side view. out is its distance from the midline."""
    low, high = outline.min(0) - 6, outline.max(0) + 6
    x, y, z = np.meshgrid(
        np.arange(low[0], high[0], spacing),
        np.arange(-4, 62, spacing),
        np.arange(low[1], high[1], spacing),
        indexing="ij",
    )
    d = np.maximum(within(outline, x[:, 0], z[:, 0])[:, None], np.abs(y - out(x, z)) - thick(x, z) / 2)
    origin = PELVIS((low[0], -4, low[1]))
    f.volume(d, origin, spacing, blend=2)
    f.volume(d[:, ::-1], origin * (1, -1, 1) - (0, spacing * (d.shape[1] - 1), 0), spacing, blend=2)


def pelvis(f):
    ilium = OUTLINES["ilium"] * np.where(OUTLINES["ilium"][:, 1:] > 0, (1, 42 / 37.1), 1)
    slab(
        f,
        ilium,
        lambda x, z: np.interp(z, [-10, 5, 42], [30, 25, 14]) + np.abs(x) * 0.06,
        lambda x, z: np.interp(z, [-8, 8, 40], [11, 5, 3]),
    )
    slab(
        f,
        OUTLINES["ischium"],
        lambda x, z: np.interp(x, [-85, -5], [9, 25]),
        lambda x, z: np.interp(x, [-85, -5], [3, 8]),
    )
    # The pubis runs back under the hip and ends in a boot. The two meet for the lower half of their length.
    f.tube(
        PELVIS([[14, 25, -13], [-14, 23, -30], [-62, 15, -57], [-110, 5, -86], [-150, 2.5, -106]]),
        [8, 5.5, 4.6, 5.2, 7],
        blend=2,
    )
    f.tube(
        PELVIS([[-134, 1.5, -112], [-156, 1.5, -108], [-172, 1.5, -86]]), [7.5, 9.5, 5.5], blend=4, flat=[3.4, 3.4, 2.8]
    )
    f.ellipsoid(PELVIS([0, 27, 0]), (17, 9, 17), blend=5)  # The rim of the socket, then the hole in it.
    f.ellipsoid(PELVIS([0, 27, -1]), (11.5, 30, 11.5), blend=1, cut=True)


def shoulders_and_arms(f):
    f.tube(
        [blade(0.02, 4), blade(0.16, 3), blade(0.55, 1), blade(1.0, 0)],
        [9.5, 6.4, 5.8, 7.6],
        blend=3,
        flat=[5.2, 3.2, 2.3, 1.9],
    )
    # The coracoid, a plate from the socket down to the front edge of the breastbone.
    top, low = JOINTS["shoulder"] + (0, -6, 0), np.array([298, 25, 373.0])
    s, w = np.linspace(0, 1, 4), np.array([[-9, 0, 9], [-12, 1, 13], [-13, 0, 14], [-10, 0, 12]])
    grid = (top + s[:, None] * (low - top) + (np.sin(np.pi * s) * 4)[:, None] * [0, 1.0, 0])[:, None] + w[
        ..., None
    ] * way(20)
    f.sheet(grid, 4.2, blend=3, side=0)
    f.tube(
        [JOINTS["shoulder"] + (15, -9, 13), (318, 32, 404), (322, 12, 392), (322, 0, 390)],
        [3.4, 3.3, 3.6, 4.0],
        blend=2,
    )
    f.ellipsoid((257, 22, 357), (43, 21, 3.4), blend=2, pitch=20)
    f.tube(
        [UPPER_ARM(t, a, 0) for t, a in ((0.0, 0), (0.12, 1), (0.36, 2), (0.65, 1), (0.92, 0), (1.0, 0))],
        [8.4, 7.6, 5.2, 4.5, 6.0, 6.8],
        blend=2,
    )
    f.tube(
        [UPPER_ARM(t, a, 2) for t, a in ((0.06, 7), (0.20, 11), (0.38, 5))],
        [2.4, 4.6, 2.2],
        blend=4,
        flat=[1.8, 2.2, 1.6],
        flat_axis=UPPER_ARM.out,
    )
    f.tube(
        [FOREARM(-0.05, -7), FOREARM(0.12, -6), FOREARM(0.5, -9.5), FOREARM(0.98, -3)], [4.6, 5.2, 3.8, 4.4], blend=1
    )
    f.tube([FOREARM(0.03, 4.5), FOREARM(0.45, 3.5), FOREARM(0.98, 3.5)], [3.8, 2.6, 3.6], blend=1)
    f.ellipsoid(HAND([-1, 1, 0]), (6.2, 5.4, 6.2), blend=2)
    for finger, places in FINGERS.items():
        flesh = np.array(SPEC["hand"]["flesh"]["value"][finger - 1], float)
        knuckles(f, HAND(places[:-1]), flesh * (0.50 if finger != 3 else 0.44))


def backbone(f):
    neck, trunk, sacrum, tail = (SPINE.at(SPINE.joints[k][:, 0]) for k in ("neck", "trunk", "sacrum", "tail"))

    def body(a, b, ra, rb, waist=0.74):
        gap = 0.7 * np.sign(b - a)
        f.tube(SPINE([a + gap, (a + b) / 2, b - gap]), [ra, waist * (ra + rb) / 2, rb], blend=0.8)

    for i, (a, b) in enumerate(zip(neck[:-1], neck[1:])):
        mid, r = (a + b) / 2, np.interp(i, [0, 8], [8.6, 6.0])
        body(a, b, r, r)
        f.tube(SPINE([a - 5, mid, b + 5], [9, 10, 11], [9, 7, 8.5]), [3.2, 2.6, 3.0], blend=2)
        f.tube(SPINE([mid, mid], [6, 10], 0), [6.0, 5.4], blend=3)
        f.tube(SPINE([mid + 1, mid - 2], [12, 18 - 0.5 * i], 0), [4.4, 3.4], blend=2, flat=[2.2, 1.6])
        f.tube(SPINE([b - 3, mid, a - 14], [-4, -8, -9], [7, 8, 7]), [2.2, 1.4, 0.7], blend=1)
    x, top, wide, low, half, _ = rows("trunk")
    for i, (a, b) in enumerate(zip(np.concatenate([trunk[:-1], sacrum[:-1]]), np.concatenate([trunk[1:], sacrum[1:]]))):
        mid, r = (a + b) / 2, np.interp(i, [0, 12, 18], [8.8, 9.4, 8.6])
        body(a, b, r, r, waist=0.80)
        center = SPINE(mid)
        tall = min(np.interp(i, [0, 4, 9, 13, 18], [26, 33, 40, 38, 30]), np.interp(center[0], x, top) - center[2] - 5)
        f.tube(
            SPINE([mid, mid - 1, mid - 3], [9, 0.55 * tall, tall - 5], 0),
            [6.0, 4.8, 5.6],
            blend=2,
            flat=[3.0, 1.9, 1.7],
        )
        if i < 13:
            f.tube(SPINE([mid, mid - 1], [11, 16], [4, 21]), [3.4, 2.4], blend=2)
        else:
            f.tube(SPINE([mid, mid], [3, 6], [6, np.interp(i, [13, 18], [13, 16])]), [4.5, 4.0], blend=3)
    for i, (a, b) in enumerate(zip(tail[:-1], tail[1:])):
        mid, r = (a + b) / 2, np.interp(i, [0, 5, 12, 22, 36], [8.4, 7.4, 5.6, 3.9, 1.5])
        body(a, b, r, r * 0.97, waist=0.78)
        up, down = (np.interp(i, [0, 4, 11, 22, 30], c) for c in ((27, 24, 15, 7, 3), (0, 22, 15, 8, 3)))
        if i < 14:
            f.tube(SPINE([mid, mid - 5], [r, up - 3], 0), [4.8, 3.6], blend=2, flat=[2.0, 1.5])
            f.tube(
                SPINE([mid, mid - 3], 0, [r * 0.6, np.interp(i, [0, 4, 11, 13], [24, 28, 17, 8])]), [2.6, 1.8], blend=2
            )
            if i:
                f.tube(SPINE([b + 1, b - 7], [-r, -down + 2.5], 0), [2.4, 2.8], blend=1, flat=[2.0, 1.4])
    # Bony rods, drawn out from the joints above and the chevrons below, stiffen the tail behind its root.
    u = np.linspace(tail[7], tail[34], 24)
    size = np.interp(u, tail[::-1], np.interp(np.arange(38), [0, 5, 12, 22, 37], [8.4, 7.4, 5.6, 3.9, 1.3])[::-1])
    for up, out in ((0.95, 0.5), (0.75, 0.95), (-1.0, 0.4), (-1.15, 0.0)):
        f.tube(
            SPINE(u, up * (size + 1.3), out * (size + 1.0)),
            np.interp(np.arange(24), [0, 5, 23], [0.9, 1.3, 0.8]),
            blend=0.6,
        )


def ribs(f):
    trunk = SPINE.at(SPINE.joints["trunk"][:, 0])
    x, top, wide, low, half, _ = rows("trunk")
    for i in range(1, 12):
        u = (trunk[i] + trunk[i + 1]) / 2
        start = SPINE(u)
        long = np.interp(i, [1, 3, 9, 11], [0.72, 1.0, 1.0, 0.62])
        turn = np.deg2rad(np.linspace(34, 34 + 100 * long, 9))
        s = np.linspace(0, 1, 9)
        px = start[0] - 6 - np.interp(i, [1, 11], [20, 34]) * s**1.3
        w, m, b = (np.interp(px, x, c) for c in (half, wide, low))
        y = np.sin(turn) * (w - 11)
        z = np.where(turn < np.pi / 2, m + np.cos(turn) * (start[2] + 21 - m), m + np.cos(turn) * (m - b - 10))
        path = np.vstack([SPINE(u, 4, 8), SPINE(u - 1, 14, 21), np.column_stack([px, y, z])[1:]])
        f.tube(
            path,
            np.interp(np.arange(10), [0, 2, 9], [2.6, 2.3, 1.5]),
            blend=1,
            flat=np.interp(np.arange(10), [0, 2, 9], [2.6, 1.7, 1.3]),
        )
        if 2 <= i <= 9:  # The splints that tie each rib to the next, as in birds.
            f.tube([path[4] + (0, 1.2, 0), path[4] + (-13, 1.4, 6), path[4] + (-27, 0.4, 13)], [2.0, 1.5, 0.8], blend=1)
    for k, px in enumerate(np.linspace(196, -124, 17)):  # Belly ribs.
        w, m, b = (np.interp([px, px - 9, px - 17], x, c) for c in (half, wide, low))
        reach = np.interp(k, [0, 4, 11, 16], [0.50, 0.66, 0.66, 0.40])
        y = np.array([0, 0.45, 0.88]) * reach * w
        z = b + 7 + (m - b) * (1 - np.sqrt(1 - (y / w) ** 2)) * 0.95
        f.tube(np.column_stack([[px, px - 9, px - 17], y, z]), [1.9, 1.7, 1.3], blend=1)


def teeth(f, along, roof):
    """Blades that lean and curve back. The upper ones pass outside the lower jaw, which ends below at the line roof."""
    upper = number("head", "upper_teeth")
    count, share = number("head", "lower_teeth")
    places = np.concatenate([np.linspace(203.5, 188, 4), np.linspace(180, 98.5, len(upper) - 4)])
    edge = OUTLINES["skull_low"][np.argsort(OUTLINES["skull_low"][:, 0])]
    for x, long in zip(places, upper):
        out = np.interp(x, *WIDE[:, :2].T) - np.interp(x, [100, 175], [1.6, 2.4])
        z = np.interp(x, *edge.T)
        tooth(
            f,
            [[x, out, z + 1.5], [x - 0.12 * long, out, z - 0.5 * long], [x - 0.38 * long, out - 0.9, z - 0.93 * long]],
        )
    for x in np.linspace(196, 101, int(count)):
        long = share * np.interp(x, places[::-1], upper[::-1])
        out = np.interp(x, *JAW[:, :2].T) - 1.4
        z = np.interp(x, along, roof)
        tooth(f, [[x, out, z - 1], [x - 0.10 * long, out, z + 0.5 * long], [x - 0.32 * long, out, z + 0.95 * long]])


def tooth(f, line):
    """One crown from its root to its tip: about twice as long as it is wide, and thin."""
    wide = 0.22 * np.linalg.norm(np.subtract(line[2], line[0]))
    f.tube(HEAD(line), [wide, 0.75 * wide, 0.35], blend=0.4, flat=[0.6 * wide, 0.42 * wide, 0.3])


def skull(f, spacing=1.0):
    corners = HEAD(np.stack(np.meshgrid((-20, 214), (0, 42), (-26, 74), indexing="ij"), -1).reshape(-1, 3))
    start = np.floor(corners.min(0))
    grid = np.stack(np.meshgrid(*(np.arange(a, b, spacing) for a, b in zip(start, corners.max(0))), indexing="ij"), -1)
    x, y, z = np.moveaxis(HEAD.local(grid), -1, 0)
    side = x[:, 0], z[:, 0]
    upper = np.vstack([OUTLINES["skull_top"], [[-3, 2]], OUTLINES["skull_low"][1:]])
    along = np.linspace(-9, 199, 40)
    bottom = np.interp(along, *OUTLINES["jaw_low"][np.argsort(OUTLINES["jaw_low"][:, 0])].T)
    roof = np.interp(along, [-9, 0, 20, 42, 60, 120, 199], [-1, -4, -1.5, 1.5, -5.5, -7.5, -6.0])
    lower = np.vstack([np.column_stack([along, bottom]), np.column_stack([along, roof])[::-1]])
    # How high between the lower edge of the skull and its roof places lie. The shelf stands out only near the roof.
    at = np.arange(-15.5, 211.4, 0.5)
    line = np.interp(x, at, spans(OUTLINES["skull_top"], at)[1])
    share = np.clip((z - 2) / np.maximum(line - 5, 8), 0, 1)
    low, middle, top, drop = (np.interp(x, WIDE[:, 0], c) for c in WIDE[:, 1:].T)
    near = np.clip((share - 0.6) / 0.4, 0, 1) ** np.where(top > middle, 4.0, 1.3)
    wide = np.where(share < 0.6, low + (middle - low) * share / 0.6, middle + (top - middle) * near)
    arched = z - line + drop * (y / top) ** 2
    jaw, inward = (np.interp(x, JAW[:, 0], c) for c in JAW[:, 1:].T)
    jaw = jaw - inward * np.clip((np.interp(x, along, roof) - z) / np.interp(x, along, roof - bottom), 0, 1)
    openings = "orbit", "naris", "antorbital_fenestra", "maxillary_fenestra", "infratemporal_fenestra"
    for outline, half, over, wall, holes in (
        (upper, wide, arched, 3.0, openings),
        (lower, jaw, -np.inf, 3.6, ("mandibular_fenestra",)),
    ):
        a, b = np.maximum(within(outline, *side)[:, None], over), np.abs(y) - half
        # The edges between sides and roof are rounded.
        d = np.where((a > -2) & (b > -2), np.hypot(np.maximum(a + 2, 0), np.maximum(b + 2, 0)) - 2, np.maximum(a, b))
        d = np.maximum(d, -(d + wall))
        for hole in holes:
            d = np.maximum(d, -np.maximum(within(OUTLINES[hole], *side)[:, None], 3 - np.abs(y)))
        d = np.concatenate([d[:, :0:-1], d], 1)
        f.volume(d, start * (1, 0, 1) - (0, spacing * (d.shape[1] // 2), 0), spacing, blend=0.5)
    f.ellipsoid(HEAD([6, 0, 44]), (19, 17, 15), blend=4)
    f.ellipsoid(HEAD([13, 15, 68]), (11, 8.5, 9), blend=1, cut=True)
    teeth(f, along, roof)
    # The ring of small plates in the front of the eye, 29 mm wide inside and 43 outside (a relative's, scaled to this
    # skull). The real eye filled it and was larger than the model's ball, so the ring lies a little behind its front.
    look, across, up = head.lids()
    turn = np.linspace(0, 2 * np.pi, 49)[:, None, None]
    size, ahead = (np.linspace(a, b, 4)[None, :, None] for a, b in ((14.7, 21.3), (4.8, -3.2)))
    f.sheet(HEAD(head.EYE) + ahead * look + size * (np.cos(turn) * across + np.sin(turn) * up), 1.4, blend=0.5)


def meshes():
    """The skeleton as (name, vertices, triangles), in millimeters."""
    out = []
    for name, parts, voxel, low, high in (
        ("axis", (backbone, ribs, pelvis), 1.7, (-835, -80, 312), (490, 80, 705)),
        ("limbs", (thigh_and_shank, feet, shoulders_and_arms), 1.5, (-32, -116, 0), (345, 116, 480)),
        ("skull", (skull,), 1.0, (445, -48, 600), (694, 48, 728)),
    ):
        f = Field(grain=0.8)
        for part in parts:
            part(f)
        v, faces = surface.extract(f, low, high, voxel)
        out.append((name, surface.relax(f, v, faces, rounds=2), faces))
    return out
