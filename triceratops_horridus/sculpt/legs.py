"""Shoulders, arms, hips and legs of the left side. The kit mirrors them.

The flesh round the four long bones and the relief below elbow and knee are placed along these bones, so they follow when
a joint is moved in adult.json. The broad sheets and the single muscles have places of their own.
"""

import numpy as np

import feet
from sculptkit import limbs
from spec import SPEC, entries, foot_frame, joint


def _limb(f, name, start, end, blend):
    limbs.limb(f, joint(start), joint(end), SPEC["limb_sections"][name], blend)


def _muscles(f, name, blend):
    """A broad sheet of muscle. The rows run downward, each from the back to the front or the other way round.

    Large triangles are enough for so smooth a sheet: they move the skin by 0.6 mm at most and save most of the time.
    """
    c = SPEC[name]
    f.sheet(c["grid"], np.array(c["thickness"], float), blend=blend, spacing=40)


def add(f):
    for muscle in entries("muscles").values():
        f.tube(muscle["path"], muscle["radii"], blend=muscle["blend"])
    _muscles(f, "thigh_muscles", 110)
    _limb(f, "thigh", "hip", "knee", 90)
    _limb(f, "shank", "knee", "ankle", 60)
    _muscles(f, "shoulder_muscles", 120)
    _limb(f, "upper_arm", "shoulder", "elbow", 90)
    _limb(f, "forearm", "elbow", "wrist", 60)
    c = SPEC["limb_relief"]
    limbs.relief(f, c["raised"].values(), c["furrows"].values(), joint, reach=420)
    feet.hind(foot_frame("hind_foot").on(f))
    feet.hand(foot_frame("hand").on(f))
