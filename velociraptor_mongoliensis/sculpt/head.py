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
    [-24,  45.0,  7.0, 2.6, 16.0, 26.0, 16.5,  8.0, 15.0, 13.0, 10.0,  -1.0,  -5.0],
    [-19,  51.5, 10.0, 2.8, 23.0, 32.0, 24.0,  3.0, 24.0, 22.0, 19.0,  -7.0, -12.0],
    [-11,  56.5, 13.0, 4.6, 30.5, 36.0, 32.0, -2.0, 33.0, 32.0, 28.0, -11.8, -17.0],
    [  2,  65.2, 16.5, 5.4, 38.2, 39.0, 37.6, -4.5, 36.8, 35.0, 29.5, -14.4, -18.8],
    [ 18,  70.6, 19.0, 5.8, 40.6, 39.0, 39.0, -4.2, 37.4, 34.8, 28.8, -16.6, -20.4],
    [ 34,  70.6, 20.6, 5.6, 36.8, 38.5, 36.6, -4.0, 34.6, 32.0, 26.6, -19.4, -23.0],
    [ 50,  68.6, 21.2, 4.8, 32.2, 37.0, 33.0, -4.4, 31.0, 28.6, 23.8, -21.4, -24.6],
    [ 66,  65.0, 20.2, 4.2, 27.6, 34.0, 28.2, -4.4, 26.8, 24.4, 20.4, -21.9, -24.9],
    [ 82,  60.0, 17.5, 3.6, 22.2, 30.0, 22.6, -4.2, 21.6, 19.8, 16.4, -21.6, -24.3],
    [ 95,  55.2, 13.8, 3.0, 18.0, 27.0, 20.4, -4.4, 19.2, 17.2, 13.6, -21.0, -23.4],
    [110,  50.2, 11.3, 2.3, 14.8, 24.0, 16.8, -4.9, 15.8, 14.6, 11.5, -20.3, -22.2],
    [126,  44.8, 10.3, 1.9, 13.3, 21.0, 15.0, -5.6, 14.1, 13.1, 10.4, -20.4, -22.1],
    [138,  41.2,  9.9, 1.7, 12.7, 19.6, 14.2, -6.0, 13.3, 12.4,  9.8, -20.4, -22.0],
    [150,  38.3,  9.6, 1.6, 11.9, 18.6, 13.3, -6.2, 12.4, 11.5,  8.9, -19.3, -20.9],
    [160,  36.8,  9.4, 1.6, 11.4, 18.0, 12.4, -6.0, 11.5, 10.5,  7.9, -17.4, -19.0],
    [168,  36.7,  9.3, 1.6, 11.0, 18.0, 11.8, -5.0, 10.9,  9.8,  7.1, -15.2, -16.7],
    [176,  36.9,  9.2, 1.7, 10.7, 17.8, 11.3, -4.4, 10.4,  9.1,  6.3, -14.0, -15.5],
    [184,  35.7,  8.9, 1.9, 10.4, 17.2, 10.9, -3.4, 10.0,  8.4,  5.6, -13.1, -14.6],
    [191,  33.5,  8.4, 2.3,  9.9, 16.4, 10.4, -2.6,  9.5,  7.8,  5.0, -11.9, -13.3],
    [196,  31.8,  7.7, 2.7,  9.3, 15.6,  9.8, -2.2,  8.9,  7.1,  4.5, -10.5, -11.9],
    [201.4, 29.9, 6.8, 3.1,  8.5, 14.6,  9.0, -1.4,  8.1,  6.1,  3.6,  -8.1,  -9.3],
    [206.0, 27.2, 5.6, 3.5,  7.1, 13.0,  7.5, -1.4,  6.7,  4.7,  2.5,  -5.1,  -5.9],
    [209.7, 22.4, 4.0, 3.4,  5.4, 11.0,  5.6, -2.2,  4.9,  3.4,  1.8,  -3.0,  -3.4],
    [211.8, 17.2, 2.6, 2.6,  3.9,  9.0,  3.9, -0.2,  3.3,  2.2,  1.0,  -0.6,  -0.9],
])  # fmt: skip

#: Where the lips meet. It follows the edge of the upper jaw, which waves up behind the front teeth.
LIP_LINE = number("head", "lip_line")
_lips = (SECTIONS[:, 0] > 60) & (SECTIONS[:, 0] < 207)
SECTIONS[_lips, 7] = PchipInterpolator(*LIP_LINE.T)(np.clip(SECTIONS[_lips, 0], LIP_LINE[0, 0], None))

EYE, EYE_RADIUS = number("head", "eye"), number("head", "eye_radius")
#: The ball itself is made a little larger, so that no slit opens between it and the lids.
BALL = EYE_RADIUS + 0.2
_out, _up = np.deg2rad(number("head", "gaze"))
#: Where the left eye looks, in the skull's frame. The angles count from the way ahead and from the level.
LOOK = HEAD.axes @ [np.cos(_out) * np.cos(_up), np.sin(_out) * np.cos(_up), np.sin(_up)]
#: How long and how high the opening of the nostril is, in millimetres.
NOSTRIL = number("head", "nostril_size")
#: The opening of the ear, behind the jaw joint and below the brow's line. Loose tufts cover it.
EAR = np.array([-6.0, 36.0, 27.0])


def outline(x, count=160):
    """The left half of the head's section at each x, from the top to the bottom: (places, count, y and z)."""
    s = SECTIONS
    row = PchipInterpolator(s[:, 0], s[:, 1:])(x)
    top, edge, drop, side, side_z, lip, mouth, line, lower, corner, corner_z, low = row.T
    zero = np.zeros_like(top)
    # Over the temples the bones behind the socket hold the skin out.
    full = 0.4 + 2.8 * np.exp(-(((x - 22) / 20) ** 2))
    # A point just below the edge keeps it crisp: the skin turns there from the flat top to the flat side.
    y = np.stack([zero, edge * 0.62, edge, edge + 0.45 * np.minimum(side - edge, 2), (edge + side) / 2 + full, side,
                  lip, line, lower, corner, corner * 0.5, zero], 1)  # fmt: skip
    z = np.stack([top, top - 0.25 * drop, top - drop, top - drop - 1.7, top - drop - 0.45 * (top - drop - side_z),
                  side_z, mouth + 0.20 * (side_z - mouth), mouth, mouth - 0.36 * (mouth - corner_z), corner_z,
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
    f.volume(*solid(), blend=11)
    f.bump(HEAD(EAR), (10, 7, 9), -1.4)  # The ear lies a little lower than the cheek around it.
    brow(f)
    eye(f)
    snout(f)
    mouth(f)


def brow(f):
    """The bony brow: a flat shelf with a pointed outer corner just ahead of the eye, then the rim of the socket."""
    f.tube(HEAD([[108, 11.0, 46.4], [94, 15.6, 50.6], [82, 20.6, 53.8], [70, 24.0, 57.0], [56, 27.6, 59.6],
                 [43, 30.4, 58.6], [33, 32.6, 53.4], [27, 34.0, 44.0]]),
           [1.0, 2.4, 3.4, 3.6, 3.4, 3.0, 2.4, 1.4], blend=8)  # fmt: skip
    # The shelf is the lacrimal, level with the roof of the skull. Its corner is the head's widest place before the eye.
    shelf = [[106, 11.0, 47.6], [83, 23.6, 57.7], [75, 22.4, 58.4], [62, 25.5, 59.6],
             [62, 12, 61.5], [84, 9, 56.6], [104, 6, 49.6]]  # fmt: skip
    f.plate(HEAD(shelf), [[0, 1, 5], [0, 5, 6], [1, 2, 5], [2, 4, 5], [2, 3, 4]], 2.8, blend=3.5)
    # Jaw muscles bulge behind the socket and above the arch at the back of the skull. In front of them the
    # postorbital's outer corner lies close under the skin.
    f.bump(HEAD([12, 38, 45]), (9, 7, 8), 2.0)
    f.bump(HEAD([2, 23, 62]), (19, 13, 11), 1.6)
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
#: The sheet of the lids: how many points it has around the eye; at which angles its first rows lie around the rolled
#: edge, from the eyeball (180) over the opening's side (90) outward; and how far outside the edge the others lie. The
#: last ones dip under the skin of the head by so many millimetres, where feathers hide it.
AROUND = 132
ROLL = (165, 138, 111, 84, 57, 30, 5)
ROWS = (1.4, 1.9, 2.5, 3.2, 3.9, 4.7, 5.5, 6.4, 7.4, 8.5, 9.7)
DIP = (0, 0, 0, 0, 0, 0, 0, 0.05, 0.2, 0.5, 1.0)


def almond(turns, grow=0.0):
    """The outline of the opening between the lids at angles from the back corner over the top: across and up.

    The front corner is drawn out toward the snout, a little down, and over it the upper lid runs straight. That, not
    the brow, gives a bird of prey its look. It must not reach farther around the ball, or the face would hide it.
    """
    wide, tall = number("head", "lids") / 2 + grow
    x, y = wide * np.cos(turns), tall * np.sin(turns)
    front = np.cos((turns - np.deg2rad(188)) / 2) ** 24
    over = np.exp(-(((turns - np.deg2rad(138)) / np.deg2rad(30)) ** 2))
    under_ = np.exp(-(((turns - np.deg2rad(222)) / np.deg2rad(24)) ** 2))
    return x - 1.1 * front, y * (1 - 0.17 * over - 0.10 * under_) - 1.0 * front


def lid(around=84):
    """The edge of the lids: places around the eye, the way out from the eyeball, the way to the middle of the opening,
    and how thick the edge is. The upper lid is the heavier one."""
    center, (look, across, up) = HEAD(EYE), lids()
    a = np.linspace(0, 2 * np.pi, around, endpoint=False)
    x, y = almond(a, LID)
    # The skin is thicker at the front corner, so the edge rides a little higher there.
    corner = np.cos((a - np.deg2rad(190)) / 2) ** 8
    reach = EYE_RADIUS + 0.62 + 0.35 * corner
    thick = 0.74 + 0.06 * np.sin(a) ** 2 + 0.16 * np.maximum(np.sin(a), 0) + 0.10 * corner
    away = x[:, None] * across + y[:, None] * up + np.sqrt(reach**2 - x**2 - y**2)[:, None] * look
    away /= reach[:, None]
    middle = away.mean(0) / np.linalg.norm(away.mean(0))
    inward = middle - (away @ middle)[:, None] * away
    inward /= np.linalg.norm(inward, axis=1, keepdims=True)
    return center + reach[:, None] * away, away, inward, thick


def ring(f):
    """The lids and the bare ring around the eye as one sheet: out of the ball, over the rolled edge and along the skin.

    f is the skin of the head. Returns the points and triangles of the left side. There are len(ROLL) + len(ROWS) points
    from the eyeball outward at each of AROUND places around the eye.
    """
    center, (look, across, up) = HEAD(EYE), lids()
    turns = np.linspace(0, 2 * np.pi, AROUND, endpoint=False)
    edge, away, inward, thick = lid(AROUND)
    a = np.deg2rad(ROLL)[:, None, None]
    rows = [*(edge + thick[:, None] * (np.cos(a) * away + np.sin(a) * inward))]
    for far, sink in zip(ROWS, DIP):
        x, y = almond(turns, LID + far)
        p = f.trace(center + 30 * look + x[:, None] * across + y[:, None] * up, look, reach=32)
        rows.append(f.project(p, -sink, rounds=2))
    v = np.stack(rows, 1)
    # Where the roll meets the skin the sheet runs on without a step.
    first = len(ROLL)
    for _ in range(3):
        v[:, first - 1 : first + 3] += 0.5 * (
            (v[:, first - 2 : first + 2] + v[:, first : first + 4]) / 2 - v[:, first - 1 : first + 3]
        )
    around, across_ = np.meshgrid(np.arange(AROUND), np.arange(v.shape[1] - 1), indexing="ij")
    p = np.arange(AROUND * v.shape[1]).reshape(v.shape[:2])
    q = np.roll(p, -1, 0)
    a, b, c, d = p[around, across_], p[around, across_ + 1], q[around, across_ + 1], q[around, across_]
    f_ = np.concatenate([np.stack([a, b, c], -1).reshape(-1, 3), np.stack([a, c, d], -1).reshape(-1, 3)])
    v = v.reshape(-1, 3)
    out = np.cross(v[f_[:, 1]] - v[f_[:, 0]], v[f_[:, 2]] - v[f_[:, 0]]) @ look
    return v, f_ if out.sum() > 0 else f_[:, ::-1]


def outside(points):
    """How far outside the edge of the lids places lie, seen along the line of sight. Left side."""
    _, across, up = lids()
    q = np.asarray(points, float) - HEAD(EYE)
    x, y = q @ across, q @ up
    turns = np.linspace(0, 2 * np.pi, 720, endpoint=False)
    edge = np.stack(almond(turns, LID), 1)
    turn, size = np.arctan2(edge[:, 1], edge[:, 0]) % (2 * np.pi), np.hypot(*edge.T)
    order = np.argsort(turn)
    inside = np.hypot(x, y) < np.interp(np.arctan2(y, x), turn[order], size[order], period=2 * np.pi)
    return np.where(inside, -1, 1) * cKDTree(edge).query(np.stack([x, y], -1))[0]


def eye(f):
    center, (look, across, up) = HEAD(EYE), lids()
    yaw, pitch = np.rad2deg(np.arctan2(look[1], look[0])), np.rad2deg(np.arcsin(look[2]))
    # The skin dips toward the eye from all sides, so that thin lids lie on the ball.
    f.ellipsoid(center + 38.7 * look, (30, 30, 20.4), blend=4, yaw=yaw, pitch=pitch, roll=9, cut=True)
    # In front of it the face runs down to the lids, so that the animal can look past its own snout.
    f.ellipsoid(HEAD([74.5, 46.9, 35.5]), (27, 26, 15), blend=4, pitch=number("head", "pitch"), cut=True)
    f.ellipsoid(center, (EYE_RADIUS + 1.5,) * 3, blend=2.5)
    # The bony rim of the socket stays covered where the hollow comes closest to it, and where the brow meets the crown.
    f.bump(HEAD([44.5, 30.5, 51.0]), (9, 7, 6), 1.4)
    f.bump(HEAD([31, 27.0, 60.5]), (19, 6, 7), 1.9)

    def fold(low, high, grow, width, depth):
        """A fold of the lid around part of the opening, in degrees from the back corner over the top."""
        turns = np.deg2rad(np.linspace(low, high, 17))
        x, y = almond(turns, grow)
        places = center + 30 * look + x[:, None] * across + y[:, None] * up
        fade = np.sin(np.linspace(0, np.pi, 17)) ** 0.7
        f.crease(f.trace(places, look, reach=26), width, depth * fade + 0.02, sharp=0.35)

    fold(12, 172, 3.4, 1.1, 1.0)
    fold(204, 350, 3.2, 1.2, 0.7)
    fold(212, 340, 6.0, 1.4, 0.45)
    # From the front corner a soft fold runs on toward the snout.
    s = np.linspace(0, 1, 6)[:, None]
    x, y = almond(np.deg2rad(188.0), LID)
    corner = center + 30 * look + (x - 1.2 - 5.0 * s) * across + (y - 0.4 - 2.6 * s) * up
    f.crease(f.trace(corner, look, reach=32), 1.3, 0.45 * np.sin(np.pi * (0.12 + 0.88 * s[:, 0])) + 0.02)


def snout(f):
    # The hollow in front of the eye shows faintly through the skin, under the edge that runs from nostril to brow.
    f.bump(HEAD([106, 15.4, 27]), (24, 9, 8.5), -1.5)
    f.bump(HEAD([137, 13.0, 21]), (10, 9, 6.0), -0.8)
    # The cheek bone's lower edge.
    f.crease(
        skin(f, [[118, 0, 8], [96, 0, 7], [76, 0, 5.5], [56, 0, 5], [38, 0, 7]]), 3.0, [-0.2, -0.7, -0.9, -0.8, -0.2]
    )
    # The nostril opens forward and out, low in the front of its bony window: a narrow oval with a low rim and steep
    # walls. It widens a little inside, so that it lies in its own shade.
    x, z = number("head", "nostril")
    at, tilt = skin(f, [[x, 0, z]])[0], number("head", "pitch") + 24
    f.bump(at, (10, 7, 8), 1.0, pitch=tilt - 6)
    turn = np.linspace(0, 2 * np.pi, 25)
    wide, tall = np.array(NOSTRIL) / 2 + 0.9
    turned = np.deg2rad(tilt)
    a, b = wide * np.cos(turn), tall * np.sin(turn)
    oval = np.column_stack([a * np.cos(turned) - b * np.sin(turned), 0 * a, a * np.sin(turned) + b * np.cos(turned)])
    f.crease(f.trace(at + oval, (0, 1, 0), reach=12), 1.0, -0.34 - 0.10 * np.sin(turn))
    f.ellipsoid(at + (-0.7, -1.4, 0.1), (NOSTRIL[0] / 2 * 1.04, 3.8, NOSTRIL[1] / 2 * 1.05), blend=0.9, yaw=8,
                pitch=tilt, cut=True)  # fmt: skip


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
    # The corner of the mouth: the line runs on into a soft fold that turns down.
    corner = skin(f, [[62, 0, -0.6], [57, 0, -2.4], [53, 0, -6], [51, 0, -11]])
    f.crease(corner, 1.7, [0.5, 0.6, 0.4, 0.05], sharp=0.1)
