"""Paint everything that is horn: brow horns, nose horn, cheek horns, both halves of the beak, and the hooves.

Horn grows from its root and wears off at its end. Fibers along its length, faint rings near the root, a dark tip,
scratches and polish are chosen, after cattle and rhinoceroses.
"""

import numpy as np

import horn
from colors import TONE
from sculptkit import surface
from sculptkit.pattern import mix, noise
from sculptkit.surface import step
from spec import SPEC, foot_frame, head_frame

PIECES = ("brow_horn", "nose_horn", "cheek_horn", "upper_beak", "lower_beak")
#: Those that lie across the midline.
MIDDLE = ("nose_horn", "upper_beak", "lower_beak")


def horn_places(v, f):
    """What each vertex of the horn belongs to, how far it lies from the root and from the end in mm, and on which side.

    Returns a dict with one value per vertex: piece, side, along, left, ahead, up, wide. ahead and up are the direction
    away from the axis of the horn. An angle would jump somewhere, and a triangle there would get all angles between.
    """
    count, label = surface.pieces(f, len(v))
    local = head_frame().back(v)
    side = np.where(local[:, 1] < 0, -1.0, 1.0)
    local[:, 1] = np.abs(local[:, 1])
    out = {name: np.zeros(len(v)) for name in ("piece", "side", "along", "left", "ahead", "up", "wide")}
    cones = {name: make() for name, make in horn.CONES.items()}
    middles = {name: cone.center[len(cone.center) // 2] for name, cone in cones.items()}
    middles |= {"upper_beak": np.array((-120.0, 0, 90)), "lower_beak": np.array((-240.0, 0, -80))}
    for k in range(count):
        own = label == k
        p = local[own]
        name = min(
            PIECES,
            key=lambda n: np.linalg.norm(p.mean(0) * (1, n not in MIDDLE, 1) - middles[n]),
        )
        out["piece"][own], out["side"][own] = (
            PIECES.index(name),
            side[own] if name in MIDDLE else np.sign(v[own, 1].mean()),
        )
        if name in cones:
            cone = cones[name]
            near, share = surface.from_segments(p, cone.center[:-1], cone.center[1:])
            which = near.argmin(1)
            row = which + share[np.arange(len(p)), which]
            index = np.arange(len(cone.at))
            at = np.interp(row, index, cone.at)
            away = p - np.stack([np.interp(row, index, cone.center[:, a]) for a in range(3)], 1)
            ahead, up = (np.stack([np.interp(row, index, a[:, i]) for i in range(3)], 1) for a in (cone.ahead, cone.up))
            out["along"][own] = at - SPEC[name]["collar"]["edge"]
            out["left"][own] = cone.at[-1] - at
            out["ahead"][own], out["up"][own] = (away * ahead).sum(1), (away * up).sum(1)
            if name == "nose_horn":  # It has no mirror image either.
                out["up"][own] *= side[own]
            out["wide"][own] = np.interp(at, cone.at, (cone.long + cone.high) / 2)
        else:
            outline = horn.SEAMS[0 if name == "upper_beak" else 1]
            edge = horn.UPPER_EDGE if name == "upper_beak" else horn.LOWER_EDGE
            out["along"][own] = surface.from_segments(p[:, [0, 2]], outline[:-1], outline[1:])[0].min(1)
            drop = -SPEC["beak"]["edge"][0] if name == "upper_beak" else SPEC["beak"]["edge"][1]
            line = edge[:, :3] + np.array((0, 0, 1.0)) * drop * edge[:, 3:]
            out["left"][own] = surface.from_segments(p, line[:-1], line[1:])[0].min(1)
            out["ahead"][own], out["up"][own] = -(p[:, 0] + 200), p[:, 2] - 60
            out["wide"][own] = 100
    length = np.maximum(np.hypot(out["ahead"], out["up"]), 1e-6)
    out["ahead"], out["up"] = out["ahead"] / length, out["up"] / length
    return out


def horn_charts(v, f, places):
    """Every piece is cut lengthwise into two halves that lie flat."""
    n = surface.normals(v, f)
    local = head_frame().back(v + n) - head_frame().back(v)
    piece, side = places["piece"][f[:, 0]].astype(int), places["side"][f].mean(1)
    face = local[f].mean(1)
    half = face[:, 1] * side > 0
    half = np.where(np.isin(piece, (1, 3, 4)), side > 0, half)
    label = 4 * piece + 2 * (side > 0) * np.isin(piece, (0, 2)) + half
    return label, np.array([1.0, 1.3, 1.3, 1.45, 1.35])[piece]


class Horn:
    """The painter of horns and beak. Its spots bring along what horn_places() gives."""

    def __init__(self):
        frame = head_frame()
        self.back, self.scale = frame.back, frame.scale

    def __call__(self, spot):
        p = np.asarray(spot.p, np.float32)
        piece, along, left = np.rint(spot.piece).astype(int), np.maximum(spot.along, 0), np.maximum(spot.left, 0)
        middle = np.isin(piece, [PIECES.index(name) for name in MIDDLE])
        seed = 7.3 * piece + 3.1 * ((spot.side > 0) & ~middle)
        around = np.column_stack([spot.ahead, spot.up])
        around *= (np.maximum(spot.wide, 6) / np.maximum(np.linalg.norm(around, axis=1), 1e-6))[:, None]
        beak = piece > 2
        # Fibers run from the root to the end: noise drawn out along the horn.
        q = np.column_stack([around, along / 26 + 40 * seed]).astype(np.float32)
        r = np.column_stack([around / 2.2, along / 60 + 70 * seed]).astype(np.float32)
        fine, coarse = noise(q, 2.4, 2, 11), noise(q, 7.5, 2, 12)
        if beak.any():  # On the beak they run from its rear edge to the cutting edge.
            local = self.back(p[beak])
            b = np.column_stack(
                [local[:, 0] * 0.9 + 0.35 * local[:, 2], local[:, 1], 0.06 * local[:, 2] + 30 * piece[beak]]
            )
            fine[beak], coarse[beak] = noise(b, 3.0, 2, 13), noise(b, 9.0, 2, 14)
        # Thin dark threads 2 mm wide, many times longer than wide. Shorter ones would look like bark.
        thin = np.column_stack([around, along / 130 + 40 * seed]).astype(np.float32)
        if beak.any():
            thin[beak] = np.column_stack(
                [local[:, 0] + 0.35 * local[:, 2], 0.4 * local[:, 1], 0.02 * local[:, 2] + 30 * piece[beak]]
            )
        thread = step(noise(thin, 2.2, 2, 41), 0.02, 0.5) * (0.55 + 0.9 * np.clip(0.5 + noise(p, 34, 2, 42), 0, 1))
        broad = noise(r, 16, 3, 15)
        if beak.any():
            broad[beak] = noise(p[beak], 38, 3, 15)
        # Faint rings, close together and strongest at the root.
        line = along + 5 * noise(q * np.float32([0.25, 0.25, 0.0]) + 9 * seed[:, None], 6, 2, 16)
        rings = noise(np.column_stack([line, 90 * seed, 0 * line]).astype(np.float32), 9.0, 2, 17)
        rings = rings + 0.7 * noise(np.column_stack([line, 90 * seed + 40, 0 * line]).astype(np.float32), 27.0, 1, 18)
        fade = np.where(beak, 0.75, 1 - 0.85 * step(along, 60, 380))

        length = along + left
        t = along / np.maximum(length, 1) + 0.07 * broad + 0.05 * coarse
        color = mix(TONE["horn_root"], TONE["horn_middle"], step(t, 0.14, 0.46))
        color = mix(color, TONE["horn_tip"], step(t, 0.46, 0.82))
        small = piece == PIECES.index("nose_horn")
        color[small] = mix(TONE["cap"], TONE["horn_middle"], step(t[small], 0.2, 0.9))
        cheek = piece == PIECES.index("cheek_horn")
        color[cheek] = mix(TONE["cap"], TONE["horn_middle"], 0.7 * step(t[cheek], 0.1, 0.9))
        edge = np.zeros(len(p), np.float32)
        if beak.any():
            edge[beak] = 1 - step(left[beak] + 14 * coarse[beak], 0, 56)
            tone = (
                np.tile(TONE["beak"], (beak.sum(), 1))
                * (1 + 0.10 * broad[beak] - 0.10 * step(along[beak], 0, 60))[:, None]
            )
            color[beak] = mix(tone, TONE["beak_edge"], 0.68 * edge[beak])
        color *= (1 + 0.08 * fine + 0.08 * coarse + 0.08 * rings * fade - 0.13 * thread)[:, None]

        # Wear: the end is polished by rubbing and scratched, the sides are scuffed. The beak has a few small chips along
        # its cutting edge, which are as dark as the horn round them.
        end = np.where(beak, edge, 1 - step(left + 10 * coarse, 12, 90))
        scratch = noise(
            np.column_stack([around[:, 0] + 0.5 * along, around[:, 1] * 1.4, along / 9 + 50 * seed]).astype(np.float32),
            5.5,
            2,
            19,
        )
        scratch = step(scratch, 0.36, 0.52) * (0.35 + 0.65 * step(np.where(beak, edge, t), 0.35, 0.9))
        chips = step(noise(p, 8, 2, 20), 0.38, 0.48) * np.where(beak, 1 - step(left, 1, 9), 0)
        color = mix(color, color * 1.25 + 0.01, 0.35 * scratch)
        color = mix(color, TONE["horn_middle"] * 1.15, 0.35 * end * ~beak)
        color = mix(color, 0.86 * color, 0.6 * chips)
        # Dirt and shade gather where the skin ends on the horn.
        root = 1 - step(along + 4 * coarse, 1, 22)
        color = mix(color, 0.55 * TONE["groove"] + 0.25 * color, 0.62 * root)
        dust = 0.22 * step(spot.n[:, 2], 0.3, 1.0) * np.clip(0.5 + noise(p, 60, 3, 28), 0, 1) * ~beak * (1 - end)
        color = mix(color, TONE["dust"], dust)
        relief = 0.34 * rings * fade + 0.13 * fine + 0.16 * coarse + 0.15 * broad
        relief -= 0.10 * scratch + 0.7 * chips + 0.18 * thread
        rub = step(noise(p, 150, 2, 29) + 0.6 * (t - 0.5), 0.0, 0.5)
        rough = (
            np.where(beak, 0.42, 0.57 - 0.20 * step(t, 0.2, 0.9)) - 0.10 * rub - 0.06 * end + 0.10 * root + 0.05 * fine
        )
        return {"color": np.clip(color, 0.02, 0.9), "relief": relief, "rough": np.clip(rough, 0.12, 0.9)}


def hoof_places(v, f):
    """For each vertex of the hooves: which hoof, how far behind its tip, how far across, and its height, all as shares."""
    count, label = surface.pieces(f, len(v))
    out = {name: np.zeros(len(v)) for name in ("hoof", "behind", "across", "high", "long")}
    digits = [(part, name, digit) for part in ("hind_foot", "hand") for name, digit in SPEC[part]["digits"].items()]
    tips = {(part, name): foot_frame(part)([*digit["tip"], 0]) for part, name, digit in digits}
    for k in range(count):
        own = label == k
        p = v[own] * (1, np.sign(v[own, 1].mean()), 1)
        front = p[p[:, 0].argmax()]
        i = min(range(len(digits)), key=lambda i: np.linalg.norm((front - tips[digits[i][:2]])[:2]))
        part, _, digit = digits[i]
        local = foot_frame(part).back(p)
        turn = np.deg2rad(digit["turn"])
        away = np.array(digit["tip"], float) - local[:, :2]
        out["hoof"][own] = 2 * i + (v[own, 1].mean() > 0)
        out["behind"][own] = away @ (np.cos(turn), np.sin(turn)) / digit["length"]
        out["across"][own] = -(away @ (-np.sin(turn), np.cos(turn))) / (digit["width"] / 2)
        out["high"][own] = local[:, 2] / digit["height"]
        out["long"][own] = digit["length"]
    return out


def hoof_charts(v, f, places):
    """The worn upper face and the sole of each hoof."""
    down = surface.normals(v, f)[f].mean(1)[:, 2] < -0.55
    return 2 * places["hoof"][f[:, 0]].astype(int) + down, None


class Hoof:
    """The painter of the hooves: low wedges of worn horn, with the mud of the ground on them."""

    def __call__(self, spot):
        p = np.asarray(spot.p, np.float32)
        seed, behind = 11.0 * np.rint(spot.hoof), spot.behind
        across, high = spot.across, spot.high
        # Faint lines from the skin down to the front edge, and bands of growth across them.
        q = np.column_stack([60 * across, 2.4 * behind + seed, 0 * across]).astype(np.float32)
        lines, thread = noise(q, 3.4, 2, 31) + 0.2 * noise(q, 10, 1, 32), step(noise(q, 2.1, 2, 41), 0.05, 0.5)
        bend = (
            behind * spot.long
            + 9 * across**2
            + 5 * noise(np.column_stack([30 * across, seed, 0 * seed]).astype(np.float32), 18, 2, 33)
        )
        bands = noise(np.column_stack([bend, seed, 0 * seed]).astype(np.float32), 9, 2, 34)
        patch = noise(p, 26, 3, 35)
        color = np.tile(TONE["hoof"], (len(p), 1))
        color *= (1 + 0.07 * lines + 0.08 * bands + 0.10 * patch - 0.12 * thread)[:, None]
        # Worn pale and scratched along the ground.
        worn = (1 - step(p[:, 2] + 8 * patch, 3, 22)) * (1 - step(behind, 0.7, 1.2))
        scratch = step(
            noise(np.column_stack([p[:, 0] / 5, p[:, 1], p[:, 2] / 2]).astype(np.float32), 5, 2, 36), 0.30, 0.5
        )
        color = mix(color, TONE["beak_edge"], np.clip(0.55 * worn + 0.35 * scratch * (1 - step(high, 0.2, 0.8)), 0, 1))
        mud = step(noise(p, 34, 3, 37) + 0.55 * step(behind, 0.5, 1.15) - 0.15 * worn + 0.12 * lines, 0.12, 0.44)
        mud = mud * (1 - step(p[:, 2] + 12 * patch, 12, 34))  # Only near the ground.
        color = mix(color, TONE["dust"] * (0.9 + 0.25 * noise(p, 12, 3, 38))[:, None], 0.45 * mud)
        root = step(behind + 0.05 * patch, 0.88, 1.06)
        color = mix(color, 0.6 * TONE["groove"] + 0.2 * color, 0.55 * root)
        relief = 0.22 * lines + 0.42 * bands + 0.4 * patch - 0.20 * scratch + 0.3 * mud - 0.20 * thread
        rough = 0.58 + 0.25 * mud - 0.10 * worn + 0.06 * lines
        return {"color": np.clip(color, 0.02, 0.9), "relief": relief, "rough": np.clip(rough, 0.2, 1)}
