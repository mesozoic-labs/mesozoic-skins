"""Paint what is hard: the horn of the two crests, the claws and the teeth. All colors are chosen.

The ribs of the crests stand as close together as the grooves on the bone under them. fibers.py of the kit paints the
claws.
"""

from functools import cache

import numpy as np

import head
import talons
import teeth
from adult import SIDES, SPEC, head_frame
from colors import TONE
from sculptkit import fibers, pattern, surface
from sculptkit.pattern import mix, noise
from sculptkit.surface import step

#: The patterns of the kit fit a horn 90 cm long. So much smaller they are on each claw.
FIBERS = {
    "finger_I": 0.26,
    "finger_II": 0.22,
    "finger_III": 0.16,
    "toe_II": 0.17,
    "toe_III": 0.17,
    "toe_IV": 0.14,
    "toe_I": 0.11,
}


@cache
def _edge():
    """The free edge of a crest in the side view of the head, from its front end to its rear end."""
    _, x, high = head.edge()
    return np.column_stack([x, 0 * x, high])


class Crests:
    """The painter of the crests: dark horn with upright ribs near its edge, which is worn smooth and shows amber."""

    def __call__(self, spot):
        c = SPEC["crests"]["ribs"]
        p = np.asarray(spot.p, np.float32)
        side = np.where(p[:, 1] > 0, 0.0, 1.0)
        local = head_frame().back(p)
        along, deep = pattern.along(local * (1, 0, 1), _edge())
        seed = 300.0 * side
        # Ribs stand square to the edge. So they fan out round the rear end.
        line = along + 0.5 * noise(np.column_stack([along, deep / 5, seed]), 9, 2, 11)
        rib = np.abs(np.sin(np.pi * line / c["apart"])) ** 0.8
        strong = (1 - 0.85 * step(deep, *c["fade"])) * step(deep, 0.6, 3.0)
        strong *= np.clip(0.8 + 0.8 * noise(np.column_stack([along, deep, seed]), 26, 2, 12), 0.3, 1.2)
        q = np.column_stack([along, deep / 9, seed]).astype(np.float32)
        fine, thread = noise(q, 1.1, 2, 13), step(noise(q, 2.4, 2, 14), 0.1, 0.5)
        broad = noise(np.column_stack([along, deep, seed]), 24, 3, 15)
        growth = sum(np.exp(-(((deep - at + 3.5 * broad) / 0.7) ** 2)) for at in c["growth_lines"])
        growth *= np.clip(0.45 + 1.6 * noise(np.column_stack([along, deep, seed]), 22, 2, 19), 0, 1)
        # The edge is rubbed through to lighter horn in patches, more on one side of the animal than on the other.
        worn = noise(np.column_stack([along, 0.6 * deep, seed]), 20, 2, 16) + 0.25 * noise(
            np.column_stack([along, deep, seed]), 6, 2, 17
        )
        worn = step(worn + np.where(side > 0, 0.14, -0.04) - deep / c["worn"], -0.05, 0.42)
        horn = TONE["crest_horn"] * (1 + 0.10 * fine + 0.20 * broad + 0.16 * strong * rib - 0.16 * thread)[:, None]
        horn = mix(horn, TONE["crest_edge"] * 0.62, 0.30 * (1 - step(deep, 3, 16)))
        color = mix(horn, TONE["crest_edge"] * (1 + 0.08 * fine + 0.10 * broad - 0.10 * thread)[:, None], 0.9 * worn)
        scratch = step(noise(np.column_stack([along + 1.3 * deep, deep / 7, seed]), 3.2, 2, 18), 0.36, 0.5)
        color = color * (1 + 0.14 * scratch * (1 - worn))[:, None]
        # Dust lies at the foot and on the inner side, which looks up.
        low = step(deep, 14, 34) * np.clip(0.6 + broad, 0, 1)
        color = mix(color, TONE["dust"], 0.13 * low + 0.10 * step(spot.n[:, 2], 0.2, 0.9) * (1 - worn))
        relief = c["high"] * strong * rib + 0.06 * fine - 0.15 * growth + 0.25 * broad - 0.05 * scratch - 0.08 * thread
        rough = 0.42 - 0.12 * worn + 0.05 * fine + 0.12 * low - 0.03 * rib * strong
        return {"color": np.clip(color, 0.02, 0.9), "relief": relief, "rough": np.clip(rough, 0.15, 0.9)}


def crest_charts(v, f):
    """Each crest is cut along its edge and its foot into an outer and an inner face."""
    left = v[f].mean(1)[:, 1] > 0
    out = surface.normals(v, f)[f].mean(1)[:, 1] * np.where(left, 1, -1) > 0
    return 2 * left + out, np.where(out, 1.0, 0.7)


def _claw(name):
    """The color of a claw at a share of its length: dark fingers with a thin pale tip, scuffed toes."""
    kind = "claw_hand" if name.startswith("finger") else "claw_toe"
    dark, tip, pale = TONE[kind], TONE[f"{kind}_tip"], 1.25 if kind == "claw_hand" else 1.1
    return lambda t: mix(mix(pale * dark, dark, step(t, 0.05, 0.35)), tip, step(t, 0.72, 0.99))


def claw_places(v, number):
    """What fibers.Horn has to know of each vertex: a dict with one value per vertex under each name."""
    out = {name: np.zeros(len(v)) for name in ("piece", "side", "along", "left", "ahead", "up", "wide")}
    made = list(talons.claws().values())
    for k in range(2 * len(made)):
        own, side = number == k, 1 if k < len(made) else -1
        _, claw, frame, _, _, skin = made[k % len(made)]
        cone = claw.cone()
        at, ahead, up, wide = cone.find(frame.back(v[own] * (1, side, 1)))
        long = np.maximum(np.hypot(ahead, up), 1e-6)
        rows = k % len(made), side, at - skin["edge"], cone.at[-1] - at, ahead / long, up / long, wide
        for name, values in zip(out, rows):
            out[name][own] = values
    return out


def claw_charts(f, number, places):
    """Every claw is cut along its back and its keel into two halves."""
    return 2 * number[f[:, 0]] + (places["ahead"][f].mean(1) > 0), None


def claw_painter():
    pieces = tuple(fibers.Piece(_claw(name), size=FIBERS[name]) for name in talons.claws())
    return fibers.Horn(
        pieces, head_frame().back, polish=TONE["claw_hand_tip"], shade=TONE["mud_wet"], dust=TONE["dust"]
    )


@cache
def _crowns():
    """Every tooth in the order of its mesh: which one it is, and for each of its vertices how far it lies from the root,
    0 to 1, and how far round."""
    out, count = [], 0
    for name in ("upper", "lower"):
        for _, word in SIDES:
            for r, grown in zip(teeth.row(name), SPEC["teeth"]["grown"][name][word]):
                uv = teeth.shape(r, -1.0 if name == "upper" else 1.0, grown)[2]
                out.append(np.column_stack([np.full(len(uv), count), uv[:, 1], uv[:, 0]]))
                count += 1
    return np.vstack(out)


def tooth_places():
    number, at, turn = _crowns().T
    # The cutting edges lie in front and behind, where the way round begins and after half of it.
    return {"number": number, "at": at, "level": np.cos(2 * np.pi * turn), "flat": np.sin(2 * np.pi * turn)}


def tooth_charts(f, places):
    """Every tooth is cut along its two cutting edges."""
    return 2 * places["number"][f[:, 0]].astype(int) + (places["flat"][f].mean(1) > 0), None


class Teeth:
    """The painter of the teeth: ivory with stains at the gum, fine cracks and worn tips."""

    def __call__(self, spot):
        p, at = np.asarray(spot.p, np.float32), spot.at
        seed = 31.0 * np.rint(spot.number)
        q = np.column_stack([9 * spot.level, 9 * spot.flat, 1.5 * at + seed]).astype(np.float32)
        streak, blotch = noise(q, 1.6, 2, 21), noise(p, 9, 3, 22)
        color = TONE["tooth"] * (1 + 0.05 * streak + 0.07 * blotch)[:, None]
        # What stands in the gum is darker, and tartar reaches up to a fifth of the crown.
        stain = 1 - step(at + 0.10 * blotch + 0.05 * streak, 0.24, 0.50)
        color = mix(color, TONE["tooth_stain"], 0.75 * stain)
        crack = np.clip(1 - 9 * np.abs(noise(q * (1, 1, 0.6), 2.3, 2, 23)), 0, 1) * step(blotch, 0.0, 0.3)
        color = mix(color, TONE["tooth_stain"] * 0.8, 0.35 * crack)
        color = mix(color, TONE["tooth"] * 1.07, 0.5 * step(at, 0.85, 1.0))
        bands = np.sin(2 * np.pi * (34 * at + 1.3 * blotch))  # The fine cross lines of the enamel.
        # Two small saw teeth to a millimeter along each cutting edge.
        saw = (1 - step(np.abs(spot.flat), 0.05, 0.22)) * np.sin(2 * np.pi * 2 * p[:, 2]) * step(at, 0.25, 0.4)
        relief = 0.03 * bands + 0.03 * streak - 0.05 * crack + 0.10 * saw
        rough = 0.20 + 0.16 * stain + 0.04 * blotch
        return {"color": np.clip(color, 0.02, 0.95), "relief": relief, "rough": np.clip(rough, 0.1, 0.9)}
