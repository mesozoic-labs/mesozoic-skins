# Allosaurus fragilis: the correction of the training model and its decisions

S = /tmp/claude-0/s/175075497205/scratchpad. Map: `S/next/allosaurus_main_map.md` ("the map"). Evidence: `S/evidence/allosaurus/{MODEL_COMPARISON.md,BRIEF.md,evidence.json}` ("the evidence", checked by a second reader).
A = environments/allosaurus_fragilis, C = configs/allosaurus_fragilis/anatomical, T = environments/shared/tests, D = docs, W = S/labs/allo_map (tools of the map; `. W/env.sh` first). If a number here differs from evidence.json, evidence.json wins and you say so in your report.

**Ready numbers for this model:** `evidence.json`, block `recommendation.training_model_tables`, and the tables "Proposed numbers" in MODEL_COMPARISON.md. The checker ran them: `S/evidence/allosaurus/work_check/model_try/{build_anatomy.py,surface.py}` are copies of the two generators with these numbers.
The coordinator repeated it in the project's own environment (private copy, `S/labs/allo_balance`): **doing nothing stands in 40 of 40 trials on Hold** (reward 2994.24 +- 1.73, largest tilt 0.019 rad), stays up in 34 of 40 on Recover at 0.75 of the capture velocity, support radius 0.0987 m, total 1,228.8 kg.

## What is known
One real animal sets the sizes: **USNM 4734**, Garden Park, Colorado, the reference specimen (neotype) of the species since ICZN Opinion 2486 (2023), nearly grown. Its own bones: skull without the front of the lower jaw, most of neck and back, hips, both legs, shoulder blades, right hand (Gilmore 1920).
Scaled from other animals of the species: front of the lower jaw, ribs, most of the tail, claws of toes II to IV. Flesh, pose and weight are estimates; the outline of the flesh follows a drawing of the sister species A. jimmadseni. No skin of A. fragilis is known.
The present model took its legs from another animal (UUVP 6000) and used **whole bones as distances between joints**; the 880 mm of that femur were moreover measured along its outer curve. A test in the repository demanded this error.

## What is wrong (62 of 134 compared quantities are clearly off; full list in MODEL_COMPARISON.md)
| proportion | now | evidence [range] |
|---|---|---|
| hip to knee | 0.887 m | 0.670 [0.655-0.695] |
| knee to ankle; ankle to base of the middle toe | 0.743; 0.378 m | 0.737 [0.715-0.750]; 0.365 [0.350-0.375]: fine |
| height of the hip joints; base of the middle toe above the ground | 1.90; 0.045 m | 1.703 [1.63-1.79]; 0.075 [0.065-0.085] |
| hip joints apart | 0.50 m | 0.24 [0.22-0.27] |
| trunk, greatest width; depth | 0.95; 1.07 m | 0.624 [0.54-0.76]; 1.086 (fine) |
| back above, belly below the hip joints | 0.61; 0.51 m | 0.383; 0.707 (the pubic boot) |
| hips to base of the neck; its height above the hips | 1.20; 0.21 m | 1.495 [1.45-1.54]; 0.088 |
| head from the neck joint to the snout; its width | 0.854; 0.382 m | 0.637 [0.61-0.66]; 0.314 |
| snout to eye; mouth line | 0.77; 0.83 m | 0.49; 0.39 |
| shoulder joint | 0.145 m above the hips, 1.10 m ahead | 0.28 m below them, 1.31 m ahead |
| upper arm; forearm; hand with claw II | 0.526; 0.294; 0.269 m | 0.272; 0.248; 0.421 |
| first tail joint behind the hips; tail width there | 0.52; 0.70 m | 0.29; 0.37 (twice as deep as wide) |
| metatarsus, thickness in the middle | 0.084 x 0.082 m | 0.122 x 0.156 (three bones side by side are 0.118 wide) |
| weight of a thigh; of the head | 139; 61 kg | 79; 42 |

## Decisions (final unless a measurement shows that one is impossible)
1. **The evidence is frozen** (state of 04:38 UTC on 28 December).
2. **One place for shared numbers.** `S/labs/allo/proportions.py` becomes `A/scripts/proportions.py`. Both generators read joint places, tail and head origins, toe ends, pad and hip height from it, with the same two ways of importing as `surface` today (as a package and as a script; standard library only).
   The torque limits stand once. Leg capsules, segment masses and inner toe may stay typed in, but beside them stands which share of which segment they are.
3. **Balance:** in the home pose the whole leg is turned back by 1.76 degrees about the hip joint with the foot flat (thigh 23.2 degrees forward, shank 26.8 back, metatarsus 11.2 forward; all inside the ranges 15-32, 18-30, 8-20). `proportions.py` holds this pose. Say in the texts that the pose of the evidence is 25, 25 and 13 degrees and why the model differs:
   as drawn it would stand on its heel pads without reserve.
4. **Mass:** the new body, 1,228.8 kg (range 1,000 to 1,700), split as in the table of masses. The old 1,482 kg would make this narrower body denser than flesh. The arms' mass belongs to the trunk. Make the body exactly symmetric (the trial's trunk is off by 0.1 mm to one side, which gives 0.5 N m of roll).
5. **Joint ranges** (they are also the span of the actions, so wider is not better: a wider range makes every random action larger). Keep the old widths where they lie inside the evidence, change what the bones forbid. Counted from the home pose, left leg:
   hip roll **-0.20 to 0.42** (right leg mirrored; more than 5 degrees inward of straight down the thigh meets the pubic boot), hip pitch **-0.76 to 0.76**, knee **-0.55 to 1.08**, ankle **-1.10 to 0.57**, base of the toes **-0.46 to 1.10** (the old range bent the toes up farther than the bones allow, 47 degrees; the new one holds the 164 degrees that a
   natural walk needs. Changed by the lead on 28 December from 1.44 after a measurement: the lopsided span made symmetric noise push the toes down; Hold with noise 0.20 to the end: old body 14 of 100, 1.44 3 of 100, 1.10 25 of 100). The evidence allows more at hip, knee and ankle (thigh 40 back to 83 forward, knee 45 to 175, ankle 62 to 175 degrees inside angle): name it in the review. If the scripted walk or the balance is worse with these ranges, report the measurements before you choose others.
6. **Servos:** torque limits times 0.7055 = 6700, 8800, 7800, 6000, 2800 N m, because weight times height of the center of mass fell by that factor (about 26.7 to 18.9 kN m/rad): the servos stay as strong against the body as before. `kp` = limit / 0.1 as now, `kv` critical by the rule in the file, holding torques solved, springs of the tail scaled so that they swing as before (10900 / 555, 3630 / 254).
   Joint damping and armature stay. **`A/scripts/solve_preloads.py`** computes holding torques and `kv` from the model, after the Velociraptor's script, with a test; nothing typed in from elsewhere.
7. **First toe:** the claw tip 41 mm above the ground, as the joints of the evidence give it (40 to 120 mm can be defended). The tests that ask for more than 80 mm become a range of 30 to 120 mm with the reason. If the walk's test (above 30 mm on every step) fails, raise the toe as little as needed inside the range and say so.
8. **Size of the task:** lengths times r, speeds and distances of terrain times the square root of r, as in the earlier corrections (part 2.1 of the map; r = new settled hip height / 1.8990). Cruise 0.33 m/s, range 0.165 to 0.33, unless your walk says otherwise. The course stays 8 m, reset noise stays 0.005 (measure the wider basin and write it down), the reward weights and all bars in
   body weights stay. The force of 5,800 N becomes 0.40 of the new weight.
9. **Recover:** the push has to test the new body as hard as it tested the old one. Today doing nothing stays up in 15 of 40 trials at 0.75 of the capture velocity; on the new body in 34, and then even a policy that never fails can hardly pass the gate. Measure 0.75, 0.9, 1.0, 1.1, 1.2 and take the round value at which doing nothing stays up about as often as before
   (12 to 18 of 40; expected 1.0, the value of the Triceratops, the Brachiosaurus and the Dibothrosuchus). Write the reason and the table into `recover.toml` and KNOWN_ISSUES. The posture limits that decide "recovered" still wait for a certified Hold: say so.
10. **The scripted walk** keeps its character (slow, safe steps). Start from the constants of the map (PERIOD 0.95, STRIDE 0.315, MEDIAL_STEP 0.007, LIFT 0.055). It has to run, stop and start again. A living Allosaurus of this size walked at about 1.33 m/s with strides of 2.0 m (tracks): that is a matter of motion, name it as an open point in the review and the README and do not change it here.
    The landing loads of today's walk are 1.97 body weights, not the 1.2 that some texts still say (measured on physics r2): texts get the new measurement.
11. **Not changed, and named in the texts:** neck, head and arms have no joints, the tail does not pitch, the hip does not turn about the thigh's own axis, the toes of a foot move together. Hands and feet point as in the evidence as far as the model has the parts.
12. **Skin:** new tables in `surface.py` from the evidence (stations, rings, places on the head, arm, hand, claws). The trial's skin is only a start: its arms and fingers end open, its upper arm is a loose sausage, its mouth line looks like a smile and stands proud of the snout, eye and nostril are flat ovals, the thigh sits on the flank like a shell. The finished skin has to look at least as good as
    the present one and like an Allosaurus. See "The look".
13. **Counters:** physics 3 to 4, policy interface 4 to 5, visual 2 to 3. Plant note **33**. Decision **D-D91**. Every checkpoint of the old body is refused; none was published.
14. **Pictures and records** come from scripts: a new `A/scripts/render_review.py` after the Velociraptor's. New figures in `D/reviews/allosaurus_fragilis_2026_12/`, the old two pictures move to `D/reviews/allosaurus_fragilis_2026_11/`. The film on the website keeps its address.
15. **Landing rows:** the rule in `D/README.md` says that the next pull request writes the landing of the last one. If the document still says so, add the rows of 832 and 834 as it asks; if the practice has ended, change nothing and tell the coordinator.
16. The new review is `D/reviews/ALLOSAURUS_ADULT_PROPORTIONS_2026_12.md`.

## The look (for the skin)
- Side, top and front views within 10 mm of the stations and rings, areas within 5 percent; the outline is smooth between stations. The high narrow back and the deep keel of the belly at the pubic boot, the tail root twice as deep as wide.
- **Head** (`training_model_tables.head_features...`, `recommendation.head`, `recommendation.face`): a long narrow wedge, 0.637 m from the neck joint, a nose that rises by 14.5 degrees, two separate low crests before the eyes, leaning 11 to 20 degrees outward, each a rough blade that runs forward into the ridge of the nose (not two cat ears),
  the eye under and behind the crest in a real socket with an upper lid, the nostril at the front corner of its opening, deep cheeks behind, the lower jaw a separate form with its own edge. The mouth line is a fine dark groove that lies in the skin and follows the edge of the upper jaw: it runs back nearly level, dips under the longest teeth and rises to a corner 26 mm behind the last tooth.
  No smile. No teeth needed (the lips cover them with the mouth shut).
- **Arms:** shoulder 0.28 m below the hip joints, elbow 94 degrees, palms facing each other, three fingers, the thumb with the largest claw (140 mm with horn). The upper arm lies against the chest and grows out of it; no open ends, no gap, no loose shell.
- **Thigh:** a high flat muscle that grows out of the hip and tail and merges with the flank; the knee is a knee; calf high on the shank; a metatarsus as wide as its three bones; pads under the toes, claws with their real length, first toe short and free.
- The texture and the colors stay in the style of today (sand and olive with dark bars, pale belly, dark claws). Shift the pattern with the new hips (lines 121, 198, 201), so that thighs and arms are not pale patches.
- The generated XML stays below 480 kB, the generator stays standard library only and rebuilds the same bytes every time.

## Acceptance (the body)
- Every proportion of the table above inside its range, measured from the compiled model. All 134 rows of the comparison measured again; what stays outside a range is named with its reason (walk, limits).
- Doing nothing: 40 of 40 on Hold, joints settle within 0.1 degrees, all eight supports carry load, support radius at least 0.055 m. The certificate at six headings. No sideways drift.
- The scripted walk passes its tests with stop and restart, no weaker bar.
- Every contact shape inside or at the skin, none with a density below 700 or above 1,150 kg/m3 for its body part, no self contact at rest or during the walk that was not there before.
- Left and right are mirror images in the model file.
- Pictures from left, right, top, front, three-quarter view, and close views of head, hands, feet and the root of the thigh, looked at.

## Stages
1. **Body** (main tree): `proportions.py`, `build_anatomy.py`, `solve_preloads.py`, `healthy_z_range`, camera, constants of the walk, `test_adult_proportions.py` and the tests of the animal that the body moves. **Skin** (tree allo-skin), at the same time: `surface.py` with its own test.
2. **Join and settings** (main tree): merge the skin's branch, build, measure, settings, pinned numbers in tests, note 33, counters, generated files, recordings.
3. Reviews and corrections of the body. The coordinator looks at it.
4. **Pictures, texts, website.** Then reviews, corrections, final check.
