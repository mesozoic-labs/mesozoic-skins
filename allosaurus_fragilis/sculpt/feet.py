"""The feet: three toes on pads that give under the load, and the first toe that hangs free on the inner side.

A toe is a cord of flesh along its bones, broader and higher over the joints than between them. It reaches down almost to
the ground. Under the joints lie the pads. They reach a little below the ground and Field.floor() cuts them flat, as the
weight does. The creases between them come after that, or the ground would fill them.
"""

import numpy as np

from adult import SPEC, entries
from sculptkit.joints import unit


def toes():
    """The joints of each toe with the flesh round them: places, half widths and heights over the joints in mm. The last
    place is the tip of the claw."""
    return {
        name: tuple(np.array(c[k], float) for k in ("joints", "half", "above")) for name, c in entries("toes").items()
    }


def frames(places):
    """At each joint of a toe but the tip of its claw: the way along it, the level axis on which it bends, and up."""
    ways = [unit(b - a) for a, b in zip(places[:-1], places[1:-1])]
    ways = np.array([ways[0], *(unit(a + b) for a, b in zip(ways[:-1], ways[1:])), ways[-1]])
    axis = unit(np.cross((0, 0, 1), unit(places[-2] - places[0])))
    ups = np.cross(ways, axis)
    return ways, axis, ups / np.linalg.norm(ups, axis=1, keepdims=True)


def _toe(f, places, half, above, c):
    """One toe. c["dip"] and c["waist"] say how much lower and slimmer it is halfway between two joints. It begins hidden
    in the middle foot and closes round the root of the claw."""
    path, wide, high = [places[0]], [half[0]], [above[0]]
    for i in range(1, len(places)):
        path += [(places[i - 1] + places[i]) / 2, places[i]]
        wide += [0.5 * (half[i - 1] + half[i]) * c["waist"], half[i]]
        high += [0.5 * (above[i - 1] + above[i]) * c["dip"], above[i]]
    path = np.array(path)
    low = path[:, 2] - np.interp(np.linspace(0, 1, len(path)), [0, 0.35, 1], c["clear"])
    rows = np.column_stack([wide, high, low])
    for share, ahead in c["end"]:
        path = np.vstack([path, path[len(wide) - 1] + ahead * unit(places[-1] - places[-2])])
        rows = np.vstack([rows, share * rows[len(wide) - 1]])
    back, inward, up = c["root"]
    path = np.vstack([places[0] + (back, inward * (toes()["III"][0][0, 1] - places[0, 1]), up), path])
    rows = np.vstack([c["hidden"] * rows[0], rows])
    way = unit((places[-1] - places[0]) * (1, 1, 0))
    rows = np.column_stack([rows, np.full(len(rows), c["square"])])
    f.sweep(path, rows, c["blend"], sideways=(-way[1], way[0], 0))


def add(f):
    """Lay the toes, the flesh of the middle foot over them and the pads under them."""
    foot = SPEC["foot"]
    c = foot["pads"]
    for name, (places, half, above) in toes().items():
        if name == "I":  # It grows out of the middle foot, where its short bone lies.
            path, own = np.vstack([places[0] + foot["first_toe"], places[:-1]]), [0, *range(len(places) - 1)]
            f.tube(path, above[own], blend=18, flat=half[own], flat_axis=(0, 1, 0))
        else:
            _toe(f, places[:-1], half[:-1], above[:-1], foot["toe_shape"])
    for center, radii, blend, turn in foot["flesh"]:
        f.ellipsoid(center, radii, blend, yaw=turn)
    for x, y, long, wide, turn, high, blend in c["rows"]:
        f.ellipsoid((x, y, c["middle"] * high), (long, wide, high), blend, yaw=turn)


def tendons(f):
    """The tendons that spread over the front of the foot to the toes, and the hollows between them."""
    for line, outs, half, high in SPEC["foot"]["tendons"]:
        f.crease(f.trace(line, outs, reach=90), half, high)


def creases(f):
    """The deep creases between the pads. They run across the sole from one side of the toe to the other."""
    c = SPEC["foot"]["pads"]["creases"]
    shape = toes()
    for name, bones in c["under"].items():
        places, half, _ = shape[name]
        way = unit((places[-2] - places[0]) * (1, 1, 0))
        across = np.array((-way[1], way[0], 0))
        for i in bones:
            middle = (places[i] + places[i + 1]) / 2 * (1, 1, 0) + (0, 0, 16)
            turn = np.radians(np.linspace(-100, 100, 21))
            near = half[i] + 14  # From farther out the search would end on the next toe.
            line = [f.trace([middle], across * np.sin(a) - np.array((0, 0, np.cos(a))), reach=near) for a in turn]
            fade = np.interp(np.abs(np.degrees(turn)), [0, 60, 100], [1, 0.8, 0])
            f.crease(np.vstack(line), c["width"], c["depth"] * fade)
