"""Where everything is: the body axis, the eight arms in their resting curves and the joints. Millimeters, as sculpted.

A finned octopus has no bones. Hard are only the shell between its fins, a plate of cartilage in each fin and the jaws, so the
skeleton here is a set of lines that the flesh follows and that the joints of the rig lie on.
"""

from dataclasses import dataclass
from functools import cache

import numpy as np

import adult

UP, LEFT = np.array([0.0, 0.0, 1.0]), np.array([0.0, 1.0, 0.0])
TIP = adult.mm("size", "mantle_tip_x")
MOUTH = np.array([TIP - adult.mm("size", "tip_to_mouth"), 0.0, 0.0])
EYE = np.array([TIP - adult.mm("eye", "back"), adult.mm("body", "head_width") / 2, adult.mm("eye", "height")])
#: Going round the mouth, so that neighbors in the list share a sector of the web. 1 is the dorsal pair, 4 the ventral.
ARMS = ("left_1", "left_2", "left_3", "left_4", "right_4", "right_3", "right_2", "right_1")
#: The web between each arm and the next one in the list, A (dorsal) to E (ventral).
SECTORS = ("B", "C", "D", "E", "D", "C", "B", "A")
STEP = 25.0


@dataclass
class Arm:
    """An arm from inside the head to its tip. along is the distance from the mouth, out points away from the suckers."""

    name: str
    pair: int
    length: float
    along: np.ndarray
    point: np.ndarray
    out: np.ndarray
    side: np.ndarray
    wide: np.ndarray
    tall: np.ndarray

    def at(self, distance, what="point"):
        """A column at any distances from the mouth."""
        table = getattr(self, what)
        distance = np.asarray(distance, float)
        if table.ndim == 1:
            return np.interp(distance, self.along, table)
        found = np.stack([np.interp(distance, self.along, table[:, i]) for i in range(3)], -1)
        if what == "point":
            return found
        return found / np.linalg.norm(found, axis=-1, keepdims=True)


def step(x):
    """0 below 0, 1 above 1, and a soft rise between."""
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def _unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


def _turn(axis, angle):
    """The matrix that turns by an angle in radians around a unit axis."""
    x, y, z = axis
    k = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]])
    return np.eye(3) + np.sin(angle) * k + (1 - np.cos(angle)) * k @ k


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
    back = np.arange(-300, 6400, 10.0)
    share = np.clip(back / length, 0, 1)
    half = 500 * width(share) * ratio(share)
    turn = np.deg2rad(angle(share))
    room = outline(back / 1000) * 1000 * reach(share)[:, None] - 0.95 * half[:, None]
    middle = axis(back)
    line = middle + room[:, :1] * np.cos(turn)[:, None] * LEFT + room[:, 1:] * np.sin(turn)[:, None] * UP

    # Measure it off in even steps from the mouth to just beyond the tip.
    run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
    run -= np.interp(0, back, run)
    along = np.arange(-250, length + STEP, STEP)
    even = np.stack([np.interp(along, run, line[:, i]) for i in range(3)], -1)
    center = np.stack([np.interp(along, run, middle[:, i]) for i in range(3)], -1)
    travel = _unit(np.gradient(even, axis=0))
    out = even - center
    out = _unit(out - (out * travel).sum(1, keepdims=True) * travel)

    # Bend it further, outward and sideways, by the arm's own curls.
    curls = np.zeros((len(along), 2))
    for start, end, outward, sideways in pose["curl"]:
        t = np.clip((along / length - start) / (end - start), 0, 1)
        curls += np.deg2rad([outward, sideways]) * (t * t * (3 - 2 * t))[:, None]
    point, turned = even.copy(), np.eye(3)
    for i in range(1, len(along)):
        t, o = turned @ travel[i], turned @ out[i]
        aside, sideward = curls[i] - curls[i - 1]
        turned = _turn(np.cross(t, o), aside) @ _turn(o, sideward) @ turned
        travel[i], out[i] = turned @ travel[i], turned @ out[i]
        point[i] = point[i - 1] + 0.5 * (travel[i] + travel[i - 1]) * np.linalg.norm(even[i] - even[i - 1])
    travel = _unit(np.gradient(point, axis=0))
    out = _unit(out - (out * travel).sum(1, keepdims=True) * travel)
    share = np.clip(along / length, 0, 1)
    wide = 1000 * width(share)
    return Arm(name, pair, length, along, point, out, _unit(np.cross(out, travel)), wide, wide * ratio(share))


@cache
def arms():
    """All eight arms, in the order of ARMS."""
    return {name: _arm(name) for name in ARMS}


def shell():
    """The saddle of cartilage that carries the fins: its outline seen from above and seen from the side."""
    above, side = (1000 * np.asarray(adult.value("shell", name)) for name in ("from_above", "from_the_side"))
    center = 1000 * np.asarray(adult.value("shell", "center"))
    return center + np.insert(above, 2, 0, axis=1), center + np.insert(side, 1, 0, axis=1)
