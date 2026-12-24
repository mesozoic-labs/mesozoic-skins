"""The joints: which parts of the animal move, where they turn and how far, and how the skin follows them.

There are no bones to copy. Inside the mantle lies one stiff saddle of cartilage that carries the fins, and a plate of
cartilage stiffens the inner half of each fin. The jaws are hard too. Everything else bends wherever muscle pulls. So
each soft part gets a chain of joints on its middle line, close enough together to bend in a curve.

The names of the training model of mesozoic-labs are kept: mantle, left_fin, right_fin and left_arm_1_section_1 to
right_arm_4_section_4, pair 1 on top. Bodies with a letter behind the number, and those with other names, are extra ones
between them. The eight arms stand in four mirrored pairs, as in the training model. No arm lies on the upper or the
lower midline, because a sector of the web does. Joints whose names differ only in left and right mean the same on both
sides, so that equal numbers make a mirrored pose.
"""

import re
from types import SimpleNamespace

import numpy as np
from scipy.sparse import coo_matrix, diags
from scipy.sparse.linalg import spsolve
from scipy.spatial import cKDTree

import adult
import fins
import skeleton
from body import funnel
from sculptkit.rig import Bone, ordered
from sculptkit.surface import pieces, step

#: Kilograms in a cubic meter of sea water. The animal is taken to be as dense as the sea it floats in: a living
#: Stauroteuthis syrtensis is 92 to 96 percent water (Jacoby et al. 2009, Aquatic Biology 5:13-22, doi 10.3354/ab00117).
WATER = 1025.0
#: The look of the display model: open water at about 100 m by day. Blue light falls from above, and the lamps of a
#: research vehicle beside the viewer fill in from the front, or the inside of the crown would be black. The daylight
#: falls in a wide, soft cone, so nothing casts a shadow with an edge. The shade in the folds is painted into the skin.
SEA = {
    "sky": ((0.075, 0.30, 0.42), (0.006, 0.035, 0.075)), "haze": (0.03, 0.14, 0.22), "ground": None,
    "headlight": ((0.23, 0.23, 0.245), (0.48, 0.48, 0.46)),
    "lights": (
        'name="surface" mode="track" type="directional" pos="0 0 8" dir="-.18 -.22 -.96" diffuse=".36 .52 .60" specular=".2 .3 .35" castshadow="false"',
        'name="depth" mode="track" type="directional" pos="0 0 -8" dir=".1 .3 .95" diffuse=".04 .09 .13" specular="0 0 0" castshadow="false"',
    ),
}  # fmt: skip
#: Sections of an arm: where each starts as a share of the arm, and how far its first joint turns outward, inward and to
#: either side, in degrees. The four with plain numbers start where they do in the training model. All limits are
#: chosen. Outward they let the web open like an umbrella. Inward and to the sides they end where long cirri begin to
#: come out through the web when all eight arms move together. Near the mouth that is soon, because the arms stand
#: shoulder to shoulder there and a small turn moves all the rest of the arm.
SECTIONS = {
    "1": (0.0, 30, 2, 3), "1b": (0.11, 30, 3, 3), "2": (0.215, 25, 3, 4), "2b": (0.35, 25, 4, 5),
    "3": (0.482, 25, 6, 7), "3b": (0.58, 25, 9, 11), "3c": (0.675, 28, 15, 17),
    "4": (0.766, 30, 26, 20), "4b": (0.84, 34, 38, 26), "4c": (0.9, 38, 45, 30), "4d": (0.95, 40, 50, 30),
}  # fmt: skip
#: How far the other arms go along when one is pulled out or in at its root, because the web ties them together: the arm
#: itself, the next one on each side, and so on to the one across.
FOLLOW = (1.0, 0.7, 0.4, 0.2, 0.1)
#: Joints of the body in mm: the soft end behind the shell, and the head.
SOFT_END, HEAD = np.array([1130.0, 0, 0]), np.array([230.0, 0, 0])
#: The wall of the mantle breathes on both sides, where it is soft: from where to where along x it begins and ends to
#: give way, in mm, how far below the middle of the flank it moves most, how far round from there it reaches, in
#: degrees, and the farthest it goes in and out, in mm.
WALL, BREATH = ((330, 760), (1000, 1420), 22, 75), 20
#: The three parts of a fin seen from above, in mm: from its hinge on the shell over the end of its stiff part and the
#: place where the thin blade bends to the tip.
FIN = np.array([[760.0, 430], [715, 800], [640, 1130], [544, 1640]])
#: The thin rear third of the blade trails behind the rest. Its two parts turn on a line along the fin: from where to
#: where each reaches, as seen from above in mm.
REAR = np.array([[505.0, 760], [480, 1130], [440, 1480]])
#: How far each joint of a fin turns up and down and how far it twists, and its rear edge up and down, in degrees. Up
#: and down they allow the 160 degrees from top to bottom that a living one was seen to swing its fins while it hung in
#: the water. The twist is chosen: at the root it goes half as far again as the 25 degrees at which a blade was seen to
#: stand to the axis of the body.
FIN_LIMITS, REAR_LIMIT = ((55, 40), (20, 15), (45, 22)), 30
#: Where the skin of the trunk goes over from one body to the next, in mm along x, and that of a fin, in mm from the
#: midline.
TRUNK = {"head": (165, 560), "mantle_end": (870, 1400)}
BLADE = ((600, 1010), (980, 1480))
#: The rim of the web billows between two arms, and when the web is open it hangs in toward the mouth. On both sides of
#: every arm hangs a flap that turns on the start of this section, by so many degrees at most, and slides so many meters
#: toward the mouth. From where to where along the arm the web goes over to the flaps, as shares of its length.
FLAPS, FLAP_LIMIT, SAG, RIM = "4", 20, 0.7, (0.72, 0.91)
#: The web between these two arms is narrow, and its rim folds into itself when it turns out farther than this, in
#: degrees.
NARROW = {("right_4", "last"): 11, ("right_3", "next"): 11}
#: The two sides of a web move as one where it is thinner than the first of these, in mm, and freely where it is thicker
#: than the second. Nearer to the mouth than the third they never do, and farther out than the fourth always.
SHEET = 22, 48, 2200, 3000
#: The cirri stand up when the web opens. On both sides of these sections of an arm slides a body that takes their free
#: ends along: so many of their lengths toward the mouth, away from the arm, and of that to the side. Fully slid it
#: moves the end of the longest cirrus by the whole way, and that of a shorter one by less.
RAISED, STAND = ("1b", "2", "2b", "3", "3b", "3c", "4", "4b"), (0.66, 0.38, 0.18)
#: So a cirrus bends from its firm foot: the share of that way at half of its length is this power of a half.
BEND = 1.5
#: The longest cirrus and the farthest way of those bodies, in meters.
LONGEST = adult.value("cirri", "length")[:, 1].max() / 1000
REACH = float(np.linalg.norm(STAND)) * LONGEST


def _block(points, areas, at):
    """Mass, its middle from the joint and the box it fills, for flesh along a line with these cross sections in square
    mm."""
    points = np.asarray(points, float)
    long = np.linalg.norm(np.diff(points, axis=0), axis=1)
    volume = long * 0.5 * (areas[1:] + areas[:-1])
    middle = (0.5 * (points[1:] + points[:-1]) * volume[:, None]).sum(0) / volume.sum()
    size = np.ptp(points, axis=0) + np.sqrt(np.mean(areas))
    return {"mass": volume.sum() * 1e-9 * WATER, "middle": tuple((middle - at) / 1000), "size": tuple(size / 1000)}


def _trunk(low, high, at):
    back, wide, tall = adult.mm("body", "stations").T
    x = np.linspace(low, high, 24)
    wide, tall = (np.interp(skeleton.TIP - x, back, v) for v in (wide, tall))
    return _block(np.column_stack([x, 0 * x, 0 * x]), np.pi * wide * tall, at)


def _arm(bones, name):
    arm = skeleton.arms()[name]
    starts = [share for share, *_ in SECTIONS.values()] + [1.0]
    thick = adult.curve(adult.value("web", "thickness"))

    def web(s):
        """The section of the web that hangs on this arm: with its folds it is nearly twice as wide as the arm."""
        return 1000 * thick(np.clip(s / arm.length / 0.91, 0, 1)) * 1.9 * arm.at(s, "wide") * (s < 0.91 * arm.length)

    parent = "head"
    for i, (section, (share, outward, inward, aside)) in enumerate(SECTIONS.items()):
        s = np.linspace(share, starts[i + 1], 9) * arm.length
        point, wide, tall = arm.at(s), arm.at(s, "wide"), arm.at(s, "tall")
        body, (side, out) = section_body(name, section), axes(name, share)
        bones[body] = Bone(
            parent,
            tuple(point[0] / 1000),
            (
                (joint(name, section, "lateral"), tuple(side), -outward, inward),
                (joint(name, section, "vertical"), tuple(out), -aside, aside),
            ),
            # Two cylinders, because the tips curl.
            tuple(
                (tuple(a / 1000), tuple(b / 1000), 0.25 * float(np.mean(wide + tall)) / 1000)
                for a, b in (point[[0, 4]], point[[4, 8]])
            ),
            # Half of the web near the rim hangs on the flaps.
            **_block(point, 0.795 * wide * tall + web(s) * (0.5 if share >= SECTIONS[FLAPS][0] else 1), point[0]),
        )
        parent = body
    s = np.linspace(SECTIONS[FLAPS][0], 0.905, 7) * arm.length
    start, side, out = arm.at(s[0]), arm.at(s[0], "side"), arm.at(s[0], "out")
    for way in ("next", "last"):
        # Halfway to the neighbor, which is an eighth of a turn round the axis.
        beside = 0.4 * np.linalg.norm(arm.at(s) - skeleton.axis(s), axis=1)[:, None] * arm.at(s, "side")
        bones[flap(name, way)] = Bone(
            section_body(name, FLAPS),
            tuple(start / 1000),
            (
                (flap(name, way, "_slide"), tuple(np.cross(out, side)), 0, SAG, "slide"),
                (flap(name, way, "_lift"), tuple(side), -NARROW.get((name, way), FLAP_LIMIT), FLAP_LIMIT),
            ),
            **_block(arm.at(s) + toward(name, way) * beside, 0.25 * web(s), start),
        )
    _cirri(bones, name)


def _cirri(bones, name):
    """The bodies that raise the cirri of an arm."""
    arm, starts = skeleton.arms()[name], [share for share, *_ in SECTIONS.values()]
    row, thread = adult.value("suckers", "row"), adult.value("cirri", "length")
    # One cirrus after the other, on both sides of the row of suckers: how far from the mouth, how long and how heavy.
    far = np.interp(thread[:, 0], row[:, 0], row[:, 1]) * arm.length
    heavy = 0.35 * WATER * 1e-9 * thread[:, 1] * thread[:, 2] ** 2
    for section, start, end in zip(SECTIONS, starts, starts[1:]):
        if section not in RAISED:
            continue
        s = 0.5 * (start + end) * arm.length
        side, out = arm.at(s, "side"), arm.at(s, "out")
        some = (far >= start * arm.length) & (far < end * arm.length)
        for way in ("next", "last"):
            beside = toward(name, way) * side
            place = arm.at(s) + 0.2 * arm.at(s, "wide") * beside - 0.3 * arm.at(s, "tall") * out
            move = STAND[0] * np.cross(out, side) - STAND[1] * out + STAND[2] * beside
            bones[raiser(name, section, way)] = Bone(
                section_body(name, section),
                tuple(place / 1000),
                ((raiser(name, section, way, "_raise"), tuple(move), 0, REACH, "slide"),),
                mass=heavy[some].sum(),
                middle=tuple(0.4 * thread[some, 1].mean() / 1000 * np.cross(side, out)),
                size=(0.3, 0.1, 0.1),
            )


def axes(name, share):
    """The axes of both joints of an arm at a share of its length. A positive turn of the first goes inward and of the
    second one up to the midline of the back, as in the training model. So equal turns on the left and on the right are
    mirrored."""
    arm = skeleton.arms()[name]
    side, out = (arm.at(share * arm.length, what) for what in ("side", "out"))
    return side, out if name.startswith("left") else -out


def toward(name, way):
    """1 if the side of an arm as skeleton.py has it points to its neighbor "next" to it, down to the belly, or to the
    "last" one, up to the back, else -1."""
    return 1 if name.startswith("right") == (way == "next") else -1


def between(k):
    """The two arms that hold web number k, each with the side on which it hangs there."""
    one, two = skeleton.ARMS[k], skeleton.ARMS[(k + 1) % 8]
    return (one, "next" if one.startswith("left") else "last"), (two, "last" if two.startswith("left") else "next")


def called(name):
    """The name of an arm in the names of its bodies: left_arm_1 for left_1."""
    return name.replace("_", "_arm_")


def section_body(name, section):
    """The body of one section of an arm: left_arm_1_section_2b."""
    return f"{called(name)}_section_{section}"


def joint(name, section, way):
    """A joint at the start of a section: "lateral" turns it outward and inward, "vertical" to the sides. The training
    model has none at the first section and counts from the second."""
    return f"{called(name)}_bend_{int(section[0]) - 1}{section[1:]}_{way}"


def flap(name, way, joint=""):
    """The piece of web that hangs on an arm on the side of the "next" or the "last" one, or one of its joints."""
    return f"{called(name)}_web_{way}{joint}"


def raiser(name, section, way, joint=""):
    """The body that raises the cirri on one side of a section, or its joint."""
    return f"{called(name)}_cirri_{section}_{way}{joint}"


def lead(name, **turns):
    """The joints at the roots of all eight arms, in degrees, when one arm is turned there and the web takes the others
    along: lead("left_1", lateral=-20) pulls it out. One arm may lead by up to 20 degrees outward. Farther out, or
    without the others, its cirri come through the web."""
    arms, out = skeleton.ARMS, {}
    for other in arms:
        gap = abs(arms.index(other) - arms.index(name))
        for way, angle in turns.items():
            # To the side the whole ring turns one way, which has the other sign beyond the midline.
            sign = -1 if way == "vertical" and other[0] != name[0] else 1
            out[joint(other, "1", way)] = sign * FOLLOW[min(gap, 8 - gap)] * angle
    return out


def _fin(bones, side):
    name, turn = ("left", 1) if side > 0 else ("right", -1)
    # The hinge lies on the shell. From there on the joints follow the blade as it is held.
    place = fins.raised(side, FIN)
    place[0] = FIN[0, 0], side * FIN[0, 1], adult.mm("fin", "root_height")
    outline, thick = adult.mm("fin", "outline"), adult.mm("fin", "thickness")
    end = outline[:, 1].argmax()
    # The rear third of the blade weighs about a fifth of it, because it is thin.
    third, rear = 0.2, fins.raised(side, REAR)
    parent = "mantle"
    for i, (part, (flap, twist)) in enumerate(zip(("", "_middle", "_outer"), FIN_LIMITS)):
        a, b = place[i], place[i + 1]
        way = np.linspace(a, b, 7)
        along = (np.abs(way[:, 1]) - 500) / (np.abs(place[-1, 1]) - 500)
        out = np.abs(way[:, 1])
        chord = np.interp(out, *outline[: end + 1, ::-1].T) - np.interp(out, *outline[end:][::-1, ::-1].T)
        area = 0.7 * chord * np.interp(along, np.linspace(0, 1, len(thick)), thick)
        body = f"{name}_fin{part}"
        joints = (f"{name}_flap", f"{name}_pitch") if not part else (f"{body}_flap", f"{body}_twist")
        bones[body] = Bone(
            parent,
            tuple(a / 1000),
            ((joints[0], (turn, 0, 0), -flap, flap), (joints[1], "y", -twist, twist)),
            ((tuple(a / 1000), tuple(b / 1000), 0.3),),
            **_block(way, area * (1 - third if part else 1), a),
        )
        if part:
            a, b = rear[i - 1], rear[i]
            # A positive turn lifts the edge on both sides, as with the pitch.
            bones[f"{body}_rear"] = Bone(
                body,
                tuple(a / 1000),
                ((f"{body}_rear_lift", tuple(np.sign(b[1]) * (b - a)), -REAR_LIMIT, REAR_LIMIT),),
                ((tuple(a / 1000), tuple(b / 1000), 0.1),),
                **_block(np.linspace(a, b, 7) - (90, 0, 0), area * third, a),
            )
        parent = body


def _walls():
    """The soft wall on both sides of the mantle, about 50 mm thick, which goes out and in as the animal breathes."""
    begin, end, low, _ = WALL
    x, out = np.linspace(np.mean(begin), np.mean(end), 7), {}
    back, wide, tall = adult.mm("body", "stations").T
    # The middle of the wall lies a little below the skin.
    wide, tall = (0.93 * np.interp(skeleton.TIP - x, back, v) for v in (wide, tall))
    for name, side in (("left", 1), ("right", -1)):
        way = np.array([0, side * np.cos(np.radians(low)), -np.sin(np.radians(low))])
        flank = np.column_stack([x, wide * way[1], tall * way[2]])
        out[f"mantle_{name}"] = Bone(
            "mantle",
            tuple(flank[3] / 1000),
            ((f"mantle_{name}_breath", tuple(way), -BREATH / 1000, BREATH / 1000, "slide"),),
            **_block(flank, np.full(7, 500.0 * 50), flank[3]),
        )
    return out


def bones():
    """Every body of the display model, in meters at life size."""
    tip, mouth = skeleton.TIP, skeleton.MOUTH[0]
    # How far the trunk bends is chosen. Living ones at rest lay their mantle down flat on the sea floor, so it may have
    # been farther, but for that the skin would need folds that the sculpture does not have. The funnel turns where it
    # comes out under the edge of the mantle. Most of it has grown to the head and gives way very little.
    zero, tube, walls = np.zeros(3), funnel()[0][2:], _walls()
    trunk = _trunk(HEAD[0], SOFT_END[0], zero)
    trunk["mass"] -= sum(wall.mass for wall in walls.values())
    out = {
        "mantle": Bone(None, (0, 0, 0), (), ((tuple(HEAD / 1000), tuple(SOFT_END / 1000), 0.48),), **trunk),
        "mantle_end": Bone(
            "mantle", tuple(SOFT_END / 1000), (("mantle_end_lift", "y", -14, 14), ("mantle_end_swing", "z", -14, 14)),
            ((tuple(SOFT_END / 1000), (tip / 1000, 0, 0), 0.38),), **_trunk(SOFT_END[0], tip, SOFT_END),
        ),
        "head": Bone(
            "mantle", tuple(HEAD / 1000), (("head_lift", "y", -14, 14), ("head_swing", "z", -14, 14)),
            ((tuple(HEAD / 1000), (mouth / 1000, 0, 0), 0.48),), **_trunk(mouth, HEAD[0], HEAD),
        ),
        "funnel": Bone(
            "head", tuple(tube[0] / 1000), (("funnel_lift", "y", -5, 4), ("funnel_swing", "z", -10, 10)),
            ((tuple(tube[0] / 1000), tuple(tube[-1] / 1000), 0.06),),
            **_block(tube, np.linspace(9000, 5000, len(tube)), tube[0]),
        ),
    }  # fmt: skip
    out |= walls
    for side in (1, -1):
        _fin(out, side)
    for name in skeleton.ARMS:
        _arm(out, name)
    return ordered(out)


def sweep():
    """The joints that move at the same time when the display model shows what they can do: each stretch of all eight
    arms, each part of both fins, and every other joint alone. {label: [joint, ...]}, where a joint with a minus before
    its name goes the other way."""
    out, arms = {}, skeleton.ARMS
    for bone in bones().values():
        for name, *_ in bone.joints:
            if "_arm_" not in name:
                label = "mantle_breath" if "_breath" in name else re.sub("^(left|right)_(fin_)?", "fins_", name)
                out.setdefault(label, []).append(name)
    for section in SECTIONS:
        out[f"arms_{section}_out"] = [joint(name, section, "lateral") for name in arms]
        # The ring of arms turns as one.
        out[f"arms_{section}_aside"] = [
            ("" if name.startswith("left") else "-") + joint(name, section, "vertical") for name in arms
        ]
    for way in ("lift", "slide"):
        out[f"web_rim_{way}"] = [flap(name, side, f"_{way}") for name in arms for side in ("next", "last")]
    out["cirri_raise"] = [
        raiser(name, section, side, "_raise") for name in arms for section in RAISED for side in ("next", "last")
    ]
    return out


def _shares(at, joints, reach=0.95):
    """How much each body of a chain moves the places at these distances along it: a column for the body before the
    first joint and one behind every joint. A joint shares its bend with the skin almost as far as the next joints
    before and behind it, so that the chain bends in a curve and not in corners."""
    gaps = np.diff(joints)
    before, after = np.append(gaps[:1], gaps), np.append(gaps, gaps[-1:])
    past = np.stack([step(at, j - reach * a, j + reach * b) for j, a, b in zip(joints, before, after)], -1)
    return -np.diff(np.pad(past, ((0, 0), (1, 1)), constant_values=((0, 0), (1, 0))), axis=1)


def _film(hide, side, free, share, tied):
    """The shares of the free places on one side of the web, as if it were a film stretched between those that are held.
    tied says how hard each place is also pulled toward the share that it has already."""
    count = len(hide.v)
    f, pull = hide.f[side[hide.f].all(1)], coo_matrix((count, count))
    for a, b, c in (f.T, np.roll(f, 1, 1).T, np.roll(f, 2, 1).T):
        one, two = hide.v[a] - hide.v[c], hide.v[b] - hide.v[c]
        slope = (one * two).sum(1) / np.maximum(np.linalg.norm(np.cross(one, two), axis=1), 1e-9)
        pull += coo_matrix((np.maximum(slope, 0.02), (a, b)), shape=(count, count))
    free, held = np.flatnonzero(side & free), np.flatnonzero(side & ~free)
    own = (pull + pull.T).tocsr()[free]
    size = np.asarray(own.sum(1)).ravel()
    wanted = own[:, held] @ share[held] + size * tied[free] * share[free]
    share[free] = spsolve((diags(size * (1 + tied[free])) - own[:, free]).tocsc(), wanted)


def _between(hide):
    """How far each place of a web lies on the way from its first arm (0) to the other (1), measured along the pleated
    skin, so that the whole width gives way alike when the arms move apart."""
    web, free = hide.part >= 0, (hide.across > 1) & (hide.across < 2)
    outer, inner = web & ~hide.inside, web & hide.inside
    share, tied = (hide.across >= 1.5).astype(float), np.zeros(len(hide.v))
    _film(hide, outer, free, share, tied)
    # Where the web is a thin sheet its inner side is tied to the outer one, or they would pass through each other. Two
    # folds may lie closer together than the corners of the mesh, so a place in another fold counts as farther away.
    place = np.column_stack([hide.v, 60 * hide.across])
    for k in range(8):
        there, here = np.flatnonzero(outer & (hide.part == k)), np.flatnonzero(inner & free & (hide.part == k))
        gap, near = cKDTree(place[there]).query(place[here], k=4)
        close = 1 / np.maximum(gap, 1) ** 2
        share[here] = (share[there][near] * close).sum(1) / close.sum(1)
        thick = np.linalg.norm(hide.v[there][near[:, 0]] - hide.v[here], axis=1)
        # Near the mouth the two sides would begin to move as one too suddenly, and little tents would stand up there.
        tied[here] = 3 * (1 - step(thick, *SHEET[:2])) * step(hide.far[here], *SHEET[2:])
    _film(hide, inner, free, share, tied)
    return share


def _round(points, s):
    """Which web lies beside places near the mouth, and how far each is on the way from its first arm (0) to the other
    (1), judged by the angle at which they are seen from the axis. s is their distance behind the mouth."""
    middle = skeleton.axis(s)
    turn = np.arctan2(*(points - middle)[:, [2, 1]].T)
    at = np.stack([arm.at(np.maximum(s, 0)) - middle for arm in skeleton.arms().values()], 1)
    # The list of arms runs backward round the body, from the left side of the back down to the belly and up again.
    past = np.mod(np.arctan2(at[..., 2], at[..., 1]) - turn[:, None], 2 * np.pi)
    web, here = past.argmin(1), np.arange(len(points))
    wide = np.mod(past[here, web] - past[here, (web + 1) % 8], 2 * np.pi)
    # On both sides the first sixth of the way still belongs to the arm.
    return web, np.clip((past[here, web] / wide - 0.17) / 0.66, 0, 1)


def _crown(web, share, s, column):
    """The weights of places on the arms and the webs, as if the head had no part in them: in web number web, at a share
    of the way across it and a distance s from the mouth."""
    out, starts = np.zeros((len(web), len(column))), np.array([start for start, *_ in SECTIONS.values()])
    for k, (name, arm) in enumerate(skeleton.arms().items()):
        table = [column[section_body(name, section)] for section in SECTIONS]
        for own, part in ((web == k, 1 - share), (web == (k - 1) % 8, share)):
            shares = _shares(s[own] / arm.length, starts)
            shares[:, 1] += shares[:, 0]
            out[np.ix_(own, table)] += part[own, None] * shares[:, 1:]
    return out


def _web(web, share, s, column):
    """The same with the flaps between the arms, which take the web along near its rim, most of all halfway between two
    arms."""
    out, arms = _crown(web, share, s, column), skeleton.arms()
    for k in range(8):
        own, (one, two) = np.flatnonzero(web == k), between(k)
        long = arms[one[0]].length * (1 - share[own]) + arms[two[0]].length * share[own]
        loose = 0.9 * np.sin(np.pi * share[own]) * step(s[own] / long, *RIM)
        out[own] *= 1 - loose[:, None]
        out[own, column[flap(*one)]] += loose * (1 - share[own])
        out[own, column[flap(*two)]] += loose * share[own]
    return out


def _fins(hide, out, column):
    """Give the fins their skin, from the body that has it so far."""
    x, y, z = hide.v.T
    span = np.abs(y)
    for side, name in ((1, "left"), (-1, "right")):
        some = np.flatnonzero((side * y > 250) & (x > 200) & (x < 1200))
        far, height = span[some], z[some] - adult.mm("fin", "root_height")
        # Skin of the flank above, below, before and behind the root gives way with it, less and less with the distance.
        past = np.maximum(np.maximum(x[some] - 940, 480 - x[some]), 0) * (1 - step(far, 520, 610))
        root = step(far - FIN[0, 1] - 0.5 * np.abs(height) - past, -130, 170)
        middle, outer = (step(far, *place) for place in BLADE)
        parts = {"": root - middle, "_middle": middle - outer, "_outer": outer}
        line = np.interp(far, REAR[:, 1], REAR[:, 0])
        # It sets in slowly, or a dark ear would stand up beside the eye.
        rear = step(line + 60 - x[some], 0, 230) * step(far, 560, 1150)
        out[some] *= (1 - root)[:, None]
        for part, share in parts.items():
            own = np.clip(share, 0, 1)
            if part:
                out[some, column[f"{name}_fin{part}_rear"]] += own * rear
                own = own * (1 - rear)
            out[some, column[f"{name}_fin{part}"]] += own


def _breathing(hide, out, column):
    """Let the soft wall of the mantle go in and out on both sides."""
    x, y, z = hide.v.T
    begin, end, low, wide = WALL
    round_ = np.degrees(np.arctan2(z, np.abs(y))) + low
    share = step(x, *begin) * (1 - step(x, *end)) * (1 - step(np.abs(round_), 0, wide))
    for name, side in (("left", 1), ("right", -1)):
        some = np.flatnonzero((side * y > 0) & (share > 0))
        out[some, column[f"mantle_{name}"]] = out[some, column["mantle"]] * share[some]
        out[some, column["mantle"]] *= 1 - share[some]


def _funnel(hide, out, column):
    """Give the funnel its skin. Its free end moves with it, and the head beside its root gives way."""
    path, wide, tall = (part[2:] for part in funnel())
    some = np.flatnonzero(np.linalg.norm(hide.v - path.mean(0), axis=1) < 450)
    share = np.linspace(0, 1, len(path))
    along = np.interp(-hide.v[some, 0], -path[:, 0], share)
    middle, half = np.stack([np.interp(along, share, line) for line in path.T], -1), np.interp(along, share, wide)
    gap = (hide.v[some] - middle)[:, 1:] / np.column_stack([half, np.interp(along, share, tall)])
    beyond = np.maximum(path[-1, 0] - hide.v[some, 0], 0) / half
    free = step(along, 0.1, 0.8) * (1 - step(np.hypot(np.linalg.norm(gap, axis=1), beyond), 1.15, 2.6))
    out[some] *= (1 - free)[:, None]
    out[some, column["funnel"]] += free


def weights(hide, bodies):
    """How much each body moves each vertex of the skin: a row for every vertex and a column for every body, summing to
    1."""
    column = {name: i for i, name in enumerate(bodies)}
    x, out = hide.v[:, 0], np.zeros((len(hide.v), len(column)))
    back = skeleton.MOUTH[0] - x
    # Arms and web take over behind the eyes, which stay whole with the head, as the lips do with the jaws.
    lips = np.linalg.norm(hide.v - skeleton.MOUTH, axis=1) - 110
    near = np.where(hide.inside, lips, back)
    arms = np.where(hide.inside, step(lips, 20, 600), step(back, -160, 600))
    web = np.flatnonzero(hide.part >= 0)
    arms[web] = np.maximum(arms[web], step(hide.far[web], -160, 600))
    some = np.flatnonzero((arms > 0) & (hide.far < 900))
    out[some] = _crown(*_round(hide.v[some], back[some]), near[some], column)
    laid = step(hide.far[web], 200, np.where(hide.inside[web], 850, 600))[:, None]
    out[web] += laid * (_web(hide.part[web], _between(hide)[web], hide.far[web], column) - out[web])
    out *= arms[:, None]
    # The trunk is one bag of jelly that bends softly at the head and behind the shell.
    head, end = 1 - step(x, *TRUNK["head"]), step(x, *TRUNK["mantle_end"])
    for name, share in (("head", head), ("mantle_end", end), ("mantle", 1 - head - end)):
        out[:, column[name]] += (1 - arms) * share
    _breathing(hide, out, column)
    _fins(hide, out, column)
    _funnel(hide, out, column)
    out[out < 2e-3] = 0
    return out / out.sum(1, keepdims=True)


def _feet(v, f):
    """The piece that each vertex belongs to and the place where each piece stands. The foot is where a piece is
    open."""
    sides = np.sort(np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1)
    edge, count = np.unique(sides, axis=0, return_counts=True)
    rim, (many, piece) = np.unique(edge[count == 1]), pieces(f, len(v))
    foot = np.stack([np.bincount(piece[rim], line, many) for line in v[rim].T], 1)
    return piece, foot / np.bincount(piece[rim], None, many)[:, None]


def standing(v, f, hide, table):
    """The weights of the suckers or of the feet of the cirri: each of them is one stiff piece that moves like the skin
    under its foot. table are the weights of the skin."""
    piece, foot = _feet(v, f)
    # The nearest place on the skin, as shares of the three corners of a triangle.
    skin = hide.f[hide.inside[hide.f].all(1)]
    near = skin[cKDTree(hide.v[skin].mean(1)).query(foot, k=12)[1]]
    a, b, c = (hide.v[near[..., i]] for i in range(3))
    one, two, way = b - a, c - a, foot[:, None] - a
    normal = np.cross(one, two)
    size = (normal * normal).sum(-1)
    second, third = (np.cross(way, two) * normal).sum(-1) / size, (np.cross(one, way) * normal).sum(-1) / size
    share = np.clip(np.stack([1 - second - third, second, third], -1), 0, None)
    share /= share.sum(-1, keepdims=True)
    gap = np.linalg.norm((share[..., None] * hide.v[near]).sum(2) - foot[:, None], axis=-1)
    best = np.arange(len(foot)), gap.argmin(1)
    return (share[best][..., None] * table[near[best]]).sum(1)[piece]


def cirri(threads, hide, table, bodies):
    """The weights of the cirri. The foot of each one stands firm like a sucker. From there to its end the sliding
    bodies beside its arm take more and more of it along, and more of a long one than of a short one.

    threads has the vertices v, the triangles f, and for each vertex its arm (part), how far from the mouth its cirrus
    stands (far) and its place on it from 0 at the foot to 1 (place)."""
    out, column = standing(threads.v, threads.f, hide, table), {name: i for i, name in enumerate(bodies)}
    # Four bodies are enough for a foot. With the sliding ones that makes eight for a vertex at most.
    out[out < np.partition(out, -4, axis=1)[:, [-4]]] = 0
    out /= out.sum(1, keepdims=True)
    piece, foot = _feet(threads.v, threads.f)
    long = np.zeros(len(foot))
    np.maximum.at(long, piece, np.linalg.norm(threads.v - foot[piece], axis=1) / 1000)
    free = np.clip(threads.place, 0, 1) ** BEND * np.minimum(long[piece] / LONGEST, 1)
    for k, (name, arm) in enumerate(skeleton.arms().items()):
        beside = ((foot[piece] - arm.at(threads.far)) * arm.at(threads.far, "side")).sum(1)
        for way in ("next", "last"):
            here = np.flatnonzero((threads.part == k) & (toward(name, way) * beside > 0))
            for section in RAISED:
                held = out[here, column[section_body(name, section)]].copy()
                out[here, column[raiser(name, section, way)]] = held * free[here]
                out[here, column[section_body(name, section)]] = held * (1 - free[here])
    return out


def everything(form, bodies):
    """The weights of the whole animal, from the arrays of form.npz: {part: one row for each vertex}, for the skin, the
    suckers, the cirri, the eyes and the beak."""

    def part(name, *keys):
        return SimpleNamespace(**{key: form[f"{name}_{key}"] for key in keys})

    # Short numbers save a quarter of a gigabyte, and neither MuJoCo nor Blender keeps longer ones.
    hide, names = part("hide", "v", "f", "part", "far", "inside", "across"), list(bodies)
    out = {"hide": weights(hide, names).astype(np.float32)}
    out["suckers"] = standing(form["suckers_v"], form["suckers_f"], hide, out["hide"]).astype(np.float32)
    threads = part("cirri", "v", "f", "part", "far", "place")
    out["cirri"] = cirri(threads, hide, out["hide"], names).astype(np.float32)
    # The eyes and the jaws move as one piece with the head.
    for name in ("eyes", "beak"):
        out[name] = np.repeat(np.eye(len(names), dtype=np.float32)[[names.index("head")]], len(form[f"{name}_v"]), 0)
    return out
