"""form.py OUT_FOLDER: a rough Allosaurus out of the kit and the evidence alone, to see how the pieces fit and what they cost.

Trunk and tail from the stations, neck and head from their sections, legs and arms from the slices, toes on the pads of
the sole, fingers, 14 claws with the skin round them, the mesh, and the skin without what the claws hide. No muscles, no
mouth and no eyes: a test of the kit and not a sculpture. Saves OUT/form.npz, in mm.
"""
import os, resource, sys, time
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
S = Path("/tmp/claude-0/s/175075497205/scratchpad")
sys.path[:0] = [os.environ.get("KIT", str(S / "kit/biped/tools"))]
from sculptkit import horns, limbs, measure, mesh, parts, surface
from sculptkit.claws import Claw
from sculptkit.field import Field, rotation
from sculptkit.frames import Frame
from sculptkit.joints import unit
import pack

OUT, t0 = Path(sys.argv[1]), time.time()
OUT.mkdir(parents=True, exist_ok=True)
say = lambda *line: print(f"{time.time() - t0:5.0f} s, {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024:5.0f} MB: ", *line, flush=True)
HEAD, AT = pack.HEAD, {name: 1000 * place for name, place in pack.AT.items()}
mm = lambda x: 1000 * np.array(x, float)

# 1. BODY: trunk and tail in one piece, the neck as a sweep, because its slices stand square to it, and the head.
f = Field(1.0)
f.loft(sorted((*(1000 * s[k] for k in ("x", "half_width", "bottom", "top", "widest_at_z")), 2.25) for s in pack.STATIONS), blend=0)
rows = pack.NECK[::-1]  # From the trunk to the head.
path = [mm(s["centre"]) for s in rows]
size = [(1000 * s["half_width"], 1000 * s["above"], 1000 * s["below"], 2.2) for s in rows]
thin = lambda s, k: (*(k * x for x in s[:3]), s[3])
path = [path[0] - 1.2 * (path[1] - path[0]), *path, path[-1] + (60, 0, 4)]  # Both ends lie hidden in what comes next.
f.sweep(path, [thin(size[0], 0.8), *size, thin(size[-1], 0.6)], blend=70)
place, down = pack.PLACE, np.deg2rad(pack.PLACE["snout_down_deg"])
ball, here = np.array(place["neck_joint_in_head_frame"], float), mm(place["same_point_in_the_body_frame_m"])
stations = []
for x in map(int, set(HEAD["sections_skin_lower_jaw"]) & set(HEAD["sections_skin_upper"])):
    p = np.array(HEAD["sections_skin_upper"][str(x)] + HEAD["sections_skin_lower_jaw"][str(x)], float)
    low, high, wide = p[:, 1].min(), p[:, 1].max(), p[p[:, 0].argmax()]
    at = lambda z: here[2] + (z - ball[2]) * np.cos(down) - (x - ball[0]) * np.sin(down)
    ahead = here[0] + (x - ball[0]) * np.cos(down) + ((low + high) / 2 - ball[2]) * np.sin(down)
    stations.append((ahead, wide[0], at(low), at(high), at(wide[1]), 2.6))
f.loft(sorted(stations), blend=50)


# 2. LEGS AND ARMS from their slices.
def rows_of(slices, first, last):
    out = [(s["at"], 0.0, 500 * (s["outer"] - s["inner"]), 500 * (s["inner"] + s["outer"]), 1000 * s["rear"], 1000 * s["front"]) for s in slices]
    a, b = np.array(out[0]), np.array(out[-1])
    a[[0, 3, 4, 5]] = first, *(0.55 * a[3:])
    b[[0, 3, 4, 5]] = last, *(0.55 * b[3:])
    return [a, *out, b]


for name, first, last, blend in (("thigh", -0.2, 1.12, 60), ("shank", -0.1, 1.08, 40), ("metatarsus", -0.15, 1.06, 30), ("upper_arm", -0.2, 1.12, 40), ("forearm", -0.12, 1.1, 20)):
    bone = pack.LIMBS[name]
    limbs.limb(f, mm(bone["from_joint"]), mm(bone["to_joint"]), rows_of(bone["slices"], first, last), blend=blend)

# 3. FEET. The bones of each toe with their flesh, and under them the pads of the sole.
TOES = {k: [(mm(r["centre"]), 1000 * r["half_width"], 1000 * r["above"]) for r in v] for k, v in pack.TOES.items()}
for name, bones in TOES.items():
    c, half, over = map(np.array, zip(*bones[:-1]))  # The last row is the tip of the claw.
    way = unit((c[-1] - c[0]) * (1, 1, 0))
    f.tube(c, over, blend=14, flat=half, flat_axis=(-way[1], way[0], 0))
# Each pad has its place, size and direction in the table. The one behind, IV_1, lies under the base of toe IV.
level = lambda name: unit((TOES[name][-2][0] - TOES[name][0][0])[:2])
SOLE = []  # The same once more, with half the length and width and in radians. For the prints.
for name, pad in pack.PADS.items():
    middle, long, wide, yaw = mm([pad["x m"], pad["y m"]]), pad["length mm"], pad["width mm"], pad["direction deg (+ outward)"]
    SOLE.append((*middle, long / 2, wide / 2, np.deg2rad(yaw)))
    high = 40 if name == "IV_1" else 25  # Its middle lies 0.55 of that over the ground, so 0.84 of its width touches.
    f.ellipsoid((*middle, 0.55 * high), (long / 1.68, wide / 1.68, high), blend=18 if name == "IV_1" else 9, yaw=yaw)


def creases(f, half, depth):
    """Between two pads a crease runs across the sole, under the middle of a bone. It has to come after the floor, which
    would fill it: the pads reach farther down than the ground."""
    for name, bones in {"II": (1,), "III": (1, 2), "IV": (1, 2)}.items():
        across = np.array((-level(name)[1], level(name)[0], 0))
        for i in bones:
            middle = (TOES[name][i][0] + TOES[name][i + 1][0]) / 2 * (1, 1, 0) + (0, 0, 16)
            turn = np.radians(np.linspace(-100, 100, 21))  # From one side of the toe under the sole to the other.
            near = TOES[name][i][1] + 14  # From farther out the search would end on the next toe.
            line = np.vstack([f.trace([middle], across * np.sin(a) - np.array((0, 0, np.cos(a))), reach=near) for a in turn])
            f.crease(line, half, depth * np.interp(np.abs(np.degrees(turn)), [0, 60, 100], [1, 0.8, 0]))


# 4. HANDS: the palm between wrist and fingers, 115 mm from finger I to III and 55 mm thick, and the fingers.
FINGERS = {k: [(mm(r["centre"]), 1000 * r["half_width"], 1000 * r["half_height"]) for r in v] for k, v in pack.FINGERS.items()}
wrist, roots = AT["wrist"], {k: v[0][0] for k, v in FINGERS.items()}
middle = (roots["I"] + roots["II"]) / 2
f.tube([wrist, (wrist + middle) / 2, middle - 0.1 * (middle - wrist)], [31, 28, 27], blend=20, flat=[44, 56, 52], flat_axis=unit(roots["I"] - roots["II"]))
SET = []  # Each claw in the frame of its finger or toe: x along the last bone, z on its back.
for i, (name, bones) in enumerate(FINGERS.items()):
    c, half, high = map(np.array, zip(*bones))
    line = unit(c[-2] - c[-3]) if len(c) > 2 else None
    chord = unit(c[-1] - c[-2])
    back = unit(line * (line @ chord) - chord)
    own = Frame(c[-2], [line, np.cross(back, line), back])
    f.tube([wrist + 0.55 * (c[0] - wrist), *c[:-1]], [high[0], *high[:-1]], blend=10, flat=[half[0], *half[:-1]], flat_axis=own.rows[1])
    # The claw: from its depth and width in the middle to those of its root, and ahead until its tip lies where the evidence has it.
    q, blunt = pack.FINGER_CLAWS[name], 0.03
    deep = q["depth_middle_with_horn"] / (blunt + (1 - blunt) * 0.5**0.86)
    wide = q["width_middle"] / (1.25 * blunt + (1 - 1.25 * blunt) * 0.5**0.72)
    way, far = own.rows @ chord, np.linalg.norm(mm(q["tip_with_horn_xyz_m"]) - c[-2])
    for ahead in np.linspace(0, 0.3, 100) * q["living_outer_curve"]:
        claw = Claw(ahead * way, (ahead + 50) * way, (1, 0, 0), q["living_outer_curve"], 154, deep, wide, blunt)
        if np.linalg.norm(claw.middle(1.0)) >= far:
            break
    knuckle = 2 * half[-2] + 8
    s = knuckle / 48
    h, knob = own.on(f), claw.middle(0.0) - 0.45 * deep * claw.up - 0.10 * deep * claw.along
    h.tube([(-55 * s, 0, 0), (0, 0, 0), claw.middle(0.0)], [high[-2] - 2, deep / 2 + 3 * s, deep / 2 - 2 * s], blend=12 * s, flat=[half[-2], knuckle / 2, wide / 2 + 3], flat_axis=(0, 1, 0))
    h.ellipsoid(knob, (0.42 * deep, 0.40 * knuckle, 0.26 * deep), blend=12 * s)  # Where the tendon that bends the claw ends.
    skin = {"edge": 0.10 * q["living_outer_curve"], "tilt": 0.10 * deep, "flare": [[-0.45 * deep, 5 * s], [-0.25 * deep, 6 * s], [-0.1 * deep, 4 * s], [0, 1.0 * s]]}
    SET.append((f"finger {name}", claw, own, skin, s, 0.2 * wide, 0.5 * deep))
for i, (name, bones) in enumerate(TOES.items()):
    c, tip = bones[-2][0], bones[-1][0]
    line = unit((tip - c) * (1, 1, 0)) if name != "I" else unit(c - bones[-3][0])
    chord = unit(tip - c)
    back = unit((0, 0, 1) - line * line[2]) if name != "I" else unit(line * (line @ chord) - chord) if line @ chord < 0.999 else unit(np.cross(line, (0, 1, 0)))
    own = Frame(c, [line, np.cross(back, line), back])
    s, way = np.linalg.norm(tip - c) / 107, own.rows @ chord
    far = pack.TOE_CLAWS[name]["with horn, joint to tip mm"]
    for down in np.arange(0, 40):  # Turn it down until its tip touches the ground.
        lower = way @ rotation(pitch=-down)
        for long in np.arange(0.8 * far, 1.3 * far, 0.5):  # And as long as brings the tip to where the evidence has it.
            claw = Claw(10 * s * way, 10 * s * way + 60 * s * lower, (0, 0, 1), long, 62, 38 * s, 42 * s, blunt=0.10, keel=0.12)
            if np.linalg.norm(claw.middle(1.0)) >= far:
                break
        if name == "I" or own(claw.mesh(30, 24)[0])[:, 2].min() < 1.5:
            break
    say(f"toe {name}: turned down by {down} degrees")
    skin = {"edge": 18 * s, "tilt": 5 * s, "flare": [[-40 * s, 1.6 * s], [-20 * s, 4 * s], [-8 * s, 3.2 * s], [0, 0.4 * s]]}
    SET.append((f"toe {name}", claw, own, skin, 0.85 * s, 8 * s, 24 * s))
RIMS = []
for i, (name, claw, own, skin, s, inside, reach) in enumerate(SET):
    c = {"saddle": 0, "highest": -90, "uneven": 1.2 * s, "length": 20 * s, "height": 5 * s if "finger" in name else 2.6 * s, "blend": 5 * s, "flare_blend": 10 * s, "seed": 4 + i,
         "wrinkles": [[16 * s, 2.6 * s, 1.2 * s], [28 * s, 3.2 * s, 1.4 * s]]} | skin
    cone = claw.cone()
    horns.collar(own.on(f), cone, c, (1, -1))
    horns.wrinkles(own.on(f), cone, c, (1, -1), inside=inside, reach=reach)
    turn = np.linspace(0, 2 * np.pi, 96)
    RIMS.append(own(cone(horns.line(c, turn), turn)))
    v, _, _ = claw.mesh(30, 24)
    say(f"{name}: horn {claw.radius * claw.arc:.0f} mm along the back, {claw.height:.0f} x {claw.width:.0f} at the root, its tip at {own(claw.middle(1.0)).round().tolist()}, lowest {own(v)[:, 2].min():.0f}")

# 4b. WHAT SHOWS THROUGH THE SKIN (only with MUSCLES=1): each swelling and each furrow is one crease of the field. A
# negative depth raises. All lines are looked up first, so that none lies on another. Where one begins inside a
# neighboring part, for example at the breast under the upper arm, the points that lie too deep are left out.
if os.environ.get("MUSCLES"):
    lines = []
    for row in pack.R["muscle_forms"]["rows"]:
        line, half, rise = (np.array(row[k], float) for k in ("line", "half", "rise"))
        on = f(line) > -45
        lines.append((f.trace(line[on], row["out"], reach=50), 0.7 * half[on], -rise[on]))
    for line, half, deep in lines:
        f.crease(line, half, deep)
    say(f"{len(lines)} swellings and furrows")

# 5. MESH. Grids of 20 mm for the trunk and of 10 mm for the rest. All faces lie whole multiples of 80 mm from LOW.
f.floor(0, 6)
creases(f, 6.0, 16.0)  # 6 to 7.5 mm deep in the end, because the groove is narrow.
say(f"a field of {len(f.rows)} shapes")
LOW, HIGH = (-5044, -480, -4), (2956, 480, 2396)
TAIL, CHEST, FEET = LOW[0] + 80 * 27, LOW[0] + 80 * 75, LOW[2] + 80 * 6
boxes = [((TAIL, LOW[1], FEET), (CHEST, *HIGH[1:]), 20), ((TAIL, *LOW[1:]), (CHEST, HIGH[1], FEET - 10), 10),
         ((CHEST + 10, LOW[1], FEET), HIGH, 10), ((*LOW[:2], FEET), (TAIL - 10, *HIGH[1:]), 10)]
near = cKDTree(np.vstack([edge * (1, side, 1) for edge in RIMS for side in (1, -1)]))
small = cKDTree(np.vstack([c[:, None] * (1, side, 1) for side in (1, -1) for c in ()] or [mm(r["centre"]) * (1, side, 1) for side in (1, -1) for group in (pack.TOES, pack.FINGERS) for v in group.values() for r in v]))


def size(p):
    out = np.where((p[:, 0] > 1500) | (p[:, 0] < -2900) | (p[:, 2] < 470), 11.0, 18.0)
    out = np.where((p[:, 0] > 1000) & (p[:, 2] < 1300), 9.0, out)  # Arms.
    out = np.where(np.isfinite(small.query(p, distance_upper_bound=75)[0]), 6.0, out)
    return np.where(np.isfinite(near.query(p, distance_upper_bound=22)[0]), 3.5, out)


def error(p):
    out = np.where((p[:, 0] > 1500) | (p[:, 2] < 470), 0.4, 0.7)
    return np.where(np.isfinite(near.query(p, distance_upper_bound=22)[0]), 0.15, out)


v, t = mesh.carve(f, boxes, size, error, 1.5, say=say)
corner, middle = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]), v[t].mean(1)
outward = f.gradient(middle)
wrong = (corner * (outward[0] if isinstance(outward, tuple) else outward)).sum(1) < 0
area = 0.5e-6 * np.linalg.norm(corner, axis=1).sum()
say(f"open edges {len(mesh._open(t))}, volume {measure.volume(v, t):.3f} m3, skin {area:.1f} m2, from {np.round(v.min(0)).tolist()} to {np.round(v.max(0)).tolist()}, off the form by at most {np.abs(f(v)).max():.2f} mm")

# 6. HORN, and the skin that it hides.
claws, pieces = [], []
for name, claw, own, *_ in SET:
    a, b, _ = claw.mesh(*((48, 32) if "finger" in name else (30, 24)))
    a = own(a)
    claws.append((a, b))
    pieces.append((mesh.Solid(a, b), a.min(0) - 10, a.max(0) + 10, False, False))
seen = horns.visible(v, t, horns.depth(v, pieces), 0.5, 6.0)
for i in np.unique(middle[wrong].round(-2), axis=0, return_index=True)[1]:
    spot = (np.abs(middle - middle[wrong][i]).max(1) < 80) & wrong
    say(f"   {int(spot.sum())} triangles face wrongly near {middle[wrong][i].round().tolist()}, {int(seen[t[spot]].all(1).sum())} of them in sight")
v2, t2 = surface.keep(v, t, seen)
horn = parts.joined(*(parts.mirrored(*one) for one in claws))
say(f"skin {len(t):,}, seen {len(t2):,}; claws {len(horn[1]):,} triangles")
np.savez(OUT / "form.npz", whole_v=v, whole_f=t, hide_v=v2, hide_f=t2, claws_v=horn[0], claws_f=horn[1], names=[s[0] for s in SET], pads=SOLE)
say("saved")
