"""Hands and feet of the left side, each in its own level frame.

x runs forward along the middle toe with 0 at the front of its hoof, y outward and z up from the ground, all in mm.
"""

import numpy as np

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


def _column(h, rows, blend=50):
    """The leg standing on its pad, from upright rows: height, middle in x and y, half width, back, front, squareness.

    An eighth number turns the section outward, in degrees.
    """
    rows = np.array([(*row, 0.0)[:8] for row in rows], float)
    turn = np.deg2rad(rows[:, 7])
    h.sweep(
        rows[:, [1, 2, 0]], rows[:, 3:7], blend=blend, sideways=np.column_stack([-np.sin(turn), np.cos(turn), 0 * turn])
    )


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
    """One hoof: a low broad wedge whose upper face slopes down to a worn round front edge, or a blunt block."""
    f = Field(grain=2.0)
    h = frame.on(f)
    long, high, half = digit["length"], digit["height"], digit["width"] / 2
    ahead = np.array([1.30, 1.00, 0.76, 0.50, 0.27, 0.11, 0.03, 0.0])  # Share of the length behind the tip.
    low = np.array([1.04, 0.98, 0.88, 0.75, 0.60, 0.46, 0.34, 0.22])
    blunt = np.array([1.04, 1.00, 0.98, 0.95, 0.90, 0.80, 0.64, 0.42])
    top = (low + digit["blunt"] * (blunt - low)) * high
    wide = half * np.array([0.84, 0.92, 0.99, 1.0, 0.92, 0.74, 0.52, 0.30])
    path = [_along(digit, long * a, 6) for a in ahead]
    sections = np.column_stack([wide, top - 6, np.full(8, 16.0), [2.6, 2.6, 2.7, 2.7, 2.6, 2.5, 2.4, 2.3]])
    h.sweep(path, sections, blend=0, sideways=_across(digit))
    f.floor(0.5, blend=11)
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


def hind(h):
    """The hind foot: four hoofed toes in front of one thick round pad that carries the weight."""
    c = SPEC["hind_foot"]
    rng = np.random.default_rng(7)
    _column(h, c["column"])
    for digit in c["digits"].values():
        _toe(h, digit, blend=32)
    # The heel bulges over its edge under the load.
    h.bump((-540, 8, 52), (40, 190, 46), 7)
    rings(h, rng, _middle(c["column"], 180, 330), (24, 46), 5, 190, (8, 13), (4, 9), sag=9)
    rings(h, rng, _middle(c["column"], 120, 300), (34, 60), 180, 120, (8, 12), (3, 6))


def hand(h):
    """The hand: a steep arch of five fingers. The inner three have hooves, the outer two end in small knobs."""
    c = SPEC["hand"]
    rng = np.random.default_rng(11)
    _column(h, c["column"])
    h.ellipsoid(*c["web"], blend=60)  # Flesh fills the arch of the hand bones and joins the fingers.
    for digit in c["digits"].values():
        _toe(h, digit, blend=34)
    h.ellipsoid(*c["outer_edge"], blend=70)  # Between the wrist and the fifth finger.
    for path, radii in c["knobs"].values():
        h.tube(path, radii, blend=48)
    rings(h, rng, _middle(c["column"], 205, 330), (28, 46), 0, 190, (11, 17), (3, 7), sag=7, wave=0.2, sharp=0.15)
    rings(h, rng, _middle(c["column"], 110, 300), (30, 56), 180, 120, (9, 14), (3, 6), wave=0.2, sharp=0.15)


def hooves(frame, part):
    return {name: hoof(frame, digit) for name, digit in SPEC[part]["digits"].items()}
