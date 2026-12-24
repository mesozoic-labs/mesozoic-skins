"""Folds of thick skin: wavering grooves round a limb, a neck or a tail, never two alike."""

import numpy as np

from sculptkit.surface import step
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
    in mm from one end to the other, sag how far the middle hangs below the ends, wave how much the line wavers. A
    short fold wavers less: where a line bends more sharply than its groove is wide, the skin beside it would break.
    """
    axis = np.asarray(axis, float)
    axis = axis / np.linalg.norm(axis)
    front = np.asarray(front, float) - np.dot(front, axis) * axis
    front /= np.linalg.norm(front)
    outside = np.cross(axis, front)
    middle, span = middle + rng.normal(0, 0.06 * span), span * rng.uniform(0.75, 1.15)

    def place(angle, z):
        a = np.deg2rad(angle)
        return h.edge(center + z * axis, np.cos(a) * front + np.sin(a) * outside, reach)

    turn = np.linspace(-0.5, 0.5, 7)
    apart = np.linalg.norm(place(middle, 0) - center) * np.deg2rad(span) / 6
    waver = min(wave * width, apart**2 / (7.5 * width))
    heights = slope * turn + sag * (4 * turn**2 - 1) + rng.normal(0, waver, 7)
    points = [place(middle + span * t, z) for t, z in zip(turn, heights)]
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


def rings(
    h, rng, path, spacing, middle, span, width, depth, fades=None, open=0.0, pieces=None, apart=(0.34, 0.5), **more
):
    """Many folds along a part whose center line is path, at uneven distances and broken into pieces round the part.

    spacing, width and depth are ranges in mm, middle and span angles in degrees as for fold. fades tells where along
    the path in mm the folds are fully grown, where they begin to fade and where they are gone. The first ones end so
    many degrees short of angle 0 as open says, so that no ring runs round the whole part there. pieces lists the
    numbers of pieces to choose from, and apart tells by what share of spacing the pieces of one ring lie apart.
    """
    path = np.asarray(path, float)
    way = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))])
    at = rng.uniform(0, spacing[0])
    while at < way[-1]:
        center = np.array([np.interp(at, way, path[:, k]) for k in range(3)])
        ahead = np.array([np.interp(at + 1, way, path[:, k]) for k in range(3)])
        behind = np.array([np.interp(at - 1, way, path[:, k]) for k in range(3)])
        along = (ahead - behind) / np.linalg.norm(ahead - behind)
        count = rng.choice(pieces) if pieces else 1 if rng.random() < 0.45 else 2
        left = np.interp(at, (0, *fades), (0.4, 1, 1, 0)) if fades else 1.0
        less = open * (1 - step(at, fades[0], fades[1])) if fades else open
        # The two pieces of a ring lie a little apart, or their depths would add up to a dent where they meet.
        step_up = rng.uniform(*apart) * spacing[0] * rng.choice((-1, 1))
        shares = rng.uniform(0.65, 1.35, count)  # Else all rings would break along one line.
        shares *= (span - less) / shares.sum()
        turn = middle + less / 2 + 0.86 * (np.cumsum(shares) - shares / 2 - (span - less) / 2)
        for i in range(count):
            fold(
                h, rng, center + (i - (count - 1) / 2) * step_up * along, turn[i], 1.12 * shares[i], rng.uniform(*width),
                left * rng.uniform(*depth), slope=rng.normal(0, 0.35 * spacing[0]), axis=along, **more,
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
            part = {k: v for k, v in c[name].items() if k != "path"}
            rings(f, rng, c[name]["path"], side=side, reach=reach, **part, **low)
        _bend(f, rng, "elbow", c["elbow"], side, 1)
        _bend(f, rng, "knee", c["knee"], side, -1)
        _flank(f, rng, c["flank"], side)
    _vent(f, c["vent"])


def _relief(f):
    """What shows through the skin of a lean, strong animal: the ribs, faintly, and the soft furrows between muscles."""
    c = SPEC["relief"]
    for line in SPEC["skeleton"]["ribs_outside"].values():
        points = f.trace(1000 * np.array(line) * (1, 0.6, 1), (0, 1, 0), reach=900)
        f.crease(points, c["ribs"]["width"], -c["ribs"]["height"] * np.array([0, 0.6, 1, 1, 1, 0.7, 0]))
    for side in (1, -1):
        rng = np.random.default_rng(71 + side)
        for groove in c["grooves"].values():
            line = np.array(groove["line"], float)
            line += rng.normal(0, 9, line.shape) * (1, 0, 1)
            points = f.trace(line * (1, 0.6, 1), (0, 1, 0), reach=900)
            fade = np.sin(np.linspace(0.12, np.pi - 0.12, len(line)))
            f.crease(
                points, rng.uniform(0.9, 1.1) * groove["width"], rng.uniform(0.85, 1.1) * groove["depth"] * fade, side
            )


def _webs(f, c):
    """Loose skin hangs from the belly to the front of the knee, and a shorter piece behind the upper arm.

    The longer one hangs free of the belly. Its folds spread from the knee, and its edge differs from left to right.
    """
    f.sheet(c["arm_web"]["grid"], np.array(c["arm_web"]["thickness"], float)[:, None], blend=70)
    web = c["knee_web"]
    f.tube(web["free"]["path"], web["free"]["radii"], blend=45, cut=True)
    for side, name in ((1, "left"), (-1, "right")):
        rng = np.random.default_rng(5 + side)
        edge = np.array(web["edges"][name], float)
        f.sheet([*web["grid"], edge], np.array(web["thickness"], float)[:, None], blend=45, side=side)
        for rise, start, depth, width in web["fan"][name]:
            share = np.linspace(start, 0.98, 9)
            line = np.column_stack([np.interp(share, np.linspace(0, 1, len(edge)), edge[:, k]) for k in range(3)])
            line[:, 2] += 34 + rise * (1 - share) ** 0.75 + 0.16 * rise * np.sin(np.pi * share)
            line[:, 2] += np.cumsum(rng.normal(0, 2.2, 9))
            points = f.trace(line * (1, side, 1), (0, side, 0), reach=900) * (1, side, 1)
            fade = np.array([0, 0.25, 0.6, 0.85, 1, 1, 0.8, 0.45, 0.1])
            f.crease(points, width * np.linspace(1.35, 0.7, 9), depth * fade, side, 0.1)


def _bend(f, rng, joint, c, side, ahead):
    """Loose skin at a joint: a broad soft corner, and folds in the bend that run together and die out at the outside.

    ahead is 1 for a limb that bends to the front and -1 for one that bends to the back.
    """
    middle, tilt = 1000 * np.array(SPEC["joints"][joint], float), np.deg2rad(c["bend"])  # Into the bend, below level.
    front = np.array((ahead * np.cos(tilt), 0, -np.sin(tilt)))
    axis = np.array((np.sin(tilt), 0, ahead * np.cos(tilt)))
    own = c["left" if side > 0 else "right"]
    if "pad" in own:
        f.ellipsoid(own["pad"], c["pad"], blend=70, side=side)
    if "knob" in c:  # Bone lies right under the skin on the outside of the knee.
        f.bump(**c["knob"], side=side)
    for height, angle, span, width, depth in own["folds"]:
        at = ahead * height * np.array((1 - c["fan"], -c["fan"]))
        start = middle + at[0] * axis
        fold(f, rng, start, angle, span, width, depth, sag=at[1], reach=c["reach"], axis=axis, front=front, side=side)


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


def slit():
    """The line of the vent, seen from below. It sways a little."""
    c = SPEC["folds"]["vent"]
    x = np.linspace(c["from"], c["to"], 13)
    sway = c["sways"] / 2 * np.sin(1.35 * np.pi * (x - x[0]) / (x[-1] - x[0]) + 0.5)
    return np.column_stack([x, sway, np.full(13, c["under"])])


def _vent(f, c):
    """A slit along the midline between two soft lobes, just behind the ends of the ischia, with slack skin round it."""
    down, rng, line = np.array((-0.35, 0, -0.94)), np.random.default_rng(31), slit()
    middle = f.trace(line, down)[6]
    for ahead, y, *radii, rise in c["lobes"]:
        f.bump(middle + (ahead, y, 0), radii, rise, side=1)
    share = np.sin(np.linspace(0, np.pi, 13)) ** 0.7
    f.crease(f.trace(line, down), 3 + (c["width"] - 3) * share, 0.5 + c["depth"] * share, sharp=0.85, side=1)
    for at, bend, middle, half, width, depth in c["folds"]:
        y = np.linspace(-1, 1, 11)
        path = np.column_stack([at + bend * y**2 + rng.uniform(-3, 3, 11), middle + half * y, np.full(11, c["under"])])
        f.crease(f.trace(path, down), width, depth * np.cos(y * np.pi / 2.1), sharp=0.2, side=1)
