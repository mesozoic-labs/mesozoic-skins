"""A mouth that opens: the cut between the lips, the hollow behind it, and how the skin goes with the jaw.

An animal is sculpted with its mouth closed, and its lips touch. A mesh laid on it would grow together there. So the
mesh is laid on the animal with its mouth wide open, and each of its vertices is then carried back to where it lies when
the mouth is closed. The cut runs along the lips to the corner of the mouth. Behind the corner the skin stretches.

The mouth is described in the frame of the head, in mm: x forward, y to the left and z up. It is the same on both
sides. Opened and skin() lay it into the animal. Their points are places of the animal in mm.
"""

import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter, map_coordinates

from . import mesh, surface
from .field import Field
from .surface import step


def turned(points, hinge, angle):
    """Places of the lower jaw when the mouth is opened by angle degrees. angle may differ by point."""
    away, a = np.asarray(points, float) - hinge, -np.deg2rad(angle)
    x, y, z = np.moveaxis(away, -1, 0)
    return np.stack([x * np.cos(a) - z * np.sin(a), y, x * np.sin(a) + z * np.cos(a)], -1) + hinge


class Mouth:
    """The mouth as maps of x and y. c is the section of the animal's numbers that describes it:

    roof and floor: cross sections of the hollow, each an x and pairs of y and height, from the midline outward. In
        front of the first one and behind the last the hollow goes on as it is there. For lips that close in front, both
        need a section at the front end of the lips, at the same height.
    lower_lip_from: the x from which backward the sections of the floor run on to the edge of the lower lip. Those of
        the roof do from the front end of the lips.
    rim: x and y of the line on which the hollow ends behind the corner of the mouth, from there to the midline.
    corner: over how many mm in front of that line the lips come apart. They begin to part on it.
    cheek: rows of x, height of the middle of the soft cheek, and how far it reaches up and down from there. Over that
        height the skin behind the corner goes less and less with the jaw.
    throat: the x behind which nothing goes with the jaw, and the one in front of which all does.
    """

    def __init__(self, c, lip, hinge, start, spacing, count, slit, free=None):
        """lip is the line where the lips meet, x, y and z from the front end to the corner. hinge is the middle between
        the joints of the jaw. The maps have count points in x and y, spacing mm apart, from start on. Its y is 0: they
        hold the left half of the mouth. spacing also rounds roof and floor, so another one gives a slightly different
        mouth. slit is half the width of the gap between the closed lips. free(points) tells how free the skin is to
        move, 0 where something holds it.
        """
        self.c, self.lip, self.hinge, self.free = c, np.asarray(lip, float), np.asarray(hinge, float), free
        self.start, self.spacing, self.count = start, spacing, count
        roof, floor = self._heights(c["roof"], self.lip[0, 0]), self._heights(c["floor"], c["lower_lip_from"])
        x, y = self._axes()
        places = np.stack(np.meshgrid(x, y, indexing="ij"), -1).reshape(-1, 2)
        beside = self.lip[-1, 0], 2 * y[-1]  # Far outside the maps.
        rim = np.array([beside, self.lip[-1, :2], *c["rim"]], float)
        inside = surface.from_segments(places, rim[:-1], rim[1:])[0].min(1).reshape(count)
        inside *= np.sign(x[:, None] - np.interp(y, rim[::-1, 1], rim[::-1, 0]) + 1e-6)
        middle = (roof + floor) / 2
        half = np.minimum(np.maximum((roof - floor) / 2, slit), 0.7 * inside)
        # How far inside its border the mouth is, height and half width of the cut, and how steep it is in x and in y.
        self.maps = [m.astype(np.float32) for m in (inside, middle, half, *np.gradient(middle, *spacing))]

    def _axes(self):
        return (self.start[i] + self.spacing[i] * np.arange(self.count[i]) for i in range(2))

    def _end(self, x):
        """Where the cut ends on the outside, y and z: on the line of the lips, and behind them on the rim of the
        hollow, at the height where the skin of the cheek goes half the way of the jaw."""
        lip, rim = self.lip, np.array([self.lip[-1, :2], *self.c["rim"]], float)
        if x > lip[-1, 0]:
            return np.interp(x, lip[::-1, 0], lip[::-1, 1]), np.interp(x, lip[::-1, 0], lip[::-1, 2])
        return np.interp(x, rim[::-1, 0], rim[::-1, 1]), self._cheek(x)[0]

    def _cheek(self, x):
        """Behind the corner of the mouth: the height of the middle of the soft cheek, and its reach up and down."""
        rows = np.array(sorted(self.c["cheek"]), float)
        return [np.interp(x, rows[:, 0], rows[:, k]) for k in (1, 2, 3)]

    def _heights(self, rows, lips):
        """The roof or the floor as a map. From x = lips backward each section runs on to the end of the cut."""
        x, y = self._axes()
        at, out = [], []
        for place, line in sorted(rows):
            end = self._end(place)
            if place > lips or end[0] <= line[-1][0]:  # The section ends before the lips. It goes on level.
                end = line[-1][0] + 0.2 * self.spacing[0], line[-1][1]
            line = [*line, end]
            a, b = np.array(line, float).T
            at.append(place)
            out.append(PchipInterpolator(a, b)(np.clip(y, a[0], a[-1])))
        heights = PchipInterpolator(at, out)(np.clip(x, at[0], at[-1]))
        both = np.concatenate([heights[:, :0:-1], heights], axis=1)
        return gaussian_filter(both, (1.2, 1.0), mode="nearest")[:, self.count[1] - 1 :]

    def _at(self, points, count=5):
        """The first count values of the maps at places."""
        at = [
            (points[:, 0] - self.start[0]) / self.spacing[0],
            (np.abs(points[:, 1]) - self.start[1]) / self.spacing[1],
        ]
        return [map_coordinates(m, at, order=1, mode="nearest") for m in self.maps[:count]]

    def middle(self, points):
        """The height of the cut between the jaws over or under places."""
        return self._at(points, 2)[1]

    def _parted(self, inside, x):
        """How much farther the lower lip goes than the upper one, and the share that fades out at the throat."""
        u = np.clip(inside / self.c["corner"], 0, 1)
        fades = step(x, *self.c["throat"])
        return u * (2 - u) * fades, fades

    def share(self, points):
        """How much each place of the closed mouth goes with the jaw, from 0 to 1.

        All that lies above the cut stays with the skull, and all below goes with the jaw. Toward the corner of the
        mouth both become alike. Behind it the share changes evenly over the height of the cheek.
        """
        inside, middle = self._at(points, 2)
        parted, fades = self._parted(inside, points[:, 0])
        up, (_, above, below) = points[:, 2] - middle, self._cheek(points[:, 0])
        cheek = np.sin(0.5 * np.pi * np.clip(np.where(up > 0, up / above, -up / below), 0, 1))
        out = 0.5 * fades - 0.5 * np.sign(up) * (parted + (fades - parted) * cheek)
        return out * self.free(points) if self.free else out

    def closed(self, p, angle):
        """The places of the closed mouth that the jaw carries to p when it opens by angle, their shares in the jaw, and
        how deep in mm each lies in the hollow of the open mouth. In the open gap these are places on the cut."""
        still, whole = self.share(p) <= 0, self.share(turned(p, self.hinge, -angle)) >= 1
        moved = np.where(whole, 1.0, 0.0)
        rest = np.flatnonzero(~still & ~whole)
        low, high, q = np.zeros(len(rest)), np.ones(len(rest)), p[rest]
        for _ in range(15):  # With a larger share the place comes from higher up, where the share is smaller.
            middle = (low + high) / 2
            less = self.share(turned(q, self.hinge, -angle * middle)) < middle
            low, high = np.where(less, low, middle), np.where(less, middle, high)
        moved[rest] = (low + high) / 2
        q = turned(p, self.hinge, -angle * moved)
        return q, moved, self._hollow(q, moved, angle)

    def _hollow(self, q, moved, angle):
        inside, middle, half, along, across = self._at(q)
        flat = 1 / np.sqrt(1 + along**2 + across**2)
        up, off = q[:, 2] - middle, q - self.hinge
        parted, fades = self._parted(inside, q[:, 0])
        # How far a place in the gap lies below the upper lip, and how far the whole turn of the jaw opens the cut.
        lower = np.clip(moved - 0.5 * (fades - parted), 0, parted)
        reach = np.deg2rad(angle) * np.abs(off[:, 0] + along * off[:, 2]) * flat
        return np.minimum((half - up) * flat + lower * reach, (half + up) * flat + (parted - lower) * reach)


class Opened:
    """The field of an animal with its mouth open by angle degrees. The mesh is laid on it.

    frame is that of the head. Outside the box, two corners in that frame, the jaw moves nothing, whether the mouth is
    open or closed. soft is how round the edges of the lips are, in mm.
    """

    def __init__(self, field, mouth, frame, angle, box, soft):
        self.field, self.mouth, self.frame, self.angle, self.grain = field, mouth, frame, angle, field.grain
        self.box, self.soft = np.asarray(box, float), soft

    def closed(self, points):
        """Where each place lies when the mouth is closed, how much it goes with the jaw, and its distance to lips, roof
        and floor of the mouth: positive in the hollow, negative in the flesh, and -inf far from the jaw.
        """
        points = np.asarray(points, float)
        places, moved, hollow = points.copy(), np.zeros(len(points)), np.full(len(points), -np.inf)
        local = self.frame.back(points)
        near = np.flatnonzero(((local > self.box[0]) & (local < self.box[1])).all(1))
        q, moved[near], hollow[near] = self.mouth.closed(local[near], self.angle)
        some = moved[near] > 0
        places[near[some]] = self.frame(q[some])
        return places, moved, hollow

    def __call__(self, points):
        places, _, hollow = self.closed(points)
        out = self.field(places)
        near = np.flatnonzero(np.isfinite(hollow))
        a, b = out[near], hollow[near]
        out[near] = np.maximum(a, b) + np.maximum(self.soft - np.abs(a - b), 0) ** 2 / (4 * self.soft)
        return out

    # Four samples around each place, as for every other field.
    gradient = Field.gradient


def skin(wide, boxes, size, error, shortest, over, lining, say):
    """The hide and the lining of the mouth as meshes of the closed animal, and how much each vertex goes with the jaw.

    wide is the Opened animal. boxes, size, error and shortest are for mesh.carve(), but size and error get two things:
    the places in the closed mouth, and how deep they lie in the hollow. over(places, moved) says how many mm the hide
    runs in over the lips, and lining is the size and the error of the triangles of the lining.
    """

    def closed(function):
        def of(points):
            places, _, hollow = wide.closed(points)
            return function(places, hollow)

        return of

    v, f = mesh.carve(wide, boxes, closed(size), closed(error), shortest, say=say)
    places, moved, hollow = wide.closed(v)
    v, f, inside = mesh.cut(v, f, hollow - wide.field(places) - over(places, moved))
    v, share, _ = wide.closed(v)
    share = share.astype(np.float32)
    for own in (False, True):  # Neither part has islands in the other.
        rest = inside if own else ~inside
        _, piece = surface.pieces(f[rest], len(v))
        inside[np.flatnonzero(rest)[piece[f[rest, 0]] != np.bincount(piece[f[rest, 0]]).argmax()]] = not own
    made, shares = {}, {}
    for name, own in (("hide", ~inside), ("mouth", inside)):
        used = np.isin(np.arange(len(v)), f[own])
        made[name], shares[name] = (v[used], (np.cumsum(used) - 1)[f[own]]), share[used]
    v, f = made["hide"]
    made["hide"] = mesh.unfold(v, f), f
    v, f, shares["mouth"] = mesh.thin(*made["mouth"], *lining, shares["mouth"])
    made["mouth"] = v, f
    return made, shares
