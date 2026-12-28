"""Places of the joints and ends of the Allosaurus model, in meters: one place for every size that two scripts use.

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
