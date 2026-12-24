"""Where each scale of the hide lies: along folds, in the rows on the head and over the toes, and at random elsewhere."""

import numpy as np
from scipy.spatial import cKDTree
from scipy.special import ndtri

import face
import horn
import scales
from feet import _along as behind_toe
from sculptkit.field import COUNT, CREASE, KIND, ONLY, PAIR, START
from sculptkit.surface import step
from spec import SPEC, foot_frame, head_frame

#: Kinds of scales. Large ones carry a cone, those in the rows of the head and over the toes are flat.
ORDINARY, LARGE, ROW, TOE = range(4)
#: How wide the scales at the border of one of the larger scales on the head are, against that one's own width.
BESIDE = 0.2
#: How much longer than wide those are along the skull. None is quite round.
OVAL = (0.72, 1.45)
SEED = 40


def folds(field, least=1.8, widest=36.0):
    """The bottoms of all folds that were pressed into the sculpt, on both sides: points a few mm apart, one list each.

    Broad soft furrows between muscles are no folds of the skin and are left out.
    """
    pool, found = np.vstack(field.pools), []
    for row in field.rows:
        if row[KIND] != CREASE:
            continue
        table = pool[int(row[START]) : int(row[START] + row[COUNT])]
        line = table[table[:, 4] > least, :5]
        if len(line) < 2 or np.median(line[:, 3]) > widest:
            continue
        both = (1, -1) if row[PAIR] == 1 and row[ONLY] == 0 else (np.sign(row[ONLY]),)
        found += [line[:, :3] * (1, side, 1) for side in both]
    return found


def _beside_folds(ground, skin, lines, rng):
    """A row of scales on each side of every fold, equally far from it, so that the fold runs between them.

    Returns their places, the skin's direction, the nearest vertex, the direction of the fold and their widths. Later they
    may slide along it. Without that, and with even widths, they would look like bricks.
    """
    centers, ways, widths, taken = [], [], [], None
    for line in lines:
        way = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
        start = skin.size[ground.tree.query(line[0])[1]] * rng.uniform(0.1, 0.5)
        for side in (1, -1):
            at = start
            while at < way[-1]:
                here, ahead = (np.array([np.interp(at + t, way, line[:, k]) for k in range(3)]) for t in (0, 2))
                foot, normal, _, near = ground.foot(here[None])
                size = skin.size[near[0]]
                along = ahead - here if at + 2 < way[-1] else here - line[-2]
                own = size * (1 + 2 * scales.UNEVEN / scales.TYPICAL * np.clip(rng.normal(), -1.8, 1.8))
                out = np.cross(normal[0], along)
                # A wider one stands farther away by just as much as its border reaches farther.
                far = (0.47 * size + 0.5 * (own - size)) * rng.uniform(0.96, 1.08)
                place = foot[0] + side * far * out / max(np.linalg.norm(out), 1e-9)
                if taken is None or taken.query(place)[0] > 0.66 * size:
                    centers.append(place), ways.append(along / max(np.linalg.norm(along), 1e-9)), widths.append(own)
                at += 0.5 * (own + size) * rng.uniform(0.74, 1.34)
            start += 0.5 * skin.size[ground.tree.query(line[0])[1]] * rng.uniform(0.6, 1.4)
        taken = cKDTree(np.vstack(centers)) if centers else None
    place, normal, _, near = ground.foot(np.vstack(centers))
    return place, normal, near, np.array(ways), np.array(widths)


def _on_head(ground, line):
    """The skin along a line that is given in the skull frame as x and z in side view, or along the midline."""
    frame = head_frame()
    local = frame.back(ground.v)
    facing = frame.back(ground.v + ground.n) - local
    out = []
    for x, z in line:
        if z is None:
            near = np.flatnonzero((np.abs(local[:, 1]) < 9) & (np.abs(local[:, 0] - x) < 12) & (facing[:, 2] > 0.1))
            out.append((x, 0, local[near, 2].max()))
        else:
            near = np.flatnonzero(np.hypot(local[:, 0] - x, local[:, 2] - z) < 14)
            out.append((x, local[near, 1].max(), z))
    return np.array(out, float)


def _in_row(line, widths, gaps):
    """Places for scales of these widths one behind the other along a line."""
    way = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
    ends = np.cumsum(np.r_[0, widths] + np.r_[0, gaps, 0][: len(widths) + 1])
    middle = ends[1:] - widths / 2
    middle *= min(1.0, (way[-1] - 0.3 * widths[-1]) / middle[-1])
    return np.stack([np.interp(middle, way, line[:, k]) for k in range(3)], 1)


def head_rows(ground):
    """The larger scales of the head, estimated from the skulls of relatives: over the eye, behind it and on the frill."""
    c, frame = SPEC["skin"]["rows"], head_frame()
    places, widths = [], []
    for side in (1, -1):
        rng = np.random.default_rng(SEED + 5 + side)

        def add(points, width, side=side):
            points = np.asarray(points, float) * (1, side, 1)
            places.append(frame(points)), widths.append(np.asarray(width, float) * frame.scale)

        turn, away, width = np.array(c["eye"], float).T
        turn = np.deg2rad(turn + rng.normal(0, 3, len(turn)))
        xz = face.EYE[[0, 2]] + (away * np.stack([np.cos(turn), np.sin(turn)])).T
        add(_on_head(ground, xz), width * rng.uniform(0.94, 1.06, len(width)))
        width = np.array(c["side"]["widths"], float) * rng.uniform(0.93, 1.07, len(c["side"]["widths"]))
        gaps = rng.uniform(*c["side"]["gaps"], len(width) - 1)
        row = _in_row(_on_head(ground, c["side"]["line"]), width, gaps)
        row[:, 2] += rng.normal(0, 9, len(row))
        add(row, width)
    rng = np.random.default_rng(SEED + 7)
    width = np.array(c["middle"]["widths"], float) * rng.uniform(0.95, 1.05, len(c["middle"]["widths"]))
    line = _on_head(ground, [(x, None) for x in np.arange(*c["middle"]["from"])])
    row = _in_row(line, width, rng.uniform(*c["middle"]["gaps"], len(width) - 1))
    row[:, 1] += rng.normal(0, 6, len(row))
    places.append(frame(row)), widths.append(width * frame.scale)
    places.append(frame([c["snout"]["at"]])), widths.append(np.array([c["snout"]["width"]]) * frame.scale)
    place, normal, _, near = ground.foot(np.vstack(places))
    return place, normal, near, np.concatenate(widths)


def toe_rows(ground):
    """A row of larger scales over each toe of the hind feet."""
    c, places, widths = SPEC["skin"]["rows"]["toes"], [], []
    frame = foot_frame("hind_foot")
    for side in (1, -1):
        rng = np.random.default_rng(SEED + 9 + side)
        for digit in SPEC["hind_foot"]["digits"].values():
            width = rng.uniform(*c["width"], c["count"]) * min(digit["width"] / 140, 1)
            back = digit["length"] + 6 + np.cumsum(0.86 * width) - 0.43 * width
            top = digit["height"] + (back - digit["length"]) * 0.42 * digit["rise"]
            points = np.array([behind_toe(digit, b, z + 30, rng.normal(0, 3)) for b, z in zip(back, top)])
            places.append(frame(points) * (1, side, 1)), widths.append(width)
    place, normal, _, near = ground.foot(np.vstack(places))
    return place, normal, near, np.concatenate(widths)


def _graded(ground, skin, place, width):
    """Let the scales next to those of the rows grow toward them, as round the large scales of living lizards.

    Changes the values of the skin. Without this the large ones would look as if they were glued on.
    """
    away, which = cKDTree(place).query(ground.v, workers=2)
    width = width[which]
    share = 1 - step(away / width, 0.45, 1.25)
    wider = np.maximum(BESIDE * width / skin.size, 1) ** share
    skin.size = skin.size * wider
    for name in ("plate", "dome", "groove"):
        setattr(skin, name, getattr(skin, name) * wider**0.8)


def _wide(skin, near, chance):
    """Widths of ordinary scales: uneven, as in the recipe."""
    size = skin.size[near]
    return size + 2 * scales.UNEVEN * size / scales.TYPICAL * ndtri(np.clip(chance, 0.004, 0.996))


def lay(ground, skin, lines, head=True, rounds=3, say=print):
    """The layout of all scales of the hide."""
    rng = np.random.default_rng(SEED)
    lines = [line for line in lines if ground.tree.query(line)[0].max() < 60]
    valley = cKDTree(np.vstack(lines)) if lines else None

    set_ones = []
    if head:
        place, normal, near, width = head_rows(ground)
        _graded(ground, skin, place, width)
        set_ones.append((place, normal, near, width, np.full(len(place), ROW)))
        place, normal, near, width = toe_rows(ground)
        set_ones.append((place, normal, near, width, np.full(len(place), TOE)))

    def closed(place, width):
        """No large scale lies in a fold."""
        return np.zeros(len(place), bool) if valley is None else valley.query(place)[0] < 0.62 * width

    place, normal, near, width, chance = scales.large(ground, skin, SEED + 1, closed)
    set_ones = [(*rows, rng.random((len(rows[0]), scales.CHANCES))) for rows in set_ones]
    set_ones.append((place, normal, near, width, np.full(len(place), LARGE), chance))
    big = [np.concatenate(rows) for rows in zip(*set_ones)]
    around = cKDTree(big[0]) if len(big[0]) else None
    say(f"{(big[4] == LARGE).sum()} large scales with a cone, {(big[4] != LARGE).sum()} in rows")

    def crowded(place):
        """Too close to a large scale, which would then have one at its rim that is only a sliver."""
        if around is None:
            return np.zeros(len(place), bool)
        away, which = around.query(place, k=min(3, len(big[0])), workers=2)
        return (away < 66 / 115 * big[3][which]).any(1)

    held = [np.zeros((0, 3))] * 2 + [np.zeros(0, int), np.zeros((0, 3)), np.zeros(0)]
    if lines:
        held = _beside_folds(ground, skin, lines, rng)
        free = ~crowded(held[0])
        held = [rows[free] for rows in held]
    place, normal, near, chance = ground.sow(scales.SPARE / (scales.ROUND * skin.size**2), SEED + 2)
    free = ~crowded(place)
    if valley is not None:
        free &= valley.query(place, workers=2)[0] > 0.86 * skin.size[near]
    place, normal, near, chance = place[free], normal[free], near[free], chance[free]
    say(f"{len(place):,} ordinary scales and {len(held[0]):,} beside folds")

    near = np.concatenate([held[2], near, big[2]])
    width = np.concatenate([held[4], _wide(skin, near[len(held[2]) : -len(big[2]) or None], chance[:, 0]), big[3]])
    kind = np.concatenate([np.zeros(len(held[0]) + len(place), int), big[4]])
    chance = np.vstack([rng.random((len(held[0]), scales.CHANCES)), chance, big[5]])
    longer = np.where(kind == ROW, np.interp(chance[:, 3], (0, 1), OVAL), skin.long[near])
    mosaic = scales.Mosaic(
        np.vstack([held[0], place, big[0]]), np.vstack([held[1], normal, big[1]]), skin.size[near], width, kind,
        chance, skin.way[near], longer,
    )  # fmt: skip
    slide = np.full((len(kind), 3), np.nan)
    slide[: len(held[0])] = held[3]
    each = np.interp(skin.size, [6, 20], [18, 40])
    return scales.even(ground, mosaic, skin, SEED + 3, rounds, slide, each)


def on_horn(points):
    """Distance in mm to the foot of the nearest horn, for places on the head."""
    local = head_frame().back(points)
    local[:, 1] = np.abs(local[:, 1])
    rings = np.vstack([c()(SPEC[n]["collar"]["edge"], np.linspace(0, 2 * np.pi, 60)) for n, c in horn.CONES.items()])
    return cKDTree(rings).query(local, workers=2)[0]
