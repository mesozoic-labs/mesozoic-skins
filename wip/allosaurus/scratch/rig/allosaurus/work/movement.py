"""movement.py ADULT.json : writes the section "movement" of adult.json, and nothing else in that file.
Limits and densities stay as the sculptor's table gives them (rig_forms.py), but for the changes in LIMITS below."""
import json, sys
from pathlib import Path
S = Path("/tmp/claude-0/s/175075497205/scratchpad")
sys.path.insert(0, str(S / "build/allosaurus/work"))
from layout_json import save
LIMITS = {}   # {"tip": {"bend": [-15, 45]}}: smaller than the evidence, because the skin meets before.
TAIL = [[0.8, 0.1, 0.05]] * 4 + [[0.43, 0.1, 0.12]] * 3 + [[0.25, 0.1, 0.20]] * 4
WALK = {
    "stride": 2.0, "strides": 4, "frames": 36,
    "down": {"hind": 0.7}, "order": {"left_hind": 0.0, "right_hind": 0.5},
    "body": {"hip": 1.675, "bob": 0.018, "pitch": [0.7, 0.12], "yaw": [3.0, 0.02], "roll": [1.2, 0.81]},
    "hind": {
        "aside": 0.10, "lands": -6, "flat": 0.14,
        "lean": [[0, -11.9], [0.1, -7.2], [0.21, -7.3], [0.36, -3.9], [0.5, 1.5], [0.64, 8.6], [0.79, 18.4], [0.9, 26.5], [1, 31.7]],
        "roots": [0.50, 1.12, 38], "tips": [0.64, 1.12, 31], "loads": 0.286, "unloads": 0.286,
        "push": [[0, -0.05], [0.11, 0.04], [0.5, 0.13], [0.86, 0.23], [1, 0.30]], "push_inward": 0.0,
        "clear": 0.057, "fold": {f"{bone}_{i}_bend": x for i in (3, 2, 4) for bone, x in (("toe", 50), ("tip", 5))} | {"shin_knee": 25},
        "lag": 0.25, "stray": 0.02, "lead": 0.05, "outward": 0.09, "soft": [6.5, 3.0],
        "way": {"thigh_spread": 0, "thigh_turn": 14, "foot_turn": -10}, "closes": {"toe_2_turn": 10, "toe_4_turn": -11},
    },
    "back": {"yaw": 0.95, "roll": 0.5, "late": 0.01},
    "arms": {"swing": [4, 0.1], "elbow": [3, 0.2]},
    "head": {"look": 8, "nod": [0.5, 0.04], "neck_nods": 0.6, "steady": [0.5, 1.1], "turns": 1.0, "carried": {"neck_4": 1.5, "neck_5": 1.5, "skull": 2.5}, "jaw": [2.5, 1.5]},
    "tail": {"swing": [list(row) for row in TAIL], "level": 0.8, "lift": [0.36, 0.5], "drift": [0.1, 0.03]},
    "uneven": {"tempo": 0.02, "body": 0.12, "prints": 0.02, "lift": 0.1, "own": {"left_hind": 0.0, "right_hind": 0.6}, "turn": {"hind": 2.5}},
}


def still(hips, front, left, right, push, turns, weight=0.5):
    """left and right: how far the base of toe III stands ahead of the hips and beside the middle, by how many degrees the toes point outward, and
    how far the foot above them leans ahead of its base, all as the evidence has it."""
    feet = {f"{side}_hind": [round(x - 0.052, 3), round(y - 0.19, 3), out, round(13 - lean, 1)] for side, (x, y, out, lean) in (("left", left), ("right", right))}
    return {"lower": round(1.703 - hips, 3), "pitch": -front, "weight": weight, "push": push, "feet": feet, "turns": turns}


def row(names, angles): return dict(zip(names, angles, strict=True))
NECK = [f"neck_{i}" for i in range(1, 6)] + ["skull"]
yaws = lambda *x: row([f"{n}_yaw" for n in NECK], x)
pitches = lambda *x: row([f"{n}_pitch" for n in NECK[1:]], [-a for a in x])   # The evidence counts up as positive.
both = lambda **x: {f"{side}_{n}": a for n, a in x.items() for side in ("left", "right")}
apart = lambda **x: {f"{side}_{n}": sign * a for n, a in x.items() for side, sign in (("left", 1), ("right", -1))}
POSES = {
    "standing": still(1.703, 0, (0.052, 0.19, 0, 13), (0.052, 0.19, 0, 13), 0.032, {}),
    "threat": still(1.69, 6, (0.18, 0.19, 8, 16), (-0.10, 0.18, 8, 7), 0.046, yaws(1.1, 2.5, 2.8, 2.8, 1.1, 1.7) | pitches(6.3, 2.4, 1.3, 0, -5.2) | {"jaw_open": 55}
                    | {"tail_1_pitch": 1.5, "tail_2_pitch": 1.5, "tail_1_yaw": 1.5, "tail_2_yaw": 1.5, "tail_3_yaw": 1.5, "tail_4_yaw": 1.5}
                    | both(upper_arm_swing=-5, forearm_elbow=26, finger_1_curl=-50, finger_2_curl=-35, middle_2_curl=-35, claw_2_curl=-28, finger_3_curl=-35, middle_3_curl=-35, claw_3_curl=-28) | {"left_upper_arm_spread": 15, "right_upper_arm_spread": -15}),
    "feeding": still(1.56, -16, (0.16, 0.19, 6, 22), (-0.03, 0.18, 6, 18), 0.0, pitches(-29.9, -13.3, -3.0, 2.5, 5.5) | {"jaw_open": 18, "back_1_pitch": 2.3, "back_2_pitch": 2.3, "back_3_pitch": 2.4}
                     | {"tail_1_pitch": -3.6, "tail_2_pitch": -3.6} | both(upper_arm_swing=20, forearm_elbow=-4) | apart(thigh_spread=6, thigh_turn=15, foot_turn=-10)),
    "looking_back": still(1.70, 0, (0.09, 0.18, 8, 14), (-0.03, 0.17, 4, 10), 0.038, yaws(8.8, 19.9, 22.1, 22.1, 8.8, 13.3) | pitches(-3.7, 2.2, 7.7, 3.5, -11) | {"back_1_yaw": 3.3, "back_2_yaw": 3.3, "back_3_yaw": 3.4}
                          | {f"tail_{i}_yaw": 4.4 for i in range(1, 6)}),
    "striking": still(1.66, 2, (0.17, 0.18, 6, 18), (-0.09, 0.17, 6, 8), 0.049, pitches(8, -3.4, -10.7, -5.6, 0.5) | {"jaw_open": 35}
                      | both(upper_arm_swing=-5, forearm_elbow=31, finger_1_curl=-60, claw_1_curl=-37, finger_2_curl=-45, middle_2_curl=-42, claw_2_curl=-32, finger_3_curl=-45, middle_3_curl=-42, claw_3_curl=-32)),
}
REST = {"lower": 1.074, "pitch": -17.4, "feet": {f"{side}_hind": [0.612, 0.05, 7.8, -76.2] for side in ("left", "right")},
        "turns": pitches(-10.6, -2.7, 3.3, 1.8, -5) | row([f"back_{i}_pitch" for i in (1, 2, 3)], [1.8] * 3)
        | both(thigh_swing=-57, shin_knee=78, foot_ankle=-79, upper_arm_swing=-12, forearm_elbow=31, hand_wrist=-19, finger_1_curl=8, claw_1_curl=20, finger_2_curl=17, middle_2_curl=20, claw_2_curl=32, middle_3_curl=5, claw_3_curl=10)
        | apart(upper_arm_spread=8, thigh_spread=8, thigh_turn=10, foot_turn=-5) | row([f"tail_{i}_pitch" for i in range(1, 12)], [-1.2, 3.1, 6.5, 5.5, 2.2, -0.7, -1.4, -0.6, -0.1, -0.7, -1.3])}
POSES["resting"] = REST
WORDS = {
    "basis": "The walk follows the computed walk of the evidence: stride, time on the ground and width of the track after tracks of large theropods from the Middle and Late Jurassic, and the movement of legs and body after birds, elephants and simulations of other theropods. Limits are estimated from other animals with bare bones and brought down for flesh, and those of neck, jaw and hand come from studies of Allosaurus. The poses and all that swings are estimated or chosen inside the limits. Densities are taken from volume models",
    "range": "stride 1.8 to 2.4 m in 1.4 to 2.2 s, each foot on the ground for 0.65 to 0.78 of it; feet 4 to 13.5 cm beside the midline; limits 20 percent more or less; weight of the whole animal 1,000 to 1,700 kg",
    "sources": [
        "snively2013 (neck)", "mallison2010 (tail)", "lautenschlager2015 (jaw)", "liang2024 (arm)", "manafzadeh2021 and kambic2017 (hip, knee, ankle)", "snively2019, bates2009, dempsey2025 (densities)",
        "razzolini2017 (stride, width of the track)",
        "Razzolini NL et al. 2016. Ichnological evidence of megalosaurid dinosaurs crossing Middle Jurassic tidal flats. Scientific Reports 6:31494. doi 10.1038/srep31494 (stride, speed)",
        "Lockley MG, Mickelson DL 1997. Dinosaur and pterosaur tracks in the Summerville and Bluff (Jurassic) beds of eastern Utah and northeastern Arizona. New Mexico Geological Society Guidebook 48:133-138. doi 10.56577/FFC-48.133 (stride)",
        "Bishop PJ et al. 2018. Cancellous bone and theropod dinosaur locomotion. Part III. PeerJ 6:e5777. doi 10.7717/peerj.5777 (posture of the leg)",
        "Bishop PJ, Falisse A, De Groote F, Hutchinson JR 2021. Predictive simulations of running gait reveal a critical dynamic role for the tail in bipedal dinosaur locomotion. Science Advances 7:eabi7348. doi 10.1126/sciadv.abi7348 (hips, back and tail)",
        "Grossi B et al. 2014. Walking like dinosaurs: chickens with artificial tails provide clues about non-avian theropod locomotion. PLoS ONE 9(2):e88458. doi 10.1371/journal.pone.0088458 (swing of the thigh, time on the ground)",
        "Ren L, Hutchinson JR 2008. The three-dimensional locomotor dynamics of African (Loxodonta africana) and Asian (Elephas maximus) elephants reveal a smooth gait transition at moderate speed. Journal of the Royal Society Interface 5:195-211. doi 10.1098/rsif.2007.1095 (hips up and down, time on the ground)",
        "van Bijlert PA, van Soest AJK, Schulp AS 2021. Natural Frequency Method: estimating the preferred walking speed of Tyrannosaurus rex based on tail natural frequency. Royal Society Open Science 8:201441. doi 10.1098/rsos.201441 (speed)",
        "Milner ARC et al. 2009. Bird-like anatomy, posture, and behavior revealed by an Early Jurassic theropod dinosaur resting trace. PLoS ONE 4(3):e4591. doi 10.1371/journal.pone.0004591 (resting)",
    ],
    "notes": [
        "degrees from the standing pose for the left side, the right side mirrors them; down, back, outward and a roll to the right are positive; a positive yaw turns what lies ahead to the left and the tail to the right; a positive pitch lowers the neck and lifts the tail; a positive knee, toe and finger bend more, a positive elbow opens and a positive ankle stretches",
        "limits: for each body and kind of turn the lowest and the highest angle from the standing pose. masses: kilograms in a cubic meter of head, neck, chest and the rest. The chest, which holds the air sacs, begins at chest_from",
        "The words of the walk are explained at the top of tools/sculptkit/walk.py and biped.py: meters, degrees and shares of a stride, and for a foot shares of its time on the ground. frames: how many of 24 a second a stride takes",
        "walk, what is not explained there: way: to which side thigh and foot turn while nothing else decides it. closes: how far the two outer toes swing toward the middle one in the air. back: which share of the yaw and the roll of the hips it takes back, and how many strides each of its pieces is later than the one behind it. arms: how far upper arm and forearm swing, and how many strides after the other leg has landed. carried: by how many degrees these pieces are bent down while the animal walks. jaw: how far the mouth is open, and how far it opens and shuts around that in each step",
        "poses: lower: how far in meters the hips sink, pitch: how many degrees the front of the body goes down, feet: how far in meters each foot stands ahead of its place in the sculpture and outward of it, and by how many degrees it points outward and leans ahead, weight: the share that the left foot carries, push: how far in meters ahead of the roots of the middle toes the ground bears it, turns: joints in degrees. A pose without weight lies on the seat, on the feet down to the heels and on the tail",
        "walk, after the evidence: stride, frames, down, body, lands and flat, lean, the course of push, clear, closes, how far the toes hang in the air, what the back takes back, and the size and the delay of the three parts of the tail aside",
        "walk, chosen here: the feet land 10 cm beside the midline instead of 8, inside the range, and pass each other farther out, so that the first toe of one never touches the other leg. push lies 3 cm farther back than in the evidence, because the center of mass of this body does too. soft: the knee gives way more slowly than in the evidence, and so the thigh swings ahead without going too far and falling back. loads and unloads let each foot take up its load while the other one gives it away. The tail bends up and down by only 0.1 degrees at each joint: 1 degree for each third of it, as the evidence has it, would throw its tip 12 cm up and down from the middle, but the evidence wants 5 cm there. look, nod, steady, carried, jaw, arms, lead, lag, stray, outward, roots, tips, drift and uneven are chosen too",
        "poses: bodies, feet and angles are those of the evidence, where they are estimated or chosen. The hands in threat and striking open as far as the limits allow. In resting the numbers of the evidence for bare bones are fitted to the flesh: the seat bears on the ground together with the whole feet and the tail from its fifth piece on, and the hands just touch it",
    ],
}


def block(old):
    limits = {name: dict(kinds) for name, kinds in old["limits"].items()}
    for name, kinds in LIMITS.items(): limits[name] |= kinds
    return {"limits": limits, "masses": old["masses"], "walk": WALK, **POSES, **{k: WORDS.get(k, old.get(k)) for k in ("basis", "confidence", "range", "sources", "notes")}}


if __name__ == "__main__":
    path = Path(sys.argv[1]); old = json.loads(path.read_text(encoding="utf-8"))["movement"]
    save(path, {"movement": block(old)})
