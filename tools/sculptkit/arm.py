"""The arm of an octopus: a curved line with a frame that goes along, the outline of its section, and its free end.

Lengths are in mm. Distances along an arm count from the mouth to the tip and are below 0 inside the head. Two
directions stand square to it: out points away from the suckers, and side is out x travel, where travel runs toward the
tip. On all arms side leads the same way round the mouth. So on the left arms it points to the belly of the animal if
they run toward +x, and to its back if they run toward -x, and on the right arms it is the other way round.
"""

from dataclasses import dataclass

import numpy as np
from scipy.spatial import cKDTree

from .surface import step


@dataclass
class Arm:
    """An arm from inside the head to just beyond its tip. along holds the distances at which all other columns are
    stored: its middle line (point), its two directions, and its whole width along side and height along out. pair is
    its number: 1 for the dorsal pair to 4 for the ventral one."""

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

    def beside(self, points):
        """The other way round: how far along the arm each of these points lies, at which angle round it, in radians
        from side toward out, and how far from its middle line. A point beyond an end counts as lying at that end."""
        distance = self.along[cKDTree(self.point).query(points)[1]]
        for _ in range(3):
            # Go on from the nearest stored place until the point lies square to the arm.
            travel = np.cross(self.at(distance, "side"), self.at(distance, "out"))
            distance = distance + ((points - self.at(distance)) * travel).sum(1)
            distance = np.clip(distance, self.along[0], self.along[-1])
        offset = points - self.at(distance)
        up, aside = ((offset * self.at(distance, way)).sum(1) for way in ("out", "side"))
        return distance, np.arctan2(up, aside), np.hypot(up, aside)


def _unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


def _turn(axis, angle):
    """The matrix that turns by an angle in radians around a unit axis."""
    x, y, z = axis
    k = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]])
    return np.eye(3) + np.sin(angle) * k + (1 - np.cos(angle)) * k @ k


def laid(name, pair, length, line, middle, mouth, along, wide, tall, curls=()):
    """An arm that follows a line and bends away from it by curls of its own.

    line has points from inside the head to beyond the tip, at both ends farther out than along, and number mouth of
    them lies at the mouth. middle has for each a place on the side that the suckers look to, such as the middle of the
    bundle of arms. along, wide and tall are the columns of the arm. Each curl is a row of start, end, outward and
    sideways: between these two shares of its length the arm turns by so many degrees toward out and toward side, and
    all of it beyond goes along.
    """
    # Measure the line off from the mouth.
    run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
    run -= run[mouth]
    even = np.stack([np.interp(along, run, line[:, i]) for i in range(3)], -1)
    center = np.stack([np.interp(along, run, middle[:, i]) for i in range(3)], -1)
    travel = _unit(np.gradient(even, axis=0))
    out = even - center
    out = _unit(out - (out * travel).sum(1, keepdims=True) * travel)

    bends = np.zeros((len(along), 2))
    for start, end, outward, sideways in curls:
        bends += np.deg2rad([outward, sideways]) * step(along / length, start, end)[:, None]
    point, turned = even.copy(), np.eye(3)
    for i in range(1, len(along)):
        t, o = turned @ travel[i], turned @ out[i]
        aside, sideward = bends[i] - bends[i - 1]
        turned = _turn(np.cross(t, o), aside) @ _turn(o, sideward) @ turned
        travel[i], out[i] = turned @ travel[i], turned @ out[i]
        point[i] = point[i - 1] + 0.5 * (travel[i] + travel[i - 1]) * np.linalg.norm(even[i] - even[i - 1])
    travel = _unit(np.gradient(point, axis=0))
    out = _unit(out - (out * travel).sum(1, keepdims=True) * travel)
    return Arm(name, pair, length, along, point, out, _unit(np.cross(out, travel)), wide, tall)


def _ellipse(angle, wide, tall, below):
    """How far an ellipse reaches from a place below its middle, at angles from the sideways direction."""
    x, y = np.cos(angle) / wide, np.sin(angle) / tall
    a, b, c = x**2 + y**2, -below * y / tall, (below / tall) ** 2 - 1
    return (np.sqrt(b**2 - a * c) - b) / a


def outline(angle, wide, tall, inner, deep, back, broad, center, soft):
    """The skin round an arm: how far to the side and how far out it lies at angles from its side, 0, to its back, 90
    degrees, or its suckers, -90.

    Seen from its end an arm is a rounded triangle, made of an ellipse and of a broad part below it that carries the
    suckers. wide and tall are the whole size of the arm and inner is the width of the broad part, all in mm. back is
    the width of the ellipse as a share of wide. The others are shares of half of tall: deep is how far down the ellipse
    reaches, broad how high the middle of the broad part lies above that of the arm (below it with a minus) and half the
    height of that part, center where the angles are measured, which has to lie in both parts, and soft how gently both
    parts blend.
    """
    wide, tall = 0.5 * wide, 0.5 * tall
    upper = _ellipse(angle, back * wide, tall, -center * tall)
    lower = _ellipse(angle, back * wide, deep * tall, -center * tall)
    body = np.where(center * tall + upper * np.sin(angle) > 0, upper, lower)
    under = _ellipse(angle, 0.5 * inner, broad[1] * tall, (broad[0] - center) * tall)
    soft = soft * tall
    reach = np.maximum(body, under) + np.maximum(soft - np.abs(body - under), 0) ** 2 / (4 * soft)
    return reach * np.cos(angle), center * tall + reach * np.sin(angle)


def free_end(arm, ring, stop, rows, end):
    """The free end of an arm as points in rows round it. It goes on from a ring of vertices, for example the open edge
    of the mesh of the head, and its section is an ellipse.

    ring has the vertices in the order in which they go round the arm, see surface.loops(), and stop says how far along
    it each of them lies, see Arm.beside(). The rows stand at shares of the way from there, up to 1, which lies end mm
    before the tip. The first ones keep the size of the ring, and further on the points come to stand evenly round the
    arm. Returns the points, (row, vertex, 3), and how far along the arm each lies. Close the tube with one more vertex
    at the tip.
    """
    q = np.reshape(rows, (-1, 1))
    offset = ring - arm.at(stop)
    x, y = (
        (offset * arm.at(stop, side)).sum(1) / arm.at(stop, size) for side, size in (("side", "wide"), ("out", "tall"))
    )
    angle = np.unwrap(np.arctan2(y, x))
    even = np.linspace(angle[0], angle[0] + np.sign(angle[-1] - angle[0]) * 2 * np.pi, len(ring), endpoint=False)
    even += np.mean(angle - even)
    turn = angle + step(q / 0.45) * (even - angle)
    s = stop + q * (arm.length - end - stop)
    wide, tall = (arm.at(s, n) / 2 for n in ("wide", "tall"))
    along = (wide * np.cos(turn))[..., None] * arm.at(s, "side") + (tall * np.sin(turn))[..., None] * arm.at(s, "out")
    start = np.linalg.norm(offset, axis=1) / np.maximum(np.linalg.norm(along[0], axis=1), 1e-6)
    return arm.at(s) + along * (1 + (start - 1) * (1 - step(q / 0.2)))[..., None], s
