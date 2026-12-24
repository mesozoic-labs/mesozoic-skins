"""The joints: which parts of the animal move, where they turn and how far.

There are no bones to copy. Inside the mantle lies one stiff saddle of cartilage that carries the fins, everything else bends
wherever muscle pulls. So each soft part gets a chain of joints on its middle line, close enough together to bend in a curve.

The names of the training model of mesozoic-labs are kept: mantle, left_fin, right_fin and the four sections of its long and
its curled arms. Bodies with a letter behind the number, and those with other names, are extra ones between them.
"""

import numpy as np

import adult
import fins
import skeleton
from body import funnel
from sculptkit.rig import Bone, ordered

#: Kilograms in a cubic metre of sea water. The animal is as dense as the sea it floats in.
WATER = 1025.0
#: The arms of the training model stand at 0, 45, 90 ... degrees round the mouth. In a real octopus a sector of the web lies on
#: the upper and the lower midline, so every arm is turned by half a step, 22.5 degrees, from the one whose name it takes.
NAMES = {
    "left_2": ("long", 0), "left_1": ("curled", 0), "right_1": ("long", 1), "right_2": ("curled", 1),
    "right_3": ("long", 2), "right_4": ("curled", 2), "left_4": ("long", 3), "left_3": ("curled", 3),
}  # fmt: skip
#: Sections of an arm: where each starts as a share of the arm, and how far its first joint turns outward, inward and to either
#: side, in degrees. The four with plain numbers start where they do in the training model.
SECTIONS = {
    "1": (0.0, 30, 8, 10), "1b": (0.11, 30, 12, 15), "2": (0.215, 25, 25, 25), "2b": (0.35, 25, 25, 20), "3": (0.482, 25, 25, 25),
    "3b": (0.58, 25, 28, 20), "3c": (0.675, 28, 32, 22), "4": (0.766, 30, 36, 25), "4b": (0.84, 34, 40, 28), "4c": (0.9, 38, 45, 30),
    "4d": (0.95, 40, 50, 30),
}  # fmt: skip
#: Joints of the body in mm: the soft end behind the shell, and the head.
SOFT_END, HEAD = np.array([1130.0, 0, 0]), np.array([230.0, 0, 0])
#: The three parts of a fin seen from above, in mm: from its hinge on the shell over the end of its stiff part and the place
#: where the thin blade bends to the tip.
FIN = np.array([[760.0, 430], [715, 800], [640, 1130], [544, 1640]])


def _block(points, areas, at):
    """Mass, its middle from the joint and the box it fills, for flesh along a line with these cross sections in square mm."""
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
    arm, (kind, number) = skeleton.arms()[name], NAMES[name]
    starts = [share for share, *_ in SECTIONS.values()] + [1.0]
    thick = adult.curve(adult.value("web", "thickness"))
    parent = "head"
    for i, (section, (share, outward, inward, aside)) in enumerate(SECTIONS.items()):
        s = np.linspace(share, starts[i + 1], 9) * arm.length
        point, wide, tall = arm.at(s), arm.at(s, "wide"), arm.at(s, "tall")
        # The web that hangs on this arm, about as wide as the arm and twice as wide again in its folds.
        web = 1000 * thick(np.clip(s / arm.length / 0.91, 0, 1)) * 2.2 * wide * (s < 0.91 * arm.length)
        joint = "bend_0" if section == "1" else f"bend_{int(section[0]) - 1}"
        joint = f"{kind}_arm_{joint}{section[1:]}"
        side, out = arm.at(s[0], "side"), arm.at(s[0], "out")
        body = f"{kind}_arm_section_{section}_{number}"
        bones[body] = Bone(
            parent,
            tuple(point[0] / 1000),
            (
                # As in the training model a positive turn is inward for the first joint and toward the next arm for the second.
                (f"{joint}_lateral_{number}", tuple(side), -outward, inward),
                (f"{joint}_vertical_{number}", tuple(out), -aside, aside),
            ),
            # Two cylinders, because the tips curl.
            tuple(
                (tuple(a / 1000), tuple(b / 1000), 0.25 * float(np.mean(wide + tall)) / 1000)
                for a, b in (point[[0, 4]], point[[4, 8]])
            ),
            **_block(point, 0.795 * wide * tall + web, point[0]),
        )
        parent = body


def _fin(bones, side):
    name, turn = ("left", 1) if side > 0 else ("right", -1)
    # The hinge lies on the shell. From there on the joints follow the blade as it is held.
    place = fins.raised(side, FIN)
    place[0] = FIN[0, 0], side * FIN[0, 1], adult.mm("fin", "root_height")
    outline, thick = adult.mm("fin", "outline"), adult.mm("fin", "thickness")
    end = outline[:, 1].argmax()
    parent = "mantle"
    limits = ((60, 65), (35, 18), (45, 22))
    for i, (part, (flap, twist)) in enumerate(zip(("", "_middle", "_outer"), limits)):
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
            **_block(way, area, a),
        )
        parent = body


def bones():
    """Every body of the display model, in metres at life size."""
    tip, mouth = skeleton.TIP, skeleton.MOUTH[0]
    # The funnel turns where it comes out under the edge of the mantle.
    zero, tube = np.zeros(3), funnel()[0][2:]
    out = {
        "mantle": Bone(None, (0, 0, 0), (), (((HEAD[0] / 1000, 0, 0), (SOFT_END[0] / 1000, 0, 0), 0.48),), **_trunk(HEAD[0], SOFT_END[0], zero)),
        "mantle_end": Bone(
            "mantle", tuple(SOFT_END / 1000), (("mantle_end_lift", "y", -14, 14), ("mantle_end_swing", "z", -14, 14)),
            ((tuple(SOFT_END / 1000), (tip / 1000, 0, 0), 0.38),), **_trunk(SOFT_END[0], tip, SOFT_END),
        ),
        "head": Bone(
            "mantle", tuple(HEAD / 1000), (("head_lift", "y", -14, 14), ("head_swing", "z", -14, 14)),
            ((tuple(HEAD / 1000), (mouth / 1000, 0, 0), 0.48),), **_trunk(mouth, HEAD[0], HEAD),
        ),
        "funnel": Bone(
            "head", tuple(tube[0] / 1000), (("funnel_lift", "y", -20, 25), ("funnel_swing", "z", -35, 35)),
            ((tuple(tube[0] / 1000), tuple(tube[-1] / 1000), 0.06),), **_block(tube, np.linspace(9000, 5000, len(tube)), tube[0]),
        ),
    }  # fmt: skip
    for side in (1, -1):
        _fin(out, side)
    for name in NAMES:
        _arm(out, name)
    return ordered(out)
