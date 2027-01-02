"""The whole animal as one field of distances, and its finished meshes: hide, mouth, teeth, claws, crests and eyes.

python animal.py OUT.npz                          everything, at final quality
python animal.py OUT.npz --part head              the head with its mouth at final quality
python animal.py OUT.npz --region head --voxel 3  one region, for a quick look with a closed mouth
python animal.py OUT.npz --region all             the whole animal like that, coarse on the trunk and finer elsewhere
"""

import argparse
import sys
import time
from functools import cache, partial, wraps
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
import arms
import body
import face
import feet
import folds
import head
import legs
import mouth
import muscles
import talons
import teeth
from adult import SPEC, head_frame
from sculptkit import crossing, jaws, mesh, parts, surface
from sculptkit.field import Field

#: The corners in mm of the space that the body may fill. What reaches farther would be missing: see mesh.fits().
LOW, HIGH = (-5044, -480, -4), (2956, 480, 2396)
#: The finished hide starts from a grid of this size in mm on trunk and thighs, and from half of it elsewhere.
COARSE = 20.0
#: Mm between the places where the distance to trunk, limbs and muscles is stored, and up to which x. The muscles of the
#: neck end on the back of the head.
FLESH, FLESH_TO = 8.0, 2300.0
#: These planes lie between the grids: before the thin end of the tail and behind the arms in x, over the feet in z. All
#: are multiples of 80 mm from LOW. The lips are thin: behind all that goes with the jaw begins a grid of HEAD_GRID.
TAIL_CUT, CHEST_CUT, FOOT_CUT = LOW[0] + 80 * 27, LOW[0] + 80 * 75, LOW[2] + 80 * 6
HEAD_CUT, HEAD_GRID, HEAD_LOW = CHEST_CUT + 10 + 40 * 27, 4.0, LOW[2] + 80 * 17
#: The head alone begins at this x.
HEAD_LOW_X = HIGH[0] - 16 * 56
#: Parts of the body that need finer triangles than the trunk, on the left side: two corners and an edge length in mm.
#: Where they overlap the last one counts.
FINER = (
    ((1500, 0, 1300), (3000, 400, 2400), 13.0),  # The neck.
    ((940, 60, 1000), (1420, 480, 1480), 10.0),  # Upper arm and forearm.
    ((-240, 0, 380), (520, 480, 1020), 12.0),  # Shank and heel.
    ((-5100, 0, 1400), (-2400, 200, 1900), 17.0),
    ((-5100, 0, 1400), (-4200, 200, 1900), 11.0),  # The thin end of the tail.
    ((-240, 0, -10), (520, 480, 380), 8.5),  # Middle foot and toes.
    ((1090, 0, 640), (1440, 400, 1080), 6.5),  # The hand.
)
#: The smallest edge length in mm that a fold asks for.
FINEST_FOLD = 2.8
#: No edge of the hide is split below this length in mm for the sake of its shape. Size and error of the triangles that
#: line the mouth.
SHORTEST, LINING, ROUGH = 1.8, 5.5, 0.25
#: The last step draws the hide smooth where it is bent by more than so many degrees at one edge.
SHARPEST = 55
#: Boxes for previews, with a voxel size in mm that shows the forms there.
REGIONS = {
    "head": ((2060, -240, 1680), (2956, 240, 2396), 4.0),
    "neck": ((1380, -300, 1380), (2330, 300, 2396), 7.0),
    "shoulder": ((820, -420, 1080), (1720, 420, 2120), 7.0),
    "arm": ((960, 20, 680), (1480, 400, 1640), 5.0),
    "hand": ((1100, 30, 680), (1420, 330, 1160), 2.6),
    "hip": ((-760, -420, 820), (720, 420, 2150), 10.0),
    "leg": ((-260, 20, -4), (560, 460, 1500), 7.0),
    "foot": ((-190, 10, -4), (470, 420, 520), 3.2),
    "trunk": ((-900, -420, 820), (1750, 420, 2200), 11.0),
    "tail": ((-3600, -300, 1300), (-300, 300, 2160), 11.0),
    "flank": ((240, 40, 880), (760, 420, 1800), 4.0),
    "tail_root": ((-900, 0, 1040), (-120, 420, 2120), 5.0),
}


def _boxes():
    """Grids that stand side by side for mesh.start(): from, to and voxel size."""
    fine = COARSE / 2
    return [
        ((TAIL_CUT, LOW[1], FOOT_CUT), (CHEST_CUT, *HIGH[1:]), COARSE),
        ((TAIL_CUT, *LOW[1:]), (CHEST_CUT, HIGH[1], FOOT_CUT - fine), fine),
        ((CHEST_CUT + fine, LOW[1], FOOT_CUT), (HEAD_CUT, *HIGH[1:]), fine),
        ((HEAD_CUT + HEAD_GRID, -200, HEAD_LOW), (HIGH[0], 200, HIGH[2]), HEAD_GRID),
        ((*LOW[:2], FOOT_CUT), (TAIL_CUT - fine, *HIGH[1:]), fine),
    ]


def bare(trunk=True, limbs=True):
    """The body without the muscles that lie on it, or only one of its two parts."""
    f = Field()
    if trunk:
        body.add(f)
    if limbs:
        legs.add(f)
    return f


@cache
def flesh():
    """Trunk, limbs and all muscles as one stored grid of distances: the grid, its lowest corner and its spacing.

    Muscles are costly to work out. Stored, they cost no more than a look at a table, however often they are asked for.
    """
    f = bare()
    muscles.add(f, {"whole": bare(), "trunk": bare(limbs=False), "limbs": bare(trunk=False)})
    grid, low = body.kept(f, (LOW[0], 0, 40), (FLESH_TO, HIGH[1], HIGH[2]), FLESH)
    return grid, low, FLESH


def sculpted(grain=1.0):
    """The skin of the whole animal with its mouth closed as a field of distances, and the folds on it: Rolled.drawn."""
    f = Field(grain)
    f.volume(*flesh(), blend=0, side=1)
    body.add_head(f)
    head.add(f)
    folds.webs(f)
    folds.injury(f)
    feet.add(f)
    arms.add(f)
    talons.add_roots(f)
    talons.add_collars(f)
    f.floor(0, 6)  # The weight presses the soles flat.
    feet.creases(f)
    feet.tendons(f)
    arms.tendons(f)
    drawn = folds.add(f)
    face.add(f)
    return f, drawn


def hide(grain=1.0):
    """The skin of the whole animal with its mouth closed."""
    return sculpted(grain)[0]


def finely(line, more=12):
    """So many times as many places on a line through the given ones."""
    line = np.array(line, float)
    at = np.linspace(0, len(line) - 1, more * len(line))
    return np.column_stack([np.interp(at, np.arange(len(line)), line[:, k]) for k in range(line.shape[1])])


@cache
def _fine_places():
    """What needs small triangles: places on the left side, how far they lie from it in mm, and their edge length."""
    skull, c = head_frame(), SPEC["eye"]
    lip, foot = mouth.lip(), SPEC["crests"]["foot"]
    made = [
        ([c["center"]], 66, 3.4),
        ([c["center"]], 40, 1.8),
        ([SPEC["nostril"]["center"]], 24, 2.5),
        ([SPEC["ear"]["center"]], 24, 3.0),
        (lip, 9, 3.2),
        (lip[-1:] - (8, 0, 0), 34, 3.6),  # The folds behind the corner of the mouth.
        (finely(np.array(SPEC["nose_rims"]["line"], float)[:, :3]), 18, 4.4),
        ([(x, 84, foot + 4) for x, _ in finely(SPEC["crests"]["edge"])], 26, 4.6),  # The skin round the crests.
    ]
    made = [(skull(np.array(places, float)), reach, size) for places, reach, size in made]
    return [(cKDTree(places), reach, size) for places, reach, size in made]


@cache
def _roots():
    """The edges of the skin on the claws."""
    return cKDTree(talons.edges())


def _by_pieces(function, most=15_000):
    """The same function, worked out for so many places at a time. All at once took a gigabyte more."""

    @wraps(function)
    def whole(points):
        return np.concatenate([function(points[i : i + most]) for i in range(0, max(len(points), 1), most)])

    return whole


class Folds:
    """Where small triangles are needed for the folds. drawn lists them, see folds.Rolled."""

    def __init__(self, drawn):
        self.sides = []
        for side in (1, -1):
            rows = [finely(np.column_stack([line, half]), 4) for way, line, half in drawn if way in (0, side)]
            rows = np.vstack(rows)
            self.sides.append((cKDTree(rows[:, :3]), rows[:, 3]))

    def spacing(self, points, left):
        """An edge length in mm that lays four triangles across the fold that is nearest, and 99 where there is none.
        left is where the points would lie on the left side."""
        out = np.full(len(points), 99.0)
        for (tree, half), own in zip(self.sides, (points[:, 1] >= 0, points[:, 1] < 0)):
            away, near = tree.query(left[own], distance_upper_bound=60)
            wide = np.append(half, 0)[near]
            out[own] = np.where(away < 1.8 * wide, np.clip(0.95 * wide, FINEST_FOLD, 99), 99)
        return out


def spacing(points, creases):
    """Target edge length of the hide in mm: fine on the face, the feet, the hands and in the folds, given as Folds."""
    left = points * np.where(points[:, 1:2] < 0, (1, -1, 1), (1, 1, 1))
    size = np.full(len(points), COARSE - 2)
    for low, high, edge in FINER:
        size[((left > low) & (left < high)).all(1)] = edge
    size[head_frame().back(left)[:, 0] > -40] = 6.4
    for tree, reach, edge in _fine_places():
        near = np.isfinite(tree.query(left, distance_upper_bound=reach)[0])
        size[near] = np.minimum(size[near], edge)
    away = _roots().query(left, distance_upper_bound=30)[0]
    size = np.where(away < 30, np.minimum(size, 4.0), size)
    size = np.where(away < 9, np.minimum(size, 2.6), size)
    size = np.minimum(size, creases.spacing(points, left))
    size[points[:, 2] < 1.2] = 14.0  # The soles.
    return size


@_by_pieces
def tolerance(points):
    """How far in mm the triangles of the hide may lie off the sculpted surface."""
    left = points * np.where(points[:, 1:2] < 0, (1, -1, 1), (1, 1, 1))
    size = np.full(len(points), 0.7)
    for low, high, edge in FINER:
        size[((left > low) & (left < high)).all(1)] = 0.04 * edge
    return np.where(head_frame().back(points)[:, 0] > -40, 0.22, size)


def skin(field, drawn, say, boxes=None):
    """The hide and the lining of the mouth, and how much each of their vertices goes with the jaw. field and drawn are
    what sculpted() returns.

    The mesh is laid on the animal with its mouth wide open and then closed again: see jaws.py of the kit.
    """
    opened, creases = mouth.opened(field), Folds(drawn)
    fine = _by_pieces(partial(spacing, creases=creases))
    if boxes is None:
        boxes = _boxes()
        mesh.fits(opened, boxes)
    return jaws.skin(
        opened,
        boxes,
        lambda places, hollow: np.where(hollow > -1.0, mouth.spacing(places), fine(places)),
        lambda places, hollow: np.where(hollow > -1.0, ROUGH, tolerance(places)),
        SHORTEST,
        mouth.rim,
        (LINING, ROUGH),
        say,
    )


def welded(made):
    """Hide and lining of the mouth as the one closed surface that they are together: its vertices and triangles, and
    which of its vertices those of the lining are."""
    (v, f), (w, g) = made["hide"], made["mouth"]
    away, same = cKDTree(v).query(w, distance_upper_bound=1e-3)
    new = ~np.isfinite(away)
    goes = np.where(new, len(v) + np.cumsum(new) - 1, same)
    return np.vstack([v, w[new]]).astype(float), np.vstack([f, goes[g]]), goes


def bends(v, f, edges):
    """By how many degrees a mesh is bent at its inner edges. edges are the rows that mesh.edges() gives."""
    normal = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    normal /= np.maximum(np.linalg.norm(normal, axis=1), 1e-9)[:, None]
    return np.rad2deg(np.arccos(np.clip((normal[edges[:, 4]] * normal[edges[:, 5]]).sum(1), -1, 1)))


def smoothed(made, say, rounds=30):
    """Draw the few spots smooth where the floor of a fold is too sharp for its triangles, behind the head, and where the
    closed lips or the folded lining pass through themselves by a hair."""
    v, f, goes = welded(made)
    beside, start = surface.neighbors(f, len(v)), v.copy()
    edges = mesh.edges(f, len(v))[0]
    edges = edges[head_frame().back(v[edges[:, 0]])[:, 0] < 0]  # Lips and lids are meant to have an edge.
    for spots in (lambda: edges[bends(v, f, edges) > SHARPEST, :2], lambda: crossing.itself(v, f)):
        for _ in range(rounds):
            hits = np.unique(spots())
            if not len(hits):
                break
            some = np.unique(np.concatenate([hits, beside[hits].indices]))
            v[some] += 0.5 * (beside[some] @ v - v[some])
    say(f"spots drawn smooth, moved by up to {np.linalg.norm(v - start, axis=1).max():.2f} mm")
    (old, f), (_, g) = made["hide"], made["mouth"]
    return {"hide": (v[: len(old)], f), "mouth": (v[goes], g)}


def meshes(say=lambda line: None, part=None):
    """The finished meshes by name, and how much each vertex goes with the jaw. With part="head" the hide holds only the
    head and the neck behind it."""
    head_box = [((HEAD_LOW_X, -200, 1500), (HIGH[0], 200, HIGH[2]), HEAD_GRID)]
    made, shares = skin(*sculpted(), say, head_box if part == "head" else None)
    made = smoothed(made, say)
    rows = [teeth.meshes(name) for name in ("upper", "lower")]
    made["teeth"] = parts.joined(*rows)
    shares["teeth"] = np.repeat(np.float32((0, 1)), [len(v) for v, _ in rows])
    made |= {"crests": head.crests(), "eyes": face.eyes()}
    if part is None:
        made["claws"] = talons.horn()[:2]
    return made, shares


def preview(region="all", voxel=None):
    """The skin of a region with a closed mouth, and the claws, in seconds instead of minutes."""
    if region == "all":
        f = hide()
        v, t = mesh.start(f, _boxes())
        made = {"hide": (mesh.settle(f, v, t, np.zeros_like(v), rounds=2)[0], t)}
    else:
        low, high, usual = REGIONS[region]
        f = hide(0.4 * (voxel or usual))
        for side in (1, -1):  # The line of the closed lips, only drawn.
            f.crease(head_frame()(mouth.lip()) * (1, side, 1), 1.8, 4.5, side)
        made = {"hide": surface.carve(f, low, high, voxel or usual)}
    v, t, owner = talons.horn()
    if region != "all":  # A claw belongs to a region when its middle lies there.
        middle = np.array([v[owner == i].mean(0) for i in range(owner.max() + 1)])
        t = t[((middle > low) & (middle < high)).all(1)[owner[t[:, 0]]]]
    if len(t):
        made["claws"] = v, t
    if region in ("all", "head"):
        made |= {"crests": head.crests(), "eyes": face.eyes()}
    return made


def save(path, made, shares=None):
    """One file with the arrays NAME_v and NAME_f, and NAME_jaw: from 0 to 1, how much each vertex goes with the jaw."""
    more = {f"{name}_jaw": np.asarray(share, np.float32) for name, share in (shares or {}).items()}
    np.savez(path, **{f"{name}_{k}": a for name, one in made.items() for k, a in zip("vf", one)}, **more)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("out")
    parser.add_argument("--region", choices=["all", *REGIONS], help="a quick look with a closed mouth")
    parser.add_argument("--part", choices=["head"], help="only the head, but at final quality and with its mouth")
    parser.add_argument("--voxel", type=float)
    args = parser.parse_args()
    start = time.time()

    def say(line):
        print(f"{time.time() - start:6.1f} s  {line}", flush=True)

    made, shares = (preview(args.region, args.voxel), None) if args.region else meshes(say, args.part)
    save(args.out, made, shares)
    say("triangles: " + ", ".join(f"{name} {len(f):,}" for name, (_, f) in made.items()))
