"""ranges.py [WORDS...]: builds both ends of each range of adult.json on a coarse grid. Each test changes SPEC in place,
builds the region where that shows, and says: pieces, holes, by how far the skin moves and where, or why it stopped."""
import copy
import sys
import time
import traceback

import quick
import numpy as np
from scipy.spatial import cKDTree

import animal, arms, body, face, feet, folds, head, legs, mouth, muscles, talons, teeth  # noqa: E401
from adult import SPEC
from sculptkit import mesh, surface

FIRST = copy.deepcopy(dict(SPEC))
MODULES = animal, arms, body, face, feet, folds, head, legs, mouth, muscles, talons, teeth


def fresh():
    for k in FIRST: SPEC[k] = copy.deepcopy(FIRST[k])
    for m in MODULES:
        for one in vars(m).values():
            if hasattr(one, "cache_clear"): one.cache_clear()


def scaled(x, by):
    """Every number in x times by."""
    return [scaled(y, by) for y in x] if isinstance(x, list) else x * by


def each(section, key, by):
    for name, c in SPEC[section].items():
        if isinstance(c, dict) and key in c: c[key] = scaled(c[key], by)


def columns(rows, which, add=0, by=1):
    for row in rows:
        for k in which: row[k] = row[k] * by + add


T = []
def test(name, region, change, voxel=None): T.append((name, region, change, voxel))
def ends(name, region, change, *values, voxel=None):
    for value in values: test(f"{name} = {value}", region, lambda value=value: change(value), voxel)


def hip(z): SPEC["joints"]["hip"][2] += z
ends("joints.hip up (thigh 750, 805)", "leg", hip, -0.02, 0.035)
def skull(z): SPEC["joints"]["skull"][2] += z
ends("joints.skull up", "neck", skull, -0.15, 0.15)
def elbow(deg):
    a = np.array(SPEC["joints"]["shoulder"]); b = np.array(SPEC["joints"]["elbow"]); d = b - a
    now = np.degrees(np.arctan2(-d[0], -d[2])); long = np.hypot(d[0], d[2]); r = np.radians(deg)
    print("   upper arm now", round(now, 1)); SPEC["joints"]["elbow"] = [a[0] - long * np.sin(r), b[1], a[2] - long * np.cos(r)]
ends("joints.elbow degrees behind straight down", "arm", elbow, 39, 80)
def up(mm): columns(SPEC["stations"]["rows"], (1,), mm); columns(SPEC["stations"]["rows"], (2,), -mm)
ends("stations taller by", "trunk", up, -12, 12); 
def wide(mm): columns(SPEC["stations"]["rows"], (3,), mm)
ends("stations wider by", "trunk", wide, -12, 12); ends("stations wider by (tail)", "tail", wide, -12, 12)
def trunk(mm):
    for r in SPEC["stations"]["rows"]:
        if -300 < r[0] < 1500: r[3] *= mm / 624
ends("width of the trunk", "trunk", trunk, 540, 760); ends("width of the trunk, shoulder", "shoulder", trunk, 540, 760)
def skull_long(mm):
    for row in SPEC["head"]["cuts"]:
        if row["x"] > 0: row["x"] *= mm / 677
ends("length of the skull alone", "head", skull_long, 650, 700)
def down(a): SPEC["head"]["place"]["down"] = a
ends("head.place.down", "head", down, 0, 10, 20)
def high(mm):
    for row in SPEC["head"]["cuts"]:
        for p in row["roof"] + row["side"][:1]: p[1] += mm
ends("head, roof higher by", "head", high, -6, 6)
def limb(by):
    for name in ("thigh", "shank"):
        for r in SPEC["limbs"][name]["rows"]: r[3:] = scaled(r[3:], by)
ends("thigh and shank x", "leg", limb, 0.9, 1.15)
def other(by):
    for name in ("metatarsus", "upper_arm", "forearm"):
        for r in SPEC["limbs"][name]["rows"]: r[3:] = scaled(r[3:], by)
ends("other limbs x", "arm", other, 0.9, 1.1); ends("middle foot x", "foot", other, 0.9, 1.1)
def bend(by):
    for r in SPEC["bends"]["rows"]: r[2] = scaled(r[2], by)
ends("bends x", "leg", bend, 0.9, 1.1)
def toe(mm):
    for c in SPEC["toes"].values():
        if isinstance(c, dict) and "half" in c: c["half"] = [x + mm for x in c["half"]]; c["above"] = [x + mm for x in c["above"]]
ends("toes half and above", "foot", toe, -6, 6)
def finger(mm):
    for c in SPEC["fingers"].values():
        if isinstance(c, dict) and "half" in c: c["half"] = [x + mm for x in c["half"]]; c["high"] = [x + mm for x in c["high"]]
ends("fingers half and high", "hand", finger, -4, 4)
def palm(by):
    c = SPEC["hand"]["palm"]
    for k in ("half_thick", "half_broad"): c[k] = scaled(c[k], by)
    for b in c["balls"]: b[1] = scaled(b[1], by)
ends("palm x", "hand", palm, 0.9, 1.1)
def small(by):
    h, f = SPEC["hand"], SPEC["foot"]
    h["tendon"]["high"] *= by; h["knuckle"] *= by; h["folds"]["deep"] *= by; h["folds"]["creases"]["deep"] *= by
    for r in h["hollows"]: r[2] = scaled(r[2], by)
ends("hand: tendons, folds x", "hand", small, 0.5, 2)
def pads(high_mm):
    for r in SPEC["foot"]["pads"]["rows"]: r[5] = high_mm
ends("foot.pads thick, each", "foot", pads, 22, 55)
def web(by): each("webs", "radii", by)
ends("webs.radii x", "leg", web, 0.5, 1.5); ends("webs.radii x, chest", "shoulder", web, 0.5, 1.5)
def lump(which):
    for r in SPEC["injury"]["rows"]:
        r[1][2] *= {"short, low": 120, "long, high": 180}[which] / 145; r[2] *= {"short, low": 12, "long, high": 25}[which] / 18
ends("injury", "leg", lump, "short, low", "long, high")
def fold(by):
    c = SPEC["folds"]
    for group in c["bends"].values():
        for side in ("left", "right"): columns(group[side], (4,), by=by)
    for group in c["rings"].values():
        for side in ("left", "right"): columns(group[side]["rings"], (6,), by=by); columns(group[side]["branches"], (5,), by=by)
    for one in c["lines"].values(): one["deep"] = scaled(one["deep"], by)
ends("folds deep x", "flank", fold, 0.5, 1.5, voxel=5); ends("folds deep x, leg", "leg", fold, 0.5, 1.5)
def horn(ratio):
    for name in ("I", "II", "III"):
        c = SPEC["finger_claws"][name]
        for k in ("length", "height", "reach"): c[k] *= ratio / 1.3
ends("finger_claws x bone", "hand", horn, 1.2, 1.45)
def toe_horn(ratio):
    for name in ("I", "II", "III", "IV"): SPEC["toe_claws"][name]["length"] *= ratio / 1.15
ends("toe_claws x bone", "foot", toe_horn, 1.1, 1.3)
def forms(by): each("head_forms", "height", by); each("head_forms", "rise", by)
ends("head_forms x", "head", forms, 0.5, 1.5)
def furrow(by): each("head_furrows", "depth", by)
ends("head_furrows x", "head", furrow, 0.5, 1.5)
def rims(mm):
    for side in ("left", "right"): columns(SPEC["nose_rims"]["lumps"][side], (2,), mm, 0)
ends("nose_rims.lumps high", "head", rims, 2, 6)
def crest(mm):
    c = SPEC["crests"]; foot = c["foot"]
    for p in c["edge"]: p[1] = foot + (p[1] - foot) * mm / 47
ends("crests height", "head", crest, 35, 60)
def lean(a): SPEC["crests"]["lean"] = a
ends("crests.lean", "head", lean, 5, 25)
def brow(which):
    for r in SPEC["brow"]["rows"]: r["size"] = {"small": [8, 6, 1.5], "large": [14, 11, 4]}[which]
ends("brow", "head", brow, "small", "large")
def ball(mm): SPEC["eye"]["diameter"] = mm
ends("eye.diameter", "head", ball, 46, 66, voxel=3)
def opening(which): SPEC["eye"]["opening"] = {"small": [44, 34], "large": [60, 48]}[which]
ends("eye.opening", "head", opening, "small", "large", voxel=3)
def nose(which): SPEC["nostril"]["length"], SPEC["nostril"]["height"] = {"small": (20, 9), "large": (36, 18)}[which]
ends("nostril", "head", nose, "small", "large", voxel=3)
def ear(mm): SPEC["ear"]["height"] = mm; SPEC["ear"]["width"] = mm * 16 / 22
ends("ear.height", "head", ear, 15, 30, voxel=3)
def muscle(by): each("muscles", "high", by)
for region in ("tail_root", "hip", "shoulder", "neck"): ends(f"muscles.high x, {region}", region, muscle, 0.5, 2)
def cord(by): each("cords", "rise", by)
ends("cords.rise x", "leg", cord, 0.5, 2); ends("cords.rise x, arm", "arm", cord, 0.5, 2)
def cut(by): each("furrows", "depth", by)
ends("furrows.depth x", "hip", cut, 0.5, 2); ends("furrows.depth x, leg", "leg", cut, 0.5, 2)
def bone(by): each("bony", "height", by)
ends("bony.height x", "leg", bone, 0.5, 2); ends("bony.height x, arm", "arm", bone, 0.5, 2)
def edge(mm):
    for c in SPEC["muscle_edges"].values():
        if isinstance(c, dict) and "line" in c:
            for p in c["line"]: p[2] += mm
for region in ("hip", "shoulder", "neck"): ends(f"muscle_edges up, {region}", region, edge, -20, 20)

COARSER = {"head": 5.0, "neck": 9.0, "shoulder": 9.0, "arm": 7.0, "hand": 3.5, "hip": 12.0, "leg": 9.0, "foot": 4.5, "trunk": 14.0, "tail": 14.0, "flank": 6.0, "tail_root": 9.0}


def build(region, voxel):
    made = animal.preview(region, voxel)
    v, f = made["hide"]
    low, high, _ = animal.REGIONS[region]
    corners = np.sort(np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1)
    edge, count = np.unique(corners, axis=0, return_counts=True)
    border = np.unique(edge[count != 2])
    inner = [i for i in border if (v[i] > np.array(low) + 1.5 * voxel).all() and (v[i] < np.array(high) - 1.5 * voxel).all()]
    sizes = np.bincount(surface.pieces(f, len(v))[1])
    return v, f, sorted(sizes[sizes > 3])[::-1], len(inner), made


if __name__ == "__main__":
    words, bases = sys.argv[1:], {}
    for name, region, change, voxel in T:
        if words and not any(w in name for w in words): continue
        voxel = voxel or COARSER[region]
        try:
            if (region, voxel) not in bases:
                fresh(); bases[region, voxel] = build(region, voxel)
            base = bases[region, voxel]
            start = time.time(); fresh(); change()
            v, f, pieces, holes, made = build(region, voxel)
            away = cKDTree(base[0]).query(v)[0]; i = away.argmax()
            note = f"pieces {len(pieces)} (was {len(base[2])}), open edges inside {holes}, moves up to {away[i]:5.1f} mm at {np.round(v[i])}, half of it {np.median(away):4.1f}"
            extra = ""
            for part in ("claws", "crests"):
                if part in made and len(made[part][0]) == len(base[4][part][0]): extra += f", {part} {np.linalg.norm(made[part][0] - base[4][part][0], axis=1).max():.0f}"
            print(f"{name:42} {region:9} {note}{extra}  ({time.time() - start:.0f} s)", flush=True)
        except Exception as error:  # noqa: BLE001
            where = traceback.extract_tb(error.__traceback__)[-3:]
            print(f"{name:42} {region:9} STOPPED: {type(error).__name__}: {error} | " + " < ".join(f"{w.name}:{w.lineno}" for w in where[::-1]), flush=True)
