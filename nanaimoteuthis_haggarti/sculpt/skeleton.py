"""Where everything is: the body axis and the eight arms in their resting curves. Millimeters, as sculpted.

A finned octopus has no bones. Hard are only the shell between its fins, a plate of cartilage in each fin and the jaws, so the
skeleton here is a set of lines that the flesh follows and that the joints of the rig lie on.
"""

from functools import cache

import numpy as np

import adult
from sculptkit.arm import laid

UP, LEFT = np.array([0.0, 0.0, 1.0]), np.array([0.0, 1.0, 0.0])
TIP = adult.mm("size", "mantle_tip_x")
MOUTH = np.array([TIP - adult.mm("size", "tip_to_mouth"), 0.0, 0.0])
EYE = np.array([TIP - adult.mm("eye", "back"), adult.mm("body", "head_width") / 2, adult.mm("eye", "height")])
#: Going round the mouth, so that neighbors in the list share a sector of the web. 1 is the dorsal pair, 4 the ventral.
ARMS = ("left_1", "left_2", "left_3", "left_4", "right_4", "right_3", "right_2", "right_1")
#: The web between each arm and the next one in the list, A (dorsal) to E (ventral).
SECTORS = ("B", "C", "D", "E", "D", "C", "B", "A")
#: The arms are stored in steps of this many mm.
STEP = 25.0


def axis(back):
    """The middle of the bundle of arms at distances behind the mouth."""
    table = adult.value("pose", "axis")
    table = np.vstack([[-1.0, 0, 0], table])
    aside = adult.curve(table)(np.asarray(back) / 1000) * 1000
    return MOUTH + np.stack([-np.asarray(back, float), aside[..., 0], aside[..., 1]], -1)


def _arm(name):
    pose, pair = adult.SPEC["pose"]["arms"][name], int(name[-1])
    length = adult.mm("arms", "lengths")[pair - 1]
    width, ratio = adult.curve(adult.value("arms", "width")), adult.curve(adult.value("arms", "height_over_width"))
    outline, angle, reach = (adult.curve(t) for t in (adult.value("pose", "outline"), pose["angle"], pose["reach"]))

    # The line that the arm would follow without its own curl: round the axis, just inside the outline of the bundle.
    back = np.arange(-300, length + 100, 10.0)
    share = np.clip(back / length, 0, 1)
    half = 500 * width(share) * ratio(share)
    turn = np.deg2rad(angle(share))
    room = outline(back / 1000) * 1000 * reach(share)[:, None] - 0.95 * half[:, None]
    middle = axis(back)
    line = middle + room[:, :1] * np.cos(turn)[:, None] * LEFT + room[:, 1:] * np.sin(turn)[:, None] * UP

    # From inside the head to just beyond the tip, with the arm's own curls.
    along = np.arange(-250, length + STEP, STEP)
    share = np.clip(along / length, 0, 1)
    wide, mouth = 1000 * width(share), np.abs(back).argmin()
    return laid(name, pair, length, line, middle, mouth, along, wide, wide * ratio(share), pose["curl"])


@cache
def arms():
    """All eight arms, in the order of ARMS."""
    return {name: _arm(name) for name in ARMS}


def shell():
    """The saddle of cartilage that carries the fins: its outline seen from above and seen from the side."""
    above, side = (1000 * np.asarray(adult.value("shell", name)) for name in ("from_above", "from_the_side"))
    center = 1000 * np.asarray(adult.value("shell", "center"))
    return center + np.insert(above, 2, 0, axis=1), center + np.insert(side, 1, 0, axis=1)
