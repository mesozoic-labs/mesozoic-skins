"""Measure the finished animal and print it beside the evidence: python check.py OUT"""

import sys
from collections import Counter
from pathlib import Path

import numpy as np
from scipy.signal import find_peaks

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))

import adult  # noqa: E402
import arms  # noqa: E402
import rigging  # noqa: E402
import skeleton  # noqa: E402
import web  # noqa: E402
from sculptkit import surface  # noqa: E402

UP, LEFT = skeleton.UP, skeleton.LEFT
ROWS = []


def row(name, got, want, unit="m", low=None, high=None):
    """Keep one line of the table. low and high are the range that the evidence allows, 3 percent either way if it gives none."""
    low, high = 0.97 * want if low is None else low, 1.03 * want if high is None else high
    ROWS.append((name, got, want, unit, "" if low <= got <= high else "outside"))


def size(name, got, section, key=None, pick=None, unit="m"):
    """The same with the number and the range from adult.json."""
    entry = adult.SPEC[section] if key is None else adult.SPEC[section][key]
    want = entry["value"] if pick is None else entry["value"][pick]
    row(name, got, want, unit, *(entry.get("range") or (None, None)))


class Probe:
    """Measures a closed mesh with straight lines. Millimetres."""

    def __init__(self, v, f):
        self.v, self.f, self.corners = v, f, v[f]

    def near(self, place, reach):
        """The same with only the skin around a place: much faster for short lines."""
        close = (np.linalg.norm(self.v - place, axis=1) < reach)[self.f].any(1)
        return Probe(self.v, self.f[close])

    def cuts(self, start, way):
        """Every distance at which a straight line passes the skin, in order."""
        start, way = np.asarray(start, float), np.asarray(way, float) / np.linalg.norm(way)
        a, b, c = (self.corners[:, i] for i in range(3))
        one, two = b - a, c - a
        cross = np.cross(way, two)
        size_ = (one * cross).sum(1)
        size_ = np.where(np.abs(size_) < 1e-9, 1e-9, size_)
        off = start - a
        u = (off * cross).sum(1) / size_
        turned = np.cross(off, one)
        r = (turned @ way) / size_
        t = (two * turned).sum(1) / size_
        return np.sort(t[(u >= 0) & (r >= 0) & (u + r < 1) & (t > 0)])

    def reach(self, start, way):
        """From a point inside to where the line first leaves the skin."""
        found = self.cuts(start, way)
        return found[0] if len(found) else np.nan

    def across(self, start, way):
        """The whole width through a point inside."""
        return self.reach(start, way) + self.reach(start, -np.asarray(way, float))


def volume(v, f, at=(0, 0, 0)):
    a, b, c = (v[f[:, i]] - np.asarray(at, float) for i in range(3))
    return (a * np.cross(b, c)).sum() / 6e9


def beyond(v, f, axis, at):
    """The volume beyond a plane across one of the axes. The cut lies in that plane, so measured from there it adds nothing."""
    flat, start = v.copy(), np.zeros(3)
    flat[:, axis] = np.maximum(flat[:, axis], at)
    start[axis] = at
    return volume(flat, f[v[f][:, :, axis].max(1) > at], start)


def pieces_volume(v, f):
    """The volume of many small pieces that are open where they stand on the skin."""
    _, piece = surface.pieces(f, len(v))
    edge = np.sort(np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1)
    edge, count = np.unique(edge, axis=0, return_counts=True)
    rim = np.unique(edge[count == 1])
    middle = np.column_stack([np.bincount(piece[rim], v[rim, i]) for i in range(3)]) / np.bincount(piece[rim])[:, None]
    return volume(v - middle[piece], f)


def body(probe):
    v, tip, eye = probe.v, skeleton.TIP, skeleton.EYE
    head = v[np.abs(v[:, 0] - eye[0]) < 60]
    size("mantle tip to the eyes", (v[:, 0].max() - eye[0]) / 1000, "size", "mantle_length")
    lips = v[(np.linalg.norm(v[:, 1:], axis=1) < 90) & (np.abs(v[:, 0] - skeleton.MOUTH[0]) < 60)]
    size("mantle tip to the lips", (v[:, 0].max() - lips[:, 0].min()) / 1000, "size", "tip_to_mouth")
    size("width of the mantle", probe.across((380, 0, 0), LEFT) / 1000, "body", "mantle_width")
    size("height of the mantle", probe.across((770, 0, 0), UP) / 1000, "body", "mantle_height")
    for back in (0.1, 0.3, 0.6):
        want = 2 * np.interp(back, *adult.value("body", "stations")[:, [0, 1]].T)
        want *= float(adult.curve(adult.value("body", "soft_end"))(back))
        got = probe.across((tip - 1000 * back, 0, -25), LEFT) / 1000
        row(f"width of the mantle {back} m from its tip", got, want, "m", 0.9 * want, 1.1 * want)
    size("width of the head", np.ptp(head[np.abs(head[:, 2] - eye[2]) < 150][:, 1]) / 1000, "body", "head_width")
    # The funnel lies under the middle of the head, so its height is taken beside it.
    beside = np.mean([probe.across((eye[0], y, 0), UP) for y in (-150, 150)]) / np.sqrt(1 - (150 / 525) ** 2)
    size("height of the head", beside / 1000, "body", "head_height")
    # The hole for the eye: wherever a line from outside meets nothing before it is well below the rim.
    lid = probe.near(eye, 330)
    for name, pick, way in (("eye opening, width", 0, (1, 0, 0)), ("eye opening, height", 1, UP)):
        steps = np.arange(-130, 131, 2.0)
        deep = np.array([lid.reach(eye + (0, 200, 0) + x * np.asarray(way, float), -LEFT) for x in steps])
        size(name, 2.0 * np.sum(~(deep < 212)) / 1000, "eye", "opening", pick)
    size("middle of the eye above the body axis", (eye[2] + steps[~(deep < 212)].mean()) / 1000, "eye", "height")
    # The lips are a round fold. Their outer edge is the furrow around it, where the skin lies deepest.
    ring, around = np.arange(76, 150, 2.0), np.linspace(0, 2 * np.pi, 16, endpoint=False)
    crown, start = probe.near(np.array(skeleton.MOUTH, float), 500), skeleton.MOUTH[0] - 360
    deep = [
        [np.append(crown.cuts((start, r * np.cos(a), r * np.sin(a)), (1, 0, 0)), np.nan)[0] for a in around]
        for r in ring
    ]
    size("ring of the lips, across", 2 * ring[np.nanargmax(np.nanmedian(deep, 1))] / 1000, "mouth", "lip_ring")


def fins(probe, part):
    v = probe.v
    left, right = v[part == -2], v[part == -3]
    size("span of the fins", (left[:, 1].max() - right[:, 1].min()) / 1000, "fin", "span")
    size("length of a fin", (left[:, 1].max() - 500) / 1000, "fin", "length")
    sweep = np.deg2rad(adult.value("fin", "sweep"))
    way = np.array([np.cos(sweep), np.sin(sweep), 0.0])
    blade = left[(left[:, 1] > 800) & (left[:, 1] < 1350)]
    aside = blade @ np.array([-np.sin(sweep), np.cos(sweep), 0.0])
    wide = max(np.ptp((blade @ way)[np.abs(aside - a) < 25]) for a in np.arange(aside.min() + 60, aside.max() - 60, 20))
    size("width of a fin", wide / 1000, "fin", "chord")
    root = [[probe.across((720, side * y, 100), (1, 0, 0)) for y in range(528, 600, 8)] for side in (1, -1)]
    size("root of a fin, with its blend into the body", np.min(root, 1).mean() / 1000, "fin", "root_length")
    for share, place in ((0.3, (690, 842)), (0.7, (600, 1298))):
        near = left[np.linalg.norm(left[:, :2] - place, axis=1) < 45]
        want = np.interp(share, np.linspace(0, 1, 11), adult.value("fin", "thickness"))
        got = np.ptp(near[:, 2]) / 1000
        row(f"thickness of a fin at {share} of its length", got, want, "m", 0.75 * want, 1.25 * want)


def bundle(probe, part, far):
    for name, arm in skeleton.arms().items():
        k = skeleton.ARMS.index(name)
        own = probe.v[(part == k) & (far > arm.length - 1)]
        missing = np.linalg.norm(own - arm.point[-1], axis=1).min()
        if name.startswith("left"):
            size(f"length of arm {arm.pair}", (arm.length - missing) / 1000, "arms", "lengths", arm.pair - 1)
    wide, ratio = adult.curve(adult.value("arms", "width")), adult.curve(adult.value("arms", "height_over_width"))
    for share in (0.2, 0.4, 0.6, 0.8):
        got = []
        for arm in skeleton.arms().values():
            s = share * arm.length
            p, out, side = arm.at(s), arm.at(s, "out"), arm.at(s, "side")
            low, skin = p + 0.5 * arms.BROAD[0] * arm.at(s, "tall") * out, probe.near(p, 420)
            got.append((skin.across(low, side), skin.across(p, out)))
        got = np.nanmedian(got, 0) / 1000
        # In the narrow part of the tube the arms press each other flat.
        low = 0.7 if share < 0.5 else 0.9
        row(f"width of an arm at {share}", got[0], float(wide(share)), "m", low * wide(share), 1.12 * wide(share))
        tall = float(wide(share) * ratio(share))
        row(f"height of an arm at {share}", got[1], tall, "m", 0.9 * tall, 1.12 * tall)


def gathered(probe, part, far, inside):
    """The web: how deep it is, how thick, how it is pleated and how much of it there is."""
    v, area, lines = probe.v, 0, []
    for index, (letter, sector) in enumerate(zip(skeleton.SECTORS, web.sectors())):
        s = float(sector.rim(0.5))
        (line, at), _ = sector.lines(np.array([s]))
        edge = line[0, np.abs(at[0] - 0.5).argmin()]
        gap = np.linalg.norm(v - edge, axis=1).min()
        if index in (0, 1, 2, 3, 7):
            size(f"web {letter}, mouth to edge", (s - max(gap - 8, 0)) / 1000, "web", "depth", "ABCDE".index(letter))
        # The skin outside, from the mouth to the rim and from one arm to the next.
        t, s = np.linspace(0, 1, 141), np.arange(0, max(sector.ends), 40.0)
        (line, at), _ = sector.lines(s)
        lines.append(line)
        grid = np.array([[np.interp(t, a, c) for c in x.T] for x, a in zip(line, at)]).transpose(0, 2, 1)
        cross = np.cross(grid[1:, 1:] - grid[:-1, :-1], grid[1:, :-1] - grid[:-1, 1:])
        there = 0.5 * (s[1:] + s[:-1])[:, None] < sector.rim(0.5 * (t[1:] + t[:-1]))
        area += 0.5 * (np.linalg.norm(cross, axis=2) * there).sum() / 1e6
    row("area of the web on one side", area, 28.0, "m2", 20, 80)
    for at in (1200, 2000):
        ring = np.vstack([line[at // 40] for line in lines]) - skeleton.axis(at)
        out = np.tile(np.linalg.norm(ring[:, 1:], axis=1), 2)
        peaks, _ = find_peaks(out, prominence=15)
        own = peaks[(peaks > len(ring) // 2) & (peaks <= len(ring) // 2 + len(ring))]
        deep = [0.5 * (out[a] + out[b]) - out[a:b].min() for a, b in zip(own[:-1], own[1:])]
        row(f"ridges round the bundle, {at / 1000} m from the mouth", len(own), 21, "", 20, 26)
        row(f"depth of the valleys there, {min(deep):.0f} to {max(deep):.0f} mm", np.mean(deep), 65, "mm", 50, 80)
    # Straight in from the outer skin wherever it lies clear of the arms.
    thin, normal = adult.value("web", "thickness").T, surface.normals(v, probe.f)
    outside, everyone = (part >= 0) & ~inside, list(skeleton.arms().values())
    for share in (0.25, 0.35, 0.5, 0.75, 0.95):
        got = []
        for k, sector in enumerate(web.sectors()):
            own = np.flatnonzero(outside & (part == k) & (np.abs(far - share * sector.depth) < 60))
            for arm in (everyone[k], everyone[(k + 1) % 8]):
                away = np.linalg.norm(v[own][:, None] - arm.point, axis=2).min(1)
                own = own[away > 0.62 * arm.at(share * sector.depth, "tall")]
            for i in own[:: max(len(own) // 8, 1)]:
                got += probe.near(v[i], 250).cuts(v[i] - normal[i], -normal[i])[:1].tolist()
        want = np.interp(share, *thin)
        row(f"thickness of the web at {share}", (np.median(got) + 1) / 1000, want, "m", 0.75 * want, 1.4 * want)


def small_parts(form):
    v, number, section = form["suckers_v"], form["suckers_number"], form["suckers_row"]
    row("suckers on an arm", len(np.unique(number[form["suckers_part"] == 0])), adult.value("suckers", "count"), "")
    for n in (1, 15, 30, 60):
        got = []
        for k in range(8):
            own = np.flatnonzero((number == n) & (form["suckers_part"] == k))[:-1]
            # The widest ring of the mesh but the foot, which is hidden in the skin.
            rings = [v[own[section[own] == i]] for i in range(section.max())]
            got.append(max(np.linalg.norm(r - np.roll(r, len(r) // 2, 0), axis=1).mean() for r in rings))
        want = adult.value("suckers", "row")[n - 1, 2]
        row(f"sucker {n}, across", np.mean(got), want, "mm", 0.93 * want, 1.07 * want)
    count, _ = surface.pieces(form["cirri_f"], len(form["cirri_v"]))
    row("cirri in all", count, 16 * len(adult.value("cirri", "length")), "")
    row("cirri that touch each other, a sucker or the skin", int(form["cirri_touching"]), 0, "", 0, 0)
    beak = form["beak_v"]
    low = beak[: int(form["beak_first"])]
    row("width of the lower jaw", np.ptp(low[:, 1]), adult.SPEC["jaws"]["width"]["value"], "mm")


def closed(v, f):
    edge = np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]])
    count = Counter(np.unique(np.sort(edge, 1), axis=0, return_counts=True)[1].tolist())
    alone = sum(n for k, n in count.items() if k != 2)
    row("edges of the skin that are not shared by two triangles", alone, 0, "", 0, 0)
    row("triangles of the skin that lie the wrong way round", len(edge) - len(np.unique(edge, axis=0)), 0, "", 0, 0)


def clearance(probe):
    """The least free space between the sides of two neighboring arms, from where the flesh between them ends."""
    least, everyone = np.inf, list(skeleton.arms().values())
    for k, arm in enumerate(everyone):
        other = everyone[(k + 1) % 8]
        for s in np.arange(1300, min(arm.length, other.length), 150.0):
            start = arm.at(s) - 0.1 * arm.at(s, "tall") * arm.at(s, "out")
            way = other.at(s) - 0.1 * other.at(s, "tall") * other.at(s, "out") - start
            cuts = probe.cuts(start, way)
            cuts = cuts[cuts < np.linalg.norm(way)]
            if len(cuts) == 2:  # With more of them a fold of the web lies between the two.
                least = min(least, cuts[1] - cuts[0])
    row("least space between two arms", least, 28, "mm", 20, np.inf)


def within(probe, p):
    """Whether a point lies in the flesh: a line from there in any direction leaves the skin an odd number of times."""
    return len(probe.cuts(p, (0.31, 0.44, 0.84))) % 2 == 1


def joints(probe):
    """How many joints lie outside the flesh they should move."""
    outside = [name for name, bone in rigging.bones().items() if not within(probe, 1000 * np.array(bone.at) + 0.2)]
    row("joints outside the flesh", len(outside), 0, "", 0, 0)
    if outside:
        print("outside:", ", ".join(outside))


def shell(probe):
    """How deep the saddle that carries the fins lies under the skin at least."""
    depth = []
    for p in np.vstack(skeleton.shell()):
        depth.append(np.linalg.norm(probe.v - p, axis=1).min() * (1 if within(probe, p) else -1))
    row("inner shell below the skin, at least", min(depth), 50, "mm", 25, np.inf)


def main(out):
    form = np.load(Path(out) / "form.npz")
    v, f, part, far = (form[f"hide_{n}"] for n in ("v", "f", "part", "far"))
    probe = Probe(v, f)
    longest = skeleton.arms()["left_1"]
    missing = np.linalg.norm(v[(part == 0) & (far > longest.length - 1)] - longest.point[-1], axis=1).min()
    got = (v[:, 0].max() - skeleton.MOUTH[0] - missing + longest.length) / 1000
    row("total length, arms stretched out", got, adult.value("size", "total_length"))
    (
        body(probe),
        fins(probe, part),
        bundle(probe, part, far),
        gathered(probe, part, far, form["hide_inside"]),
        small_parts(form),
    )
    front = beyond(v, f, 0, skeleton.MOUTH[0])
    own = f[v[f][:, :, 0].min(1) > 230]
    blades = sum(beyond(v * (1, side, 1), own[:, ::side], 1, 520.0) for side in (1, -1))
    whole = volume(v, f) + sum(pieces_volume(form[f"{n}_v"], form[f"{n}_f"]) for n in ("suckers", "cirri"))
    row("volume of mantle and head", front - blades, 1.28, "m3", 1.1, 1.45)
    row("volume of the fins", blades, 0.15, "m3", 0.1, 0.2)
    row("volume of arms, web, suckers and cirri", whole - front, 2.66, "m3", 2.1, 3.1)
    size("volume of the whole animal", whole, "volume", unit="m3")
    size("weight", whole * rigging.WATER / 1000, "weight", unit="t")
    closed(v, f), clearance(probe), joints(probe), shell(probe)
    count = {n: len(form[f"{n}_f"]) for n in ("hide", "suckers", "cirri", "beak", "eyes")}
    row("triangles of the skin", count["hide"], 200_000, "", 0, 220_000)
    row("triangles in all", sum(count.values()), 500_000, "", 0, 520_000)
    wide = max(len(r[0]) for r in ROWS)
    print(f"{'':{wide}}  {'measured':>9} {'wanted':>9} {'difference':>11}")
    for name, got, want, unit, note in ROWS:
        style = ",.0f" if unit in ("", "places", "mm") else ".3f"
        print(f"{name:{wide}}  {got:>9{style}} {want:>9{style}} {got - want:>+11{style}} {unit:6} {note}")
    print("triangles:", ", ".join(f"{n} {c:,}" for n, c in count.items()))


if __name__ == "__main__":
    main(sys.argv[1])
