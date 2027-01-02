# Handoff: the training model of Allosaurus fragilis (paused 28 December 2026, 06:01 UTC)

S = /tmp/claude-0/s/175075497205/scratchpad. Rules: `S/labs/COMMON_3.md`. Decisions: `S/labs/allosaurus.md`. This note only says how far two parts of stage 1 had come when they were stopped. Neither had reported; the state is read from their files and records.

## Part "body" (tree /home/user/mesozoic-labs/proportions)
- Done: commit 2d63eae5, `environments/allosaurus_fragilis/scripts/proportions.py` with the joint places, the same as in `evidence.json`. Nobody reads the file yet. `build_anatomy.py`, settings and tests are unchanged.
- The old body was measured again with the tools of the map (`body/measure_all.sh TREE NAME`, results `body/logs/base_*`), and the numbers equal those of the map: doing nothing stands in 40 of 40 trials on Hold (reward 2995.27 +- 1.47) and in 15 of 40 on Recover at 0.75 of the capture velocity;
  noise 0.10 / 0.15 / 0.20: 20, 19 and 4 of 20 reach the end; reset noise 0.02: 17 of 20. Compare the new body with these.
- **Contact shapes** are the first piece of design work. Mass over volume of the shapes today, kg/m3: pelvis 639 (830 where two overlap), head 2,010, tail 3,038 and 10,696, thigh 3,326, shank 3,934, metatarsus 4,870. The trial of the evidence is no better (head 2,134, tail 3,800 and 11,080, thigh 2,526, shank 3,119, metatarsus 2,390); the neck has no shape in either.
  Wanted: 700 to 1,150 for every part, inside or at the skin. So the shapes have to follow the flesh much more closely, or be more than one per part.
- The names of today's contact shapes appear nowhere but in the animal's own generator, so shapes may be added. Contact shapes made of meshes are already in use (Triceratops 18, Compsognathus 8); contract and mirror map handle them (the mirror map compares the points of both meshes).
- `body/shapes/flesh.py` holds the flesh of the evidence as functions: 0.710 m3 for the trunk from x = -0.29 to 1.497 m, 0.331 for the tail (0.240 in front of the second tail joint, 0.091 behind it), 0.089 for the neck up to x = 2.21.
- `body/shapes/partition.py` finds the fewest convex pieces, with ends only at stations of the evidence and rings of 16 points. Within 10 mm of the flesh (`body/logs/partition.txt`):

  | part | ends of the pieces, x in m | kg/m3 |
  |---|---|---|
  | trunk | -0.29, 0.64, 1.12, 1.33, 1.497 | 747 |
  | tail, first segment | -1.787, -1.25, -0.95, -0.64, -0.29 | 1,124 |
  | tail, second segment | -4.929, -2.95, -1.787 | 1,101 |
  | neck | 1.497, 1.60, 2.07, 2.21 | 1,002 |

  Head, thighs, shanks, metatarsus and feet were not tried. Meshes or more capsules and ellipsoids: not decided.
- Next: decide the shapes, then `build_anatomy.py`, `solve_preloads.py`, `healthy_z_range`, camera, constants of the walk, `test_adult_proportions.py`, the animal's other tests.

## Part "skin" (tree /home/user/mesozoic-labs/allo-skin, branch work-allosaurus-skin at daf4bb43, nothing committed)
- The tree holds two files that are not to be committed: the trial's `build_anatomy.py` as a stand-in for the skeleton, and a copy of `proportions.py`. `surface.py` there is still the old one.
- `skin/render.py` draws fixed views of any model file; the pictures of the old model and of the trial are in `skin/pics`. `skin/head_table.py` lays the head cuts of the evidence out along lines that keep their meaning from cut to cut (edge of the roof, sides, lip or cheek edge, lower jaw, throat).
- `skin/draft_surface.py` is the beginning of the new `surface.py`, 178 lines, never run: the tables BODY (43 stations), SKULL_CUTS (33 cuts of the head) and LEG_CUTS (27). Its plan: one hide from the tail tip to the snout; legs and arms are lofts of their own that rise out of the flank through a smooth maximum, so that their rims lie in the skin of the body;
  only the left half is written down and mirrored; standard library only. Missing: every function, arms, hands, toes, claws, crests, eyes, nostrils, mouth line, texture, the test.
  In BODY the height of the widest place jumps from 1.653 to 1.495 m between x = 0.14 and 0.28 (so it stands in the evidence). The sculptor saw a ledge on the lower flank there: smooth it.

## Part "body", second builder (28 December 2026, from 14:50 UTC)
- **proportions.py, two additions, no number changed** (15:40 UTC): `LEG_SQUARENESS = 2.1` with the form of a leg cut (each quarter |a|^2.1 + |b|^2.1 = 1, as `limb_slices.section_shape` of the evidence says), and `station(x)`, the cut of the body at any x between two rows of `STATIONS`.
- **proportions.py, two numbers changed** (18:45 UTC, after the finished skin of commit 9e942cc9 was laid over the contact shapes in a scratch copy): both concern only contact shapes, `surface.py` does not read them.
  `TOES[3]` radius 0.035 -> **0.030**: toe III is 60 mm wide and 62 mm high at its claw joint in the evidence (`toes_and_fingers_flesh`), so a capsule 70 mm thick stood 15.7 mm out of its tip.
  `HEEL_PAD` half axes (0.064, 0.071, 0.040) -> **(0.060, 0.0625, 0.040)**: the flesh of the heel is 125 mm wide in the evidence; the 142 mm of the table for the model are the width of the loaded print, and that pad stood 13.3 mm out of the outer rear of the heel. Places, lengths of the toes, sole and points of support are the same.

## Part "skin", second builder (28 December 2026, finished 17:25 UTC; tree /home/user/mesozoic-labs/allo-skin, branch work-allosaurus-skin)
This part replaces the older part "skin" above.
- **Committed:** 13 commits on daf4bb43, from e5a00590 to 9e942cc9. They change two files only: `environments/allosaurus_fragilis/scripts/surface.py` (written anew) and `environments/allosaurus_fragilis/tests/test_skin.py` (new, 21 tests). `proportions.py` needed no addition from me.
  The changed `build_anatomy.py` (old stand-in for the skeleton) and the copy of `proportions.py` in that tree are not committed on purpose. Leave them out.
- **How to join, in the main tree:** `git merge work-allosaurus-skin`. Only `surface.py` conflicts, because 7b24ae03 had fitted the old skin to the new joints. Take mine whole: `git checkout --theirs environments/allosaurus_fragilis/scripts/surface.py`. Then `python -m environments.allosaurus_fragilis.scripts.build_anatomy`.
  With the skeleton of a19e37e9 this gives 471,170 bytes of XML (sha256 905287513c07...) and 221,422 bytes of `hide.png` (61543c5af584...). Both lie ready for comparison in `skin/last`. After that come the generated files in the order of 4.4 of the map.
- **Tested in a scratch copy of that joined state** (`skin/merged`, main tree at a19e37e9): test_anatomy, test_adult_proportions, test_skin and the shared test_demo_skin: 136 of 136 pass. All tests of the animal: 148 pass, 6 fail. The same six fail with the same messages without my skin, so they are open work of the body:
  three because the plant manifest is stale (test_mirror 1, test_reward_accounting 2), and three about the walk: test_locomotion_walk `..._declares_the_stride_at_half_cruise...` (0.95 against 1.0) and `..._clears_the_tracking_bars...` (speed ratio 0.958, wanted 0.99), test_walk_review `test_late_acquisition...` (2.49 s, wanted 2.6 to 2.8).
  In the skin's own tree 20 of the 21 skin tests pass. The bending test fails there only because the stand-in skeleton still has the old hip range of +-1.04.
- **The skin changes no physics.** Joined model with and without it: every field of masses, joints, motors, sensors and contact is equal. Different are only skins, materials, texture and the twelve visible shapes without contact (eyelids, eyes, pupils, nostrils, ears, sole cushions).
- **Names:** 33 skins instead of 39. Gone: `brachium`, `antebrachium`, `manus`, `gape` (each left and right). New: `l_forelimb_hide`, `r_forelimb_hide`. The roots of toes and fingers belong to the hide of leg and arm; the skins of the digits begin at the first crease. Materials `fold` and `toe` are gone, `orbit` and `sole` have new colors.
  Outside `surface.py` and the XML only `data/reference_validation.json` holds names of old skins: record it anew with `audit_motion --skin-clearance`.
- **Measured, old packaged model against new:** snout to tail tip 7.274 / 7.812 m; greatest width 0.980 / 0.733 m; hips above the ground 1.899 / 1.703 m; neck joint to snout 0.854 / 0.638 m; cuts of tail, trunk and neck within 10 mm and 5 percent 0 / 34 of 34 (farthest 7.9 mm); cuts of the leg 0 / 13 of 13 (farthest 8.1 mm).
  Lowest point of the skin standing: 3.1 / 1.0 mm above the ground. Claw of the first toe: 110.4 / 42.4 mm above it. In the steady walk (20 s, first 3 s left out) the lowest point is 6.3 / 3.9 mm below the floor. In the first 4 s after the start it is 9.5 mm; there the contact shapes themselves sink 10.5 mm (old walk 6.3 mm).
- **Contact shapes against the skin:** most lie 2 to 5 mm inside. Farthest outside: head 5.5 mm (front of the jaw), thigh 5.3, neck 4.2, second tail part 3.9, metatarsus 2.7, shin 2.4 mm, the others at most 1.8. test_skin.py allows 8. If a contact shape changes, run test_skin.py again.
- **Size:** 8,830 bytes are left up to 480,000. The wish of 450 kB is not met: the contact meshes take 35.6 kB (planned 25), the hide 203 kB, both legs 102 kB, both arms 43 kB. If the skeleton needs more, rows of the hide in the tail are a first place to save (not tried); test_skin.py shows at once if a cut suffers.
- **How sure:** no cut of the flesh is measured on a fossil. Skull, flesh, pads and the places of eye, nostril and ear are estimated; lids, lips, pupil, the size of nostril and ear, horn of the crest and claws, and all pigment are chosen. test_skin.py names the sources. Two titles of my commits (0bdb119e, ba6fb078) say "measured" where "taken from the evidence" would be right; do not copy that word into texts.
- **Known small flaws:** a crease line where the skins of digits begin; slightly angular outlines at elbow and ankle; at the far end of the hip's range a small step below the lifted thigh and a visible color edge to the flank; folds under the sole with fully bent toes; inside the bent knee short edges open from 10 to 46 mm. The flaws of the bent joints do not show in the walk, which bends them far less.
  Small dark combs in close pictures (palm, corner of the mouth, rear of the thigh) are the renderer's shadow map: they are gone with shadows off.
- **Export:** the usual 70 percent of the triangles keep crest, mouth line and eyes (tried in scratch only: 162 kB, with all triangles 190 kB).
- **Pictures** in `skin/pics`: `v12_body, v12_front, v12_head, v12_face, v12_arm, v12_hand, v12_leg, v12_foot` (last version), `b11_*` (every joint at both ends), `walk_side, walk_rear, walk_front` (one stride), `old_*` (old model).
- **Tools** in `skin`: `all.sh` builds, looks for faults, joins with the main tree in scratch and tests; `render.py`, `bend.py`, `close.py` draw; `t/oldnew.py OLD.xml NEW.xml` compares two models; `t/both.sh` runs all tests of the animal with and without the skin; `t/clearance.py TREE walk` gives the height over the floor.

## Stage "settings" (2 January 2027; main tree, commits b272c6d1 to 541675ad on top of 54afeb64)

Base of every comparison: 0fe7c0fd ("old", physics r3), as a clean copy in `settings/main_tree`. "New" is physics r4. Both were run with the same scripts on the same day unless a row says otherwise.
Every command starts with `. S/labs/allo/settings/env.sh`, which sets the short names N (= `S/labs/allo/settings`), W (= `S/labs/allo_map`), R (the tree), MAIN (the copy) and PY. New: `cd $R; $PY ...`. Old: `cd $MAIN; PYTHONPATH=$MAIN $PY ...`. Logs: `N/logs`.

### Numbers for the texts
| quantity | old, r3 | new, r4 | command, log |
|---|---|---|---|
| snout to tail tip along x | 7.274 m | 7.812 m | `measure_model.py --out F`, `compare_all.py F new all`; joined_rows_all.txt (old: MODEL_COMPARISON.md) |
| greatest width, over the thighs; greatest width of the trunk | 0.980; 0.947 m | 0.733; 0.674 m | same |
| highest point of the standing animal | 2.830 m | 2.277 m | same |
| hip joints above the ground, home pose; settled | 1.8995; 1.8989 m | 1.7033; 1.7031 m | `note_numbers.py`; `settle.py` |
| hip to knee; knee to ankle; ankle to base of the middle toe (joint centers) | 0.887; 0.743; 0.378 m | 0.670; 0.737; 0.365 m | `note_numbers.py`; numbers_new.txt, numbers_old.txt |
| hip joints apart; bases of the middle toes apart | 0.500; 0.380 m | 0.240; 0.380 m | same |
| thigh, shank, metatarsus from vertical in side view, home pose | 19.8; 27.3; 17.7 deg | 23.3; 26.8; 11.2 deg | same |
| hips to neck base along the body; neck; head from its joint to the snout; hips to the first tail joint along the body | 1.200; 0.921; 0.854; 0.520 m | 1.495; 0.817; 0.638; 0.290 m | `compare_all.py`, `note_numbers.py` |
| claw tip of the first toe above the ground, standing | 0.115 m | 0.050 m | `note_numbers.py` (site); the skin's claw reaches down to 42 mm (part "skin") |
| rear pad of the foot, half sizes | 82 x 72 x 43 mm | 60 x 62.5 x 40 mm | the two XML files |
| whole mass | 1,482.2 kg | 1,228.8 kg | `note_numbers.py` |
| trunk with arms; neck; head; whole tail; one leg | 621; 104; 61; 321; 187.6 kg | 508.6; 85.4; 42.4; 356.4; 118.0 kg | same |
| one thigh; shank; metatarsus; toes | 139; 35; 8; 5.6 kg | 78.9; 27.5; 7.5; 4.1 kg | same |
| center of mass ahead of the hips; below them; above the ground | 0.166; 0.061; 1.838 m | 0.081; 0.139; 1.564 m | same |
| torque limits hip roll, hip pitch, knee, ankle, toes | 9,500 / 12,500 / 11,000 / 8,500 / 4,000 N m | 6,700 / 8,800 / 7,800 / 6,000 / 2,800 N m | same |
| kv of the same servos | 6,390 / 7,510 / 2,970 / 964 / 313 | 3,970 / 4,660 / 2,270 / 756 / 249 N m s/rad | same |
| springs and damping of the two tail joints | 9,600, 490; 2,500, 175 | 10,900, 555; 3,630, 254 | same |
| range of hip roll about home | -21.8 to 21.8 deg | -11.5 to 24.1 deg | same |
| range of hip pitch; knee | +-43.5; -31.5 to 61.9 deg | the same | same |
| range of ankle; toes | -63.0 to 34.4; +-54.4 deg | -63.0 to 32.7; -26.4 to 63.0 deg | same |
| rows of the evidence's comparison: fit / off / clearly wrong, of 134 | 53 / 19 / 62 | 122 / 12 / 0 | `compare_all.py`; joined_rows_.txt (old: MODEL_COMPARISON.md) |
| statue without noise, 3 to 20 s: largest joint offset; pelvis pitch | 0.140; 0.345 deg | 0.077; 0.279 deg | `settle.py` |
| the same after 20 s: joint offset; drift | 0.100 deg; 8.1 mm | 0.034 deg; 2.9 mm | `settle.py` |
| distance of the center of mass from the nearest edge of the feet, home pose ("support radius") | 77 mm | 99 mm | `push.py` |
| weight times height of the center of mass | 26.7 kN m | 18.9 kN m | `settle.py` |
| largest floor load, standing | 1.000 body weights | 1.000 | `audit_motion --mode stand --seconds 20`; audit_stand20.json, audit_stand20_old.json |
| Hold, doing nothing, 40 episodes of 10 s, seeds 3042-3081, heading 0 | 2995.06 +- 1.53, 40/40 | 2996.14 +- 1.29, 40/40 | `-m environments.shared.scripts.zero_action_baseline` stage 1; zero_hold_*.txt |
| the same before main charged for the work | 2995.27 +- 1.47 | - | record of 14 December |
| Hold's work charge per episode, weight 40: doing nothing; noise 0.05; noise 0.10 | -0.208; -5.27; -14.12 | -0.185; -4.47; -11.59 | `work_charge.py 40 0 0.05 0.10`; work_*.txt |
| weight times home height, which the charge divides by | 27,619.5 J | 20,532.5 J | same |
| Hold certificate, doing nothing, six headings | 40/40 at every heading, 240/240, lower bound 0.9278, 2995.1 at each | 40/40 at every heading, 240/240, lower bound 0.9278, 2996.1 at each | `-m environments.shared.scripts.stance_gate_report ... --zero-action --seed 3042`; certificate_old.txt, certificate_new.txt |
| the certificate's worst values: drift in the window; settle peak; lighter foot | 9.0 mm (limit 100); 1.021 body weights (1.5); 0.4996 (0.40) | 18.4 mm (limit 90); 1.008 body weights (1.5); 0.498 (0.40) | same, heading 0 |
| its median drift in the window | 5.5 mm | 7.7 mm | same |
| Locomote, doing nothing, 40 episodes of 30 s | 6784.91 +- 2743.77, 40/40 up | 6785.92 +- 2747.15, 40/40 up | `zero_action_baseline --stage 2`; zero_loco_*.txt |
| white action noise 0.05 on Hold, 20 seeds: to the end / clean / reward / settle peak | 20 / 20 / 2978.5 / 1.43 | 20 / 20 / 2983.6 / 1.37 | `clean_noise.py 20 0.05 0 0.05 0.1 0.15 0.2`; clean_*.txt |
| noise 0.10 | 20 / 0 / 2883.8 / 2.29 | 20 / 0 / 2904.9 / 2.16 | same |
| noise 0.15 | 18 / 0 / 2555.0 / 3.67 | 19 / 0 / 2659.5 / 3.15 | same |
| noise 0.20 | 3 / 0 / 1403.3 / 4.31 | 3 / 0 / 1348.0 / 4.07 | same |
| starting noise 0.005 (the setting), 40 seeds: stays up / reward | 40 / 2995.06 | 40 / 2996.14 | `basin.sh` (`W/statue_panel.py hold 40 reset_noise_scale=...`); basin.txt |
| 0.010 | 40 / 2991.59 | 40 / 2993.29 | same |
| 0.015 | 36 / 2852.71 | 40 / 2990.06 | same |
| 0.020 | 34 / 2717.86 | 40 / 2986.39 | same |
| 0.030 | 16 / 1824.48 | 38 / 2869.41 | same |
| scripted walk, 30 s without the first 3 s: speed | 0.348 m/s | 0.333 m/s | `audit_motion --mode walk --seconds 30 --warmup 3 --skin-clearance`; audit_walk30.json, audit_walk30_old.json |
| stride; time of a stride; share of it on the ground | 0.350 m; 1.00 s; 0.78 | 0.317 m; 0.95 s; 0.80 | same |
| lines of the feet apart; hips up and down | 0.425 m; 6.1 mm | 0.429 m; 4.5 mm | same |
| **largest landing load** | **1.97 body weights** | **1.66 body weights** | same |
| both feet on the ground; a foot lifted by (median) | 0.57 of the time; 49 mm | 0.60; 43 and 45 mm | same |
| loaded soles slide, mean; 95th percentile | 0.0109; 0.0213 m/s | 0.0157; 0.0174 m/s | same |
| drift to the side over the distance | 4 mm on 9.4 m | 49 mm on 9.0 m | same |
| lowest point of the skin while walking | 6.5 mm below the floor | 3.9 mm below | same |
| walk panel of Locomote, 20 cruise seeds: time in tolerance; speed ratio; tracking reward of 2.5 | see locomote.toml on main; 1.86 | 0.962; 1.001; 1.88 | `panel_full.py`; panel_new.txt, and `review_walk --compare-original-stand`; review_walk/matched.json |
| **walk, stop for 4 s, walk on, 5 seeds** | **2/5 reach 30 s, three fall at 14.0 s, 3.8 s after the restart** | **5/5 reach 30 s**; 4.8 to 5.0 mm of drift while stopped, both feet loaded; 0.320 m/s after the restart | `walk_stop_walk --mode switch --seeds 3042 3043 3044 3045 3046`; walk_stop_walk_old.txt, walk_stop_walk.txt |
| stand review, 3 and 10 starts: a push, a correction, four small steps pass; creep, single lifts, marching are refused | four small steps 13/13, single lifts 0/13 (only these two were run again on r3) | as intended in every one of 13 starts each | `review_stand`, `stand_rows.py FILE`; review_stand.jsonl, review_stand_old_boundary.jsonl |
| its way in the window: four small steps; creep | 0.062 to 0.066 m (limit 0.08); 0.123 to 0.126 m (older record) | 0.059 to 0.063 m (limit 0.07); 0.125 to 0.130 m | same |
| front view of the replays: camera distance; share of the height that the animal fills | 10.2 m; 0.323 | 8.0 m; 0.327 | `framing.py allosaurus_fragilis` |
| default and side view: distance; share of the width (side) | 10.2 m; 0.649 | 10.9 m; 0.651 | same |

### Recover (three pushes of 0.20 s in 10 s, 40 seeds 3042-3081; `recover_panel.py 40 0.75 0.9 1.0 1.1 1.2`; recover_*.txt)
"Recovers" is judged with the Compsognathus' posture limits, lengths scaled by the height of the pelvis (35 mm, 0.08 rad, 0.21 m/s; old body 39 mm, 0.08 rad, 0.22 m/s). The gate can only be passed while zero action and the fixed brace each recover in at most 26 of the 40 (`ceiling.py`, main's own evaluation).

| multiple | force | zero action stays up (brace) | recovers (brace) | can a perfect policy pass? |
|---|---|---|---|---|
| old 0.75 | 989 N | 15 (14) | 15 (14) | yes |
| 0.75 | 1,140 N | 36 (36) | 36 (36) | no |
| 0.9 | 1,367 N | 28 (27) | 28 (27) | no |
| 1.0 | 1,519 N | 23 (23) | 22 (22) | yes |
| **1.1** | **1,671 N, 334 N s** | **14 (13)** | **14 (13)** | **yes** |
| 1.2 | 1,823 N | 11 (11) | 10 (10) | yes |

- On 200 seeds zero action stays up in 50% (old, 0.75), 62% (1.0) and 44% (1.1): recover_old_200.txt, recover_new_200.txt.
- The brief expected 1.0. 23 of 40 lies outside its window of 12 to 18, so **1.1** is set. The reason and the table stand in recover.toml. The entry in KNOWN_ISSUES belongs to the texts: copy it from there.
- The limits that decide "recovered" have to come from a certified Hold of this animal. There is none, so the multiple has to be measured again once there is one. With limits taken from the statue's own quiet stand no episode counts as recovered on either body.
- Where the push lands, 40 resets at 1.1 (`location_panel.py 1.1 40`): in the middle 18 stay up, 0.437 m further forward 19, 0.437 m further back 19 (old body at 0.75: 18 at each, 0.448 m). A push off the middle turns with up to 730 N m (old 443).

### Decided here
- **Hold's work charge stays at 40.0.** It is counted per body weight and home height, and the new body pays nearly what the old one paid: 11% less when it does nothing and 15 to 18% less with noise. No step reaches the cap of 0.12. `docs/TRAINING_ARTIFACT_PRESENTATION.md` ("Hold effort and command authority") explains the charge, names no cost per animal, and stays right.
  For comparison, the same script on 8 seeds, doing nothing and with noise 0.05 (work_others.txt): T. rex -0.70 and -32.5, Velociraptor -0.58 and -41.3, Compsognathus -0.39 and -71.2. The Allosaurus pays -0.19 and -4.5, on r3 -0.21 and -5.3. Its map from actions to angles is the flattest around home (slope 0.05; Compsognathus 0.1, the other two 1). Whether that is the whole reason was not tested.
- Lengths times 0.897, speeds and field sizes times 0.947. Cruise 0.33 m/s, scales 0.47, tracking window 1.25 s, Hold's drift 0.09 m and change of stance width 0.045 m, stand of Locomote 0.07 m, force of a loaded foot 4,800 N. Floors, weights, angles, loads, counts, the course of 8 m and the starting noise did not move.
- **The right nostril** was turned to the wrong side by 30 deg (`Surface.oval` mirrored a turn like a direction). The mirror map refused the model and showed it. Fixed in 62f73884 with a test. Only the look changed.
- The recordings `none_stage_rollout_golden_allosaurus_fragilis_anatomical.json` and `phase_d_pilot_rollout_golden_allosaurus_fragilis_r4.json` were taken on commit db3b3f27 with a clean tree. The older ones stay as records.

### What the later texts must say
- Twelve of the 134 rows stay off, all by decision or by the nature of the skin: five joint limits (thigh 20 deg back and 67 forward, knee 68 to 161 deg, ankle down to 79 deg; the evidence allows more), six of the walk (speed, stride, time, share on the ground, distance between the lines of the feet, hips up and down), and the knee from front to rear (0.289 m against 0.234 to 0.286: the skin bridges the hollow of the bent knee).
- Three measurements got worse: the soles slide more on average in the walk, the walk drifts 49 mm to the side on 9 m, and in the certificate of Hold the drift within the window grew (median 5.5 to 7.7 mm, worst 9.0 to 18.4 mm of 90 allowed).
- One got much better: after a stop the old body fell in three of five runs when it walked on, this one in none.
- The stand review needed two changes of its scripted steps, none of a limit: the swing peaks at 35 mm (at 30 mm one of 52 small steps touched the floor twice), and the four small steps are 27 mm long, scaled like the limit for the drift.
- Of the scripted walk only `heading_settle` misses its bar, as before: the first good second begins at 3.29 to 3.30 s, allowed are 2.25 s.
- Every checkpoint of physics r3 or earlier is refused; none was published. **Nobody has trained on r4.**
- Note 33, the docstrings and the tests already name `docs/reviews/ALLOSAURUS_ADULT_PROPORTIONS_2026_12.md` and decision D-D91. Both have to be written.
- `environments/allosaurus_fragilis/data/reference_validation.json` still holds the record of physics r2 with the names of old skins (step 10 of the map). Record it anew with `audit_motion` (stand 20 s; walk 30 s, warmup 3, `--skin-clearance`).
- `render_turntables.py` and the pictures were not touched.

### Checks on 541675ad
- The complete suite, 450 test files with 15,537 cases, ran once in 62 parts behind the shared locks (`full/run.sh`, `full/first.txt`, `full/second.txt`; logs and junit files in `full/new`, results in `full/new/summary.txt`). 15,462 pass, 61 are skipped, 14 fail. The same 14 fail on the untouched commit 0fe7c0fd (`full/base`), and none of them is about this animal: `test_assemble_recovery_profile` 3 (the pin of `calibrate_recovery.py` was not moved when main changed that file), `test_campaign` 5 (Nanaimoteuthis), `test_zero_cache` 2, `test_marine_plant`, `test_gait_stance_metrics`, `test_record_fields` and `test_stage_config_reader` 1 each.
- The suite ran while the last commits were made. What they touched ran again afterwards: framing, evaluation and stage artifacts (6 files). On the last commit all 15 test files of the animal ran once more, with the shared files for framing, catalog, statue constants, document links and landing records: all pass (`full/final`).
- It found one real mistake: the front view of the replays showed the animal too small. Corrected in `environments/shared/evaluation.py` (8c483bca).
- `digest_snapshot --check`, `plant_contract --check` with main's manifest as baseline, `symmetry --check`, `species_catalog --check`, ruff, format and mypy with the paths of the workflow pass. The model file has 471 kB. A fresh build gives the same bytes.
- Tests under `deploy/` need the Google packages, one media test needs `trimesh` 4.10.0. Both lie in `settings/gpkgs` and `settings/gpkgs_media`, not in the venv.
