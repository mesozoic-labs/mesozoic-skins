"""Where everything is: the axis of the body, the eight arms in the pose in which they are sculpted, and every joint.
Millimeters, as sculpted.

An octopus has no bones, and the two shell blades in the back of this one move nothing. So the skeleton is a set of
lines that the flesh follows and that the joints of the rig lie on.

The training model of the main project counts the arms from 0 on, in the order of ARMS:

    arm0 left_1    arm1 left_2     arm2 left_3     arm3 left_4
    arm4 right_4   arm5 right_3    arm6 right_2    arm7 right_1
"""

from functools import cache

import numpy as np

import adult
from sculptkit.arm import laid

#: The middle of the left eyeball.
EYE = adult.value("eye", "center")
#: Going round the mouth, so that neighbors in the list share a sector of the web. 1 is the dorsal pair, 4 the ventral.
ARMS = ("left_1", "left_2", "left_3", "left_4", "right_4", "right_3", "right_2", "right_1")
#: The web between each arm and the next one in the list, A (dorsal) to E (ventral).
SECTORS = ("B", "C", "D", "E", "D", "C", "B", "A")
#: The length to which all tables of an arm belong.
USUAL = adult.value("size", "arm_length")
#: The arms are stored in steps of this many mm. They begin inside the head, this far behind the mouth.
STEP, ROOT = 0.5, 15.0
#: So many degrees an eyeball rolls about the way it looks, to either side.
ROLL = 80


def side_of(name):
    """1 for what is on the animal's left, -1 for the right."""
    return 1 if name.startswith("left") else -1


def _arm(name):
    pair = int(name[-1])
    length = adult.value("arms", "lengths")[pair - 1]
    scale = length / USUAL
    first, next_ = adult.value("arms", "first")
    turn = np.deg2rad(first + next_ * (pair - 1))
    outward = np.array([0.0, side_of(name) * np.sin(turn), np.cos(turn)])

    # The line that the arm would follow without its own small bends: in the plane of its base and the body axis.
    fine = 0.1
    s = np.arange(-round((ROOT + 5) / fine), round((length + 4) / fine) + 1) * fine
    lean = np.deg2rad(adult.curve(adult.value("arms", "path"))(s / scale))
    mouth = round((ROOT + 5) / fine)
    x, r = (np.concatenate([[0], np.cumsum(0.5 * fine * (v[1:] + v[:-1]))]) for v in (np.cos(lean), np.sin(lean)))
    x, r = x - x[mouth], r - r[mouth] + adult.value("arms", "ring")
    line = x[:, None] * (1.0, 0, 0) + r[:, None] * outward

    along = np.arange(-ROOT, length + 2, STEP)
    wide, tall = adult.curve(adult.value("arms", "stations"))(along / scale).T
    curls = adult.SPEC["arms"]["curls"]["value"][name]
    return laid(name, pair, length, line, line * (1.0, 0, 0), mouth, along, wide, tall, curls)


@cache
def arms():
    """All eight arms, in the order of ARMS."""
    return {name: _arm(name) for name in ARMS}


def starts(name):
    """How far from the mouth the joints of an arm lie."""
    return adult.value("arms", "joints") * arms()[name].length / USUAL


def belly(name):
    """1 if the side of an arm, as arm.py of the kit has it, is the one toward the belly of the animal, which is so on
    the left, and -1 if it is the one toward the back."""
    return side_of(name)


def _mirrored(place):
    return np.asarray(place) * (1, -1, 1)


def _hinge(axis, side):
    """An axis of the left side for either side, so that equal turns make a mirrored pose."""
    axis = np.asarray(axis, float) / np.linalg.norm(axis)
    return tuple(axis if side > 0 else axis * (-1, 1, -1))


def bodies():
    """Everything that moves: {name: (parent, place in mm, hinges)}. A hinge is its name, its axis, and how far it turns
    at least and at most, in degrees. They all lie where the evidence has them, and equal turns on the left and on the
    right are mirrored. The first one is the root.

    A positive turn bends the head and the mantle toward the belly or to the left, an arm toward its suckers or toward
    the back of the animal, lifts a fin or folds it toward the mantle tip, and lowers the funnel or turns it to the
    left.
    """
    limits, place = adult.SPEC["joints"]["limits"]["value"], {}
    for name, _, *at in adult.SPEC["joints"]["body"]["value"]:
        place[name] = np.array(at, float)
    out = {"mantle": (None, place["neck_rear"], ())}
    down, left, over = (0, 1, 0), (0, 0, 1), (1, 0, 0)
    parent = "mantle"
    for joint, body in (("neck_rear", "head_rear"), ("neck_mid", "head"), ("neck_front", "head_front")):
        least, most, aside, roll = limits[joint][1], limits[joint][0], limits[joint][2], limits[joint][3]
        hinges = (
            (f"{body}_nod", down, -least, most),
            (f"{body}_swing", left, -aside, aside),
            (f"{body}_roll", over, -roll, roll),
        )
        out[body] = (parent, place[joint], hinges)
        parent = body
    parent = "mantle"
    for i, most in enumerate(limits["mantle"], 1):
        # The mantle points to -x, so the same turns have the opposite sense there.
        hinges = (f"mantle_{i}_nod", (0, -1, 0), -most, most), (f"mantle_{i}_swing", (0, 0, -1), -most, most)
        out[f"mantle_{i}"] = (parent, place[f"mantle_{i}"], hinges)
        parent = f"mantle_{i}"
    parent = "head_rear"
    for i, (at, (fall, lift, aside)) in enumerate(zip(adult.value("joints", "funnel"), limits["funnel"]), 1):
        hinges = (f"funnel_{i}_nod", down, -lift, fall), (f"funnel_{i}_swing", left, -aside, aside)
        out[f"funnel_{i}"] = (parent, at, hinges)
        parent = f"funnel_{i}"
    for name, side in (("left", 1), ("right", -1)):
        eye = EYE if side > 0 else _mirrored(EYE)
        up = np.deg2rad(adult.value("eye", "looks_up"))
        sight = _hinge((0, np.cos(up), np.sin(up)), side)
        out[f"{name}_eye"] = ("head", eye, ((f"{name}_eye_roll", sight, -ROLL, ROLL),))
        rear, front = adult.value("fin", "root")
        for i, (at, key) in enumerate(zip(adult.value("joints", "fin"), ("fin_root", "fin_tip"))):
            up, low, last = limits[key]
            body = f"{name}_fin" + "_tip" * i
            # The blade of a fin rises outward by 10 degrees.
            root = np.array([1.0, 0, 0]) if i else front - rear
            blade = np.cross(root, (0, np.cos(np.deg2rad(10)), np.sin(np.deg2rad(10))))
            more = (f"{body}_fold", _hinge(blade, side), 0, last)
            if i:
                more = f"{body}_twist", _hinge((0, 1, 0.18), side), -last, last
            hinges = (f"{body}_lift", _hinge(root, side), -low, up), more
            out[body] = (f"{name}_fin" if i else "mantle_3", at if side > 0 else _mirrored(at), hinges)
    for name, arm in arms().items():
        parent = "head_front"
        for i, (s, most) in enumerate(zip(starts(name), limits["arm"])):
            body = f"{name.replace('_', '_arm_')}_section_{i}"
            side, away = arm.at(s, "side"), arm.at(s, "out") * -belly(name)
            bend = body.replace("section", "bend")
            hinges = [(f"{bend}_lateral", tuple(side), -most, most), (f"{bend}_vertical", tuple(away), -most, most)]
            if i:
                twist = limits["arm_twist"]
                hinges.append((f"{bend}_twist", tuple(np.cross(side, arm.at(s, "out"))), -twist, twist))
            out[body] = (parent, arm.at(s), tuple(hinges))
            parent = body
    return out
