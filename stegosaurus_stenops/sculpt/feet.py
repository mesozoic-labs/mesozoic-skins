"""The left hind foot and the left hand, each in a level frame of its own under ankle and wrist. The kit mirrors them."""

from adult import SPEC, joint
from sculptkit import limbs
from sculptkit.field import rotation
from sculptkit.frames import Frame

PARTS = {"hind_foot": "ankle", "hand": "wrist"}


def frame(part, lift=0.0):
    """The frame of a foot: its zero lies on the ground under the joint, x points along the foot."""
    x, y, _ = joint(PARTS[part])
    return Frame((x, y, lift), rotation(yaw=SPEC[part]["turned_out"]))


def digits(part):
    """The digits of a foot, each with its frame. The hoof of the first finger hangs a little above the ground."""
    c = SPEC[part]
    return {name: (frame(part, digit.get("lift", 0.0)), digit) for name, digit in c["digits"].items()}


def flesh(digit):
    """The digit as limbs.toe() and limbs.skin_edge() take it: the skin covers the rear of the hoof."""
    return digit | {"length": digit["length"] - digit["covered"]}


def add(f, part):
    """Pad and column, the digits that end in hooves, those that only show as low ridges, and what is hollow."""
    c, h = SPEC[part], frame(part).on(f)
    limbs.column(h, c["column"], blend=c["blend"], spacing=5)
    for own, digit in digits(part).values():
        limbs.toe(own.on(f), flesh(digit), blend=c["toe_blend"], size=c["size"])
    for path, radii, blend in c.get("ridges", ()):
        h.tube(path, radii, blend=blend)
    for center, radii, turn, blend in c.get("hollows", ()):
        h.ellipsoid(center, radii, blend=blend, cut=True, yaw=turn)


def hooves(part):
    """The field of each hoof of the left foot and a box round it."""
    size, made = SPEC[part]["size"], {}
    for name, (own, digit) in digits(part).items():
        made[name] = limbs.hoof(own, digit, size)
        if "lift" in digit:  # The kit flattens hooves on the ground. This one hangs above it.
            made[name][0].floor(digit["lift"] + 0.5 * size, blend=13 * size)
    return made
