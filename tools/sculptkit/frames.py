"""Frames of single bones and body parts, so that each can be described in its own upright, level frame.

A scanned bone comes as a grid of distances, stored as a dictionary: distance, in mm and below 0 inside the bone,
origin, the lowest corner of the grid, and spacing, the mm between its points. half=True says that the grid holds only
the left half of a bone on the midline, from y = 0 or a little less.
"""

import numpy as np
from scipy import ndimage

from .field import rotation


def angles(rows):
    """Yaw, pitch and roll in degrees of a frame whose rows are its x, y and z axes: the inverse of rotation()."""
    m = np.asarray(rows, float).T
    pitch = np.arcsin(np.clip(m[2, 0], -1, 1))
    if np.hypot(m[0, 0], m[1, 0]) < 1e-7:  # x stands upright. Then yaw and roll turn about the same line.
        return tuple(np.rad2deg([np.arctan2(-m[0, 1], m[1, 1]), pitch, 0.0]))
    return tuple(np.rad2deg([np.arctan2(m[1, 0], m[0, 0]), pitch, np.arctan2(m[2, 1], m[2, 2])]))


class Frame:
    """An origin, three axes and a scale. Calling it turns points of the part into points of the animal.

    origin is where the zero of the part lies in the animal, in mm. The rows are the x, y and z axes of the part as the
    animal sees them, which is what field.rotation() returns. A part twice as large has the scale 2.
    """

    def __init__(self, origin, rows=None, scale=1.0):
        self.origin = np.asarray(origin, float)
        self.rows = np.eye(3) if rows is None else np.asarray(rows, float)
        self.scale = scale

    def __call__(self, points):
        return self.origin + self.scale * np.asarray(points, float) @ self.rows

    def turn(self, vectors):
        """Directions of the part as directions of the animal."""
        return np.asarray(vectors, float) @ self.rows

    def back(self, points):
        """Points of the animal as points of the part."""
        return (np.asarray(points, float) - self.origin) @ self.rows.T / self.scale

    def on(self, field):
        """A field of the animal on which the shapes can be laid in the coordinates of this frame."""
        return Laid(field, self)


def at_joint(joint, own, rows, scale=1.0):
    """The frame of a part whose place own lies at joint: a skull on its neck, or a foot under its ankle."""
    return Frame(joint - scale * np.asarray(own, float) @ rows, rows, scale)


class Laid:
    """The kit's shapes, given in a frame's own coordinates and sizes and added to the animal's field.

    They want what the functions of Field with the same names want. The direction for edge() and trace() points out of
    the body: the skin is found on the way back, from reach mm outside the place to reach mm inside it.
    """

    def __init__(self, field, frame):
        self.field, self.frame = field, frame

    def ellipsoid(self, center, radii, blend=20.0, yaw=0, pitch=0, roll=0, cut=False, side=0):
        yaw, pitch, roll = angles(rotation(yaw, pitch, roll) @ self.frame.rows)
        s = self.frame.scale
        self.field.ellipsoid(self.frame(center), s * np.asarray(radii, float), s * blend, yaw, pitch, roll, cut, side)
        return self

    def bump(self, center, radii, height, yaw=0, pitch=0, roll=0, side=0):
        yaw, pitch, roll = angles(rotation(yaw, pitch, roll) @ self.frame.rows)
        s = self.frame.scale
        self.field.bump(self.frame(center), s * np.asarray(radii, float), s * height, yaw, pitch, roll, side)
        return self

    def tube(self, points, radii, blend=20.0, flat=None, flat_axis=(0, 1, 0), cut=False, side=0):
        s = self.frame.scale
        flat = None if flat is None else s * np.asarray(flat, float)
        axis = self.frame.turn(flat_axis)
        self.field.tube(self.frame(points), s * np.asarray(radii, float), s * blend, flat, axis, cut, side)
        return self

    def sweep(self, points, sections, blend=20.0, sideways=(0, 1, 0), cut=False, side=0):
        s = self.frame.scale
        sections = np.asarray(sections, float) * [s, s, s, 1]
        self.field.sweep(self.frame(points), sections, s * blend, self.frame.turn(sideways), cut, side)
        return self

    def sheet(self, grid, thickness, blend=20.0, cut=False, side=0, **more):
        s = self.frame.scale
        self.field.sheet(self.frame(grid), s * np.asarray(thickness, float), s * blend, cut, side, **more)
        return self

    def crease(self, points, width, depth, side=0, sharp=0.0):
        s = self.frame.scale
        self.field.crease(self.frame(points), s * np.asarray(width, float), s * np.asarray(depth, float), side, sharp)
        return self

    def edge(self, point, direction, reach=400.0):
        s = self.frame.scale
        return self.frame.back(self.field.edge(self.frame(point), self.frame.turn(direction), s * reach))

    def trace(self, points, direction, sink=0.0, reach=400.0):
        s = self.frame.scale
        path = self.field.trace(self.frame(points), self.frame.turn(direction), s * sink, s * reach)
        return self.frame.back(path)

    def normal(self, points):
        """The direction in which the skin looks near each point, in the frame's own axes."""
        return self.field.normal(self.frame(points)) @ self.frame.rows.T

    def volume(self, stored, step, grow=0.0, blend=20.0, cut=False, side=1):
        """A stored bone, turned into the animal's axes and sampled there every step mm.

        With side=1 the grid is read as it is, with side=0 it is mirrored to the other side as well.
        """
        grid, origin = laid(stored, self.frame, step)
        s = self.frame.scale
        self.field.volume(grid, origin, step, s * grow, s * blend, cut, side)
        return self


def laid(stored, frame, step):
    """A stored distance grid sampled afresh along the animal's axes. Returns the grid in mm and its lowest corner.

    The left half of a bone comes back whole. If the kit mirrored it, both copies would meet in a swollen seam.
    """
    distance, origin, spacing = stored["distance"], stored["origin"], stored["spacing"]
    size = (np.array(distance.shape) - 1) * spacing
    corners = frame(origin + size * np.array(np.meshgrid([0, 1], [0, 1], [0, 1], indexing="ij")).reshape(3, -1).T)
    low, high = corners.min(0), corners.max(0)
    half = stored.get("half")
    if half:
        low[1] = 0
    shape = np.ceil((high - low) / step).astype(int) + 1
    smooth = ndimage.spline_filter(distance.astype(np.float32), order=3, output=np.float32)
    out = np.empty(shape, np.float32)
    y, z = np.meshgrid(low[1] + step * np.arange(shape[1]), low[2] + step * np.arange(shape[2]), indexing="ij")
    for i in range(shape[0]):
        points = np.stack([np.full_like(y, low[0] + i * step), y, z], -1)
        at = (frame.back(points) - origin) / spacing
        inside = np.clip(at, 0, np.array(distance.shape) - 1)
        out[i] = ndimage.map_coordinates(smooth, np.moveaxis(inside, -1, 0), order=3, prefilter=False, mode="nearest")
        out[i] += np.linalg.norm(at - inside, axis=-1) * spacing
    if half:
        out = np.concatenate([out[:, :0:-1], out], axis=1)
        low[1] = -step * (shape[1] - 1)
    return out * frame.scale, low
