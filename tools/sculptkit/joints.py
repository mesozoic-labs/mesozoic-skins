"""The joints of an animal on legs: the axis of each, which of them move together, and how the skin follows them.

The skin is shared out in two steps. First each vertex belongs to a part of the body: divided(). Then each part is
shared among its own bones: leg() for a leg like a column with hooves, chain() for a neck, a tail or a toe of several
pieces, and among() for toes or fingers next to each other. few() then leaves only the bones that matter most.

Names of joints begin with that of their bone, because MuJoCo wants every name only once: hind_lower_knee. Those of a
pair begin with left_ or right_. Places are in meters with x ahead, y to the left and z up. Angles are in degrees.
"""

import numpy as np

from . import rig
from .surface import from_segments, step

#: The axis of every kind of joint. A positive turn lowers what lies ahead and carries what hangs down backward.
AXES = dict.fromkeys(("pitch", "open", "swing", "elbow", "wrist", "bend", "knee", "ankle"), "y")
AXES |= {"yaw": "z", "turn": "z", "roll": "x", "spread": "x", "tilt": "x"}
#: The parts of a body: the front is neck and head. The two legs on the right have numbers of their own after these.
TRUNK, FRONT, TAIL, HIND, FORE = range(5)


def joints(bone, limits, mirrored=False):
    """The joints of a bone, as rig.Bone wants them: (name, axis, low, high) for each.

    limits holds the lowest and the highest angle for each kind of joint, {"yaw": (-25, 25)}, as they are on the left.
    mirrored is for a bone on the right.
    """
    out = []
    for kind, (low, high) in limits.items():
        if mirrored and AXES[kind] != "y":
            low, high = -high, -low
        out.append((f"{bone}_{kind}", AXES[kind], low, high))
    return tuple(out)


def together(bones):
    """The joints that move at the same time when the model shows what it can do: {label: joints}.

    Both sides move as mirror images. Only the spread of the legs comes one leg at a time, because both may not go as
    far inward at once as one alone.
    """
    out, alone = {}, {}
    for bone in bones.values():
        for name, *_ in bone.joints:
            (side, _, rest), kind = name.partition("_"), name.rpartition("_")[2]
            if side not in ("left", "right"):
                out[name] = [name]
            elif kind == "spread":
                alone[name] = [name]
            else:
                turned = side == "right" and AXES[kind] != "y"
                out.setdefault(rest, []).append(f"-{name}" if turned else name)
    return out | alone


def unit(a):
    return np.asarray(a, float) / np.linalg.norm(a)


def left(v):
    """Places on the right as if they were on the left."""
    return v * np.where(v[:, 1:2] < 0, (1, -1, 1), 1)


def oval(v, at, ahead, behind, above, below):
    """How far out a place lies, seen from the side: 1 on the rim of an egg round at, x and z, with its own half axis in
    each direction. Over hip and shoulder the skin gives way in such ovals."""
    x, z = v[:, 0] - at[0], v[:, 2] - at[1]
    return np.hypot(np.where(x > 0, x / ahead, x / behind), np.where(z > 0, z / above, z / below))


def divided(f, owner, free, right, soft):
    """How much each vertex of a skin with the triangles f goes with every part of the body: one column for each of
    TRUNK, FRONT, TAIL, HIND and FORE on the left, then two for the legs on the right, each row adding up to 1.

    owner is the part that each vertex belongs to, a leg on the right counting as one on the left, and right marks the
    vertices on the right. free, from 0 to 1, is where the skin gives way, as for rig.weigh(). The owner has to change
    there. Where the skin is held, it would tear. Where free skin crosses the middle of the body, both legs pull at it.
    soft is for rig.blur().
    """
    table = rig.weigh(f, owner + 2 * (right & (owner >= HIND)), free, 7, soft=0)
    # An even field in a round zone gives way most close to the leg. This spreads the folding out to the rim.
    rest = table[:, 1:].sum(1)
    even = 2 * (1 - 0.5**rest)
    table[:, 1:] *= (even / np.maximum(rest, 1e-9))[:, None]
    table[:, 0] = 1 - even
    return rig.blur(f, table, soft)


def chain(v, at, ways, spans):
    """How much each place of a neck, tail or back goes with its pieces: one column for each, each row adding up to 1.

    at holds the joints between two pieces, from the trunk outward, and ways the direction in which the part goes on at
    each of them. So the first column is for what lies before the first joint, and there is one more than there are
    joints. The skin gives way over so many meters before and after a joint as spans says. About 0.7 times the distance
    to the next joint lets the part bend evenly all along. With much less it breaks into flat pieces between the joints.
    """
    out, rest = [], np.ones(len(v))
    for joint, way, span in zip(at, ways, spans, strict=True):
        beyond = step((v - joint) @ unit(way), -span, span)
        out.append(rest * (1 - beyond))
        rest = rest * beyond
    return np.stack([*out, rest], 1)


def outside(v, places, radius):
    """How far each place lies outside a limb that is as thick as given around a line, for all in one unit."""
    places = np.asarray(places, float)
    return (from_segments(v, places[:-1], places[1:])[0] - np.asarray(radius)).min(1)


def among(v, limbs, soft):
    """How much each of several limbs that lie close together, such as toes, counts at each place: one row for each of
    them, each column adding up to 1.

    limbs are pairs for outside(): the places along a limb, and how thick it is, one number or one for each stretch. Of
    two limbs, one that is farther off by soft counts 2.7 times less. So a small soft keeps the cleft between them
    sharp.
    """
    out = np.array([outside(v, *limb) for limb in limbs])
    share = np.exp((out.min(0) - out) / soft)
    return share / share.sum(0)


def past(v, a, b, c, before, after):
    """0 before the joint b of a leg and 1 after it, across a plane that halves the angle between its bones.

    a and c are the joints above and below it. The skin gives way over so many meters before and after the plane.
    """
    return step((v - b) @ unit(unit(b - a) + unit(c - b)), -before, after)


def toes(v, joint, size=1.0, slant=0.0):
    """How much each place of a left foot goes with its toes. joint is theirs. size is 1 for a foot 55 cm long.

    On the sole all the bending lies behind the joint, so that the hooves stay flat on the ground. On the instep the
    fold runs forward as it rises. On the outer side of the joint it runs backward by the angle slant, in degrees, for a
    foot whose outer toe begins farther back.
    """
    low, high = 0.04 * size, 0.18 * size
    top, ahead = step(v[:, 2], low, high), v[:, 0] - joint[0] - np.maximum(v[:, 2] - high, 0)
    ahead = ahead + np.tan(np.deg2rad(slant)) * np.maximum(v[:, 1] - joint[1], 0)
    return step(ahead, size * (-0.13 + 0.05 * top), size * (0.09 * top))


def shared(first, second, last):
    """How much goes with each of the four bones of a leg, from how much lies beyond each of the joints between them."""
    return np.stack([1 - first, first * (1 - second), first * second * (1 - last), first * second * last], 1)


def leg(v, at, spans, size=1.0):
    """How much each place of a left leg goes with its four bones: one column for each, each row adding up to 1.

    at holds the upper joints of thigh, shin, foot and toes, or of the same bones of the arm. spans are the ways over
    which the first two of the joints between them bend, before and after each. size is 1 for a foot 55 cm long.
    """
    a, b, c, d = at
    return shared(past(v, a, b, c, *spans[0]), past(v, b, c, d, *spans[1]), toes(v, d, size))


def few(w, bones, limbs, most, limb, family, least):
    """The same weights with at most so many bones for each place. The .glb for the website holds no more than four.

    w has a row for each place and a column for each bone, and bones are the names in this order. limbs lists the names
    of each leg and arm and of the jaw. The bones of one of these move much alike, and so do all others, those of the
    backbone. The smallest share in such a family is the first to go and falls to its relatives. A whole family goes
    only where it hardly holds the skin at all. Every share shrinks by as much as the first one too many has. So each is
    down to 0 where it is dropped, and nothing jumps. Only where a family may keep one bone alone, and two of them hold
    the skin alike, all of its share goes from one to the other between two places.

    To find the smallest, a share of the backbone counts once, one of a limb as many times as limb says, because it
    moves so much farther, and a family as a whole as many times as family says. In the end shares below least go too.
    """
    names, free = list(bones), {name for own in limbs for name in own}
    kin = [np.array([names.index(name) for name in own]) for own in (*limbs, [n for n in names if n not in free])]
    counts = np.array([limb if name in free else 1 for name in names])
    every, rest = np.arange(len(w)), w * counts
    whole, first = (np.empty((len(w), len(kin)), kind) for kind in (float, int))
    for i, own in enumerate(kin):
        first[:, i], whole[:, i] = own[w[:, own].argmax(1)], w[:, own].sum(1)
        rest[every, first[:, i]] = 0
    # In this row each family stands once as a whole, and its smaller members stand beside it.
    row = np.hstack([family * whole, rest])
    over = -np.partition(-row, most, axis=1)[:, [most]]
    out, whole = np.clip(w - over / counts, 0, None), np.clip(whole - over / family, 0, None)
    for i, own in enumerate(kin):
        alone = np.flatnonzero(out[:, own].sum(1) == 0)
        out[alone, first[alone, i]] = 1
        out[:, own] *= whole[:, [i]] / out[:, own].sum(1, keepdims=True)
    out /= out.sum(1, keepdims=True)
    out[out < least] = 0
    return out / out.sum(1, keepdims=True)
