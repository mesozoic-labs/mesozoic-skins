"""Shoulders, arms, hips and legs of the left side. The kit mirrors them.

The flesh round the four long bones and the relief below elbow and knee are placed along these bones, so they follow when
a joint is moved in adult.json. The broad sheets and the single muscles have places of their own.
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
    """A broad sheet of muscle. The rows run downward, each from the back to the front or the other way round.

    Large triangles are enough for so smooth a sheet: they move the skin by 0.6 mm at most and save most of the time.
    """
    c = SPEC[name]
    f.sheet(c["grid"], np.array(c["thickness"], float), blend=blend, spacing=40)


def _relief(f):
    """Muscles, tendons and bony edges below elbow and knee that show through the skin, and the furrows between them.

    Each stands out by so many mm along its line and begins and ends inside the limb.
    """
    c = SPEC["limb_relief"]
    for part in c["raised"].values():
        out = np.array(part["out"], float) / np.linalg.norm(part["out"])
        radii, rise = (np.array(part[k], float) for k in ("radii", "rise"))
        line = np.array([Bone(*part["bone"])(share) for share in part["along"]])
        f.tube(f.trace(line, out, reach=420) - out * (radii - rise)[:, None], radii, blend=part["blend"])
    for part in c["furrows"].values():
        line = [Bone(*part["bone"])(share) for share in part["along"]]
        f.crease(f.trace(line, part["out"], reach=420), part["width"], np.array(part["depth"], float))


def add(f):
    for muscle in entries("muscles").values():
        f.tube(muscle["path"], muscle["radii"], blend=muscle["blend"])
    _muscles(f, "thigh_muscles", 110)
    _limb(f, "thigh", "hip", "knee", 90)
    _limb(f, "shank", "knee", "ankle", 60)
    _muscles(f, "shoulder_muscles", 120)
    _limb(f, "upper_arm", "shoulder", "elbow", 90)
    _limb(f, "forearm", "elbow", "wrist", 60)
    _relief(f)
    feet.hind(foot_frame("hind_foot").on(f))
    feet.hand(foot_frame("hand").on(f))
