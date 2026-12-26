"""The proportions of the adult: adult.json, and the frames that follow from it."""

import json
from pathlib import Path

import numpy as np

from sculptkit.field import rotation
from sculptkit.frames import Frame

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
    """The frame of the head: its zero is the foremost bone of the beak, x runs forward along the skull."""
    c = SPEC["head"]
    return Frame(c["tip"], rotation(pitch=c["pitch"]))


def hinge():
    """The middle between the two joints of the jaw, in the frame of the head."""
    return head_frame().back(joint("jaw_joint") * (1, 0, 1))
