"""The teeth: 22 above and 16 below on each side, each in its own state of growth.

A tooth is a claw of the kit with another outline: a blade that stays long almost to its tip. The places are the same on
both sides. How far each tooth has grown out is not, as in every living jaw that changes its teeth.
"""

from functools import cache

import numpy as np
from scipy.interpolate import PchipInterpolator

from adult import SIDES, SPEC, head_frame
from sculptkit import parts
from sculptkit.claws import Claw

#: Rows of vertices along a tooth and round it.
MESH = 10, 12


@cache
def _outline():
    c = SPEC["teeth"]["shape"]
    return [PchipInterpolator(c["at"], c[name]) for name in ("length", "width")]


class Tooth(Claw):
    """A blade that stays long almost to its tip, where a claw grows thinner all the way."""

    def size(self, t):
        long, wide = (np.maximum(line(np.clip(t, 0, 1)), self.blunt) for line in _outline())
        return self.height * long, self.width * wide


@cache
def row(name):
    """The teeth of the upper or the lower jaw on the left: x, y and height of the edge of the bone, length and width of
    the base, the way from there to the tip of the full-grown tooth, and by how many degrees its outer face is turned
    forward."""
    return np.array(SPEC["teeth"][name], float)


def shape(r, up, grown):
    """One tooth in the frame of the head. One that still grows stands deeper in the bone."""
    middle, tip, long, wide = r[:3], r[:3] + r[5:8], r[3], r[4]
    a = np.deg2rad(r[8])
    ahead = np.array((np.cos(a), -np.sin(a), 0))  # The front teeth stand across the snout.
    front = tip - (middle + long / 2 * ahead)  # The front edge, from the bone to the tip.
    half = np.arctan2(-front @ ahead, front[2] * up)  # So far that edge leads back. At the bone it stands upright.
    base = middle + 0.08 * long * ahead  # The front edge of a Claw begins 0.42 of its height above its base.
    bent = np.linalg.norm(front) * half / np.sin(half)
    out = np.array((0, 0, up))
    claw = Tooth(base, base + front, ahead, bent, 2 * np.degrees(half), long, wide, SPEC["teeth"]["blunt"], 0.3, 0.0)
    v, f, uv = claw.mesh(*MESH)
    v = v - (1 - grown) * (tip - middle)
    # What stands in the gum gets slimmer and goes deeper, or it would come out through the lip or into the next tooth.
    high = (v - middle) @ out
    low = np.clip(1 - high / (0.25 * long), 0, 1)[:, None]
    root = middle + high[:, None] * out
    return v + low * (SPEC["teeth"]["root"]["slimmer"] * (root - v) - SPEC["teeth"]["root"]["deep"] * out), f, uv


def meshes(name):
    """The teeth of the upper or the lower jaw, both sides, in the axes of the animal."""
    made, up = [], -1.0 if name == "upper" else 1.0
    for side, word in SIDES:
        rows, states = row(name), SPEC["teeth"]["grown"][name][word]
        if len(rows) != len(states):
            raise ValueError(f"teeth.grown.{name}.{word} has {len(states)} numbers for {len(rows)} teeth")
        for r, grown in zip(rows, states):
            v, f, _ = shape(r, up, grown)
            made.append((v * (1, side, 1), f if side > 0 else f[:, ::-1]))
    v, f = parts.joined(*made)
    return head_frame()(v), f
