"""The pair of small fins on the sides of the mantle's end: thin flaps with a stiff, muscular root.

No fossil of Keuppia shows them. Their outline follows its relative Palaeoctopus. So they are a part of their own
that can be left out, and the skin is whole beneath them. Each is laid out in rings from its foot to its tip. The foot
spreads on the finished skin like a skirt, so that no edge is seen.
"""

from functools import cache

import numpy as np
from scipy.interpolate import PchipInterpolator, UnivariateSpline

import adult
from sculptkit import cups
from sculptkit.surface import step

#: Vertices along each face of a ring and round its two edges, and rows between the foot and the round tip, and on that.
FACE, BEND, ROWS, ROUND = 21, 13, 15, 9
#: Vertices in a whole ring.
AROUND = 2 * (FACE + BEND)
#: The foot: how high it reaches on the fin, and how far it spreads on the skin beside the faces and at both ends, in
#: mm.
HIGH, BESIDE, ENDS = 3.0, 3.8, 5.0
#: It rises from the skin like a quarter of an ellipse, in rows at these angles.
BOWS = np.deg2rad([19, 28, 38, 49, 60, 73, 90])
#: Its lowest row leads out over the skin and dives into it, and three rows lie beneath, as a flush foot would flicker
#: through the skin: how far out from that row and how high, in mm. The two skins cross at 15 degrees or so, but the
#: long faces on both sides of the crossing keep the shading there nearly level.
SKIRT = np.array([(0.8, -1.0), (3.4, -0.5), (3.0, -0.12), (1.4, -0.03), (1.0, 0.08)])
#: Soft edges are nowhere straight: a little hollow near the root and full toward the tip. Share of the length, and how
#: far the front and the rear edge lie outside the straight ones, in mm.
SOFT = np.array([(0.0, 0.0, 0.0), (0.3, -0.6, -0.55), (0.55, 0.0, 0.1), (0.78, 0.3, 0.35), (1.0, 0.0, 0.1)])
#: The rim is so thick near the root, in mm, and as thin as in the evidence from this share of the length on.
STOUT, THIN = 0.95, 0.6
#: How each fin is held: how far its tip is raised and swept back, in mm, and the wave along its rear edge.
HELD = {1: (0.6, -0.3, 0.55, 0.6), -1: (-0.4, 0.5, 0.65, 2.4)}
#: The fins stand on the body, so they move out with it when the mantle is made wider: y and z in mm.
SHIFT = (adult.wider(-112.0) - 1) * np.array([18.0, 7.5])


@cache
def _outline():
    """The outline from above: a function that gives x of the front and of the rear edge at any y, and where along y the
    circle of the round tip has its middle and its end."""
    outline, wide = adult.value("fin", "outline") + (0, SHIFT[0]), adult.value("fin", "tip")
    tip, lines = outline[:, 1].argmax(), []
    first, last = outline[0, 1], outline[tip, 1]
    for way, part, soft in ((1, outline[tip + 1 :][::-1], SOFT[:, 1]), (-1, outline[:tip], SOFT[:, 2])):
        # Its last points already turn round the tip.
        part = part[part[:, 1] < last - 2.2]
        line = UnivariateSpline(part[:, 1], part[:, 0], k=2, s=0.02 * len(part))
        lines.append((line, line.derivative(), part[[0, -1], 1], way * soft))

    def straight(y):
        out = []
        for line, slope, ends, soft in lines:
            at = np.clip(y, *ends)
            share = np.clip((y - first) / (last - first), 0, 1)
            out.append(line(at) + slope(at) * (y - at) + PchipInterpolator(SOFT[:, 0], soft)(share))
        return np.array(out)

    # The circle touches both edges, each at a place of its own.
    y = np.linspace(first, last + 6, 1500)
    front, rear = straight(y)
    slopes = np.gradient(front, y), np.gradient(rear, y)
    aslant = [np.sqrt(1 + slope**2) for slope in slopes]
    k = np.flatnonzero(front - rear > wide * (aslant[0] + aslant[1]))[-1]
    middle, x = y[k], front[k] - wide * aslant[0][k]
    touch = [middle - way * wide * slope[k] / long[k] for way, slope, long in zip((1, -1), slopes, aslant)]

    def edges(y):
        circle = np.sqrt(np.maximum(wide**2 - (y - middle) ** 2, 0))
        return [
            np.where(y > at, x + way * circle, line) for way, at, line in zip((1, -1), touch, straight(y))
        ]  # fmt: skip

    return edges, middle, middle + wide


def _spine():
    """Share of the length, y and z of the middle, and the thickness. The length ends where the outline does."""
    share, _, _, y, z, thick = adult.value("fin", "stations").T
    y, z = y + SHIFT[0], z + SHIFT[1]
    return share, y + (_outline()[2] - y[-1]) * share, z, thick


def _rings(t, side):
    """The rings of a fin at shares t of its length, which may begin inside the body: places (shares, ring, 3), and the
    outward direction of each. Left is +y, and side mirrors at the end."""
    share, y, z, thick = _spine()
    (rear, front), edge = adult.value("fin", "root") + (0, *SHIFT), adult.value("fin", "edge")
    mid = np.interp(t, share, y) + np.minimum(t, 0) * (y[-1] - y[0])
    high = np.interp(t, share, z) + np.minimum(t, 0) * (z[-1] - z[0])
    # The foot lies aslant on the round flank. Both ends get level farther out.
    aslant = 0.5 * (front - rear)[1:] * (1 - np.clip(t, 0, 1))[:, None] ** 4
    ends = []
    for k, way in enumerate((1, -1)):
        at = np.minimum(mid + way * aslant[:, 0], y[-1])
        ends.append(np.column_stack([_outline()[0](at)[k], at, high + way * aslant[:, 1]]))
    front, rear = ends
    raised, back, wave, phase = HELD[side]
    out = np.clip(t, 0, 1)[:, None] ** 1.6
    # The rear edge waves more than the front one, up to the tip, where both meet.
    apart = 0.33 * np.clip((front - rear)[:, 0] / 6, 0, 1)
    for end, much in ((front, 0.67 - apart), (rear, 0.67 + apart)):
        end[:, 2] += out[:, 0] * (raised + much * wave * np.sin(4.5 * t + phase))
        end[:, 0] -= out[:, 0] * back

    chord = front - rear
    long = np.linalg.norm(chord, axis=1, keepdims=True)
    ahead = chord / np.maximum(long, 1e-6)
    ahead[long[:, 0] < 0.05] = (1.0, 0, 0)
    root = np.array([0.0, y[-1] - y[0], z[-1] - z[0]])
    up = np.cross(ahead, root / np.linalg.norm(root))
    up /= np.linalg.norm(up, axis=1, keepdims=True)

    # A ring: the upper face from front to rear, round the rear edge, the lower face and round the front edge.
    c = 0.5 - 0.5 * np.cos(np.pi * np.linspace(0, 1, FACE))
    bow = np.linspace(0, np.pi, BEND + 2)[1:-1]
    half = 0.5 * PchipInterpolator(share, thick)(np.clip(t, 0, 1))[:, None]
    # The rim is round at the tip too.
    left = np.maximum(1 - t, 0)[:, None] * (y[-1] - y[0])
    half = np.minimum(half, np.sqrt(np.maximum(2 * half * left - left**2, 0) + 1e-6 + 9 * (left > half)))
    # The root is flesh up to its edges. Farther out they thin to a rim.
    near = 1 - step(t, 0, THIN)[:, None]
    edge = np.minimum(edge + (0.5 * STOUT - edge) * near, np.minimum(0.5 * long, half))
    inner = np.maximum(long - 2 * edge, 0)
    flesh = edge + (half - edge) * np.sin(np.pi * c**0.85) ** (0.75 - 0.25 * near)
    pieces = []
    for way, line in ((1, c), (-1, c[::-1])):
        r = flesh if way > 0 else flesh[:, ::-1]
        pieces.append(
            front[:, None] - ahead[:, None] * (edge + inner * line)[..., None] + way * r[..., None] * up[:, None]
        )
        middle = (rear + edge * ahead) if way > 0 else (front - edge * ahead)
        turned = way * (np.cos(bow)[:, None] * up[:, None] - np.sin(bow)[:, None] * ahead[:, None])
        pieces.append(middle[:, None] + edge[..., None] * turned)
    ring = np.concatenate(pieces, 1)
    # Outward is across the ring. Evened out, so that the foot opens like a fan at both ends.
    along = np.roll(ring, -1, 1) - np.roll(ring, 1, 1)
    face = np.cross(np.cross(up, ahead)[:, None], along)
    face /= np.maximum(np.linalg.norm(face, axis=2, keepdims=True), 1e-9)
    for _ in range(3):
        face = 0.5 * face + 0.25 * (np.roll(face, 1, 1) + np.roll(face, -1, 1))
    face /= np.maximum(np.linalg.norm(face, axis=2, keepdims=True), 1e-9)
    mirror = np.array([1, side, 1])
    return ring * mirror, face * mirror


def _evened(ring):
    """The vertices of a ring, each drawn halfway to the middle of its two neighbors."""
    return 0.5 * ring + 0.25 * (np.roll(ring, 1, 0) + np.roll(ring, -1, 0))


def one(skin, side):
    """One fin on a cups.Skin: vertices, triangles, and how far out each vertex lies as a share of the length."""
    # The first half of these steps, up to a share of 0.3, holds the foot.
    fine = np.linspace(-0.4, 1, 300)
    p, face = _rings(fine, side)
    around = p.shape[1]
    high, normal = skin.gap(p[:150].reshape(-1, 3), k=12)
    high, normal = high.reshape(150, around), normal.reshape(150, around, 3)
    rise, spread = HIGH * (1 - np.cos(BOWS)), 1 - np.sin(BOWS)
    start, outward = np.empty(around), np.empty((around, 3))
    foot = np.empty((len(rise), around, 3))
    share = np.empty((len(rise), around))
    for j in range(around):
        up = np.maximum.accumulate(high[:, j] + 1e-6 * np.arange(150))
        for i, level in list(enumerate(rise))[::-1]:
            t = np.interp(level, up, fine[:150])
            at = np.array([np.interp(t, fine, p[:, j, c]) for c in range(3)])
            n = np.array([np.interp(t, fine[:150], normal[:, j, c]) for c in range(3)])
            way = np.array([np.interp(t, fine, face[:, j, c]) for c in range(3)])
            way -= (way @ n) * n
            way /= np.linalg.norm(way)
            wide = BESIDE + (ENDS - BESIDE) * way[0] ** 2
            foot[i, j], share[i, j], outward[j] = at + spread[i] * wide * way, t, way
        start[j] = np.interp(rise[-1], up, fine[:150])
    # Vertices crowd beside the edges of the fin. Farther down they spread evenly, or they would cross on their way out.
    for i in range(len(rise)):
        for _ in range(len(rise) - 1 - i):
            foot[i] = _evened(foot[i])
    for _ in range(len(rise)):
        outward = _evened(outward)
    outward /= np.linalg.norm(outward, axis=1, keepdims=True)
    foot = np.concatenate([foot[0] + SKIRT[:, :1, None] * outward, foot])
    share = np.concatenate([np.repeat(share[:1], len(SKIRT), 0), share])
    rise = np.append(SKIRT[:, 1], rise)
    for _ in range(3):
        off, n = skin.gap(foot.reshape(-1, 3), k=12)
        foot += ((np.repeat(rise, around) - off)[:, None] * n).reshape(foot.shape)
    # From the foot on the rows even out. Those on the round tip follow its circle.
    round_ = _outline()[1] + adult.value("fin", "tip") * np.sin(np.linspace(np.deg2rad(25), np.deg2rad(88), ROUND))
    last = np.interp(round_, *_spine()[1::-1])
    t = start + (last[0] - start) * (np.arange(1, ROWS)[:, None] / ROWS)
    row = np.stack(
        [np.column_stack([np.interp(t[:, j], fine, p[:, j, c]) for c in range(3)]) for j in range(around)], 1
    )
    row, t = np.concatenate([row, _rings(last, side)[0]]), np.vstack([t, np.repeat(last[:, None], around, 1)])
    v = np.concatenate([foot, row])
    share = np.concatenate([share, t])
    n = len(v)
    index = np.arange(n * around).reshape(n, around)
    a, b, c, d = index[:-1], np.roll(index[:-1], -1, 1), np.roll(index[1:], -1, 1), index[1:]
    f = np.vstack([np.stack(corners, -1).reshape(-1, 3) for corners in ((a, b, c), (a, c, d))])
    low, tip = n * around, n * around + 1
    f = np.vstack([
        f, np.column_stack([np.roll(index[0], -1), index[0], np.full(around, low)]),
        np.column_stack([index[-1], np.roll(index[-1], -1), np.full(around, tip)]),
    ])  # fmt: skip
    bottom = v[0].mean(0, keepdims=True)
    off, n = skin.gap(bottom, k=12)
    v = np.vstack([v.reshape(-1, 3), bottom + (SKIRT[0, 1] - off)[:, None] * n, v[-1].mean(0)])
    # On the left the rings go round the other way.
    return v, f if side < 0 else f[:, ::-1], np.clip(np.append(share.ravel(), [0, 1]), 0, 1)


def ground(v, f):
    """The skin on which the fins stand: the end of the mantle."""
    return cups.Skin(v, f, v[:, 0] < -90, 6, 0.02)


def both(v, f):
    """Both fins on the finished skin: vertices, triangles, 0 for the left one and 1 for the right, and how far out each
    vertex lies."""
    skin = ground(v, f)
    left, right = one(skin, 1), one(skin, -1)
    side = np.repeat([0, 1], [len(left[0]), len(right[0])])
    return (
        np.vstack([left[0], right[0]]),
        np.vstack([left[1], right[1] + len(left[0])]),
        side,
        np.append(left[2], right[2]),
    )
