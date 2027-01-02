"""Measure the finished mesh and print it beside the evidence.

python check.py OUT/form.npz           sizes, weight, cuts of body and limbs, head, teeth, claws, soles, bones, faults
python check.py OUT/form.npz --cuts    every single cut as well

The numbers of the evidence stand in the section "evidence" of adult.json. No part of the form is built from them, so a
fault of the sculpt cannot hide in them. What cannot be measured, because the skin or a part is missing there, is not a
number and counts as outside.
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
import talons
import teeth
from adult import SPEC, head_frame
from sculptkit import crossing, jaws, masses, measure, mesh, surface
from sculptkit.joints import unit

EVIDENCE = SPEC["evidence"]
#: The width in mm of the cells that are weighed.
CELL = 12.0
#: How far 95 percent of the places may lie off the evidence; a single one may lie 2.2 times as far. In mm for the
#: outline of the body, as a share for the area of a cut. Below that, as shares down and up, how far the skin may lie
#: nearer to or farther from the axis of thigh and shin and of the other parts of the limbs.
OUTLINE, AREA = 10.0, 0.05
FLESHY, LEAN = (0.12, 0.17), (0.15, 0.17)
#: These parts of the outline have thighs, arms and shoulder or the back of the head beside them: from and to in x. There
#: the width and the area of trunk and neck cannot be measured.
BESIDE = (-620, 640), (900, 1500), (2160, 2300)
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


def tooth(made, shares, gape=55.0):
    """The teeth. First rows of (name, wanted, off, got) in mm for those on the left: how much of it shows beyond the lip
    with the mouth open, and with the mouth shut how far its tip lies from its place. Then how many of all do not stand in
    the gum with the whole ring at their root, and the least of lip beside a tooth with the mouth shut."""
    skull, each = head_frame(), (teeth.MESH[0] + 1) * teeth.MESH[1] + 2
    every = skull.back(made["teeth"][0].astype(float)).reshape(-1, each, 3)
    count = {name: len(EVIDENCE["teeth"][name]) for name in ("upper", "lower")}
    if len(every) != 2 * sum(count.values()):
        raise ValueError(f"{len(every)} teeth")
    shut = {name: skull.back(made[name][0].astype(float)) for name in ("hide", "mouth", "teeth")}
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
    the rest, because they hold air."""
    p, c = masses.fill([(skin.v, skin.f)], CELL), SPEC["movement"]["masses"]
    x, y, z = p[:, 0], np.abs(p[:, 1]), p[:, 2]
    rows = np.array(EVIDENCE["stations"]["rows"], float)
    bottom, top, half, wide = (np.interp(x, rows[:, 0], rows[:, k]) for k in (1, 2, 3, 4))
    u = np.where(z > wide, (z - wide) / (top - wide), (wide - z) / (wide - bottom))
    chest = (x > c["chest_from"]) & (x < rows[-10, 0]) & ((y / half) ** 2.25 + np.clip(u, 0, None) ** 2.25 < 1.1)
    head = head_frame().back(p)[:, 0] > 0
    density = np.select([head & (z > 1500), x > 1497, chest], [c["head"], c["neck"], c["chest"]], c["rest"])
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
    """The large measures in mm by name: (measured, wanted, from, to)."""
    v = skin.v
    skull = head_frame()
    crest = skull.back(made["crests"][0].astype(float))
    wide = lambda x: np.ptp(skin.cut(0, x)[:, 1])  # noqa: E731
    front = skull.back(v)[:, 0].max()
    tail = v[v[:, 0] < -4500]
    return {
        "length from snout to tail tip": (np.ptp(v[:, 0]), 7806, 7730, 7880),
        "highest place of the back over the hips": (v[np.abs(v[:, 0]) < 250][:, 2].max(), 2093, 2080, 2106),
        "deepest place of the trunk": (
            max(np.ptp(skin.cut(0, x)[np.abs(skin.cut(0, x)[:, 1]) < 40][:, 2]) for x in (360, 400, 440)),
            1086,
            1046,
            1126,
        ),
        "width of the chest": (wide(760), 624, 600, 660),
        "width over the thighs": (max(wide(x) for x in (0, 60, 120)), 682, 650, 715),
        "height of the tail tip": (tail[tail[:, 0].argmin(), 2], 1673, 1663, 1683),
        "head, tip of the snout before the joint of the jaw": (front, 657, 640, 675),
        "head, top of the crest over the joint of the jaw": (crest[:, 2].max(), 341, 336, 346),
        "head, edge of the crest beside the midline": (np.abs(crest[:, 1]).max(), 100, 96, 104),
    }


def seams(made):
    """The edges of the hide that are bent by more than 60 and 90 degrees: (limit, how many, where). Such places look torn.
    In the corners of the mouth and round the eyes the skin really folds, so they do not count."""
    v, f = made["hide"]
    local = np.abs(head_frame().back(v.astype(float)) * (0, 1, 0)) + head_frame().back(v.astype(float)) * (1, 0, 1)
    corners = np.linalg.norm(local - EVIDENCE["eye"]["center"], axis=1) < 45
    corners |= np.linalg.norm(local - (262, 105, 64), axis=1) < 30
    f = f[~corners[f].any(1)]
    rows, _ = mesh.edges(f, len(v))
    bend = animal.bends(v, f, rows)
    return [(limit, int((bend > limit).sum()), v[rows[bend > limit, 0]]) for limit in (60, 90)]


def _spread(table, name, off, unit, most, share=0.95):
    """Two lines: how far off all but a few of the places lie, and the worst one."""
    off = np.sort(np.abs(np.where(np.isfinite(off), off, np.inf)))
    table.row(
        f"{name}: {share:.0%} of {len(off)} places are off by less than",
        off[int(np.ceil(share * len(off))) - 1],
        0,
        unit,
        0,
        most,
    )
    table.row(f"{name}: the worst place is off by", off[-1], 0, unit, 0, 2.2 * most)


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
    rows = [(name, got, want, "mm", low, high) for name, (got, want, low, high) in sizes(made, skin).items()]
    rows += [
        ("volume", volume, 1.316, "m3", 1.25, 1.45), ("weight", weight, 1230, "kg", 1000, 1700),
        ("center of mass ahead of the hips", center[0], 84, "mm", 20, 200),
        ("center of mass beside the midline", center[1], 0, "mm", -6, 6),
        ("center of mass over the ground", center[2], 1564, "mm", 1530, 1600),
    ]  # fmt: skip
    show("Sizes", rows)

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
    off["area"] = np.array([got[3] / want[3] - 1 for x, want, got in body if np.isfinite(want[3]) and x > -4700])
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

    rows, (each, loose, lips) = [], tooth(made, shares)
    rows.append(
        (
            "teeth above and below, both sides",
            surface.pieces(made["teeth"][1], len(made["teeth"][0]))[0],
            76,
            "",
            76,
            76,
        )
    )
    rows.append(("mouth shut, least of lip beside an upper tooth", lips, 8, "mm", 3, 30))
    rows.append(("teeth that do not stand in the gum", loose, 0, "", 0, 0))
    rows.append(("farthest tip from its place", max(r[2] for r in each), 0, "mm", 0, 6))
    seen = np.array([(want, got) for _, want, _, got in each])
    rows.append(("mouth open, the longest tooth shows", seen[:, 1].max(), 34.9, "mm", 28, 42))
    rows.append(
        (
            "teeth that show 10 mm less or more than they should",
            (np.abs(seen[:, 1] - seen[:, 0]) > 10).sum(),
            0,
            "",
            0,
            4,
        )
    )
    if cuts:
        for name, want, away, got in each:
            print(f"{name}: tip {away:.1f} mm off, shows {got:.0f}, wanted {want:.0f}")
    every = claws(made, skin)
    rows.append(("claws", surface.pieces(made["claws"][1], len(made["claws"][0]))[0], 14, "", 14, 14))
    rows.append(("farthest tip of a claw from its place", max(r[1] for r in every), 0, "mm", 0, 9))
    rows.append(
        (
            "claws of the fingers halfway, height or width off by",
            max(r[3] for r in every if "finger" in r[0]),
            0,
            "mm",
            0,
            3,
        )
    )
    rows.append(("least share of a claw that can be seen", 100 * min(r[2] for r in every), 50, "%", 34, 100))
    away, ball, long, tall, lid = eye(made)
    want = EVIDENCE["eye"]
    rows += [
        ("eye, its ball off its place", away, 0, "mm", 0, 3),
        ("eye, diameter of the ball", ball, want["diameter"], "mm", 53, 57),
    ]
    rows.append(("eye, length of the opening", long, want["opening"][0], "mm", 33, 43))
    rows.append(("eye, height of the opening", tall, want["opening"][1], "mm", 24, 33))
    rows.append(("eye, lids over the ball", lid, 4, "mm", 1.5, 8))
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
    print(f"\n{len(outside)} measures lie outside" + (":" if outside else "."), *outside, sep="\n  ")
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
