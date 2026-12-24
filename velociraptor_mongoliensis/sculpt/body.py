"""Trunk, neck and tail under the feathers."""

import numpy as np

from adult import PELVIS, SPINE, number


def rows(name):
    """A table of upright slices from adult.json, sorted from back to front, one column per variable."""
    table = number("flesh", name)
    return table[np.argsort(table[:, 0])].T


def slices(f, x, top, wide, low, half, square, blend):
    """Sweep upright slices of the body along the middle of it."""
    path = np.column_stack([x, np.zeros_like(x), wide])
    f.sweep(path, np.column_stack([half, top - wide, wide - low, np.broadcast_to(square, x.shape)]), blend=blend)


def rounded(path, sections, start=0.0, end=0.0, steps=5):
    """Close the ends of a sweep with domes instead of flat cuts. start and end are their heights."""
    path, sections = np.asarray(path, float), np.asarray(sections, float)
    share = np.sin(np.linspace(0, np.pi / 2, steps + 1)[1:])  # How far out, and how much of the section is left there.
    left = np.maximum(np.sqrt(1 - share**2), 0.08)
    for height, at, near in ((start, 0, 1), (end, -1, -2)):
        if height:
            out = path[at] - path[near]
            more = path[at] + height * share[:, None] * out / np.linalg.norm(out)
            size = np.column_stack([sections[at, :3] * left[:, None], np.full(steps, sections[at, 3])])
            if at == 0:
                path, sections = np.vstack([more[::-1], path]), np.vstack([size[::-1], sections])
            else:
                path, sections = np.vstack([path, more]), np.vstack([sections, size])
    return path, sections


def trunk(f):
    x, top, wide, low, half, square = rows("trunk")
    path = np.column_stack([x, np.zeros_like(x), wide])
    f.sweep(*rounded(path, np.column_stack([half, top - wide, wide - low, square]), start=16, end=20), blend=20)
    # Behind the foot of the pubis the outline climbs steeply to the tail.
    f.tube([(-154, 0, 347), (-165, 0, 386), (-196, 0, 438)], [24, 21, 19], blend=10, flat=[24, 24, 23])
    # Breast muscles on the plates of the breastbone, and the wishbone in front of them.
    f.ellipsoid((258, 26, 370), (52, 26, 22), blend=22, pitch=12)
    f.ellipsoid((303, 25, 402), (20, 19, 27), blend=18, pitch=20)
    # Back muscles on both sides of the spines.
    f.tube(SPINE([-40, 60, 180, 290], [18, 21, 18, 6], [15, 18, 20, 20]), [15, 17, 16, 12], blend=18)
    # They run on over the hips onto the tail.
    f.tube(SPINE([-48, -76, -100, -126], [20, 23, 22.5, 18], [9, 9, 9, 9]), [9, 10, 10, 8], blend=10)


def neck(f):
    joints = SPINE.joints["neck"]
    above, below, half = number("flesh", "neck").T
    u = SPINE.at(joints[:, 0])
    # Both ends lie buried, one in the chest and one in the head, so that the neck grows out of them.
    u = np.concatenate([[u[0] - 34], u[:-1], [u[-1] - 6, u[-1] + 22]])
    above, below, half = (
        np.concatenate([[a], c[:-1], [c[-1], b]]) for a, b, c in ((26, 18, above), (62, 16, below), (52, 14, half))
    )
    middle, size = (above - below) / 2, (above + below) / 2
    f.sweep(SPINE(u, middle), np.column_stack([half, size, size, np.full(len(u), 2.0)]), blend=26)
    # Muscles from the shoulders to the back of the head.
    a, b = SPINE.neck_base, SPINE.head
    f.tube(
        SPINE([a - 24, a + 30, a + 95, a + 170, b - 14], [8, 12, 11, 12, 14], [30, 24, 16, 14, 16]),
        [14, 15, 14, 13, 14],
        blend=18,
    )


def tail(f, behind=0.0, blend=12):
    x, top, low, half = (row[rows("tail")[0] < behind] for row in rows("tail"))
    middle, size = (top + low) / 2, (top - low) / 2
    path = np.column_stack([x, np.zeros_like(x), middle])
    f.sweep(*rounded(path, np.column_stack([half, size, size, np.full(len(x), 2.0)]), end=16), blend=blend)
    # The muscle that pulls the thigh back, thick only near the root of the tail.
    if not behind:
        f.tube([PELVIS([-20, 26, -4]), (-122, 15, 440), (-225, 11, 447)], [22, 17, 10], blend=20)
