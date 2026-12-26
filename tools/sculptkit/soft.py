"""Joints for flesh without bones: chains along soft arms, what their sections weigh, how skin and suckers follow them,
and how they are posed.

Places are in mm, as sculpted. Bones, and how far something moves, are in meters, as in `rig`. A table of weights has a
row for each vertex and a column for each body, and column says which one: {body: its number}.
"""

import numpy as np
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation

from .rig import Bone
from .surface import pieces, step


def block(points, areas, at, density):
    """Mass, its middle from the joint and the box it fills, the last three entries of a Bone, for flesh along a line
    with these cross sections in square mm. at is the place of the joint, and density is in kg to a cubic meter. For
    flesh that no line describes `masses` weighs the finished meshes."""
    points = np.asarray(points, float)
    long = np.linalg.norm(np.diff(points, axis=0), axis=1)
    volume = long * 0.5 * (areas[1:] + areas[:-1])
    middle = (0.5 * (points[1:] + points[:-1]) * volume[:, None]).sum(0) / volume.sum()
    size = np.ptp(points, axis=0) + np.sqrt(np.mean(areas))
    return {"mass": volume.sum() * 1e-9 * density, "middle": tuple((middle - at) / 1000), "size": tuple(size / 1000)}


def segment(arm, start, end, parent, joints, density, filled, more=lambda s: 0):
    """The Bone of one section of an Arm, between two shares of its length. Its joints lie at its start.

    filled is the share of width times height that the section of the arm fills, 0.785 for an ellipse. more says for
    distances from the mouth how many square mm of other flesh, such as a web, hang on the arm there.
    """
    s = np.linspace(start, end, 9) * arm.length
    point, wide, tall = arm.at(s), arm.at(s, "wide"), arm.at(s, "tall")
    return Bone(
        parent,
        tuple(point[0] / 1000),
        joints,
        # Two cylinders, because the tips curl.
        tuple(
            (tuple(a / 1000), tuple(b / 1000), 0.25 * float(np.mean(wide + tall)) / 1000)
            for a, b in (point[[0, 4]], point[[4, 8]])
        ),
        **block(point, filled * wide * tall + more(s), point[0], density),
    )


def shares(at, joints, reach=0.95):
    """How much each body of a chain moves the places at these distances along it: a column for the body before the
    first joint and one behind every joint. For a neck or a tail take `joints.chain`, which asks for the places
    themselves.

    A joint shares its bend with the skin almost as far as the next joints before and behind it, so that the chain bends
    in a curve and not in corners. reach is that share of the way to them. An arm that rolls up gets thinner by that. In
    a trial with 55 to 90 degrees in each joint it kept 89 percent of its volume. With a reach of 0.35 it kept 95, but
    every joint showed as a knuckle.
    """
    gaps = np.diff(joints)
    before, after = np.append(gaps[:1], gaps), np.append(gaps, gaps[-1:])
    past = np.stack([step(at, j - reach * a, j + reach * b) for j, a, b in zip(joints, before, after)], -1)
    return -np.diff(np.pad(past, ((0, 0), (1, 1)), constant_values=((0, 0), (1, 0))), axis=1)


def feet(v, f):
    """The piece that each vertex belongs to and the place where each piece stands. The foot is where a piece is
    open."""
    sides = np.sort(np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1)
    edge, count = np.unique(sides, axis=0, return_counts=True)
    rim, (many, piece) = np.unique(edge[count == 1]), pieces(f, len(v))
    foot = np.stack([np.bincount(piece[rim], line, many) for line in v[rim].T], 1)
    return piece, foot / np.bincount(piece[rim], None, many)[:, None]


def standing(v, f, skin_v, skin_f, table):
    """The weights of small pieces with an open foot, such as suckers: each of them is stiff and moves like the skin
    under its foot. `parts.rigid_weights` gives each piece to one single bone, as fits a hoof.

    skin_f are the triangles of the skin on which they may stand, and table has the weights of all its vertices skin_v.
    """
    piece, foot = feet(v, f)
    # The nearest place on the skin, as shares of the three corners of a triangle.
    near = skin_f[cKDTree(skin_v[skin_f].mean(1)).query(foot, k=12)[1]]
    a, b, c = (skin_v[near[..., i]] for i in range(3))
    one, two, way = b - a, c - a, foot[:, None] - a
    normal = np.cross(one, two)
    size = (normal * normal).sum(-1)
    second, third = (np.cross(way, two) * normal).sum(-1) / size, (np.cross(one, way) * normal).sum(-1) / size
    share = np.clip(np.stack([1 - second - third, second, third], -1), 0, None)
    share /= share.sum(-1, keepdims=True)
    gap = np.linalg.norm((share[..., None] * skin_v[near]).sum(2) - foot[:, None], axis=-1)
    best = np.arange(len(foot)), gap.argmin(1)
    return (share[best][..., None] * table[near[best]]).sum(1)[piece]


def breathing(v, table, column, trunk, walls, begin, end, low, wide):
    """Let the soft walls of a mantle that lies along the x axis go out and in. They take their weights from the trunk.
    The mantle gets wider and narrower and stays as high as it is.

    walls are the bodies on the left and on the right. begin and end say from where to where along x they start and
    cease to give way, low how many degrees below the middle of the flank they do so most, and wide how many degrees
    round from there.
    """
    x, y, z = v.T
    round_ = np.degrees(np.arctan2(z, np.abs(y))) + low
    share = step(x, *begin) * (1 - step(x, *end)) * (1 - step(np.abs(round_), 0, wide))
    for name, side in zip(walls, (1, -1)):
        some = np.flatnonzero((side * y > 0) & (share > 0))
        table[some, column[name]] = table[some, column[trunk]] * share[some]
        table[some, column[trunk]] *= 1 - share[some]


def funnel(v, table, column, body, path, wide, tall, near):
    """Let the free end of a funnel move with its body, while the skin beside its root gives way.

    path is the middle line from the root to the opening, which runs along the x axis one way or the other, and wide and
    tall are half its size there. Only skin less than near mm from the middle of the path is looked at. If the funnel
    has several joints, call this for each of their bodies, from the root on, with the path from its joint to the
    opening.
    """
    some = np.flatnonzero(np.linalg.norm(v - path.mean(0), axis=1) < near)
    share, way = np.linspace(0, 1, len(path)), np.sign(path[-1, 0] - path[0, 0])
    along = np.interp(way * v[some, 0], way * path[:, 0], share)
    middle, half = np.stack([np.interp(along, share, line) for line in path.T], -1), np.interp(along, share, wide)
    gap = (v[some] - middle)[:, 1:] / np.column_stack([half, np.interp(along, share, tall)])
    beyond = np.maximum(way * (v[some, 0] - path[-1, 0]), 0) / half
    free = step(along, 0.1, 0.8) * (1 - step(np.hypot(np.linalg.norm(gap, axis=1), beyond), 1.15, 2.6))
    table[some] *= (1 - free)[:, None]
    table[some, column[body]] += free


def bent(ahead, axes, moved, head=0):
    """How far the two hinges of every section of a chain turn, in degrees, to move the places where they lie. Good for
    small movements, such as waves that run along an arm.

    ahead is the way from each place to the next one at rest, (sections, 3), in meters. axes are those of the two
    hinges, (sections, 2, 3). moved says how far each place and the end of the chain move, (..., sections + 1, 3), in
    meters. head is how far the body before the chain has turned already, as a vector in radians.
    """
    long = np.linalg.norm(ahead, axis=1)[:, None]
    turn = np.cross(ahead / long, np.diff(moved, axis=-2) / long)
    # A joint adds what the head or the section before it has not turned yet.
    turn = np.diff(np.concatenate([np.broadcast_to(head, turn[..., :1, :].shape), turn], -2), axis=-2)
    return np.degrees(np.einsum("...ix,iax->...ia", turn, axes))


def aimed(now, goal, held, side, out, first, second):
    """How far the two hinges of a section turn, in degrees, until it points toward a goal: the first one about side,
    the second one about out, both within their ranges in degrees. Also the rotation that the section has then.

    now is the way that the section runs at rest and held the rotation of the body before it. All ways are unit vectors.
    Aim one section after the other, from the root to the tip. For places that have to be reached exactly take
    `rig.Reach`.
    """
    frame = np.stack([side, out, np.cross(side, out)])
    (a, b, c), (x, y, z) = frame @ now, frame @ held.T @ goal
    two = np.arcsin(np.clip(x / np.hypot(a, c), -1, 1)) - np.arctan2(a, c)
    two = np.clip(two, *np.radians(second))
    one = np.arctan2(z, y) - np.arctan2(c * np.cos(two) - a * np.sin(two), b)
    one = np.clip(np.mod(one + np.pi, 2 * np.pi) - np.pi, *np.radians(first))
    for turn in (one * side, two * out):
        held = held @ Rotation.from_rotvec(turn).as_matrix()
    return np.degrees(one), np.degrees(two), held
