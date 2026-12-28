# What depends on the proportions of the Allosaurus in the main repository

For the engineer who corrects the training model. Written 28 December 2026.

* Repository read: `/home/user/mesozoic-labs/proportions`, branch `claude/dazzling-bohr-lf7zf8`, HEAD `daf4bb43` (merge of #834, the same commit as `origin/main`). Website read: `/home/user/website`, HEAD `9d797f6`. Neither was changed. The repository has no AGENTS.md and no CLAUDE.md.
* Short names: `A/` = `environments/allosaurus_fragilis/`, `C/` = `configs/allosaurus_fragilis/anatomical/`, `E/` = `environments/shared/`, `T/` = `environments/shared/tests/`, `D/` = `docs/`, `WEB/` = `/home/user/website/`, `S/` = `/tmp/claude-0/s/175075497205/scratchpad/`, `W/` = `S/labs/allo_map/` (my scripts, logs and pictures).
* `L21` is line 21 of the file at the commits above.
* Times are for one thread at `nice -n 10` on this shared machine. "Earlier" marks a time that I took from the notes of the corrections of 23 to 27 December and did not measure again.
* The model as it is, measured: `S/evidence/allosaurus/model_measured.json` (279 quantities, among them 46 stations along the body). Pictures: `W/model_side.png`, `W/model_top.png`, `W/model_front.png`, each also as `*_joints.png` and `*_contact_shapes.png`.

## 0. In short

1. **The error.** `A/scripts/build_anatomy.py` L21-23 puts whole bone lengths between the joints: 0.887, 0.743 and 0.378 m, where the bones of UUVP 6000r measure 0.880, 0.730 and 0.375 m. Joint centers lie inside the bone ends, so these distances are too long for that animal. `A/tests/test_anatomy.py` L20-26 demands the error: it fails when the distances leave the whole bone lengths by more than 2.5%.
2. **One generator writes the whole model.** Skeleton, contact shapes, servos, skins and the texture come from `build_anatomy.py` and `surface.py` in under one second. Never edit the XML.
3. **Two sets of numbers were calculated once and typed in**: the holding torques (L288) and the servo damping `kv` (L68-72). No script in the repository makes them. `W/derive_numbers.py` does, to the last printed digit.
4. **Nearly every proportion changes, not only the legs.** The evidence chose another animal, USNM 4734, the reference specimen of the species. From joint to joint its thigh is 0.76 as long as the model's, its shank 0.99, its metatarsus 0.97. The hips stand 1.70 instead of 1.90 m high and 0.24 instead of 0.50 m apart. The trunk is 0.62 instead of 0.95 m wide. The whole animal is longer, 7.8 instead of 7.3 m, and lighter, 1,280 instead of 1,482 kg. The feet already fit.
5. **Built exactly as the evidence draws it, the model falls over.** Its center of mass lies 0.092 m ahead of the hips, but only 0.026 m ahead of the first contact points of the feet. Doing nothing falls in 40 of 40 trials. The limit is about 0.05 m: with 0.045 m the model stood in 24 of 40 trials, with 0.053 m in all. Today it has 0.077 m. Two cures worked, both named in `movement.json`:
   * Turn both legs back by 2° about the hip joints (thigh 23°, shank 27°, metatarsus 11°). The angles stay inside the ranges of the evidence, hip height and masses stay the same. The model stands in 40 of 40 trials. I recommend this one.
   * Take about 40 kg from the tail (350 → 314 kg). It also stands in 40 of 40. The tail has 27% of the mass in the evidence, 19 to 21% in published models.
6. **The evidence is still being written.** Tail, mass and center of mass changed three times between 02:19 and 02:27 UTC while I worked (387 → 350 kg, 1,320 → 1,280 kg, 0.055 → 0.092 m). The leg joints did not move. `W/evidence_0227/` is the frozen copy behind this map. Print the tables again before you type a number.
7. **Rehearsals on private copies.** With the legs turned back 21 tests fail: 5 of the animal's own and 16 shared ones. Part 2 names them all.
8. **The Recover pushes may become too weak.** In the rehearsals doing nothing stays up in 34 to 38 of 40 Recover episodes (15 today). The gate asks for a clear improvement over doing nothing: even a policy that never fails can pass only if doing nothing recovers in at most 26 of 40 (`E/curriculum/recovery_gate.py`, `paired_difference_lcb`). How often it counts as recovered depends on posture limits that come from a certified Hold and do not exist yet. I get 23 to 38 with limits like those of the Compsognathus, 0 to 3 with narrow ones.
9. **The scripted walk still runs with today's constants**, at 0.35 m/s, and lands with 1.7 to 2.0 body weights. On one rehearsal body it fell when it started again after a stop. The evidence calls this speed creeping and expects 1.33 m/s of USNM 4734. That is a question of the task, not of the proportions.
10. No policy is published. Every old checkpoint of this animal will be refused, as with the other corrected animals.
11. Next free numbers: plant note 33, decision D-D91.

### Model and evidence side by side

The evidence belongs to other people and was still being written. These numbers are the state of 02:27 UTC on 28 December (`S/evidence/allosaurus/skeleton.json`, `individual.json`, `movement.json`; my copy is `W/evidence_0227/`). `cd W && . ./env.sh && $PY compare_evidence.py` prints the tables again from the files as they are then, with 36 stations along the body and the list of what the evidence finds wrong with our model. Positions are (x, y, z) in meters: x forward from the hip joints, y to the animal's left, z up from the ground.

| Quantity | Model now | Evidence |
|---|---|---|
| animal | legs of UUVP 6000r | USNM 4734, neotype of the species |
| femur, tibia, metatarsal III (whole bones) | 0.880, 0.730, 0.375 m | 0.770, 0.690, 0.327 m |
| hip joint, left | (0, 0.250, 1.900) | (0, 0.120, 1.703); height 1.63-1.79 |
| knee | (0.300, 0.235, 1.065) | (0.282, 0.192, 1.099) |
| ankle | (-0.040, 0.200, 0.405) | (-0.030, 0.190, 0.431) |
| toe base | (0.075, 0.190, 0.045) | (0.052, 0.190, 0.075) for the middle toe; the other two 0.094 and 0.099 m high |
| hip to knee, knee to ankle, ankle to toe base | 0.887, 0.743, 0.378 m | 0.670, 0.737, 0.365 m |
| thigh, shank, metatarsus against the vertical | +19.8°, -27.3°, +17.7° | +25° (15-32), -25° (18-30), +13° (8-20) |
| toe base to the claw tips of toes II, III, IV | 0.32, 0.36, 0.31 m | 0.32, 0.37, 0.31 m |
| total length; tail behind the hips | 7.27 m; 4.40 m | 7.81 m (6.9-8.2); 4.93 m |
| first tail joint; base of the neck, ahead of the hips | -0.52 m; 1.20 m | -0.29 m; 1.50 m |
| joint of skull and neck, ahead of and above the hips | 2.02 m, 0.63 m | 2.25 m, 0.41 m |
| snout to that joint | 0.854 m | 0.631 m |
| back above the hip joints | 0.61 m | 0.39 m |
| trunk, greatest depth and width | 1.07 m, 0.95 m | 1.09 m, 0.62 m |
| shoulder; upper arm; forearm (skin only) | (1.10, 0.185, 2.045); 0.40 m outside the trunk; 0.29 m | (1.31, 0.185, 1.423); 0.27 m; 0.25 m |
| total mass | 1,482.2 kg | 1,280 kg (1,000-1,700) in 1.37 m³ |
| trunk with arms, neck, head, tail | 621, 104, 61, 321 kg | 611, 83, 42, 350 kg |
| each thigh, shank, metatarsus, foot | 139, 35, 8, 5.6 kg | 57, 27, 7.4, 5.5 kg. For a physics model: thigh 77 kg, with the 20 kg taken from the trunk |
| center of mass ahead of the hips | 0.166 m | 0.092 m (0-0.31); published models 0.18-0.31 |

### The rehearsals

These bodies are tests, not proposals. Skins were not reworked, and contact shapes of trunk, head and tail only roughly.

* **A, joints only**: joint centers of the evidence, feet as today but lowered with the higher toe base; trunk, neck, head, tail and masses as today. `PY W/body_from_evidence.py TREE`.
* **B, as drawn**: also the masses and the places of neck, head and tail. `EVIDENCE=W/evidence_0227 PY W/body_from_evidence.py TREE --masses --thigh=77 --shift=0.0548`. The shift moves the trunk's mass forward and makes up for my coarse volumes, which put the center at 0.068 instead of 0.092 m.
* **C, lighter tail**: B with a tail of 314 kg. Built from the state of 02:20 UTC (`--tail=0.9`); from the frozen copy `--tail=0.947` gives nearly the same (center 0.134 m, 40 of 40).
* **D, legs turned back**: B with `--turn=2`.

| | now | A | B | C | D |
|---|---|---|---|---|---|
| hip height | 1.8995 m | 1.703 | 1.703 | 1.703 | 1.704 |
| total mass | 1,482 kg | 1,482 | 1,280 | 1,246 | 1,280 |
| center of mass ahead of the hips | 0.166 m | 0.164 | 0.092 | 0.137 | 0.089 |
| the same ahead of the first contact points (`support_radius_m`) | 0.077 m | 0.098 | **0.026** | 0.071 | 0.080 |
| gravity stiffness mgh | 26,731 N·m/rad | 24,291 | 19,693 | 19,137 | 19,687 |
| hold torques: hip roll, hip pitch, knee, ankle, toe base (N·m) | 446, 995, -898, 1482, 656 | **-410**, 995, -786, 1398, 809 | - | -364, 713, -826, 1008, 514 | -376, 453, -1013, 1013, 583 |
| `kv` | 6390, 7510, 2970, 964, 313 | 5430, 6420, 2980, 957, 314 | 4800, 5640, 2840, 947, 313 | 4800, 5640, 2840, 947, 313 | 4820, 5640, 2840, 945, 313 |
| doing nothing on Hold, 40 episodes from seed 3042 | 40, 2995.27 ± 1.47 | 40, 2996.88 ± 1.19 | **0** | 40, 2995.81 ± 1.51 | 40, 2996.34 ± 1.34 |
| spawn noise 0.02, of 20 | 17 | 20 | - | 19 | 20 |
| action noise σ 0.15; 0.20, of 20 (at 0.10 all stand) | 19; 4 (`hold.toml` records 16; 3 from another noise stream) | 20; 9 | - | 13; 1 | 17; 2 |
| doing nothing on Recover stays up, of 40; push at 0.75 of the capture velocity | 15 (989 N) | 36 (1,321 N) | 0 (312 N) | 34 (831 N) | 38 (957 N) |
| counted as recovered by the gate's judge with the Compsognathus' limits (5 mm, 0.08 rad, 0.08 m/s); with the same × size | 12; 15 | 23; 36 | - | 31; 34 | 37; 38 |
| the last two rows at 1.0 of the capture velocity | - | 17 (1,761 N); 6; 17 | - | 15 (1,108 N); 12; 15 | 19 (1,276 N); 11; 18 |
| scripted walk, today's constants: speed, highest load | 0.348 m/s, 1.97 body weights | 0.348, 1.98 | - | 0.348, 1.87 | 0.348, 1.71 |
| the same with constants × √r and r | - | 0.330, 1.91 | - | 0.330, 1.83 | 0.330, 1.69 |
| failing tests: own, shared | 0, 0 | 7, 12 | not run | 5, 15 | 5, 16 |

The scaled constants of the walk: PERIOD 0.95, STRIDE 0.315, MEDIAL_STEP 0.007, LIFT 0.055. Turned back by 1° the model also stands in 40 of 40, but stays up in only 17 of 40 Recover episodes; by 3° in 40 and 35. With the masses of an earlier state of the evidence (02:05 UTC; center 0.055 m, in my coarse copy 0.038 m) it lay behind the contact points, and the environment refused to build the Recover stage at all (`E/perturbation.py` L255-256). `W/variants.sh TREE "OPTIONS" …` repeats these trials.

`W/rehearsal_Dside_contact_shapes.png` shows what stays behind when only `build_anatomy.py` changes: the thigh skin hangs below the knee, lip line and nostrils leave the head, the drawn feet stand 34 mm above the ground.

## 1. How the model is made

### 1.1 Files

| File | What it is | Made by |
|---|---|---|
| `A/scripts/build_anatomy.py` (312 lines) | bodies, joints, servos, contact shapes, sensors, keyframe | by hand |
| `A/scripts/surface.py` (555 lines) | 39 skins, drawn ellipsoids, colors, the pigment texture | by hand |
| `A/anatomical/assets/allosaurus_fragilis_anatomical.xml` (414,663 bytes) | the model | `python environments/allosaurus_fragilis/scripts/build_anatomy.py`, < 1 s, standard library only |
| `A/anatomical/assets/textures/hide.png` (154,754 bytes) | the texture | the same command (`surface.py` L29-59, called at L80) |
| `A/data/anatomical_review.jpg` (1500×996), `A/data/footfalls.png` (1713×954) | figures of the old review | **no script**. Committed by hand on 2026-11-21 (`3ee59cc6`) |
| `A/data/reference_validation.json` | recordings of 20 s standing, 30 s and 90 s walking, 40 environment episodes | put together by hand from `audit_motion.py` output. **They show physics r2** (`xml_sha256 d9103872…`), not today's model |

Every hinge reads 0 at home. The standing angles are therefore built into the three leg vectors, and joint limits are angles from the standing pose, not anatomical angles.

### 1.2 `A/scripts/build_anatomy.py`, every constant

| Lines | Constant | What follows from it | Where it comes from |
|---|---|---|---|
| 19-23 | `FEMUR (0.30, -0.015, -0.835)`, `TIBIA (-0.34, -0.035, -0.66)`, `METATARSUS (0.115, -0.01, -0.36)` | joint centers, standing angles, hip height, knee, ankle and toe base at y = 0.235, 0.200 and 0.190 m, track 0.38 m, center of mass, hold torques, `kv`, origins of the leg skin | whole bone lengths of UUVP 6000r (Persons and Currie 2016, table 2), see `test_anatomy.py` L22. Angles: chosen, no note. The comment at L19-20 ("medial offsets take each foot slightly inside its hip") becomes untrue: in the evidence knee and foot stand outside the hip joint |
| 24 | `HIP_Z 1.8995` | pelvis body (L245), keyframe (L298), every skin, `target_standing_z` (`A/base_env.py` L261) | sum of the three z parts + 0.0445. The contact pads reach 0.045 m below the toe base, so they stand 0.5 mm in the floor |
| 30 | `SERVO_SATURATION_RAD 0.1` | `kp` = limit / 0.1 (L90): 95,000, 125,000, 110,000, 85,000, 40,000 N·m/rad; home targets (L292) | found by trial: at 0.17 the statue tips over. Comment L25-29, plant note 28 |
| 54-61 | thigh 139 kg, shin 35, metatarsus 8, foot 5.6; centers and inertias; hip half width 0.25 (L55) | total mass, hold torques, `kv`. With 0.12 the hip roll torque changes its sign | "reconstruction choices" (L243-244). The split is close to the best model of MOR 693 in Bates et al. 2009 (my observation, no note says so) |
| 64-66 | comment with the mass matrix diagonal 107.4, 112.8, 20.0, 2.73, 0.613 kg·m² | text only | calculated, see 1.3 |
| 67-73 | per joint: range, damping, armature, torque limit, `kv` | limits set `kp`, `forcerange`, saturation in training | ranges, damping, armature and limits: by hand on 2026-11-21, no derivation found in the repository. `kv`: calculated, see 1.3 |
| 95-115 | hidden capsules of thigh (r 0.13), shin (r 0.068), metatarsus (r 0.041) | self contact and falls | by hand. They do **not** follow L21-23 |
| 119-127 | pad under the toe bases, ellipsoid at (0.014, 0, -0.002), half axes 0.082, 0.072, 0.043 | floor contact, support polygon, hip height | by hand. `locomote.toml` L108 quotes the 82 mm |
| 128-150 | toe capsules II (0.048, -0.036)-(0.221, -0.141) r 0.030, III (0.058, 0)-(0.295, 0) r 0.031, IV (0.044, 0.038)-(0.204, 0.14) r 0.030; toe sites at their ends | contact, push strength on Recover (support radius), toe skins | by hand |
| 151-153 | inner toe marker (-0.05, -0.10, -0.29) in the metatarsus frame | tests of its height | by hand. Does **not** follow the metatarsus |
| 154-163 | touch sensor box, center (0.105, 0, -0.0445), half axes 0.236, 0.18, 0.085 | all foot loads that a policy and the gates read | must enclose every contact point of the foot. All foot heights here count from the toe base, so they move when it stands higher |
| 171 | time step 2 ms, `implicitfast`, elliptic cone | plant digest | keep |
| 172, 182 | view center (-0.54, 0, 1.38), extent 4.45, camera angles | viewer, visual digest | no note |
| 239-240, 174 | floor, friction 1.10 0.006 0.0005, `solref .012 1` | contact | keep |
| 245-248 | pelvis (trunk and arms) 621 kg at (0.64, 0, 0.025); thorax ellipsoid (0.49, 0, 0.06) half axes 1.05, 0.34, 0.43; pelvic ellipsoid (-0.1, 0, 0.11) half axes 0.53, 0.38, 0.39 | center of mass, falls ("body_contact") | by hand |
| 250 | neck at (1.20, 0, 0.21), 104 kg | no joint: neck and head move with the trunk. No contact shape | by hand |
| 251-253 | head at (0.82, 0, 0.42), 61 kg; ellipsoid (0.40, 0, 0.02) half axes 0.42, 0.115, 0.15; `head_tip` (0.84, 0, 0.025) | falls, telemetry | by hand |
| 254-264 | tail base at (-0.52, 0, 0.15), 233 kg; yaw ±0.16 rad, 9,600 N·m/rad, 490, 4 | passive sway | by hand |
| 265-275 | distal tail at (-1.53, 0, -0.135), 88 kg; yaw ±0.25 rad, 2,500, 175, 1.1 | passive sway | by hand. 88 kg in a skin of 0.048 m³ is 1,849 kg/m³, too heavy for flesh |
| 276-278 | tail capsules r 0.125 and 0.034; `tail_tip` (-2.35, 0, 0.035) | falls, telemetry | by hand. No tail joint pitches |
| 286-293 | `left_hold`, `limits`, home targets | keyframe `ctrl` | see 1.3. `limits` repeats L68-72 |

Inertias are typed in as well (L55-61, L245-265). If a mass changes by the factor m and a length by the factor l, its inertia changes by m·l².

### 1.3 The calculated numbers

* **Hold torques (L288).** Half the weight pushes straight up on each foot, at the x of the whole animal's center of mass and at the y of the toe base joint (±0.19 m). The torque of each joint is then `qfrc_bias - Jᵀf` at the home pose. The comment at L286-287 says the same in words. This gives (445.91355, 995.32260, -898.16436, 1481.98689, 656.235045), the committed digits.
* **Home targets (L292).** Hold torque / `kp`, at most 0.0174 rad.
* **`kv`.** 2·√(`kp`·I) rounded to three figures, I = diagonal of the mass matrix at home, armature included.
* Command: `cd W && . ./env.sh && $PY derive_numbers.py MODEL.xml` (< 1 s). Order after a change: build, derive, type the hold torques and `kv`, build again. `kv` does not depend on the hold torques, and neither depends on `kv`, so one round is enough.
* I recommend to commit this as `A/scripts/solve_preloads.py` with a test, as the Velociraptor has (`environments/velociraptor_mongoliensis/scripts/solve_preloads.py`, 171 lines, and `tests/test_solve_preloads.py`). It would import MuJoCo, so it has to stay apart from `build_anatomy.py`, which uses only the standard library.
* **Settled pose.** Not stored for this animal. After 10 s without action the hips stand at 1.8990 m, the trunk pitches by 0.22° and no joint moves by more than 0.072° (`W/measure_model.py`, `model_measured.json`).

### 1.4 `A/scripts/surface.py`, what follows the skeleton and what does not

| Lines | What | Follows the skeleton? |
|---|---|---|
| 29-59 | pigment texture 512×256 | no size in it |
| 83-101 | colors | no size in it |
| 103-148, 164-232 | ring lofts, smooth skins | L121, L196, L200: texture position from x / 2.65 + 0.41. L121: height minus 1.8. L198: blend from z 1.26 to 1.82. All fitted to hips at 1.9 m |
| 179-187 | crests, muzzle and cheeks carved where x > 1.92, measured from x = 2.02 | **no**: 2.02 = 1.20 + 0.82 from `build_anatomy.py` L250-251. The crest is 0.133 m high at 0.218 m |
| 238-295 | 56 stations of trunk, neck, head and tail: x, half width, belly, back. x from -4.40 to 2.874 | heights are relative to the hips, x and widths are absolute. New values: `body_stations` (36) and `neck_slices` in `skeleton.json`, `sections_skin_upper` in `head.json` |
| 297, 305-306 | origins of the tail bodies (-0.52, 0.15) and (-2.05, 0.015), weight zones around x = -2.05 and -0.52 | **no**: repeats `build_anatomy.py` L254 and L265 |
| 329-352 | eye, nostril, ear, lip line | in the head frame, absolute sizes |
| 380-420 | leg rings: 10 on the thigh, 8 on the shin, 8 on the metatarsus | start at the joints but are absolute. The new knee lies 0.60 m below the hip, so the thigh's last three rings (z -0.66, -0.75, -0.81) would hang below it. Half the thigh's width (0.16 m) is more than the new hip half width (0.12 m). `limb_slices` in `skeleton.json` gives front, rear, inner and outer thickness as shares of each segment |
| 423-446 | inner toe and its claw, metatarsus frame | **no** |
| 447 | drawn pad, half axes 0.082, 0.073, 0.043 | repeats `build_anatomy.py` L124-125 (there 0.072) |
| 448-478 | toes and claws; the rays end at (0.221, -0.141), (0.295, 0), (0.204, 0.14) | repeats `build_anatomy.py` L129-131. Thickness and claws absolute |
| 479-548 | arm, palm, three fingers with claws | pelvis frame, absolute. The arms are skin only: no joint, no mass, no contact shape of their own. The shoulder has to move by (+0.20, 0, -0.40) m |

The drawn body is larger than the contact shapes at the belly, the lower jaw, the crests and the underside of the tail.

### 1.5 Numbers that stand in two places

Change both, or let one read the other.

| Number | Place 1 | Place 2 |
|---|---|---|
| torque limits | `build_anatomy.py` L68-72 | L291 |
| toe ends | `build_anatomy.py` L129-131 | `surface.py` L448 |
| pad under the toe bases | `build_anatomy.py` L124-125 | `surface.py` L447 |
| tail joints | `build_anatomy.py` L254, L265 | `surface.py` L297, L305-306. `T/test_demo_skin.py` fails when they differ |
| head origin | `build_anatomy.py` L250-251 | `surface.py` L179, L182 |
| hip height | `build_anatomy.py` L24 | the three z parts above it; 0.0445 again at L158 and as 0.045 at L133, L147 |
| inner toe | `build_anatomy.py` L152 | `surface.py` L427-442 |
| snout and tail tip | markers, L253 and L278 | first and last station, `surface.py` L239, L294 |
| 1482 kg, 1.9 m, 27 kN·m/rad, the inertias | comments L26-29, L64-66 | plant note 28, `C/hold.toml` L14 |
| 5,800 N = 0.40 body weights | `A/base_env.py` L138 | `C/hold.toml` L14 |

### 1.6 Do the files match the scripts?

* Bytes: `cp -r A/anatomical/assets /tmp/x && python A/scripts/build_anatomy.py && diff -r A/anatomical/assets /tmp/x`. On an untouched clone this gave identical bytes, texture included.
* Test: `pytest environments/allosaurus_fragilis/tests/test_anatomy.py` (1.3 s). `test_rebuilt_geometry_and_pigment_match_packaged_model` (L65-75) rebuilds into a temporary folder and compares texture, skins, body positions and keyframe targets. It does not compare masses, joint ranges, gains or contact shapes. The byte comparison does.
* The pictures and `reference_validation.json` have no such check. The Velociraptor has one now: its motion record must name the present model (commit `eb6eddc1`).

### 1.7 Useful repairs while you are there

1. Compute `HIP_Z`, the tail and head origins in `surface.py`, the toe ends and `limits` from one place each.
2. Place leg capsules, segment masses, leg rings and the inner toe as shares of their bone. `W/body_from_evidence.py` shows the turn and stretch for the masses and capsules.
3. Record in the script which bone, which source and which share of the bone length each joint distance uses, so that nobody mixes up bones and joints again.

## 2. What has to be measured or written again

### 2.1 Rules for the settings

As in the three corrections of 23 December: r = new settled hip height / old settled hip height (1.8990 m).

* lengths × r; speeds, course and terrain extent × √r; stones and dents per square meter ÷ r²
* angles, loads in body weights, counts, times, gains, reward weights: unchanged
* the tracking window follows the new scripted walk; the reward floor is 0.60 × the reward of the new statue
* forces in newtons change with the mass (question 3)

The tables give the example of hips at 1.703 m: r = 0.897, √r = 0.947, 1/r² = 1.24. `cd W && . ./env.sh && $PY scale_settings.py 1.703 --walk 0.330 0.95` prints every setting that follows the size, with file, line, old and new value, for any hip height. It stops when a file no longer holds the value it expects.

### 2.2 Environment and scripted walk

| Place | Now | Do |
|---|---|---|
| `A/base_env.py` L35-39 | noise results of the statue in the docstring | measure again (`W/noise_panel.py`, 10 s per σ and 20 seeds) |
| `A/base_env.py` L65-66 | course 8.0 m, tolerance 0.35 m, line at 7.65 m | keep (question 6). If it changes: `configs/species_manifest.toml` L419, L430, L444, catalog, README, tests in 2.4, website |
| `A/base_env.py` L111-113 | camera distance 10.2, 105°, -9° | look at it; it follows the total length, not the hips. The tail reaches 0.5 m farther back |
| `A/base_env.py` L126 | `healthy_z_range (1.25, 2.35)` | × r: (1.12, 2.11). Keep every pose of the digest harness at least 1 mm away from the limits (`T/test_plant_contract_digest_snapshot.py` L485-504) |
| `A/base_env.py` L128 | `reset_noise_scale 0.005` | with `hold.toml` L9 (question 7) |
| `A/base_env.py` L138 | 5,800 N, 0.40 body weights | 0.40 × the new weight: 5,000 N for 1,280 kg |
| `A/base_env.py` L127, L140-142, L147, L263, L302, L314 | tilt 0.65 rad, pose tolerance 0.10 rad, 1.4 body weights, contact at 0.04 and saturation at 0.25 body weights, posture widths 0.30 rad and 18% of the height | relative, keep |
| `A/anatomical/env.py`, `REWARD_PROBE` | moves the root by `COURSE_LENGTH_M` | nothing |
| `A/scripts/reference_walk.py` L18-24 | PERIOD 1.0, STRIDE 0.35, MEDIAL_STEP 0.008, PRESSURE_FORWARD 0.065, DUTY 0.81, LIFT 0.060, START 1.2 | tune. Start from the scaled constants under the rehearsal table |
| the same, L88-89, 93, 108, 111, 128, 155-157, 168-172, 192-199, 208, 210, 226 | start-up times, corrections of at most 12 mm, gains, load point 45 mm behind the pad's center, 0.65 of the way out along each toe, penalties | 45 mm and 12 mm scale with the foot; the gains worked unchanged on every body that stands |
| `A/scripts/walk_stop_walk.py` L7, L38, L21, L39 | 0.345 m/s, stop at 6.15 s, restart at 10.15 s, seed 57241 | new speed of the walk; check the times against the new stride. On body A the restart falls with today's constants and runs with the scaled ones; on C and D it runs with today's |
| `A/scripts/review_walk.py` L51 | 0.345 | new speed |
| `A/scripts/review_stand.py` L29-37, L45, L75 | the slow creep, lifts and marching that calibrated the stand bars | run again, see `locomote.toml` L108-116 |
| `A/scripts/audit_hold.py` L51-52, L71 | sideways lean 0.08 m, load shares 0.49 and 0.475 | 0.08 m scales with the track |
| `A/scripts/compare_hold.py` | trains policies | not part of this change |

### 2.3 Settings, `C/`

| Place | Now, and how it was derived | Do | Example |
|---|---|---|---|
| `hold.toml` L9 | reset noise 0.005; the statue's basin was narrow (`D/investigations/ALLOSAURUS_HOLD_SERVOS_2026_12.md` L283-304) | question 7 | 0.005 or more |
| L10-20 | weights and their text: 2995.3 of 3,000, 2896.3 at σ 0.10, "both feet at 0.40 BW each (5800 N); the uneven reference keeps 0.76" | weights stay, numbers again; 5,800 N as in `A/base_env.py` L138 | 2996.3 |
| L22-27, L35 | first exploration σ 0.10 (`log_std_init -2.3`), because the statue survives 20/20 there, 16/20 at 0.15 and 3/20 at 0.20 | recipe stays, numbers again | σ 0.15: 13-20, σ 0.20: 1-9 |
| L45-51 | `min_avg_reward 1800` = 0.60 × 2995.3, rounded | 0.60 × new reward | 1798 → 1800 |
| L62-74 | support and load bars, counts, fractions | keep | |
| L75-76 | text: bars checked on the scripted balance of physics r2, cleared by the r3 statue | run again, new text | |
| L77 | `max_window_displacement_m 0.10` | × r | 0.09 |
| L78 | `max_settle_stance_width_change_m 0.050` | × r | 0.045 |
| L79, L82-84 | 1.5 body weights, contact shares, 10° | keep, compare with the new statue (r3: 1.021 at worst) | |
| L87 | backstop text 1347.9 = 0.45 × the reference | new product | 1348.3 |
| L90-95 | `collapse_peak_floor_reference 2995.3` = 2995.27 ± 1.47, 40/40, seeds 3042-3081; six headings 240/240 clean | `zero_action_baseline`, `stance_gate_report --zero-action` | 2996.3 |
| **L96** | `statue_constants_physics_revision 3` | **4** (`T/test_statue_constant_freshness.py`) | 4 |
| `locomote.toml` L38 | cruise 0.35 m/s, "the level-ground reference walk's" | × √r (question 5) | 0.33 |
| L39-40 | speed scales 0.5, which also set tolerance and reward width | × √r | 0.47 |
| L43 | range [0.175, 0.35] | half to full cruise | [0.165, 0.33] |
| L45, L41, L50 | heading 0.26 rad, yaw 0.6 and 0.3 rad/s | keep | |
| L54-65 | text of the matched walk: 0.345 m/s, sway 0.18 m/s, 0.083 and 0.067 m/s, 131 steps, 1.86 a step, quality 0.80, 96%, 20/20, statue 0.004 | roll the panel again (`A/tests/test_locomotion_walk.py` L3-24 says how) | |
| L66 | `tracking_window_s 1.31` = 1.00 s × (0.175/0.345)^-0.4, a whole number of 10 ms steps | new stride and speed in the same rule | 0.95 × (0.165/0.330)^-0.4 = 1.25 |
| L108-116 | stand bars: pad radius 82 mm, creep 0.123-0.126 m, `max_stand_displacement_m 0.08`, 0.97, 0.07 | × r, then run `review_stand.py` | 0.07 |
| L123 | lead swaps "1.72 on r3, 1.58 on r2" | add the new walk's | |
| L126-131 | Froude 0.35² / (9.81 × 1.900) = 0.007; lead swaps 1.84-1.90 | new numbers; the cap 0.05 stays | 0.0065 with 0.33 m/s |
| L134-143 | statue on Locomote 6784.91 ± 2743.77 | `zero_action_baseline --stage 2` | |
| `recover.toml` L8 | pushes at 0.75 of the capture velocity. No calibration file, no derivation in the text. Gate and schedule: `configs/recover_defaults.toml` | question 8; `W/recover_panel.py` | about 1.0 |
| `follow_direction.toml` L9-20 | 25 s, turns of 30°, inherits commands and window | nothing | |
| `stages.toml` | budgets and gates | nothing | |
| `mirror_map.json` | signs and pairs; carries the plant's digests | regenerate, never edit | |
| `behaviors/*.toml`, all 11 | L3 text 0.35 m/s, L12 cruise 0.35, L13-14 scales 0.5 | as in `locomote.toml` | 0.33, 0.47 |
| `behaviors/` combined_mixed_terrain, combined_terrain, follow_direction_difficult_terrain, follow_direction_speed, L16 | `speed_range [0.175, 0.35]` | as above | [0.165, 0.33] |

The nine terrain recipes. (a) = bumps_, depressions_, difficult_ and mixed_terrain, (b) = combined_mixed_terrain and follow_direction_difficult_terrain, (c) = sloped_terrain and terrain_contact, (d) = combined_terrain:

| Setting | Lines (a) | (b) | (c) | (d) | Do | Example |
|---|---|---|---|---|---|---|
| `extent 35.0` | 24 | 28 | 24 | 28 | × √r | 33 |
| `apron_radius 5.5` | 27 | 31 | 27 | 31 | keep while the tail fits (4.93 m behind the hips) | 5.5 |
| `roughness_amplitude 0.015` | 31 | 35 | 31 | 35 | × r | 0.0135 |
| `wavelength_min/max 1.5, 4.0` | 32-33 | 36-37 | 32-33 | 36-37 | × r | 1.35, 3.6 |
| `feature_height 0.035` | 35 | 39 | - | - | × r | 0.031 |
| `feature_radius_min/max 0.7, 1.2` | 36-37 | 40-41 | - | - | × r | 0.63, 1.1 |
| `feature_density 0.25` | 38 | 42 | - | - | ÷ r² | 0.31 |

`course_distance 8.0` is a diagnostic in all 11: L27 follow_direction, L29 follow_direction_speed, L47 sloped_terrain and terrain_contact, L51 bumps_, combined_, depressions_ and mixed_terrain, L52 difficult_terrain, L55 combined_mixed_terrain, L56 follow_direction_difficult_terrain. The raptor's went from 10 to 9. Keep 8.0 here if the course keeps 8 m. Slopes, blend width, heights and episode mix stayed for the raptor.

### 2.4 The animal's own tests, `A/tests/`

All 12 files pass today (82 s together, `W/own.sh TREE LOGDIR`). "Fails" names the rehearsal bodies of part 0 on which a test failed (A joints only, C lighter tail, D legs turned back). I did not run the tests on B, which can not stand.

| Test | Numbers it pins | Fails | Do |
|---|---|---|---|
| `test_anatomy.py` L20-28 | joint distances = 0.880, 0.730, 0.375 ± 2.5%; center of mass 0.05 to 0.375 m ahead of the hips | A, C, D | **replace** with `test_adult_proportions.py`: joint centers, angles, outline and masses with the ranges of the evidence |
| L31-45 | inner toe marker above 0.08 m (L40), eight supports on the floor (L43) | - | place the inner toe as a share of the metatarsus; done so in the rehearsals, it passes |
| L48-62 | visible inner claw above 0.08 m (L56), toe skins 0-10 mm above the floor (L58), pad skin 0-1 mm in it (L62) | A, C, D (toe skins 34 mm above the floor) | the drawn feet must come down with the contact shapes when the toe base stands higher |
| L65-75 | rebuild equals the packaged model | - | rebuild |
| `test_reference_walk.py` L29 | hips above 1.8 m, standing and walking | A, C, D | about 0.95 × the new height |
| L31, L33 | more than 0.20 m in 3 s; less than 0.03 m when standing | - | check |
| L36-51 | speed > 0.25, drift < 0.12, no moment without a loaded foot (L40), each toe > 3.5% of the load, ≥ 9 alternations, inner toe > 0.03 m, slip < 0.025, clearance > 0.02, duty 0.48-0.90 | - | check |
| L68-69, L74-77 | side drift < 0.10, > 0.60 m in 4 s; margin > 0.025, shares 0.45-0.55 | - | check |
| `test_hold_audit.py` L43-44, L54 | returns 2973.3 (floor 2900) and 2685.1 (floor 2600), date; lighter foot < 0.30 | - | measure again |
| `test_hold_review.py` L57-58, L62-63 | return 2381.0 (> 2300); single support pays > 0.8 and > 1.99 | A (0.729) | look first: the one-legged control no longer holds its pose well |
| L71-72 | reward floor 1800 | - | with `hold.toml` L45 |
| L114-129 | scripted walk on Hold has no unsupported step | - | check |
| L79-111 | bars of the old gate (1200) | - | history, keep |
| `test_locomotion_walk.py` L3-24 | docstring with all r2 and r3 numbers of the walk panel | - | rewrite |
| L51 | `REFERENCE_SPEED 0.345` | - | new speed |
| L149-160 | 1.31 s, 131 steps, PERIOD 1.0 | - | new window |
| L163-184 | tolerance share ≥ 0.95, speed ratio 0.99-1.01, quality ≥ 0.78 windowed and ≤ 0.16 per step; fails only `heading_settle` | A, C, D (quality 0.7797, 0.7782, 0.7762) | tune the walk |
| L187-200 | the statue stands and earns < 0.01 | - | check |
| `test_walk_review.py` L52, L56-58, L61-62 | 2.31 s, 2.6-2.8 s, 3.3 s, 3.4-3.6 s, 131 steps | - | new window and walk |
| L71 | 7.65 m | - | with the course |
| `test_stand_review.py` L41, L46-54 | seeds 51000 and 61008; creep > 0.11 m, 4 touchdowns in 29 s | - | with the stand bars |
| `test_command_incentives.py` L21, L24-31, L45-46 | 131 steps; speeds 0.04375 to 0.35 m/s | - | with range and window |
| L66, L78, L84-86 | 0.345 m/s; runs to the end; stop within 0.02 m, support 0.97, restart > 0.20 m/s | A (falls at the restart) | new speed and tuned walk. The scaled constants get through, but stop within 0.022 m |
| `test_reward_accounting.py` L43, L101, L127 | 0.35 m/s, load shares, 0.175 and 0.35 | - | with the range |
| L126 | 15,000 N, just above the weight | - | only with the mass |
| `test_environment.py` L79, L199, L211 | 41 observations, 7.65 m, 8.0 m | - | nothing unless the course changes |
| `test_policy_probes.py`, `test_mirror.py` | noisy seeds that survive, mirror pairs | - | regenerate the mirror map first |

New tests to write, as for the raptor: `test_adult_proportions.py` (317 lines there), `test_solve_preloads.py`, and the later additions: each joint turns about its body's origin, contact shapes have the density of flesh, the motion record names the present model.

### 2.5 Shared tests and recordings, `T/`

**These cases fail in the rehearsals**, with revisions raised and generated files fresh. I ran every shared case whose name holds the animal and five files in full, not the complete suite. The untouched commit passes them all, so the failures come from the change. Logs: `W/logs/base_*` (untouched), `body4_*` (A), `rec_*` (C), `turn_*` (D).

| Test | Why | Do |
|---|---|---|
| `test_plant_saturation_pins.py` L68-82, 2 cases | ten shares of steps at the torque limit under random actions, 0.0227-0.8750, and the time of the fall, 0.528 s | record the new ones. A: hip roll 0.28 and 0.30 (0.22), `r_knee` 0.212 (0.023), `r_mtp` 0.233 (0.178), fall at 0.47 s. C: `r_knee` 0.08, `r_mtp` 0.24. D: `r_mtp` 0.25, fall at 0.37 s |
| `test_mjcf_assets.py` L29; `test_species_catalog.py::test_catalog_derives_current_model_and_stage_facts` L117; `test_gait_morphology.py` L57 | the mass, 1482.2 kg and 14540.38 N (C and D) | new mass and weight |
| `test_demo_skin.py::test_a_pack_changes_the_skin_and_not_the_physics` | `surface.py` L297 still had the old tail joints (C and D). `W/demo_skin_rows.py` measures the gap | passes once `surface.py` has the new ones |
| `test_species_catalog.py::test_catalog_publishes_layered_plant_contract` L210 | revisions (policy 4, physics 3, visual 2) | (5, 4, 3) |
| `test_statue_constant_freshness.py` | `hold.toml` L96 | 4, after measuring |
| `test_task_fingerprint_stage.py`, 4 cases | compares with the committed digest snapshot | write the snapshot |
| `test_none_stage_rollout_golden.py`, 3 cases (hold, recover, historical hold) | recordings of the old plant; `_POLICY_AT_CAPTURE` does not know the new policy interface | new recording, below |
| `test_phase_d_command_plumbing.py`, pilot follow_direction | the same | new recording, below |

**Pinned numbers that move with your choices:**

| Place | Number | Moves with |
|---|---|---|
| `test_species_catalog.py` L369-371 | 1800.0 and its text | reward floor |
| `test_tracking_window.py` L56 | (1.31, 131) | window |
| `test_behavior_env.py` L57; L115-117 | 0.35 m/s; apron 5.5 m holds the tail | cruise; tail |
| `test_command_tracking_gait.py` L1224 | an 8 s roll of the scripted walk passes the whole gait clause for bipeds | the walk; passed in all rehearsals |
| `test_plant_contract_digest_snapshot.py` L85-92, L376-400, L485-504 | how each harness pose ends ("fallen", "body_contact"), ≥ 0.001 from every limit | hip height, `healthy_z_range`. With the old limits, pose "low" ends as "fallen" (now "body_contact") on A and D; the roll falls at step 358 and 356 (now 363) |
| `test_walk_command_mechanism.py` L475-531, L883-887, L1461-1474 | command ranges, ramp, course | cruise, course |
| `test_zero_action_baseline.py` L352-357 | reset noise 0.3 topples seed 3042 at step 359 | body; passed in all rehearsals |
| `test_eval_diagnostics.py` L1783-1785 | action -1 falls at step 36 | body; passed, but the comment ages |
| `test_base_env.py` L1326 | lands after 41-56 steps within 80 | body; passed |
| `test_curriculum_early_stopping.py` L492-507, L1036; `stance_v1_helpers.py` L10 (1200.0) | statue and reward floors | reward; passed |
| `test_heading_free_observation.py` L86, L103; `test_walk_stand_block.py` L108-110; `test_biped_hold_gates.py` L31 | names, the 8 m course, settle times | course |

**Recordings.** Never overwrite the old files: they are records. Follow the pattern of `git show e9f6c797 -m --first-parent -- environments/shared/tests/{none_stage_rollout_golden,test_none_stage_rollout_golden,pilot_rollout_golden,test_phase_d_command_plumbing}.py`.

1. `none_stage_rollout_golden.py` (this animal: L113-119, 206, 213-216, 219, 222, 245, 263, 368, 714, 737-738). Add the path `none_stage_rollout_golden_allosaurus_fragilis_anatomical.json`, a list `ALLOSAURUS_FRAGILIS_SPECS` (hold, recover) and a flag `--allosaurus-fragilis`; enter the list in `SUPERSEDED_CAPTURE_SPECS`, leave it out of `REPLAYED_DIAGNOSTICS_SPECS` and `REPLAYED_RECOVER_SPECS`, and in `build_fixture`'s `current = specs in (…)`. Today's flag `--allosaurus` and its file stay as a record that nothing replays.
2. `test_none_stage_rollout_golden.py` (L67-68, L95-152, L442-458). Load the new file, move the animal from `FIXTURE_OF` to `CURRENT_FIXTURE_OF`, extend the coverage test and the `earlier` list, add a test that the recording holds the new plant with a clean source tree and a standing statue.
3. `pilot_rollout_golden.py`: remove the animal's line of `_POLICY_AT_CAPTURE` (L347-349); `SUPERSEDED_PILOTS` (L156-163) stays. Record with `--pilot allosaurus_fragilis/anatomical/follow_direction --out environments/shared/tests/fixtures/phase_d_pilot_rollout_golden_allosaurus_fragilis_r4.json`. Without a selection the tool overwrites the integrated-yaw recording; its flag `--allosaurus` (L536) writes the old file.
4. `test_phase_d_command_plumbing.py`: register the new file in `RECAPTURED` (L468-472, beside L456-467).

Name the animal without a number that can move (they passed in all rehearsals): the other shared test files of the appendix. If a new `A/scripts/render_review.py` appears, `test_media_tools.py` L16-27 has to list it (as L20 for the raptor), and `test_stage_manifest.py` (L1111-1117) needs an entry if the script holds the string `"walk"`.

### 2.6 Contract and generated files

| File | Written by |
|---|---|
| `configs/plant_versions.toml` L1390-1394 | by hand: physics 3 → 4, policy interface 4 → 5, visual 2 → 3; note 33 after note 32 (L1443). Notes 28 (L1350-1389) and the older ones (L208, 234, 252, 264, 292, 301, 323) stay |
| `configs/plant_manifest.generated.json`, `E/data/plant_manifest.generated.json` | `plant_contract --write` |
| `C/mirror_map.json` | `symmetry --write` |
| `D/SPECIES_CATALOG.md` (L216-247), `README.md` (L130), `media/species.generated.json` | `species_catalog` |
| `configs/digest_snapshot.generated.txt` (113 lines of this animal) | `digest_snapshot --write` |
| `configs/species_manifest.toml` L412-458 | by hand, only if the course changes (L419, L430, L444 name 8 m and 7.65 m) |

### 2.7 Comments in shared code that quote this animal's numbers

`E/curriculum/command_tracking_gate.py` L575 (lead swaps 1.61-2.02, 1.58) and L586 (Froude 0.007), `E/gait/locomotion_metrics.py` L165 (0.09). The other 28 lines of shared code that name the animal carry no measured number.

### 2.8 Documents

| Document | Lines | Do |
|---|---|---|
| `A/README.md` | 26-29 (UUVP 6000r, "within 2%", tail, center of mass), 30-31, 38-40, 64-66 (r2 recordings, 0.344 m/s, 0.049 m), 84-86 (no viewer script), 122-125, 136 (0.175-0.35), 140-142 (8 m, 7.65 m), 150-156 (window, 0.345, 0.80, 3.46-3.48 s, 2.31 s, 2.70 s), 180, 197-199 (files), 203 | rewrite; it is the living text |
| new review `D/reviews/ALLOSAURUS_ADULT_PROPORTIONS_<year>_<month>.md` | | write; headings of the raptor's in 3.4 |
| `D/reviews/ALLOSAURUS_ANATOMICAL_REFERENCE.md` | dated 2026-11-21, r1/r2: 888/743/378 mm, 1.90 m, 7.27 m, walk table | dated note on top that points to the new review. Its two pictures move, see 2.9 |
| `D/reviews/ALLOSAURUS_HOLD_LOCOMOTE.md`, `D/investigations/ALLOSAURUS_HOLD_SERVOS_2026_12.md`, `D/investigations/BIPED_HOLD_2026_12.md` | r2 and r3 results | dated note each |
| `D/reviews/THEROPOD_HOLD_LOCOMOTE.md` | L16 (row: 0.175-0.35, 1.31 s, 8 cm), L50-51 ("the Allosaurus is on physics r3") | dated notes, as L19 and L23 for the others |
| `D/README.md` | 147, 164, 185 | add a line for the new review |
| `D/BEHAVIOR_RECIPES_PLAN.md` | table row L1054, L1067, window list L1083, L1088; sentence list L1543-1554; decision rows up to L1646 | D-D91, its sentence, the row, the window |
| `D/NEXT_STEPS.md` | L1012-1020 (physics r3, "policy interface r3": it is r4 since 18 December; narrow basin), L341, L645, L1959 | update the session plan |
| `D/KNOWN_ISSUES.md` | L80-86 (2.70 s, 3.5 s, 2.31 s: append a dated update as the T. rex has), L1241-1258, L1880-1891 (noise), L1945-1970 (raptor: pushes too weak, the pattern for an entry of your own), L2230-2235, L2749-2752, L2811-2831, L2835-2879 (cites lines of `A/base_env.py`), L2917-2958 (cites the XML's servo lines), L3746-3747, L3956-3967 (cites lines of `hold.toml` and `locomote.toml`) | dated updates where a number or a cited line moved |
| `D/ROADMAP.md` L100 | `heading_settle` | only if the new walk settles in time |
| `CHANGELOG.md` | "Unreleased", "Breaking changes to training and reporting", L12-55 | one bullet in the form of its neighbors |
| `CONTRIBUTING.md` L277 | names `COURSE_LENGTH_M` | nothing |
| notebooks: `notebooks/sb3_training.ipynb` L174 | list of species | nothing |

Dated records take a dated note and are never rewritten (`D/README.md` L189-243). The old changelog entries stay.

### 2.9 Data and pictures

* `A/data/reference_validation.json`: record 20 s standing (8 s of computing), 30 s walking with `--skin-clearance` (11 s), 90 s walking (not timed) and the environment panel (40 standing trials, course trials with seeds 0, 1 and 7) on the final model.
* `A/data/anatomical_review.jpg`, `A/data/footfalls.png` and the film: draw them with a new `A/scripts/render_review.py`. Template: `environments/velociraptor_mongoliensis/scripts/render_review.py` (428 lines; parts `film`, `anatomy`, `details`, `footfalls`).
* The old review shows both pictures (L5 and L33). Move the old ones to `D/reviews/allosaurus_fragilis_2026_11/` and change those two links. New figures go to `D/reviews/allosaurus_fragilis_<year>_<month>/`. The folder needs the full species name (`T/test_retired_species_identifiers.py`).

## 3. How the Velociraptor was changed (#832, 23 to 26 December 2026)

Sources: `git show e9f6c797 -m --first-parent`, `D/reviews/VELOCIRAPTOR_ADULT_PROPORTIONS_2026_12.md`, plant note 31 (`configs/plant_versions.toml` L652-737), decision D-D86 (`D/BEHAVIOR_RECIPES_PLAN.md` L1642), `S/labs/raptor/HANDOFF.md`, `S/maps/velociraptor/MAP.md`.

### 3.1 Order of the commits

| Commit | What |
|---|---|
| `da9e6d9e` | the body: MJCF, limits in `base_env.py`, constants of the walk, `solve_preloads.py`, `test_adult_proportions.py`, `test_solve_preloads.py` |
| `10ad498b` | settings, note 31, revisions, generated files |
| `bde6e58e` | pinned numbers in tests |
| `7230c5ee`, `7966b366` | pilot, Hold and Recover recordings, each on a clean tree and in its own commit |
| `5b92f779`, `36422afb`, `48d9a38a`, `b2210587` | skin from a second branch, generated files again, recordings again |
| `7a7c9f4e`, `1fc8e920`, `1281f734`, `2a7604bb` | `render_review.py`, figures, folder name, turntable and 3D export |
| `6a00d583`, `86670e0e` | documents; old footfalls removed |
| `5a7a6d23` … `f798165c` | corrections, see 3.3 |

The pull request touched 185 files for three animals, 56 of them with the raptor's name in their path. #834 corrected the review once more (`4d5a9df7`).

### 3.2 Scaling

Hips 0.5489 → 0.4419 m settled, r 0.805, √r 0.897. Mass (15 kg), gains, reward weights, times, angles and bars in body weights kept. Cruise 2.1 → 1.88 m/s, scales 2.6 → 2.33, range [1.05, 2.1] → [0.94, 1.88], extent 55 → 50, roughness 0.0075 → 0.006, wavelengths 0.8/2.0 → 0.64/1.6, feature height 0.010 → 0.008, radii 0.45/0.70 → 0.38/0.56, density 0.60 → 0.93, course diagnostic 10 → 9, stand displacement 0.10 → 0.08, window displacement 0.10 → 0.08, stance width change 0.05 → 0.04, healthy height (0.33, 1.09) → (0.27, 0.87), camera 2.3 → 2.2. The reward floor went from 1950 to 2240, but only because the old floor was out of date: the old body already earned 3,728 under the same rewards, the new one 3,733. The window (0.70 → 0.63 s) came from the new walk's own stride. The Triceratops, whose hips rose by 1.6%, kept its commands.

The mass stayed because 15.0 kg lies inside the range of the evidence (review L64). The center of mass was placed inside its range, 21 mm behind the best estimate, because the scripted walk fell with a center only 5 mm farther forward (L88, L127-138). No gain, spring, damping or force limit changed. The joint ranges kept their widths and were centered on the new stance (L115).

### 3.3 Forgotten at first, or a trap

1. 130 of 161 failing tests were only a stale plant manifest. Regenerate it before you read the list of failures.
2. `plant_contract --write` refuses while a revision is not raised, and refuses again when the branch's own manifest already carries the new revision. Put main's manifest back first (commands in 4.4).
3. Order: manifest, mirror map, catalog, digest snapshot, commit, recordings.
4. The recordings demand a committed, clean tree and a flag; without the flag the writers replace old records.
5. Every later edit of the XML, the environment or a setting, comments included, makes the generated files stale and changes the checksum in `reference_validation.json`.
6. A limit of `healthy_z_range` lay too near a pose of the digest harness. `_POSE_REASONS` changed too.
7. The figure folder had a short species name; a new script was missing in `test_media_tools.py`; the string `"walk"` needed an entry in `test_stage_manifest.py`.
8. Shared texts became untrue and were found late: `THEROPOD_HOLD_LOCOMOTE.md`, a docstring in `E/base_env.py` together with its pinned checksum, comments in `test_reward_step_gates.py` and `test_species_catalog.py` (`3a7d392d`).
9. A six-heading test failed with one torch thread (`eb6eddc1`; `test_heading_free_rollouts.py` now sets four).
10. Three checks were added after the reviews (`eb6eddc1`): joints turn about their body's origin, contact shapes have flesh density, the motion record names the present model.
11. Wrong numbers in the review and in commit messages. The messages can not be corrected any more.
12. The pushes of Recover no longer toppled the statue. That was documented (`KNOWN_ISSUES.md` L1945-1970), not repaired.
13. The colors of the turntable were wrong until `keep_ramps` (`E/review_media.py`).
14. `S/venvs/raptor/bin/ruff` never returns. Use `S/labs-venv/bin/ruff`. `trimesh` is in none of the environments; 5.3 says where it lies.

### 3.4 Documents that had to be written

New review with the sections: what was wrong, evidence, scale and pose, what changed, servo gains and stance, standing on the zero action, reference walk, what has not been trained, reproduction, sources. Plant note; decision row and its sentence; row and window in the recipes plan; dated notes in the older reviews; index line; NEXT_STEPS; KNOWN_ISSUES; ROADMAP; species README; changelog bullet; small lines in CONTRIBUTING, README, TRAIN_DIRECTION_AND_TERRAIN and TRAINING_ARTIFACT_PRESENTATION.

### 3.5 What is different here

| | Velociraptor | Allosaurus |
|---|---|---|
| trained policy | a certified Hold run was lost | none published; old checkpoints are refused all the same |
| JAX/MJX variant | none | none. The backend was removed (D-D17); no MJX file or test exists for this animal |
| source of the model | XML edited by hand, skin by its own script | skeleton **and** skin from one generator: one XML, so one owner of it at a time. Merge the two scripts, never the XML |
| preloads, damping | `solve_preloads.py` | typed in, see 1.3 |
| servos | since long | since physics r3 (14 December); all r2 numbers are from torque motors |
| test of lengths | none before | `test_anatomy.py` demands whole bones |
| recordings and pictures | from the last plant | from physics r2, no script |
| Recover pushes | 1.2 of the capture velocity | 0.75, no derivation written down |
| Locomote collapse floor | yes | none, on purpose (`locomote.toml` L134-143) |
| course | none | 8 m course with its own success event |
| scale | small animal, 15 kg | life size, 1.5 t: contact and time constants stay as they are, but check the landing loads |

## 4. Rules of the repository and the commands

### 4.1 Rules

* **Plant contract** (`D/PLANT_CONTRACT.md` L55-116). Physics, policy interface and visual each have a counter in `configs/plant_versions.toml`; a changed fingerprint without a raised counter is refused. Each change gets a numbered note. MuJoCo must be 3.10.0.
* **Decisions** (`D/BEHAVIOR_RECIPES_PLAN.md` §6.2). The maintainer decides. The session that writes the pull request takes the next free number, now **D-D91**, and adds a row and a sentence. Numbers never change and rows only grow by a dated amendment. The rows D-D85 to D-D90 are the pattern: what the test holds, that later changes start from new evidence, that the mass stays, how lengths and speeds scale, that every checkpoint is retired.
* **One pull request** carries model, counters, generated files, snapshot, mirror map, tests, texts (`CONTRIBUTING.md` L496-536). The website comes in a second one after the merge (L143-165).
* **Changelog**: one bullet under "Unreleased", "Breaking changes to training and reporting".
* **Documents** (`D/README.md` L189-243): dated files get notes only; every link must resolve (`T/test_documentation_links.py`); a landing is written only by the next pull request in two places (`T/test_landing_records.py`). In practice no landing after #705 has a row (question 12).
* **Shared files with pinned checksums** (`T/test_assemble_recovery_profile.py` L33): `E/base_env.py`, `E/episode_outcome.py`, `E/gait/events.py`, `E/perturbation.py`, `E/recovery_evaluation.py`, `E/curriculum/recovery_gate.py`, `E/scripts/calibrate_recovery.py`, and the Compsognathus files. Do not touch them, comments included. If you must, pin the new checksum with a dated reason.
* **File size**: 500 kB per added file (`.pre-commit-config.yaml`). The XML is at 405 KiB, so a finer skin has little room. Review pictures of 686 and 995 kB of the Keuppia had to become WebP.
* **Packaging**: `pyproject.toml` L92 ships `assets/textures/*.png`, L98 `data/*.json.gz`. A second texture is included, another file type is not.
* **Style**: ruff 0.17.7, mypy 2.4.1, no retired species or stage names in Python strings.

### 4.2 CI (`.github/workflows/python-ci.yml`)

ruff, format, mypy, notebook cells; plant contract with baseline, catalog, digest snapshot, wheel; tests on Python 3.11 to 3.13 split in shared and species; SB3 integration; coverage of 70%; a Windows and a Colab job.

### 4.3 Commands and times

From the repository root. `PY` = `S/venvs/stego/bin/python` on this machine. `W/env.sh` sets it, one thread, EGL and the paths.

| Command | Writes | Time |
|---|---|---|
| `PY environments/allosaurus_fragilis/scripts/build_anatomy.py` | XML, `textures/hide.png` | < 1 s |
| `PY W/derive_numbers.py MODEL.xml` | hold torques and `kv`, on screen | < 1 s |
| `PY W/measure_model.py --xml MODEL.xml --out FILE.json` | 279 quantities | 1.2 s |
| `PY W/render_views.py --xml MODEL.xml --prefix NAME` | side, top, front, with joints and contact shapes | 2.5 s |
| `PY W/compare_evidence.py [FILE.json]` | model beside the evidence as Markdown tables, on screen | < 1 s |
| `PY W/scale_settings.py 1.703 --walk 0.330 0.95` | every setting that follows the size, on screen | < 1 s |
| `PYTHONPATH=TREE PY W/body_from_evidence.py TREE [--masses --thigh=77 --shift=0.0548 --turn=2 --tail=0.947]` | a rehearsal body in TREE, a clean clone of your own | 1.5 s |
| `W/variants.sh TREE "OPTIONS" …` | builds each variant and tests doing nothing on Hold and Recover, on screen | 30-45 s each |
| `PYTHONPATH=TREE PY W/digest_part.py` | how each pose of the digest harness ends, this animal only, on screen; the full snapshot takes over 3 minutes | 2.5 s |
| `PYTHONPATH=TREE PY W/demo_skin_rows.py` | whether the skin follows the tail joints, on screen | 1 s |
| `PY W/check_references.py`, `PY W/sort_files.py` | check the line references of this map; sort the 166 files again, on screen | < 1 s |
| `PYTHONPATH=TREE PY W/statue_panel.py hold 40`, or `recover 40 perturbation_capture_velocity_multiple=1.0` | survival, reward, push, on screen | 8-23 s |
| `PYTHONPATH=TREE PY W/recover_panel.py 0.75` (the multiple) | how often doing nothing counts as recovered, judged by the repository's own code under four sets of limits, on screen | 17-20 s |
| `PYTHONPATH=TREE PY W/noise_panel.py 20 0.10 0.15 0.20` | survival under action noise | 10 s per σ |
| `PYTHONPATH=TREE PY W/walk_scaled.py PERIOD=0.95 STRIDE=0.315 MEDIAL_STEP=0.007 LIFT=0.055` | audit of the walk with other constants | 6 s |
| `PY -m environments.allosaurus_fragilis.scripts.audit_motion --mode stand --seconds 20` | JSON on screen | 8 s |
| the same, `--mode walk --seconds 30 --warmup 3 --skin-clearance` | JSON on screen | 11 s |
| `PY -m environments.shared.scripts.zero_action_baseline --model-id allosaurus_fragilis anatomical --episodes 40 --seed 3042` | statue on Hold | 62 s (earlier) |
| the same with `--stage 2` | statue on Locomote | 89 s (earlier) |
| `PY -m environments.shared.scripts.stance_gate_report --species allosaurus_fragilis --embodiment anatomical --zero-action --seed 3042` | six-heading certificate | 452 s (earlier) |
| `PY -m environments.shared.plant_contract --check` | nothing; exit 2 when stale | 17.5 s |
| `… plant_contract --write` | both manifests | 16-18 s |
| `… plant_contract --check --baseline FILE` | nothing; checks raised counters | 18 s |
| `PY -m environments.shared.symmetry --write --species allosaurus_fragilis --embodiment anatomical` | `C/mirror_map.json` | 1 s |
| `… symmetry --check` | nothing | 5 s |
| `PY -m environments.shared.species_catalog` (`--check`) | catalog, README table, `media/species.generated.json` | 1.3 s each |
| `PY -m environments.shared.harnesses.digest_snapshot --block-optional-backends --write` | `configs/digest_snapshot.generated.txt` | 207 s (earlier; up to 8 min beside other jobs) |
| the same with `--check` | nothing | 253-267 s (earlier) |
| `PYTHONPATH=. PY environments/shared/tests/none_stage_rollout_golden.py --allosaurus-fragilis --write` (new flag) | the Hold and Recover recording | 17 s (earlier) |
| `PYTHONPATH=. PY environments/shared/tests/pilot_rollout_golden.py --pilot … --out …` | the pilot recording | 5-11 s (earlier) |
| `W/own.sh TREE LOGDIR` | runs the 12 own test files | 82 s |
| `PY -m pytest T/test_species_catalog.py` | | 28 s |
| `PY -m pytest T/test_plant_contract_{manifest,layers,heading_free}.py T/test_mjcf_assets.py T/test_gait_morphology.py` | | 85 s |
| all shared tests with this animal, `-k "allosaurus or Allosaurus or ALLOSAURUS"`, 73 files | | 55-85 s in five groups; the two files among them that train for a few steps take 49 s more (`W/test_groups.sh TREE NAME`, `W/runk.sh`) |
| `PY -m pytest T/test_documentation_links.py T/test_landing_records.py T/test_retired_species_identifiers.py T/test_media_tools.py T/test_schedule_budget_coherence.py T/test_package_data.py` | | about 9 s |
| `S/labs-venv/bin/ruff check --no-cache environments/ examples/ tools/ notebook_support/ notebooks/ .github/scripts/ conftest.py`, then `ruff format --check` with the same folders | | 0.2 s each |
| `mypy environments/ examples/ tools/ notebook_support/ .github/scripts/ conftest.py --ignore-missing-imports` | | 172 s (earlier) |

Not run by me: the digest snapshot, mypy, the certificate at six headings, the complete test suite, any film or turntable.

### 4.4 The trap with the manifest

```bash
git fetch origin main
git show origin/main:configs/plant_manifest.generated.json > configs/plant_manifest.generated.json
python -m environments.shared.plant_contract --write
git show origin/main:configs/plant_manifest.generated.json > /tmp/base.json
python -m environments.shared.plant_contract --check --baseline /tmp/base.json
python -m environments.shared.symmetry --write --species allosaurus_fragilis --embodiment anatomical
python -m environments.shared.symmetry --check
python -m environments.shared.species_catalog
python -m environments.shared.harnesses.digest_snapshot --block-optional-backends --write
git diff configs/digest_snapshot.generated.txt   # only lines of this animal may move
```

In the rehearsal exactly these files moved: `C/mirror_map.json`, both manifests, `D/SPECIES_CATALOG.md`, `media/species.generated.json` (and the snapshot, which I did not write).

## 5. The website, `/home/user/website`

### 5.1 Text

| Place | What it says |
|---|---|
| `docs/models/allosaurus_fragilis/anatomical.mdx` L18 | **"thigh, shin and central metatarsal follow proportions measured…"**: the error in words |
| L16, L22 | description; film and poster |
| L24 | walk: 0.35 m/s, steps of 17.5 cm, clearance 6.2 cm, 54 landings, track 42 cm; on r3 0.34 m/s and 4.9 cm |
| L26, L28 | footfalls figure ("just below 1.2 body weights"; on r3 the walk peaks at 1.97); center of mass 9 cm inside the support; link to the old review |
| L32, L34 | training text: 0.175-0.35 m/s, 0.26 rad, 30 s, 8 m, 1.31 s, 0.345, 0.80, 0.14-0.16, 3.5 s, 2.31 s, "physics r3, measured 2026-12-14" |
| L38, L44-51 | status, commands |
| `docs/fossil-record/allosaurus_fragilis.md` L10, L16-17 | **880/730/375 mm and 888/743/378 mm, UUVP 6000**; references |
| `docs/training/hyperparameters.md` L139, L283-284, L381-382 | tracking quality 0.13-0.34 per step; fails `heading_settle` |
| `docs/training/recipes.md` L80; `docs/training/mirror-symmetry.md` L51; `docs/api/overview.md` L31, 226, 229; `docs/intro.md` L21, 42 | names; "fail `heading_settle`" |
| `src/components/AnimalPage/interpretation.ts` L48-66; `src/data/animals.ts` L15-18 | texts without numbers, paths of film and card |
| `src/data/modelDimensions.generated.json` L2-6 | 7.274 × 2.831 × 0.980 m |
| `src/data/species.generated.json` | copy of the catalog |
| `static/img/animals/SOURCES.md` L5 | where card, film and 3D model come from: rewrite like the raptor's entry |
| `README.md` L25-37, L41-55 | table of data sources; only if a new figure is added |
| `CHANGELOG.md` "Unreleased", "Changed" | one line, like "The *Keuppia* has a corrected body, with new pictures, a new 3D model and new measurements." |

`src/data/lifeSize.ts` has no entry, because the model is life size. Keep it so.

### 5.2 Pictures, films, 3D

`docs/models/allosaurus_fragilis/img/footfalls.png`; in `static/`: `img/animals/allosaurus_fragilis-anatomical.webp` (1500×750), `img/posters/allosaurus_fragilis_anatomical_reference_walk.jpg` (1200×768), `videos/allosaurus_fragilis_anatomical_reference_walk.mp4` (1200×768, 25 fps, 12 s), `models/allosaurus_fragilis-anatomical.glb` (94,568 bytes), `videos/turntables/allosaurus_fragilis-anatomical.mp4`, `…-dark.mp4` and `….webp`.

### 5.3 How they are made

| What | Command | Note |
|---|---|---|
| catalog, footfalls figure, `labs-data.json` | in `WEB/`: `node scripts/pull-labs-data.mjs --from FOLDER` (`--check`: 0.2 s) | copies from a **commit** of the main repository, so after the merge. The list `FILES` (L26 for this figure) takes the figure from `A/data/footfalls.png`; the other corrected animals use `D/reviews/<species>_2026_12/` |
| turntables | in the main repository: `python -m tools.render_turntables allosaurus_fragilis-anatomical --site /home/user/website` | 196 s (earlier). Needs ffmpeg, which is here. `--site` is needed, because the default is a folder beside the checkout |
| the still card | the same command, but **only for names in the tuple `wide` inside `render()`** of `tools/render_turntables.py` | add `"allosaurus_fragilis-anatomical"`, else the old animal stays on the card |
| 3D model, dimensions | `PYTHONPATH=.:S/maps/nanaimoteuthis/pytools PY -m tools.export_specimens allosaurus_fragilis-anatomical --site /home/user/website --gltfpack S/npm/node_modules/.bin/gltfpack` | 1.3 s. The two paths hold `trimesh` 4.10.0 and `gltfpack` 1.3. I ran it on the present model into a folder of my own: the file is identical, byte for byte, to the published one, and so are the dimensions |
| film, poster | the new `A/scripts/render_review.py film --site …` | no script exists today |

### 5.4 Tests of the website

`tests/specimen_models.test.mjs` L55 (length 7.27 ± 10%), the table of rebuilt animals (add this one, ± 1%), GLB against `modelDimensions` within 1 mm; `tests/animal_interpretation.test.mjs` L22, L60-76; `tests/animal_images.test.mjs` (files exist); `tests/data_scripts.test.mjs` L63 (path of the footfalls); `tests/built/linked_from_labs.test.mjs` L8 (film path). The six files take 1.8 s (`node --test`). No test reads the numbers in the prose. All checks: `npx tsc --noEmit`, `npm test`, `npm run build`, `npm run test:a11y`.

## 6. Steps, questions, risks

### 6.1 Steps

| # | Step | Order, and what can run beside it |
|---|---|---|
| 0 | Freeze the evidence: joint centers, angles, outline, masses, center of mass, each with a range. The lead answers questions 1 to 6 | before anything is typed |
| 1 | Skeleton in `build_anatomy.py` (L19-24, 54-61, 68-72, 95-163, 245-278, 288): build, derive, type hold torques and `kv`, build again. Check: `support_radius_m` in Recover's push record (`env.perturbation_manifest()`) is 0.055 m or more, better 0.07; doing nothing stands 40/40 on Hold, joints settle within 0.1°, eight supports carry load | one owner of the XML |
| 2 | Skins in `surface.py`: stations, rings, head, arms, drawn feet | beside step 1 by a second person. Skins carry no mass and no contact. Merge the scripts, then build |
| 3 | `test_adult_proportions.py` in place of `test_anatomy.py` L20-28; `solve_preloads.py` with its test | beside steps 1 and 2 |
| 4 | `healthy_z_range`; constants of the scripted walk, with stop and restart | after step 1 |
| 5 | Measure: statue on Hold and Locomote, six headings, action and spawn noise, Recover at several multiples, walk panel, creep, saturation pins | after step 1, all at once; what uses the walk after step 4 |
| 6 | Settings and their texts: `hold.toml`, `locomote.toml`, `recover.toml`, 11 behaviors | after step 5 |
| 7 | Pinned numbers in tests (2.4, 2.5) | beside step 6 |
| 8 | Note 33, counters 4/5/3, then the commands of 4.4 | after steps 2, 4 and 6. The snapshot takes over 3 minutes |
| 9 | Commit. Then the two recordings on the clean tree, in a commit of their own | after steps 7 and 8 |
| 10 | `render_review.py`, figures, `reference_validation.json`, the name in `render_turntables.py`, old pictures moved | the script beside steps 4 to 8, the pictures after step 8 |
| 11 | Documents (2.8), decision D-D91, changelog | drafts beside everything, numbers last |
| 12 | All checks of 4.3 on the final commit, then the pull request | last |
| 13 | After the merge: website pull request with data, media, page texts and tests of part 5 | texts can be drafted beside step 11 |

A later change of the body, the environment or a setting, even in a comment, sends you back to step 8.

### 6.2 Questions for the lead

`movement.json` lists 14 differences between our model and the evidence (`contradictions_of_the_main_project_model`; `W/compare_evidence.py` prints them). This change covers the proportions: width of the hips, lengths of the leg, one animal for body and legs, weights, tail. It leaves out the natural walk (speed, stride, narrow track, swing of the joints) and the missing joints. Each of those needs a new task or a new action space.

1. **Evidence.** When is it frozen? Tail, mass and center of mass changed while I worked. All joint centers are marked "estimated".
2. **Balance.** Turn the legs back by 2° or lighten the tail by 40 kg? As drawn the model falls. I recommend the legs: 1° stands but is weak against pushes (17 of 40), 2° gives 38 of 40, 3° gives 35.
3. **Mass.** 1,280 kg or keep 1,482.2 kg? I recommend the new value. In the 1.37 m³ of the evidence the old one means 1,082 kg/m³, denser than muscle (1,060). Two arguments for keeping it: it lies inside the range of 1,000-1,700 kg, and the earlier corrections kept theirs. A new mass changes few places: `T/test_mjcf_assets.py` L29, `T/test_species_catalog.py` L117, `T/test_gait_morphology.py` L57, `A/base_env.py` L138, `A/tests/test_reward_accounting.py` L126 and the comments in 1.5. The shares of the parts must change in any case: today one thigh has 139 kg, and the thin end of the tail 88 kg in 0.048 m³.
4. **Joint limits** count from the standing pose. The Velociraptor kept their widths, centered on the new stance. Here that gives hip -19 to 69°, knee bend 19 to 112°, ankle bend 3 to 101°, toe base 49 to 157°. The evidence allows -40 to 83, 5 to 135, 5 to 118 and 75 to 190. Only the toe base does not fit: a natural walk needs up to 164° there, and below about 73° the bones stop it. Move that range up?
5. **Speeds.** Scale by √r to about 0.165-0.33 m/s, or keep 0.175-0.35? The walk ran at both. The natural 1.33 m/s (0.95-1.6) would be a task of its own.
6. **Course.** Keep 8 m? I recommend yes. It is no gate criterion, and at 0.33 m/s the 7.65 m take 23 s of the 30 s. A change touches manifest, catalog, website and many tests.
7. **Reset noise.** Stay at 0.005, or use the wider basin of the new body? With 0.02, 19 or 20 of 20 stood.
8. **Recover.** Raise the pushes to about 1.0 of the capture velocity, or keep 0.75 and document the weakness as for the Velociraptor? At 1.0 doing nothing recovers in at most 18 of 40, under every set of limits that I tried, so the gate is in reach. At 0.75 it is in reach only with narrow limits.
9. **Landing loads.** The scripted walk lands with 1.97 body weights today and with 1.7 to 1.9 on the new bodies. The published text still says 1.19, from physics r2. Accept?
10. **Skin.** New tables in `surface.py`, or a lighter copy of the sculpture from `mesozoic-skins`? The limit is 500 kB per file, and the generator and its test use only the standard library.
11. **Pictures.** Folder named by the month of the work? Keep the old film's address on the website?
12. **Landing rows** of #832 and #834 are missing in `CONSOLIDATION_PLAN_2026_09.md` and the changelog. Does the rule still hold?
13. May `solve_preloads.py` be added?
14. **Structure.** Neck, head and arms have no joints, the tail does not pitch, the hip has no turn about the thigh's own axis, the ankle no twist, and one hinge moves all toes although their bases stand at different heights. The evidence gives the missing joints great weight. I assume that they stay out: they would change observations and actions.

### 6.3 Risks

1. The evidence is still being written. Every example in this map moves with it.
2. A center of mass too near the feet's first contact points makes the model fall. The rule in `movement.json` (toe base 0.02 to 0.15 m behind the center) is too loose for this model: it fell with 0.03 to 0.05 m and stood from 0.07 m on. The Velociraptor's walk failed over 5 mm.
3. Files made from `skeleton.json` before 02:27 UTC may carry the limbs twice as heavy: `weight.parts_kg` held both sides under names like `thigh_each`.
4. With hip joints 0.24 m apart the hip roll torque changes its sign and the leg skins meet at the midline.
5. The Recover gate may be out of reach if the pushes stay at 0.75 (point 8 of part 0). Nobody knows before a Hold is certified.
6. A straight walk is not enough as a test. On body A today's constants fell at the restart after a stop.
7. Numbers that stand in two places (1.5) go wrong silently. Only the toe skins, the pad and the tail joints are covered by tests.
8. The skin's tables are absolute. They do not follow new joints.
9. Old recordings, figures and film show physics r2 and could be taken for current ones.
10. Generated files go stale with each late edit, comments included. The order in 4.4 matters, and the manifest needs main's version first.
11. Two people who edit one generated XML get conflicts that can not be merged by hand.
12. Pinned checksums of shared files break with a changed comment.
13. A finer skin can pass 500 kB.
14. The website's prose is not tested. Numbers there stay old unless someone goes through 5.1.
15. `KNOWN_ISSUES.md` cites line numbers of `base_env.py`, `hold.toml`, `locomote.toml` and the XML, which move.

## Appendix: the 166 files

156 tracked files name the animal in their text, 10 more only in their path. `W/sort_files.py` makes this list from the repository and fails when a file is missing or sorted twice.

* **Change by hand in any case** (44): `A/README.md`; `A/base_env.py`; `A/scripts/{build_anatomy, reference_walk, review_walk, surface, walk_stop_walk}.py`; `A/tests/{test_anatomy, test_command_incentives, test_hold_audit, test_hold_review, test_locomotion_walk, test_reference_walk, test_reward_accounting, test_walk_review}.py`; `C/behaviors/{bumps_terrain, combined_mixed_terrain, combined_terrain, depressions_terrain, difficult_terrain, follow_direction, follow_direction_difficult_terrain, follow_direction_speed, mixed_terrain, sloped_terrain, terrain_contact}.toml`; `C/{hold, locomote, recover}.toml`; `CHANGELOG.md`; `D/{BEHAVIOR_RECIPES_PLAN, KNOWN_ISSUES, NEXT_STEPS, README}.md`; `E/curriculum/command_tracking_gate.py`; `T/{none_stage_rollout_golden, pilot_rollout_golden, test_behavior_env, test_none_stage_rollout_golden, test_phase_d_command_plumbing, test_plant_saturation_pins, test_species_catalog, test_tracking_window}.py`; `configs/plant_versions.toml`.
* **Change with the mass** (2): `T/{test_gait_morphology, test_mjcf_assets}.py`.
* **Change only if the course changes** (6): `A/tests/test_environment.py`; `T/{test_heading_free_observation, test_kinematic_measurements, test_walk_command_mechanism, test_walk_stand_block}.py`; `configs/species_manifest.toml`.
* **Measure again; change if a number or its comment no longer holds** (14): `A/scripts/{audit_hold, review_stand}.py`; `A/tests/{test_policy_probes, test_stand_review}.py`; `D/ROADMAP.md`; `E/gait/locomotion_metrics.py`; `T/{stance_v1_helpers, test_base_env, test_biped_hold_gates, test_command_tracking_gait, test_curriculum_early_stopping, test_eval_diagnostics, test_plant_contract_digest_snapshot, test_zero_action_baseline}.py`.
* **Needs an entry if `render_review.py` holds the string `"walk"`** (1): `T/test_stage_manifest.py`.
* **Regenerate, never edit** (12): `A/anatomical/assets/allosaurus_fragilis_anatomical.xml`; `A/anatomical/assets/textures/hide.png`; `A/data/anatomical_review.jpg`; `A/data/footfalls.png`; `A/data/reference_validation.json`; `C/mirror_map.json`; `D/SPECIES_CATALOG.md`; `E/data/plant_manifest.generated.json`; `README.md`; `configs/digest_snapshot.generated.txt`; `configs/plant_manifest.generated.json`; `media/species.generated.json`.
* **Records: a dated note at most** (20): `D/{CONSOLIDATION_PLAN_2026_09, GAIT_QUALITY_PLAN_2026_09, TRICERATOPS_ROBOT_PORT_2026_11}.md`; `D/investigations/{ALLOSAURUS_HOLD_SERVOS_2026_12, BIPED_HOLD_2026_12}.md`; `D/investigations/stance_2026_10/audit/literature/out/access_log.json`; `D/investigations/stance_2026_10/literature/research_notes/trex_foot_anatomy_posture.md`; `D/investigations/stance_2026_10/literature/trex_foot_and_standing_balance.md`; `D/investigations/trex_rl/verification.md`; `D/reviews/{ALLOSAURUS_ANATOMICAL_REFERENCE, ALLOSAURUS_HOLD_LOCOMOTE, SB3_NOTEBOOK_REVIEW_2026_11, THEROPOD_HOLD_LOCOMOTE}.md`; `T/fixtures/{none_stage_rollout_golden, none_stage_rollout_golden_allosaurus_anatomical, none_stage_rollout_golden_diagnostics, none_stage_rollout_golden_recover, phase_d_pilot_rollout_golden, phase_d_pilot_rollout_golden_allosaurus_anatomical, phase_d_pilot_rollout_golden_integrated_yaw}.json`.
* **Names only, nothing to do** (67): `.github/workflows/python-ci.yml`; `A/__init__.py`; `A/anatomical/{__init__, env}.py`; `A/scripts/{__init__, audit_motion, compare_hold, review_incentives}.py`; `A/tests/{__init__, test_mirror}.py`; `C/{follow_direction, stages}.toml`; `CONTRIBUTING.md`; `D/{DRIVE_LAYOUT, PLANT_CONTRACT, RESULT_BUNDLES, SPECIES_NAMING, TRAINING_ARTIFACT_PRESENTATION}.md`; `E/{base_env, behavior_env, result_schema, species_config, visualization}.py`; `E/harnesses/digest_snapshot.py`; `E/reporting/{csv_output, stance_report}.py`; `E/result_bundle/evidence.py`; `E/scripts/{warm_start_noise_scan, zero_action_baseline}.py`; `T/{heading_free_helpers, result_bundle_helpers, test_backfill_gate_verdict, test_behavior_checkpoint, test_behavior_rename_r3, test_cli, test_curriculum_manager, test_curriculum_policy_probe, test_demo_skin, test_drive_summary_notebook, test_evaluation, test_gait_pad_telemetry, test_gait_posture_telemetry, test_gait_recorder, test_metrics, test_observation_noise, test_phase_c_interface, test_plant_contract_heading_free, test_plant_contract_layers, test_plant_contract_manifest, test_publish_cell, test_recovery_hold, test_recovery_run_reference, test_reward_functions, test_run_index, test_species_integration, test_species_names, test_species_registry, test_stance_diagnostics, test_stance_gate, test_stance_heading_probe, test_symmetry, test_training_history, test_visualization, test_warm_start_noise_scan}.py`; `configs/triceratops_horridus/robot/locomote.toml`; `notebooks/sb3_training.ipynb`; `pyproject.toml`.

Files that do not name the animal but change too: `tools/render_turntables.py` (the tuple `wide`, L306) and `T/test_media_tools.py` (L16-27, if `render_review.py` is written). `T/test_statue_constant_freshness.py` and `T/test_task_fingerprint_stage.py` fail until the settings and the snapshot are renewed; they need no edit.

New files: `A/scripts/{solve_preloads, render_review}.py`, `A/tests/{test_adult_proportions, test_solve_preloads}.py`, two recordings in `T/fixtures/`, the review in `D/reviews/` with its folder of figures.
