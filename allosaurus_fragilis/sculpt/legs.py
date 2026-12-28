"""The flesh of the long bones: thigh, shank and middle foot, upper arm and forearm, each round the line between two
joints. The muscles that shape them lie on top: see muscles.py."""

from adult import SPEC, entries, joint
from sculptkit import limbs


def add(f):
    """Thigh, shank and middle foot, upper arm and forearm, and then what fills the bend at each joint between them."""
    for part in entries("limbs").values():
        limbs.limb(f, joint(part["from"]), joint(part["to"]), part["rows"], part["blend"])
    for name, off, radii, blend in SPEC["bends"]["rows"]:
        f.ellipsoid(joint(name) + off, radii, blend)
