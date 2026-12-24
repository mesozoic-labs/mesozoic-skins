"""Folds of thick skin: wavering grooves round a limb, a neck or a tail, never two alike."""

import numpy as np

from spec import SPEC


def fold(
    h,
    rng,
    center,
    middle,
    span,
    width,
    depth,
    slope=0.0,
    sag=0.0,
    reach=500.0,
    axis=(0, 0, 1),
    front=(1, 0, 0),
    side=0,
    sharp=0.3,
    wave=0.4,
):
    """One fold round a part, deepest near its middle and fading out at both ends.

    Angles in degrees round the axis: 0 is the front, 90 the outside, 180 the back, 270 the inside. slope is the rise
    in mm from one end to the other, sag how far the middle hangs below the ends, wave how much the line wavers.
    """
    axis = np.asarray(axis, float)
    axis = axis / np.linalg.norm(axis)
    front = np.asarray(front, float) - np.dot(front, axis) * axis
    front /= np.linalg.norm(front)
    outside = np.cross(axis, front)
    middle, span = middle + rng.normal(0, 0.06 * span), span * rng.uniform(0.75, 1.15)
    turn = np.linspace(-0.5, 0.5, 7)
    heights = slope * turn + sag * (4 * turn**2 - 1) + rng.normal(0, wave * np.max(width), 7)
    points = [
        h.edge(center + z * axis, np.cos(a) * front + np.sin(a) * outside, reach)
        for a, z in zip(np.deg2rad(middle + span * turn), heights)
    ]
    fade = np.array([0, 0.6, 0.9, 1, 0.85, 0.5, 0])
    if rng.random() < 0.5:
        fade = np.array([0, 0.45, 0.75, 1, 0.95, 0.7, 0])
    h.crease(
        np.array(points),
        width * rng.uniform(0.8, 1.2) * np.array([0.6, 0.85, 1, 1, 1, 0.85, 0.6]),
        depth * rng.uniform(0.6, 1.15) * fade,
        side,
        sharp,
    )


def rings(h, rng, path, spacing, middle, span, width, depth, fades=None, **more):
    """Many folds along a part whose center line is path, at uneven distances and broken into pieces round the part.

    spacing, width and depth are ranges in mm, middle and span angles in degrees as for fold. fades tells where along
    the path in mm the folds begin to fade and where they are gone.
    """
    path = np.asarray(path, float)
    way = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))])
    at = rng.uniform(0, spacing[0])
    while at < way[-1]:
        center = np.array([np.interp(at, way, path[:, k]) for k in range(3)])
        ahead = np.array([np.interp(at + 1, way, path[:, k]) for k in range(3)])
        behind = np.array([np.interp(at - 1, way, path[:, k]) for k in range(3)])
        pieces = 1 if rng.random() < 0.45 else 2
        left = np.interp(at, fades, (1, 0)) if fades else 1.0
        for i in range(pieces):
            share = span / pieces
            place = middle + (i - (pieces - 1) / 2) * share * 0.86
            fold(
                h, rng, center, place, share * 1.12, rng.uniform(*width), left * rng.uniform(*depth), slope=rng.normal(0, 0.35 * spacing[0]), axis=ahead - behind, **more
            )  # fmt: skip
        at += rng.uniform(*spacing)


def add(f):
    """The folds of the body, each side a little different. The ones above the feet are in feet.py."""
    c = SPEC["folds"]
    _relief(f)
    low = {"front": (0, 0, -1), "sharp": 0.35, "wave": 0.28}  # Round the neck and the tail angles count from below.
    f.tube(c["throat"]["path"], c["throat"]["radii"], blend=130)
    _webs(f, c)
    for side in (1, -1):
        rng = np.random.default_rng(31 + side)
        for name, reach in (("neck", 640), ("tail", 520)):
            part = c[name]
            rings(
                f,
                rng,
                part["path"],
                part["spacing"],
                part["middle"],
                part["span"],
                part["width"],
                part["depth"],
                part.get("fades"),
                side=side,
                reach=reach,
                **low,
            )
        _bend(f, rng, "elbow", c["elbow"], side, 1)
        _bend(f, rng, "knee", c["knee"], side, -1)
        _flank(f, rng, c["flank"], side)


def _relief(f):
    """What shows through the skin of a lean, strong animal: the ribs, faintly, and the soft furrows between muscles."""
    c = SPEC["relief"]
    for line in SPEC["skeleton"]["ribs_outside"].values():
        points = f.trace(1000 * np.array(line) * (1, 0.6, 1), (0, 1, 0), reach=900)
        f.crease(points, c["ribs"]["width"], -c["ribs"]["height"] * np.array([0, 0.6, 1, 1, 1, 0.7, 0]))
    for side in (1, -1):
        rng = np.random.default_rng(71 + side)
        for line in c["grooves"].values():
            line = np.array(line, float) + rng.normal(0, 9, (len(line), 3)) * (1, 0, 1)
            points = f.trace(line * (1, 0.6, 1), (0, 1, 0), reach=900)
            fade = np.sin(np.linspace(0.12, np.pi - 0.12, len(line)))
            f.crease(points, rng.uniform(*c["width"]), rng.uniform(*c["depth"]) * fade, side)


def _webs(f, c):
    """Loose skin hangs from the belly to the front of the knee, and a shorter piece behind the upper arm.

    The free edge of the longer one is drawn up in a bow between belly and knee, on the right less than on the left.
    """
    f.sheet(c["arm_web"]["grid"], np.array(c["arm_web"]["thickness"], float)[:, None], blend=70)
    web = c["knee_web"]
    for side, name in ((1, "left"), (-1, "right")):
        edge = np.array(web[name], float)
        f.sheet([*web["upper"], edge], np.array(web["thickness"], float)[:, None], blend=70, side=side)
        rng = np.random.default_rng(5 + side)
        height = 0.0
        for _ in range(web["folds"]):
            height += rng.uniform(*web["apart"])
            share = np.linspace(rng.uniform(0, 0.3), rng.uniform(0.85, 1), 7)
            line = np.column_stack([np.interp(share, np.linspace(0, 1, len(edge)), edge[:, k]) for k in range(3)])
            line[:, 2] += height * (1.5 - share) + rng.normal(0, 7, 7)
            points = f.trace(line, (0, 1, 0), reach=900)
            fade = np.array([0, 0.4, 0.8, 1, 0.9, 0.6, 0.1])
            f.crease(points, rng.uniform(*web["width"]), rng.uniform(*web["depth"]) * fade, side, 0.2)


def _bend(f, rng, joint, c, side, ahead):
    """Loose skin at a joint: a broad soft corner, and a few folds that lie in the bend and die out toward the outside.

    ahead is 1 for a limb that bends to the front and -1 for one that bends to the back.
    """
    middle, tilt = 1000 * np.array(SPEC["joints"][joint], float), np.deg2rad(c["bend"])  # Into the bend, below level.
    front = np.array((ahead * np.cos(tilt), 0, -np.sin(tilt)))
    axis = np.array((np.sin(tilt), 0, ahead * np.cos(tilt)))
    own = c["left" if side > 0 else "right"]
    if "pad" in own:
        f.ellipsoid(own["pad"], c["pad"], blend=70, side=side)
    for height, angle, span, width, depth in own["folds"]:
        start = middle + ahead * height * axis
        fold(f, rng, start, angle, span, width, depth, reach=c["reach"], axis=axis, front=front, side=side)


def _flank(f, rng, c, side):
    """A few long shallow folds down the side, behind the shoulder and in front of the hip."""
    for x in c["behind_shoulder"] + c["before_hip"]:
        z = np.linspace(rng.uniform(1880, 2050), rng.uniform(1150, 1300), 7)
        bow = 45 * np.linspace(-1, 1, 7) ** 2
        line = np.stack([x + rng.normal(0, 18) + bow + rng.normal(0, 9, 7), 0 * z + 200, z], 1)
        points = f.trace(line, (0, 1, 0), reach=900)
        f.crease(
            points, rng.uniform(*c["width"]), rng.uniform(*c["depth"]) * np.array([0, 0.5, 0.9, 1, 0.9, 0.5, 0]), side
        )
