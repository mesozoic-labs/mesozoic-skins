"""What opens in the skin of the head: eyes, nostrils, mouth and ears, in the skull frame.

Eyes, nostrils and the line of the lips are the same on both sides. The wrinkles round them are not.
"""

import numpy as np
from scipy.ndimage import gaussian_filter1d

from sculptkit.surface import step
from spec import SPEC

EYE = np.array(SPEC["eye"]["center"], float)
EYE_RADIUS = SPEC["eye"]["diameter"] / 2
EYE_AXIS = np.array(SPEC["eye"]["axis"], float)
#: The line where the lips meet, from the rear end of the upper beak to the corner of the mouth.
LIP = np.array(SPEC["mouth"]["lip"], float)
NOSTRIL = np.array(SPEC["nostril"]["center"], float)
#: The two sides as the kit counts them, with the name that adult.json gives them.
SIDES = (1, "left"), (-1, "right")


def _look():
    """The direction in which the eye looks."""
    return EYE_AXIS / np.linalg.norm(EYE_AXIS)


def cushion(h):
    """The soft tissue round the eyeball, which fills the socket. The lids are cut into it."""
    out = _look()
    yaw = np.rad2deg(np.arctan2(out[1], out[0]))
    h.ellipsoid(EYE - 5 * out, (EYE_RADIUS + SPEC["eye"]["lid"] + 5, 64, 60), blend=22, yaw=yaw)


def eye(h):
    """Soft lids close the socket round an eyeball far smaller than it, high up and under a heavy brow."""
    c = SPEC["eye"]
    out = _look()
    ahead = np.cross(out, (0, 0, 1))
    ahead /= np.linalg.norm(ahead)
    up = np.cross(ahead, out)
    slant = np.deg2rad(c["slant"])
    ahead, up = np.cos(slant) * ahead + np.sin(slant) * up, np.cos(slant) * up - np.sin(slant) * ahead

    def dome(a, b, height):
        """A place over the eyeball: a forward and b up from the line of sight, in mm across the opening."""
        r = EYE_RADIUS + height
        a, b = np.broadcast_arrays(np.asarray(a, float), np.asarray(b, float))
        far = np.hypot(a, b)
        # Outside the eyeball the lids run out onto the face.
        depth = np.where(far < 0.8 * r, np.sqrt(np.maximum(r * r - far * far, 0)), 0.6 * r - 0.75 * (far - 0.8 * r))
        return EYE + a[..., None] * ahead + b[..., None] * up + depth[..., None] * out

    wide, high = c["opening"]

    def lid(share, sign):
        """The edge of the upper (1) or lower (-1) lid, from the front corner at 1 to the rear corner at -1."""
        curve = np.clip(1 - np.abs(share) ** 2.3, 0, 1)
        return share * wide / 2, sign * high / 2 * curve * (1.0 if sign > 0 else 0.92) - 0.07 * wide * share

    # First the thick skin sinks to a thin lid round the opening, so that the brow begins behind a fold.
    s = np.linspace(-0.9, 0.9, 25)
    a, tall = s * (wide / 2 + 10), (high / 2 + 11) * np.clip(1 - np.abs(s) ** 2.6, 0, 1)
    line, deep = dome(a, -0.07 * wide * s, 31), 23 * (1 - np.abs(s) ** 5)
    h.tube(line, deep, blend=14, flat=np.maximum(tall, 4), flat_axis=up, cut=True)
    s = np.linspace(-0.95, 0.95, 25)
    top, low = lid(s, 1)[1], lid(s, -1)[1]
    middle, tall = (top + low) / 2, np.maximum((top - low) / 2, 1.2)
    deep = 3 + 12 * (1 - np.abs(s) ** 1.7)  # So shallow that the lids lie on the eyeball all round.
    h.tube(dome(s * wide / 2, middle, 6), deep, blend=4, flat=tall, flat_axis=up, cut=True)
    # A little flesh in the front corner.
    h.ellipsoid(dome(0.47 * wide, -0.035 * wide, -3), (8, 6, 6), blend=5)

    def wrinkle(a, b, width, depth, side):
        fade, inside = np.sin(np.linspace(0.1, np.pi - 0.1, len(a))) ** 0.6, dome(a, b, -14)
        away = gaussian_filter1d((h.trace(inside, out, reach=90) - inside) @ out, 1.2, mode="nearest")
        h.crease(inside + away[:, None] * out, width, depth * fade, side, sharp=0.35)

    for side, name in SIDES:
        rng = np.random.default_rng(c["seed"] + side)
        # Folds follow the lids at uneven distances: how far above or below the edge, from where to where, width and depth.
        for i, (sign, gap, start, end, width, depth) in enumerate(c["folds"]):
            if i == c["without"][name]:
                continue
            t = np.linspace(start + rng.normal(0, 0.1), end + rng.normal(0, 0.1), 11)
            a, b = lid(np.clip(t, -1, 1), sign)
            a = a + (t - np.clip(t, -1, 1)) * wide / 2
            bend = 1 - 0.45 * np.abs(t) ** 2 + rng.normal(0, 0.1) * t + rng.normal(0, 0.12) * np.sin(3 * t)
            wrinkle(a, b + sign * gap * rng.uniform(0.86, 1.14) * bend, width, depth * rng.uniform(0.72, 1.12), side)
        # And a few short ones spread from the rear corner.
        for turn, start, long, width, depth in c["crow"][name]:
            turn, away = np.deg2rad(turn), start + long * np.linspace(0, 1, 7)
            bow = 0.1 * long * np.sin(np.linspace(0, np.pi, 7))
            a = -0.5 * wide - away * np.cos(turn) + bow * np.sin(turn)
            wrinkle(a, 0.035 * wide + away * np.sin(turn) + bow * np.cos(turn), width, depth, side)


def nostril(h):
    """An oval opening low down behind the horn of the beak, at the front of the hollow of the nose.

    A fold hangs over its upper and rear edge and thins out in front and below. Behind, the opening runs out in a corner
    and a furrow.
    """
    c = SPEC["nostril"]
    long, high = c["opening"]
    slope = np.deg2rad(c["slope"])
    ahead, up = np.array((np.cos(slope), 0, np.sin(slope))), np.array((-np.sin(slope), 0, np.cos(slope)))
    middle = h.edge(NOSTRIL, (0, 1, 0), 300)
    turn = np.deg2rad(np.arange(0, 361, 15))  # 0 in front, 90 above, 180 behind.
    thick = 4.5 + 9.5 * (0.5 + 0.5 * np.cos(turn - np.deg2rad(128))) ** 1.6
    drawn = 1 + 0.20 * np.exp(-(((turn - np.deg2rad(165)) / 0.42) ** 2))
    a = (long / 2 * drawn + 0.45 * thick) * np.cos(turn)
    b = (high / 2 * drawn + 0.45 * thick) * np.sin(turn)
    h.tube(h.trace(middle + a[:, None] * ahead + b[:, None] * up, (0, 1, 0), sink=5, reach=300), thick, blend=16)
    inward = np.array((-0.62, -0.78, 0.10))  # Back into the head, not through to the other side.
    hole = middle + np.array([-14, 4, 12, 17])[:, None] * inward
    radii, flat = long / 2 - np.array([0, 2, 10, 19.0]), high / 2 - np.array([0, 1, 5, 10.0])
    h.tube(hole, radii, blend=6, flat=flat, flat_axis=up, cut=True)
    corner = middle - 0.52 * long * ahead + 5 * up
    hole = corner + np.array([-16, 2, 12])[:, None] * inward + np.array([0, 2, 9])[:, None] * ahead
    h.tube(hole, (15, 11, 8), blend=16, flat=(9, 7, 5), flat_axis=up, cut=True)
    back = [corner - s * ahead + r * up for s, r in ((18, 5), (38, 13), (64, 24), (94, 37), (126, 47))]
    h.crease(h.trace(back, (0, 1, 0), reach=300), (10, 13, 17, 21, 25), (0.5, 6, 8, 5, 0.5))


def mouth(h):
    """The lips: a groove where they meet, an uneven roll along each, and short bowed folds behind the corner."""
    out = np.array((0, 1, 0.05))
    over = np.outer(5 * (LIP[:, 0] > -330), (0, 0, 1))  # In front there is only the upper lip, above the beak.
    seam = h.trace(LIP + over, out, reach=300) - over
    s = np.linspace(0, 1, len(LIP))
    h.crease(seam + np.outer(12 + 7 * np.sin(np.pi * s), (0, 0, 1)), 10, -4.5 * np.sin(np.pi * s) ** 1.3)
    h.crease(
        seam - np.outer(15 + 9 * s, (0, 0, 1)), 13, -5.0 * np.sin(np.pi * s**0.8) ** 1.6 * step(-LIP[:, 0], 315, 380)
    )
    wide, deep = np.interp(s, (0, 0.5, 1), (6, 7.5, 9)), np.interp(s, (0, 0.15, 0.6, 0.85, 1), (9, 14, 15, 13, 7))
    h.crease(seam, wide, deep, sharp=0.5)
    for side, name in SIDES:
        for back, high, low, bend, width, depth, lean in SPEC["mouth"]["creases"][name]:
            z = np.linspace(high, -low, 7)
            x = -back - bend * (1 - ((z - (high - low) / 2) / ((high + low) / 2)) ** 2) - np.tan(np.deg2rad(lean)) * z
            line = h.trace(seam[-1] + np.stack([x, 0 * z, z - 4], 1), out, reach=300)
            h.crease(line, width, depth * np.sin(np.linspace(0.12, np.pi - 0.08, 7)) ** 0.7, side, sharp=0.4)


def slit(name):
    """The opening of the ear on the left or the right side: a line in the skull frame, near the skin."""
    c, t = SPEC["ear"], np.linspace(-1, 1, 9)
    lean, longer = c["lean"][name]
    z = 0.5 * c["length"] * longer * t
    return np.array(c["place"], float) + np.stack([np.tan(np.deg2rad(lean)) * z - 3 * t * t, 0 * t, z], 1)


def ear(h):
    """A slit without an outer ear, behind a soft fold, where cheek horn, frill and neck meet."""
    c, t = SPEC["ear"], np.linspace(-1, 1, 9)
    # Skin and muscle fill the notch between the bones, so the opening lies in a shallow dish.
    h.ellipsoid((-1078, 330, 128), (70, 66, 82), blend=55)
    round_end = np.sqrt(1 - t * t)
    for side, name in SIDES:
        line, way = slit(name), np.array((1, side, 1))  # The folds of the neck make the two sides differ here.
        middle = h.trace(line[4:5] * way, (0, side, 0), reach=200)
        near = middle + np.array([(x, 0, z) for x in (-16, 0, 16) for z in (-16, 0, 16)])
        near = h.trace(near, (0, side, 0), reach=200)
        out = (h.normal(near) * way).mean(0)
        out, middle = out / np.linalg.norm(out), middle[0] * way
        # The slit lies flat on the mean slope of the skin, not on every small fold.
        up = line[-1] - line[0]
        up = up - up @ out * out
        long, up = np.linalg.norm(line[-1] - line[0]) / 2, up / np.linalg.norm(up)
        ahead = np.cross(up, out)
        wide, high, deep = c["dish"]
        yaw = np.rad2deg(np.arctan2(out[1], out[0]))
        h.bump(middle, (wide, wide, high), -deep, yaw=yaw, side=side)
        middle = middle - deep * out

        def at(a, b, height):
            """A place on the slope: a along the slit, b in front of it."""
            a, b, height = np.broadcast_arrays(np.asarray(a, float), b, height)
            return middle + a[:, None] * up + b[:, None] * ahead + height[:, None] * out

        fold, soft = 1.5 * long * t, c["fold"]
        h.tube(at(fold, c["width"] / 2 + 0.8 * soft - 5 * t * t, -0.35 * soft), soft * (1 - 0.4 * t * t), 9, side=side)
        h.tube(at(fold, -c["width"] / 2 - 0.6 * soft, -0.55 * soft), soft * (0.2 + 0.5 * round_end), 9, side=side)
        deep, wide = c["depth"] * (0.1 + 0.9 * round_end), c["width"] / 2 * (0.45 + 0.55 * round_end)
        h.tube(at(long * t, 0.0, 1.0), deep, blend=3, flat=wide, flat_axis=ahead, cut=True, side=side)
