"""Joints, ends and flesh of the Allosaurus model, in meters: one place for every size that two scripts use.

A distance here runs from the center of one joint to the center of the next.  That is not the length of a bone: the
centers lie inside the ends of the bones, so a femur of 770 mm keeps only 670 mm between hip and knee.  Sources and
ranges: docs/reviews/ALLOSAURUS_ADULT_PROPORTIONS_2026_12.md.

x points forward and z up.  y points outward from the middle plane, for the left leg to the left; the right leg is the
mirror image.  Each place counts from the body that carries it.
"""

# The left leg at rest: knee from the hip joint, ankle from the knee, base of the middle toe from the ankle.
HIP_HALF_WIDTH = 0.12
FEMUR = (0.2633, 0.072, -0.6124)
TIBIA = (-0.3324, -0.002, -0.6581)
METATARSUS = (0.071, 0.0, -0.3584)
# The pads reach this far below the base of the middle toe.  They stand 0.6 mm in the floor, as a loaded pad does.
SOLE = 0.075
HIP_Z = 1.7033

# Trunk, neck, head and tail.
NECK = (1.495, 0.0, 0.088)
HEAD = (0.75, 0.0, 0.323)
HEAD_TIP = (0.632, 0.0, -0.124)
TAIL_BASE = (-0.29, 0.0, 0.095)
TAIL_DISTAL = (-1.497, 0.0, -0.113)
TAIL_TIP = (-3.142, 0.0, -0.012)

# The foot, from the base of the middle toe: the pad under the base of toe IV is the heel (center, half axes); each toe
# is a capsule (start, end, radius) that lies on the ground.  The tip of the first toe counts from the ankle.
HEEL_PAD = ((-0.020, 0.064, -0.035), (0.064, 0.071, 0.040))
TOES = {
    2: ((0.108, -0.102), (0.197, -0.126), 0.029),
    3: ((0.115, 0.0), (0.287, 0.014), 0.035),
    4: ((0.059, 0.095), (0.170, 0.138), 0.030),
}
FIRST_TOE_TIP = (-0.02476, -0.156, -0.3824)

# The flesh of the body without the limbs: x from the hip joints, then heights above the ground of the back and the
# belly, half the width, and the height of the widest place.  half_width() gives the shape of each cut.
STATIONS = (
    (-4.88, 1.699, 1.64, 0.018, 1.667),
    (-4.8, 1.702, 1.63, 0.022, 1.663),
    (-4.6, 1.704, 1.613, 0.029, 1.656),
    (-4.3, 1.709, 1.59, 0.035, 1.645),
    (-4.0, 1.708, 1.56, 0.042, 1.633),
    (-3.65, 1.711, 1.535, 0.051, 1.625),
    (-3.3, 1.716, 1.518, 0.061, 1.619),
    (-2.95, 1.724, 1.498, 0.076, 1.617),
    (-2.6, 1.761, 1.471, 0.097, 1.617),
    (-2.25, 1.8, 1.458, 0.117, 1.626),
    (-1.9, 1.846, 1.456, 0.129, 1.638),
    (-1.55, 1.895, 1.457, 0.14, 1.658),
    (-1.25, 1.928, 1.456, 0.151, 1.675),
    (-1.1, 1.947, 1.426, 0.156, 1.68),
    (-0.95, 1.972, 1.395, 0.163, 1.685),
    (-0.8, 2.0, 1.35, 0.17, 1.688),
    (-0.64, 2.026, 1.288, 0.178, 1.688),
    (-0.52, 2.04, 1.229, 0.185, 1.685),
    (-0.4, 2.052, 1.157, 0.193, 1.678),
    (-0.29, 2.067, 1.107, 0.206, 1.664),
    (-0.14, 2.077, 1.084, 0.231, 1.652),
    (0.0, 2.086, 1.061, 0.25, 1.634),
    (0.14, 2.081, 1.035, 0.258, 1.603),
    (0.28, 2.091, 1.007, 0.267, 1.561),
    (0.4, 2.082, 0.996, 0.28, 1.528),
    (0.52, 2.079, 1.04, 0.295, 1.512),
    (0.64, 2.068, 1.078, 0.307, 1.518),
    (0.76, 2.038, 1.103, 0.312, 1.524),
    (0.88, 2.016, 1.129, 0.31, 1.528),
    (1.0, 1.989, 1.163, 0.301, 1.535),
    (1.12, 1.962, 1.205, 0.285, 1.546),
    (1.24, 1.957, 1.252, 0.261, 1.569),
    (1.33, 1.955, 1.298, 0.24, 1.594),
    (1.42, 1.965, 1.371, 0.214, 1.636),
    (1.497, 1.982, 1.452, 0.19, 1.696),
    (1.6, 2.016, 1.516, 0.179, 1.778),
    (1.68, 2.064, 1.56, 0.169, 1.809),
    (1.76, 2.131, 1.604, 0.158, 1.852),
    (1.84, 2.186, 1.649, 0.148, 1.919),
    (1.92, 2.226, 1.702, 0.141, 1.979),
    (2.0, 2.25, 1.766, 0.138, 2.019),
    (2.07, 2.264, 1.811, 0.136, 2.04),
    (2.13, 2.27, 1.828, 0.136, 2.052),
)
SQUARENESS = 2.25

# The flesh of the left leg: share of the way from the upper to the lower joint, and how far the skin reaches from the
# line between them to the front, the rear, the inner and the outer side.
LEG_FLESH = {
    "thigh": (
        (0.0, 0.272, 0.292, 0.12, 0.2),
        (0.125, 0.272, 0.296, 0.128, 0.204),
        (0.25, 0.268, 0.292, 0.133, 0.203),
        (0.5, 0.225, 0.255, 0.13, 0.184),
        (0.75, 0.165, 0.2, 0.112, 0.148),
        (1.0, 0.135, 0.125, 0.102, 0.114),
    ),
    "shank": (
        (0.0, 0.135, 0.125, 0.102, 0.114),
        (0.12, 0.128, 0.172, 0.104, 0.116),
        (0.25, 0.108, 0.208, 0.104, 0.116),
        (0.4, 0.092, 0.195, 0.096, 0.108),
        (0.5, 0.078, 0.162, 0.084, 0.095),
        (0.6, 0.066, 0.124, 0.073, 0.082),
        (0.7, 0.06, 0.092, 0.065, 0.073),
        (0.8, 0.06, 0.08, 0.065, 0.072),
        (0.9, 0.066, 0.082, 0.078, 0.084),
        (1.0, 0.076, 0.094, 0.098, 0.104),
    ),
    "metatarsus": (
        (0.0, 0.076, 0.094, 0.098, 0.104),
        (0.25, 0.064, 0.08, 0.082, 0.09),
        (0.5, 0.056, 0.066, 0.074, 0.082),
        (0.75, 0.054, 0.062, 0.09, 0.096),
        (1.0, 0.056, 0.068, 0.122, 0.12),
    ),
}


def half_width(station, share):
    """Half the width of a cut at a share of the way from its widest place to the back, or to the belly if negative."""
    x, _, _, width, _ = station
    width *= (1 - abs(share) ** SQUARENESS) ** (1 / SQUARENESS)
    if -2.4 < x < 1.5 and share > 0.55:  # The spines of the back carry a blunt ridge.
        width *= 1 - 0.28 * ((share - 0.55) / 0.45) ** 1.5
    return width
