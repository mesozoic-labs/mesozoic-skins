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
from scipy.spatial import cKDTree
from skimage.measure import points_in_poly

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
import teeth
from adult import SPEC, head_frame
from sculptkit import crossing, jaws, masses, measure, mesh, surface
from sculptkit.joints import unit

EVIDENCE = SPEC["evidence"]
#: The width in mm of the cells that are weighed.
CELL = 12.0
#: How far a measure may lie off the evidence. In mm for the outline of the body, as a share for the area of a cut and,
#: up and down, for the distance of the skin from the axis of thigh and shin and of the other parts of the limbs.
OUTLINE, AREA = 12.0, 0.06
FLESHY, LEAN = (0.12, 0.17), (0.15, 0.17)
#: These parts of the outline have thighs, arms or the shoulder beside them: from and to in x. There the width and the
#: area of the trunk cannot be measured.
BESIDE = (-620, 640), (900, 1500)
#: Which sides of a slice of a limb lie free: from which share of the way between the joints on.
FREE = {
    "thigh": {"front": 0.9, "rear": 0.9, "inner": 0.9, "outer": 0.2},
    "shank": {"front": 0.0, "rear": 0.0, "inner": 0.0, "outer": 0.0},
    "metatarsus": {"front": 0.0, "rear": 0.0, "inner": 0.0, "outer": 0.0},
    "upper_arm": {"front": 0.7, "rear": 0.4, "inner": 0.7, "outer": 0.4},
    "forearm": {"front": 0.1, "rear": 0.0, "inner": 0.0, "outer": 0.0},
}


class Skin:
    """The hide and the lining of the mouth, which close each other, and what can be asked of them."""

    def __init__(self, made):
        (v, f), (w, g) = made["hide"], made["mouth"]
        away, same = cKDTree(v).query(w, distance_upper_bound=1e-3)
        new = ~np.isfinite(away)
        goes = np.where(new, len(v) + np.cumsum(new) - 1, same)
        self.v, self.f = np.vstack([v, w[new]]).astype(float), np.vstack([f, goes[g]])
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
    """The left limbs, cut square to the lines between their joints. Rows of (limb, share of the way, wanted, got):
    front, rear, inner and outer distance of the skin from that line in mm, where it lies free."""
    rows = []
    for name, c in EVIDENCE["limbs"].items():
        a, b, front = (np.array(c[k], float) for k in ("from", "to", "front"))
        outer = np.cross(unit(b - a), front)
        outer *= np.sign(outer[1])
        for share, *want in c["rows"]:
            ways, free = (front, -front, -outer, outer), [share >= FREE[name][k] for k in ("front", "rear", "inner", "outer")]
            at = a + share * (b - a)
            got = [skin.probe.reach(at, way) if ok else np.nan for way, ok in zip(ways, free)]
            rows.append((name, share, np.where(free, want, np.nan), np.array(got)))
    return rows


def digits(skin):
    """Toes and fingers at their joints. Rows of (name, joint, wanted, got): half width, and height over the joint for a
    toe or half height for a finger. The roots lie in the foot and in the palm and cannot be measured."""
    rows = []
    for part, others in (("toes", "above"), ("fingers", "high")):
        for name, c in EVIDENCE["digits"][part].items():
            places = np.array(c["joints"], float)
            for i in range(1, len(places) - 1):
                along = unit(places[i + 1] - places[i - 1])
                if part == "toes":
                    across = unit(np.cross((0, 0, 1), along))
                    got = skin.probe.across(places[i], across) / 2, skin.probe.reach(places[i], (0, 0, 1))
                else:
                    bend = unit(np.cross(places[-2] - places[-3], places[-1] - places[-2]))
                    got = tuple(skin.probe.across(places[i], way) / 2 for way in (bend, np.cross(along, bend)))
                rows.append((f"{part[:-1]} {name}", i, np.array((c["half"][i], c[others][i])), np.array(got)))
    return rows


def head(made):
    """The head from both sides, from above and below, with its mouth shut and its crests. Rows of (x, z, wanted, got):
    half width at equal heights in the frame of the head, for each side of the animal. And rows of (x, wanted, got): the
    line of the roof and that of the lower jaw on the midline."""
    skull, c = head_frame(), EVIDENCE["head"]
    v = np.vstack([made["hide"][0], made["crests"][0]]).astype(float)
    f = np.vstack([made["hide"][1], made["crests"][1] + len(made["hide"][0])])
    v = skull.back(v)
    f = f[(v[f][:, :, 0] > -80).all(1)]
    corners, wide, line = v[f], [], []
    eye, nostril, ear = (np.array(SPEC[k]["center"], float) for k in ("eye", "nostril", "ear"))
    for i, x in enumerate(c["x"]):
        some = f[(corners[:, :, 0].min(1) <= x + 0.2) & (corners[:, :, 0].max(1) >= x + 0.2)]
        probe = measure.Probe(v, some)
        for z, *want in zip(c["z"], c["upper"][i], c["lower"][i]):
            want = [w for w in want if w is not None]
            hollow = any(np.hypot(x - p[0], z - p[2]) < r for p, r in ((eye, 30), (nostril, 17), (ear, 17)))
            if not want or hollow:
                continue
            for side in (1, -1):
                found = probe.cuts((x + 0.2, 400 * side, z), (0, -side, 0))
                wide.append((x, z, max(want), 400 - found[0] if len(found) else np.nan))
    for x, top, low in c["profile"]:
        some = f[(corners[:, :, 0].min(1) <= x + 0.2) & (corners[:, :, 0].max(1) >= x + 0.2)]
        probe = measure.Probe(v, some)
        ends = [probe.cuts((x + 0.2, 0.3, 200 + 600 * way), (0, 0, -way)) for way in (1, -1)]
        got = [200 + way * (600 - end[0]) if len(end) else np.nan for way, end in zip((1, -1), ends)]
        line.append((x, np.array([top, np.nan if low is None else low], float), np.array(got)))
    return wide, line


def tooth(made, shares, gape=55.0):
    """Every tooth on the left with the mouth open. Rows of (name, wanted, got) in mm: the place of its tip with the mouth
    shut, as its distance from that of the evidence, and how much of it shows beyond the lip. And how many teeth do not
    stand in the gum with the whole ring at their root."""
    skull, each = head_frame(), teeth.MESH[0] * teeth.MESH[1] + 1
    every = skull.back(made["teeth"][0].astype(float)).reshape(-1, each, 3)
    count = {name: len(EVIDENCE["teeth"][name]) for name in ("upper", "lower")}
    if len(every) != 2 * sum(count.values()):
        raise ValueError(f"{len(every)} teeth")
    turned = {}
    for name in ("hide", "mouth", "teeth"):
        p = skull.back(made[name][0].astype(float))
        turned[name] = p + shares[name][:, None] * (jaws.turned(p, np.zeros(3), gape) - p)
    side = np.vstack([turned["hide"], turned["mouth"]])
    faces = np.vstack([made["hide"][1], made["mouth"][1] + len(turned["hide"])])
    rows, first, loose = [], 0, 0
    gum = mesh.Solid(side, faces[(np.abs(side[faces][:, :, 0] - 460) < 260).all(1)], 0.7)
    for name in ("upper", "lower"):
        up = -1 if name == "upper" else 1
        for i, c in enumerate(EVIDENCE["teeth"][name]):
            shut, wide = every[first + i], turned["teeth"].reshape(-1, each, 3)[first + i]
            tip = shut[(shut[:, 2] * up).argmax()]
            out = wide[wide[:, 1] > np.median(wide[:, 1]) - 0.1]
            near = faces[(np.linalg.norm(side[faces].mean(1) - wide.mean(0), axis=1) < 90)]
            probe, end = measure.Probe(side, near), wide[(shut[:, 2] * up).argmax()]
            free = [np.linalg.norm(p - end) for p in out if not len(probe.cuts(p + (0, 0.2, 0), (0, 1, 0)))]
            rows.append((f"{name} {i + 1}", c[6], np.linalg.norm(tip - c[3:6]), max(free, default=0.0)))
        for i in range(2 * count[name]):
            ring = turned["teeth"].reshape(-1, each, 3)[first + i, : teeth.MESH[1]]
            loose += gum(ring).max() > 0
        first += 2 * count[name]
    return rows, int(loose)


def claws(made, skin):
    """Every claw. Rows of (name, distance of its tip from the evidence in mm, share of its surface that can be seen)."""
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
            rows.append((f"{word} {name}", away, area[here & free].sum() / area[here].sum()))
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


def bones(skin):
    """How many mm of skin and flesh lie over the bones: {bone: (the least, where)}. Every place of the evidence
    counts."""
    groups = {name: np.array(rows, float) for name, rows in EVIDENCE["bones"].items()}
    # A rib is 12 to 20 mm thick, and the line of the evidence runs through its middle.
    groups["ribs"] = np.vstack([np.array(line, float) + (0, 8, 0) for line in EVIDENCE["ribs"].values()])
    groups["bony points"] = np.array([row[1:] for row in EVIDENCE["bony_points"]["rows"]], float)
    out = {}
    for name, places in groups.items():
        depth = skin.depth(places)
        out[name] = depth.min(), places[depth.argmin()], depth
    rows = np.array(EVIDENCE["head_bones"]["rows"], float)
    depth = skin.depth(head_frame()(rows[:, :3]))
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
    """The opening between the lids of the left eye, length and height in mm, and how high the lids stand over the ball:
    what a line from the ball straight outward meets."""
    skull, c = head_frame(), SPEC["eye"]
    out = unit(np.array(c["axis"], float))
    along = unit(np.cross((0, 0, 1), out))
    high = np.cross(out, along)
    v, f = made["hide"]
    probe = measure.Probe(skull.back(v.astype(float)), f).near(np.array(c["center"], float), 80)
    at, radius = np.arange(-32, 32.1, 0.5), c["diameter"] / 2
    free, lids = np.zeros((len(at), len(at)), bool), []
    for i, s in enumerate(at):
        for k, t in enumerate(at):
            rest = radius**2 - s**2 - t**2
            if rest > 0:
                p = np.array(c["center"], float) + s * along + t * high + np.sqrt(rest) * out
                found = probe.cuts(p + 0.01 * out, out)
                free[i, k] = not len(found)
                if len(found):
                    lids.append(found[0])
    long, tall = (np.ptp(at[free.any(k)]) + 0.5 if free.any() else np.nan for k in (1, 0))
    return long, tall, np.median(lids) if lids else np.nan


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
        "deepest place of the trunk": (max(np.ptp(skin.cut(0, x)[np.abs(skin.cut(0, x)[:, 1]) < 40][:, 2]) for x in (360, 400, 440)), 1086, 1046, 1126),
        "width of the chest": (wide(760), 624, 600, 660),
        "width over the thighs": (max(wide(x) for x in (0, 60, 120)), 682, 650, 715),
        "height of the tail tip": (tail[tail[:, 0].argmin(), 2], 1673, 1663, 1683),
        "head, tip of the snout before the joint of the jaw": (front, 657, 640, 675),
        "head, top of the crest over the joint of the jaw": (crest[:, 2].max(), 341, 336, 346),
        "head, edge of the crest beside the midline": (np.abs(crest[:, 1]).max(), 100, 96, 104),
    }


def seams(made):
    """The number of edges of the hide that are bent by more than 60 and 90 degrees. Such places look torn."""
    v, f = made["hide"]
    normal = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    normal /= np.maximum(np.linalg.norm(normal, axis=1), 1e-9)[:, None]
    rows, _ = mesh.edges(f, len(v))
    bend = np.rad2deg(np.arccos(np.clip((normal[rows[:, 4]] * normal[rows[:, 5]]).sum(1), -1, 1)))
    return [(limit, int((bend > limit).sum()), v[rows[bend > limit, 0]]) for limit in (60, 90)]


def _spread(table, name, off, unit, most, share=0.95):
    """Two lines: how far off all but a few of the places lie, and the worst one."""
    off = np.sort(np.abs(np.where(np.isfinite(off), off, np.inf)))
    table.row(f"{name}: {share:.0%} of {len(off)} places are off by less than", off[int(np.ceil(share * len(off))) - 1], 0, unit, 0, most)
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

    table = measure.Table()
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
    off = {k: np.array([got[i] - want[i] for _, want, got in body if np.isfinite(want[i])]) for i, k in enumerate(("belly", "back", "sides"))}
    off["area"] = np.array([got[3] / want[3] - 1 for x, want, got in body if np.isfinite(want[3]) and x > -4700])
    del table
    kept = measure.Table(("", "mm", "deg", "%"))
    for name in ("back", "belly", "sides"):
        _spread(kept, f"line of the {name}", off[name], "mm", OUTLINE)
    _spread(kept, "area of the cuts", 100 * off["area"], "%", 100 * AREA)
    _spread(kept, "neck, square to its axis", np.concatenate([got - want for _, want, got in throat]), "mm", OUTLINE)
    for name in EVIDENCE["limbs"]:
        ratio = np.concatenate([(got / want - 1)[np.isfinite(want)] for part, _, want, got in legs if part == name])
        down, up = FLESHY if name in ("thigh", "shank") else LEAN
        kept.row(f"{name}: most over the evidence", 100 * np.max(np.where(np.isfinite(ratio), ratio, np.inf)), 0, "%", -100, 100 * up)
        kept.row(f"{name}: most under it", 100 * np.min(np.where(np.isfinite(ratio), ratio, -np.inf)), 0, "%", -100 * down, 100)
    _spread(kept, "toes and fingers at their joints", np.concatenate([got - want for *_, want, got in small]), "mm", 6)
    wide, line = head(made)
    _spread(kept, "head, half widths on both sides", np.array([got - want for *_, want, got in wide]), "mm", 7)
    ends = np.concatenate([(got - want)[np.isfinite(want)] for _, want, got in line])
    _spread(kept, "head, roof and lower jaw on the midline", ends, "mm", 8)
    if cuts:
        for x, z, want, got in sorted(wide, key=lambda r: -abs(r[3] - r[2]))[:25]:
            print(f"head x {x} z {z}: {got:.0f} wanted {want:.0f}")
        for x, want, got in line:
            print("head", x, np.round(got - want, 1))
    outside.extend(row[0] for row in kept.rows if row[4])
    print("\nCuts of the body, the limbs and the head: how far they lie off the evidence")
    kept.show()

    rows, (each, loose) = [], tooth(made, shares)
    rows.append(("teeth above and below, both sides", len(made["teeth"][0]) / (teeth.MESH[0] * teeth.MESH[1] + 1), 76, "", 76, 76))
    rows.append(("teeth that do not stand in the gum", loose, 0, "", 0, 0))
    rows.append(("farthest tip from its place", max(r[2] for r in each), 0, "mm", 0, 6))
    seen = np.array([(want, got) for _, want, _, got in each])
    rows.append(("mouth open, the longest tooth shows", seen[:, 1].max(), 34.9, "mm", 28, 42))
    rows.append(("teeth that show 10 mm less or more than they should", (np.abs(seen[:, 1] - seen[:, 0]) > 10).sum(), 0, "", 0, 4))
    if cuts:
        for name, want, away, got in each:
            print(f"{name}: tip {away:.1f} mm off, shows {got:.0f}, wanted {want:.0f}")
    every = claws(made, skin)
    rows.append(("claws", surface.pieces(made["claws"][1], len(made["claws"][0]))[0], 14, "", 14, 14))
    rows.append(("farthest tip of a claw from its place", max(r[1] for r in every), 0, "mm", 0, 9))
    rows.append(("least share of a claw that can be seen", min(r[2] for r in every), 0.5, "m", 0.34, 1))
    long, tall, lid = eye(made)
    rows += [("eye, length of the opening", long, 38, "mm", 33, 43), ("eye, height of the opening", tall, 30, "mm", 24, 33)]
    rows.append(("eye, lids over the ball", lid, 4, "mm", 1.5, 8))
    covered, more = soles(made)
    rows += [("pads of the left foot on the ground", covered, 1, "m", 0.85, 1), ("sole beside the pads", more, 0, "m", 0, 0.35)]
    show("Teeth, claws, eyes and soles", rows)

    rows = []
    for name, (least, place, depth) in bones(skin).items():
        rows.append((f"{name}: least flesh and skin over {len(depth)} places", least, 10, "mm", 3, 60))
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
