"""The bodies of the rig and their limits, out of the tables small_rig, joint_limits and starting_values of the evidence."""
import tables as T

R = T.R
START = R["starting_values"]["limits"]
RIG = {r["body"]: r for r in R["small_rig"]["rows"]}
NAMES = {"neck": "neck_1", "head": "skull"}  # My names for bodies that the evidence calls otherwise.
BACK, NECK, TAIL = [f"back_{i}" for i in (1, 2, 3)], [f"neck_{i}" for i in range(1, 6)], [f"tail_{i}" for i in range(1, 12)]


def _plain(x):
    return int(x) if float(x).is_integer() else x


def middle():
    """Name, parent and place in meters of the bodies of the backbone and the jaw."""
    rows, by = [], {NAMES.get(k, k): k for k in RIG}
    for chain in ([*BACK, *NECK, "skull"], TAIL):
        parent = "trunk"
        for name in chain:
            rows.append([name, parent, RIG[by[name]]["pivot"]])
            parent = name
    rows.append(["jaw", "skull", R["joints"]["points"]["jaw"]])
    return rows


#: Name, parent and joint of the bodies of a left limb. "toes III 1" is the first place of toe III in the section toes.
LIMBS = [
    ["thigh", "trunk", "hip"], ["shin", "thigh", "knee"], ["foot", "shin", "ankle"],
    ["toe_2", "foot", "toes II 1"], ["tip_2", "toe_2", "toes II 2"],
    ["toe_3", "foot", "toes III 1"], ["tip_3", "toe_3", "toes III 2"],
    ["toe_4", "foot", "toes IV 1"], ["tip_4", "toe_4", "toes IV 3"],
    ["upper_arm", "back_3", "shoulder"], ["forearm", "upper_arm", "elbow"], ["hand", "forearm", "wrist"],
    ["finger_1", "hand", "fingers I 1"], ["claw_1", "finger_1", "fingers I 2"],
    ["finger_2", "hand", "fingers II 1"], ["middle_2", "finger_2", "fingers II 2"], ["claw_2", "middle_2", "fingers II 3"],
    ["finger_3", "hand", "fingers III 1"], ["middle_3", "finger_3", "fingers III 2"], ["claw_3", "middle_3", "fingers III 4"],
]


def limits():
    """Degrees from the standing pose for each kind of joint of each body, on the left side."""
    out = {name: {"yaw": START["back_each_of_3"]["yaw"], "pitch": START["back_each_of_3"]["pitch"], "roll": START["back_each_of_3"]["roll"]} for name in BACK}
    for i, name in enumerate(NECK, 1):
        old = "neck" if i == 1 else name
        out[name] = {"yaw": START[f"{old}_yaw"], "pitch": START[f"{old}_pitch"]}
    out["skull"] = {"yaw": START["head_yaw"], "pitch": START["head_pitch"], "roll": START["head_roll"]}
    out["jaw"] = {"open": START["jaw"]}
    for i, name in enumerate(TAIL, 1):
        group = "tail_1_to_3" if i < 4 else "tail_4" if i == 4 else "tail_5_to_7" if i < 8 else "tail_8_9" if i < 10 else name
        out[name] = {"yaw": START["tail_yaw"][group], "pitch": START["tail_pitch"][group]}
    side = {"bend": START["toes_base"]}
    out |= {
        "thigh": {"swing": START["hip_pitch"], "spread": START["hip_roll"], "turn": START["hip_yaw"]},
        "shin": {"knee": START["knee"]},
        "foot": {"ankle": START["ankle"], "tilt": START["ankle_roll"], "turn": START["ankle_yaw"]},
        # Toe II stands inside toe III and closes outward, toe IV the other way round.
        "toe_2": {"turn": [-START["toes_spread"][1], -START["toes_spread"][0]]} | side, "toe_3": side,
        "toe_4": {"turn": START["toes_spread"]} | side,
        "tip_2": {"bend": START["toes_middle"]}, "tip_3": {"bend": START["toes_middle"]}, "tip_4": {"bend": START["toes_middle"]},
        "upper_arm": {"swing": START["shoulder_pitch"], "spread": START["shoulder_roll"]},
        "forearm": {"elbow": [72 - 94, 146 - 94]}, "hand": {"wrist": START["wrist"]},
    }
    rows = {r["joint"].split(" (")[0].removeprefix("finger joint "): r for r in R["joint_limits"]["rows"] if r["joint"].startswith("finger joint")}
    bent = lambda name: [r["standing"] - k for r in [rows[name]] for k in r["limit"][::-1]]  # Toward the palm is positive.
    for body, name in (("finger_1", "I-1"), ("claw_1", "I-2"), ("finger_2", "II-1"), ("middle_2", "II-2"), ("claw_2", "II-3"), ("finger_3", "III-1"), ("claw_3", "III-4")):
        out[body] = {"curl": bent(name)}
    out["middle_3"] = {"curl": [a + b for a, b in zip(bent("III-2"), bent("III-3"))]}  # Two joints 35 mm apart.
    return {name: {kind: [_plain(x) for x in ends] for kind, ends in row.items()} for name, row in out.items()}
