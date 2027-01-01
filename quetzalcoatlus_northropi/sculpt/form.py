"""The flight pose in meters. Elliptical rings follow the long axes, with relief around joints and face."""

import numpy as np
from scipy.interpolate import PchipInterpolator

from sculptkit import parts
from sculptkit.surface import step

SHOULDER, BLEND_END, TIP = 0.20, 0.65, 5.00
FINGER = TIP - 0.47 * (TIP - SHOULDER)
EYE = (2.003, 0.135, 0.472)
SIGHT = (0.25, 1, 0.1)


def loft(rows, spacing, around=24, transverse=False, sculpt=None):
    """Rows along X (or Y) give station, side offset, height, half width and half depth.

    Put a UV seam along one generator. Each end cap gets its own fan at the edge of the chart.
    """
    knots = np.asarray(rows, float)
    path = knots[:, 0]
    curve = PchipInterpolator(path, knots[:, 1:])
    points = [np.linspace(a, b, int(np.ceil((b - a) / spacing)), endpoint=False) for a, b in zip(path, path[1:])]
    stations = np.concatenate([*points, path[-1:]])[::-1]
    center, height, width, depth = curve(stations).T
    axis = (0, 1, 0) if transverse else (1, 0, 0)
    profile = np.column_stack([np.ones_like(stations), stations])
    v, f, row, angle = parts.lathe(profile, axis=axis, around=around)
    side = 0 if transverse else 1
    v[:, side] = center[row] + width[row] * v[:, side]
    v[:, 2] = height[row] + depth[row] * v[:, 2]
    if sculpt:
        sculpt(v, center[row], height[row], width[row], depth[row])

    longitudinal = 0.007 + 0.986 * (stations[row] - path[0]) / (path[-1] - path[0])
    longitudinal[-2:] = [1, 0]
    u, t = longitudinal[f], angle[f] / (2 * np.pi)
    wrap = np.ptp(t, axis=1) > 0.5
    t[wrap] += t[wrap] < 0.5
    # In a cap only the two rim vertices determine whether the seam passes here.
    caps = t[-2 * around :]
    caps[:, :2] %= 1
    caps[around - 1 :: around, :2] += caps[around - 1 :: around, :2] < 0.5
    caps[:, 2] = caps[:, :2].mean(1)
    return v, f, np.stack([u, t], axis=2)


def torso(v, _, height, width, depth):
    x, y, z = v.T
    up = (z - height) / depth
    # A keel below the chest, two pectoral masses and a groove between them.
    breast = np.exp(-(((x + 0.01) / 0.36) ** 2)) * step(-up, 0.06, 0.75)
    z -= breast * (0.026 + 0.034 * np.exp(-(((abs(y) - 0.12) / 0.056) ** 2)))
    y *= 1 + 0.07 * breast
    # A pair of shallow muscle ridges down the neck.
    neck = step(x, 0.25, 0.55) * step(-x, -1.84, -1.64)
    y *= 1 + neck * (0.06 * np.cos(7 * up) + 0.022 * np.sin(x * 60 + 2 * up))
    # Orbital rim, eyelid, cheek and nasal hollow.
    orbit = np.hypot((x - EYE[0]) / 0.052, (z - EYE[2]) / 0.043)
    socket = 0.012 * np.exp(-(((orbit - 0.98) / 0.27) ** 2))
    brow = 0.012 * np.exp(-(((orbit - 1.29) / 0.35) ** 2)) * step(z, 0.45, 0.53)
    hollow = 0.011 * np.exp(-(((x - 2.138) / 0.068) ** 2) - ((z - 0.43) / 0.036) ** 2)
    y += np.sign(y) * (socket + brow - hollow) * step(abs(y) / width, 0.35, 0.70)


def hide():
    return loft(
        [
            (-0.951, 0, 0.007, 0.002, 0.003),
            (-0.90, 0, 0.008, 0.062, 0.049),
            (-0.82, 0, 0.000, 0.113, 0.099),
            (-0.69, 0, -0.016, 0.174, 0.151),
            (-0.46, 0, -0.024, 0.199, 0.193),
            (-0.29, 0, -0.024, 0.233, 0.230),
            (-0.01, 0, -0.027, 0.281, 0.267),
            (0.17, 0, -0.038, 0.260, 0.249),
            (0.33, 0, -0.005, 0.197, 0.199),
            (0.49, 0, 0.064, 0.141, 0.161),
            (0.77, 0, 0.160, 0.106, 0.118),
            (1.35, 0, 0.298, 0.083, 0.097),
            (1.56, 0, 0.353, 0.083, 0.095),
            (1.72, 0, 0.413, 0.096, 0.116),
            (1.82, 0, 0.446, 0.120, 0.134),
            (1.91, 0, 0.438, 0.143, 0.151),
            (1.975, 0, 0.423, 0.151, 0.164),
            (1.999, 0, 0.423, 0.151, 0.161),
            (2.022, 0, 0.423, 0.150, 0.159),
            (2.054, 0, 0.417, 0.141, 0.155),
            (2.165, 0, 0.398, 0.114, 0.147),
            (2.278, 0, 0.361, 0.083, 0.112),
            (2.361, 0, 0.347, 0.033, 0.054),
        ],
        0.019,
        around=56,
        sculpt=torso,
    )


def mouth(x):
    return 0.292 - 0.157 * (x - 2.05) - 0.026 * (x - 2.05) ** 2


def jaws(v, _, height, width, depth):
    x, y, z = v.T
    level = (z - height) / depth
    z += mouth(x)
    # A sharp cutting edge, rounded chin and relatively narrow ridge on top of the bill.
    y *= (1 - 0.18 * step(level, 0.38, 1)) * (1 - 0.06 * np.exp(-((level / 0.083) ** 2)))
    z -= 0.036 * (1 - level) * depth / 0.145


def bill():
    return loft(
        [
            (1.998, 0, 0.065, 0.069, 0.042),
            (2.082, 0, 0.084, 0.116, 0.114),
            (2.148, 0, 0.093, 0.120, 0.137),
            (2.236, 0, 0.096, 0.116, 0.154),
            (2.350, 0, 0.088, 0.102, 0.144),
            (2.675, 0, 0.064, 0.077, 0.106),
            (3.330, 0, 0.029, 0.038, 0.058),
            (3.814, 0, 0.009, 0.012, 0.018),
            (3.941, 0, 0.002, 0.004, 0.005),
            (3.950, 0, -0.001, 0.001, 0.001),
        ],
        0.022,
        around=44,
        sculpt=jaws,
    )


def crest():
    return loft(
        [
            (1.882, 0, 0.807, 0.001, 0.002),
            (1.898, 0, 0.816, 0.009, 0.024),
            (1.956, 0, 0.770, 0.017, 0.101),
            (2.036, 0, 0.688, 0.031, 0.192),
            (2.104, 0, 0.668, 0.035, 0.183),
            (2.217, 0, 0.598, 0.037, 0.143),
            (2.360, 0, 0.507, 0.026, 0.071),
            (2.502, 0, 0.414, 0.006, 0.024),
        ],
        0.013,
        around=28,
    )


# The aerodynamic panels stay simple. Here the leading edge turns at the wrist and sweeps back beyond the knuckles.
OUTLINE = PchipInterpolator(
    [0.085, 0.20, 0.32, 0.56, 0.98, 1.49, 1.95, 2.47, FINGER, 3.3, 4.05, 4.64, 4.96, TIP],
    [
        (0.19, -0.74, 0.00),
        (0.30, -1.06, 0.00),
        (0.27, -1.41, 0.00),
        (0.25, -1.21, 0.00),
        (0.29, -0.95, 0.01),
        (0.33, -0.78, 0.02),
        (0.36, -0.64, 0.01),
        (0.410, -0.49, 0.025),
        (0.43, -0.42, 0.039),
        (0.36, -0.31, 0.011),
        (0.18, -0.245, -0.042),
        (-0.091, -0.292, -0.043),
        (-0.30, -0.353, -0.018),
        (-0.348, -0.356, -0.011),
    ],
)


def camber(v, center, height, width, depth):
    x, y, z = v.T
    t = (center + width - x) / (2 * width)
    z[:] = height + (z - height) * (1.52 - t)
    z += 0.31 * width * t * (1 - t) * (1.32 - 0.72 * t)
    z += 0.0024 * np.sin(85 * (y + 0.4 * x)) * t**3 * step(width, 0.026, 0.3)
    # Drop the inner, trailing corner to meet the outstretched thigh.
    z -= 0.112 * step(-y, -0.89, -0.30) * step(t, 0.56, 1)


def membrane():
    y = np.unique(np.r_[np.linspace(OUTLINE.x[0], TIP, 131), OUTLINE.x])
    front, back, z = OUTLINE(y).T
    chord = front - back
    return loft(
        np.column_stack([y, (front + back) / 2, z, chord / 2, 0.001 + 0.009 * chord]),
        0.045,
        72,
        transverse=True,
        sculpt=camber,
    )


def arms():
    return loft(
        [
            (0.133, 0.010, 0.020, 0.119, 0.103),
            (0.254, 0.035, 0.040, 0.186, 0.149),
            (0.358, 0.002, 0.050, 0.168, 0.128),
            (0.538, -0.134, 0.057, 0.108, 0.081),
            (0.666, -0.218, 0.058, 0.084, 0.065),
            (0.696, -0.207, 0.055, 0.085, 0.068),
            (0.862, -0.114, 0.042, 0.097, 0.065),
            (1.24, 0.154, 0.034, 0.070, 0.049),
            (1.424, 0.266, 0.027, 0.059, 0.051),
            (1.483, 0.276, 0.026, 0.063, 0.053),
            (1.645, 0.29, 0.019, 0.050, 0.044),
            (2.336, 0.358, 0.028, 0.038, 0.035),
            (2.613, 0.383, 0.037, 0.043, 0.042),
            (FINGER, 0.387, 0.046, 0.051, 0.049),
            (2.821, 0.383, 0.045, 0.038, 0.037),
            (3.3, 0.334, 0.012, 0.028, 0.027),
            (4.05, 0.162, -0.038, 0.021, 0.019),
            (4.64, -0.103, -0.043, 0.012, 0.014),
            (4.96, -0.313, -0.018, 0.009, 0.006),
            (4.998, -0.350, -0.011, 0.003, 0.002),
        ],
        0.036,
        28,
        transverse=True,
    )


def leg():
    return loft(
        [
            (-2.042, 0.473, -0.156, 0.019, 0.010),
            (-2.009, 0.473, -0.151, 0.046, 0.016),
            (-1.913, 0.46, -0.145, 0.033, 0.020),
            (-1.829, 0.449, -0.141, 0.028, 0.027),
            (-1.788, 0.441, -0.148, 0.033, 0.035),
            (-1.678, 0.421, -0.154, 0.027, 0.031),
            (-1.389, 0.379, -0.145, 0.046, 0.057),
            (-1.260, 0.365, -0.131, 0.040, 0.041),
            (-1.197, 0.351, -0.114, 0.055, 0.054),
            (-1.004, 0.296, -0.087, 0.068, 0.084),
            (-0.776, 0.220, -0.055, 0.092, 0.106),
            (-0.568, 0.112, -0.059, 0.098, 0.103),
        ],
        0.021,
        24,
    )


def toe(i):
    length = (0.181, 0.222, 0.246, 0.198)[i]
    side = i - 1.5
    return loft(
        [
            (-2.007 - length * u, 0.473 + side * (0.020 + 0.017 * u), -0.15 - 0.011 * u - z, r, r * 0.84)
            for u, r, z in [
                (1, 0.0008, 0.023),
                (0.95, 0.004, 0.011),
                (0.86, 0.008, 0),
                (0.77, 0.009, 0.001),
                (0.56, 0.007, 0.003),
                (0.43, 0.010, 0.001),
                (0.24, 0.009, 0.001),
                (0.11, 0.013, 0),
                (0, 0.014, 0),
            ]
        ],
        0.011,
        12,
    )


def claw(i):
    length = (0.143, 0.181, 0.161)[i]
    return loft(
        [
            (0.393 + length * u, 2.708 + (i - 1) * (0.024 + 0.060 * u), 0.049 - z, r, r * 1.05)
            for u, r, z in [
                (0, 0.020, 0),
                (0.24, 0.016, 0.007),
                (0.51, 0.014, 0.006),
                (0.63, 0.016, 0.009),
                (0.74, 0.013, 0.017),
                (0.91, 0.008, 0.036),
                (1, 0.001, 0.064),
            ]
        ],
        0.012,
        12,
    )


def chart(meshes):
    """Stack the separate limb charts with a narrow gutter, in proportion to their circumferences."""
    rows, heights = zip(*meshes)
    limits = np.r_[0, np.cumsum(heights)] / sum(heights)
    for (_, _, uv), low, high in zip(rows, limits, limits[1:]):
        uv[:, :, 1] = low + 0.004 + uv[:, :, 1] * (high - low - 0.008)
    return (*parts.joined(*rows), np.concatenate([uv for _, _, uv in rows]))


def meshes():
    """One chart each for the left limbs, membrane and eye. Mirror after painting for equal detail on both sides."""
    yield "hide", hide()
    yield "bill", bill()
    yield "crest", crest()
    yield "membrane", membrane()
    yield (
        "arms",
        chart([(arms(), 46), (leg(), 21), *[(toe(i), 4) for i in range(4)], *[(claw(i), 5) for i in range(3)]]),
    )
    yield "eyes", parts.eyeball(EYE, 0.037, SIGHT, rings=22, around=40)
