"""The hands: a palm with its balls of flesh, and three fingers with their knuckles. The long bones of the arm are in
legs.py, the claws in talons.py and the folds over the joints in folds.py.

Every finger bends about one axis. Its back is the side away from the palm, and all details are laid from that.
"""

import numpy as np

from adult import SPEC, entries, joint
from sculptkit.joints import unit


def fingers():
    """The joints of each finger with the flesh round them: places, half widths and half heights in mm. The last place is
    the tip of the claw."""
    return {
        name: tuple(np.array(c[k], float) for k in ("joints", "half", "high")) for name, c in entries("fingers").items()
    }


def back(places):
    """The direction from the hollow side of a finger to its back: it bends away from it, toward the tip of its claw."""
    line, chord = unit(places[-2] - places[-3]), unit(places[-1] - places[-2])
    return unit(line * (line @ chord) - chord)


def frames(places):
    """At each joint of a finger but the tip of the claw: the way along it, the axis on which it bends, and its back."""
    ways = [unit(b - a) for a, b in zip(places[:-1], places[1:-1])]
    ways = np.array([ways[0], *(unit(a + b) for a, b in zip(ways[:-1], ways[1:])), ways[-1]])
    axis = unit(np.cross(back(places), ways[-1]))
    backs = np.cross(ways, axis)
    return ways, axis, backs / np.linalg.norm(backs, axis=1, keepdims=True)


def _finger(f, places, half, high, c):
    """The flesh of one finger. Over the joints the bones are thick, between them it is slimmer."""
    path = [joint("wrist") + c["from"] * (places[0] - joint("wrist")), *places[:-1]]
    full, wide, tall = [path[0]], [half[0]], [high[0]]
    for i in range(1, len(path)):
        waist = c["waist"] if i > 1 else 1.0
        full += [(path[i - 1] + path[i]) / 2, path[i]]
        wide += [waist * (wide[-1] + half[i - 1]) / 2, half[i - 1]]
        tall += [waist * (tall[-1] + high[i - 1]) / 2, high[i - 1]]
    f.tube(full, tall, c["finger_blend"], flat=wide, flat_axis=frames(places)[1])


def add(f):
    """Lay the palm and the fingers on the end of the forearm."""
    c, wrist, shape = SPEC["hand"]["palm"], joint("wrist"), fingers()
    roots = {name: places[0] for name, (places, _, _) in shape.items()}
    middle = (roots["I"] + roots["II"]) / 2
    path = [
        wrist + c["up_the_arm"] * (joint("elbow") - wrist),
        wrist,
        (wrist + middle) / 2,
        middle - 0.1 * (middle - wrist),
    ]
    f.tube(path, c["half_thick"], c["blend"], flat=c["half_broad"], flat_axis=unit(roots["I"] - roots["II"]))
    for places, half, high in shape.values():
        _finger(f, places, half, high, c)
    for center, radii, blend, pitch in c["balls"]:
        f.ellipsoid(center, radii, blend, pitch=pitch)


def tendons(f):
    """Tendons and knuckles on the back of the hand, and the hollows between them."""
    c = SPEC["hand"]
    for places, half, high in fingers().values():
        _, _, backs = frames(places)
        size = half[0] / 28
        start = joint("wrist") + c["tendon"]["from"] * (places[0] - joint("wrist"))
        line = np.array([start, (start + places[0]) / 2, places[0], (places[0] + places[1]) / 2])
        ups = np.array([backs[0], backs[0], backs[0], unit(backs[0] + backs[1])])
        line = f.trace(line, ups, reach=high[0] + 16)
        f.crease(line, c["tendon"]["half"] * size, -c["tendon"]["high"] * size * np.array([0.1, 1, 0.8, 0.1]))
        for place, up, h, w in zip(places[:-2], backs, high, half):
            f.bump(f.trace([place], up, reach=h + 14)[0], (0.75 * w, 0.75 * w, 0.75 * w), c["knuckle"] * size)
    for line, half, deep in c["hollows"]:
        f.crease(f.trace(line, (0, 1, 0), reach=60), half, deep)
