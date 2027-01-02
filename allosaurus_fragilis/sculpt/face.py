"""Eyes with lids, brows, nostrils and ears, all in the frame of the head."""

import numpy as np

from adult import SIDES, SPEC, head_frame
from sculptkit import parts
from sculptkit.eyes import Eye

#: Rings of vertices from the front of an eyeball to its back, and vertices in each.
BALL = 30, 56


def brow_scales(name):
    """Two uneven rows of thick, humped scales over the eye, not the same on both sides: the place of each before it is
    laid on the skin, half its length, half its width and its height, its turn in degrees, and the skin's direction."""
    c, made = SPEC["brow"], []
    rng = np.random.default_rng(c["seed"][name])
    for row in c["rows"]:
        line = np.array(row["line"], float)
        at = np.linspace(0, len(line) - 1, row["count"]) + rng.normal(0, 0.05, row["count"])
        for place in np.column_stack([np.interp(at, np.arange(len(line)), line[:, k]) for k in range(3)]):
            size = np.array(row["size"], float) * rng.uniform(0.75, 1.2, 3)
            made.append((place, size, rng.uniform(-25, 25), row["out"]))
    return made


def _brow(h):
    """Lay the humped scales over the eyes on the skin. The places of a row are all found before its first scale lies."""
    for side, name in SIDES:
        made = brow_scales(name)
        for out in dict.fromkeys(tuple(row[3]) for row in made):
            own = [row for row in made if tuple(row[3]) == out]
            places = h.trace(np.array([row[0] for row in own]), out, reach=40)
            for place, (_, (long, broad, high), yaw, _) in zip(places, own):
                h.bump(place, (long, broad, broad), high, yaw=yaw, side=side)


def _nostrils(h):
    """An opening with a soft raised rim behind and above, and the passage behind it."""
    c = SPEC["nostril"]
    center, rise = np.array(c["center"], float), np.deg2rad(c["rises"])
    long, out = np.array([-np.cos(rise), 0, np.sin(rise)]), np.array(c["out"], float) / np.linalg.norm(c["out"])
    up = np.cross(long, out) * -1
    turn = np.linspace(0, 2 * np.pi, 33)
    a, b = np.cos(turn) * (c["length"] / 2 + 1), np.sin(turn) * (c["height"] / 2 + 1)
    ring = h.trace(center + a[:, None] * long + b[:, None] * up, out, reach=40)
    thick = c["rim"] * np.clip(0.55 + 0.45 * np.cos(turn - np.deg2rad(c["rim_highest"])), 0.1, 1)
    h.tube(ring - 0.6 * thick[:, None] * out, 1.6 * thick, 4)
    middle = h.trace([center], out, reach=40)[0]
    path = np.array([middle + 14 * out, middle - 2 * out, middle - 11 * out + 6 * long, middle - 18 * out + 22 * long])
    h.tube(
        path,
        np.array([0.5, 0.46, 0.34, 0.12]) * c["height"],
        3,
        flat=np.array([0.5, 0.5, 0.36, 0.14]) * c["length"],
        flat_axis=long,
        cut=True,
    )


def _ears(h):
    """An opening without a flap, a soft rim above and before it, and the drum at its bottom."""
    c = SPEC["ear"]
    out = np.array(c["out"], float) / np.linalg.norm(c["out"])
    middle = h.trace([c["center"]], out, reach=60)[0]
    a = np.linspace(-0.15 * np.pi, 0.8 * np.pi, 15)
    rim = middle + np.column_stack([0.68 * c["width"] * np.cos(a), 0 * a, 0.62 * c["height"] * np.sin(a)])
    fade = np.sin(np.linspace(0.12, np.pi - 0.12, len(a))) ** 0.5
    h.tube(h.trace(rim, out, reach=40) - (c["rim"] * (1.6 - fade))[:, None] * out, 1.6 * c["rim"] * fade, 5)
    h.ellipsoid(
        middle + 0.15 * c["deep"] * out, (0.5 * c["width"], 1.15 * c["deep"], 0.5 * c["height"]), 3, pitch=8, cut=True
    )


def add(f):
    """Lay the parts of the face on the field, lids last."""
    h = head_frame().on(f)
    _nostrils(h)
    _ears(h)
    _brow(h)
    c = SPEC["eye"]
    eye = Eye(c)
    eye.lids(h)
    for side, name in SIDES:
        eye.folds(h, c["folds"], np.random.default_rng(c["seed"][name]), side)


def eyes():
    """Both eyeballs as one mesh in mm of the animal."""
    c, frame, made = SPEC["eye"], head_frame(), []
    for side in (1, -1):
        center, axis = (np.array(c[name], float) * (1, side, 1) for name in ("center", "axis"))
        v, t, _ = parts.eyeball(frame(center), c["diameter"] / 2, frame.turn(axis), c["cornea"], c["bulge"], *BALL)
        made.append((v, t))
    return parts.joined(*made)
