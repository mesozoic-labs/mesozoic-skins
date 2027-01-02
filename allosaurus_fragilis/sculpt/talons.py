"""The claws of hands and feet and the skin at their roots.

Each claw stands in the frame of its last bone: x along the finger or toe, z on its back. The claws of the fingers hang
from the end of it in a wide hook. Those of the toes are broad, low and blunt and touch the ground lightly.
"""

from functools import cache

import numpy as np

import arms
import feet
from adult import SPEC
from sculptkit import horns, parts
from sculptkit.claws import Claw
from sculptkit.field import rotation
from sculptkit.frames import Frame
from sculptkit.joints import unit

#: Rows of vertices along a claw and round it.
MESH = {"finger": (34, 24), "toe": (24, 20)}
#: How deep the groove on each side of a finger's claw is, as a share of half its width.
GROOVE = 0.14
#: The claw of a toe at size 1: by how many degrees it bends, its height and width in mm at the root, and how much
#: narrower it is along its lower edge.
TOE_ARC, TOE_HEIGHT, TOE_WIDTH, TOE_KEEL = 62, 38, 42, 0.12


def _of_finger(places, c):
    """The claw of a finger and its frame. It slides ahead of the joint until its tip lies where the evidence has it."""
    line, chord, up = unit(places[-2] - places[-3]), unit(places[-1] - places[-2]), arms.back(places)
    own = Frame(places[-2], [line, np.cross(up, line), up])
    way, far = own.rows @ chord, c["reach"]
    for ahead in np.linspace(0, 0.3, 100) * c["length"]:
        claw = Claw(
            ahead * way,
            (ahead + 50) * way,
            (1, 0, 0),
            c["length"],
            c["arc"],
            c["height"],
            c["width"],
            c["blunt"],
            groove=GROOVE,
        )
        if np.linalg.norm(claw.middle(1.0)) >= far:
            break
    return claw, own


def _of_toe(places, c, hangs):
    """The claw of a toe and its frame. It is turned down until its tip touches the ground, unless the toe hangs."""
    joint, tip = places[-2], places[-1]
    if hangs:
        line, chord = unit(joint - places[-3]), unit(tip - joint)
        turned = line * (line @ chord) - chord
        up = unit(turned) if np.linalg.norm(turned) > 0.05 else unit(np.cross(line, (0, 1, 0)))
    else:
        line, chord = unit((tip - joint) * (1, 1, 0)), unit(tip - joint)
        up = unit((0, 0, 1) - line * line[2])
    own = Frame(joint, [line, np.cross(up, line), up])
    s, way = c["size"], own.rows @ chord
    for down in np.arange(0, 40):
        lower = way @ rotation(pitch=-down)
        claw = Claw(
            10 * s * way,
            10 * s * way + 60 * s * lower,
            (0, 0, 1),
            c["length"],
            TOE_ARC,
            TOE_HEIGHT * s,
            TOE_WIDTH * s,
            c["blunt"],
            TOE_KEEL,
        )
        if hangs or own(claw.mesh(*MESH["toe"])[0])[:, 2].min() < 1.5:
            break
    return claw, own


@cache
def claws():
    """Every claw of the left side: its kind, the Claw, its frame, half the width of its knuckle, and the numbers of the
    skin at its root."""
    made = {}
    for name, (places, half, _) in arms.fingers().items():
        c = SPEC["finger_claws"][name]
        claw, own = _of_finger(places, c)
        s, deep = (2 * half[-2] + 8) / 48, claw.height
        skin = {"edge": 0.12 * c["length"], "tilt": 0, "height": 5 * s, "seed": c["seed"]}
        skin["flare"] = [[-0.45 * deep, 5 * s], [-0.25 * deep, 6 * s], [-0.1 * deep, 4 * s], [0, s]]
        made[f"finger_{name}"] = "finger", claw, own, half[-2] + 4, s, skin
    for name, (places, *_) in feet.toes().items():
        c = SPEC["toe_claws"][name]
        claw, own = _of_toe(places, c, name == "I")
        s = c["size"]
        skin = {"edge": 18 * s, "tilt": 5 * s, "height": 2.2 * s, "seed": c["seed"]}
        skin["flare"] = [[-40 * s, 1.6 * s], [-20 * s, 4 * s], [-8 * s, 3.2 * s], [0, 0.4 * s]]
        made[f"toe_{name}"] = "toe", claw, own, 24 * s, 0.85 * s, skin
    for *_, s, skin in made.values():
        skin |= {
            "saddle": 0,
            "highest": -90,
            "uneven": 1.2 * s,
            "length": 20 * s,
            "blend": 5 * s,
            "flare_blend": 10 * s,
        }
        skin["wrinkles"] = [[16 * s, 2.6 * s, 1.2 * s], [28 * s, 3.2 * s, 1.4 * s]]
    return made


def add_roots(f):
    """The flesh that carries the claws of the fingers: the last joint, and under it the knob where the tendon ends that
    bends the claw. The root of the claw stands askew before the joint, higher behind and lower in front. The flesh
    follows it and ends a little behind it, or it would swallow the back of the claw and the skin that ends there."""
    shape = arms.fingers()
    for name, (kind, claw, own, knuckle, s, _) in claws().items():
        if kind != "finger":
            continue
        _, half, high = shape[name.removeprefix("finger_")]
        deep, wide, h = claw.height, claw.width, own.on(f)
        flat = [half[-2], knuckle, wide / 2 + 3]
        path = [(-55 * s, 0, 0), (-14 * s, 0, -2 * s), claw.middle(0.0) - 0.3 * deep * claw.along]
        h.tube(path, [high[-2] - 9 * s, high[-2], deep / 2 - 2 * s], 10 * s, flat=flat, flat_axis=(0, 1, 0))
        # The pad runs from the finger on to that knob, so that the skin on this side has no gap in front of it.
        tall = high[-2]
        pad = [
            (-74 * s, 0, -0.30 * tall),
            (-36 * s, 0, -0.52 * tall),
            claw.middle(0.0) - 0.30 * deep * claw.up - 0.14 * deep * claw.along,
        ]
        h.tube(
            pad,
            [0.45 * tall, 0.56 * tall, 0.24 * deep],
            14 * s,
            flat=[0.5 * knuckle, 0.8 * knuckle, 0.74 * knuckle],
            flat_axis=(0, 1, 0),
        )


def add_collars(f):
    """The skin that ends on the claws, first all rolls and then the wrinkles behind them."""
    for _, claw, own, _, _, skin in claws().values():
        horns.collar(own.on(f), claw.cone(), skin, (1, -1))
    for kind, claw, own, _, s, skin in claws().values():
        size = s / 0.85
        near = (0.2 * claw.width, 0.5 * claw.height) if kind == "finger" else (8 * size, 24 * size)
        horns.wrinkles(own.on(f), claw.cone(), skin, (1, -1), inside=near[0], reach=near[1])


def edges():
    """Places along the edge of the skin on every claw of the left side."""
    turn = np.linspace(0, 2 * np.pi, 96)
    return np.vstack([own(claw.cone()(horns.line(skin, turn), turn)) for _, claw, own, _, _, skin in claws().values()])


def horn():
    """The claws of both sides in one mesh, and which claw each vertex belongs to: first the left hand and the left foot,
    then the right ones."""
    made = []
    for side in (1, -1):
        for kind, claw, own, *_ in claws().values():
            v, f, _ = claw.mesh(*MESH[kind])
            made.append((own(v) * (1, side, 1), f if side > 0 else f[:, ::-1]))
    v, f = parts.joined(*made)
    return v, f, np.repeat(np.arange(len(made)), [len(one[0]) for one in made])
