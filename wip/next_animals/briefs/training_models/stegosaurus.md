# Stegosaurus stenops: the correction and its decisions

S = /tmp/claude-0/s/175075497205/scratchpad. Map: S/maps/stegosaurus/MAP.md ("the map"). Evidence: S/evidence/stegosaurus (BRIEF.md, evidence.json, MODEL_COMPARISON.md: "the evidence"; evidence.json holds every table and outline; the older `skeleton.json`, `surface.json`, `movement.json` beside it are the state before the check: do not use them). E = examples/stegosaurus_stenops. If a number here differs from evidence.json, evidence.json wins and you say so in your report.

**Ready numbers for this model stand in `evidence.json`, block `recommendation.training_model_tables`** (the same tables in MODEL_COMPARISON.md, "Proposed numbers"): sections of trunk, neck, tail and head, rings of the legs, joints, tips, plates, spikes, masses, all in the model's own axes. The second checker tried them with the
functions of the model (`S/evidence/stegosaurus/scripts/check/pack/try_tables.py`). Use them. MODEL_COMPARISON.md lists all 153 rows, the lines of the code, and the texts and tests that repeat old numbers.

## What is known

The model shows one real animal: NHMUK PV R36730, "Sophie", the most complete skeleton of the species. Its bones are measured (Maidment et al. 2015), and a surface scan of the whole mount was published with them. So joint places, trunk, neck, tail and plates can be taken
from the skeleton itself, posed anew. Pose, flesh, weight and the sides of the plates are estimates or choices: the texts must keep saying that. Left fore leg, both hands, left hip blade, right coracoid, tail vertebrae 4 to 19 and the bodies of 1 to 3, several neck ribs, some toe bones, 34 of the 36 chevrons and plate 14 are replicas in the mount.

## What the evidence says about the present model

The evidence measures x forward from the hip joints. In the model the hips stand at x = -0.62, so **model x = evidence x - 0.62**. Heights are the same.

| proportion | now | evidence [range] | verdict |
|---|---|---|---|
| hip to knee | 0.868 m (whole femur) | 0.767 | 13 % too long: a whole bone used as joint spacing |
| knee to ankle | 0.498 (tibia) | 0.520 | 4 % too short |
| shoulder to elbow | 0.450 (whole humerus) | 0.355 | 27 % too long |
| elbow to wrist | 0.312 (radius) | 0.3845 [0.375-0.395] | 19 % too short |
| ankle, wrist above the ground | 0.228, 0.216 | 0.205 [0.18-0.21], 0.175 [0.155-0.18] | too high |
| knee, elbow at rest (inner angle) | 133, 148 deg | 165 [160-172], 135 [110-145] | crouched behind, too straight in front |
| hip height | 1.49 m | 1.48 [1.45-1.51] | fine |
| shoulder height | 0.95 m | 0.842 [0.76-0.90] | too high |
| hip to shoulder, along | 1.42 m | 1.34 [1.27-1.42] | at the upper end |
| between the hip joints / shoulder joints | 0.60 / 0.51 m | 0.518 [0.50-0.54] / 0.56 [0.46-0.60] | hips too wide |
| trunk at the hip joints, height x half width | 1.27 x 0.49 m | 0.89 x 0.51 | far too deep |
| widest place (front tips of the hip blades, 0.5 m ahead of the hip joints), half width | 0.50 m | 0.66 | missing |
| back without plates / belly | 2.01 / 0.58 m | 1.895 / 0.70 [0.62-0.80] | trunk too fat: the whole body is drawn with 1.99 m3, the evidence has 1.81 [1.60-2.05] |
| neck joint (from the hips, height) | 1.68, 0.956 | 1.455, 1.168 | too far forward, too low |
| middle of the tail 1.24 m behind the hips | 1.31 m high | 1.61 | 0.3 m too low |
| tail tip behind the hips | 3.11 m | 2.89 | too long |
| beak tip (from the hips, height) | 2.68, 0.68 | 2.815, 1.085 [0.6-1.3] | a feeding pose |
| tail 0.6 / 1.6 m behind the hips, width | 0.64 / 0.26 m | 0.48 / 0.20 | a third too wide |
| fore leg at the elbow and above, front to back x side to side | 0.21 x 0.18 m at 0.72 m | 0.38 x 0.26 | far too thin |
| head, greatest width; weight | 0.212 m; 19 kg | 0.184; 6 [5-8] | too heavy |
| each fore limb, weight | 25 kg | 36 to 41 | a third too light |
| plates | 1 to 8 are 1.4 to 3.7 times as long as the bones, 13 is 0.785 m high, all of generic shape, up to 87 mm thick | 13 is 0.616 m high standing on its base (0.785 is its longest slanting measure), 0.584 long; the bone of the found plates is 7 to 32 mm thick at the foot (35 on the chosen no. 14); 1 to 12 stand 0.22 to 0.85 m farther forward, 14 to 19 0.24 to 0.63 m farther back | wrong sizes, shapes, places |
| highest plate tip | 2.73 m | 2.38 | follows |
| spikes | rise 40 and 35 deg; rear pair 54 deg outward and 0.370 m long; bases 2.485 and 2.751 m behind the hips | 25 and 28 deg; 41 deg and 0.348 m; 2.41 and 2.597 m | too steep, rear pair too far outward; the bases move forward |
| weight | 1,560 kg | 1,680 [1,560-2,120] | keep: 1,560 is published for this individual (Brassey et al. 2015), 1,680 follows from Dempsey et al. 2025 |
| center of mass ahead of the hips; standing load on the hind feet | 0.282 m; 0.80 | 0.40 [0.38-0.43]; 0.67 [0.61-0.70] | too far back. 0.80 comes from an older model of a mount put together from casts of several animals with the plates of this one (Mallison 2014: 82 percent with, 79 without plates; its author calls the trunk undersized). The newest study is of this very skeleton (Dempsey et al. 2025) |

## Decisions (final unless a measurement shows that one is impossible)

1. **Frame:** the hips stay at x -0.62, the floating root at height 1.20. Make 1.20 one constant first (`ROOT_HEIGHT` of limbs.py, map 7.7) and prove that both XML files stay byte for byte the same. Add one constant for the hips, so that the tables can be compared with the evidence.
2. **Legs:** hip (0, +-0.259, 1.480), thigh 0.767, shin 0.520, ankle 0.205; shoulder (1.340, +-0.280, 0.842), upper arm 0.355, forearm 0.3845, wrist 0.175 (x from the hips). At rest the ankle stands 0.045 m behind the hip joint and the wrist 0.150 m behind the shoulder joint, as in the
   evidence: `morphology()` gets this as a value, and `homes`, `link_angles` and `_targets` follow it. It gives the straight hind leg (164.6 degrees) and the bent elbow (135.1) of the evidence by itself. The coordinator rehearsed it (S/labs/rehearsal/stego: `variants.py` with the new keys `off`, `stops`, `comz` and leg factors, `v.sh`, results in `out/`): **the walk passes all 21 checks with it**, see 12. The rehearsal still had a forearm of 0.383 and older masses: run it again with the final numbers. Feet straight below the joints (set C of the map) are only the fallback.
   The legs stay flat in a vertical plane, feet pointing forward: say in the review that real hands and feet turned about 20 degrees outward and that the model leaves this out.
3. **Joint limits** are tied to the resting bend (map 7.2) and follow the evidence: knee 60 to 175 degrees inside angle, elbow 60 to 170. Counted from rest: hind (-0.182, 1.826), fore (-1.311, 0.609) rad (the rehearsal passed with these stops). Compute them in the code from the resting angles. Keep the other leg limits.
4. **Trunk, neck, head, tail** in the standing pose of the evidence: the tables TAIL, TRUNK, NECK, SKULL, DENTARY of `training_model_tables`. The surface builder makes ellipses about the middle height. Give it the height of the widest place and the two exponents (below and above) of each section as well: two halves of superellipses that meet at the widest place. Otherwise the roof-shaped back and the shelf of the hip blades are lost (sections up to 16 percent too large, half widths up to 165 mm off). The head's sections have the exponent 3.2. The lists are joined simply as TAIL + TRUNK + NECK + SKULL, not with the fixed limits of axial.py line 228.
   The skin must pass the stations of the evidence (estimated: drawn round the scanned bones) within 10 mm in width and height and hold the evidence's areas within 5 percent. Smooth between stations: the outline of the hip shelf is a soft shoulder under skin, not a corner. Head 0.375 m long in bone (the horn of the beak adds 6 to 12 mm; the place of the beak tip below includes it), 0.184 m wide.
5. **Neck and tail joints** lie between two real vertebrae (x from the hips, height): neck 1.455, 1.168 (C13/D1); tail_1 -0.490, 1.582 (Cd5/Cd6); tail_2 -1.139, 1.615 (Cd14/Cd15); tail_3 -1.849, 1.590 (Cd24/Cd25); tail_4 -2.279, 1.572 (Cd32/Cd33). These divide the shorter tail in about the old proportions.
   Tail tip -2.885, 1.529; beak tip 2.815, 1.085. In the model's axes: neck (0.835, 1.168), tails (-1.110, 1.582) (-1.759, 1.615) (-2.469, 1.590) (-2.899, 1.572), sites snout (2.195, 1.085) and tail_tip (-3.505, 1.529).
6. **Hidden bodies for mass and contact** (trunk, neck and skull ellipsoids too, not only the tail's) are computed from the outline by one rule, so that picture and physics cannot drift apart again. The hide stays within a stated tolerance of them.
7. **Masses:** total 1,560 kg stays (Brassey et al. 2015, this individual). Split it by the volumes of the new body times the densities of the evidence (neck 800, trunk 850, everything else 1,000 kg/m3; plates and spikes 2,000), then one common factor to reach 1,560. The checker's result, table `masses` (factor 0.9346): torso 1013, neck 83.3, skull 5.9, tails 110.4, 57.6, 14.8, 9.8, fore limb 23.3, 10.5, 7.4, hind limb 62.0, 18.7, 10.7 kg, with the center of each. If your own volumes differ by more than 3 percent, find out why. State the factor, the volume and each part beside the
   published ones (Dempsey et al. 2025 scaled to 1,560: head 6, neck 47, trunk 981, tail 232, each upper arm 21, forearm 10, hand 6, thigh 84, shank 22, foot 4 kg). The published parts are cut elsewhere: their tail counts from the hips (behind the new tail_1 it is 193), their neck has no shoulders, their thigh has all muscle up to the hip blade. Such differences are no mistake in the split; say so in the text. The mass of plates and spikes goes to the body that carries them, at the place where they are. The result must have its center of mass 0.38 to 0.43 m ahead of the hips and
   0.13 to 0.25 m below them (Dempsey et al. 0.134 and 0.178 in two models, the posed scan with its flesh 0.234), and 0.61 to 0.70 of the weight on the hind feet at rest.
8. **Springs of neck and tail:** scale the stiffness with the gravity torque of the new parts so that the sag stays about as small as now (2 to 2.5 degrees), and the damping so that the damping ratio stays. Write the rule into the code.
9. **Plates:** the 19 outlines of the evidence (`plate_NN_side`, thinned to 20 to 40 points each), each at its own place with its own directions, length, height, depth in the skin and thickness (`training_model_tables.plates`: base, forward_unit, up_unit, body, side; `recommendation.plates.rows` for the thickness at base, middle and top; profiles in the measurements `P01_thickness_by_height` to `P19_thickness_from_edge`). The bases are final: do not move them again. Keep them in a data file beside the generator with source and license (Maidment et al. 2015, PLOS ONE, CC BY 4.0). Even numbers stand on the left,
   as the plates lean in the mount: a choice, a mirror image is just as good, and the art repository uses the same side. The sizes are those of the bones; a horn cover would add some centimeters and is not drawn. Edges thin, faces with a shallow swelling at the foot. Names plate_01 to plate_19 and the site plate_apex stay. A plate belongs to the body
   whose vertebra lies under the middle of its base: 1 to 8 neck (9 stands at D1: torso), 9 to 13 torso, 14 tail_1, 15 and 16 tail_2, 17 and 18 tail_3, 19 and all spikes tail_4. A plate that reaches over a joint must not cut through the next one when the joint turns to its limit: test it.
10. **Spikes:** places, directions and lengths of `training_model_tables.spikes` (bone 0.378 and 0.348 m, rise 25 and 28 degrees, 57 and 41 degrees outward), all on tail_4. No horn, as with the plates; say so.
11. **Leg skins and feet:** the ring tables HIND_RINGS and FORE_RINGS (`training_model_tables.leg_rings`, exponent 2.4): broad flat upper arm, pointed elbow, calf, knee and ankle as wide as in the evidence (estimated: drawn round the measured bones). Soles 0.330 x 0.297 (hind) and 0.195 x 0.290 m (fore). Hooves as now: three behind, two in front.
12. **The walk** keeps its rhythm, order, stride and speed (0.46 m in 1.85 s). Change only the constants that the new body needs (settle, sway, advance) and say why. In the rehearsal, with the new legs, stops and masses: settle 0.06, advance 0, sway 0.08 passes over 20 and 60 s, rolled by +-2 degrees, with friction 0.65 and 0.85, and with the center of mass 0.37 and 0.42 m ahead of the hips (hind load 0.67 and 0.63; motors 0.75 to 0.79 steady,
   0.97 to 1.00 at the start: look at the start). Settle 0.06, advance 0.02, sway 0.10 passes the same tests with motors at 0.81 and 0.82, but only with the center of mass at 0.37; at 0.42 the fore feet no longer clear the ground. Settle 0.05 runs 1.4 degrees past the knee stop. The masses of the checker put the center of mass 0.383 m ahead of the hips, between the two tried places. The evidence suggests longer and faster steps for a living animal (1.15 m [1.05-1.30] in 2.0 s, 0.575 m/s). That is a matter of motion: name it as an open point in the review and the README, do not change it.
13. **Numbers:** no plant revision exists for this example (map 0.1); `validation.json` is its record. Decision **D-D89** (Keuppia takes D-D90 in the same week).
14. **Tests:** update the pinned leg lengths (test_stegosaurus_reference.py:36) with the reason. The new soles have a length ratio of 0.59 (fore to hind), so the limit of 0.50 in line 46 becomes 0.65: this is a corrected number, not a weaker test; keep the statement that the fore sole is much shorter and broader than long, and give it a lower limit as well. A new environments/shared/tests/test_stegosaurus_proportions.py: every proportion of the table above with its range and source, left-right symmetry, joints on the line of the vertebrae, hide against the stations and against the hidden bodies, plates against their
   outlines, center of mass and load share, reach of every foot over the whole path of the walk, and `validation.json` equal to the model (length, mass, segment lengths), because no test reads it today.
15. **Pictures:** every picture gets a script: a new `examples/stegosaurus_stenops/render_review.py` after the pattern of examples/triceratops_horridus/render_review.py (old and new body side by side, front, top, plates, footfalls in place of `gait.png`, film and poster with the ffmpeg settings of map 4).

## Acceptance (the body)

* All 21 checks of `validate` over 20 s and 60 s, rolled by +-2 degrees, and with friction 0.65 and 0.85. No motor above its present peak share (0.81 steady, 0.97 at the start), three feet or more on the ground, no foot out of reach (`reach.py` adapted), nothing visible in the ground.
* The mound test of test_locomotion_courses.py passes, and a foot really steps on the mound.
* Bodies, joints, geoms, sites, actuators and their order keep their names.
* Pictures from the left, front, top and three-quarter view beside the evidence's outlines (`S/evidence/stegosaurus/figures/chk_model_against_evidence.png` shows the old state; make the same comparison for the new one).
* The old and the new body measured with the same script, one table.

## Stages

1. **Skeleton, outlines, masses, walk:** limbs.py, axial.py (outlines, joints, hidden bodies, springs), walk.py, validate.py if a window needs it, the two XML files, tests. Commit.
2. **Plates, spikes, head, leg skins, feet, look:** commit.
3. Reviews and corrections of the body. The coordinator looks at it.
4. **Record, pictures, texts, website:** validation.json last of all inputs, anatomy.jpg, gait figure, README, review docs/reviews/STEGOSAURUS_PROPORTIONS_2026_12.md with figures in docs/reviews/stegosaurus_stenops_2026_12/, CHANGELOG, docs/README.md, decision row, website (animal page, fossil page, GLB with dimensions, card, turntables, walk film and poster, SOURCES.md,
   specimen_models test). Commit in both trees.
5. Independent reviews, corrections, final check.
