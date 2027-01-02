"""rigged.py FORM.npz OUT.npz: trial weights of the finished meshes, the display model and the masses (rigger's work is still to come).
Saves NAME_w for every mesh (columns = bones in order), and OUT.xml. Out of the trial walk of the engineer."""
import os, resource, sys, time
os.environ.setdefault("OPENBLAS_NUM_THREADS", "2")
from pathlib import Path
A = Path("/home/user/mesozoic-skins/allosaurus_fragilis/sculpt")
sys.path[:0] = ["/home/user/mesozoic-skins/tools", str(A)]
import numpy as np
from scipy.spatial import cKDTree
import arms, skeleton
from adult import SPEC, joint
from sculptkit import joints, masses, parts, rig
from sculptkit.joints import FORE, FRONT, HIND, TAIL, TRUNK, oval, unit
from sculptkit.surface import step
t0 = time.time()
say = lambda *line: print(f"{time.time() - t0:5.1f} s, {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024:4.0f} MB: ", *line, flush=True)
d = np.load(sys.argv[1]); out = Path(sys.argv[2])
B = skeleton.bodies()
at, column = {n: np.array(b.at) for n, b in B.items()}, {n: i for i, n in enumerate(B)}
MIDDLE = {"3": 1, "2": 1, "4": 2}
ROMAN = {"2": "II", "3": "III", "4": "IV"}
TOE = {k: np.array(SPEC["toes"][v]["joints"], float) / 1000 for k, v in ROMAN.items()}
FINGER = {k: np.array(SPEC["fingers"][v]["joints"], float) / 1000 for k, v in (("1", "I"), ("2", "II"), ("3", "III"))}
BACK, NECK, TAILS = tuple(f"back_{i}" for i in (1, 2, 3)), tuple(f"neck_{i}" for i in range(1, 6)), tuple(f"tail_{i}" for i in range(1, 12))


def weights(v, f, jaw):
    p, right = joints.left(v), v[:, 1] < 0
    x, y, z = p.T
    before = (p - at["neck_1"]) @ unit(at["neck_2"] - at["neck_1"])
    hip, knee, ankle, root = at["left_thigh"], at["left_shin"], at["left_foot"], at["left_toe_3"]
    shoulder, elbow, wrist = at["left_upper_arm"], at["left_forearm"], at["left_hand"]
    owner = np.where((before > 0) & (z > 1.4), FRONT, np.where(x < at["tail_1"][0], TAIL, TRUNK))
    low = hip + 0.55 * (knee - hip)
    hind = (z < 0.97) & (x < 0.8) | (joints.outside(p, [low, knee, ankle], (0.17, 0.14)) < 0) & (y > 0.19) & (z < 1.30)
    fore = (x > 0.95) & (joints.outside(p, [shoulder + 0.65 * (elbow - shoulder), elbow, wrist, wrist + 1.3 * (wrist - elbow)], (0.09, 0.08, 0.16)) < 0) & ((z < 1.18) | (y > 0.2))
    owner = np.where(hind, HIND, np.where(fore, FORE, owner))
    free = np.maximum.reduce([
        1 - step(oval(p, (0.05, 1.48), 0.85, 0.60, 0.42, 9.0), 0.75, 1), 1 - step(oval(p, (1.26, 1.42), 0.26, 0.30, 0.24, 9.0), 0.8, 1),
        (1 - step(np.abs(before), 0.10, 0.18)) * (z > 1.4), 1 - step(np.abs(x - at["tail_1"][0]), 0.10, 0.20)])
    free = np.where(hind | fore, 0, free)
    held = (owner[f] != owner[f][:, :1]).any(1) & (free[f].max(1) == 0)
    table = joints.divided(f, owner, free, right, 3.0)
    w = np.zeros((len(v), len(B)))
    def line(names, before):
        places = np.array([at[n] for n in names])
        gap = np.linalg.norm(np.diff(np.vstack([before, places]), axis=0), axis=1)
        return list(places), [unit(b - a) for a, b in zip([np.array(before), *places[:-1]], places)], 0.7 * np.minimum(gap, [*gap[1:], gap[-1]])
    for part, names in ((TRUNK, ("trunk", *BACK)), (FRONT, (*NECK, "skull")), (TAIL, TAILS)):
        w[:, [column[n] for n in names]] = table[:, part, None] * joints.chain(p, *line(names[1:], at[names[0]]))
    beyond, foot = joints.past(p, hip, knee, ankle, 0.12, 0.12), joints.past(p, knee, ankle, root, 0.06, 0.06)
    ends = {t: TOE[t][-1] for t in MIDDLE}
    near = joints.among(p, [([at[f"left_toe_{t}"], at[f"left_tip_{t}"], ends[t]], (0.050, 0.036)) for t in MIDDLE], 0.008)
    leg = {"thigh": 1 - beyond, "shin": beyond * (1 - foot), "foot": 0}
    for t, mine in zip(MIDDLE, near):
        a, b, c = at[f"left_toe_{t}"], at[f"left_tip_{t}"], ends[t]
        ways = unit(unit(root - ankle) + unit(b - a)), unit(unit(b - a) + unit(c - b))
        shares = joints.chain(p, (a, b), ways, (0.045, 0.035))
        pad = shares[:, 0] * (1 - step(z, 0.02, 0.06))
        shares[:, 0], shares[:, 1] = shares[:, 0] - pad, shares[:, 1] + pad
        first, leg[f"toe_{t}"], leg[f"tip_{t}"] = (beyond * foot * mine * share for share in shares.T)
        leg["foot"] = leg["foot"] + first
    bend, turn = joints.past(p, shoulder, elbow, wrist, 0.05, 0.05), joints.past(p, elbow, wrist, wrist + (wrist - elbow), 0.04, 0.04)
    arm = {"upper_arm": 1 - bend, "forearm": bend * (1 - turn), "hand": 0}
    pieces = {"1": ("finger_1", "claw_1"), "2": ("finger_2", "middle_2", "claw_2"), "3": ("finger_3", "middle_3", "claw_3")}
    near = joints.among(p, [([*[at[f"left_{n}"] for n in names], FINGER[k][-1]], 0.02) for k, names in pieces.items()], 0.006)
    for (k, names), mine in zip(pieces.items(), near):
        places = [at[f"left_{n}"] for n in names]
        line_ = [wrist, *places, FINGER[k][-1]]
        ways = [unit(unit(b - a) + unit(c - b)) for a, b, c in zip(line_[:-2], line_[1:-1], line_[2:])]
        shares = joints.chain(p, places, ways, [0.022, *[0.014] * (len(names) - 1)])
        rest, *own = (bend * turn * mine * share for share in shares.T)
        arm["hand"] = arm["hand"] + rest
        for name, share in zip(names, own):
            arm[name] = share
    for side, more in (("left", 0), ("right", 2)):
        for part, shares in ((HIND, leg), (FORE, arm)):
            for name, share in shares.items():
                w[:, column[f"{side}_{name}"]] += table[:, part + more] * share
    w[:, column["jaw"]] = w[:, column["skull"]] * jaw  # What the jaw takes, the skull and the neck give.
    w[:, column["skull"]] *= 1 - jaw
    return w, int(held.sum())


made = {}
v, f = d["hide_v"] / 1000, d["hide_f"]
jaw = d["hide_jaw"] if "hide_jaw" in d else np.zeros(len(v))
w, torn = weights(v, f, jaw)
LIMBS = [[n for n in B if n.startswith(f"{side}_") and any(k in n for k in kinds)] for side in ("left", "right") for kinds in (("thigh", "shin", "foot", "toe", "tip"), ("arm", "hand", "finger", "middle", "claw"))]
w = joints.few(w, B, LIMBS, 4, 8, 10, least=0.002)
say(f"weights {w.shape}, sums right within {np.abs(w.sum(1) - 1).max():.0e}, {torn} triangles where the owner changes in held skin")
made["hide"] = w
for name in ("mouth", "teeth", "crests", "eyes"):
    if f"{name}_v" in d:
        own = np.zeros((len(d[f"{name}_v"]), len(B)))
        share = d[f"{name}_jaw"] if f"{name}_jaw" in d else 0.0
        own[:, column["jaw"]], own[:, column["skull"]] = share, 1 - np.asarray(share)
        made[name] = own
if "mouth_v" in d:  # The lining shares its border and its far end with the hide: it follows the neck as the skin does.
    p = d["mouth_v"] / 1000
    names = [*NECK, "skull"]
    places = np.array([at[n] for n in names[1:]])
    way = [unit(b - a) for a, b in zip([at["neck_1"], *places[:-1]], places)]
    gap = np.linalg.norm(np.diff(np.vstack([at["neck_1"], places]), axis=0), axis=1)
    chain = joints.chain(p, list(places), way, 0.7 * np.minimum(gap, [*gap[1:], gap[-1]]))
    own = np.zeros((len(p), len(B))); own[:, [column[n] for n in names]] = chain
    share = d["mouth_jaw"]; own[:, column["jaw"]] = own[:, column["skull"]] * share; own[:, column["skull"]] *= 1 - share
    away, near = cKDTree(v).query(p)
    own[away < 1e-5] = w[near[away < 1e-5]]
    made["mouth"] = own
if "claws_v" in d:
    made["claws"] = parts.rigid_weights(d["claws_v"] / 1000, d["claws_f"], v, w)
CELL = 12.0
whole = [(d["hide_v"], d["hide_f"])]
if "mouth_v" in d:  # Hide and mouth together are one closed skin.
    n = len(d["hide_v"]); whole = [(np.vstack([d["hide_v"], d["mouth_v"]]), np.vstack([d["hide_f"], d["mouth_f"] + n]))]
flesh = masses.fill(whole, CELL) / 1000
owner = w[cKDTree(v).query(flesh)[1]].argmax(1)
names = np.array(list(B))[owner]
dense = np.full(len(flesh), 1060.0)
dense[np.isin(names, ("trunk", *BACK)) & (flesh[:, 0] > 0.28)] = 740
dense[np.isin(names, NECK)], dense[np.isin(names, ("skull", "jaw"))] = 930, 990
B = masses.loaded(B, owner, flesh, dense * (CELL / 1000) ** 3)
mass = np.array([b.mass for b in B.values()])
center = np.sum([b.mass * (np.array(b.at) + b.middle) for b in B.values()], 0) / mass.sum()
say(f"flesh {len(flesh) * (CELL / 1000) ** 3:.3f} m3, {mass.sum():.0f} kg, center of mass {center[0]:.3f} m ahead of the hips and {center[2]:.2f} m high")
np.savez(out, names=np.array(list(B)), mass=mass, middle=np.array([b.middle for b in B.values()]), size=np.array([b.size for b in B.values()]), **{f"{n}_w": a.astype(np.float32) for n, a in made.items()})
rig.write_model(out.with_suffix(".xml"), "allo", "Trial bones of Allosaurus.", B)
say("saved")
