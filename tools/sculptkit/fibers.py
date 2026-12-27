"""The paint of horn: horns, spikes, plates, beaks and hooves. For atlas.bake().

Horn grows from its root and wears off at its end. Fibers along its length, faint rings near the root, scratches and
polish are chosen, after cattle and rhinoceroses.
"""

from dataclasses import dataclass

import numpy as np

from . import surface
from .pattern import mix, noise
from .surface import step


@dataclass
class Piece:
    """One kind of horn.

    color is a function: it gives the color at a share of the way from the root to the end. For half of a beak it is a
    pair of colors instead, that of the horn and that of its worn cutting edge. middle says that the piece lies across
    the midline, so that left and right belong together. The lengths in the pattern fit a horn 90 cm long and a beak 25
    cm long. size makes them larger or smaller.
    """

    color: object
    middle: bool = False
    beak: bool = False
    size: float = 1.0


class Horn:
    """The painter of horns and beaks.

    Each vertex brings along in carry: piece, the number of its piece, side, 1 on the left and -1 on the right, along
    and left, how far it lies from the edge of the skin and from the end or the cutting edge in mm, ahead and up, the
    direction away from the axis of the horn, and wide, half the width of the horn there. An angle instead of that
    direction would jump somewhere, and a triangle there would get all angles between.

    On a flat plate wide is how far the vertex itself lies from the axis, np.hypot(ahead, up). With half the width of
    the plate the fibers would run across it. Measure along square to the edge of the skin and not along a leaning axis.
    left may be the distance to the nearest rim. Then the worn color of the end runs all the way round.
    """

    def __init__(self, pieces, back, polish, shade, dust):
        """back takes places to the frame of the head, x forward and z up. The rest are colors: of polished horn, of the
        dirt where the skin ends, and of dust."""
        self.pieces, self.back, self.polish, self.shade, self.dust = pieces, back, polish, shade, dust
        self.middle, self.beak = (np.array([getattr(piece, name) for piece in pieces]) for name in ("middle", "beak"))
        self.size = np.array([piece.size for piece in pieces], np.float32)

    def __call__(self, spot):
        piece = np.rint(spot.piece).astype(int)
        size, beak = self.size[piece], self.beak[piece]
        local = self.back(np.asarray(spot.p, np.float32)[beak]) / size[beak, None]
        p, wide = np.asarray(spot.p, np.float32) / size[:, None], spot.wide / size
        along, left = np.maximum(spot.along, 0) / size, np.maximum(spot.left, 0) / size
        seed = 7.3 * piece + 3.1 * ((spot.side > 0) & ~self.middle[piece])
        around = np.column_stack([spot.ahead, spot.up])
        around *= (np.maximum(wide, 6) / np.maximum(np.linalg.norm(around, axis=1), 1e-6))[:, None]
        # Fibers run from the root to the end: noise drawn out along the horn.
        q = np.column_stack([around, along / 26 + 40 * seed]).astype(np.float32)
        fine, coarse = noise(q, 2.4, 2, 11), noise(q, 7.5, 2, 12)
        broad = noise(np.column_stack([around / 2.2, along / 60 + 70 * seed]), 16, 3, 15)
        # Thin dark threads 2 mm wide, many times longer than wide. Shorter ones would look like bark.
        thin = np.column_stack([around, along / 130 + 40 * seed]).astype(np.float32)
        if beak.any():  # On the beak they run from its rear edge to the cutting edge.
            x, y, z = local.T
            b = np.column_stack([x * 0.9 + 0.35 * z, y, 0.06 * z + 30 * piece[beak]])
            fine[beak], coarse[beak] = noise(b, 3.0, 2, 13), noise(b, 9.0, 2, 14)
            broad[beak] = noise(p[beak], 38, 3, 15)
            thin[beak] = np.column_stack([x + 0.35 * z, 0.4 * y, 0.02 * z + 30 * piece[beak]])
        thread = step(noise(thin, 2.2, 2, 41), 0.02, 0.5) * (0.55 + 0.9 * np.clip(0.5 + noise(p, 34, 2, 42), 0, 1))
        # Faint rings, close together and strongest at the root.
        line = along + 5 * noise(q * np.float32([0.25, 0.25, 0.0]) + 9 * seed[:, None], 6, 2, 16)
        rings = noise(np.column_stack([line, 90 * seed, 0 * line]), 9.0, 2, 17)
        rings = rings + 0.7 * noise(np.column_stack([line, 90 * seed + 40, 0 * line]), 27.0, 1, 18)
        fade = np.where(beak, 0.75, 1 - 0.85 * step(along, 60, 380))

        t = along / np.maximum(along + left, 1) + 0.07 * broad + 0.05 * coarse
        edge = np.where(beak, 1 - step(left + 14 * coarse, 0, 56), 0)
        color = np.empty((len(p), 3), np.float32)
        for i, kind in enumerate(self.pieces):
            own = piece == i
            if kind.beak:
                tone, worn = kind.color
                tone = tone * (1 + 0.10 * broad[own] - 0.10 * step(along[own], 0, 60))[:, None]
                color[own] = mix(tone, worn, 0.68 * edge[own])
            else:
                color[own] = kind.color(t[own])
        color *= (1 + 0.08 * fine + 0.08 * coarse + 0.08 * rings * fade - 0.13 * thread)[:, None]

        # Wear: the end is polished by rubbing and scratched, the sides are scuffed. The beak has a few small chips
        # along its cutting edge, which are as dark as the horn round them.
        end = np.where(beak, edge, 1 - step(left + 10 * coarse, 12, 90))
        scratch = np.column_stack([around[:, 0] + 0.5 * along, around[:, 1] * 1.4, along / 9 + 50 * seed])
        scratch = step(noise(scratch, 5.5, 2, 19), 0.36, 0.52)
        scratch = scratch * (0.35 + 0.65 * step(np.where(beak, edge, t), 0.35, 0.9))
        chips = step(noise(p, 8, 2, 20), 0.38, 0.48) * np.where(beak, 1 - step(left, 1, 9), 0)
        color = mix(color, color * 1.25 + 0.01, 0.35 * scratch)
        color = mix(color, self.polish * 1.15, 0.35 * end * ~beak)
        color = mix(color, 0.86 * color, 0.6 * chips)
        # Dirt and shade gather where the skin ends on the horn.
        root = 1 - step(along + 4 * coarse, 1, 22)
        color = mix(color, 0.55 * self.shade + 0.25 * color, 0.62 * root)
        dust = 0.22 * step(spot.n[:, 2], 0.3, 1.0) * np.clip(0.5 + noise(p, 60, 3, 28), 0, 1) * ~beak * (1 - end)
        color = mix(color, self.dust, dust)
        relief = 0.34 * rings * fade + 0.13 * fine + 0.16 * coarse + 0.15 * broad
        relief -= 0.10 * scratch + 0.7 * chips + 0.18 * thread
        rub = step(noise(p, 150, 2, 29) + 0.6 * (t - 0.5), 0.0, 0.5)
        rough = np.where(beak, 0.42, 0.57 - 0.20 * step(t, 0.2, 0.9))
        rough = rough - 0.10 * rub - 0.06 * end + 0.10 * root + 0.05 * fine
        return {"color": np.clip(color, 0.02, 0.9), "relief": relief * size, "rough": np.clip(rough, 0.12, 0.9)}


def hoof_places(v, f, digits):
    """For each vertex of the hooves: which hoof, how far behind its tip, how far across, and its height, all three as
    shares, and how long this hoof is in mm.

    digits lists the hooves of the left side as pairs: the frame of the foot, and the digit as limbs.py describes it.
    Hoof wants the result in carry.
    """
    count, label = surface.pieces(f, len(v))
    out = {name: np.zeros(len(v)) for name in ("hoof", "behind", "across", "high", "long")}
    tips = [frame([*digit["tip"], 0]) for frame, digit in digits]
    for k in range(count):
        own = label == k
        p = v[own] * (1, np.sign(v[own, 1].mean()), 1)
        i = min(range(len(digits)), key=lambda i: np.linalg.norm((p - tips[i])[:, :2], axis=1).min())
        frame, digit = digits[i]
        local = frame.back(p)
        turn = np.deg2rad(digit["turn"])
        away = np.array(digit["tip"], float) - local[:, :2]
        out["hoof"][own] = 2 * i + (v[own, 1].mean() > 0)
        out["behind"][own] = away @ (np.cos(turn), np.sin(turn)) / digit["length"]
        out["across"][own] = -(away @ (-np.sin(turn), np.cos(turn))) / (digit["width"] / 2)
        out["high"][own] = local[:, 2] / digit["height"]
        out["long"][own] = digit["length"]
    return out


def hoof_charts(v, f, places):
    """Label and density for atlas.unwrap(): the worn upper face and the sole of each hoof are charts, all as fine as
    each other. places comes from hoof_places()."""
    down = surface.normals(v, f)[f].mean(1)[:, 2] < -0.55
    return 2 * places["hoof"][f[:, 0]].astype(int) + down, None


class Hoof:
    """The painter of the hooves: low wedges of worn horn, with the mud of the ground on them.

    color is that of the horn, worn that of its edge on the ground, mud and shade those of the mud and of the dirt where
    the skin ends. The lengths in the pattern fit hooves 10 cm long. size makes them larger or smaller.
    """

    def __init__(self, color, worn, mud, shade, size=1.0):
        self.color, self.worn, self.mud, self.shade, self.size = color, worn, mud, shade, size

    def __call__(self, spot):
        p, long = np.asarray(spot.p, np.float32) / self.size, spot.long / self.size
        seed, behind = 11.0 * np.rint(spot.hoof), spot.behind
        across, high = spot.across, spot.high
        # Faint lines from the skin down to the front edge, and bands of growth across them.
        q = np.column_stack([60 * across, 2.4 * behind + seed, 0 * across])
        lines, thread = noise(q, 3.4, 2, 31) + 0.2 * noise(q, 10, 1, 32), step(noise(q, 2.1, 2, 41), 0.05, 0.5)
        bend = behind * long + 9 * across**2 + 5 * noise(np.column_stack([30 * across, seed, 0 * seed]), 18, 2, 33)
        bands = noise(np.column_stack([bend, seed, 0 * seed]), 9, 2, 34)
        patch = noise(p, 26, 3, 35)
        color = self.color * (1 + 0.07 * lines + 0.08 * bands + 0.10 * patch - 0.12 * thread)[:, None]
        # Worn pale and scratched along the ground.
        worn = (1 - step(p[:, 2] + 8 * patch, 3, 22)) * (1 - step(behind, 0.7, 1.2))
        scratch = step(noise(np.column_stack([p[:, 0] / 5, p[:, 1], p[:, 2] / 2]), 5, 2, 36), 0.30, 0.5)
        color = mix(color, self.worn, np.clip(0.55 * worn + 0.35 * scratch * (1 - step(high, 0.2, 0.8)), 0, 1))
        mud = step(noise(p, 34, 3, 37) + 0.55 * step(behind, 0.5, 1.15) - 0.15 * worn + 0.12 * lines, 0.12, 0.44)
        mud = mud * (1 - step(p[:, 2] + 12 * patch, 12, 34))  # Only near the ground.
        color = mix(color, self.mud * (0.9 + 0.25 * noise(p, 12, 3, 38))[:, None], 0.45 * mud)
        root = step(behind + 0.05 * patch, 0.88, 1.06)
        color = mix(color, 0.6 * self.shade + 0.2 * color, 0.55 * root)
        relief = 0.22 * lines + 0.42 * bands + 0.4 * patch - 0.20 * scratch + 0.3 * mud - 0.20 * thread
        rough = 0.58 + 0.25 * mud - 0.10 * worn + 0.06 * lines
        return {"color": np.clip(color, 0.02, 0.9), "relief": relief * self.size, "rough": np.clip(rough, 0.2, 1)}
