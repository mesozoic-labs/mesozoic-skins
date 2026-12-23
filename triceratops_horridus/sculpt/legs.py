"""Shoulders, arms, hips and legs of the left side. The kit mirrors them.

Muscles are placed by the bones they run along, so that they follow when a joint is moved in adult.json.
"""

import numpy as np

import feet
from spec import SPEC, Bone, entries, foot_frame


def _sweep(f, points, sections, blend, out=(0, 1, 0)):
    """A limb from top to bottom: half width across, thickness behind and in front of the line, squareness."""
    points, sections = np.asarray(points, float), np.asarray(sections, float)
    f.sweep(points[::-1], sections[::-1], blend=blend, sideways=out)


def _limb(f, name, start, end, blend):
    """The flesh round one long bone: share along it, middle in front and outside, half width, behind, in front."""
    rows = np.array(SPEC["limb_sections"][name], float)
    path = Bone(start, end).path(rows[:, :3])
    _sweep(f, path, np.column_stack([rows[:, 3:], np.full(len(rows), 2.2)]), blend)


def _muscles(f, name, blend):
    """A broad sheet of muscle. The rows run downward, each from the back to the front or the other way round."""
    c = SPEC[name]
    f.sheet(c["grid"], np.array(c["thickness"], float), blend=blend)


def add(f):
    for muscle in entries("muscles").values():
        f.tube(muscle["path"], muscle["radii"], blend=muscle["blend"])
    _muscles(f, "thigh_muscles", 110)
    _limb(f, "thigh", "hip", "knee", 90)
    _limb(f, "shank", "knee", "ankle", 60)
    _muscles(f, "shoulder_muscles", 120)
    _limb(f, "upper_arm", "shoulder", "elbow", 90)
    _limb(f, "forearm", "elbow", "wrist", 60)
    feet.hind(foot_frame("hind_foot").on(f))
    feet.hand(foot_frame("hand").on(f))
