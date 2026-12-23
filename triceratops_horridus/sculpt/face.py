"""What opens in the skin of the head: eyes, nostrils, mouth and ears, in the skull frame."""

import numpy as np

from spec import SPEC

EYE = np.array(SPEC["eye"]["center"], float)
EYE_RADIUS = SPEC["eye"]["diameter"] / 2
EYE_AXIS = np.array(SPEC["eye"]["axis"], float)
#: The line where the lips meet, from the rear end of the upper beak to the corner of the mouth.
LIP = np.array(SPEC["mouth"]["lip"], float)
NOSTRIL = np.array(SPEC["nostril"]["center"], float)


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

    s = np.linspace(-0.95, 0.95, 25)
    top, low = lid(s, 1)[1], lid(s, -1)[1]
    middle, tall = (top + low) / 2, np.maximum((top - low) / 2, 1.2)
    deep = 3 + 12 * (1 - np.abs(s) ** 1.7)  # So shallow that the lids lie on the eyeball all round.
    h.tube(dome(s * wide / 2, middle, 6), deep, blend=5, flat=tall, flat_axis=up, cut=True)
    # A little flesh in the front corner.
    h.ellipsoid(dome(0.47 * wide, -0.035 * wide, -3), (8, 6, 6), blend=5)
    # Folds follow the lids at uneven distances: how far above or below the edge, from where to where, width and depth.
    for sign, gap, start, end, width, depth in c["folds"]:
        t = np.linspace(start, end, 11)
        a, b = lid(np.clip(t, -1, 1), sign)
        a = a + (t - np.clip(t, -1, 1)) * wide / 2
        b = b + sign * gap * (1 - 0.45 * np.abs(t) ** 2)
        fade = np.sin(np.linspace(0.1, np.pi - 0.1, 11)) ** 0.6
        h.crease(h.trace(dome(a, b, -14), out, reach=90), width, depth * fade, sharp=0.35)


def nostril(h):
    """A small oval with a thick rim, low down behind the horn of the beak, at the front of the hollow of the nose."""
    c = SPEC["nostril"]
    long, high = c["opening"]
    slope = np.deg2rad(c["slope"])
    ahead, up = np.array((np.cos(slope), 0, np.sin(slope))), np.array((-np.sin(slope), 0, np.cos(slope)))
    middle = h.edge(NOSTRIL, (0, 1, 0), 300)
    turn = np.deg2rad(np.arange(0, 361, 30))
    around = [middle + (long / 2 + 5) * np.cos(a) * ahead + (high / 2 + 5) * np.sin(a) * up for a in turn]
    rim = h.trace(around, (0, 1, 0), sink=5, reach=300)
    h.tube(rim, 11, blend=18)
    inward = np.array((-0.62, -0.78, 0.10))  # Back into the head, not through to the other side.
    hole = middle + np.array([-14, 8, 26, 40])[:, None] * inward
    h.tube(
        hole,
        long / 2 - np.array([0, 2, 9, 17.0]),
        blend=8,
        flat=high / 2 - np.array([0, 1, 5, 9.0]),
        flat_axis=up,
        cut=True,
    )


def mouth(h):
    """The seam between the lips, with a soft roll along each."""
    seam = h.trace(LIP, (0, 1, 0.05), reach=300)
    h.crease(seam + (0, 0, 13), 9, -2.5 * np.array([0.2, 0.8, 1, 1, 0.7, 0.2]))
    h.crease(seam - (0, 0, 13), 9, -2.5 * np.array([0.2, 0.8, 1, 1, 0.7, 0.2]))
    h.crease(seam, np.array([6.5, 6.5, 7, 7.5, 8, 8]), np.array([9, 12, 13, 12, 9, 4.0]), sharp=0.5)
    corner = seam[-1]
    h.crease(
        [corner + (30, 2, 26), corner + (-14, 4, 6), corner + (-24, 0, -30), corner + (-8, -8, -62)], 10, (1, 6, 6, 1)
    )


def ear(h):
    """A shallow slit without an outer ear, behind a soft fold, in the notch between the jaw joint and the frill."""
    c = SPEC["ear"]
    # Skin and muscle fill the notch, so the opening lies in a shallow hollow.
    h.ellipsoid((-1078, 330, 128), (70, 66, 82), blend=55)
    place, out = np.array(c["place"], float), np.array((-0.25, 1, -0.1))
    t = np.linspace(-1, 1, 7)
    bow = 5 * t * t  # The ends curve back round the slit.
    line = place + np.stack([4 * t - bow, 0 * t, 0.5 * c["length"] * t], 1)
    fade = np.array([0.1, 0.6, 0.95, 1, 0.9, 0.55, 0.1])
    slit = h.trace(line, out, reach=300)
    front, rear = (h.trace(line * (1, 1, 1) + (shift, 0, 0), out, reach=300) for shift in (13, -15))
    h.crease(front, 9, -6.5 * fade)
    h.crease(rear, 10, -2.5 * fade)
    h.crease(slit, c["width"] / 2, c["depth"] * fade, sharp=0.6)
