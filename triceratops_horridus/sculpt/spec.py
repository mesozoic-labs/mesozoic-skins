"""The proportions of the adult: adult.json, and the frames that follow from it."""

import json
from pathlib import Path

import numpy as np

from sculptkit import frames, jaws
from sculptkit.field import rotation

SPEC = json.loads((Path(__file__).resolve().parent / "adult.json").read_text(encoding="utf-8"))
#: These entries of a section tell where its numbers come from.
ORIGIN = ("basis", "confidence", "range", "sources", "notes")


def entries(section):
    """The numbers of a section of adult.json without the words on their origin."""
    return {name: value for name, value in SPEC[section].items() if name not in ORIGIN}


def joint(name):
    """A joint in the millimeters of the sculpt. adult.json gives the joints of the left side in meters."""
    return 1000 * np.array(SPEC["joints"][name], float)


def head_frame():
    """Skull coordinates to the animal: the occipital condyle sits on the neck and the beak points down."""
    skull = SPEC["skull"]
    scale = skull["length"] / skull["length_of_original_skull"]
    return frames.at_joint(joint("head"), skull["condyle"], rotation(pitch=-skull["nose_down"]), scale)


def hinge():
    """The middle between both joints of the jaw in the skull frame."""
    return head_frame().back(joint("jaw_joint") * (1, 0, 1))


def turned_jaw(points, angle):
    """Places of the lower jaw in the skull frame when the mouth is opened by angle degrees. angle may differ by point."""
    return jaws.turned(points, hinge(), angle)


def foot_frame(part):
    """A foot or a hand on the ground: turned outward, and placed so that its ankle or wrist meets the leg."""
    c, at = SPEC[part], joint({"hind_foot": "ankle", "hand": "wrist"}[part])
    return frames.at_joint(at * (1, 1, 0), (*c["under_joint"], 0), rotation(yaw=c["turned_out"]))
