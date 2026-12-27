"""The shape of the eight arms.

An arm is a rounded triangle in section, with its broad side toward the suckers, as in the cut through an arm of Stauroteuthis
that Vecchione and Young drew. Around the mouth there is no room for eight of them. They are wedges there, narrow toward the
mouth, packed side by side.
"""

import numpy as np

import adult
import skeleton
from sculptkit.arm import outline
from sculptkit.surface import step

#: The back of an arm is an ellipse this much narrower than the whole arm.
BACK = 0.94
#: The broad part with the suckers: how far its middle lies above that of the arm, and half its height. Both are shares
#: of half the arm's height.
BROAD = -0.34, 0.64
#: A section is measured from this place, as a share of half the arm's height above its middle.
CENTER = -0.15


def wedge(arm, s):
    """How far an arm is free at distances from the mouth, 0 to 1, and how wide it is there on the side with the suckers."""
    free = step(np.asarray(s, float) / adult.mm("arms", "base_length"))
    inside = adult.mm("arms", "base")[0 if arm.pair in (1, 4) else 1, 1]
    return free, arm.at(s, "wide") * free + inside * (1 - free)


def back(arm, s, height):
    """Half the width of an arm's back at a height above its middle, in mm."""
    share = np.clip(np.asarray(height, float) / (0.5 * arm.at(s, "tall")), 0, 1)
    return 0.5 * BACK * arm.at(s, "wide") * np.sqrt(1 - share**2)


def section(arm, s, angle):
    """The skin round an arm: how far to the side and how far out it lies at angles from its side (0) to its back (90 degrees) or
    its suckers (-90)."""
    free, inner = wedge(arm, s)
    # The body of the arm is less deep in a wedge.
    deep = 0.45 + 0.5 * free
    return outline(angle, arm.at(s, "wide"), arm.at(s, "tall"), inner, deep, BACK, BROAD, CENTER, 0.2)


def add(f, near, sunk=0.0, blend=84.0):
    """The arms in a field, between two distances from the mouth. sunk takes that many mm off their backs."""
    for arm in skeleton.arms().values():
        keep = np.flatnonzero((arm.along > near[0]) & (arm.along < near[1]))
        wide, tall = arm.wide[keep] / 2, arm.tall[keep] / 2
        square = np.full(len(wide), 2.1)
        free, inner = wedge(arm, arm.along[keep])
        body = np.column_stack([BACK * wide, tall - sunk, (0.45 + 0.5 * free) * tall, square])
        f.sweep(arm.point[keep], body, blend, arm.side[keep], side=1)
        low, half = arm.point[keep] + BROAD[0] * tall[:, None] * arm.out[keep], BROAD[1] * tall
        f.sweep(low, np.column_stack([inner / 2, half, half, square]), 0.86 * blend, arm.side[keep], side=1)
