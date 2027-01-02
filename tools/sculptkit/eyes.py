"""An eye between its lids, sculpted into the skin of a head. parts.eyeball() makes the ball that lies in it.

It suits a ball that about fills its socket. All numbers are in mm and in the frame of the head, for the left eye.
"""

import numpy as np


class Eye:
    """An eyeball under thick lids.

    c gives the center and diameter of the ball, the direction in which it looks (axis), the length and height of the
    opening between the edges of the lids, by how many degrees its front corner is raised (slant), and how thick the
    skin over the front of the ball is (lid). The opening runs along ahead, its height along up, and out is where the
    eye looks. How deep the lids are cut follows size, which is 1 for a ball of 50 mm.

    The edges of the lids are round, so less shows of the ball: 35 x 24 mm of one of 50 mm in an opening of 45 x 36.
    With a slant of 0 the front corner lies lower than the rear one by a tenth of the length. 6 makes them level. The
    eye has to look out about square to the skin of the head. At 45 degrees to it a pit stays open in the front corner.
    """

    def __init__(self, c):
        self.center, self.radius = np.array(c["center"], float), c["diameter"] / 2
        self.opening, self.skin, self.size = c["opening"], c["lid"], c["diameter"] / 50
        axis = np.array(c["axis"], float)
        self.out = axis / np.linalg.norm(axis)
        ahead = np.cross(self.out, (0, 0, 1))
        ahead /= np.linalg.norm(ahead)
        up, slant = np.cross(ahead, self.out), np.deg2rad(c["slant"])
        self.ahead, self.up = np.cos(slant) * ahead + np.sin(slant) * up, np.cos(slant) * up - np.sin(slant) * ahead

    def place(self, a, b, height):
        """Places over the ball: a forward and b up from the line of sight, and so high over the ball."""
        r = self.radius + height
        a, b = np.broadcast_arrays(np.asarray(a, float), np.asarray(b, float))
        far = np.hypot(a, b)
        # Beside the eyeball the lids run out onto the face.
        deep = np.where(far < 0.8 * r, np.sqrt(np.maximum(r * r - far * far, 0)), 0.6 * r - 0.75 * (far - 0.8 * r))
        return self.center + a[..., None] * self.ahead + b[..., None] * self.up + deep[..., None] * self.out

    def lid(self, share, sign):
        """The edge of the upper (1) or lower (-1) lid as a and b, from the front corner at 1 to the rear one at -1."""
        wide, high = self.opening
        curve = np.clip(1 - np.abs(share) ** (2.2 if sign > 0 else 2.5), 0, 1)
        return share * wide / 2, sign * high / 2 * curve * (0.92 if sign > 0 else 1.0) - 0.05 * wide * share

    def lids(self, h):
        """Lay the lids over the ball and open them, on both sides of the head. h is the field in the head's frame."""
        r, k, (wide, high) = self.radius, self.size, self.opening
        yaw = np.rad2deg(np.arctan2(self.out[1], self.out[0]))
        around = (r + self.skin + 3 * k, r + 9 * k, r + 8 * k)
        h.ellipsoid(self.place(0, 0, -r - 3 * k), around, blend=12 * k, yaw=yaw)
        # The thick skin sinks to a thin lid round the opening, so that the brow begins behind a fold.
        s = np.linspace(-0.9, 0.9, 21)
        line = self.place(s * (wide / 2 + 5.5 * k), -0.05 * wide * s, 19.4 * k)
        tall = np.maximum((high / 2 + 6 * k) * np.clip(1 - np.abs(s) ** 2.6, 0, 1), 2.5 * k)
        h.tube(line, 14.2 * k * (1 - np.abs(s) ** 5), blend=7 * k, flat=tall, flat_axis=self.up, cut=True)
        s = np.linspace(-0.95, 0.95, 21)
        top, low = self.lid(s, 1)[1], self.lid(s, -1)[1]
        line, tall = self.place(s * wide / 2, (top + low) / 2, 3.6 * k), np.maximum((top - low) / 2, 0.8 * k)
        deep = k * (2 + 7 * (1 - np.abs(s) ** 1.7))  # So shallow that the lids lie on the eyeball all round.
        h.tube(line, deep, blend=2.2 * k, flat=tall, flat_axis=self.up, cut=True)
        # The third lid in the front corner.
        h.ellipsoid(self.place(0.47 * wide, -0.025 * wide, -1.8 * k), np.array((4.6, 3.6, 3.4)) * k, blend=3 * k)

    def folds(self, h, rows, rng, side):
        """Folds along the lids on one side (1 left, -1 right, 0 both), a little uneven by the random numbers of rng.

        A row says whether a fold runs above (1) or below (-1), how far from the opening, from where to where as in
        lid(), and its half width and depth. If one side follows the other, h has to be a folding.Unfolded, or the
        second one gets deeper folds.
        """
        for sign, gap, start, end, width, depth in rows:
            t = np.linspace(start, end, 9)
            a, b = self.lid(np.clip(t, -1, 1), sign)
            a = a + (t - np.clip(t, -1, 1)) * self.opening[0] / 2
            b = b + sign * gap * (1 - 0.35 * t**2 + rng.normal(0, 0.10) * t + rng.normal(0, 0.10) * np.sin(3 * t))
            path = h.trace(self.place(a, b, -10 * self.size), self.out, reach=60 * self.size)
            h.crease(path, width, depth * np.sin(np.linspace(0.15, np.pi - 0.1, 9)) ** 0.6, side, sharp=0.35)
