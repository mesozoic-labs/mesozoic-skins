"""The soft outer shape that the coat gives the body, and which feathers grow where and which way they lie."""

import numpy as np
from scipy.ndimage import distance_transform_edt, gaussian_filter, map_coordinates
from scipy.spatial import cKDTree

import arms
import head
from adult import FOREARM, HAND, HEAD, SHANK, SPEC, SPINE, THIGH, UPPER_ARM, number, way
from sculptkit.field import Field
from sculptkit.pattern import noise
from sculptkit.surface import step

#: Feather length, how much of it shows, width, and how high the plumage stands, for each part of the body.
SIZES = {k: np.array(v["value"], float) for k, v in SPEC["coat"].items() if k != "note"}
#: How loose the feathers of each part are: 0 is a closed vane, 1 is down.
LOOSE = SPEC["barbs"]["loose"]["value"]
#: How far apart the feathers of a row stand, as a share of their width.
ROW = 0.60
#: Tufts of single threads grow on these parts, this far apart in millimeters. At the lores they stand over the small
#: feathers. At the ankle nothing else grows between them, so the coat thins out there and bare skin shows.
TUFTS = {"lores": 4.5, "ankle": 3.2}
#: The same along the front edge of the feathers on the head, where they end in bristles, and how far these reach.
BRISTLES, AHEAD = 3.4, 6.0
#: Feathers span every hollow of the body that a ball of this radius cannot enter. The long ones of the hips span more.
BALL, HIP_BALL = 40.0, 100.0
#: The lower end of the hip bones, and the line under the tail behind it. The belly's last feathers run back over the
#: corner and end loosely, and those of the vent fill the angle that it makes with the tail.
CORNER, UNDER_TAIL = number("coat_ends", "hip_corner"), number("coat_ends", "under_tail")


def mesh(axes):
    return np.stack(np.meshgrid(*axes, indexing="ij"), -1)


def both(half):
    """The whole of a grid that begins in the middle of the body."""
    return np.concatenate([half[:, :0:-1], half], 1)


def _away(inside, level, spacing):
    """Distances from every place of a grid outside to the surface where the field inside has this level.

    The nearest cell inside is found first. Its own height and slope then give the place on the surface next to it.
    """
    field = inside - level
    at = distance_transform_edt(field > 0, return_distances=False, return_indices=True)
    slope = np.stack(np.gradient(field, spacing))
    slope[1, :, 0] = 0  # The body is symmetrical about the first layer.
    slope /= np.maximum(np.linalg.norm(slope, axis=0), 1e-6)
    place = np.indices(field.shape, dtype=np.float32) * spacing
    touch = place - field * slope
    return np.linalg.norm(place - touch[:, at[0], at[1], at[2]], axis=0)


def bridged(skin, spacing, ball):
    """Distances to the body with its hollows spanned: a ball is rolled over it, and what it cannot touch is filled.

    skin holds distances to the skin on the left half of the body, beginning in its middle, and so does the result. The
    middle of the ball stays on a surface that is as far from the filled body as the ball is big.
    """
    pad = int(np.ceil((ball + 8) / spacing))
    skin = np.pad(skin, ((pad, pad), (0, pad), (pad, pad)), constant_values=ball).astype(np.float32)
    out = np.where(skin > 0, _away(skin, 0.0, spacing), skin)
    filled = np.where(out < ball, ball - _away(-out, -ball, spacing), out)
    return filled[pad:-pad, :-pad, pad:-pad]


def body(skin, spacing=4.0, fine=1.5):
    """The surface that the feathers of the body lie on, without the forearms and hands.

    It lies over the skin as high as the coat stands at each place, less what the raised tips of its feathers add.
    skin is animal.form(whole=False).
    """
    axes = [np.arange(a, b + spacing, spacing) for a, b in zip((-852.0, 0.0, 60.0), (568.0, 128.0, 780.0))]
    q = mesh(axes)
    x, z = q[..., 0], q[..., 2]
    near = np.clip(skin(q.reshape(-1, 3)).reshape(q.shape[:3]), -60, 60)
    # Below the knee and behind the root of the tail the small feathers follow the skin.
    most = step(x, -420, -250) * step(z, 235, 330)
    filled = bridged(near, spacing, BALL)
    hips = (slice(*np.searchsorted(axes[0], (-440, 160))), slice(None), slice(*np.searchsorted(axes[2], (330, 560))))
    wide = step(x, -400, -260) * (1 - step(x, 40, 120)) * step(z, 385, 440)
    filled[hips] += wide[hips] * (bridged(near[hips], spacing, HIP_BALL) - filled[hips])
    raw = most * filled + (1 - most) * near
    thick = stands(q[::2, ::2, ::2].reshape(-1, 3)).reshape(raw[::2, ::2, ::2].shape)
    thick = map_coordinates(thick, 0.5 * np.indices(raw.shape), order=1, mode="nearest")
    loose, soft, slight = (gaussian_filter(both(raw - thick), a / spacing) for a in (15, 7, 3))
    most, corner = both(most), both(np.exp(-0.5 * ((x - CORNER[0]) ** 2 + (z - CORNER[1]) ** 2) / 34**2))
    whole = most * (soft + corner * (loose - soft)) + (1 - most) * slight
    # The face has its own finer grid, which goes over into the coarse one behind the ears.
    ahead = HEAD.local(q)[..., 0]
    close = [np.arange(a, b + fine, fine) for a, b in zip((458.0, 0.0, 594.0), (646.0, 54.0, 744.0))]
    q = mesh(close)
    at = [(q[..., i] - axes[i][0]) / spacing for i in range(3)]
    thick, back = (map_coordinates(a, at, order=1, mode="nearest") for a in (thick, whole[:, whole.shape[1] // 2 :]))
    face = both(skin(q.reshape(-1, 3)).reshape(q.shape[:3]))
    face = np.minimum(gaussian_filter(face, 1.4 / fine), face) - both(covered(q, thick))
    u = both(HEAD.local(q)[..., 0])
    face += (1 - step(u, 10, 34)) * (both(back) - face)
    whole += 4 * step(both(ahead), -6, 8) * (both(z) > 560)
    f = Field(grain=1.6)
    f.volume(whole, (axes[0][0], -axes[1][-1], axes[2][0]), spacing, blend=20)
    f.volume(np.maximum(face, -8 - u), (close[0][0], -close[1][-1], close[2][0]), fine, blend=0.2)
    along = np.gradient(UNDER_TAIL, axis=0)
    inward = np.column_stack([along[:, 1], -along[:, 0]]) / np.linalg.norm(along, axis=1)[:, None]
    size = np.array([24, 24, 24, 22, 18, 13])
    f.tube(np.insert(UNDER_TAIL + (size + 6)[:, None] * inward, 1, 0, axis=1), size, blend=16)
    # A fine point behind the last bone of the tail, so that the last small feathers do not fold around its end.
    end, back = SPINE.tail_tip, -way(SPINE.angle(SPINE.tail_tip))
    f.tube([SPINE(end + 30), SPINE(end + 4), SPINE(end) + 24 * back], [4.6, 3.6, 0.7], blend=3)
    return f


def stands(points):
    """How high over the skin the surface for the feathers lies. Their raised tips make up the rest of the coat."""
    size, _ = growth(points)
    full = np.maximum(size[:, 3] - np.maximum(0.9, 0.03 * size[:, 0]), 0.1)
    low = above(points * np.where(points[:, 1:2] < 0, (1, -1, 1), 1))
    return full * step(low, -2, 24) - 1.0 * (1 - step(low, -8, -2)) - 4.0 * (1 - step(low, -34, -14))


#: Farther from bare skin than any feather is long.
FAR = 1e4
#: The front edge of the feathers on the head in the skull's frame, how wide the bare ring around the lids is, and the
#: height at which the coat of the legs ends.
EDGE, RING, ANKLE = (number("coat_ends", name) for name in ("face", "eye", "ankle"))
#: Places where only small feathers can lie, with the length of the smallest: the groin, where the stream of feathers
#: along the belly and the one down the inside of the thigh part, and the sharp corner of the brow.
SMALL = (((27.0, 43.0, 293.0), 9.0), (HEAD([82, 26.5, 58]), 2.6))
#: The edge of the lids, and the same along the line of sight: the turn around the middle of the eye, and how far out.
LIDS = cKDTree(head.lid(around=240)[0])
_flat = (LIDS.data - HEAD(head.EYE)) @ np.array(head.lids()[1:]).T
ROUND = np.arctan2(_flat[:, 1], _flat[:, 0]), np.hypot(*_flat.T)


def _edge(low=(-90.0, -70.0), high=(250.0, 130.0)):
    """A table of how far behind EDGE places lie, one millimeter apart. In front of it the numbers are negative."""
    p = mesh([np.arange(a, b + 1) for a, b in zip(low, high)])
    a, b = EDGE[:-1], EDGE[1:]
    t = np.clip(((p[:, :, None] - a) * (b - a)).sum(-1) / ((b - a) ** 2).sum(-1), 0, 1)
    d = np.linalg.norm(p[:, :, None] - a - t[..., None] * (b - a), axis=-1).min(-1)
    return np.where(p[..., 0] < np.interp(p[..., 1], *EDGE[::-1, ::-1].T), d, -d), np.array(low)


_TABLE = _edge()


def behind(places):
    """How far behind the front edge of the head's feathers places lie, in the skull's frame. Bare skin is negative."""
    p = np.asarray(places, float)
    table, low = _TABLE
    return map_coordinates(table, [p[..., 0] - low[0], p[..., 2] - low[1]], order=1, mode="nearest")


def beside(p):
    """How far outside the bare ring around the eye places lie. Left side."""
    look, across, up = head.lids()
    q = p - HEAD(head.EYE)
    a, b = q @ across, q @ up
    turn = np.arctan2(b, a)
    far = LIDS.query(p.reshape(-1, 3), workers=2)[0].reshape(a.shape)
    inside = np.hypot(a, b) < np.interp(turn, *ROUND, period=2 * np.pi)
    # Toward the snout the skin falls away from the line of sight, so there it takes more of it to look as wide.
    ring = RING + 0.7 * np.cos((turn - np.pi) / 2) ** 12
    return np.where(q @ look > 0, np.where(inside, -far, far) - ring, FAR)


def above(p):
    """How far above the end of the coat at the ankle places lie. It reaches lower in front. Left side."""
    # The last tips hang 11 mm below their roots.
    end = ANKLE + 11 - 3 * np.clip((p - SHANK.a) @ SHANK.front / 12, -1, 1)
    leg = (p[..., 2] < 260) & (np.abs(p[..., 0] - 60) < 140)
    return np.where(leg, 1.1 * (p[..., 2] - end), FAR)


def lips(p):
    """Whether places lie on the lips or at the corner of the mouth, where not even bristles grow. Left side."""
    q = HEAD.local(p)
    return (q[..., 0] > 46) & (np.abs(q[..., 2] - head.side(np.clip(q[..., 0], 60, 206), 7)) < 5)


def margin(p):
    """How far into the coat places lie from the bare face, the ring around the eye or the bare foot. Left side."""
    face = np.where(p[..., 0] > 430, np.minimum(behind(HEAD.local(p)), beside(p)), FAR)
    return np.clip(np.minimum(face, above(p)), 0, None)


def covered(p, thick):
    """How high the feathers' surface lies over the skin of the head, by place on the left side.

    It rises evenly from the edges of the bare skin, and where the skin is bare it lies a little below it.
    """
    ring = beside(p)
    reach = np.minimum(behind(HEAD.local(p)), ring)
    # The lids stand out a little from the skin around them.
    return thick * step(reach, 0, 24) + 0.12 + 0.35 * (1 - step(ring, 2, 9)) - 1.0 * (1 - step(reach, -14, -AHEAD - 1))


def beyond(p):
    """How far beyond the wrist places lie along the hand. On the forearm it is negative."""
    return HAND.local(p)[..., 0] - np.maximum((HAND.origin - p) @ FOREARM.axis, 0)


def sleeved(points, normal):
    """From 0 to 1, where small feathers hide the skin of the forearm and hand. Left side.

    They end at the wrist on the side of the palm and run on over the back of the hand to the last joint of the second
    finger. The palm, the undersides of the fingers and the first finger are bare.
    """
    along, front, _ = np.moveaxis(HAND.local(points), -1, 0)
    around = 1 - step(beyond(points), -9, 5)
    over = step(-(normal @ HAND.palm), -0.30, 0.20) * (1 - step(along, 127, 141))
    first = step(along, 8, 18) * step(front - 5 - 0.18 * (along - 25), 0, 5)
    return np.maximum(around, over * (1 - first))


def arm(spacing=2.0):
    """The surface for the small feathers of the forearm and hand. Left side. The wing's own feathers lie on these.

    Where the hand is bare it lies just below the skin, so that feathers which reach out over it show whole.
    """
    flesh = Field(grain=1.0)
    arms.forearm(flesh), arms.hand(flesh)
    low, high = np.array([62.0, 44.0, 140.0]), np.array([330.0, 136.0, 446.0])
    q = mesh([np.arange(a, b + spacing, spacing) for a, b in zip(low, high)])
    skin = flesh(q.reshape(-1, 3)).reshape(q.shape[:3])
    normal = np.stack(np.gradient(skin, spacing), -1)
    normal /= np.maximum(np.linalg.norm(normal, axis=-1, keepdims=True), 1e-6)
    thick = np.interp(beyond(q), [-40, 25], [3.6, 1.2])
    share = sleeved(q, normal)
    f = Field(grain=1.2)
    f.volume(gaussian_filter(skin - share * thick + 0.15 * (1 - share), 2.4 / spacing), low, spacing, blend=1, side=1)
    return f


def _anchors():
    """Where each kind of feather grows, and which way it points there. Left side; the right mirrors it."""
    out = []

    def add(name, place, heading):
        out.append((name, np.asarray(place, float), np.asarray(heading, float) / np.linalg.norm(heading)))

    back = -HEAD.axes[0]
    up = HEAD.axes[2]
    for name, place, heading in (
        ("brow", (110, 0, 51), back), ("brow", (97, 0, 55), back), ("brow", (96, 15, 50), back - 0.06 * up),
        ("brow", (78, 0, 61), back), ("brow", (83, 22, 54), back), ("brow", (64, 25, 58), back),
        ("brow", (47, 29, 59), back - 0.15 * up), ("lores", (109, 14, 31), back + 0.10 * up),
        ("lores", (96, 18, 36), back + 0.12 * up), ("lores", (83, 22, 33), back + 0.22 * up),
        ("lores", (97, 18, 17), back + 0.05 * up), ("lores", (78, 26, 16), back - 0.05 * up),
        ("crown", (34, 0, 70), back), ("crown", (12, 24, 64), back - 0.1 * up),
        ("crown", (30, 27, 60), back - 0.2 * up), ("cheek", (55, 31, 9), back - 0.25 * up),
        ("cheek", (28, 36, 42), back - 0.34 * up), ("cheek", (24, 38, 24), back - 0.36 * up),
        ("cheek", (40, 33, 0), back - 0.3 * up), ("ear", head.EAR, back - 0.25 * up),
        ("nape", (-14, 0, 60), back - 0.45 * up), ("nape", (-14, 28, 46), back - 0.45 * up),
        ("chin", (145, 0, -22), back), ("chin", (110, 0, -24), back), ("chin", (64, 14, -25), back),
        ("chin", (30, 18, -22), back - 0.15 * up), ("throat", (6, 0, -26), back - 0.5 * up),
        ("throat", (-10, 0, -44), back - 0.8 * up), ("throat", (-26, 0, -64), back - 1.2 * up),
        ("throat", (0, 28, -14), back - 0.4 * up),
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
        ("upper_back", (285, 0, 548), (-1, 0, -0.05)), ("upper_back", (215, 0, 540), (-1, 0, -0.08)),
        ("lower_back", (130, 0, 530), (-1, 0, -0.10)), ("lower_back", (70, 0, 522), (-1, 0, -0.06)),
        ("hip", (0, 0, 516), (-1, 0, -0.03)), ("hip", (-20, 50, 490), (-1, 0, -side)),
        ("hip", (40, 62, 480), (-1, 0, -side)), ("tail_root", (-125, 0, 508), (-1, 0, -0.03)),
        ("tail_root", (-140, 40, 460), (-1, 0, -0.05)), ("shoulder", (292, 74, 470), (-1, 0, -0.42)),
        ("shoulder", (232, 86, 470), (-1, 0, -0.44)), ("shoulder", (170, 88, 450), (-1, 0, -0.42)),
        ("shoulder", (255, 88, 430), (-1, 0, -0.44)), ("shoulder", (200, 92, 426), (-1, 0, -0.44)),
        ("shoulder", (145, 92, 420), (-1, 0, -0.44)),
        ("breast", (352, 0, 455), (-0.45, 0, -0.9)), ("breast", (352, 20, 405), (-0.72, 0.1, -0.68)),
        ("breast", (315, 40, 362), (-1, 0.1, -0.32)), ("flank", (250, 84, 400), (-1, 0, -0.50)),
        ("flank", (190, 90, 385), (-1, 0, -0.55)), ("flank", (110, 84, 380), (-1, 0, -0.55)),
        ("belly", (250, 0, 334), (-1, 0, -0.06)), ("belly", (150, 0, 308), (-1, 0, 0)),
        ("belly", (40, 0, 302), (-1, 0, 0)), ("vent", (-60, 0, 304), (-1, 0, 0.02)),
        ("vent", (-150, 0, 312), (-1, 0, 0.25)), ("vent", (-205, 0, 390), (-0.75, 0, 0.65)),
        ("vent", (-120, 34, 380), (-1, 0, 0.05)), ("vent", (-164, 36, 392), (-1, 0, 0.28)),
        ("vent", (-194, 30, 402), (-0.8, 0, 0.5)),
    ):  # fmt: skip
        add(name, place, heading)
    for x in (-232, -330, -450, -600, -760):
        z = SPINE(SPINE.at(x))[2]
        add("tail_top", (x, 0, z + 24), (-1, 0, 0))
        add("tail_top", (x, 22, z + 4), (-1, 0.05, 0))
        add("tail_under", (x, 0, z - 24), (-1, 0, 0))
    down = -FORWARD_DOWN
    for t in (0.05, 0.4, 0.75):
        add("thigh_out", THIGH(t, 0, 62 - 22 * t), down)
        add("thigh_out", THIGH(t, 52 - 18 * t, 20), down)
        add("thigh_in", THIGH(t, -48, 0), down + (-0.15, 0, 0))
        add("thigh_in", THIGH(t, 0, -30), down)
    for name, t, reach in (
        ("knee", 0.02, 32), ("knee", 0.24, 28), ("shank", 0.46, 24), ("shank_low", 0.70, 18), ("ankle", 0.92, 17),
    ):  # fmt: skip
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


def _shares(p):
    """How much each anchor counts at places of the left side."""
    places = np.array([a[1] for a in ANCHORS])
    w = 1 / (((p[:, None] - places) ** 2).sum(-1) + 9.0**2) ** 2.2
    return w / w.sum(1, keepdims=True)


def part(points):
    """The name of the part of the coat that places belong to."""
    p = np.asarray(points, float) * np.where(np.asarray(points)[:, 1:2] < 0, (1, -1, 1), 1)
    kinds, names = np.array(list(SIZES)), np.array([a[0] for a in ANCHORS])
    belongs, pieces = (names[:, None] == kinds).astype(float), np.array_split(p, len(p) // 20000 + 1)
    return np.concatenate([kinds[np.argmax(_shares(q) @ belongs, axis=1)] for q in pieces])


def raised(length):
    """How high the tip of a feather stands over the surface that the coat is laid on."""
    return np.clip(0.035 * length, 0.6, 2.4)


def growth(points):
    """How feathers grow at places on the skin, and which way they point there.

    The columns are length, how much of it shows, width, height of the plumage, looseness, how many tufts of threads
    stand on a square millimeter, and from 0 to 1 how much they take the place of the other feathers.
    """
    p = np.asarray(points, float) * (1, 1, 1)
    side = np.where(p[:, 1] < 0, -1.0, 1.0)
    p[:, 1] = np.abs(p[:, 1])
    size = np.array([[*SIZES[a[0]], LOOSE[a[0]], TUFTS.get(a[0], np.inf) ** -2, a[0] == "ankle"] for a in ANCHORS])
    heading = np.array([a[2] for a in ANCHORS])
    out, way = np.empty((len(p), 7)), np.empty((len(p), 3))
    for start in range(0, len(p), 20000):
        q = p[start : start + 20000]
        w = _shares(q)
        out[start : start + len(q)], way[start : start + len(q)] = w @ size, w @ heading
    way[:, 1] *= side
    # Beside bare skin the coat begins with very short, narrow feathers that lie flat. They grow over 30 to 40 mm.
    # At the ankle it ends in a looser cuff.
    reach, least = np.minimum(margin(p), 400), np.where(p[:, 0] > 430, 3.2, 8.0)
    out[:, 0] = np.minimum(out[:, 0], least + 0.36 * reach + 0.004 * reach**2)
    for place, short in SMALL:
        away = np.linalg.norm(p - place, axis=1)
        out[:, 0] = np.minimum(out[:, 0], short + 0.55 * away + 0.004 * away**2)
    out[:, 2] = np.minimum(out[:, 2], np.maximum(1.3 + 0.06 * reach + 0.0005 * reach**2, 0.26 * out[:, 0]))
    out[:, 2] = np.clip(out[:, 2], 1.3, 0.42 * out[:, 0])  # Only the threads of the tufts are thinner.
    out[:, 1] = np.minimum(out[:, 1], 0.40 * out[:, 0])
    face = np.where(p[:, 0] > 480, np.abs(behind(HEAD.local(p))), FAR)
    out[:, 5] = np.maximum(out[:, 5], (1 - step(face, 5, 11)) * BRISTLES**-2)
    # At the ankle the closed coat reaches down unequally far around the leg, and below it only tufts grow.
    uneven = noise(points * (1, 1, 0.2), 15, 1, 101)
    ragged = np.maximum(out[:, 6] - 0.2 + 0.7 * uneven, 1 - step(reach - 26 * uneven, 8, 34))
    out[:, 6] = np.where(out[:, 6] > 0.02, np.clip(ragged, 0, 1), 0)
    return out, way


def bare(points, ahead=0.0):
    """From 0 to 1, how bare the skin is: the snout, the rings around the eyes, the lips, and the feet.

    ahead moves the front edge on the head forward by some millimeters, and the end at the ankle further down.
    """
    p = np.asarray(points, float) * (1, 1, 1)
    ragged = noise(p, 9, 2, 5)
    p[:, 1] = np.abs(p[:, 1])
    on_head = p[:, 0] > 440
    face = (1 - step(behind(HEAD.local(p)) + ahead + 4 * ragged, -3, 10 + ahead)) * on_head
    eye = (1 - step(beside(p) + 1.0 * ragged, -1.5, 2.5)) * on_head
    foot = 1 - step(above(p) + 1.7 * ahead + 14 * ragged, -9, 34)
    return np.clip(np.maximum(np.maximum(face, eye), foot), 0, 1)
