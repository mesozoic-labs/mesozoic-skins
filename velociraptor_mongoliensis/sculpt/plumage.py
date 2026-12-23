"""The soft outer shape that the coat gives the body, and which feathers grow where and which way they lie."""

import numpy as np
from scipy.ndimage import gaussian_filter

import head
from adult import FOREARM, HAND, HEAD, JOINTS, PELVIS, SHANK, SPEC, SPINE, THIGH, UPPER_ARM, number, way
from body import rounded, rows, slices
from sculptkit.field import Field
from sculptkit.pattern import noise
from sculptkit.surface import step

#: Feather length, how much of it shows, width, and how high the plumage stands, for each part of the body.
SIZES = {k: np.array(v["value"], float) for k, v in SPEC["coat"].items() if k != "note"}
#: How loose the feathers of each part are: 0 is a closed vane, 1 is down.
LOOSE = SPEC["barbs"]["loose"]["value"]


def high(name):
    return SIZES[name][3]


def rough():
    """The parts of the coat's outer shape, without the head, the forearms and the hands."""
    f = Field(grain=1.6)
    trunk(f)
    neck(f)
    tail(f)
    leg(f)
    # The upper arm lies in the contour of the flank.
    grow = high("upper_arm")
    f.tube([JOINTS["shoulder"] + (6, -8, 6), UPPER_ARM(0.35, -4, -5), UPPER_ARM(0.72, -2, -3), UPPER_ARM(1.0, 2, -3)],
           np.array([34, 25, 18, 13]) + grow, blend=38, flat=np.array([24, 17, 13, 11]) + grow, flat_axis=UPPER_ARM.out)  # fmt: skip
    return f


def body(spacing=4.0):
    """The body as its feathers round it off, without the forearms and hands.

    Feathers bridge every hollow between the muscles, so the parts are melted together: the grid of distances is blurred,
    strongly on the trunk and the back of the head, and hardly at the shanks and the tip of the tail.
    """
    low, high_ = np.array([-852.0, 0.0, 60.0]), np.array([568.0, 128.0, 780.0])
    axes = [np.arange(a, b + spacing, spacing) for a, b in zip(low, high_)]
    q = np.stack(np.meshgrid(*axes, indexing="ij"), -1)
    face, origin, fine = head.solid(reach=9.0)
    places = HEAD.local(
        np.stack(np.meshgrid(*(o + fine * np.arange(n) for o, n in zip(origin, face.shape)), indexing="ij"), -1)
    )
    face = face - cover(places)
    whole = rough()
    whole.volume(face, origin, fine, blend=14)
    # The hood that runs from the back of the skull into the neck.
    end = SPINE.head
    whole.tube([HEAD([14, 0, 23]), HEAD([-12, 0, 19]), SPINE(end - 26, 0), SPINE(end - 60, -1), SPINE(end - 104, -2)],
               [36, 41, 42, 41.5, 40.5], blend=16, flat=[31, 34.5, 36.5, 36.5, 36])  # fmt: skip
    # The throat's feathers round off the corner between the jaw and the neck.
    whole.tube([HEAD([46, 0, -8]), HEAD([16, 0, -13]), HEAD([-8, 0, -24]), SPINE(end - 62, -20)], [17, 21, 24, 26], blend=22,
               flat=[15, 21, 25, 27])  # fmt: skip
    half = whole(q.reshape(-1, 3)).reshape(q.shape[:3])
    grid = np.concatenate([half[:, :0:-1], half], 1)
    x, z = np.broadcast_to(q[..., 0], half.shape), np.broadcast_to(q[..., 2], half.shape)
    most = step(x, -420, -250) * (1 - step(x, 395, 470)) * step(z, 235, 330)
    # The corner between the crown and the nape rounds off as well.
    ahead = (x - HEAD.origin[0]) * HEAD.axes[0, 0] + (z - HEAD.origin[2]) * HEAD.axes[0, 2]
    most = np.maximum(most, step(ahead, -95, -50) * (1 - step(ahead, 0, 32)) * step(z, 600, 640))
    most = np.concatenate([most[:, :0:-1], most], 1)
    # Blurring draws round shapes in a little. Giving that back keeps the girth.
    soft, slight = gaussian_filter(grid, 11 / spacing) - 1.3, gaussian_filter(grid, 4 / spacing) - 0.4
    rounded_ = most * soft + (1 - most) * slight
    # The face comes from its own finer grid. There the coarse one draws back below it.
    rounded_ += (
        4 * step(np.concatenate([ahead[:, :0:-1], ahead], 1), 22, 40) * (np.concatenate([z[:, :0:-1], z], 1) > 560)
    )
    f = Field(grain=1.6)
    f.volume(rounded_, np.array([low[0], -axes[1][-1], low[2]]), spacing, blend=20)
    f.volume(np.maximum(face, 20 - places[..., 0]), origin, fine, blend=3)
    head.brow(f)
    f.ellipsoid(HEAD(head.EYE), (head.EYE_RADIUS + 1.5,) * 3, blend=2.5)
    # A fine point behind the last bone of the tail, so that the last small feathers lie straight and do not fold around it.
    end, back = SPINE.tail_tip, -way(SPINE.angle(SPINE.tail_tip))
    f.tube([SPINE(end + 30), SPINE(end + 4), SPINE(end) + 24 * back], [4.6, 3.6, 0.7], blend=3)
    return f


def trunk(f):
    x, top, wide, low, half, square = rows("trunk")
    above = np.interp(
        x,
        [-190, -100, 0, 100, 230, 330],
        [high(k) for k in ("tail_root", "hip", "hip", "lower_back", "upper_back", "neck_top")],
    )
    below = np.interp(
        x, [-190, -120, 0, 150, 260, 345], [high(k) for k in ("vent", "vent", "belly", "belly", "belly", "belly")]
    )
    beside = np.interp(
        x, [-190, -60, 60, 160, 260, 345], [high("tail_root"), 13, high("flank"), high("flank"), 12, high("neck_side")]
    )
    top, low, half = top + above, low - below, half + beside
    keep = x > -110
    path = np.column_stack([x, np.zeros_like(x), wide])[keep]
    f.sweep(
        *rounded(path, np.column_stack([half, top - wide, wide - low, np.full(len(x), 2.1)])[keep], start=40), blend=36
    )
    # The belly rounds off behind the pubis, and a loose vent climbs from there to the root of the tail.
    path = [(-20, 0, 378), (-90, 0, 377), (-140, 0, 378), (-186, 0, 399), (-232, 0, 428), (-290, 0, 447)]
    f.tube(path, [70, 67, 62, 47, 31, 18], blend=44, flat=[58, 50, 42, 36, 29, 18])
    f.tube([(-60, 0, 446), (-140, 0, 440), (-230, 0, 450)], [58, 50, 34], blend=44, flat=[52, 44, 32])
    # The foot of the pubis keeps a soft corner in the outline.
    f.ellipsoid((-137, 0, 356), (57, 42, 47), blend=30)
    # The breast, full and round in front of the wishbone.
    f.ellipsoid((318, 0, 414), (46, 58, 54), blend=46, pitch=30)


def neck(f):
    joints = SPINE.joints["neck"]
    above, below, half = number("flesh", "neck").T
    u = SPINE.at(joints[:, 0])
    t = np.linspace(0, 1, len(u))
    above = above + np.interp(t, [0, 0.7, 1], [high("neck_top"), high("neck_top"), high("nape")])
    below = below + np.interp(t, [0, 0.7, 1], [high("neck_front") + 5, high("neck_front") + 2, high("throat") + 1])
    half = half + np.interp(t, [0, 0.7, 1], [high("neck_side") + 4, high("neck_side") + 2, 8])
    u = np.concatenate([[u[0] - 40], u[:-1], [u[-1] - 6, u[-1] + 22]])
    above, below, half = (
        np.concatenate([[a], c[:-1], [c[-1], b]]) for a, b, c in ((44, 24, above), (80, 22, below), (70, 20, half))
    )
    size = (above + below) / 2
    f.sweep(SPINE(u, (above - below) / 2), np.column_stack([half, size, size, np.full(len(u), 2.0)]), blend=52)


def tail(f):
    x, top, low, half = rows("tail")
    above = np.interp(
        x, [-829, -300, -200, -120], [2.5, high("tail_top") + 2, high("tail_root") - 2, high("tail_root")]
    )
    below = np.interp(x, [-829, -300, -200, -120], [2.0, high("tail_under") + 2, high("tail_under") + 5, high("vent")])
    beside = np.interp(
        x, [-829, -300, -200, -120], [2.5, high("tail_top") + 2, high("tail_root") - 2, high("tail_root")]
    )
    top, low = top + above, low - below
    slices(f, x, top, (top + low) / 2, low, half + beside, 2.0, blend=46)


def leg(f):
    t, deep, wide, out = number("flesh", "thigh").T
    grow_out, grow_in = high("thigh_out"), high("thigh_in")
    half = wide / 2 + (grow_out + grow_in) / 2
    size = np.column_stack([half, deep / 2 + 11, deep / 2 + 14, np.full(len(t), 2.1)])
    size[0] *= (0.86, 0.80, 0.80, 1)
    f.sweep(*rounded(THIGH(t, 0, out + (grow_out - grow_in) / 2), size, start=52), blend=48, sideways=THIGH.out)
    # Loose feathers hang over the hollow of the knee and end as trousers on the shank.
    f.tube([PELVIS([-46, 34, -14]), THIGH(0.45, -40, 8), THIGH(0.86, -36, 5), SHANK(0.16, -30, 1)], [40, 40, 31, 24], blend=40,
           flat=[24, 30, 26, 21])  # fmt: skip
    t, front, back, half, out = number("flesh", "shank").T
    # The coat thins out to nothing above the bare ankle.
    fine = np.linspace(0, 0.97, 24)
    front, back, half, out = (np.interp(fine, t, c) for c in (front, back, half, out))
    grow = np.interp(
        fine, [0, 0.35, 0.7, 0.86, 0.97], [high("knee") + 2, high("knee") + 1, high("shank"), high("ankle") - 0.6, -1.2]
    )
    size = np.column_stack([half + grow, front + grow, grow - back, np.full(len(fine), 2.0)])
    f.sweep(SHANK(fine, 0, out), size, blend=24, sideways=SHANK.out)


def behind(places):
    """How far behind the front edge of the head's feathers places lie, in the skull's frame. Bare skin is negative.

    The edge runs from the top of the snout back along the bare brow ridge, past the corner of the eye, and down to the
    corner of the mouth. Under the jaw it reaches farther forward.
    """
    x, y, z = np.moveaxis(np.asarray(places, float), -1, 0)
    side = np.interp(z, [-26, -22, -14, -4, 6, 20, 32, 44, 54, 62], [122, 96, 54, 47, 52, 50, 44, 47, 54, 60])
    top = np.interp(np.abs(y), [0, 8, 15, 22, 27], [93, 88, 74, 60, 54])
    up = step(z, 50, 58)
    return up * top + (1 - up) * side - x


def cover(places):
    """How high the short feathers stand on the head, by place in the skull's frame. A little below zero on bare skin."""
    x, z = places[..., 0], places[..., 2]
    top = np.interp(x, [-20, 0, 40, 70], [6.0, high("crown") + 1.5, high("crown"), high("brow")])
    side = np.interp(x, [-20, 0, 40], [5.0, high("cheek") + 1, high("cheek")])
    under = np.interp(x, [-20, 10, 60], [high("throat"), high("throat"), high("chin")])
    up, down = step(z, 34, 56), 1 - step(z, -20, 0)
    thick = up * top + down * under + (1 - up - down) * side
    # It thins out toward the edge of the feathers and around the eye.
    eye = np.linalg.norm((places - head.EYE * np.where(places[..., 1:2] < 0, (1, -1, 1), 1)) * (1, 0.8, 1), axis=-1)
    edge = behind(places)
    return thick * step(edge, 0, 34) * step(eye, 17, 33) + 0.1 - 1.0 * (1 - step(edge, -9, -4))


def arm():
    """The forearm and hand with the small feathers that hide their skin. The wing's own feathers lie on top of these."""
    f = Field(grain=1.2)
    t, deep, wide = number("flesh", "forearm").T
    grow = np.interp(t, [0, 0.6, 1], [5, 4, 3])
    f.tube([FOREARM(a) for a in t], deep / 2 + grow, blend=14, flat=wide / 2 + grow, flat_axis=FOREARM.out)
    t, back = number("hand", "wing_fold").T
    f.tube(
        [FOREARM(a, -0.62 * b, 1.0) for a, b in zip(t, back)],
        0.42 * back + 4,
        blend=10,
        flat=[7.0] * len(t),
        flat_axis=FOREARM.out,
    )
    # Toward the free ends of the fingers it draws in on the side of the palm, so that the skin comes out of the feathers.
    path = [HAND([-4, 0, 0]), HAND([20, -1, 0]), HAND([56, -4, 0.5]), HAND([92, -4, 3.8]), HAND([112, -3, 6.5])]
    f.tube(path, [15.5, 18.5, 17, 13.5, 9.5], blend=10, flat=[11, 11, 10, 8.4, 6.0], flat_axis=HAND.palm)
    return f


def _anchors():
    """Where each kind of feather grows, and which way it points there. Left side; the right mirrors it."""
    out = []

    def add(name, place, heading):
        out.append((name, np.asarray(place, float), np.asarray(heading, float) / np.linalg.norm(heading)))

    back = -HEAD.axes[0]
    up = HEAD.axes[2]
    for name, place, heading in (
        ("brow", (78, 0, 60), back), ("brow", (64, 24, 58), back), ("crown", (34, 0, 70), back), ("crown", (12, 24, 64), back - 0.1 * up),
        ("cheek", (24, 38, 24), back - 0.36 * up), ("cheek", (40, 33, 0), back - 0.3 * up), ("ear", (4, 40, 26), back - 0.2 * up),
        ("nape", (-14, 0, 60), back - 0.45 * up), ("nape", (-14, 28, 44), back - 0.45 * up), ("chin", (110, 0, -25), back),
        ("chin", (64, 14, -25), back), ("throat", (10, 0, -24), back - 0.5 * up), ("throat", (4, 28, -14), back - 0.4 * up),
    ):  # fmt: skip
        add(name, HEAD(place), heading)
    for share in (0.12, 0.34, 0.56, 0.78):
        u = SPINE.neck_base + share * (SPINE.head - SPINE.neck_base)
        a = np.deg2rad(SPINE.angle(u) + 180)
        down, half = np.array([np.cos(a), 0, np.sin(a)]), np.interp(share, [0, 1], [60, 36])
        add("neck_top", SPINE(u, half), down)
        add("neck_side", SPINE(u, 0, half), down + (0, 0, -0.17))
        add("neck_front", SPINE(u, -half), down + (0, 0, -0.10))
    side = 0.26  # How far below straight back the feathers of the flanks point.
    for name, place, heading in (
        ("upper_back", (285, 0, 548), (-1, 0, -0.05)), ("upper_back", (215, 0, 540), (-1, 0, -0.08)), ("lower_back", (130, 0, 530), (-1, 0, -0.10)),
        ("lower_back", (70, 0, 522), (-1, 0, -0.06)), ("hip", (0, 0, 516), (-1, 0, -0.03)), ("hip", (-20, 50, 490), (-1, 0, -side)),
        ("hip", (40, 62, 480), (-1, 0, -side)), ("tail_root", (-90, 0, 508), (-1, 0, -0.03)), ("tail_root", (-140, 40, 460), (-1, 0, -0.05)),
        ("shoulder", (292, 74, 470), (-1, 0, -0.42)), ("shoulder", (232, 86, 470), (-1, 0, -0.44)), ("shoulder", (170, 88, 450), (-1, 0, -0.42)),
        ("breast", (352, 0, 455), (-0.45, 0, -0.9)), ("breast", (352, 20, 405), (-0.72, 0.1, -0.68)), ("breast", (315, 40, 362), (-1, 0.1, -0.32)),
        ("flank", (250, 84, 400), (-1, 0, -0.50)), ("flank", (190, 90, 385), (-1, 0, -0.55)), ("flank", (110, 84, 380), (-1, 0, -0.55)),
        ("belly", (250, 0, 334), (-1, 0, -0.06)), ("belly", (150, 0, 308), (-1, 0, 0)), ("belly", (40, 0, 302), (-1, 0, 0)),
        ("vent", (-60, 0, 304), (-1, 0, 0.02)), ("vent", (-150, 0, 312), (-1, 0, 0.25)), ("vent", (-205, 0, 390), (-0.75, 0, 0.65)),
        ("vent", (-120, 34, 380), (-1, 0, 0.05)),
    ):  # fmt: skip
        add(name, place, heading)
    for x in (-230, -330, -450, -600, -760):
        z = SPINE(SPINE.at(x))[2]
        add("tail_top" if x < -280 else "tail_root", (x, 0, z + 24), (-1, 0, 0))
        add("tail_top" if x < -280 else "tail_root", (x, 22, z + 4), (-1, 0.05, 0))
        add("tail_under", (x, 0, z - 24), (-1, 0, 0))
    down = -FORWARD_DOWN
    for t in (0.05, 0.4, 0.75):
        add("thigh_out", THIGH(t, 0, 62 - 22 * t), down)
        add("thigh_out", THIGH(t, 52 - 18 * t, 20), down)
        add("thigh_in", THIGH(t, -48, 0), down + (-0.15, 0, 0))
        add("thigh_in", THIGH(t, 0, -30), down)
    for name, t, reach in (
        ("knee", 0.02, 32),
        ("knee", 0.24, 28),
        ("shank", 0.46, 24),
        ("shank_low", 0.70, 18),
        ("ankle", 0.92, 17),
    ):
        for front, outward in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            add(
                name, SHANK(t, front * reach, outward * reach), SHANK.axis + (0.10 * (front < 0) * np.array([-1, 0, 0]))
            )
    for t in (0.35, 0.8):
        add("upper_arm", UPPER_ARM(t, 0, 24), UPPER_ARM.axis + (0, 0, -0.25))
        add("upper_arm", UPPER_ARM(t, 24, 6), UPPER_ARM.axis + (0, 0, -0.25))
    return out


#: Feathers of the thigh point down along it and a little back.
FORWARD_DOWN = np.array([0.42, 0.0, 0.91])
ANCHORS = _anchors()


def growth(points):
    """How feathers grow at places on the skin, and which way they point there.

    The columns are length, how much of it shows, width, height of the plumage, and looseness.
    """
    p = np.asarray(points, float) * (1, 1, 1)
    side = np.where(p[:, 1] < 0, -1.0, 1.0)
    p[:, 1] = np.abs(p[:, 1])
    places = np.array([a[1] for a in ANCHORS])
    size = np.array([[*SIZES[a[0]], LOOSE[a[0]]] for a in ANCHORS])
    heading = np.array([a[2] for a in ANCHORS])
    out, way = np.empty((len(p), 5)), np.empty((len(p), 3))
    for start in range(0, len(p), 20000):
        q = p[start : start + 20000]
        w = 1 / (((q[:, None] - places) ** 2).sum(-1) + 9.0**2) ** 2.2
        w /= w.sum(1, keepdims=True)
        out[start : start + len(q)], way[start : start + len(q)] = w @ size, w @ heading
    way[:, 1] *= side
    # Beside bare skin the coat begins with very short, narrow feathers that lie flat. They grow over 30 to 40 mm.
    # At the ankle it ends in a looser cuff.
    reach, least = margin(p), np.where(p[:, 0] > 430, 3.2, 8.0)
    out[:, 0] = np.minimum(out[:, 0], least + 0.40 * reach)
    # In the groin the feathers of the belly and of the thigh part. Small ones hide the place.
    out[:, 0] = np.minimum(out[:, 0], 9.0 + 0.55 * np.linalg.norm(p - GROIN, axis=1))
    out[:, 2] = np.minimum(out[:, 2], np.maximum(1.3 + 0.075 * reach, 0.26 * out[:, 0]))
    out[:, 1] = np.minimum(out[:, 1], 0.40 * out[:, 0])
    return out, way


def margin(p):
    """How far into the coat places lie from the bare face, the ring around the eye or the bare foot, in millimetres. Left side."""
    look, across, up = head.lids()
    q = p - HEAD(head.EYE)
    ring = np.where((q @ look) > 0, np.hypot((q @ across) / 1.12, q @ up) - RING, 99)
    face = np.where(p[:, 0] > 430, np.minimum(behind(HEAD.local(p)), ring), 99)
    shank = np.where((p[:, 2] < 260) & (np.abs(p[:, 0] - 40) < 110), (0.93 - SHANK.share(p)) * SHANK.length, 99)
    return np.clip(np.minimum(face, shank), 0, None)


#: Where the stream of feathers along the belly and the one down the inside of the thigh part.
GROIN = np.array([27.0, 43.0, 293.0])

#: The ring of bare, wrinkled skin around the eye ends this far from the middle of the eye.
RING = 16.0


def bare(points):
    """From 0 to 1, how bare the skin is: the snout, the rings around the eyes, the lips, and the feet."""
    p = np.asarray(points, float) * (1, 1, 1)
    ragged = noise(p, 9, 2, 5)
    p[:, 1] = np.abs(p[:, 1])
    on_head = p[:, 0] > 440
    face = (1 - step(behind(HEAD.local(p)) + 4 * ragged, -4, 6)) * on_head
    look, across, up = head.lids()
    q = p - HEAD(head.EYE)
    ring = np.hypot((q @ across) / 1.12, q @ up)
    eye = (1 - step(ring, RING - 1.5, RING + 1.5)) * ((q @ look) > 0) * on_head
    t = SHANK.share(p) + 0.09 * ragged
    foot = step(t, 0.83, 0.99) * (p[:, 2] < 200) * (p[:, 0] > -60)
    return np.clip(np.maximum(np.maximum(face, eye), foot), 0, 1)
