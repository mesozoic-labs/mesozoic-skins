"""Measure the finished mesh and print it beside the evidence.

python check.py OUT/form.npz           sizes, weight, cuts of body and limbs, head, teeth, claws, soles, bones, faults
python check.py OUT/form.npz --cuts    every single cut as well

The numbers of the evidence stand in the section "evidence" of adult.json. No part of the form is built from them, so a
fault of the sculpt cannot hide in them. What cannot be measured, because the skin or a part is missing there, is not a
number and counts as outside. Where this check is softer than a ruler it says so below its result.
"""

import argparse
import sys
from pathlib import Path

import numpy as np
from scipy.ndimage import distance_transform_edt
from scipy.spatial import cKDTree
from skimage.measure import points_in_poly

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
import animal
import mouth
import talons
import teeth
from adult import SPEC, head_frame
from sculptkit import crossing, jaws, masses, measure, mesh, surface
from sculptkit.joints import unit

EVIDENCE = SPEC["evidence"]
#: The width in mm of the cells that are weighed.
CELL = 12.0
#: How far this share of the places may lie off the evidence, in mm for the outline of the body and as a share for the
#: area of a cut; a single one may lie so many times as far.
OUTLINE, AREA, SHARE, SINGLE = 10.0, 0.05, 0.95, 2.2
#: As shares down and up, how far the skin may lie nearer to or farther from the axis of thigh and shin, and of the other
#: parts of the limbs.
FLESHY, LEAN = (0.12, 0.17), (0.15, 0.17)
#: Where this check is softer than a ruler. It prints these lines below its result.
SOFTER = (
    f"{SHARE:.0%} of the places on body, neck, head, toes and fingers have to lie within their limit, one alone within "
    f"{SINGLE} times as much",
    f"on the limbs the skin may lie {FLESHY[0]:.0%} to {LEAN[0]:.0%} nearer to the line between two joints and "
    f"{LEAN[1]:.0%} farther from it",
    "what another part of the body covers is not measured, nor the width of toes and of finger III at their first joint, "
    "nor the thumb, whose only free joint carries its claw",
    "the area of the last 30 cm of the tail is not compared, because there one mm is 5 percent of it",
    "the lids are measured 3 mm beside the opening of the eye, because their edges are beveled",
    "over the skull the skin may be as thin as 0 mm, 3 mm are asked elsewhere, and the openings of the skull do not count",
    "the chin may be 15 mm deeper than in the evidence. Why it is deeper stands in the notes of the section head",
)
#: These parts of the outline have thighs, arms and shoulder or the back of the head beside them: from and to in x. There
#: the width and the area of trunk and neck cannot be measured.
BESIDE = (-620, 640), (900, 1500), (2160, 2300)
#: Behind this x the tail is so thin that one mm is 5 percent of its area. There the area of a cut is not compared.
THIN = -4700
#: From and to in x on the head: here the chin is deeper than in the evidence. See the notes of the section head.
CHIN = 600, 652
#: From which to which share of the way between the joints each side of a limb lies free. Elsewhere the body, the other
#: part of the limb in a bend, the first toe or the pad of the heel lies there.
FREE = {
    "thigh": {"front": (2, 2), "rear": (0.7, 0.8), "inner": (2, 2), "outer": (0, 1)},
    "shank": {"front": (0.1, 1), "rear": (0.1, 1), "inner": (0.1, 1), "outer": (0, 1)},
    "metatarsus": {"front": (0.1, 0.8), "rear": (0, 0.8), "inner": (0, 0.6), "outer": (0, 1)},
    "upper_arm": {"front": (0, 0.6), "rear": (2, 2), "inner": (2, 2), "outer": (0, 1)},
    "forearm": {"front": (0.4, 1), "rear": (0, 1), "inner": (0.2, 1), "outer": (0, 1)},
}


class Skin:
    """The hide and the lining of the mouth, which close each other, and what can be asked of them."""

    def __init__(self, made):
        self.v, self.f, _ = animal.welded(made)
        self.probe = measure.Probe(self.v, self.f)
        self.inside = measure.Flesh(self.probe)
        self.solid = mesh.Solid(self.v, self.f, 4.0)

    def depth(self, places):
        """How many mm of flesh and skin lie over each place, below 0 outside."""
        away = np.abs(self.solid(places))
        return np.where([p in self.inside for p in places], away, -away)

    def cut(self, axis, at):
        """The places where the edges of the hide cross a plane."""
        return mesh.section(self.v, self.f, axis, at + 0.013)


def _area(p):
    """The area in square meters inside one closed outline, from places on it in mm that all can be seen from its
    middle."""
    middle = (p.min(0) + p.max(0)) / 2
    q = p[np.arctan2(*(p - middle)[:, ::-1].T).argsort()]
    return 0.5e-6 * abs(np.sum(q[:, 0] * np.roll(q[:, 1], -1) - q[:, 1] * np.roll(q[:, 0], -1)))


def stations(skin):
    """The body at the stations of the evidence. Rows of (x, wanted, got): bottom, top and half width in mm, and area."""
    rows = []
    for x, bottom, top, half, widest, area in EVIDENCE["stations"]["rows"]:
        want, got = np.array((bottom, top, half, area), float), np.full(4, np.nan)
        if x > skin.v[:, 0].min() + 2:  # The tail may end a little before the last one: its length is a row of its own.
            p = skin.cut(0, x)[:, 1:]
            if len(p):
                near = np.abs(p[:, 0]) < max(0.06 * half, np.sort(np.abs(p[:, 0]))[min(9, len(p) - 1)] + 0.1)
                away = np.abs(p[:, 1] - widest)
                level = away < max(0.03 * (top - bottom), np.sort(away)[min(5, len(p) - 1)] + 0.1)
                got = np.array((p[near, 1].min(), p[near, 1].max(), np.abs(p[level, 0]).max(), _area(p)))
        else:
            continue
        if any(low < x < high for low, high in BESIDE):
            want[2:] = got[2:] = np.nan
        rows.append((x, want, got))
    return rows


def neck(skin):
    """Slices square to the axis of the neck. Rows of (x, wanted, got): above, below and half width in mm."""
    rows = []
    for x, z, slope, *want in EVIDENCE["neck"]["rows"]:
        a = np.deg2rad(slope)
        up, at = np.array((-np.sin(a), 0, np.cos(a))), np.array((x, 0.3, z), float)
        lines = (at, up), (at, -up), (at - 50 * up, (0, 1, 0))
        rows.append((x, np.array(want, float), np.array([skin.probe.reach(*line) for line in lines])))
    return rows


def limbs(skin):
    """The right limbs, because the left shin has its healed lump, cut square to the lines between their joints. Rows of
    (limb, share of the way, wanted, got): front, rear, inner and outer distance of the skin from that line in mm, where
    it lies free."""
    rows = []
    for name, c in EVIDENCE["limbs"].items():
        a, b, front = (np.array(c[k], float) * (1, -1, 1) for k in ("from", "to", "front"))
        outer = np.cross(unit(b - a), front)
        outer *= -np.sign(outer[1])
        for share, *want in c["rows"]:
            ends = [FREE[name][k] for k in ("front", "rear", "inner", "outer")]
            ways, free = (front, -front, -outer, outer), [low <= share <= high for low, high in ends]
            at = a + share * (b - a)
            got = [skin.probe.reach(at, way) if ok else np.nan for way, ok in zip(ways, free)]
            rows.append((name, share, np.where(free, want, np.nan), np.array(got)))
    return rows


def digits(skin):
    """Toes and fingers at their joints, square to their line. Rows of (name, joint, wanted, got): half width, and height
    over the joint for a toe or half height for a finger. Four things cannot be measured: the roots, which lie in the foot
    and in the palm, the joints of the fingers that carry the claws, because the horn is higher than a finger there, and
    the width of a toe or of the third finger at its first joint, where its neighbor begins."""
    rows = []
    for part, others in (("toes", "above"), ("fingers", "high")):
        for name, c in EVIDENCE["digits"][part].items():
            places = np.array(c["joints"], float)
            for i in range(1, len(places) - (1 if part == "toes" else 2)):
                along, want = unit(places[i + 1] - places[i - 1]), np.array((c["half"][i], c[others][i]), float)
                if part == "toes":
                    across = unit(np.cross((0, 0, 1), along))
                    got = skin.probe.across(places[i], across) / 2, skin.probe.reach(places[i], np.cross(along, across))
                else:
                    bend = unit(np.cross(places[-2] - places[-3], places[-1] - places[-2]))
                    got = tuple(skin.probe.across(places[i], way) / 2 for way in (bend, np.cross(along, bend)))
                if i == 1 and (part == "toes" or name == "III"):
                    want[0] = np.nan
                rows.append((f"{part[:-1]} {name}", i, want, np.array(got)))
    return rows


def lump(skin):
    """How far the healed lump on the left shin stands out over the right one, in mm, and how much of the shin it takes,
    counted where it is at least 3 mm high."""
    c, high = EVIDENCE["limbs"]["shank"], []
    a, b, front = (np.array(c[k], float) for k in ("from", "to", "front"))
    middle, long = EVIDENCE["lump_on_the_left_shin"]["at"], np.linalg.norm(b - a)
    out = np.cross(unit(b - a), front)
    out *= np.sign(out[1])
    ways = [unit(out + lean * front) for lean in (-0.2, 0.0, 0.2, 0.4)]
    for at in np.arange(middle - 0.2, middle + 0.2, 5 / long):
        sides = [[skin.probe.reach((a + at * (b - a)) * (1, s, 1), way * (1, s, 1)) for way in ways] for s in (1, -1)]
        high.append(np.max(np.subtract(*sides)))
    return np.max(high), 5.0 * np.sum(np.array(high) > 3)


def head(made):
    """The head with its mouth shut and its crests, in the frame of the head. Rows of (x, z, off): how many mm from the
    skin the places lie that the evidence has at equal heights, the worse one of both sides. And rows of (x, wanted,
    got): the line of the roof and that of the lower jaw on the midline."""
    c = EVIDENCE["head"]
    v = head_frame().back(np.vstack([made["hide"][0], made["crests"][0]]).astype(float))
    f = np.vstack([made["hide"][1], made["crests"][1] + len(made["hide"][0])])
    f = f[(v[f][:, :, 0] > -120).all(1)]
    corners, solid, wide, line = v[f], mesh.Solid(v, f, 1.5), [], []
    holes = (EVIDENCE["eye"]["center"], 30), (EVIDENCE["nostril"], 17), (EVIDENCE["ear"], 17)
    for i, x in enumerate(c["x"]):
        for z, *want in zip(c["z"], c["upper"][i], c["lower"][i]):
            want = [w for w in want if w is not None]
            # Behind the jaw the neck begins, and it has cuts of its own.
            if want and not (x < 0 and z < 100) and all(np.hypot(x - p[0], z - p[2]) > r for p, r in holes):
                wide.append(
                    (x, z, np.abs(solid(np.array([(x, side * max(want), z) for side in (1, -1)], float))).max())
                )
    for x, top, low in c["profile"]:
        low = np.nan if low is None or x < 0 else low
        some = f[(corners[:, :, 0].min(1) <= x + 0.2) & (corners[:, :, 0].max(1) >= x + 0.2)]
        probe = measure.Probe(v, some)
        ends = [probe.cuts((x + 0.2, 0.3, 200 + 600 * way), (0, 0, -way)) for way in (1, -1)]
        got = [200 + way * (600 - end[0]) if len(end) else np.nan for way, end in zip((1, -1), ends)]
        line.append((x, np.array([top, low], float), np.array(got)))
    return wide, line


def tooth(made, shares):
    """The teeth. First rows of (name, wanted, off, got) in mm for those on the left: how much of it shows beyond the lip
    with the mouth open, and with the mouth shut how far its tip lies from its place. Then how many of all do not stand in
    the gum with the whole ring at their root, and the least of lip beside a tooth with the mouth shut."""
    skull, each = head_frame(), (teeth.MESH[0] + 1) * teeth.MESH[1] + 2
    every = skull.back(made["teeth"][0].astype(float)).reshape(-1, each, 3)
    count = {name: len(EVIDENCE["teeth"][name]) for name in ("upper", "lower")}
    if len(every) != 2 * sum(count.values()):
        raise ValueError(f"{len(every)} teeth, but evidence.teeth in adult.json has rows for {2 * sum(count.values())}")
    shut = {name: skull.back(made[name][0].astype(float)) for name in ("hide", "mouth", "teeth")}
    gape = SPEC["movement"]["limits"]["jaw"]["open"][1]  # As wide as the mouth opens.
    wide = {name: p + shares[name][:, None] * (jaws.turned(p, np.zeros(3), gape) - p) for name, p in shut.items()}
    lips = measure.Probe(shut["hide"], made["hide"][1][(shut["hide"][made["hide"][1]][:, :, 0] > 150).all(1)])
    cover = []
    for p in every[: count["upper"], ::3]:  # Level outward from the midline, and forward at the front.
        got = np.array([lips.reach(q, unit(np.array((max(q[0] - 560, 0), q[1], 0)))) for q in p])
        # A few rays leave between the lips and find no skin.
        cover.append(np.nanmin(got) if np.isfinite(got).mean() > 0.7 else np.nan)
    side = np.vstack([wide["hide"], wide["mouth"]])
    faces = np.vstack([made["hide"][1], made["mouth"][1] + len(wide["hide"])])
    faces = faces[(np.linalg.norm(side[faces].mean(1) - wide["teeth"].mean(0), axis=1) < 480)]
    rows, first, open_ = [], 0, wide["teeth"].reshape(-1, each, 3)
    loose = mesh.Solid(side, faces, 0.7)(open_[:, : teeth.MESH[1]].reshape(-1, 3)).reshape(len(every), -1).max(1) > 0
    for name in ("upper", "lower"):
        up = -1 if name == "upper" else 1
        for i, c in enumerate(EVIDENCE["teeth"][name]):
            low, p = every[first + i], open_[first + i]
            end = (low[:, 2] * up).argmax()
            near = faces[(np.linalg.norm(side[faces].mean(1) - p.mean(0), axis=1) < 90)]
            probe = measure.Probe(side, near)
            free = [
                np.linalg.norm(q - p[end])
                for q in p[p[:, 1] > np.median(p[:, 1]) - 0.1]
                if not len(probe.cuts(q + (0, 0.2, 0), (0, 1, 0)))
            ]
            rows.append((f"{name} {i + 1}", c[6], np.linalg.norm(low[end] - c[3:6]), max(free, default=0.0)))
        first += 2 * count[name]
    return rows, int(loose.sum()), np.min(cover)


def claws(made, skin):
    """Every claw. Rows of (name, distance of its tip from the evidence in mm, share of its surface that can be seen, by
    how many mm its height or its width halfway along the horn is off, where the evidence gives them)."""
    v, f = made["claws"]
    own = surface.pieces(f, len(v))[1]
    middle, rows = np.array([v[own == i].mean(0) for i in range(own.max() + 1)]), []
    area = np.linalg.norm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), axis=1)
    free = skin.solid(v[f].mean(1).astype(float)) > 0
    for name, tip in EVIDENCE["claw_tips"].items():
        for side, word in ((1, "left"), (-1, "right")):
            at = np.array(tip, float) * (1, side, 1)
            i = np.linalg.norm(middle - at, axis=1).argmin()
            here = own[f[:, 0]] == i
            away = np.linalg.norm(v[own == i] - at, axis=1).min()
            off = np.nan
            if name in EVIDENCE["claws_halfway"]:
                count, around = talons.MESH["finger"]
                ring = v[own == i][count // 2 * around :][:around].astype(float)
                axes = np.linalg.svd(ring - ring.mean(0))[2][:2]  # Along its height and across it.
                off = np.abs(np.ptp(ring @ axes.T, axis=0) - EVIDENCE["claws_halfway"][name]).max()
            rows.append((f"{word} {name}", away, area[here & free].sum() / area[here].sum(), off))
    return rows


def soles(made, high=6.0, step=3.0):
    """The left foot on the ground: which share of the pads of the evidence it covers, and how much it adds to them, as a
    share of the same. A sole is what lies lower than so many mm, seen from below."""
    v, f = made["hide"]
    low = f[(v[f][:, :, 2] < high).all(1) & (v[f][:, :, 1] > 0).all(1)]
    at = np.stack(np.meshgrid(np.arange(-80, 440, step), np.arange(-20, 420, step), indexing="ij"), -1).reshape(-1, 2)
    want = np.any([points_in_poly(at, np.array(line, float)) for line in EVIDENCE["pads"].values()], 0)
    if not len(low):
        return np.nan, np.nan
    places = mesh.Solid(v.astype(float), low, step).places  # Laid densely on every triangle.
    have = cKDTree(places[:, :2]).query(at)[0] < step
    return (have & want).sum() / want.sum(), (have & ~want).sum() / want.sum()


def bones(made, skin):
    """How many mm of skin and flesh, or of horn on the crests, lie over the bones: {bone: (the least, where, all)}.
    Every place of the evidence counts, but in the openings of the skull. There the evidence lets the skin sink in below
    the bones around, so it gives a thickness below 0, and in the eye socket lies the eye."""
    groups = {name: np.array(rows, float) for name, rows in EVIDENCE["bones"].items()}
    # A rib is 12 to 20 mm thick, and the line of the evidence runs through its middle.
    groups["ribs"] = np.vstack([np.array(line, float) + (0, 8, 0) for line in EVIDENCE["ribs"].values()])
    groups["bony points"] = np.array([row[1:] for row in EVIDENCE["bony_points"]["rows"]], float)
    out = {}
    for name, places in groups.items():
        depth = skin.depth(places)
        out[name] = depth.min(), places[depth.argmin()], depth
    rows = np.array(EVIDENCE["head_bones"]["rows"], float)
    eye = EVIDENCE["eye"]
    away = np.hypot(rows[:, 0] - eye["center"][0], rows[:, 2] - eye["center"][2])
    rows = rows[(rows[:, 3] > 0) & ((away > eye["diameter"] / 2) | (rows[:, 1] < eye["center"][1]))]
    places = head_frame()(rows[:, :3])
    v, f = made["crests"]
    depth = np.maximum(skin.depth(places), -mesh.Solid(v.astype(float), f, 1.5)(places))
    out["skull and lower jaw"] = depth.min(), rows[depth.argmin(), :3], depth
    return out


def weighed(skin):
    """The volume in cubic meters, the weight in kg and the center of mass in mm. Head, neck and chest are lighter than
    the rest, because they hold air. The neck begins at its first joint. The arms do not belong to the chest: they lie
    more than a tenth outside of the oval that a cut through the trunk is."""
    p, c = masses.fill([(skin.v, skin.f)], CELL), SPEC["movement"]["masses"]
    x, y, z = p[:, 0], np.abs(p[:, 1]), p[:, 2]
    rows = np.array(EVIDENCE["stations"]["rows"], float)
    bottom, top, half, wide = (np.interp(x, rows[:, 0], rows[:, k]) for k in (1, 2, 3, 4))
    u = np.where(z > wide, (z - wide) / (top - wide), (wide - z) / (wide - bottom))
    power = SPEC["stations"]["exponent"]
    chest = (x > c["chest_from"]) & ((y / half) ** power + np.clip(u, 0, None) ** power < 1.1)
    neck = x > next(1000 * at[0] for name, _, at in SPEC["skeleton"]["middle"] if name == "neck_1")
    head = head_frame().back(p)[:, 0] > 0
    density = np.select([head, neck, chest], [c["head"], c["neck"], c["chest"]], c["rest"])
    weight = density * CELL**3 / 1e9
    return len(p) * CELL**3 / 1e9, weight.sum(), (p * weight[:, None]).sum(0) / weight.sum()


def eye(made):
    """The left eye in mm: how far its ball lies from its place, the diameter of the ball, length and height of the
    opening between the lids as seen against the direction of sight, and how high the lids stand over the ball 3 mm beside
    the opening. Their edges are beveled, so they are lower there."""
    skull, c = head_frame(), EVIDENCE["eye"]
    place, ahead, up = np.array(c["center"], float), *np.deg2rad((c["from_straight_ahead"], c["upward"]))
    out = np.array((np.cos(up) * np.cos(ahead), np.cos(up) * np.sin(ahead), np.sin(up)))
    ball = skull.back(made["eyes"][0].astype(float))
    ball = ball[ball[:, 1] > 0]
    ball = ball[(ball - ball.mean(0)) @ out < 0]  # Without the cornea, which stands out in front.
    *middle, rest = np.linalg.lstsq(np.column_stack([2 * ball, np.ones(len(ball))]), (ball**2).sum(1), rcond=None)[0]
    radius = np.sqrt(rest + np.dot(middle, middle))
    along = unit(np.cross((0, 0, 1), out))
    high = np.cross(out, along)
    v, f = made["hide"]
    probe = measure.Probe(skull.back(v.astype(float)), f).near(place, 80)
    at = np.arange(-32, 32.1, 0.5)
    free, lids = np.zeros((len(at), len(at)), bool), np.full((len(at), len(at)), np.nan)
    for i, s in enumerate(at):
        for k, t in enumerate(at):
            depth = radius**2 - s**2 - t**2
            if depth > 0:
                found = probe.cuts(middle + s * along + t * high + (np.sqrt(depth) + 0.01) * out, out)
                free[i, k] = not len(found)
                lids[i, k] = found[0] if len(found) else np.nan
    long, tall = (np.ptp(at[free.any(k)]) + 0.5 if free.any() else np.nan for k in (1, 0))
    beside = lids[(np.abs(0.5 * distance_transform_edt(~free) - 3) < 0.5) & np.isfinite(lids)]
    return np.linalg.norm(middle - place), 2 * radius, long, tall, np.median(beside) if len(beside) else np.nan


def sizes(made, skin):
    """The large measures in mm by their names in the evidence: (what it is, how large it is)."""
    v, skull = skin.v, head_frame()
    crest = skull.back(made["crests"][0].astype(float))
    wide = lambda x: np.ptp(skin.cut(0, x)[:, 1])  # noqa: E731
    tall = lambda p: np.ptp(p[np.abs(p[:, 1]) < 40][:, 2])  # Without the thighs. # noqa: E731
    tail = v[v[:, 0] < -4500]
    return {
        "length": ("length from snout to tail tip", np.ptp(v[:, 0])),
        "back_over_the_hips": ("highest place of the back over the hips", v[np.abs(v[:, 0]) < 250][:, 2].max()),
        "trunk_height": ("deepest place of the trunk", max(tall(skin.cut(0, x)) for x in (360, 400, 440))),
        "chest_width": ("width of the chest", wide(760)),
        "thighs_width": ("width over the thighs", max(wide(x) for x in (0, 60, 120))),
        "tail_tip_height": ("height of the tail tip", tail[tail[:, 0].argmin(), 2]),
        "snout": ("head, tip of the snout before the joint of the jaw", skull.back(v)[:, 0].max()),
        "crest_top": ("head, top of the crest over the joint of the jaw", crest[:, 2].max()),
        "crest_beside_the_midline": ("head, edge of the crest beside the midline", np.abs(crest[:, 1]).max()),
    }


def seams(made):
    """The edges of the hide that are bent by more than 60 and 90 degrees: (limit, how many, where). Such places look torn.
    In the corners of the mouth and round the eyes the skin really folds, so they do not count."""
    v, f = made["hide"]
    local = head_frame().back(v.astype(float))
    local[:, 1] = np.abs(local[:, 1])
    folded = np.linalg.norm(local - EVIDENCE["eye"]["center"], axis=1) < 45
    folded |= np.linalg.norm(local - mouth.lip()[-1], axis=1) < 30
    f = f[~folded[f].any(1)]
    rows, _ = mesh.edges(f, len(v))
    bend = animal.bends(v, f, rows)
    return [(limit, int((bend > limit).sum()), v[rows[bend > limit, 0]]) for limit in (60, 90)]


def _spread(table, name, off, unit, most):
    """Two lines: how far off all but a few of the places lie, and the worst one."""
    off = np.sort(np.abs(np.where(np.isfinite(off), off, np.inf)))
    words = f"{name}: {SHARE:.0%} of {len(off)} places are off by less than"
    table.row(words, off[int(np.ceil(SHARE * len(off))) - 1], 0, unit, 0, most)
    table.row(f"{name}: the worst place is off by", off[-1], 0, unit, 0, SINGLE * most)


def strict(large, body, throat, legs, small):
    """Every single measure of the body against the limits of OUTLINE and AREA: how many there are, and in words those
    that lie farther off or are missing."""
    rows = [(what, got, EVIDENCE["sizes"][name][0]) for name, (what, got) in large.items()]
    for x, want, got in body:
        rows += [(f"{part} at x {x}", *pair) for part, *pair in zip(("belly", "back", "side"), got, want)]
    for x, want, got in throat:
        rows += [(f"neck at x {x}, {part}", *pair) for part, *pair in zip(("above", "below", "side"), got, want)]
    for name, share, want, got in legs:
        sides = zip(("front", "rear", "inner side", "outer side"), got, want)
        rows += [(f"{name} at {share:g} of its length, {part}", *pair) for part, *pair in sides]
    for name, joint, want, got in small:
        rows += [(f"{name}, joint {joint}, {part}", *pair) for part, *pair in zip(("width", "height"), got, want)]
    rows = [row for row in rows if np.isfinite(row[2])]
    areas = [(x, got[3] / want[3] - 1) for x, want, got in body if np.isfinite(want[3])]
    far = [f"{what}: {got - want:+.0f} mm" for what, got, want in rows if not abs(got - want) <= OUTLINE]
    far += [f"area at x {x}: {off:+.1%}" for x, off in areas if not abs(off) <= AREA]
    return len(rows) + len(areas), far


def _listed(title, rows):
    print(f"\n{title}" + (":" if len(rows) else "."), *rows, sep="\n  ")


def report(made, shares, cuts=False):
    """Print all measures beside the evidence. Returns how many lie outside of what is let pass."""
    skin, outside = Skin(made), []

    def show(title, rows):
        table = measure.Table(("", "mm", "deg", "kg", "%"))
        for row in rows:
            table.row(*row)
        outside.extend(row[0] for row in table.rows if row[4])
        print(f"\n{title}")
        table.show()

    volume, weight, center = weighed(skin)
    large = sizes(made, skin)
    rows = [(name, *one, "mm") for name, one in large.items()]
    rows += [("volume", "volume", volume, "m3"), ("weight", "weight", weight, "kg")]
    words = "ahead of the hips", "beside the midline", "over the ground"
    for name, word, got in zip(("center_ahead", "center_beside", "center_height"), words, center):
        rows.append((name, f"center of mass {word}", got, "mm"))
    wanted = {name: EVIDENCE["sizes"][name] for name, *_ in rows}
    show("Sizes", [(what, got, wanted[name][0], unit, *wanted[name][1:]) for name, what, got, unit in rows])

    body, throat, legs, small = stations(skin), neck(skin), limbs(skin), digits(skin)
    if cuts:
        for x, want, got in body:
            print(x, *(f"{g - w:+8.0f}" if k < 3 else f"{g / w - 1:+8.1%}" for k, (w, g) in enumerate(zip(want, got))))
        for x, want, got in throat:
            print("neck", x, *(f"{d:+7.0f}" for d in got - want))
        for name, share, want, got in legs:
            print(f"{name} {share}", *(f"{g:6.0f} ({g / w - 1:+.0%})" for w, g in zip(want, got)))
        for name, i, want, got in small:
            print(name, i, *(f"{g:6.1f} ({g - w:+.1f})" for w, g in zip(want, got)))
    off = {
        k: np.array([got[i] - want[i] for _, want, got in body if np.isfinite(want[i])])
        for i, k in enumerate(("belly", "back", "sides"))
    }
    off["area"] = np.array([got[3] / want[3] - 1 for x, want, got in body if np.isfinite(want[3]) and x > THIN])
    kept = measure.Table(("", "mm", "deg", "%"))
    for name in ("back", "belly", "sides"):
        _spread(kept, f"line of the {name}", off[name], "mm", OUTLINE)
    _spread(kept, "area of the cuts", 100 * off["area"], "%", 100 * AREA)
    _spread(kept, "neck, square to its axis", np.concatenate([got - want for _, want, got in throat]), "mm", OUTLINE)
    for name in EVIDENCE["limbs"]:
        ratio = np.concatenate([(got / want - 1)[np.isfinite(want)] for part, _, want, got in legs if part == name])
        down, up = FLESHY if name in ("thigh", "shank") else LEAN
        kept.row(
            f"{name}: most over the evidence",
            100 * np.max(np.where(np.isfinite(ratio), ratio, np.inf)),
            0,
            "%",
            -100,
            100 * up,
        )
        kept.row(
            f"{name}: most under it",
            100 * np.min(np.where(np.isfinite(ratio), ratio, -np.inf)),
            0,
            "%",
            -100 * down,
            100,
        )
    ends = np.concatenate([(got - want)[np.isfinite(want)] for *_, want, got in small])
    _spread(kept, "toes and fingers at their joints", ends, "mm", 6)
    wide, line = head(made)
    _spread(kept, "head from both sides", np.array([off for *_, off in wide]), "mm", 7)
    chin = [got[1] - want[1] for x, want, got in line if CHIN[0] < x < CHIN[1]]
    kept.row("head, chin deeper than in the evidence", -np.min(chin), 11, "mm", 0, 15)
    ends = np.concatenate(
        [(got - want)[np.isfinite(want) & ((True, not CHIN[0] < x < CHIN[1]))] for x, want, got in line]
    )
    _spread(kept, "head, roof and lower jaw on the midline", ends, "mm", 8)
    if cuts:
        for x, z, far in sorted(wide, key=lambda r: -r[2])[:25]:
            print(f"head x {x} z {z}: {far:.1f} off")
        for x, want, got in line:
            print("head", x, np.round(got - want, 1))
    outside.extend(row[0] for row in kept.rows if row[4])
    print("\nCuts of the body, the limbs and the head: how far they lie off the evidence")
    kept.show()

    (each, loose, lips), count = tooth(made, shares), 2 * sum(len(EVIDENCE["teeth"][k]) for k in ("upper", "lower"))
    found = surface.pieces(made["teeth"][1], len(made["teeth"][0]))[0]
    seen = np.array([(want, got) for _, want, _, got in each])
    other = (~(np.abs(seen[:, 1] - seen[:, 0]) <= 10)).sum()
    rows = [
        ("teeth above and below, both sides", found, count, "", count, count),
        ("mouth shut, least of lip beside an upper tooth", lips, 8, "mm", 3, 30),
        ("teeth that do not stand in the gum", loose, 0, "", 0, 0),
        ("farthest tip from its place", np.max([r[2] for r in each]), 0, "mm", 0, 6),
        ("mouth open, the longest tooth shows", seen[:, 1].max(), seen[:, 0].max(), "mm", 28, 42),
        ("teeth that show 10 mm less or more than they should", other, 0, "", 0, 4),
    ]
    if cuts:
        for name, want, away, got in each:
            print(f"{name}: tip {away:.1f} mm off, shows {got:.0f}, wanted {want:.0f}")
    every, count = claws(made, skin), 2 * len(EVIDENCE["claw_tips"])
    found = surface.pieces(made["claws"][1], len(made["claws"][0]))[0]
    halfway = np.max([r[3] for r in every if "finger" in r[0]])
    away, ball, long, tall, lid = eye(made)
    want = EVIDENCE["eye"]
    rows += [
        ("claws", found, count, "", count, count),
        ("farthest tip of a claw from its place", np.max([r[1] for r in every]), 0, "mm", 0, 9),
        ("claws of the fingers halfway, height or width off by", halfway, 0, "mm", 0, 3),
        ("least share of a claw that can be seen", 100 * np.min([r[2] for r in every]), 50, "%", 34, 100),
        ("eye, its ball off its place", away, 0, "mm", 0, 3),
        ("eye, diameter of the ball", ball, want["diameter"], "mm", 53, 57),
        ("eye, length of the opening", long, want["opening"][0], "mm", 33, 43),
        ("eye, height of the opening", tall, want["opening"][1], "mm", 24, 33),
        ("eye, lids over the ball 3 mm beside the opening", lid, 4, "mm", 1.5, 8),
    ]
    high, long = lump(skin)
    want = EVIDENCE["lump_on_the_left_shin"]
    rows += [
        ("healed lump on the left shin, height", high, want["high"], "mm", 12, 25),
        ("its length", long, want["long"], "mm", 110, 200),
    ]
    covered, more = soles(made)
    rows += [
        ("pads of the left foot that touch the ground", 100 * covered, 100, "%", 85, 100),
        ("sole beside the pads, as a share of them", 100 * more, 0, "%", 0, 35),
    ]
    show("Teeth, claws, eyes and soles", rows)

    rows = []
    for name, (least, place, depth) in bones(made, skin).items():
        # The evidence itself has only 1 to 3 mm of skin over nose and crests, and 3 mm at the end of the tail.
        low = {"skull and lower jaw": 0, "bony points": 2}.get(name, 3)
        rows.append((f"{name}: least flesh and skin over {len(depth)} places", least, 10, "mm", low, 60))
        if cuts:
            print(f"{name}: least at {np.round(place)}, half of them under {np.median(depth):.0f} mm")
    show("Bones in the flesh", rows)

    faults = measure.Table()
    measure.closed(skin.v, skin.f, faults.row)
    for name in ("teeth", "claws", "crests"):
        faults.row(f"{name}: places where they pass through each other", len(crossing.itself(*made[name])), 0, "", 0, 0)
    for limit, count, _ in seams(made):
        faults.row(f"edges of the skin bent by more than {limit} degrees", count, 0, "", 0, 40 if limit < 90 else 6)
    outside.extend(row[0] for row in faults.rows if row[4])
    print("\nFaults of the mesh")
    faults.show()

    _listed("Where this check is softer than a ruler", SOFTER)
    count, far = strict(large, body, throat, legs, small)
    _listed(f"Counted strictly, {len(far)} of {count} measures lie farther off than {OUTLINE:g} mm or {AREA:.0%}", far)
    places = np.concatenate([[off for *_, off in wide], *((got - want)[np.isfinite(want)] for _, want, got in line)])
    off = ~(np.abs(places) <= OUTLINE)
    print(f"and {off.sum()} of {len(off)} places on the sides and in the middle of the head")
    _listed(f"With what is let pass, {len(outside)} measures lie outside", outside)
    return len(outside)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("form")
    parser.add_argument("--cuts", action="store_true", help="print every single cut")
    args = parser.parse_args()
    with np.load(args.form) as data:
        made = {name[:-2]: (data[name], data[f"{name[:-2]}_f"]) for name in data if name.endswith("_v")}
        shares = {name[:-4]: data[name] for name in data if name.endswith("_jaw")}
    sys.exit(1 if report(made, shares, args.cuts) else 0)
