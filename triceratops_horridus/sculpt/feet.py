"""Hands and feet, each in its own level frame. Pads, toes and hooves are the same on both sides, the skin on them is not.

x runs forward along the middle toe with 0 at the front of its hoof, y outward and z up from the ground, all in mm.
"""

import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d

from folds import rings
from sculptkit.field import Field
from spec import SPEC


def _along(digit, back, z=0.0, out=0.0):
    """A place a distance behind the tip of a digit, moved out by out and up to z."""
    a = np.deg2rad(digit["turn"])
    ahead, across = np.array((np.cos(a), np.sin(a))), np.array((-np.sin(a), np.cos(a)))
    return np.array([*(np.array(digit["tip"], float) - back * ahead + out * across), z])


def _across(digit):
    a = np.deg2rad(digit["turn"])
    return (-np.sin(a), np.cos(a), 0)


def _column(h, rows, blend=50, spacing=8.0):
    """The leg standing on its pad, from level sections: height, middle in x and y, half width, back, front, squareness.

    An eighth number turns the section outward, in degrees. A sweep would fold where its wide sections meet in the bend
    above the pad. So the distances are worked out here on a grid, level by level.
    """
    rows = np.array([(*row, 0.0)[:8] for row in rows], float)
    reach = rows[:, 3:6].max() + 60
    low = np.array([*(rows[:, 1:3].min(0) - reach), rows[0, 0]])
    count = np.ceil(([*(rows[:, 1:3].max(0) + reach), rows[-1, 0]] - low) / spacing).astype(int) + 1
    x, y, z = (low[i] + spacing * np.arange(count[i]) for i in range(3))
    level = gaussian_filter1d(PchipInterpolator(rows[:, 0], rows[:, 1:])(z), 14 / spacing, axis=0, mode="nearest")
    middle_x, middle_y, half, back, front, square, turn = level.T
    x, y = (x[:, None, None] - middle_x), (y[None, :, None] - middle_y)
    cos, sin = np.cos(np.deg2rad(turn)), np.sin(np.deg2rad(turn))
    ahead, aside = x * cos + y * sin, y * cos - x * sin
    long = np.where(ahead > 0, front, back)
    out = ((np.abs(ahead) / long) ** square + (np.abs(aside) / half) ** square) ** (1 / square)
    d = np.maximum(np.hypot(ahead, aside) * (1 - 1 / np.maximum(out, 1e-3)), -np.minimum(half, 90))
    steep = np.sqrt(sum(g * g for g in np.gradient(d, spacing)))
    d = np.maximum(d / np.maximum(steep, 0.6), z - rows[-1, 0]).astype(np.float32)
    h.volume({"distance": d, "origin": low, "spacing": spacing}, spacing, blend=blend, side=0)


def _toe(h, digit, blend):
    """The flesh of a toe: free only just behind its hoof, then rising over the bones and sinking into the instep."""
    long, high, half, reach = digit["length"], digit["height"], digit["width"] / 2, digit["reach"]
    back = np.array([250, 190, 135, 85, 42, 12, -16.0]) * reach  # Distance behind the edge of the skin on the hoof.
    top = high + np.array([92, 98, 80, 56, 34, 17, 3.0]) * reach * digit["rise"]
    wide = half * np.array([0.50, 0.70, 0.82, 0.92, 0.98, 1.03, 0.97])
    path = [_along(digit, long + b, 14) for b in back]
    sections = np.column_stack([wide, top - 14, np.full(7, 40.0), [2.0, 2.0, 2.0, 2.1, 2.2, 2.4, 2.6]])
    h.sweep(path, sections, blend=blend, sideways=_across(digit))


def hoof(frame, digit):
    """One hoof: a wedge with a worn, round front edge. Its height at each distance behind the tip just covers the bone."""
    f = Field(grain=0.6)
    h = frame.on(f)
    long, high, half = digit["length"], digit["height"], digit["width"] / 2
    ahead = np.array([1.30, 1.00, 0.76, 0.50, 0.27, 0.11, 0.05, 0.02, 0.0])  # Share of the length behind the tip.
    top = np.interp(long * ahead, *np.array(digit["tops"], float).T)
    wide = half * np.array([0.84, 0.92, 0.99, 1.0, 0.92, 0.74, 0.58, 0.45, 0.30])
    square = [3.2, 3.2, 3.3, 3.3, 3.2, 3.0, 2.8, 2.6, 2.4]
    path = [_along(digit, long * a, 6) for a in ahead]
    h.sweep(path, np.column_stack([wide, top - 6, np.full(9, 16.0), square]), blend=0, sideways=_across(digit))
    # Behind the edge of the skin the hoof leaves the ground inside the pad, so that only the pad shows from below.
    path = [_along(digit, long * a, -30) for a in (1.5, 1.1, 0.93)]
    h.sweep(path, [(half + 12, up, 20, 6) for up in (50, 37, 20)], blend=2, sideways=_across(digit), cut=True)
    f.floor(0.5, blend=13)
    corners = frame(
        [
            _along(digit, long * a, z, out)
            for a in (-0.1, 1.45)
            for z in (-5, high + 12)
            for out in (-half - 8, half + 8)
        ]
    )
    return f, corners.min(0), corners.max(0)


def _middle(rows, low, high):
    """The center line of a column between two heights."""
    rows = np.asarray(rows, float)
    z = np.linspace(low, high, 6)
    return np.column_stack([np.interp(z, rows[:, 0], rows[:, 1]), np.interp(z, rows[:, 0], rows[:, 2]), z])


def _folds(h, c, seed):
    """The skin over the ankle or the wrist lies in short folds that meet nowhere in a ring, on each side in its own way."""
    for side in (1, -1):
        rng = np.random.default_rng(seed + side)
        for part in c["folds"].values():
            more = {name: part[name] for name in ("spacing", "middle", "span", "width", "depth", "sag")}
            path = _middle(c["column"], part["from"], part["to"])
            rings(h, rng, path, pieces=(2,), apart=(0.5, 0.95), wave=0.22, sharp=0.35, side=side, **more)


def _slack(h, rng, side, center, radii, height):
    """A pad bulges under its load, a little more on one foot than on the other."""
    center = np.array(center, float) + rng.normal(0, 5, 3) * (1, 1, 0.5)
    h.bump(center, radii, height * rng.uniform(0.75, 1.2), side=side)


def hind(h):
    """The hind foot: four hoofed toes in front of one thick round pad that carries the weight."""
    c = SPEC["hind_foot"]
    _column(h, c["column"])
    # The pad stands back from the first toe, whose hoof would vanish in it.
    h.ellipsoid(**c["hollow"], cut=True)
    for digit in c["digits"].values():
        _toe(h, digit, blend=32)
    for side in (1, -1):
        rng = np.random.default_rng(40 + side)
        _slack(h, rng, side, **c["heel"])  # The heel bulges over its edge under the load.
        for place in ((-470, 214, 40), (-300, 236, 36), (-430, -196, 38)):
            _slack(h, rng, side, place, (90, 44, 34), 5)
    _folds(h, c, 7)


def hand(h):
    """The hand: a steep arch of five fingers. The inner three have hooves, the outer two end in small knobs."""
    c = SPEC["hand"]
    _column(h, c["column"])
    h.ellipsoid(*c["web"], blend=60)  # Flesh fills the arch of the hand bones and joins the fingers.
    h.ellipsoid(**c["hollow"], cut=True)  # The thumb stands apart from the next finger.
    for digit in c["digits"].values():
        _toe(h, digit, blend=30)
    h.ellipsoid(*c["outer_edge"], blend=70)  # Between the wrist and the fifth finger.
    for path, radii in c["knobs"].values():
        h.tube(path, radii, blend=48)
    for side in (1, -1):
        rng = np.random.default_rng(60 + side)
        for place in ((-400, -40, 40), (-330, 120, 44), (-370, -150, 38)):
            _slack(h, rng, side, place, (60, 60, 34), 5)
    _folds(h, c, 11)


def hooves(frame, part):
    return {name: hoof(frame, digit) for name, digit in SPEC[part]["digits"].items()}
