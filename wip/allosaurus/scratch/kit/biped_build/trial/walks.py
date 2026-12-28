"""walks.py FORM.npz OUT_FOLDER: bones, skin weights, masses, walk and a pose at rest of the rough Allosaurus of form.py,
out of the evidence. The back bends in three joints, the neck in five and the skull, the tail in eleven, each leg has
seven joints and each toe two bones. The numbers of the walk stand in evidence_walk.py beside this file.
Saves OUT/walk.npz, and the skin at eight moments in OUT/posed.npz, in meters.

To try other numbers without a change: FRAMES, HIP, ASIDE, OUTWARD, STRAY, LAG, LEAD, CLEAR, KNEE (its fold in the air),
HEAD='{"steady": [0.5, 0.9]}' and HEEL="" (the pad behind the toes hangs on the foot) as variables of the environment."""
import copy, json, os, resource, sys, time
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
from pathlib import Path
import mujoco
import numpy as np
from scipy.spatial import cKDTree
S = Path("/tmp/claude-0/s/175075497205/scratchpad")
sys.path[:0] = [os.environ.get("KIT", str(S / "kit/biped/tools"))]
from sculptkit import biped, joints, masses, parts, rig, walk
from sculptkit.joints import FORE, FRONT, HIND, TAIL, TRUNK, oval, unit
from sculptkit.surface import step
import pack
from pack import AT, SPINE

t0 = time.time()
say = lambda *line: print(f"{time.time() - t0:5.1f} s, {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024:4.0f} MB: ", *line, flush=True)
ROMAN, MIDDLE = {"2": "II", "3": "III", "4": "IV"}, {"3": 1, "2": 1, "4": 2}  # Joints III-1, II-1 and IV-2 lie on one line across the foot.
TOE = {k: [np.array(r["centre"], float) for r in pack.TOES[v]] for k, v in ROMAN.items()}
d = np.load(sys.argv[1])
OUT = Path(sys.argv[2])
OUT.mkdir(parents=True, exist_ok=True)
v, f = d["hide_v"] / 1000, d["hide_f"]

# 1. BONES.
LIMITS = {
    # Leg and arm as in starting_values.limits of the evidence, counted from the sculpture. foot_turn is the seventh joint
    # of the leg, which it asks for.
    "thigh": {"swing": (-58, 65), "spread": (-11.2, 23.8), "turn": (-30.3, 26.7)}, "shin": {"knee": (-45.4, 84.6)},
    "foot": {"ankle": (-80.3, 32.7), "tilt": (-7.1, 12.9), "turn": (-20.5, 16.5)}, "toe": {"bend": (-28, 87)}, "tip": {"bend": (-15, 60)},
    "toe_2": {"turn": (-10, 14), "bend": (-28, 87)}, "toe_4": {"turn": (-14, 10), "bend": (-28, 87)},  # These two also close and spread.
    "upper_arm": {"swing": (-21, 57), "spread": (0, 45), "turn": (-20, 20)}, "forearm": {"elbow": (-22, 52)}, "hand": {"wrist": (-20, 40)},
    "back": {"yaw": (-7, 7), "pitch": (-5, 5)}, "skull": {"yaw": (-18.8, 18.8), "pitch": (-10.9, 45), "roll": (-20, 20)},
}
NECK_LIMITS = ((12.5, -5, 6), (25, -8, 30.5), (31, -15.1, 20.9), (31, -22.8, 10.7), (15.6, -9.9, 5.6))  # Yaw to both sides, pitch.
TAIL_LIMITS = ((15, -9, 12),) * 3 + ((20, -12, 16),) + ((14, -10, 10),) * 3 + ((17.5, -12.5, 12.5),) * 2 + ((21, -15, 15), (24.5, -17.5, 17.5))
for part, rows in (("neck", NECK_LIMITS), ("tail", TAIL_LIMITS)):
    LIMITS |= {f"{part}_{i}": {"yaw": (-side, side), "pitch": (low, high)} for i, (side, low, high) in enumerate(rows, 1)}
BACK, NECK, TAILS = tuple(f"back_{i}" for i in (1, 2, 3)), tuple(f"neck_{i}" for i in range(1, 6)), tuple(f"tail_{i}" for i in range(1, 12))
B, parent = {"trunk": rig.Bone(None, (0.0, 0.0, float(AT["hip"][2])))}, "trunk"
rows = [(n, SPINE[{"neck_1": "neck", "skull": "head"}.get(n, n)]) for n in (*BACK, *NECK, "skull")]
for name, place in rows:
    B[name] = rig.Bone(parent, tuple(place), joints.joints(name, LIMITS.get(name) or LIMITS[name.split("_")[0]]))
    parent = name
parent = "trunk"
for name in TAILS:
    B[name] = rig.Bone(parent, tuple(SPINE[name]), joints.joints(name, LIMITS[name]))
    parent = name
for side, way in (("left", 1), ("right", -1)):
    limbs = [("thigh", "trunk", AT["hip"]), ("shin", "thigh", AT["knee"]), ("foot", "shin", AT["ankle"])]
    limbs += [row for t in MIDDLE for row in ((f"toe_{t}", "foot", TOE[t][0]), (f"tip_{t}", f"toe_{t}", TOE[t][MIDDLE[t]]))]
    limbs += [("upper_arm", "back_3", AT["shoulder"]), ("forearm", "upper_arm", AT["elbow"]), ("hand", "forearm", AT["wrist"])]
    for name, on, place in limbs:
        kind = name if name in LIMITS else name.split("_")[0]
        B[f"{side}_{name}"] = rig.Bone(on if on in B else f"{side}_{on}", tuple(place * (1, way, 1)), joints.joints(f"{side}_{name}", LIMITS[kind], mirrored=way < 0))
B = rig.ordered(B)
at, column = {n: np.array(b.at) for n, b in B.items()}, {n: i for i, n in enumerate(B)}
say(f"{len(B)} bones, {sum(len(b.joints) for b in B.values())} joints")


# 2. WEIGHTS. First the parts of the body, then the bones of each part.
def weights(v, f):
    p, right = joints.left(v), v[:, 1] < 0
    x, y, z = p.T
    before = (p - at["neck_1"]) @ unit(at["neck_2"] - at["neck_1"])
    hip, knee, ankle, root = at["left_thigh"], at["left_shin"], at["left_foot"], at["left_toe_3"]
    shoulder, elbow, wrist = at["left_upper_arm"], at["left_forearm"], at["left_hand"]
    owner = np.where((before > 0) & (z > 1.4), FRONT, np.where(x < at["tail_1"][0], TAIL, TRUNK))
    # Held by the leg is all below the belly, and over it the outer side of knee and lower thigh.
    low = hip + 0.55 * (knee - hip)
    hind = (z < 0.97) & (x < 0.8) | (joints.outside(p, [low, knee, ankle], (0.17, 0.14)) < 0) & (y > 0.19) & (z < 1.30)
    fore = (x > 0.95) & (joints.outside(p, [shoulder + 0.65 * (elbow - shoulder), elbow, wrist, wrist + 1.3 * (wrist - elbow)], (0.09, 0.08, 0.16)) < 0) & ((z < 1.18) | (y > 0.2))
    owner = np.where(hind, HIND, np.where(fore, FORE, owner))
    free = np.maximum.reduce([  # Eggs over thigh and shoulder, and rings round the foot of neck and tail.
        1 - step(oval(p, (0.05, 1.48), 0.85, 0.60, 0.42, 9.0), 0.75, 1), 1 - step(oval(p, (1.26, 1.42), 0.26, 0.30, 0.24, 9.0), 0.8, 1),
        (1 - step(np.abs(before), 0.10, 0.18)) * (z > 1.4), 1 - step(np.abs(x - at["tail_1"][0]), 0.10, 0.20),
    ])
    free = np.where(hind | fore, 0, free)
    held = (owner[f] != owner[f][:, :1]).any(1) & (free[f].max(1) == 0)
    table = joints.divided(f, owner, free, right, 3.0)
    w = np.zeros((len(v), len(B)))
    def line(names, before):
        """The joints of a chain, the way it goes on at each, and 0.7 times the distance between them."""
        places = np.array([at[n] for n in names])
        gap = np.linalg.norm(np.diff(np.vstack([before, places]), axis=0), axis=1)
        return list(places), [unit(b - a) for a, b in zip([np.array(before), *places[:-1]], places)], 0.7 * np.minimum(gap, [*gap[1:], gap[-1]])
    for part, names in ((TRUNK, ("trunk", *BACK)), (FRONT, (*NECK, "skull")), (TAIL, TAILS)):
        w[:, [column[n] for n in names]] = table[:, part, None] * joints.chain(p, *line(names[1:], at[names[0]]))
    # The leg: knee and ankle, then which toe, then how far along it.
    beyond, foot = joints.past(p, hip, knee, ankle, 0.12, 0.12), joints.past(p, knee, ankle, root, 0.06, 0.06)
    ends = {t: TOE[t][-1] for t in MIDDLE}
    near = joints.among(p, [([at[f"left_toe_{t}"], at[f"left_tip_{t}"], ends[t]], (0.050, 0.036)) for t in MIDDLE], 0.008)
    leg = {"thigh": 1 - beyond, "shin": beyond * (1 - foot), "foot": 0}
    for t, mine in zip(MIDDLE, near):
        a, b, c = at[f"left_toe_{t}"], at[f"left_tip_{t}"], ends[t]
        ways = unit(unit(root - ankle) + unit(b - a)), unit(unit(b - a) + unit(c - b))
        shares = joints.chain(p, (a, b), ways, (0.045, 0.035))
        if os.environ.get("HEEL", "0.02,0.06"):  # The pads go with the toes, also the one behind their roots.
            pad = shares[:, 0] * (1 - step(z, *map(float, os.environ.get("HEEL", "0.02,0.06").split(","))))
            shares[:, 0], shares[:, 1] = shares[:, 0] - pad, shares[:, 1] + pad
        first, leg[f"toe_{t}"], leg[f"tip_{t}"] = (beyond * foot * mine * share for share in shares.T)
        leg["foot"] = leg["foot"] + first
    bend, turn = joints.past(p, shoulder, elbow, wrist, 0.05, 0.05), joints.past(p, elbow, wrist, wrist + (wrist - elbow), 0.04, 0.04)
    arm = {"upper_arm": 1 - bend, "forearm": bend * (1 - turn), "hand": bend * turn}
    for side, more in (("left", 0), ("right", 2)):
        for part, shares in ((HIND, leg), (FORE, arm)):
            for name, share in shares.items():
                w[:, column[f"{side}_{name}"]] += table[:, part + more] * share
    return w, int(held.sum())


w, torn = weights(v, f)
FEW = os.environ.get("FEW", "8,10")  # The website shows four bones at a place. FEW="" leaves them all, to compare.
if FEW:
    LIMBS = [[n for n in B if n.startswith(f"{side}_") and any(k in n for k in kinds)] for side in ("left", "right") for kinds in (("thigh", "shin", "foot", "toe", "tip"), ("arm", "hand"))]
    w = joints.few(w, B, LIMBS, 4, *map(float, FEW.split(",")), least=0.002)
    say(f"at most {(w > 0).sum(1).max()} bones at a place, {[len(x) for x in LIMBS]} in the limbs")
say(f"weights {w.shape}, sums right within {np.abs(w.sum(1) - 1).max():.0e}, {torn} triangles where the owner changes in held skin")
claws = parts.rigid_weights(d["claws_v"] / 1000, d["claws_f"], v, w)

# 3. MASSES. Each cell of flesh goes with the bone that is strongest at the nearest place of the skin.
CELL = 12.0
flesh = masses.fill([(d["whole_v"], d["whole_f"])], CELL) / 1000
owner = w[cKDTree(v).query(flesh)[1]].argmax(1)
names = np.array(list(B))[owner]
dense = np.full(len(flesh), 1060.0)  # kg/m3. Lungs and air sacs make chest and neck lighter.
dense[np.isin(names, ("trunk", *BACK)) & (flesh[:, 0] > 0.28)] = 740
dense[np.isin(names, NECK)], dense[names == "skull"] = 930, 990
B = masses.loaded(B, owner, flesh, dense * (CELL / 1000) ** 3)
mass = np.array([b.mass for b in B.values()])
center = np.sum([b.mass * (np.array(b.at) + b.middle) for b in B.values()], 0) / mass.sum()
say(f"flesh {len(flesh) * (CELL / 1000) ** 3:.3f} m3 in {len(flesh):,} cells, {mass.sum():.0f} kg (evidence {pack.KG}), center of mass {center[0]:.3f} m ahead of the hips (evidence {pack.AHEAD}) and {center[2]:.2f} m high")

# 4. WALK.
rig.write_model(OUT / "allo.xml", "allo", "A rough Allosaurus.", B)
model = rig.load(OUT / "allo.xml")
LEG = biped.Leg(bones=("thigh", "shin", "foot"), joints=("thigh_swing", "thigh_spread", "thigh_turn", "shin_knee", "foot_ankle", "foot_tilt", "foot_turn"), effort=(2, 2, 2, 1, 1.5, 1, 1, 0.6),
                digits=(("toe_3", "tip_3"), ("toe_2", "tip_2"), ("toe_4", "tip_4")))
NAMES = walk.Names(legs={"hind": LEG}, neck=NECK, tail=TAILS, head="skull")
from evidence_walk import WALK, WAY
c = copy.deepcopy(WALK)
c["frames"] = int(os.environ.get("FRAMES", c["frames"]))
c["body"]["hip"] = float(os.environ.get("HIP", c["body"]["hip"]))
for name in ("lag", "lead", "stray", "clear", "outward", "aside"):  # To try other numbers for the swing.
    c["hind"][name] = float(os.environ.get(name.upper(), c["hind"][name]))
if "HEAD" in os.environ:
    c["head"] |= json.loads(os.environ["HEAD"])
if "KNEE" in os.environ:
    c["hind"]["fold"]["shin_knee"] = float(os.environ["KNEE"])
places, table = np.vstack([v, d["claws_v"] / 1000]), np.vstack([w, claws])
own = places[:, 1] > 0
skin = biped.underfoot(places[own], table[own], B, LEG)
walked = biped.Walk(model, B, NAMES, c, skin, 0.03)
# The shoulders turn 0.6 times as far as the hips, and the arms swing a little with the opposite leg.
turn = walked.angles[:, 0] - walked.angles[:, 0].mean()
for name in BACK:
    walked.turns[f"{name}_yaw"] = -0.4 / len(BACK) * turn
for side, half in (("left", 0.5), ("right", 0.0)):
    walked.turns[f"{side}_upper_arm_swing"] = np.deg2rad(4) * np.cos(2 * np.pi * (walked.t - half - 0.1))
    walked.turns[f"{side}_forearm_elbow"] = np.deg2rad(3) * np.cos(2 * np.pi * (walked.t - half - 0.2))
# A leg with seven joints can hold its foot in many ways. It takes the one nearest to these turns.
for side, way in (("left", 1), ("right", -1)):
    for name, x in WAY.items():
        walked.turns[f"{side}_{name}"] = np.full(len(walked.t), np.deg2rad(way * x))
# In the air toes II and IV close toward toe III.
for side, way in (("left", 1), ("right", -1)):
    share = (walked.t - walked.order[f"{side}_hind"]) % 1
    shut = np.sin(np.pi * np.clip((share - c["down"]["hind"]) / (1 - c["down"]["hind"]), 0, 1)) ** 2
    walked.turns[f"{side}_toe_2_turn"], walked.turns[f"{side}_toe_4_turn"] = np.deg2rad(way * 10) * shut, np.deg2rad(way * -11) * shut
poses = walked(say=say)
say(f"{len(poses)} poses")

# 5. WHAT CAME OUT.
data, ids, rest = mujoco.MjData(model), [model.body(n).id for n in B], np.stack([at[n] for n in B])


def posed(points, weights, q):
    data.qpos[:] = q
    mujoco.mj_kinematics(model, data)
    out = np.zeros_like(points)
    for i, body in enumerate(ids):
        use = weights[:, i] > 0
        out[use] += weights[use, i, None] * (data.xpos[body] + (points[use] - rest[i]) @ data.xmat[body].reshape(3, 3).T)
    return out


for side in ("left", "right"):
    down, course = walked.courses[f"{side}_hind"][3], walked.courses[f"{side}_hind"][0]
    foot = (places[:, 2] < 0.35) & (places[:, 0] < 0.6) & ((places[:, 1] > 0) == (side == "left"))
    every = np.stack([posed(places[foot], table[foot], q) for q in poses])
    low = 1000 * every[:, :, 2].min(1)
    touch = (every[1:, :, 2] < 2e-3) & (every[:-1, :, 2] < 2e-3) & (down[1:] & down[:-1])[:, None]
    moved = 1000 * np.linalg.norm(np.diff(every, axis=0)[..., :2], axis=2)
    since = np.concatenate([np.arange(len(run)) if run[0] else -np.ones(len(run)) for run in np.split(down, np.flatnonzero(np.diff(down)) + 1)])
    say(side, "lowest place by the frames since landing:", {int(k): round(float(low[since == k].max()), 1) for k in np.unique(since[down])})
    say(f"{side} foot: lowest place while down {low[down].min():.1f} to {low[down].max():.1f} mm, in the air up to {low[~down].max():.0f}; skin on the ground moves {moved[touch].mean():.2f} mm a frame on average, 99 of 100 places less than {np.percentile(moved[touch], 99):.1f}, most {moved[touch].max():.1f}")
steps = np.degrees(np.abs(np.diff(poses[:, 7:], axis=0)))
order = np.argsort(-steps.max(0))[:4]
qnames = [model.joint(j).name for j in range(1, model.njnt)]
say("largest steps of joints in a frame, degrees:", {qnames[j]: round(float(steps[:, j].max()), 1) for j in order})
bounds = np.degrees(model.jnt_range[1:]); angle = np.degrees(poses[:, 7:])
room = np.minimum(angle - bounds[:, 0], bounds[:, 1] - angle).min(0)
say("least room to a limit, degrees:", {qnames[j]: round(float(room[j]), 1) for j in np.argsort(room)[:4]})
edge = np.unique(np.sort(np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1), axis=0)
long = np.linalg.norm(v[edge[:, 0]] - v[edge[:, 1]], axis=1)
frames, keep = [int(k) for k in np.linspace(0, c["frames"], 8, endpoint=False)], {}
still = walked.still({"feet": {"left_hind": (0.10, 0.02, 4, 4), "right_hind": (-0.14, 0.02, 6, 10)}, "weight": 0.6, "push": 0.06, "lower": 0.04, "pitch": 2, "turns": {"skull_yaw": 14, "neck_3_yaw": 5, "neck_4_yaw": 5, "tail_4_yaw": -4}})
for i, q in (*enumerate(poses[frames]), ("rest", still)):
    bent = posed(v, w, q)
    ratio = np.linalg.norm(bent[edge[:, 0]] - bent[edge[:, 1]], axis=1) / long
    say(f"moment {i}: edges {np.percentile(ratio, 0.1):.2f} to {np.percentile(ratio, 99.9):.2f} times as long, the worst {ratio.max():.2f} near {v[edge[ratio.argmax(), 0]].round(2).tolist()}; lowest place {1000 * bent[:, 2].min():.1f} mm")
    keep |= {f"hide_{i}": bent.astype(np.float32), f"claws_{i}": posed(d["claws_v"] / 1000, claws, q).astype(np.float32)}
np.savez(OUT / "posed.npz", hide_f=f, claws_f=d["claws_f"], **keep)
np.savez(OUT / "walk.npz", qpos=poses, still=still, pads=d["pads"])
say("saved")
