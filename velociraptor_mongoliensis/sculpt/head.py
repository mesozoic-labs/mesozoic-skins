"""The head: skin over the measured skull, drawn as sections across it from the snout to the neck.

Coordinates are the skull's own: x forward along the tooth row from the jaw joint, y left, z up.
"""

import numpy as np
from scipy.interpolate import CubicSpline, PchipInterpolator
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree

from adult import HEAD, number
from sculptkit.surface import step

#: Sections of the living head. For each x: the top; the edge of the snout's flat top (out, how far below the top);
#: the side at mid height (out, height); the upper lip; the mouth line's height and how far in it lies; the lower lip;
#: the lower corner of the jaw (out, height); the bottom. The lower jaw ends 3 mm behind the upper one.
SECTIONS = np.array([
    # x    top   edge       side        lip   mouth       lower  corner       bottom
    [-24,  47.0,  7.0, 2.6, 16.0, 26.0, 16.5,  8.0, 15.0, 13.0, 10.0,  -1.0,  -5.0],
    [-19,  55.0, 10.0, 2.8, 24.5, 32.0, 25.0,  3.0, 24.0, 21.5, 17.0,  -7.0, -12.0],
    [-11,  62.5, 13.0, 4.6, 32.0, 36.0, 32.5, -2.0, 32.0, 29.5, 22.5, -11.0, -17.0],
    [  2,  68.0, 16.5, 5.4, 39.0, 39.0, 38.2, -4.5, 36.8, 33.6, 25.0, -13.5, -18.8],
    [ 18,  70.6, 19.0, 5.8, 40.6, 39.0, 39.0, -4.2, 37.4, 33.8, 24.8, -15.6, -20.4],
    [ 34,  70.6, 20.6, 5.6, 36.8, 38.5, 36.6, -4.0, 34.6, 31.4, 23.2, -18.4, -23.0],
    [ 50,  68.6, 21.2, 4.8, 32.2, 37.0, 33.0, -4.4, 31.0, 28.0, 21.0, -20.6, -24.6],
    [ 66,  65.0, 20.2, 4.2, 27.6, 34.0, 29.0, -4.4, 27.4, 24.2, 17.8, -21.4, -24.9],
    [ 82,  60.0, 17.5, 3.6, 22.2, 30.0, 24.2, -4.2, 22.8, 20.0, 14.6, -21.2, -24.3],
    [ 95,  55.2, 13.8, 3.0, 18.0, 27.0, 20.4, -4.4, 19.2, 17.0, 12.2, -20.6, -23.4],
    [110,  50.2, 11.3, 2.3, 14.6, 24.0, 16.8, -4.9, 15.8, 14.4, 10.4, -19.8, -22.2],
    [126,  44.8, 10.3, 1.9, 13.0, 21.0, 15.0, -5.6, 14.1, 12.9,  9.2, -20.0, -22.1],
    [138,  41.2,  9.9, 1.7, 12.3, 19.6, 14.2, -6.0, 13.3, 12.2,  8.6, -20.0, -22.0],
    [150,  38.3,  9.6, 1.6, 11.7, 18.6, 13.3, -6.2, 12.4, 11.3,  7.8, -19.0, -20.9],
    [160,  36.8,  9.4, 1.6, 11.3, 18.0, 12.4, -6.0, 11.5, 10.3,  7.0, -17.1, -19.0],
    [168,  36.7,  9.3, 1.6, 11.0, 18.0, 11.8, -5.0, 10.9,  9.6,  6.4, -14.9, -16.7],
    [176,  36.9,  9.2, 1.7, 10.7, 17.8, 11.3, -4.4, 10.4,  9.0,  5.8, -13.7, -15.5],
    [184,  35.7,  8.9, 1.9, 10.4, 17.2, 10.9, -3.4, 10.0,  8.4,  5.3, -12.9, -14.6],
    [191,  33.5,  8.4, 2.3,  9.9, 16.4, 10.4, -2.6,  9.5,  7.8,  4.8, -11.7, -13.3],
    [196,  31.5,  7.7, 2.7,  9.3, 15.6,  9.8, -2.2,  8.9,  7.1,  4.3, -10.3, -11.9],
    [201,  29.5,  6.8, 3.1,  8.4, 14.6,  8.9, -1.4,  8.0,  6.0,  3.5,  -7.9,  -9.1],
    [205,  27.0,  5.6, 3.5,  7.1, 13.0,  7.5, -1.4,  6.7,  4.7,  2.5,  -5.0,  -5.8],
    [208.4, 22.3, 4.0, 3.4,  5.4, 11.0,  5.6, -2.2,  4.9,  3.4,  1.8,  -3.0,  -3.4],
    [210.4, 17.2, 2.6, 2.6,  3.9,  9.0,  3.9, -0.2,  3.3,  2.2,  1.0,  -0.6,  -0.9],
])  # fmt: skip

#: Where the lips meet. It follows the edge of the upper jaw, which waves up behind the front teeth.
LIP_LINE = number("head", "lip_line")
_lips = (SECTIONS[:, 0] > 60) & (SECTIONS[:, 0] < 207)
SECTIONS[_lips, 7] = PchipInterpolator(*LIP_LINE.T)(np.clip(SECTIONS[_lips, 0], LIP_LINE[0, 0], None))

EYE, EYE_RADIUS = number("head", "eye"), number("head", "eye_radius")
_out, _up = np.deg2rad(number("head", "gaze"))
LOOK = np.array([np.cos(_out) * np.cos(_up), np.sin(_out) * np.cos(_up), np.sin(_up)])


def outline(x, count=160):
    """The left half of the head's section at each x, from the top to the bottom: (places, count, y and z)."""
    s = SECTIONS
    row = PchipInterpolator(s[:, 0], s[:, 1:])(x)
    top, edge, drop, side, side_z, lip, mouth, line, lower, corner, corner_z, low = row.T
    zero = np.zeros_like(top)
    # A point just below the edge keeps it crisp: the skin turns there from the flat top to the flat side.
    y = np.stack([zero, edge * 0.62, edge, edge + 0.45 * np.minimum(side - edge, 2), (edge + side) / 2 + 0.4, side, lip, line, lower,
                  corner, corner * 0.5, zero], 1)  # fmt: skip
    z = np.stack([top, top - 0.25 * drop, top - drop, top - drop - 1.7, top - drop - 0.45 * (top - drop - side_z), side_z,
                  mouth + 0.20 * (side_z - mouth), mouth, mouth - 0.36 * (mouth - corner_z), corner_z,
                  low + 0.18 * (corner_z - low), low], 1)  # fmt: skip
    out = np.empty((len(x), count, 2))
    for i in range(len(x)):
        p = np.column_stack([y[i], z[i]])
        # Mirror a few points across the middle so that the curve crosses it level.
        q = np.vstack([p[2:0:-1] * (-1, 1), p, p[-2:-4:-1] * (-1, 1)])
        t = np.concatenate([[0], np.cumsum(np.sqrt(np.linalg.norm(np.diff(q, axis=0), axis=1)) + 1e-6)])
        spline = CubicSpline(t, q)
        fine = spline(np.linspace(t[2], t[-3], 6 * count))
        run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(fine, axis=0), axis=1))])
        out[i] = np.column_stack([np.interp(np.linspace(0, run[-1], count), run, fine[:, k]) for k in range(2)])
    out[..., 0] = np.maximum(out[..., 0], 0)
    return out


def solid(spacing=1.0, reach=7.0):
    """The head as a grid of distances to its skin, in the animal's axes, for Field.volume. They end at reach."""
    x = np.concatenate([np.arange(SECTIONS[0, 0], 196, 0.8), np.arange(196, SECTIONS[-1, 0] + 0.01, 0.3)])
    half = outline(x)
    grid = np.concatenate([np.broadcast_to(x[:, None, None], (*half.shape[:2], 1)), half], -1)
    # The tip of the snout: the last section drawn together over a rounded front.
    turn = np.deg2rad(np.linspace(6, 88, 15))
    middle = np.array([0, half[-1, :, 1].mean()])
    front = np.broadcast_to((x[-1] + 1.4 * np.sin(turn))[:, None, None], (len(turn), half.shape[1], 1))
    grid = np.concatenate(
        [grid, np.concatenate([front, middle + np.cos(turn)[:, None, None] * (half[-1] - middle)], -1)]
    )
    normal = np.cross(np.gradient(grid, axis=0), np.gradient(grid, axis=1))
    normal /= np.maximum(np.linalg.norm(normal, axis=-1, keepdims=True), 1e-9)
    p, n = grid.reshape(-1, 3), normal.reshape(-1, 3)
    good = np.linalg.norm(n, axis=1) > 0.5
    p, n = np.vstack([p[good], p[good] * (1, -1, 1)]), np.vstack([n[good], n[good] * (1, -1, 1)])
    corners = HEAD(np.stack(np.meshgrid((-36, 218), (0, 52), (-42, 84), indexing="ij"), -1).reshape(-1, 3))
    low, high = np.floor(corners.min(0)), np.ceil(corners.max(0))
    axes = [np.arange(a, b + spacing, spacing) for a, b in zip(low, high)]
    q = np.stack(np.meshgrid(*axes, indexing="ij"), -1)
    shape, q = q.shape[:3], HEAD.local(q.reshape(-1, 3))
    d, at = cKDTree(p).query(q, workers=2, distance_upper_bound=reach)
    near = np.isfinite(d)
    signed = np.full(len(q), reach)
    signed[near] = ((q[near] - p[at[near]]) * n[at[near]]).sum(1)
    signed[near] = np.where(d[near] > 2.0, np.sign(signed[near]) * d[near], signed[near])
    # Far from the skin only the sign matters: is the point closer to the middle of its section than the edge is?
    far = np.flatnonzero(~near & (q[:, 0] > x[0]) & (q[:, 0] < x[-1]))
    i = np.clip(np.searchsorted(x, q[far, 0]), 0, len(x) - 1)
    middle = np.column_stack([np.zeros(len(x)), half[..., 1].mean(1)])
    offset, spokes = q[far, 1:] - middle[i], half - middle[:, None]
    turn, size = np.arctan2(spokes[..., 0], spokes[..., 1]), np.linalg.norm(spokes, axis=-1)
    angle, edge = np.arctan2(offset[:, 0], offset[:, 1]), np.empty(len(far))
    for k in np.unique(i):
        edge[i == k] = np.interp(angle[i == k], turn[k], size[k])
    signed[far[np.linalg.norm(offset, axis=1) < edge]] = -reach
    signed = np.maximum(signed, x[0] - q[:, 0]).reshape(shape)
    # The rounded front of the snout has few sections to go by, so it is smoothed.
    soft = step(q[:, 0].reshape(shape), 200, 207)
    even = np.concatenate([signed[:, 4:0:-1], signed], 1)  # Across the middle the other half goes on.
    signed = (1 - soft) * signed + soft * gaussian_filter(even, 1.3 / spacing)[:, 4:]
    return np.concatenate([signed[:, :0:-1], signed], 1), np.array([low[0], -axes[1][-1], low[2]]), spacing


def side(x, column):
    """One column of SECTIONS at x."""
    return PchipInterpolator(SECTIONS[:, 0], SECTIONS[:, column])(x)


def skin(f, points, out=(0, 1, 0)):
    """Drop places given in the skull's frame onto the head, looking along out."""
    return f.trace(HEAD(points), np.asarray(out, float) @ HEAD.axes, reach=60)


def add(f):
    f.volume(*solid(), blend=22)
    brow(f)
    eye(f)
    snout(f)
    mouth(f)


def brow(f):
    """The ridge over the eye: the lacrimal's edge, which stands out most just ahead of it, then the rim of the socket."""
    f.tube(HEAD([[108, 11.0, 46.4], [94, 16.2, 50.6], [82, 22.4, 53.6], [70, 25.2, 57.0], [56, 27.6, 59.6], [43, 30.4, 58.6],
                 [33, 32.6, 53.4], [27, 34.0, 44.0]]), [1.0, 2.6, 4.0, 3.9, 3.4, 3.0, 2.4, 1.4], blend=8)  # fmt: skip
    # Jaw muscles bulge behind the socket and above the arch at the back of the skull.
    f.bump(HEAD([2, 23, 62]), (19, 13, 11), 2.4)
    f.bump(HEAD([10, 38, 22]), (15, 9, 19), 1.4)
    f.bump(HEAD([12, 37, -5]), (18, 9, 12), 2.2)


def lids():
    """The eye's own axes: where it looks, across toward the back of the head, and up, tipped with the brow."""
    look = LOOK @ HEAD.axes
    across = np.cross([0, 0, 1.0], look)
    across /= np.linalg.norm(across)
    up = np.cross(look, across)
    tilt = np.deg2rad(9)
    return look, np.cos(tilt) * across + np.sin(tilt) * up, np.cos(tilt) * up - np.sin(tilt) * across


#: How far outside the opening the middle of the lids' rolled edge lies.
LID = 0.9


def lid(around=72):
    """The edge of the lids: places around the eye, the way out from the eyeball, the way to the middle of the opening,
    and how thick the edge is. The upper lid is the heavier one."""
    center, (look, across, up) = HEAD(EYE), lids()
    wide, tall = number("head", "lids") / 2 + LID
    a = np.linspace(0, 2 * np.pi, around, endpoint=False)
    x, y = wide * np.cos(a), tall * np.sin(a)
    # The skin is thicker at the front corner, so the edge rides a little higher there.
    corner = np.cos((a - np.deg2rad(195)) / 2) ** 4
    reach = EYE_RADIUS + 0.75 + 0.3 * corner
    thick = 1.05 + 0.10 * np.sin(a) ** 2 + 0.18 * np.maximum(np.sin(a), 0) + 0.22 * corner
    away = x[:, None] * across + y[:, None] * up + np.sqrt(reach**2 - x**2 - y**2)[:, None] * look
    away /= reach[:, None]
    inward = look - (away @ look)[:, None] * away
    inward /= np.linalg.norm(inward, axis=1, keepdims=True)
    return center + reach[:, None] * away, away, inward, thick


def eye(f):
    center, (look, across, up) = HEAD(EYE), lids()
    wide, tall = number("head", "lids") / 2
    yaw, pitch = np.rad2deg(np.arctan2(look[1], look[0])), np.rad2deg(np.arcsin(look[2]))
    # The skin dips toward the eye from all sides, so that thin lids lie on the ball.
    f.ellipsoid(center + 38.7 * look, (30, 30, 20.4), blend=4, yaw=yaw, pitch=pitch, roll=9, cut=True)
    f.ellipsoid(center, (EYE_RADIUS + 1.5,) * 3, blend=2.5)
    # The bony rim of the socket stays covered where the hollow comes closest to it.
    f.bump(HEAD([44.5, 30.5, 51.0]), (9, 7, 6), 1.4)
    # An oval opening, as in birds. Its edge lies inside the rounded lids that animal.build() lays around it.
    f.ellipsoid(
        center + 15 * look, (17, wide + LID + 0.4, tall + LID + 0.4), blend=0.8, yaw=yaw, pitch=pitch, roll=9, cut=True
    )

    def fold(low, high, grow, width, depth):
        """A fold of the lid around part of the opening, in degrees from the back corner over the top."""
        turns = np.deg2rad(np.linspace(low, high, 15))
        places = (
            center
            + 30 * look
            + (wide + grow) * np.cos(turns)[:, None] * across
            + (tall + grow) * np.sin(turns)[:, None] * up
        )
        fade = np.sin(np.linspace(0, np.pi, 15)) ** 0.7
        f.crease(f.trace(places, look, reach=26), width, depth * fade + 0.02, sharp=0.35)

    fold(12, 172, 3.4, 1.1, 1.0)
    fold(196, 350, 3.2, 1.2, 0.7)
    fold(204, 340, 6.0, 1.4, 0.45)
    # The front corner is closed. Only a soft fold runs on from it toward the snout.
    s = np.linspace(0, 1, 6)[:, None]
    corner = center + 30 * look - (wide + 2.2 + 5.0 * s) * across - (0.8 + 2.6 * s) * up
    f.crease(f.trace(corner, look, reach=26), 1.3, 0.55 * np.sin(np.pi * (0.12 + 0.88 * s[:, 0])) + 0.02)


def snout(f):
    # The hollow in front of the eye shows faintly through the skin, under the edge that runs from nostril to brow.
    f.bump(HEAD([106, 15.4, 27]), (24, 9, 8.5), -1.5)
    f.bump(HEAD([137, 13.0, 21]), (10, 9, 6.0), -0.8)
    # The cheek bone's lower edge.
    f.crease(
        skin(f, [[118, 0, 8], [96, 0, 7], [76, 0, 5.5], [56, 0, 5], [38, 0, 7]]), 3.0, [-0.2, -0.7, -0.9, -0.8, -0.2]
    )
    # The nostril opens forward and out, low in the front of its bony window. The skin rolls into it over a low, soft rim.
    x, z = number("head", "nostril")
    at = skin(f, [[x, 0, z]])[0]
    f.bump(at, (10, 7, 8), 1.0, pitch=number("head", "pitch") + 18)
    f.ellipsoid(
        at + np.array([0, 1.7, 0]), (5.4, 3.0, 3.1), blend=5.0, yaw=8, pitch=number("head", "pitch") + 24, cut=True
    )
    f.ellipsoid(
        at + np.array([-0.6, -0.4, 0]), (3.7, 3.4, 1.9), blend=1.6, yaw=8, pitch=number("head", "pitch") + 24, cut=True
    )


def mouth(f):
    """Closed lips: the line of the mouth around the snout, the upper lip over it, and the fold at the corner."""
    x = np.array([62, 72, 84, 97, 112, 128, 144, 158, 171, 183, 193, 200, 204.5])
    line = skin(f, np.column_stack([x, 0 * x, side(x, 7)]))
    front = f.trace(HEAD([[200, 3.4, -3.2], [202, 0.0, -3.6]]), HEAD.axes[0], reach=30)
    line = np.vstack([line, front])
    depth = np.concatenate([[0.4, 1.2, 1.8], np.full(len(line) - 6, 2.1), [1.8, 1.3, 1.0]])
    f.crease(line, 0.95, depth, sharp=0.7)
    lip = skin(f, np.column_stack([x[:-1], 0 * x[:-1], side(x[:-1], 7) + 3.6]))
    f.crease(lip, 1.9, np.interp(x[:-1], [66, 96], [0, -0.45]))
    chin = skin(f, np.column_stack([x[:-1], 0 * x[:-1], side(x[:-1], 7) - 3.4]))
    f.crease(chin, 1.8, np.interp(x[:-1], [66, 96], [0, -0.40]))
    corner = skin(f, [[64, 0, -4.4], [58, 0, -5.4], [53, 0, -8.5], [50, 0, -13]])
    f.crease(corner, 1.7, [0.5, 0.7, 0.4, 0.05], sharp=0.1)
