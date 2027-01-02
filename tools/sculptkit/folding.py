"""Folds of thick skin: wavering grooves round a limb, a neck or a tail and in the bend of a joint, never two alike.

Lengths are in mm and angles in degrees. Every width of a fold is half of it, as Field.crease() takes it. A field is
given as f, or as h where the frame of a part may stand for it. rng is a random generator of numpy. Give each side of
the animal one of its own, so that left and right differ.
"""

import copy

import numpy as np
from scipy.ndimage import gaussian_filter1d

from .surface import step


class Unfolded:
    """A field that looks for the skin as it was before the first fold, and takes the folds itself.

    Hand it over in place of the field. The functions here draw everything on the left side, the folds of the right side
    too. There they would sink into those of the left one and come out up to twice as deep.
    """

    def __init__(self, field):
        self.field, before = field, copy.deepcopy(field)
        self.edge, self.trace = before.edge, before.trace

    def __getattr__(self, name):
        if name == "field":  # A copy that is still being made has none yet.
            raise AttributeError(name)
        return getattr(self.field, name)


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

    Angles run round the axis: 0 is the front, 90 the outside, 180 the back, 270 the inside. slope is the rise in mm
    from one end to the other, sag how far the middle hangs below the ends, wave how much the line wavers. A short fold
    wavers less: where a line bends more sharply than its groove is wide, the skin beside it would break. The skin is
    looked for up to reach mm from the axis. The folds of both sides are drawn on the left one, so both need an h that
    finds the skin as it was before the first fold (Unfolded): else those of the second side sink into the others.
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

    spacing, width and depth are ranges in mm, middle and span angles as for fold, which also takes everything in more.
    fades tells where along the path in mm the folds are fully grown, where they begin to fade and where they are gone.
    The first ones end so many degrees short of angle 0 as open says, so that no ring runs round the whole part there.
    pieces lists the numbers of pieces to choose from, and apart tells by what share of spacing the pieces of one ring
    lie apart. As with fold, both sides need the skin as it was before the first fold.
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
                h, rng, center + (i - (count - 1) / 2) * step_up * along, turn[i], 1.12 * shares[i],
                rng.uniform(*width), left * rng.uniform(*depth), slope=rng.normal(0, 0.35 * spacing[0]), axis=along,
                **more,
            )  # fmt: skip
        at += rng.uniform(*spacing)


def bend(f, rng, joint, folds, tilt, fan, side, ahead, reach):
    """The folds in the bend of a joint. They are deepest and farthest apart there, run together toward the outside of
    the joint and die out on the way.

    joint is its center. Each fold is a row: the height of its middle over the joint along the limb, its middle and span
    as angles, width and depth. tilt says by how many degrees below level the bend opens, fan by which share of that
    height its ends lie closer to the joint, from 0 to 1. ahead is 1 for a limb that bends to the front and -1 for one
    that bends to the back. The skin is looked for up to reach mm from the joint. As with fold, both sides need the skin
    as it was before the first fold.
    """
    tilt = np.deg2rad(tilt)
    front = np.array((ahead * np.cos(tilt), 0, -np.sin(tilt)))
    axis = np.array((np.sin(tilt), 0, ahead * np.cos(tilt)))
    for height, angle, span, width, depth in folds:
        at = ahead * height * np.array((1 - fan, -fan))
        start = joint + at[0] * axis
        fold(f, rng, start, angle, span, width, depth, sag=at[1], reach=reach, axis=axis, front=front, side=side)


def spread(f, rng, edge, folds, side, above, waver, reach):
    """The folds of a web of loose skin. They spread from the last place of its lower edge, a line on the left side.

    Each fold is a row: how far it rises over the edge at the far end, the share of the way along the edge where it
    begins, its depth and width. above is how high over the edge they run together, waver how unsteady their lines are.
    The skin is looked for up to reach mm to the left and right of these lines.
    """
    for rise, start, depth, width in folds:
        share = np.linspace(start, 0.98, 9)
        line = np.column_stack([np.interp(share, np.linspace(0, 1, len(edge)), edge[:, k]) for k in range(3)])
        line[:, 2] += above + rise * (1 - share) ** 0.75 + 0.16 * rise * np.sin(np.pi * share)
        line[:, 2] += np.cumsum(rng.normal(0, waver, 9))
        points = f.trace(line * (1, side, 1), (0, side, 0), reach=reach) * (1, side, 1)
        fade = np.array([0, 0.25, 0.6, 0.85, 1, 1, 0.8, 0.45, 0.1])
        f.crease(points, width * np.linspace(1.35, 0.7, 9), depth * fade, side, 0.1)


def flank(f, rng, c, side, inside, reach):
    """A large fold down the side of the body, as before the thigh or behind the arm: a hollow with a narrow bottom that
    fades at both ends, and a rounded crest beside it. For the shallow ones between muscles there is furrows().

    c is a dictionary. line is x and z of places on the left side, from the upper end down, width half that of the
    hollow. crest says on which side of it the skin swells, 1 ahead and -1 behind, and by what share of depth, waver how
    far the line strays, sharp how pointed the bottom is, from 0 to 1. ends, which may be missing, says over what share
    of its length the fold fades in and out, and what share of its depth is left at its lower end. A fold that runs on
    into a web of skin does not end there. What counts is the outermost skin up to reach mm away from places that lie
    inside mm beside the midline. So an arm or a thigh that hangs before the line would take the fold. As with fold,
    both sides need the skin as it was before the first fold.
    """
    line = np.array(c["line"], float)
    way = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
    share = np.linspace(0, 1, 15)
    x, z = (np.interp(share * way[-1], way, line[:, k]) for k in (0, 1))
    x = x + gaussian_filter1d(rng.normal(0, 2.2 * c["waver"], 15), 2.0, mode="nearest")
    first, last, low = c.get("ends", (0.22, 0.25, 0.0))
    fade = np.interp(share, (0, first, 1 - last, 1), (0, 1, 1, low))
    fade *= 1 + 0.10 * np.sin(2 * np.pi * (share + rng.uniform()))
    width, depth = rng.uniform(0.92, 1.1) * c["width"], rng.uniform(0.85, 1.1) * c["depth"]
    toward, high = c["crest"]
    within = np.column_stack([x, np.full(15, float(inside)), z])
    crest = f.trace(within + (toward * 1.9 * width, 0, 0), (0, 1, 0), reach=reach)
    f.crease(f.trace(within, (0, 1, 0), reach=reach), width * (0.7 + 0.3 * fade), depth * fade, side, sharp=c["sharp"])
    f.crease(crest, 1.15 * width, -high * depth * fade, side)


def furrows(f, rng, lines, side, waver, reach):
    """Soft furrows between muscles down the side of the body, and low ridges where the depth is below 0.

    Each has its line on the left side, half its width and its depth. waver is how far a side strays from that line. The
    skin is looked for on both sides of 0.6 times the y of the line, up to reach mm away. So y may be a rough guess.
    """
    for groove in lines:
        line = np.array(groove["line"], float)
        line += rng.normal(0, waver, line.shape) * (1, 0, 1)
        points = f.trace(line * (1, 0.6, 1), (0, 1, 0), reach=reach)
        fade = np.sin(np.linspace(0.12, np.pi - 0.12, len(line)))
        f.crease(points, rng.uniform(0.9, 1.1) * groove["width"], rng.uniform(0.85, 1.1) * groove["depth"] * fade, side)


def slit(c):
    """The line of the vent, seen from below, for vent(). It sways a little."""
    x = np.linspace(c["from"], c["to"], 13)
    sway = c["sways"] / 2 * np.sin(1.35 * np.pi * (x - x[0]) / (x[-1] - x[0]) + 0.5)
    return np.column_stack([x, sway, np.full(13, c["under"])])


def vent(f, rng, c, down):
    """A slit along the midline under the root of the tail, between two soft lobes and with slack skin round it.

    from and to are the x of its ends, and under is a height inside the body from where the skin is looked for in the
    direction down. The slit has a width, a depth and a line that sways by so many mm. A lobe is a bump: how far it lies
    ahead of the middle and to the left, its three radii and its height. A fold across has its x, how far its ends lie
    ahead of that, y of its middle, half its length, its width and depth. The skin may lie no more than 400 mm away.
    """
    down, line, least = np.asarray(down, float), slit(c), 0.6 * c["width"]
    middle = f.trace(line, down)[6]
    for ahead, y, *radii, rise in c["lobes"]:
        f.bump(middle + (ahead, y, 0), radii, rise, side=1)
    share = np.sin(np.linspace(0, np.pi, 13)) ** 0.7
    deep = c["depth"] / 30 + c["depth"] * share
    f.crease(f.trace(line, down), least + (c["width"] - least) * share, deep, sharp=0.85, side=1)
    for at, bow, middle, half, width, depth in c["folds"]:
        y = np.linspace(-1, 1, 11)
        path = np.column_stack(
            [at + bow * y**2 + rng.uniform(-least, least, 11), middle + half * y, np.full(11, c["under"])]
        )
        f.crease(f.trace(path, down), width, depth * np.cos(y * np.pi / 2.1), sharp=0.2, side=1)
