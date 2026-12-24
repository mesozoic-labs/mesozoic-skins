"""The recommendation: one loop, its tables, joint limits, poses. Numbers come from scripts/mv_loop.py, mv_poses.py, mv_joints.py, mv_ode.py."""
import json, sys
import numpy as np
sys.path.insert(0, "/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/scripts")
import mv_loop as LP
W = "/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/work/"
PO = json.load(open(W + "poses/poses.json")); LM = json.load(open(W + "poses/loop_mean_stroke.json")); J = json.load(open(W + "joints.json"))["j14"]
def V(value, unit, status, reason, range=None):
    assert status in {"measured", "estimated", "chosen"}; d = dict(value=value, unit=unit, status=status, reason=reason)
    if range is not None: d["range"] = range
    return d
PH = LP.PH
rows = [[float(p), round(float(LP.FULL * (1 - .13 * LP.per(p, LP.SQ))), 3), round(float((1 - .13 * LP.per(p, LP.SQ)) ** 0 + .009 * LP.per(p, LP.SQ)), 3), 20, round(float(LP.per(p, LP.FUN)), 2), round(float(LP.per(p, LP.GAPE)) * 6, 1),
         round(float(LP.per(p, LP.SP)), 2), round(float(LP.per(p, LP.SP)) * .124, 3), round(float(LP.per(p, LP.PITCH)), 1), round(float(LP.per(p, LP.FAN)), 1), round(float(LP.per(p, LP.ROOT)), 1), round(float(LP.per(p, LP.TIP)), 1)] for p in PH]
rows[-1][0] = 1.0
R = {}
R["summary"] = ("Keuppia swims mantle first with gentle jets of its mantle, the eight arms trailing in two loose bundles, and one slow beat of its two small fins on each jet. "
                "Four jets that differ slightly make a loop of 5.4 s and 0.67 m. Bottom poses (resting awake, asleep, crawling) and the arm stroke (umbrella) are poses only, not the main motion. "
                "The rhythm, the squeeze and the trailing arms are measured on living octopuses; the fins, the size of the arm waves and everything on the bottom are chosen.")
R["conventions"] = {
    "axes": "mm; origin at the mouth; x toward the arms, y to the animal's left, z to the back (animal axes). The animal travels toward -x",
    "phase": "0 = mantle at its widest, just before the squeeze; 1 = widest again. Squeeze 0 to 0.65, refilling 0.65 to 1",
    "mantle width factor": "width and height of the mantle over their values in fossils.json (50 x 42 mm); both change together, every section between x -120 and x -40, fading to nothing at the head (x -24) and at the rear end (x -128)",
    "funnel angle": "degrees by which the funnel points below the +x axis (toward the belly)",
    "body pitch": "degrees by which the mantle end is higher than the mouth, against the path of travel",
    "fan": "half of the angle between the outermost arms",
    "fin angle": "degrees above (+) or below (-) the horizontal plane of the animal; root = inner half of the fin, tip = outer half",
    "arm pairs": "I next to the back, II, III, IV next to the belly; left and right are the animal's own",
    "joint numbers": "1 = arm base at the mouth, 14 = last joint before the tip"}
R["which_motion_is_honest"] = {
    "decision": "backward jet cruise with trailing arms and slow fins as the loop; umbrella stroke, crawling and resting as named poses",
    "jet_with_trailing_arms": {
        "for": ["the octopuses in every film that was opened here jet mantle first, from 11 g to 1.6 kg, and so do squids and cuttlefish (huffard2006, amodio2021, bluecrab2025, gladman_askew2022)",
                "the fossil has an ink sac and, in the holotype, mantle muscle: an animal that flees by jet and hides behind ink (fuchs2020_treatise138, fossils.json)",
                "long arms without cirri (fuchs2020_treatise138) and probably without a deep web (bare rock between the arms from 24 to 43 mm outward, fossils.json): a web to the arm tips belongs to the finned, jelly-like octopuses",
                "the common ancestor of living octopuses and the vampire squid lived in open water with 79 % probability (klug2023)",
                "it was buried below open water: the bottom at the place had no oxygen, the water above was good (maksoud2025)",
                "a force balance with the fossil's own size gives 1.5 mantle lengths per jet, the same as measured in a living octopus (force_check, oct_jet_way)"],
        "against": ["jetting stops the hearts and uses up the oxygen: Octopus vulgaris cannot jet for more than a few metres at a time (abstract of wells1987; huffard2006). Show an unhurried cruise, not an endless escape; five loops (3.4 m) make one honest bout. Argonauts, carried by their bubble of air, outswim a diver (finn_norman2010)",
                    "gentle jets carry only about 1 % of the weight (lift_check), the lightest value that squid tissue allows (0.9 to 5.4 %, becker_warren2015): a heavier animal must jet harder (loop.if_it_weighs_more) or sink between bouts, as argonauts do without their bubble of air (finn_norman2010)"]},
    "fins_only": {
        "for": ["cirrate octopuses and adult Vampyroteuthis swim with their fins (vecchione_young1997, golikov2023, seibel1998)", "the crusts on the shell blades are read as fin cartilage (fossils.json)"],
        "against": ["no fin outline is preserved; the inferred fins have 208 mm2 each: they give 2 to 3 mN of lift at 0.12 m/s, against 14 to 85 mN of weight in water",
                    "fin swimmers are jelly-like and nearly weightless (one captured animal was neutrally buoyant, and no jet was seen in them, villanueva1997); Keuppia is muscular",
                    "squids with small fins at the rear end beat them less often than they jet (ganley2023) and use them to steer and to hold depth"]},
    "crawling": {
        "for": ["living octopuses of this build crawl, and rest on the ground", "suckers in two rows on every arm", "rays, guitarfish and lobsters lie in the same beds: animals of a bottom nearby were caught too (maksoud2025)"],
        "against": ["the bottom at the place of burial had no oxygen", "the coastal, crawling life of the living family came later (78 % at the base of the Octopodidae, klug2023), Keuppia belongs to the extinct Palaeoctopodidae beside that family"]},
    "arm_stroke_umbrella": {"for": ["living octopuses close all arms at once to push themselves mantle first"], "against": ["it works with the web, and the web of Keuppia is unknown"]},
    "sentence_for_the_caption": "Nobody has seen Keuppia move. The jets are timed on living octopuses; that it trailed its arms and steered with small fins is an inference."}
R["loop"] = {
    "duration": V(5.40, "s", "chosen", "four jets", [4.0, 7.2]), "way": V(0.67, "m toward -x", "estimated", "1.5 mantle lengths per jet as measured in a living octopus (oct_jet_way), confirmed by force_check (1.35 to 1.70)", [0.5, 0.9]),
    "mean_speed": V(0.124, "m/s = 1.1 mantle lengths/s = 0.39 total lengths/s", "estimated", "way over time. Filmed: 1.94 mantle lengths/s at 6.5 cm; escape jets 0.45 m/s at 3 cm. Training model: 0.039 m/s", [0.08, 0.19]),
    "one_jet": V(1.35, "s", "estimated", "refill 0.28 s at a mantle of 6.5 cm and 0.75 s at 15 cm; contraction 0.63 of the cycle (jet_time_scaling)", [1.0, 1.8]),
    "strokes": {"columns": ["jet", "duration s", "loss of mantle width %", "way m", "remark"], "status": "chosen", "reason": "three measured jets in a row differ by +/- 18 % in time and by 9 to 19 % in loss of width; here they differ less because the animal is calm",
                "rows": [[1, 1.30, 14, 0.164, "a little stronger"], [2, 1.42, 11, 0.170, "weakest, longest glide"], [3, 1.28, 15, 0.164, "strongest"], [4, 1.40, 12, 0.171, "eases into the first"]],
                "note": "scale the squeeze, the swing of speed and of pitch of each jet with its loss of width / 13; keep the widest width (1.030) the same at every start, so the loop closes"},
    "whole_body": {
        "yaw": V("1.5 x sin(2 pi t / 5.4)", "degrees", "chosen", "nothing in water holds quite still", [0, 3]), "roll": V("2 x sin(2 pi (t / 5.4 + 0.4))", "degrees", "chosen", "as yaw", [0, 4]),
        "slow_pitch": V("0.6 x sin(2 pi (t / 5.4 + 0.3))", "degrees, added to the table", "chosen", "as yaw", [0, 1.5]), "heave": V(1, "mm to either side", "estimated", "force balance: -0.7 mm at phase 0.33, +0.9 mm at 0.84 (heave_check)", [0, 3]),
        "head": V(2, "mm by which the head slides toward the mantle, most at phase 0.1 to 0.5", "chosen", "squids draw the head in within 34 ms at the start of an escape jet (thompson_kier2001); here gentle", [0, 4])}}
R["loop"]["if_it_weighs_more"] = {"columns": ["weight in water %", "loss of mantle width %", "s per jet", "body pitch deg", "funnel below the body axis deg", "speed m/s"], "rows": [[1, 13, 1.35, 10, 20, 0.124], [2, 16, 1.20, 10, 20, 0.17], [2.5, 16, 1.20, 15, 25, 0.16], [3.5, 18, 1.10, 15, 25, 0.19]],
    "status": "estimated", "reason": "force balance, lift_check_heavier. The first row is the recommended loop; the display model does not need the others, a physical model of a muscular octopus probably does"}
R["jet_cycle_table"] = {
    "about": "the mean jet: 1.35 s, loss of width 13 %. Read between the rows with a smooth curve through all points",
    "columns": ["phase", "mantle width factor", "mantle length factor", "funnel angle deg", "funnel mouth, share of its widest 9 mm area", "gape of the mantle opening at the sides mm", "speed over the mean", "speed m/s", "body pitch deg", "fan of the arms deg", "fin root deg", "fin tip deg"],
    "rows": rows,
    "column_status": {
        "mantle width factor": ["estimated", "shape of the curve measured on three jets of a wild Octopus vulgaris (oct_jet_cycle_table: slow squeeze over 0.65 of the cycle, quick refill); size 13 % = mean of the three (9 to 19); the 3 % above rest at the start is chosen, squids widen by 9 to 10 % before hard jets"],
        "mantle length factor": ["measured", "it grows by 1.6 to 4.7 % in single jets and by about 1 % in the mean cycle: practically constant"],
        "funnel angle": ["estimated", "14.9 +/- 2.7 and 20.8 +/- 8.1 degrees in young and adult squids (york2020), about 29 degrees in a jetting blue-ringed octopus (drawing, huffard2006); 15 to 30 is defensible; it does not move within a jet"],
        "funnel mouth": ["estimated", "widest at 0.25 to 0.40 of the squeeze and closing before its end (choi2026), diameter 0.07 to 0.52 cm in a squid (bartol2001); never quite shut in the picture (0.12) so that the mesh stays open"],
        "gape of the mantle opening": ["estimated", "3 mm in a small Octopus laqueus = 0.12 mantle widths, open only while it fills (breath_gape)"],
        "speed": ["estimated", "0.7 x the measured swing of a living octopus around the mean (0.70 to 1.33), because the force balance of this animal gives only 0.81 to 1.13; 0.4 to 1.0 x is defensible. Slowest when the mantle is full, fastest late in the squeeze"],
        "body pitch": ["estimated", "mean 6 to 10 degrees and a swing of +/- 0.9 with the highest value at phase 0.45 in a cruising squid (lolli_cycle_table, lolli_pitch)"],
        "fan of the arms": ["estimated", "full angle between the outermost arms 8 to 15 degrees in the squeeze and 21 to 30 degrees in refilling and gliding behind an Octopus vulgaris (crab_fan); the curve between is chosen"],
        "fin root and fin tip": ["chosen", "one beat per jet, down during the first half of the squeeze (as in the squids of york2020 and bartol2018), up during the refill"]}}
R["fins"] = {
    "note": "the fins themselves are an inference (fossils.json: about 6 to 4 for fins). If they are left out nothing else changes",
    "beats_per_jet": V(1, "beats per jet, 0.74 per second", "chosen", "between the 0.47 beats per jet of a squid with small fins (Illex, ganley2023) and the 1.3 to 2.5 of squids with large fins (Doryteuthis, ganley2023; Lolliguncula at 1.1 mantle lengths/s, bartol2018). In time: 0.12 to 0.33 per second in finned octopuses of cold water, about 1.8 for a decapod of this size (fin_rate_scaling)", [0.5, 1.5]),
    "amplitude": V([19, -16, 27, -25], "degrees: root highest and lowest, tip highest and lowest", "chosen", "tip travel about 0.12 mantle lengths; squids with much larger fins move the tip by 0.2 to 0.26 (stewart2010)", [10, 40]),
    "tip_behind_root": V(0.10, "of a cycle", "estimated", "0.3 s of a 5 s stroke in a finned octopus (0.06); a small soft fin trails more; already in the table", [0.05, 0.15]),
    "rear_edge_behind_front_edge": V(0.18, "of a cycle, evenly along the root from x -102.5 to x -122", "estimated", "wave of 1.2 fin lengths from the front to the rear edge but the flap is 2 to 2.5 times larger than the wave (bartol2018): 0.8 x 0.2", [0.10, 0.30]),
    "largest_travel_at": V(0.60, "of the root length from the front edge", "measured", "0.604 +/- 0.063 in a squid (bartol2018)"),
    "left_against_right": V(0.03, "of a cycle apart, and 5 % different in size", "chosen", "so that they do not look like a machine", [0, 0.08]),
    "in_a_hard_jet": V(75, "degrees folded back along the mantle within the first quarter of the squeeze, opened again in the refill", "chosen", "squids flap once at the start and then lay the fins against the mantle (york2020, thompson_kier2001)", [60, 85]),
    "at_rest_on_the_bottom": V([10, 0.3], "degrees; beats per second or none", "chosen", "slow idle movement, or laid against the body", None)}
f = LP
R["arms_in_the_loop"] = {
    "model": ("For arm a and piece i (1 to 14; s_i = distance of its joint from the mouth / 188 mm) at time t, with phase p and running count of jets n (n = 0, 1, 2 ... grows by 1 per jet): "
              "g = (fan(p - 0.15 s_i) - 5.2) / 8.8; angle to the body axis = factor_a x (open_i x g + shut_i x (1 - g)) + 5 s_i sin(2 pi (n - 1.1 s_i + 0.07 k_a)) + 4 s_i sin(2 pi (t / 5.4 - 0.25 s_i + own_a)) + hook_i; "
              "direction round the body axis (degrees from the middle of the back) = from start_a at piece 3 to end_a at piece 9, plus 6 s_i sin(2 pi (t / 5.4 + own_a + 0.3)); then tilt every piece toward the back by tilt_i. Working code: scripts/mv_loop.py, function arm()"),
    "columns": ["joint", "s", "open deg", "shut deg", "tilt toward the back deg"], "rows": [[i + 1, round(float(f.S[i]), 3), float(f.OPEN[i]), float(f.SHUT[i]), float(f.DROOP[i])] for i in range(14)],
    "per_arm": {"columns": ["arm", "k", "start deg", "end deg", "factor", "own"], "rows": [[a, k, *map(float, v)] for k, (a, v) in enumerate(f.ARMS.items())]},
    "hooks_deg": {"I_left": f.HOOK["I_left"].tolist(), "III_right": f.HOOK["III_right"].tolist(), "note": "times 0.8 + 0.2 sin(2 pi (t / 5.4 + own)): two tips are lightly hooked, as in the film"},
    "status_and_reasons": {
        "open and shut angles": ["estimated", "fan measured behind an Octopus vulgaris (crab_fan, crab_trail_dirs); how the angle is spread along the arm is read from the digitised lines trail_arm_*"],
        "two bundles": ["measured", "left and right group with the web folded between them (bluecrab2025). Abdopus aculeatus holds all arms tightly together instead (huffard2006): use that for the escape jet"],
        "delay of the fan": ["chosen", "0.15 of a cycle from base to tip; defensible 0.05 to 0.3"],
        "travelling wave": ["chosen", "a disturbance runs down a trailing arm about as fast as the water passes: 0.188 m / 0.124 m/s = 1.5 s = 1.1 cycles; 5 degrees at the tip, defensible 2 to 10"],
        "total turn of an arm": ["measured", "7 to 49 degrees in the film (bluecrab2025), about 50 in a swimming Octopus bimaculoides followed in 3D (weidig2024); here 10 to 34, the two hooked arms 30 to 90"],
        "tilt": ["estimated", "arms stream along the path, the body is pitched by 10 degrees against it"],
        "stretch": ["chosen", "none, or at most +/- 5 %: in backward swimming the arms do nearly nothing (3 of 12 actions, bennice2025)"]},
    "tip_travel_mm": "over the loop 14 to 34 mm to the side and 9 to 30 mm up and down; nothing moves faster than 4 mm per 0.05 s; arms never come closer than 3 mm to each other from joint 3 on",
    "web": V("follows the first 26 to 28 mm of its two arms, hangs slack while the arms are together: 0.65 to 0.7 of its neutral width", "", "chosen", "width of the web between neighbouring arms 26 mm out, computed from the lines"),
    "suckers": "face the middle of the bundle; nothing moves them in the loop",
    "neighbours": V(0.15, "share of the bend of joints 1 and 2 of an arm that its two neighbours take over through the web; nothing beyond joint 3", "chosen", "arms of living octopuses act singly (kennedy2020, bennice2025); only the web, 26 to 28 mm deep, ties them", [0, 0.3]),
    "centre_lines_mean_jet": {"about": "mm in animal axes; for each arm one line of 15 points (joints 1 to 14 and the tip) at each phase; loss of width 13 %, no slow swings, 1.35 s", "status": "chosen", "phase": LM["phase"], "lines": LM["lines"]}}
R["breathing_at_rest"] = {
    "period": V(1.7, "s awake (35 per minute); asleep 2.0 s", "estimated", "24 to 45 per minute at 0.5 to 1 kg (dicosmo2023), 58 per minute in a small animal just after moving, 40 to 48 asleep (pophale2023, my measurement)", [1.0, 2.5]),
    "columns": ["phase (0 = mantle emptied)", "mantle width factor awake", "mantle width factor asleep", "gape at the sides mm", "funnel mouth, share of 9 mm area"],
    "rows": [[0, .975, .983, 0, .15], [.05, .980, .986, 4, .10], [.10, .988, .992, 6, .10], [.20, 1.006, 1.004, 5, .10], [.30, 1.020, 1.014, 2, .12], [.36, 1.025, 1.017, 0, .20], [.45, 1.020, 1.013, 0, .40], [.60, 1.005, 1.003, 0, .45], [.75, .991, .993, 0, .40], [.90, .980, .986, 0, .25], [1.0, .975, .983, 0, .15]],
    "status": {"filling takes 0.36 of a breath": ["measured", "0.35 to 0.40 (breath_awake_fill); under one third in Octopus vulgaris (wells_smith1985)"], "size awake +/- 2.5 %": ["estimated", "11 cm3 per breath = 0.4 litres a minute; 0.26 to 4 litres a minute were measured in animals of 0.7 to 1.7 kg (wells_wells1985). Just after moving +/- 3 to 7 % (breath_awake_size)"], "size asleep +/- 1.7 %": ["measured", "3 to 4 % from full to emptied (breath_asleep_size)"], "gape": ["estimated", "0.12 mantle widths (breath_gape)"]},
    "irregular": V("every 6th to 10th breath a deeper one (+/- 4 %) or a pause of one breath", "", "chosen", "filmed breaths differ by a third in time")}
lim = lambda what, value, unit, status, reason: dict(joint=what, limit=value, unit=unit, status=status, reason=reason)
R["joint_limits"] = [
    lim("mantle, width and height factor", [0.80, 1.10], "factor on 50 x 42 mm", "estimated", "hard squid jets reach -28 % and +9 % of the resting width (thompson_kier2001), three octopus jets 0.80 of the widest. Narrower than 0.80 would need more than 63 cm3 of water in a mantle of 110 cm3"),
    lim("mantle, length factor", [0.97, 1.05], "factor", "estimated", "+1.6 to +4.7 % in jets (oct_jet_length_gain); shortening chosen"),
    lim("mantle against the arm crown (share it over three joints at x -8, -24 and -40)", {"crown down toward the belly": 80, "up": 30, "to either side": 40, "roll": 20}, "degrees in all", "chosen", "in every resting and crawling octopus looked at, the mouth faces the ground while the mantle lies or hangs behind; the poses below need 58 to 76"),
    lim("funnel, root", {"down and back under the head": 130, "up": 15, "to either side": 90}, "degrees from the +x axis", "chosen", "head-first swimming works with the funnel bent back under the body (huffard2006); 15 to 76 degrees down in jetting squids of all ages (york2020)"),
    lim("funnel, mouth", [0.1, 1.0], "share of the open area (9 mm wide)", "estimated", "0.07 to 0.52 cm wide in a 7.3 cm squid (bartol2001)"),
    lim("mantle opening at the sides, gape", [0, 7], "mm", "estimated", "0.12 mantle widths, a little more in a deep breath"),
    lim("eyes: turn of the pupil against the head", 80, "degrees either way about the y axis, so that the bar stays level", "chosen", "measured is only that the pupil is level in every awake posture (levy_hochner2017, pophale2023); 80 covers all poses below"),
    lim("fin, root up and down", 45, "degrees either way", "chosen", "loop uses 19; finned octopuses raise theirs by 45 to 50 (giant octopus pack)"), lim("fin, tip against root", 40, "degrees either way", "chosen", "soft outer half"),
    lim("fin, folded back along the mantle", 80, "degrees", "chosen", "squids lay their fins against the mantle in hard jets (york2020)"), lim("fin, front edge up and down (twist)", 25, "degrees either way", "chosen", "20 to 25 in a finned octopus (giant octopus pack)"),
    lim("arm joints 1 to 14, any direction", [int(r[5]) for r in J], "degrees each; joint 1 counts from the neutral pose (first piece 24 degrees off the body axis)", "chosen", "about 0.4 to 0.7 of the angle at which the inner side of the arm would fold (95 to 132 degrees); living arms reach a centre-line radius of 0.75 to 1.0 thickness (arm_tightest_*), these limits reach 1.9 to 3.5. Over 0.15 arm lengths they allow 77 degrees in the near half and 129 in the outer half; nine moved arms bent there by 56 and 48 in the mean and 89 and 77 at most (weidig2024). If a pose needs it, joints 2, 3 and 4 may go to 58"),
    lim("arm, whole", 925, "degrees = 2.6 turns with every joint at its limit", "chosen", "sum of the above; the coil of the outer five joints is then 14 mm wide at its start and 5 mm at the tip"),
    lim("arm, twist", {"per joint": 12, "whole arm": 120}, "degrees either way", "chosen", "arms twist both ways about equally often, 9 % of the counted deformations in the laboratory (kennedy2020) and 2 % in the wild (bennice2025); the only published angle found is the turn of the outer half out of the plane of the near half, 4 to 43 degrees (weidig2024)"),
    lim("arm, stretch of one piece", [-0.25, 0.40], "share; thickness x (1 + e)^-0.5", "estimated", "reaching arms +0.57 +/- 0.41 (hanassy2015, abstract), pushing arms +0.45 to 0.50 (katija2025), largest stretch +0.70 and mean shortening -0.20 (margheri2012, abstract)"),
    lim("web, width between two arms", [0.6, 1.8], "x neutral", "chosen", "0.65 in the trailing bundle, 1.5 in the umbrella, 1.76 beside the reaching arm in the crawling pose")]
R["joints_of_one_arm"] = {"columns": ["joint", "distance from the mouth mm", "share of the arm", "spacing to the next joint mm", "thickness mm", "limit deg", "radius of the centre line with all neighbours at the limit mm", "that radius over thickness", "anatomical ceiling deg"], "rows": J, "status": "chosen",
    "reason": "14 joints because outer curls look angular with 10; spacing falls toward the tip so that curls stay round; thickness from fossils.json; the last piece ends at 188 mm"}
SEQ = ["0 to 1 s: neutral pose", "1 to 3 s: one deep breath and one hard squeeze (width 1.0, 1.10, 0.80, 1.0)", "3 to 5 s: funnel to the left, down, right, back under the head, and home, its mouth opening and closing once", "5 to 6.5 s: mantle against crown: down 80, up 30, left 40, right 40, home",
       "6.5 to 8 s: fins up 45, down 45, folded back 80, twist 25 either way, home", "8 to 14 s: arms one after the other, 0.7 s each and overlapping by half: a curl to the limit that runs from the tip to the base outward, then the same inward", "14 to 16 s: all arms open to the umbrella and close again", "16 to 17 s: twist 12 per joint left and right, stretch +0.40 and -0.25 on arm II left", "17 to 18 s: home"]
R["every_joint_once_to_its_limits"] = {"steps": SEQ, "status": "chosen", "reason": "a test for the skin weights, not a natural movement; curl one arm at a time, because eight arms at their limits run into each other"}
TX = {
 "trail_full": ("loop", "extreme of the loop", "estimated", "bluecrab2025, 13.6 to 14.6 s"), "trail_squeezed": ("loop", "extreme of the loop", "estimated", "bluecrab2025, 12.8 to 13.2 s and 15.8 s"),
 "escape_jet": ("escape: mantle width factor 1.09 to 0.85, jet cycle about 0.75 s with the squeeze in 0.35 to 0.45 of it, 0.40 to 0.46 m/s by the force balance, fins folded; one ink cloud may leave the funnel in the squeeze", "arms straight and pressed together (huffard2006, 62 clips); arms may also be spread to the sides (Octopus vulgaris)", "estimated", "huffard2006; speeds 0.45 +/- 0.19 m/s in animals of 2.4 to 4.3 cm mantle"),
 "umbrella_open": ("arm stroke, widest moment; body slow (0.014 m/s in a 180 g animal), web spread", "stroke of 1.8 to 2.0 s, opening to closing 2.5 : 1, bases close first, tips last", "estimated", "kazakidi2015, outlines armswim_open_*; kennedy2020 video"),
 "umbrella_closing": ("arm stroke, middle of the fast closing", "ends in a bundle of 25 degrees with nearly straight arms (12 degrees per third at most): use trail_squeezed; fastest at the end (0.25 m/s)", "estimated", "kazakidi2015, outlines armswim_power_*, armswim_closed_*"),
 "defence_jet": ("backward jet with a threat posture: front pair raised with a bend of about 100 degrees and coiled tips, the other arms tucked", "suckers on the outer side of every coil; mantle end drawn to a small point; dark or mottled skin", "estimated", "amodio2021 video, 7.4 to 10 s; curls arm_tightest_defence"),
 "rest_awake": ("head up, pupil the highest point, mantle sagging behind, breathing", "pupil 61 mm above the ground (measured ratio: at least 1.25 mantle widths above the arms), 12 mm above the mantle (0.28 widths = 14 mm); arms in loops, 126 x 140 mm (living Octopus vulgaris fold them tighter: 2.05 mantle widths = 103 mm)", "estimated", "pophale2023 video 2 (outlines rest_awake_*), bluecrab2025 videos (footprint)"),
 "crawl": ("moving forward or sideways at 0.07 m/s; three or four arms push by getting longer, no fixed order", "foot = where the arm bends by 90 to 100 degrees over two joints and the suckers hold; the part before it may stretch by 0.45; the outer third lies loose; the head stays level", "estimated", "katija2025 (3 +/- 1 arms down, both sides), levy_hochner2017, huffard2006 (0.073 m/s)"),
 "rest_asleep": ("pale skin, slit pupil slanting, shallow breaths", "head end of the mantle 11 degrees lower; suckers outward", "estimated", "pophale2023 video 1 (outlines rest_asleep_*), medeiros2021")}
R["poses"] = {"note": "Lines are CHOSEN: drawn after the filmed poses named with each, within the joint limits, with no two arms running into each other (checked by scripts/mv_poses.py). Each arm: 15 points (joints 1 to 14 and the tip) and the bend at each joint. Pictures: /tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/figures/poses_recommended_1_trailing_and_escape.png, /tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/figures/poses_recommended_2_umbrella_and_defence.png, /tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/figures/poses_recommended_3_rest_and_crawl.png",
              "recommended_named_poses": ["rest_awake", "crawl", "umbrella_open", "defence_jet (optional)"], "status_of_the_lines": "chosen"}
for n, p in PO.items():
    a, b, st, src = TX[n]; R["poses"][n] = dict(what=a, evidence=b, status_of_the_posture=st, sources=src, **p)
R["masses_and_water"] = {
    "mass_on_a_scale": V(0.16, "kg", "estimated", "volume of the living shape without the mantle water x 1.05; fossils.json has 0.173 with less water inside", [0.10, 0.25]), "moving_mass_with_mantle_water": V(0.20, "kg", "estimated", "outer volume of the model (188 cm3) x 1.045", [0.13, 0.29]),
    "water_in_the_mantle": V([40, 12], "cm3, widest and narrowest in the loop", "chosen", "the jets take 24 to 32 cm3", [35, 55]), "density_of_the_flesh": V(1045, "kg/m3", "estimated", "soft parts of a Humboldt squid are 1.009 to 1.057 times as dense as the sea water around them (becker_warren2015, abstract); no octopus was measured in an opened source", [1034, 1083]),
    "weight_in_water": V(0.016, "N = 1 % of the weight", "estimated", "0.9 to 2.5 % from a sinking octopus, 0.9 to 5.4 % from the soft parts of a squid, about 5 % from the gas bladder of an Ocythoe; 1 % is the light end and what the gentle cruise can carry, 2 to 5 % is likelier for a muscular octopus: then use loop.if_it_weighs_more", [0.014, 0.085]), "sinking_when_it_stops": V(0.05, "m/s", "measured", "51 mm/s in a 180 g octopus with open arms (medusoid_sink)"),
    "jet": V([15, 54, 1.3], "mN mean over a cycle, mN at the strongest moment, m/s speed of the jet", "estimated", "scripts/mv_ode.py; funnel mouth 9 mm"), "drag": V([7.8, 10.4], "mN at 0.124 m/s for a drag coefficient of 0.6 and 0.8 on 1650 mm2", "chosen", "coefficients assumed")}
R["hints_for_the_training_model"] = [
    "Direction: its positive jet_forward moves the animal arms first (OPEN_WATER.md, table of controls). The fast and normal way of every octopus is mantle first (0.453 against 0.108 m/s in Abdopus aculeatus, huffard2006).",
    "Drag: with 9.7 mN (command 0.645 of 15 mN) it moves at 0.039 m/s; a trailing octopus of this size needs about that force for 0.124 m/s. If 0.039 m/s was a steady speed, its drag area is about ten times too large (arms spread, no shielding between arms).",
    "Weight in water: 0.05 % (1.2 mN) is 18 to 108 times below the evidence (0.9 to 5.4 %). At 1 % (23 mN at 0.239 kg) the 15 mN budget cannot hold it still; a real jet of this animal has 15 mN in the mean and about 54 mN in the squeeze.",
    "Pulse: a real jet pushes for 0.65 of a cycle of 1.35 s and then the animal draws water in for 0.35, which slows it down.",
    "Mass: 0.239 kg is inside the defensible range (0.13 to 0.29 kg with the mantle water); the shape of fossils.json gives 0.20."]
R["do_not"] = ["do not squeeze the mantle in one quick third and refill slowly: the filmed swimming octopus does the opposite (squeeze 0.63, refill 0.37 of the cycle; one animal, three jets), cuttlefish and cruising squids squeeze for half of it", "do not let the arms stream like ribbons: a trailing arm turns by 7 to 49 degrees in all, most of it in the outer half", "do not curl resting or lifted arms with the suckers inside",
               "do not row with the fins as if they carried the animal", "do not move all arms alike", "do not copy the giant octopus: its strokes last 12 s, this animal jets every 1.35 s"]
