"""The whole animal as one field of distances, and its finished meshes: hide, mouth, teeth, plates, horn, hooves and eyes.

python animal.py OUT.npz                          everything, at final quality
python animal.py OUT.npz --region head --voxel 3  one region, for a quick look with a closed mouth
python animal.py OUT.npz --voxel 30               the whole animal like that, for a coarse look in a few minutes
"""

import argparse
import sys
import time
from functools import cache, wraps
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
import beak
import body
import face
import feet
import folds
import head
import legs
import mouth
import muscles
import plates
from adult import SPEC, head_frame
from sculptkit import horns, jaws, limbs, mesh, parts, surface
from sculptkit.field import Field

#: The corners in mm of the space that the body may fill. What reaches farther would be missing: see _fits().
LOW, HIGH = (-3000, -700, -4), (2880, 700, 2000)
#: The finished hide starts from a grid of this size in mm on trunk and legs, and from half of it elsewhere.
COARSE = 20.0
#: These planes lie between the grids: before the thin end of the tail and at the root of the neck in x, over the feet
#: in z. All are multiples of 80 mm from LOW. The lips are thin: behind the head begins a grid of HEAD_GRID.
TAIL_CUT, NECK_CUT, FOOT_CUT = LOW[0] + 80 * 12, LOW[0] + 80 * 59, LOW[2] + 80 * 4
HEAD_CUT, HEAD_GRID = NECK_CUT + 730, 4.0
#: No edge of a triangle is split below this length in mm.
SHORTEST = 1.2
#: Triangles of the lining of the mouth, and how far in mm they may lie off it.
LINING, ROUGH = 5.0, 0.3
#: Boxes for previews, with a voxel size in mm that shows the forms there.
REGIONS = {
    "all": (LOW, HIGH, 13.0),
    "head": ((2380, -140, 960), (2850, 140, 1360), 3.0),
    "neck": ((1350, -420, 680), (2600, 420, 1500), 7.0),
    "shoulder": ((800, -700, 350), (1700, 700, 1600), 10.0),
    "arm": ((950, 100, -4), (1500, 600, 760), 6.0),
    "hand": ((1050, 100, -4), (1420, 480, 340), 4.0),
    "hip": ((-500, -700, 700), (900, 700, 2000), 11.0),
    "leg": ((-260, 60, -4), (420, 640, 1000), 7.0),
    "foot": ((-260, 60, -4), (260, 520, 420), 4.0),
    "tail": ((-1500, -420, 1000), (-150, 420, 2000), 9.0),
    "tail_end": ((-3000, -330, 1300), (-1900, 330, 1900), 6.0),
}
#: Where the hide needs smaller triangles: boxes in mm as x, y without its sign and z, from and to, and the edge length.
#: They fit this pose. A part that is moved out of its box still builds, but its folds lose their fine lines.
FINER = (
    ((-9999, 0, 0), (9999, 9999, 640), 16),
    ((-9999, 0, 0), (9999, 9999, 330), 11),
    ((-300, 0, 185), (260, 9999, 315), 7.2),  # The rings of skin at the ankle, and at the wrist.
    ((950, 0, 165), (1400, 9999, 245), 6.6),
    ((-9999, 0, 0), (-1900, 9999, 9999), 12),
    ((-9999, 0, 0), (-2650, 9999, 9999), 8),
    ((-1300, 0, 0), (-420, 9999, 9999), 14),
    ((1560, 0, 0), (2400, 9999, 9999), 10),
    ((-130, 140, 600), (140, 9999, 800), 9),  # The hollow of the knee.
    ((1080, 160, 430), (1400, 9999, 640), 8),  # The bend of the elbow.
    ((960, 200, 640), (1240, 9999, 900), 10),  # The armpit.
    ((-560, 0, 1180), (-340, 60, 1500), 5),  # The vent.
)
#: In front of this lie head and throat.
HEAD_FROM = 2400


def _bare(grain):
    """Trunk and legs without the muscles that lie on them."""
    f = Field(grain)
    body.add(f)
    legs.add(f)
    return f


def hide(grain=1.0):
    """The skin of the whole animal with its mouth closed."""
    f = Field(grain)
    body.add(f)
    head.add(f)
    legs.add(f)
    bare, base = _bare(grain), _bare(grain)
    muscles.add_free(f, bare)
    muscles.add_free(base, bare)
    muscles.add_bands(f, base)
    for part in feet.PARTS:
        feet.add(f, part)
    folds.webs(f)
    plates.add_collars(f)
    folds.add(f)
    f.floor(0.7, blend=12)  # The edges of the pads stay round.
    return f


def finely(line, more=12):
    """So many times as many places on a line through the given ones."""
    line = np.array(line, float)
    at = np.linspace(0, len(line) - 1, more * len(line))
    return np.column_stack([np.interp(at, np.arange(len(line)), line[:, k]) for k in range(line.shape[1])])


@cache
def _fine_places():
    """What needs small triangles: places on the left side, how far they lie from it in mm, and their edge length."""
    skull = head_frame()
    lip = finely(SPEC["mouth"]["lip"])
    made = [
        ([SPEC["eye"]["center"]], 58, 3.0),
        ([SPEC["eye"]["center"]], 36, 1.8),
        ([SPEC["nostril"]["center"]], 18, 2.0),
        ([SPEC["ear"]["place"]], 22, 3.0),
        (lip, 8, 2.5),
        (lip[-1:] - (10, 0, 0), 30, 3.2),  # The folds behind the corner of the mouth.
    ]
    made = [(skull(np.array(places, float)), reach, size) for places, reach, size in made]
    for part in feet.PARTS:  # The edge of the skin on each hoof.
        for digit in SPEC[part]["digits"].values():
            made.append((feet.frame(part)(finely(limbs.skin_edge(feet.flesh(digit)))), 13, 4.0))
    return [(cKDTree(places), reach, size) for places, reach, size in made]


@cache
def _furrows():
    """The large folds in side view: the line of each, how far from it the triangles stay small, and their length."""
    return [(finely(c["line"], 4), 3.2 * c["width"], 0.55 * c["width"]) for c in SPEC["folds"]["furrows"].values()]


@cache
def _collars():
    return cKDTree(plates.edges())


def _beside_plates(points):
    """Which of these places lie in the skin at the foot of plates and spikes, and the edge length in mm there.

    The folds of the collar need small triangles, above all those of the large plates. What horn covers does not.
    """
    away = _collars().query(points, distance_upper_bound=46)[0]
    near = np.flatnonzero(np.isfinite(away))
    x = points[near, 0]
    size = np.where(away[near] < 38, np.where((x > -2250) & (x < 1950), 4.2, 5.2), 8.5)
    pieces = covers()[: len(plates.plates()) + len(plates.spikes())]
    return near, np.where(horns.depth(points[near], pieces) > 2.5, 9.0, size)


def _by_pieces(function, most=15_000):
    """The same function, worked out for so many places at a time. All at once took a gigabyte more."""

    @wraps(function)
    def whole(points):
        return np.concatenate([function(points[i : i + most]) for i in range(0, max(len(points), 1), most)])

    return whole


@_by_pieces
def spacing(points):
    """Target edge length of the hide in mm: fine on the face, the feet, at the foot of the plates and in folds."""
    left = points * np.where(points[:, 1:2] < 0, (1, -1, 1), (1, 1, 1))
    size = np.full(len(points), COARSE)
    for low, high, edge in FINER:
        size[((left > low) & (left < high)).all(1)] = edge
    for line, reach, edge in _furrows():
        near = surface.from_segments(left[:, [0, 2]], line[:-1], line[1:])[0].min(1) < reach
        size[near & (left[:, 1] > 90)] = edge
    skull = head_frame().back(left)
    size[left[:, 0] > HEAD_FROM] = 7.0
    size[skull[:, 0] > -300] = 5.4
    for tree, reach, edge in _fine_places():
        near = np.isfinite(tree.query(left, distance_upper_bound=reach)[0])
        size[near] = np.minimum(size[near], edge)
    for name in beak.BOX:  # Where the skin ends on the horn of the beak.
        near = np.abs(beak.beside(name, skull[:, 0], skull[:, 2])) < 9
        size[near & (skull[:, 0] > -75)] = 2.6
    near, edge = _beside_plates(points)
    size[near] = np.minimum(size[near], edge)
    size[points[:, 2] < 1.2] = 14.0  # The soles.
    return size


@_by_pieces
def tolerance(points):
    """How far in mm the triangles of the hide may lie off the sculpted surface."""
    folds = np.isfinite(_collars().query(points, distance_upper_bound=42)[0])
    thin = (points[:, 0] > 1600) | (points[:, 0] < -420) | (points[:, 2] < 640)
    size = np.where(folds, 0.5, np.where(points[:, 2] < 330, 0.4, np.where(thin, 0.55, 0.85)))
    return np.where(head_frame().back(points)[:, 0] > -300, 0.15, size)


@cache
def covers():
    """Every piece of horn as horns.depth() of the kit takes it: its field, both corners of a box round it, whether it
    has no twin on the right, and whether it goes with the lower jaw. Plates and spikes come first."""
    made = []
    for one, _, sides in plates.every():
        v, f = one.mesh()
        made.append((mesh.Solid(v, f), v.min(0) - 10, v.max(0) + 10, len(sides) == 1, False))
    made += [(*beak.field(name, head_frame()), True, name == "lower") for name in beak.BOX]
    for part in feet.PARTS:
        made += [(*hoof, False, False) for hoof in feet.hooves(part).values()]
    return made


def horn():
    """The plates in one mesh, beaks and spikes in another, and what each vertex belongs to.

    The plates have their numbers. In the other mesh 0 is the upper and 1 the lower beak, then come the front and the
    rear spikes, first the left ones.
    """
    made, numbers = {}, {}
    blades = {number: plate.mesh() for number, plate in plates.plates().items()}
    cones = [*beak.meshes().values()]
    for spike in plates.spikes():
        v, f = spike.mesh()
        cones += [(v, f), (v * (1, -1, 1), f[:, ::-1])]
    for name, pieces, count in (("plates", blades.values(), blades), ("horn", cones, range(len(cones)))):
        made[name] = parts.joined(*pieces)
        numbers[name] = np.repeat(list(count), [len(v) for v, _ in pieces])
    return made, numbers


def hooves(size=10.0):
    """The hooves of all four feet in one mesh."""
    made = []
    for part in feet.PARTS:
        for field, *box in feet.hooves(part).values():
            one = mesh.carve(field, [(*box, 5.5)], lambda p: np.full(len(p), size), lambda p: np.full(len(p), 0.2), 2.5)
            made.append(parts.mirrored(*one))
    return parts.joined(*made)


def eyes():
    """Both eyeballs in one mesh, and the UVs of one."""
    return face.eyes(head_frame())


def _fits(field, boxes, apart=40.0):
    """Stop before the long work if the body reaches out of the boxes. Its mesh would end there without a word."""
    low, high = (np.array([box[end] for box in boxes], float) for end in (0, 1))
    finer = np.arange(-apart / 2, apart / 2, 5.0)
    for i in range(len(boxes)):
        for axis in range(3):
            for end in (low, high):
                at = [np.arange(a, b + apart, apart) for a, b in zip(low[i], high[i])]
                at[axis] = end[i, axis : axis + 1]
                p = np.stack(np.meshgrid(*at, indexing="ij"), -1).reshape(-1, 3)
                # Something as thin as the tip of the tail passes between two of these places. Look closer beside it.
                beside = [finer if k != axis else np.zeros(1) for k in range(3)]
                beside = np.stack(np.meshgrid(*beside, indexing="ij"), -1).reshape(-1, 3)
                p = np.vstack([p, (p[field(p) < apart][:, None] + beside).reshape(-1, 3)])
                # On its way from one box into the next the body runs on.
                on = ((p[:, None] > low - apart) & (p[:, None] < high + apart)).all(2)
                p = p[~np.delete(on, i, 1).any(1)]
                out = p[field(p) < 0] if len(p) else p
                if len(out):
                    where = ", ".join(f"{value:.0f}" for value in out.mean(0))
                    raise SystemExit(f"The body reaches out of box {i} of skin() in animal.py near ({where}) mm")


def skin(field, say):
    """The hide and the lining of the mouth, and how much each of their vertices goes with the jaw.

    The mesh is laid on the animal with its mouth wide open and then closed again: see jaws.py of the kit.
    """
    fine = COARSE / 2
    boxes = [
        ((TAIL_CUT, LOW[1], FOOT_CUT), (NECK_CUT, *HIGH[1:]), COARSE),
        ((TAIL_CUT, *LOW[1:]), (NECK_CUT, HIGH[1], FOOT_CUT - fine), fine),
        ((NECK_CUT + fine, LOW[1], FOOT_CUT), (HEAD_CUT, *HIGH[1:]), fine),
        ((HEAD_CUT + HEAD_GRID, -200, 940), (HIGH[0], 200, 1452), HEAD_GRID),
        ((*LOW[:2], FOOT_CUT), (TAIL_CUT - fine, *HIGH[1:]), fine),
    ]
    opened = mouth.opened(field)
    _fits(opened, boxes)
    return jaws.skin(
        opened,
        boxes,
        lambda places, hollow: np.where(hollow > -1.0, LINING, spacing(places)),
        lambda places, hollow: np.where(hollow > -1.0, ROUGH, tolerance(places)),
        SHORTEST,
        mouth.rim,
        (LINING, ROUGH),
        say,
    )


def meshes(say=lambda line: None):
    """The finished animal in mm: its meshes {name: (vertices, triangles)}, how much of them goes with the jaw, and the
    numbers of plates and horns."""
    made, shares = skin(hide(), say)
    pieces, numbers = horn()
    made |= pieces
    shares["horn"] = (numbers["horn"] == 1).astype(np.float32)
    made["hooves"], made["eyes"] = hooves(), eyes()[0]
    rows = [mouth.teeth(name) for name in ("upper", "lower")]
    made["teeth"] = parts.joined(*rows)
    shares["teeth"] = np.repeat(np.float32((0, 1)), [len(v) for v, _ in rows])
    return made, shares, numbers


def preview(region="all", voxel=None):
    """The skin of a region with a closed mouth, and the horn, in seconds instead of minutes."""
    low, high, usual = REGIONS[region]
    made = {"hide": surface.carve(hide(0.4 * (voxel or usual)), low, high, voxel or usual)}
    made |= horn()[0]
    if high[0] > HEAD_FROM:
        made["eyes"] = eyes()[0]
    if low[2] < 0:
        made["hooves"] = hooves()
    return made


def save(path, made, shares=None, numbers=None):
    """One file with the arrays NAME_v and NAME_f, NAME_jaw: from 0 to 1, how much each vertex goes with the jaw, and
    NAME_number: which plate or horn it belongs to."""
    more = {f"{name}_jaw": np.asarray(share, np.float32) for name, share in (shares or {}).items()}
    more |= {f"{name}_number": np.asarray(number, np.int16) for name, number in (numbers or {}).items()}
    np.savez(path, **{f"{name}_{k}": a for name, one in made.items() for k, a in zip("vf", one)}, **more)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("out")
    parser.add_argument("--region", choices=REGIONS)
    parser.add_argument("--voxel", type=float)
    args = parser.parse_args()
    start = time.time()
    if args.region or args.voxel:
        made = preview(args.region or "all", args.voxel)
        save(args.out, made)
    else:
        made, *more = meshes(print)
        save(args.out, made, *more)
    counts = ", ".join(f"{name} {len(f):,}" for name, (_, f) in made.items())
    print(f"triangles: {counts}, {time.time() - start:.0f} s")
