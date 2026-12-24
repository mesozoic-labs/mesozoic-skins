"""The proportions of the adult: adult.json, and the frames that follow from it."""

import json
from pathlib import Path

import numpy as np

from frames import Frame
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
    rows = rotation(pitch=-skull["nose_down"])
    scale = skull["length"] / skull["length_of_original_skull"]
    origin = joint("head") - scale * np.array(skull["condyle"], float) @ rows
    return Frame(origin, rows, scale)


def turned_jaw(points, angle):
    """Places of the lower jaw in the skull frame when the mouth is opened by angle degrees. angle may differ by point."""
    hinge = head_frame().back(joint("jaw_joint") * (1, 0, 1))
    away, a = np.asarray(points, float) - hinge, -np.deg2rad(angle)
    x, y, z = np.moveaxis(away, -1, 0)
    return np.stack([x * np.cos(a) - z * np.sin(a), y, x * np.sin(a) + z * np.cos(a)], -1) + hinge


def foot_frame(part):
    """A foot or a hand on the ground: turned outward, and placed so that its ankle or wrist meets the leg."""
    c = SPEC[part]
    rows = rotation(yaw=c["turned_out"])
    above = np.array([*c["under_joint"], 0], float)
    at = joint({"hind_foot": "ankle", "hand": "wrist"}[part]) * (1, 1, 0)
    return Frame(at - above @ rows, rows)


class Bone:
    """Places round a bone: a share of the way along it, then mm to the front of it and mm outward."""

    def __init__(self, start, end, out=(0, 1, 0)):
        self.start, self.end = joint(start), joint(end)
        along = (self.end - self.start) / np.linalg.norm(self.end - self.start)
        self.along = along
        self.front = np.cross(np.asarray(out, float), along)
        self.front *= np.sign(self.front[0]) / np.linalg.norm(self.front)
        self.out = np.cross(along, self.front)
        self.out *= np.sign(self.out[1]) / np.linalg.norm(self.out)

    def __call__(self, share, front=0.0, out=0.0):
        return self.start + share * (self.end - self.start) + front * self.front + out * self.out

    def path(self, rows):
        return np.array([self(*row) for row in rows])
