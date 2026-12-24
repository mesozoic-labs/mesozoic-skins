"""The mouth: the cut between the lips, the hollow behind it, and how the skin goes with the jaw.

The sculpt has its mouth closed and its lips touch. A mesh laid on it would grow together there. So the mesh is laid on
the animal with its mouth wide open, and each of its vertices is then carried back to where it lies when the mouth is
closed: Opened. The cut runs from the beak to the corner of the mouth. Behind the corner the skin stretches.

Everything here is in the skull frame, the heights of the roof and the floor of the mouth too: see about.skull_frame in
adult.json.
"""

from functools import cache

import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter, map_coordinates

import face
import horn
from frames import Frame
from sculptkit import surface
from sculptkit.surface import step
from spec import SPEC, head_frame, joint, turned_jaw

#: Corner and spacing in mm of the maps of the mouth in x and y, and how many points they have.
START, SPACING, COUNT = (-1300.0, 0.0), (5.0, 2.5), (280, 200)
#: Outside this box the jaw moves nothing, whether the mouth is open or closed.
BOX = np.array((-1250, -480, -620)), np.array((80, 480, 420))
#: Half the width in mm of the slit between the closed lips, and how round their edges are.
SLIT, ROUND = 0.4, 9.0
#: The cheek horn holds the skin round its foot: how far from the horn in mm the skin begins to move, and where it is free.
HELD = 4.0, 90.0


@cache
def _hinge():
    return head_frame().back(joint("jaw_joint") * (1, 0, 1))


def _end(x):
    """Where the cut ends on the outside, y and z: on the line of the lips, and behind them on the rim of the hollow, at
    the height where the skin of the cheek goes half the way of the jaw.
    """
    lip, rim = face.LIP, np.array([face.LIP[-1, :2], *SPEC["mouth"]["rim"]], float)
    if x > lip[-1, 0]:
        return np.interp(x, lip[::-1, 0], lip[::-1, 1]), np.interp(x, lip[::-1, 0], lip[::-1, 2])
    return np.interp(x, rim[::-1, 0], rim[::-1, 1]), _cheek(x)[0]


def _cheek(x):
    """Behind the corner of the mouth: the height of the middle of the soft cheek, and how far it reaches up and down."""
    rows = np.array(SPEC["mouth"]["cheek"], float)[::-1]
    return [np.interp(x, rows[:, 0], rows[:, k]) for k in (1, 2, 3)]


def _heights(rows, lips):
    """The roof or the floor as a map, from cross sections: at each x some pairs of y and height.

    From x = lips backward each section runs on to the end of the cut.
    """
    x, y = (START[i] + SPACING[i] * np.arange(COUNT[i]) for i in range(2))
    at, out = [], []
    for place, line in sorted(rows):
        end = _end(place)
        line = [*line, end] if place <= lips and end[0] > line[-1][0] else [*line, (line[-1][0] + 1, line[-1][1])]
        a, b = np.array(line, float).T
        at.append(place)
        out.append(PchipInterpolator(a, b)(np.clip(y, a[0], a[-1])))
    heights = PchipInterpolator(at, out)(np.clip(x, at[0], at[-1]))
    both = np.concatenate([heights[:, :0:-1], heights], axis=1)
    return gaussian_filter(both, (1.2, 1.0), mode="nearest")[:, COUNT[1] - 1 :]


@cache
def _maps():
    """At places in x and y: how far inside its border the mouth is there, height and half width of the cut, and how steep
    it is in x and in y.
    """
    c = SPEC["mouth"]
    roof, floor = _heights(c["roof"], face.LIP[0, 0]), _heights(c["floor"], c["lower_lip_from"])
    x, y = (START[i] + SPACING[i] * np.arange(COUNT[i]) for i in range(2))
    places = np.stack(np.meshgrid(x, y, indexing="ij"), -1).reshape(-1, 2)
    rim = np.array([(face.LIP[-1, 0], 900.0), face.LIP[-1, :2], *c["rim"]], float)
    inside = surface.from_segments(places, rim[:-1], rim[1:])[0].min(1).reshape(COUNT)
    inside *= np.sign(x[:, None] - np.interp(y, rim[::-1, 1], rim[::-1, 0]) + 1e-6)
    middle = (roof + floor) / 2
    half = np.minimum(np.maximum((roof - floor) / 2, SLIT), 0.7 * inside)
    return [m.astype(np.float32) for m in (inside, middle, half, *np.gradient(middle, *SPACING))]


def _at(points, count=5):
    """The first count values of _maps() at places in the skull frame."""
    at = [(points[:, 0] - START[0]) / SPACING[0], (np.abs(points[:, 1]) - START[1]) / SPACING[1]]
    return [map_coordinates(m, at, order=1, mode="nearest") for m in _maps()[:count]]


def middle(points):
    """The height of the cut between the jaws over or under places in the skull frame."""
    return _at(points, 2)[1]


def _parted(inside, x):
    """How much farther the lower lip goes than the upper one, and the share in the jaw that fades out at the throat."""
    u = np.clip(inside / SPEC["mouth"]["corner"], 0, 1)
    fades = step(x, *SPEC["mouth"]["throat"])
    return u * (2 - u) * fades, fades


@cache
def _held():
    """A map of the places round the left cheek horn: its corner and spacing in mm, and how free the skin is there."""
    field, low, high = horn.sheath("cheek_horn", Frame((0, 0, 0)))
    low, high, spacing = low - HELD[1], high + HELD[1], 5.0
    count = np.ceil((high - low) / spacing).astype(int) + 1
    free = step(field(low + spacing * np.indices(count).reshape(3, -1).T), *HELD)
    return low, spacing, free.reshape(count).astype(np.float32)


def _free(points):
    """0 where the cheek horn holds the skin, 1 where the skin can follow the jaw."""
    low, spacing, free = _held()
    at = [
        (points[:, 0] - low[0]) / spacing,
        (np.abs(points[:, 1]) - low[1]) / spacing,
        (points[:, 2] - low[2]) / spacing,
    ]
    return map_coordinates(free, at, order=1, cval=1.0)


def share(points):
    """How much each place of the closed mouth goes with the jaw, from 0 to 1. points are in the skull frame.

    All that lies above the cut stays with the skull, and all below goes with the jaw. Toward the corner of the mouth both
    become alike. Behind it the share changes evenly over the height of the cheek. The foot of the cheek horn stays.
    """
    inside, middle = _at(points, 2)
    parted, fades = _parted(inside, points[:, 0])
    up, (_, above, below) = points[:, 2] - middle, _cheek(points[:, 0])
    cheek = np.sin(0.5 * np.pi * np.clip(np.where(up > 0, up / above, -up / below), 0, 1))
    return (0.5 * fades - 0.5 * np.sign(up) * (parted + (fades - parted) * cheek)) * _free(points)


def rim(points, moved):
    """How far in mm the skin of the face runs in over the cut between the lips. moved is the share in the jaw.

    Over the upper beak no lower lip hides the cut, so the skin goes farther in. Beside the lower beak it ends at once.
    """
    p = head_frame().back(points)
    inward = np.interp(p[:, 0], face.LIP[::-1, 0], face.LIP[::-1, 1]) - np.abs(p[:, 1])
    return 6 + 16 * step(p[:, 0], -285, -250) * (1 - moved) - 5.5 * step(inward, 8, 16) * moved


class Opened:
    """The field of the animal with its mouth open by angle degrees. The mesh is laid on it."""

    def __init__(self, field, angle):
        self.field, self.angle, self.grain, self.frame = field, angle, field.grain, head_frame()

    def closed(self, points):
        """Where each place lies when the mouth is closed, how much it goes with the jaw, and its distance to lips, roof and
        floor of the mouth: positive in the hollow, negative in the flesh, and -inf far from the jaw.
        """
        points = np.asarray(points, float)
        places, moved, hollow = points.copy(), np.zeros(len(points)), np.full(len(points), -np.inf)
        local = self.frame.back(points)
        near = np.flatnonzero(((local > BOX[0]) & (local < BOX[1])).all(1))
        q, moved[near] = self._back(local[near])
        some = moved[near] > 0
        places[near[some]] = self.frame(q[some])
        hollow[near] = self._hollow(q, moved[near])
        return places, moved, hollow

    def _back(self, p):
        """The places of the closed mouth that the jaw carries to p, and their shares. In the open gap: of the cut."""
        still, whole = share(p) <= 0, share(turned_jaw(p, -self.angle)) >= 1
        moved = np.where(whole, 1.0, 0.0)
        rest = np.flatnonzero(~still & ~whole)
        low, high, q = np.zeros(len(rest)), np.ones(len(rest)), p[rest]
        for _ in range(15):  # With a larger share the place comes from higher up, where the share is smaller.
            middle = (low + high) / 2
            less = share(turned_jaw(q, -self.angle * middle)) < middle
            low, high = np.where(less, low, middle), np.where(less, middle, high)
        moved[rest] = (low + high) / 2
        return turned_jaw(p, -self.angle * moved), moved

    def _hollow(self, q, moved):
        inside, middle, half, along, across = _at(q)
        flat = 1 / np.sqrt(1 + along**2 + across**2)
        up, off = q[:, 2] - middle, q - _hinge()
        parted, fades = _parted(inside, q[:, 0])
        # How far a place in the gap lies below the upper lip, and what the whole turn of the jaw reaches across the cut.
        lower = np.clip(moved - 0.5 * (fades - parted), 0, parted)
        reach = np.deg2rad(self.angle) * np.abs(off[:, 0] + along * off[:, 2]) * flat
        return np.minimum((half - up) * flat + lower * reach, (half + up) * flat + (parted - lower) * reach)

    def __call__(self, points):
        places, _, hollow = self.closed(points)
        out = self.field(places)
        near = np.flatnonzero(np.isfinite(hollow))
        a, b = out[near], hollow[near]
        out[near] = np.maximum(a, b) + np.maximum(ROUND - np.abs(a - b), 0) ** 2 / (4 * ROUND)
        return out

    def gradient(self, points):
        """Four samples at the corners of a tetrahedron, as the kit takes them."""
        total, reach = np.zeros((len(points), 3)), 0.5 * self.grain
        for corner in ((1, -1, -1), (-1, -1, 1), (-1, 1, -1), (1, 1, 1)):
            corner = np.array(corner, float)
            total += self(points + reach * corner)[:, None] * corner
        return total / (4 * reach)
