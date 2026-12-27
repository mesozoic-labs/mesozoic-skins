"""The joints: what of the animal moves, how much every part weighs, and how the skin follows.

Hardly anything in an octopus is stiff. In this one it is the beak, the eyeballs, two thin blades of shell and the
roots of the fins. skeleton.py has the joints that turn, close enough together to bend in a curve. But this body also
changes its shape, and a skin can only follow bodies. So small helpers that slide are added here. Four walls round every
piece of the mantle squeeze it for a jet and let it fill again. Two more lift the free edge of the mantle, under which
the water comes in. Four lips open and close the funnel. The head draws back a little, and the fins ride on the walls
that carry them.

All weights follow from the place on the body, not from the mesh, so a new build of the skin takes them over. Only
_calm() looks at the triangles, and it finds its few anew in every build.
"""

import re
from types import SimpleNamespace

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial.transform import Rotation

import adult
import body
import funnel
import skeleton
from fins import ground as fin_ground
from sculptkit import soft
from sculptkit.rig import Bone, ordered
from sculptkit.surface import step
from suckers import ground as sucker_ground

#: The look of the display model: clear warm water at about 30 m by day over a pale floor. From above falls the blue
#: light that the sea lets through. A lamp beside it and another one beside the viewer show the true colors of the skin.
#: The lamp above travels with the animal, and only where it shines do shadows fall. So the floor far away has no dark
#: specks, which MuJoCo draws where a light without an end casts shadows. LAMP is the way that its light falls. Half of
#: it comes from a second lamp in the same place without shadows, because their hard edges look like stains on the skin.
LAMP = -0.18, -0.22, -0.96
SEA = {
    "sky": ((0.42, 0.72, 0.82), (0.07, 0.34, 0.50)), "haze": (0.17, 0.46, 0.59), "ground": None,
    "headlight": ((0.27, 0.29, 0.31), (0.52, 0.51, 0.49)),
    "lights": (
        *(
            'name="{}" castshadow="{}" mode="track" type="spot" pos=".54 .66 2.88" dir="{} {} {}" cutoff="45" '
            'exponent="40" diffuse=".285 .215 .155" specular=".1 .15 .175"'.format(*half, *LAMP)
            for half in (("lamp", "true"), ("fill", "false"))
        ),
        'name="sea" mode="track" type="directional" pos="0 0 2" dir="{} {} {}" diffuse=".01 .26 .41" '
        'specular="0 0 0" castshadow="false"'.format(*LAMP),
        'name="floor" mode="track" type="directional" pos="0 0 -2" dir=".1 .2 .97" diffuse=".10 .12 .12" '
        'specular="0 0 0" castshadow="false"',
    ),
}  # fmt: skip
#: The pieces of the trunk with walls that breathe, and the walls round each of them: how each one goes out.
WALLED = "head_rear", "mantle", "mantle_1", "mantle_2", "mantle_3"
WALLS = {"left": (0, 1, 0), "right": (0, -1, 0), "back": (0, 0, 1), "belly": (0, 0, -1)}
#: A wall takes at most this share of a place, so that two neighbors together never take more than there is.
SHARE = 0.57
#: From where to where along x the squeeze sets in at the end of the mantle, and how much of it shows at the very tip.
#: Without that a knob would be left there. And where it runs out at the head, which stays as wide as it is.
TAIL, TIP, NECK = (-128, -100), 0.5, (-40, -24)
#: The edge of the mantle lifts off the head over so many mm behind it: the inside of its wall as deep as the pocket
#: goes, the outside over a longer way and ever more toward the edge, by this power, so that it flares like a bell.
EDGE, BELL, FLARE = (-13, -1), (-40, -1), 1.7
#: The two halves of the edge pass into each other in the middle of the belly. From beside the funnel on the gap runs
#: out in one long curve, until it ends where head and mantle are one skin: from where to where, in degrees from that
#: middle. A shorter one would lift a flat flap with a corner. HELD is the share of such a place that both bodies take.
HALVES, ENDS, HELD = (-30, 30), (30, body.SHUT[0]), 0.4
#: The edge goes out in this direction, in degrees from straight down.
OUTWARD = 45
#: The skin of the funnel follows its two joints. They reach this far, as a share of the way between them, and its root
#: lets go of the flesh from here to there, in mm from the first joint.
CHAIN, ROOT = 0.9, (-9, 8)
#: Over the last mm of the funnel the lips open and close.
LIPS = (-11, -1.5)
#: Skin round an eyeball moves with it as one stiff piece up to so many mm from its middle, and freely from there on.
EYE = 9, 15
#: How the skin passes from the foot of a fin to the fin, in mm above the mantle, and over its second joint, as shares
#: of its length.
FIN = (0.1, 12.0), (0.25, 0.75)
#: No place follows more bodies than this.
MOST = 8
#: When the head bends down alone, the root of the funnel gives way by this share of the turn.
YIELD = 0.95
#: When a joint of all eight arms curls in, their first two joints open the crown by so many degrees.
OPENS = 34, 24
#: When one arm curls in from its root, its neighbors make room, and so do the next ones and the arms across from it:
#: by how many degrees each of them opens and moves aside.
ROOM = (20, 14), (30, 8), (34, 0), (34, 0)
#: The stalk of a sucker bends with the skin below it, ever less up to this share of its height. All above is stiff.
STALK = 0.45
#: Triangles of the skin lower than this many mm count as having no height, and round a group of them the skin moves as
#: one piece, over so many times its size.
HAIR, CALM = 0.01, 2.5


def _number(name):
    return adult.value("movement", name)


def _halves(x):
    """Half the width and half the height of the trunk."""
    return adult.curve(adult.stations())(x).T


def _wall_size():
    """How far from the axis the walls count as whole, in mm: a little more than the mantle anywhere."""
    wide, tall = _halves(np.linspace(-128, 0, 129))
    return dict(zip(WALLS, np.repeat([wide.max(), tall.max()], 2)))


def breath(wide, back=None, belly=None):
    """How far the walls slide, in meters, for a mantle that is so many times as wide as at rest. It is as many times
    as high, unless back and belly say something else, because it sags on the ground."""
    shares = dict(zip(WALLS, (wide, wide, back or wide, belly or wide)))
    out = {
        f"{name}_{wall}_breath": (shares[wall] - 1) * size / SHARE / 1000
        for name in WALLED
        for wall, size in _wall_size().items()
    }
    return out | {f"{name}_breath": (wide - 1) * _riding(name)[1] / 1000 for name in ("left_fin", "right_fin")}


def _riding(name):
    """The way from the axis to a fin, and how far it stands from there, less what the squeeze lacks at that place."""
    place = skeleton.bodies()[name][1]
    far = np.hypot(*place[1:])
    return place * (0, 1, 1) / far, far * float(_squeeze(place[0]))


def gape(left, right, belly=0.0):
    """How far the two halves of the edge of the mantle slide, in meters, until it stands so many mm off the head on
    the left and on the right. belly is how many mm more it lifts in the middle."""
    out = {f"mantle_edge_{side}_gape": way / HELD / 1000 for side, way in (("left", left), ("right", right))}
    return out | {f"mantle_edge_{side}_drop": belly / HELD / 1000 for side in ("left", "right")}


def _mouth():
    """How far it is from the middle of the funnel's opening to its inner side, in mm, as it is sculpted."""
    return 0.5 * adult.value("funnel", "stations")[-1, 2:].mean() - adult.value("funnel", "wall")


def lips(share):
    """How far the lips of the funnel slide, in meters, for a share of its widest open area."""
    way = (0.5 * _number("mouth_widest") * np.sqrt(share) - _mouth()) / SHARE / 1000
    return {f"funnel_{name}_open": way for name in WALLS}


def _squeeze(x):
    """How much of the squeeze shows at places along the trunk."""
    return (TIP + (1 - TIP) * step(x, *TAIL)) * (1 - step(x, *NECK))


def _sliding(name, way, low, high):
    return (name, tuple(way), low, high, "slide")


def _heavy():
    """Kilograms of flesh in a cubic meter, and how much of the volume of the trunk is water, along x."""
    x = np.linspace(-120, -36, 169)
    wide, tall = _halves(x)
    share = 1000 * _number("water_inside") / np.trapezoid(np.pi * wide * tall, x)
    return _number("flesh"), lambda at: share * ((at > x[0]) & (at < x[-1]))


def _trunk(low, high, at):
    """What a piece of the trunk weighs, without the water in the mantle."""
    x = np.linspace(low, high, 25)
    (wide, tall), (heavy, water) = _halves(x), _heavy()
    line = np.column_stack([x, 0 * x, 0 * x])
    return soft.block(line, np.pi * wide * tall * (1 - water(x)), at, heavy)


def _suckers(name):
    """How many square mm of suckers stand on an arm at distances from the mouth."""
    _, s, size, *_ = adult.value("suckers", "places")[np.argsort(adult.value("suckers", "places")[:, 1])].T
    scale = skeleton.arms()[name].length / skeleton.USUAL
    # A sucker holds 0.31 of the cube of its diameter. So all of them add up to the 5 cm3 that are sculpted.
    each = np.pi / 4 * 0.85**3 * 0.65 * (scale * size) ** 3
    # Two rows: each sucker fills half of the way to the one after the next.
    return lambda at: np.interp(at, scale * s, each / np.maximum(np.gradient(scale * s), 0.05), 0, 0)


def _sideless(name):
    """The name of a joint without its side: both sides have the same limits."""
    return re.sub("^(left|right)_", "", name)


def _narrower(one, two):
    """What two ranges of a joint have in common."""
    return max(one[0], two[0]), min(one[1], two[1])


def bones():
    """Every body of the display model, in meters at life size."""
    # The pieces of the trunk, from the end of the mantle to the mouth. Each reaches from one joint to the next.
    line = "mantle_3", "mantle_2", "mantle_1", "mantle", "head_rear", "head", "head_front"
    ends = [-128, *(skeleton.bodies()[name][1][0] for name in line if name != "mantle"), 2]
    trunk = dict(zip(line, zip(ends, ends[1:])))
    heavy, _ = _heavy()
    ball = heavy * np.pi / 6 * (adult.value("eye", "ball") / 1000) ** 3
    out, limits = {}, _number("limits")
    for name, (parent, place, hinges) in skeleton.bodies().items():
        if "section" in name:
            continue
        hinges = tuple(
            (joint, axis, *_narrower(ends, limits.get(_sideless(joint), ends))) for joint, axis, *ends in hinges
        )
        if name in trunk:
            flesh = _trunk(*trunk[name], place)
        elif name.endswith("_eye"):
            flesh = {"mass": ball, "size": (0.012,) * 3}
        elif "fin" in name:
            flesh = _fin(name, place, heavy)
        else:
            flesh = _tube(int(name[-1]) - 1, place, heavy)
        out[name] = Bone(parent, tuple(place / 1000), hinges, **flesh)
    out["head"].mass -= 2 * ball
    # The head slides before it turns, and so do the fins.
    draw, (low, high) = _number("head_drawn")[:, 1].max(), np.array(limits["squeeze"]) - 1
    out["head_rear"].joints = (_sliding("head_draw", (1, 0, 0), -2 * draw / 1000, 0), *out["head_rear"].joints)
    for name in ("left_fin", "right_fin"):
        way, far = _riding(name)
        out[name].joints = _sliding(f"{name}_breath", way, low * far / 1000, high * far / 1000), *out[name].joints
    _walls(out, low, high)
    _edges(out)
    _lips(out)
    for name in skeleton.ARMS:
        _arm(out, name, heavy)
    return ordered(out)


def _fin(name, place, heavy):
    """The mass of the inner or the outer part of a fin."""
    share, rear, front, y, z, thick = adult.value("fin", "stations").T
    stiff, side = adult.value("fin", "stiff"), 1 if name.startswith("left") else -1
    at = np.linspace(stiff, 1, 9) if name.endswith("tip") else np.linspace(0, stiff, 9)
    line = np.column_stack([np.interp(at, share, column) for column in (0.5 * (rear + front), side * y, z)])
    return soft.block(line, 0.7 * np.interp(at, share, (front - rear) * thick), place, heavy)


def _tube(i, place, heavy):
    """The mass of a part of the funnel: its wall, without the hollow."""
    line = adult.value("joints", "funnel")[i : i + 2]
    wide, tall = (np.interp(line[:, 0], *adult.value("funnel", "stations")[:, [0, k]].T) for k in (2, 3))
    wall = 2 * adult.value("funnel", "wall")
    return soft.block(line, np.pi / 4 * (wide * tall - (wide - wall) * (tall - wall)), place, heavy)


def _arm(out, name, heavy):
    arm, parent, suckers = skeleton.arms()[name], "head_front", _suckers(name)
    share = np.append(skeleton.starts(name), arm.length) / arm.length
    places = skeleton.bodies()
    for i in range(len(share) - 1):
        section = section_body(name, i)
        hinges = places[section][2]
        if not i:
            inward, *others = hinges
            hinges = (*inward[:3], min(inward[3], _number("limits")["arm_root_inward"])), *others
        out[section] = soft.segment(arm, share[i], share[i + 1], parent, hinges, heavy, 0.785, suckers)
        parent = section


def _walls(out, low, high):
    """The walls of the mantle slide so far that it gets low or high times wider than it is."""
    for name in WALLED:
        piece = out[name]
        middle = np.array(piece.at) + piece.middle
        wide, tall = _halves(1000 * middle[0]) / 1000
        piece.mass *= 0.6
        for (wall, way), size in zip(WALLS.items(), _wall_size().values()):
            out[f"{name}_{wall}"] = Bone(
                name,
                tuple(middle * (1, 0, 0) + 0.9 * np.array(way) * (0, wide, tall)),
                (_sliding(f"{name}_{wall}_breath", way, low * size / SHARE / 1000, high * size / SHARE / 1000),),
                mass=piece.mass / 6,
                size=(piece.size[0], 0.02, 0.02),
            )


def _edges(out):
    """The two halves of the free edge of the mantle. Each goes out and, by a slide of its own, straight down, so that
    the middle over the funnel can lift more than the sides."""
    turn, most, (wide, tall) = np.radians(OUTWARD), adult.value("joints", "gape") / HELD / 1000, _halves(-35)
    for name, side in (("left", 1), ("right", -1)):
        way = np.array([0, side * np.sin(turn), -np.cos(turn)])
        slides = (
            _sliding(f"mantle_edge_{name}_gape", way, 0, most),
            _sliding(f"mantle_edge_{name}_drop", (0, 0, -1), 0, 0.6 * most),
        )
        place = np.array([-35, 0, 0]) + way * (0, wide, tall)
        out[f"mantle_edge_{name}"] = Bone("head_rear", tuple(place / 1000), slides, mass=0.0008, size=(0.01,) * 3)


def _lip_ways():
    """How the four lips of the funnel open, in the plane square to its end."""
    (*_, before, tip) = adult.value("joints", "funnel")
    along = (tip - before) / np.linalg.norm(tip - before)
    left = np.array([0.0, 1, 0])
    back = np.cross(along, left)
    return {"left": left, "right": -left, "back": back, "belly": -back}


def _lips(out):
    tip = adult.value("joints", "funnel")[-1]
    low, high = (lips(share)["funnel_left_open"] for share in (_number("mouth")[:, 1].min(), 1))
    for name, way in _lip_ways().items():
        slide = _sliding(f"funnel_{name}_open", way, 1.05 * low, 1.05 * high)
        out[f"funnel_{name}"] = Bone(
            "funnel_2", tuple((tip + 4 * way) / 1000), (slide,), mass=0.0001, size=(0.006, 0.004, 0.004)
        )


def sweep():
    """The joints that move at the same time when the display model shows what they can do: the same joint of all eight
    arms, both sides of the body together, and the rest alone. {label: [joint, ...]}, where a joint with a minus before
    its name goes the other way."""
    out = {}
    for bone in bones().values():
        for name, *_ in bone.joints:
            if "_arm_" in name:
                label, sign = re.sub("^(left|right)_arm_.", "arms", name), ""
                if name.endswith("_0_lateral"):
                    # All eight roots cannot curl in at once. There is no room for them in the middle.
                    label = name
                if name.endswith("_vertical") and name.startswith("right"):
                    # The ring of arms turns as one. Otherwise its two halves would meet over the back.
                    sign = "-"
                out.setdefault(label, []).append(sign + name)
            elif name.endswith("_breath"):
                out.setdefault("mantle_breath", []).append(name)
            elif name.endswith("_open"):
                out.setdefault("funnel_open", []).append(name)
            else:
                label = re.sub("^(left|right)_(eye|fin)", r"\2s", name)
                out.setdefault(re.sub("_(left|right)_", "_", label), []).append(name)
    return out


def along(label, share):
    """What else has to move, in radians and meters, when joints of the sweep have gone this share of their way, from
    -1 to 1, so that nothing goes through anything."""
    away, turns, slides = abs(share), {}, {}
    if label.endswith("_0_lateral") and share > 0:
        # One arm curls in from its root. The others open, and its neighbors move aside as well. Otherwise the web
        # beside it would fold onto their first suckers.
        ring, own = list(skeleton.ARMS), [joint(name, 0, "lateral") for name in skeleton.ARMS].index(label)
        for way in (1, -1):
            for steps, (wide, aside) in enumerate(ROOM, 1):
                name = ring[(own + way * steps) % 8]
                # Round the ring goes from the back to the belly on the left and up again on the right.
                turns[joint(name, 0, "lateral")] = -wide * share
                turns[joint(name, 0, "vertical")] = (-way if name.startswith("left") else way) * aside * share
    elif label.endswith("_lateral") and share > 0:
        # The crown opens for arms that curl in, but the joint that curls goes its own way.
        for name in skeleton.ARMS:
            for i, wide in enumerate(OPENS):
                if f"_{i}_" not in label:
                    turns[joint(name, i, "lateral")] = -wide * share
    elif label == "head_nod" and share > 0:
        # The funnel gives way to the head, and the edge of the mantle to the funnel.
        turns["funnel_1_nod"] = YIELD * adult.SPEC["joints"]["limits"]["value"]["neck_mid"][0] * share
        slides = gape(3 * share, 3 * share)
    elif label == "head_front_nod" and share > 0:
        turns |= {"funnel_1_nod": 15 * share, "funnel_2_nod": 30 * share}
        slides = gape(3 * share, 3 * share)
    elif label == "funnel_1_nod" and share > 0:
        slides = gape(5.5 * share, 5.5 * share)
    elif label.startswith("head") and label.endswith("_roll"):
        turns["funnel_1_nod"] = 8 * away
    elif label == "mantle_breath":
        turns["funnel_1_nod"] = 5 * away
    elif label == "funnel_open":
        turns["funnel_1_nod"] = 3 * away
    elif label in ("funnel_1_swing", "funnel_2_swing"):
        turns |= {"funnel_1_nod": 15 * away, "funnel_2_nod": 20 * away}
    return slides | {name: np.radians(turn) for name, turn in turns.items()}


def turned(axis, degrees):
    """The rotation about any axis."""
    return Rotation.from_rotvec(np.radians(degrees) * np.asarray(axis) / np.linalg.norm(axis)).as_matrix()


def section_body(name, i):
    """The body of one section of an arm: left_arm_1_section_0."""
    return f"{name.replace('_', '_arm_')}_section_{i}"


def joint(name, i, way):
    """A joint at the start of a section: "lateral" bends the arm toward its suckers, "vertical" toward the back of the
    animal, and "twist" turns it on its own line, which the first section cannot do."""
    return f"{name.replace('_', '_arm_')}_bend_{i}_{way}"


def _mantle_chain(x, reach):
    """How much the rear of the head and the pieces of the mantle share places along x, in the order of WALLED."""
    joints = ("head_rear", "mantle_1", "mantle_2", "mantle_3")
    return soft.shares(-x, -np.array([skeleton.bodies()[name][1][0] for name in joints]), reach)


def _trunk_weights(x, column):
    """The weights along the axis of the body. The crown bends far within 32 mm. The mantle bends little, but its long
    smooth back would show each joint as a ring, if the bend did not pass evenly from one to the next."""
    out, fore = np.zeros((len(x), len(column))), ("head_rear", "head", "head_front")
    at = np.array([skeleton.bodies()[name][1][0] for name in fore])
    out[:, [column[name] for name in fore]] = soft.shares(x, at)[:, 1:]
    out[:, [column[name] for name in WALLED[2:]]] = _mantle_chain(x, 0.75)[:, 2:]
    out[:, column["mantle"]] = 1 - out.sum(1)
    return out


def _pull(off):
    """Which arms a place on the crown belongs to, from how far it lies from the skin of each: between two of them the
    weights pass evenly from one to the next, so that the web folds nowhere when it gets narrower."""
    near = np.sort(off, 1)[:, :3]
    # Beside its nearest neighbor each arm has a share, and what the third nearest would have is taken off from all.
    other = np.where(off == near[:, :1], near[:, 1:2], near[:, :1])
    share = np.clip(0.5 + 0.5 * (other - off) / np.maximum(other + off, 2.5), 0, 1)
    share = np.maximum(share - np.sort(share, 1)[:, [-3]], 0) + 1e-9
    return share / share.sum(1, keepdims=True)


def _crown_weights(v, part, far, column):
    """The weights of trunk, web and arms. The skin of a free arm knows its arm (part) and how far along it is (far)."""
    out = _trunk_weights(np.minimum(v[:, 0], 8.0), column)
    stiff = 1 - step(body.from_eye(v), *EYE)
    out *= 1 - stiff[:, None]
    out[:, column["head"]] += stiff
    sections = {name: [column[section_body(name, i)] for i in range(14)] for name in skeleton.ARMS}
    free = (part >= 0) & (v[:, 0] >= 45)
    front = np.flatnonzero((v[:, 0] > -9) & ~free)
    p = v[front]
    off, chain = np.zeros((len(p), 8)), np.zeros((len(p), 8, 15))
    for k, (name, arm) in enumerate(skeleton.arms().items()):
        s, _, away = arm.beside(p)
        off[:, k] = np.maximum(away - 0.5 * arm.at(np.maximum(s, 0), "wide"), 0)
        chain[:, k] = soft.shares(s, skeleton.starts(name))
    # The arms take over in front of the eyes. The skin round the mouth stays with the head.
    held = step(p[:, 0], -9, 2) * step(np.hypot(p[:, 1], p[:, 2]), 4, 8.5)
    pull = _pull(off) * held[:, None]
    out[front] *= (1 - pull.sum(1) + (pull * chain[:, :, 0]).sum(1))[:, None]
    for k, name in enumerate(skeleton.ARMS):
        out[np.ix_(front, sections[name])] += pull[:, k, None] * chain[:, k, 1:]
        own = np.flatnonzero(free & (part == k))
        out[own] = 0
        out[np.ix_(own, sections[name])] = soft.shares(far[own], skeleton.starts(name))[:, 1:]
    return out


def _free_wall(p):
    """Which places lie on the free wall of the mantle, how much of the lift of its edge they follow, and how many
    degrees from the middle of the belly they lie, less than 0 on the right."""
    closed, lifted = body.outline(p)
    closed = closed + body.softened(p)
    _, off, _ = body.opened(p, closed, lifted)
    ahead, angle = body.beside_edge(p)
    outer = step(closed, -0.7, -0.2)
    # Behind the pocket only the outside is left of that wall.
    own = np.maximum(1 - step(np.abs(off), 0.15, 0.45), outer * (1 - step(ahead, -12, -8)))
    flare = np.clip((ahead - BELL[0]) / (BELL[1] - BELL[0]), 0, 1) ** FLARE
    return own, outer * flare + (1 - outer) * step(ahead, *EDGE), angle * np.sign(p[:, 1])


def _give(out, some, source, taken):
    """Give the shares taken, {column: share}, of what one body has at some places to others."""
    had = out[some, source].copy()
    for target, share in taken.items():
        out[some, target] += had * share
        out[some, source] -= had * share


def _add_funnel(v, out, column):
    """The tube follows its two joints and its four lips."""
    low = np.flatnonzero(((v > funnel.BOX[0]) & (v < funnel.BOX[1])).all(1))
    p = v[low]
    along, left, above = funnel.beside(p)
    at = [float(funnel.beside(place[None])[0][0]) for place in adult.value("joints", "funnel")]
    chain = soft.shares(along, np.array(at[:2]), CHAIN)
    # The skin of the tube, inside and out. What lies above it is head, what lies below it near the root is mantle.
    mine = (1 - step(funnel.outside(p), 0.12, 0.5)) * (1 - _free_wall(p)[0])
    mine *= step(along, at[0] + ROOT[0], at[0] + ROOT[1])
    # What the chain leaves to the body before it follows the flesh round it.
    out[low] *= (1 - mine * (1 - chain[:, 0]))[:, None]
    for i in (1, 2):
        out[low, column[f"funnel_{i}"]] += mine * chain[:, i]
    open_ = SHARE * step(along, at[2] + LIPS[0], at[2] + LIPS[1]) / np.maximum(np.hypot(left, above), 0.5)
    ways = {"left": left, "right": -left, "back": above, "belly": -above}
    taken = {column[f"funnel_{name}"]: open_ * np.maximum(way, 0) for name, way in ways.items()}
    _give(out, low, column["funnel_2"], taken)


def _add_walls(v, out, column):
    """The squeeze: the farther a place lies from the axis, the farther the walls take it along, so that every section
    of the mantle keeps its shape. Only the walls of the two nearest pieces count, or too many bodies would share a
    place."""
    some = np.flatnonzero(v[:, 0] < NECK[1])
    x, y, z = v[some].T
    trunk, size = [column[name] for name in WALLED], _wall_size()
    share = (SHARE * _squeeze(x) * out[np.ix_(some, trunk)].sum(1))[:, None] * _mantle_chain(x, 0.5)
    for wall, way in {"left": y, "right": -y, "back": z, "belly": -z}.items():
        taken = share * np.clip(way / size[wall], 0, 1)[:, None]
        out[np.ix_(some, trunk)] -= taken
        out[np.ix_(some, [column[f"{name}_{wall}"] for name in WALLED])] += taken


def _add_edge(v, out, column):
    """The free edge of the mantle lifts off the head."""
    some = np.flatnonzero((v[:, 0] > -80) & (v[:, 0] < -26))
    own, lift, angle = _free_wall(v[some])
    held = HELD * own * lift * (1 - step(np.abs(angle), *ENDS))
    left = step(angle, *HALVES)
    # The walls keep their share, so that the edge follows the squeeze as before.
    trunk = np.ix_(some, [column[name] for name in ("mantle_1", "mantle", "head_rear", "head")])
    out[trunk] *= (1 - held / np.maximum(out[trunk].sum(1), held + 1e-9))[:, None]
    out[some, column["mantle_edge_left"]] += held * left
    out[some, column["mantle_edge_right"]] += held * (1 - left)


def _fewest(out):
    """Leave out what hardly counts, so that no place follows more than a few bodies. What is left gets less by as much
    as the largest share that goes, or else the skin would jump where another body takes its turn to go."""
    least = np.full((len(out), 1), 2e-3)
    if out.shape[1] > MOST:
        least = np.maximum(least, -np.partition(-out, MOST, axis=1)[:, [MOST]])
    out = np.maximum(out - least, 0)
    return out / out.sum(1, keepdims=True)


def _calm(v, f, out):
    """Where the slit of the mantle runs out, two sides of the skin come together and the mesh has a few triangles
    without any height, which the slightest bend would turn over. A small spot round each group of them moves as one
    piece and passes softly into the skin around."""
    corner = v[f]
    side = corner - np.roll(corner, 1, axis=1)
    height = np.linalg.norm(np.cross(side[:, 0], side[:, 1]), axis=1) / np.linalg.norm(side, axis=2).max(1)
    thin = f[height < HAIR]
    pairs = np.concatenate([thin[:, :2], thin[:, 1:]])
    _, piece = connected_components(coo_matrix((np.ones(len(pairs)), pairs.T), (len(v),) * 2), directed=False)
    for k in np.flatnonzero(np.bincount(piece) > 1):
        own = piece == k
        away = np.linalg.norm(v - v[own].mean(0), axis=1)
        wide = CALM * away[own].max()
        some = np.flatnonzero(away < 3 * wide)
        share = 1 - step(away[some], wide, 3 * wide)[:, None]
        out[some] = (1 - share) * out[some] + share * out[own].mean(0)


def weights(hide, bodies):
    """How much each body moves each vertex of the skin: a row for every vertex and a column for every body, summing to
    1. hide has the vertices v, the arm of each (part) and how far along it that one lies (far)."""
    column = {name: i for i, name in enumerate(bodies)}
    out = _crown_weights(hide.v, hide.part, hide.far, column)
    _add_funnel(hide.v, out, column)
    _add_walls(hide.v, out, column)
    _add_edge(hide.v, out, column)
    _calm(hide.v, hide.f, out)
    return _fewest(out)


def _under(p, skin_v, skin_f, table):
    """The weights of the skin at the places nearest to some points."""
    # For the kit each point is a piece of its own: a triangle without any size.
    return soft.standing(np.repeat(p, 3, axis=0), np.arange(3 * len(p)).reshape(-1, 3), skin_v, skin_f, table)[::3]


def suckers(v, f, hide, table):
    """The weights of the suckers from those of the skin (table). Each is stiff and moves like the skin under its foot.
    But an arm bends under it. So the lowest part of its stalk follows the skin right below, or else the rim of the
    foot would rise off it."""
    ground = hide.f[hide.inside[hide.f].sum(1) > 1]
    out = soft.standing(v, f, hide.v, ground, table)
    piece, foot = soft.feet(v, f)
    count = np.bincount(piece)
    way = np.column_stack([np.bincount(piece, line) for line in v.T]) / count[:, None] - foot
    high = ((v - foot[piece]) * (way / np.linalg.norm(way, axis=1, keepdims=True))[piece]).sum(1)
    first = np.append(0, np.cumsum(count)[:-1])
    top = STALK * np.maximum.reduceat(high[np.argsort(piece, kind="stable")], first)[piece]
    low = np.flatnonzero(high < 1.5 * top)
    off = sucker_ground(hide).gap(v[low], k=24)[0]
    share = 1 - np.sqrt(np.clip(off / top[low], 0, 1))[:, None]
    out[low] = (1 - share) * out[low] + share * _under(v[low], hide.v, ground, table)
    return out


def fins(v, side, far, skin, bodies):
    """The weights of the fins: at its foot each moves like the skin below it, and farther out with its own two bodies.
    side is 0 for the left one, far the share of its length, and skin the cups.Skin of the mantle."""
    column = {name: i for i, name in enumerate(bodies)}
    out = _trunk_weights(v[:, 0], column)
    _add_walls(v, out, column)
    high = np.maximum(skin.gap(v, k=12)[0], 0)
    for k, name in enumerate(("left_fin", "right_fin")):
        own = np.flatnonzero(side == k)
        root, tip = step(high[own], *FIN[0]), step(far[own], *FIN[1])
        out[own] *= (1 - root)[:, None]
        out[own, column[name]] += root * (1 - tip)
        out[own, column[name + "_tip"]] += root * tip
    return _fewest(out)


def everything(form, bodies):
    """The weights of the whole animal, from the arrays of form.npz: {part: one row for each vertex}, for the skin, the
    suckers, the fins and the eyes."""
    hide, names = SimpleNamespace(**{k: form[f"hide_{k}"] for k in ("v", "f", "part", "far", "inside")}), list(bodies)
    out = {"hide": weights(hide, names)}
    out["suckers"] = _fewest(suckers(form["suckers_v"], form["suckers_f"], hide, out["hide"]))
    skin = fin_ground(hide.v, hide.f)
    out["fins"] = fins(form["fins_v"], form["fins_side"], form["fins_far"], skin, names)
    # Lids and dome move with the head as one stiff piece, and the ball in them only rolls about the way it looks.
    eyes = form["eyes_v"][:, 1] > 0
    out["eyes"] = np.zeros((len(eyes), len(names)))
    out["eyes"][:, names.index("left_eye")], out["eyes"][:, names.index("right_eye")] = eyes, ~eyes
    return {part: table.astype(np.float32) for part, table in out.items()}
