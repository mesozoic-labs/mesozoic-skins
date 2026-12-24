"""The whole animal as one field of distances, and its finished meshes: hide, mouth, horn, claws and eyes.

python animal.py OUT.npz                              everything, at final quality
python animal.py OUT.npz --region head --voxel 6      one region, for a quick look with a closed mouth
"""

import argparse
import sys
import time
from functools import cache
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
import body
import face
import feet
import folds
import head
import horn
import legs
import mesh
import mouth
import nape
from sculptkit import parts, surface
from sculptkit.field import Field
from spec import SPEC, foot_frame, head_frame

LOW, HIGH = (-3120, -902, -4), (3960, 902, 2720)
#: The finished hide starts from a grid of this size in mm on trunk and legs, and from half of it on the head and the feet.
COARSE = 22.0
#: These planes lie between the grids: behind the frill in x, over the feet in z. Both are multiples of 88 mm from LOW.
NECK_CUT, FOOT_CUT = -3120 + 88 * 61, -4 + 88 * 4
#: Nothing of the head lies behind this, and nothing of the neck shows in front of that.
HEAD_FROM, NECK_TO = 2350, 2900
#: Triangles of the lining of the mouth, and of whatever horn or skin covers. The lining may lie off by ROUGH.
LINING, COVERED, ROUGH = 16.0, 18.0, 0.8
#: Boxes for previews, with a voxel size in mm that shows the forms there.
REGIONS = {
    "all": (LOW, HIGH, 16.0),
    "head": ((2300, -760, 600), (3960, 760, 2340), 8.0),
    "face": ((2700, -420, 600), (3900, 420, 1720), 6.0),
    "snout": ((3130, -240, 600), (3900, 240, 1420), 5.0),
    "brow": ((3000, 20, 1220), (3640, 420, 1960), 5.0),
    "cheek": ((2560, 60, 960), (3340, 640, 1560), 5.5),
    "neck": ((1400, -900, 750), (3000, 900, 2340), 14.0),
    "shoulder": ((900, -900, 500), (2500, 900, 2350), 14.0),
    "arm": ((950, 60, -4), (2150, 900, 1300), 9.0),
    "hand": ((1300, 160, -4), (2000, 860, 560), 5.0),
    "hip": ((-2000, -900, 700), (900, 900, 2720), 16.0),
    "leg": ((-700, 40, -4), (700, 860, 1700), 11.0),
    "foot": ((-350, 60, -4), (520, 780, 620), 6.0),
    "tail": ((-3120, -500, 750), (-500, 500, 2400), 14.0),
}
#: Where the hide needs smaller triangles: boxes in mm as x, y without its sign and z, from and to, and the edge length.
FINER = (
    ((-9999, 0, -9), (9999, 9999, 640), 17),
    ((-9999, 0, -9), (9999, 9999, 330), 12),
    ((-1700, 0, 1150), (-700, 9999, 9999), 16),  # The folds at the root of the tail, and round the vent.
    ((-1060, 0, 1100), (-760, 90, 1420), 7),
    ((-2880, 0, 0), (-2600, 9999, 9999), 14),  # The tip of the tail is only 3 cm thick.
    ((-9999, 0, 0), (-2880, 9999, 9999), 8),
    ((2050, 0, 0), (2700, 9999, 9999), 16),  # The folds of the neck, and its join with the frill.
    ((2140, 220, 1180), (2400, 9999, 9999), 12),
)


def hide(grain=1.0, body_too=True, head_too=True):
    f = Field(grain)
    if body_too:
        body.add(f)
        legs.add(f)
        folds.add(f)
    if head_too:  # After the folds of the neck, which run on under the frill.
        head.add(head_frame().on(f))
    if body_too and head_too:
        nape.add(f)
    if head_too:  # The filling between neck and frill would close it.
        face.ear(head_frame().on(f))
    f.floor(1.0, blend=24)  # The edges of the pads stay round.
    return f


@cache
def _fine_places():
    """What needs small triangles: lines on the left side, how far they lie from it in mm, and their edge length."""
    skull, ear, edge = head_frame(), SPEC["ear"], head.rim(head.skull())
    slit = np.array(ear["place"], float) + np.linspace(-0.5, 0.5, 9)[:, None] * (0, 0, ear["length"])
    made = [
        (face.EYE, 120, 6.0),
        (face.EYE, 66, 3.2),
        (face.NOSTRIL, 110, 6.0),
        (_dense(face.LIP), 26, 4.8),
        (face.LIP[-1] - (42, 0, 0), 66, 5.5),  # The folds behind the corner of the mouth.
        (slit, 64, 4.5),
        (slit, 25, 2.6),
        (_dense(np.vstack([edge[0] * (1, -1, 1), edge])), 46, 7.0),
    ]
    for name in horn.CONES:  # The thin edge of the skin round each horn.
        made.append((horn.foot(name, 400), 30, 5.5))
    made = [(skull(np.atleast_2d(places)), reach, size) for places, reach, size in made]
    for part in ("hind_foot", "hand"):  # The edge of the skin on each hoof.
        for digit in SPEC[part]["digits"].values():
            turn, a = np.deg2rad(digit["turn"]), np.linspace(-1, 1, 15)
            ahead, across = np.array((np.cos(turn), np.sin(turn))), np.array((-np.sin(turn), np.cos(turn)))
            back = digit["length"] * np.where(np.abs(a) > 0.99, 0.45, 0.95)[:, None]
            flat = np.array(digit["tip"], float) - back * ahead + a[:, None] * 0.52 * digit["width"] * across
            high = np.where(np.abs(a) > 0.99, 0.3, 0.8) * digit["height"]
            made.append((foot_frame(part)(_dense(np.column_stack([flat, high]))), 26, 6.0))
    return [(cKDTree(places), reach, size) for places, reach, size in made]


def _dense(line):
    """More places on a line through the given ones."""
    at = np.linspace(0, len(line) - 1, 12 * len(line))
    return np.column_stack([np.interp(at, np.arange(len(line)), line[:, k]) for k in range(3)])


def spacing(points):
    """Target edge length of the hide in mm: fine on the face, the frill, the feet and the hands, and in folds."""
    left = points * np.where(points[:, 1:2] < 0, (1, -1, 1), (1, 1, 1))
    size = np.full(len(points), COARSE)
    for low, high, edge in FINER:
        size[((left > low) & (left < high)).all(1)] = edge
    skull = head_frame().back(left)
    size[(left[:, 0] > 2380) & (skull[:, 0] > -1700)] = 14.0
    size[skull[:, 0] > -1060] = 10.0
    for tree, reach, edge in _fine_places():
        near = np.isfinite(tree.query(left, distance_upper_bound=reach)[0])
        size[near] = np.minimum(size[near], edge)
    for line in horn.SEAMS:  # Where skin meets the horn of the beak, in side view.
        near = surface.from_segments(skull[:, [0, 2]], line[:-1], line[1:])[0].min(1)
        size[(near < 22) & (skull[:, 0] > -400)] = 5.5
    size[(points[:, 2] < 1.6) & (points[:, 0] < 2100)] = 20.0  # The soles.
    return size


def tolerance(points):
    """How far in mm the triangles of the hide may lie off the sculpted surface."""
    local = head_frame().back(points)
    return np.where(local[:, 0] > -1060, 0.25, np.where(points[:, 0] > 2300, 0.4, 0.55))


@cache
def horn_fields():
    """The field of each piece of horn, a box round it in mm, whether it lies on the midline, and whether it is the lower
    beak, which moves.
    """
    frame = head_frame()
    cones = [(*horn.sheath(name, frame), name == "nose_horn", False) for name in horn.CONES]
    return cones + [(*make(frame), True, name == "lower_beak") for name, (make, _) in horn.BEAKS.items()]


def _covered(skin, size):
    """Larger triangles for what the skin covers."""
    return lambda points: np.where(skin(points) < -7, COVERED, size)


def horns(skin):
    """The sheaths of the horns and the two halves of the beak in one mesh, and which of its vertices go with the jaw."""
    frame, made = head_frame(), []
    for name in horn.CONES:
        sheath = horn.sheath_mesh(name, frame)
        made.append(sheath if name == "nose_horn" else parts.mirrored(*sheath))
    for make, size in horn.BEAKS.values():  # The lower beak comes last.
        field, *box = make(frame)
        made.append(mesh.carve(field, [(*box, 6.0)], _covered(skin, size), lambda p: np.full(len(p), 0.3)))
    lower = len(made[-1][0])
    v, f = parts.joined(*made)
    return (v, f), (np.arange(len(v)) >= len(v) - lower).astype(float)


def claws(skin):
    """The hooves of all four feet in one mesh."""
    made = []
    for part in ("hind_foot", "hand"):
        for field, *box in feet.hooves(foot_frame(part), part).values():
            one = mesh.carve(field, [(*box, 7.0)], _covered(skin, 8.0), lambda p: np.full(len(p), 0.3))
            made.append(parts.mirrored(*one))
    return parts.joined(*made)


@cache
def solid():
    """Everything that can cover a bone: the fields of the hide and of each piece of horn and hoof, with their boxes.

    Those of horns and hooves are the ones of the left side.
    """
    hooves = [box for part in ("hind_foot", "hand") for box in feet.hooves(foot_frame(part), part).values()]
    return [(hide(4.0), LOW, HIGH), *(piece[:3] for piece in horn_fields()), *hooves]


def eyes():
    """The part of both eyeballs that can come into sight, and the UVs of one."""
    frame = head_frame()
    v, f, uv = parts.eyeball(
        frame(face.EYE), face.EYE_RADIUS * frame.scale, frame.turn(face.EYE_AXIS), rings=32, around=64
    )
    front = (v - frame(face.EYE)) @ frame.turn(face.EYE_AXIS) > -0.12 * face.EYE_RADIUS
    v, f, uv = surface.keep(v, f, front, uv)
    return parts.mirrored(v, f), uv


def skin(field, say):
    """The hide and the lining of the mouth, and how much each of their vertices goes with the jaw.

    The mesh is laid on the animal with its mouth wide open and then closed again: see mouth.py.
    """
    wide = mouth.Opened(field, SPEC["mouth"]["opens"])
    fine = COARSE / 2
    boxes = [
        ((*LOW[:2], FOOT_CUT), (NECK_CUT, *HIGH[1:]), COARSE),
        (LOW, (NECK_CUT, HIGH[1], FOOT_CUT - fine), fine),
        ((NECK_CUT + fine, LOW[1], FOOT_CUT), HIGH, fine),
    ]

    beaks = [make(head_frame()) for make, _ in horn.BEAKS.values()]

    def size(points):
        places, _, hollow = wide.closed(points)
        out = np.where(hollow > -1.2, LINING, spacing(places))
        for beak, low, high in beaks:
            near = np.flatnonzero(((places > low) & (places < high)).all(1))
            out[near[beak(places[near]) < -5]] = COVERED
        return out

    def error(points):
        places, _, hollow = wide.closed(points)
        return np.where(hollow > -1.2, ROUGH, tolerance(places))

    v, f = mesh.carve(wide, boxes, size, error, say=say)
    places, moved, hollow = wide.closed(v)
    v, f, inside = mesh.cut(v, f, hollow - field(places) - mouth.rim(places, moved))
    v, share, _ = wide.closed(v)
    share = share.astype(np.float32)
    for own in (False, True):  # Neither part has islands in the other.
        rest = inside if own else ~inside
        _, piece = surface.pieces(f[rest], len(v))
        inside[np.flatnonzero(rest)[piece[f[rest, 0]] != np.bincount(piece[f[rest, 0]]).argmax()]] = not own
    made, shares = {}, {}
    for name, own in (("hide", ~inside), ("mouth", inside)):
        used = np.isin(np.arange(len(v)), f[own])
        made[name], shares[name] = (v[used], (np.cumsum(used) - 1)[f[own]]), share[used]
    v, f = made["hide"]
    made["hide"] = mesh.unfold(v, f), f
    v, f, shares["mouth"] = mesh.thin(*made["mouth"], LINING, ROUGH, shares["mouth"])
    made["mouth"] = v, f
    return made, shares


def meshes(region="all", voxel=None, say=lambda line: None):
    """Every mesh of a region in mm, {name: (vertices, triangles)}, and for the finished animal the shares of the jaw."""
    low, high, usual = REGIONS[region]
    if region == "all" and not voxel:
        field = hide()
        made, shares = skin(field, say)
    else:
        field, shares = hide(0.4 * (voxel or usual), low[0] < NECK_TO, high[0] > HEAD_FROM), {}
        made = {"hide": surface.carve(field, low, high, voxel or usual)}
    if high[0] > HEAD_FROM:
        made["horn"], shares["horn"] = horns(field)
        made["eyes"] = eyes()[0]
    if low[2] < 0:
        made["claws"] = claws(field)
    return made, shares


def save(path, made, shares=None, **more):
    """One file with the arrays NAME_v and NAME_f, and NAME_jaw: from 0 to 1, how much each vertex goes with the jaw.

    The hide has it, the mouth with its tongue, and the horn, where it is 1 on the lower beak and 0 elsewhere.
    """
    shares = {f"{name}_jaw": share.astype(np.float32) for name, share in (shares or {}).items()}
    np.savez(path, **{f"{name}_{k}": a for name, mesh in made.items() for k, a in zip("vf", mesh)}, **shares, **more)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("out")
    parser.add_argument("--region", choices=REGIONS, default="all")
    parser.add_argument("--voxel", type=float)
    args = parser.parse_args()
    start = time.time()
    made, shares = meshes(args.region, args.voxel, print)
    save(args.out, made, shares)
    counts = ", ".join(f"{name} {len(v):,} vertices" for name, (v, _) in made.items())
    print(f"{counts}, {time.time() - start:.0f} s")
