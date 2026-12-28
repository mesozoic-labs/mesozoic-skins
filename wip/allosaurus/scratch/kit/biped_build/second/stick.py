"""stick.py OUT [table changes as JSON]: my own stick model of the next animal, written from the docstrings alone.

1,600 kg, hip joints 1.60 m high and 0.36 m apart, thigh 0.80, shank 0.66, foot 0.34 m between joints, three toes of 0.27,
0.36 and 0.27 m with two bones each, neck of four and tail of ten joints, head 60 kg, tail 240 kg. Stride 2.4 m in 2.0 s,
track 0.25 m, 24 frames a second, three strides."""
import copy, json, os, sys, time
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
from pathlib import Path
import numpy as np
S = Path("/tmp/claude-0/s/175075497205/scratchpad")
sys.path.insert(0, os.environ.get("KIT", str(S / "kit/biped/tools")))
from sculptkit import biped, joints, rig, walk
from scipy.optimize import fsolve

HIP, WIDE, THIGH, SHANK, FOOT = 1.60, 0.36, 0.80, 0.66, 0.34
ROOT = 0.105  # Height of the roots of the toes.
SIX = os.environ.get("SIX", "")  # Six joints for a leg in place of seven.


def down(angle):  # A bone that hangs down and points ahead by so many degrees.
    a = np.deg2rad(angle)
    return np.array([np.sin(a), 0, -np.cos(a)])


def capsule(a, b, ra, rb, n=14, m=20):
    """Places on the skin of a round limb with round ends."""
    a, b = np.array(a, float), np.array(b, float)
    d = (b - a) / np.linalg.norm(b - a)
    s = np.cross(d, (0.3, 1, 0.2)); s /= np.linalg.norm(s); u = np.cross(d, s)
    out = []
    for t in np.linspace(0, 1, n):
        for w in np.linspace(0, 2 * np.pi, m, endpoint=False):
            out.append(a + t * (b - a) + (ra + t * (rb - ra)) * (np.cos(w) * s + np.sin(w) * u))
    for end, r, sign in ((a, ra, -1), (b, rb, 1)):
        for e in np.linspace(0.2, np.pi / 2, 4):
            for w in np.linspace(0, 2 * np.pi, m, endpoint=False):
                out.append(end + r * (np.cos(e) * (np.cos(w) * s + np.sin(w) * u) + sign * np.sin(e) * d))
    return np.array(out)


def made():
    """Bones and the skin of the left foot with its weights."""
    # The leg stands bent: the shank leans back as far as the thigh points ahead less a little.
    lean = 22.0
    def off(x):
        t, s = x
        p = THIGH * down(t) + SHANK * down(-s) + FOOT * down(lean)
        return HIP + p[2] - ROOT, p[0] - 0.19
    t, s = fsolve(off, (35, 35))
    hip = np.array([0, WIDE / 2, HIP]); knee = hip + THIGH * down(t); ankle = knee + SHANK * down(-s); root = ankle + FOOT * down(lean)
    print(f"thigh {t:.1f} ahead, shank {s:.1f} back, foot {lean:.1f} ahead; root of the toes {root.round(3)}")
    TOES = {}
    for name, long, turn, inner in (("toe_2", 0.27, -24, -0.055), ("toe_3", 0.36, 0, 0.0), ("toe_4", 0.27, 24, 0.055)):
        a = np.deg2rad(turn); way = np.array([np.cos(a), np.sin(a), 0])
        r = root + (-0.012 if name != "toe_3" else 0, inner, 0)
        # The middle joints on one line across the foot, the roots at one height.
        x_mid = root[0] + 0.155
        first = (x_mid - r[0]) / np.cos(a)
        mid = r + first * way; mid[2] = 0.045
        tip = r + long * way; tip[2] = 0.018
        TOES[name] = r, mid, tip
    LIMITS = {
        "thigh": {"swing": (-60, 60), "spread": (-15, 25), "turn": (-25, 25)}, "shin": {"knee": (-45, 90)},
        "foot": {"ankle": (-85, 45), "tilt": (-15, 15)} | ({} if SIX else {"turn": (-20, 20)}),
        "toe": {"bend": (-40, 90)}, "tip": {"bend": (-20, 65)},
        "neck": {"yaw": (-25, 25), "pitch": (-20, 25)}, "skull": {"yaw": (-25, 25), "pitch": (-25, 35), "roll": (-20, 20)},
        "tail": {"yaw": (-14, 14), "pitch": (-12, 12)},
    }
    def box(way, thick):  # Which box a rod fills.
        return tuple(np.maximum(np.abs(way), thick))
    B = {"trunk": rig.Bone(None, (0, 0, HIP), mass=870, middle=(0.40, 0, -0.10), size=(1.9, 0.62, 0.95))}
    parent, place, turn = "trunk", np.array([1.25, 0, 1.72]), 48
    for i in range(1, 5):
        step = 0.21 * np.array([np.cos(np.deg2rad(turn)), 0, np.sin(np.deg2rad(turn))])
        B[f"neck_{i}"] = rig.Bone(parent, tuple(place), joints.joints(f"neck_{i}", LIMITS["neck"]), mass=(40, 32, 26, 22)[i - 1], middle=tuple(step / 2), size=box(step, 0.26))
        parent, place, turn = f"neck_{i}", place + step, turn - 14
    B["skull"] = rig.Bone(parent, tuple(place), joints.joints("skull", LIMITS["skull"]), mass=60, middle=(0.27, 0, -0.03), size=(0.8, 0.24, 0.30))
    tailmass = np.array([72, 50, 36, 26, 19, 14, 10, 6.5, 4, 2.5]); tailmass = tailmass / tailmass.sum() * 240
    parent, place = "trunk", np.array([-0.55, 0, 1.60])
    for i in range(1, 11):
        step = np.array([-0.40, 0, 0.0])
        B[f"tail_{i}"] = rig.Bone(parent, tuple(place), joints.joints(f"tail_{i}", LIMITS["tail"]), mass=tailmass[i - 1], middle=tuple(step / 2), size=box(step, 0.42 * (1 - 0.085 * i)))
        parent, place = f"tail_{i}", place + step
    for side, w in (("left", 1), ("right", -1)):
        m = np.array([1, w, 1])
        def bone(name, on, a, b, mass, thick, kind):
            a, b = np.array(a) * m, np.array(b) * m
            B[f"{side}_{name}"] = rig.Bone(on, tuple(a), joints.joints(f"{side}_{name}", LIMITS[kind], w < 0), mass=mass, middle=tuple((b - a) / 2), size=box(b - a, thick))
        bone("thigh", "trunk", hip, knee, 105, 0.30, "thigh"); bone("shin", f"{side}_thigh", knee, ankle, 32, 0.17, "shin"); bone("foot", f"{side}_shin", ankle, root, 11, 0.12, "foot")
        for name, (r, mid, tip) in TOES.items():
            bone(name, f"{side}_foot", r, mid, 2.0, 0.07, "toe"); bone(name.replace("toe", "tip"), f"{side}_{name}", mid, tip, 1.2, 0.05, "tip")
    B = rig.ordered(B)
    total = sum(b.mass for b in B.values())
    middle = sum(b.mass * (np.array(b.at) + b.middle) for b in B.values()) / total
    print(f"{len(B)} bones, {total:.0f} kg, center of mass {middle.round(3)}")
    # The skin of the left foot: pads under the joints, all pressed flat at the ground.
    places, table, names = [], [], list(B)
    def add(p, bone):
        p = p.copy(); p[:, 2] = np.maximum(p[:, 2], 0)
        w = np.zeros((len(p), len(B))); w[:, names.index(f"left_{bone}")] = 1
        places.append(p), table.append(w)
    for name, (r, mid, tip) in TOES.items():
        tipname = name.replace("toe", "tip")
        add(capsule(r - (0, 0, 0.055), mid, 0.052, 0.048), name)     # The pad under the root reaches the ground too.
        add(capsule(mid, tip, 0.048, 0.024), tipname)
        way = (tip - mid) / np.linalg.norm(tip - mid) * (1, 1, 0)
        add(capsule(tip, tip + 0.055 * way - (0, 0, 0.014), 0.018, 0.004), tipname)  # The claw.
    add(capsule(ankle, root, 0.075, 0.065), "foot")
    return B, np.vstack(places), np.vstack(table), TOES


LEG = biped.Leg(
    bones=("thigh", "shin", "foot"),
    joints=("thigh_swing", "thigh_spread", "thigh_turn", "shin_knee", "foot_ankle", "foot_tilt") + (() if SIX else ("foot_turn",)),
    effort=(2, 2, 2, 1, 0.8, 1) + (() if SIX else (1,)) + (0.6,),
    digits=(("toe_3", "tip_3"), ("toe_2", "tip_2"), ("toe_4", "tip_4")),
)
NAMES = walk.Names(legs={"hind": LEG}, neck=tuple(f"neck_{i}" for i in range(1, 5)), tail=tuple(f"tail_{i}" for i in range(1, 11)), head="skull")
#: A first table, from what the text at the top of biped.py says and what I know of big ground birds and elephants.
TABLE = {
    "stride": 2.4, "strides": 3, "frames": 48, "down": {"hind": 0.65}, "order": {"left_hind": 0, "right_hind": 0.5},
    "hind": {
        "aside": 0.125, "lands": -5, "flat": 0.12, "lean": [[0, -8], [0.15, -6], [0.5, 4], [0.8, 20], [1, 38]],
        "roots": [0.55, 1.12, 48], "tips": [0.72, 1.15, 36], "loads": 0.24, "unloads": 0.24,
        "push": [[0, 0.0], [0.15, 0.05], [0.5, 0.10], [0.85, 0.20], [1, 0.26]], "push_inward": 0.0,
        "clear": 0.08, "fold": {"shin_knee": 25, "toe_3_bend": 15, "toe_2_bend": 15, "toe_4_bend": 15}, "lag": 0.25, "stray": 0.03, "lead": 0.05,
    },
    "body": {"hip": 1.58, "bob": 0.02, "pitch": [1.0, 0.1], "yaw": [3, 0.05], "roll": [1.5, 0.8]},
    "head": {"look": 6, "nod": [1.0, 0.2], "neck_nods": 0.6, "steady": [0.5, 0.5], "turns": 0.5},
    "tail": {"swing": [[1.6, 0.3, 0.05 * i] for i in range(1, 11)], "level": 0.6, "lift": [0.1, 0.5], "drift": [0.4, 0.2]},
    "uneven": {"tempo": 0.03, "body": 0.12, "prints": 0.02, "lift": 0.1, "own": {"left_hind": 0.0, "right_hind": 0.6}, "turn": {"hind": 2}},
}


def merged(a, b):
    a = copy.deepcopy(a)
    for k, v in b.items():
        a[k] = merged(a[k], v) if isinstance(v, dict) and k in a and isinstance(a[k], dict) and k not in ("fold",) else v
    return a


if __name__ == "__main__":
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    B, places, table, toes = made()
    rig.write_model(out / "stick.xml", "stick", "A stick model.", B)
    model = rig.load(out / "stick.xml")
    skin = biped.underfoot(places, table, B, LEG)
    c = merged(TABLE, json.loads(sys.argv[2]) if len(sys.argv) > 2 else {})
    t0 = time.time()
    w = biped.Walk(model, B, NAMES, c, skin, 0.03)
    extra = json.loads(os.environ.get("TURNS", "{}"))
    for name, x in extra.items():  # Courses of joints that nothing else moves, mirrored on the right.
        w.turns[f"left_{name}"] = np.full(len(w.t), np.deg2rad(x)); w.turns[f"right_{name}"] = np.full(len(w.t), np.deg2rad(-x))
    poses = w()
    print(f"{len(poses)} poses in {time.time() - t0:.1f} s")
    np.savez(out / "walk.npz", poses=poses, places=places, table=table, t=w.t, goal=w.push(0), way=w.way,
             down_left=w.courses["left_hind"][3], down_right=w.courses["right_hind"][3], stride=c["stride"], along=w.along)
