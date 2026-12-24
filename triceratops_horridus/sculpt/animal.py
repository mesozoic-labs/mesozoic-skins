"""The whole animal as one field of distances, and its finished meshes: hide, horn, claws and eyes.

python animal.py OUT.npz                              everything, at final quality
python animal.py OUT.npz --region head --voxel 6      one region, for a quick look
"""

import argparse
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
import body
import face
import feet
import folds
import head
import horn
import legs
import nape
from sculptkit import parts, surface
from sculptkit.field import Field
from spec import SPEC, foot_frame, head_frame

LOW, HIGH = (-3120, -900, -4), (3960, 900, 2720)
#: The finished hide starts from a grid of this size in mm. spacing() then asks for finer triangles.
COARSE = 22.0
#: The edge length of the triangles on the scalloped edge of the frill.
RIM = 7.5
#: Nothing of the head lies behind this, and nothing of the neck shows in front of that.
HEAD_FROM, NECK_TO = 2350, 2900
#: The bend of the elbow with its folds, on the left.
ELBOW_CROOK = 1560, 480, 880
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
    "hip": ((-1300, -900, 700), (900, 900, 2720), 16.0),
    "leg": ((-700, 40, -4), (700, 860, 1700), 11.0),
    "foot": ((-350, 60, -4), (520, 780, 620), 6.0),
    "tail": ((-3120, -500, 750), (-500, 500, 2400), 14.0),
}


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
    f.floor(1.0, blend=13)  # The edges of the pads stay round.
    return f


def spacing(points):
    """Target edge length in mm: fine on the face, the frill, the feet and the hands."""
    x, z = points[:, 0], points[:, 2]
    local = head_frame().back(points)
    size = np.full(len(points), COARSE)
    size = np.where(z < 640, 17.0, size)
    size = np.where(z < 330, 12.0, size)
    size = np.where((x > 2050) & (x < 2700), 16.0, size)  # The folds of the neck.
    size = np.where((x > 2140) & (x < 2400) & (np.abs(points[:, 1]) > 220) & (z > 1180), 12.0, size)  # And at the join.
    size = np.where((x > -1700) & (x < -700) & (z > 1150), 16.0, size)  # The folds at the root of the tail.
    size = np.where(x < -2600, np.where(x < -2880, 7.0, 14.0), size)  # The tip of the tail is only 3 cm thick.
    crook = np.array(ELBOW_CROOK) - np.column_stack([x, np.abs(points[:, 1]), z])
    size = np.where(np.linalg.norm(crook, axis=1) < 230, np.minimum(size, 16.0), size)
    size = np.where(local[:, 0] > -1700, np.where(x > 2380, 12.0, size), size)
    size = np.where(local[:, 0] > -1060, 9.0, size)
    left = np.abs(local)
    left[:, 0] = local[:, 0]
    for place, reach in ((face.EYE, 120), (face.NOSTRIL, 110)):
        size = np.where(np.linalg.norm(left - place, axis=1) < reach, 6.0, size)
    size = np.where(np.linalg.norm(left - face.EYE, axis=1) < 66, 2.6, size)
    for line in (face.LIP[:, [0, 2]], *horn.SEAMS):  # In side view.
        near = surface.from_segments(left[:, [0, 2]], line[:-1], line[1:])[0].min(1)
        size = np.where((near < 24) & (local[:, 0] > -560), 5.5, size)
    near = np.flatnonzero(local[:, 0] < -1150)  # The caps of horn on the edge of the frill, and the notches between.
    line = head.rim(head.skull())
    size[near[surface.from_segments(left[near], line[:-1], line[1:])[0].min(1) < 42]] = RIM
    for name, cone in horn.CONES.items():  # The thin edge of the skin round each horn.
        ring = cone()(SPEC[name]["collar"]["edge"], np.linspace(0, 2 * np.pi, 33))
        near = surface.from_segments(left, ring[:-1], ring[1:])[0].min(1)
        size = np.where(near < 30, np.minimum(size, 5.5), size)
    return size


def _mirror(v, f):
    return np.vstack([v, v * (1, -1, 1)]), np.vstack([f, f[:, ::-1] + len(v)])


def _join(meshes):
    vertices, faces, count = [], [], 0
    for v, f in meshes:
        vertices.append(v)
        faces.append(f + count)
        count += len(v)
    return np.vstack(vertices), np.vstack(faces)


def _touches(low, high, a, b):
    return np.all(np.asarray(b) > low) and np.all(np.asarray(a) < high)


def _horn_fields():
    """Each piece of horn: its field, a box round it in mm, whether it sits on the midline, and its triangle size."""
    frame = head_frame()
    for name, (make, voxel) in horn.PIECES.items():
        field, piece, (a, b), half = make(frame)
        a, b = np.array(a, float), np.array(b, float)
        if half:  # A piece on the midline is meshed whole.
            a[1], b[1] = -half, half
        corners = piece([[x, y, z] for x in (a[0], b[0]) for y in (a[1], b[1]) for z in (a[2], b[2])])
        yield field, corners.min(0), corners.max(0), bool(half), voxel, _finer(piece, name, voxel)


def _finer(frame, name, voxel):
    """The size of the triangles on a piece of horn: smaller towards its tip or its cutting edge."""
    fine = {"upper_beak": horn.UPPER_EDGE[:, :3], "lower_beak": horn.LOWER_EDGE[:, :3]}
    line = fine[name] if name in fine else horn.CONES[name]().center[-2:]

    def size(points):
        local = frame.back(points)
        local[:, 1] = np.abs(local[:, 1])
        away = surface.from_segments(local, line[:-1], line[1:])[0].min(1)
        return np.clip(0.6 * voxel + 0.15 * np.maximum(away - 14, 0), 4.2, voxel)

    return size


def horns(low=LOW, high=HIGH):
    """The sheaths of the horns and the beak, those of both sides in one mesh."""
    meshes = []
    for name, (field, a, b, middle, voxel, finer) in zip(horn.PIECES, _horn_fields()):
        if middle and not _touches(low, high, a, b):
            continue
        v, f = horn.brow_mesh(head_frame()) if name == "brow_horn" else surface.carve(field, a, b, voxel, finer)
        meshes.append((v, f) if middle else _mirror(v, f))
    return _join(meshes) if meshes else None


def solid():
    """Everything that can cover a bone: the fields of the hide and of each piece of horn and hoof, with their boxes."""
    hooves = [box for part in ("hind_foot", "hand") for box in feet.hooves(foot_frame(part), part).values()]
    return [(hide(4.0), LOW, HIGH), *(piece[:3] for piece in _horn_fields()), *hooves]


def claws(low=LOW, high=HIGH, voxel=9.5):
    """The hooves of all four feet in one mesh."""
    meshes = []
    for part in ("hind_foot", "hand"):
        for field, a, b in feet.hooves(foot_frame(part), part).values():
            if _touches(low, high, a, b):
                meshes.append(_mirror(*surface.carve(field, a, b, voxel)))
    return _join(meshes) if meshes else None


def eyes():
    frame = head_frame()
    v, f, uv = parts.eyeball(
        frame(face.EYE), face.EYE_RADIUS * frame.scale, frame.turn(face.EYE_AXIS), rings=32, around=64
    )
    return _mirror(v, f), uv


def meshes(region="all", voxel=None, fine=False):
    """Every mesh of a region in mm: {name: (vertices, triangles)}."""
    low, high, usual = REGIONS[region]
    field = hide(1.0 if fine else 0.4 * (voxel or usual), low[0] < NECK_TO, high[0] > HEAD_FROM)
    made = {"hide": surface.carve(field, low, high, voxel or (COARSE if fine else usual), spacing if fine else None, 3)}
    if high[0] > HEAD_FROM:
        made |= {"horn": horns(low, high), "eyes": eyes()[0]}
    made["claws"] = claws(low, high)
    return field, {name: mesh for name, mesh in made.items() if mesh}


def save(path, made, **more):
    np.savez(path, **{f"{name}_{k}": a for name, mesh in made.items() for k, a in zip("vf", mesh)}, **more)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("out")
    parser.add_argument("--region", choices=REGIONS, default="all")
    parser.add_argument("--voxel", type=float)
    parser.add_argument("--fine", action="store_true", help="refine the region as the finished mesh is")
    args = parser.parse_args()
    start = time.time()
    _, made = meshes(args.region, args.voxel, args.fine)
    save(args.out, made)
    counts = ", ".join(f"{name} {len(v):,} vertices" for name, (v, _) in made.items())
    print(f"{counts}, {time.time() - start:.0f} s")
