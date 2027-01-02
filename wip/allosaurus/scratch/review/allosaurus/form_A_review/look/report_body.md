# Allosaurus fragilis, clay form A: the look

All paths below start with `LOOK` = `/tmp/claude-0/s/175075497205/scratchpad/review/allosaurus/form_A_review/look`.
Reviewed: the frozen copy `/tmp/claude-0/s/175075497205/scratchpad/review/allosaurus/form_A`. Nothing outside `LOOK` was changed.
Units are mm, in the frame of the animal (+x forward, +y its left, +z up) or, where it says so, in the frame of the head.

## Verdict

@VERDICT@

## The seven questions

1. **Is the last meter of the tail too stout? Yes.** At Ca43 to Ca51 the vertebral bodies are only 29 to 18 mm high and there are no spines behind the 31st. The form has 1.36 to 1.43 times the bone at Ca31 to Ca42, but 1.9 to 2.0 times at Ca46 to Ca48: the skin gets thicker where a crocodile's or a monitor's gets thinner. New rows within the 20 percent stand under finding 9. At x -4800 the tail goes from 72 x 44 to 58 x 36 mm, at -4900 from 44 x 27 to 34 x 22. Picture `LOOK/pics/T8_tail.png`, numbers `LOOK/numbers/T8_tail.txt`.
2. **Is there a gap behind and under the horn? No gap, but a step, and a big one.** Behind x 210 the skin stands 13 to 18 mm further out (y 103 to 110 at z 270 to 294) than the foot of the horn (y 91 to 93 at z 300). The dark patch is the shadow in this step; the thin slit is the carved bed under the horn (`_bed`). The horn looks put into a slot. Its own measures are right and stay: 40 mm thick at the root (z 296), 29 at z 310, 12 at z 335, outer side leaning 10 to 14 degrees, top 340.5. Without the bed and with a rising skin there is a slope instead of a step: the skin goes from y 102 at z 270 to y 93 to 95 at z 297 and meets the horn within 1 to 3 mm. Picture `LOOK/pics/T12_crest.png`, numbers `LOOK/numbers/A_crest.txt`, `LOOK/numbers/A_face.txt` (before), `LOOK/numbers/final_face.txt`, `LOOK/numbers/T12_crest_front.txt` (after). Witness: southern ground hornbill and cassowary, where skin climbs the horn and thins out on it.
3. **Is the flank fold a seam? Yes, the seam of a costume.** From z 1800 to 1200 the furrow runs from x 380 to 425 and leaves a straight line by less than 6 mm; it is as deep above as in the middle, it is the same on both sides, and the small folds fan out from one point. Remedy and picture under finding 3.
4. **Are the knobs of the ankle too much? Yes.** 216 mm wide at z 440 and 195 at z 470, against 202 in the table for the widest place. Both knobs are alike and round like the ends of a dumbbell. After: 198 and 178, and unlike each other. Picture `LOOK/pics/T8_legs.png`.
5. **As alive in the clay as the finished animals? Not yet.** The outline is right and leaner than the Tyrannosaurus. At the distance of the whole animal it holds. Close to the hip and the shoulder the Tyrannosaurus has few, soft, deep forms of unlike strength; form A has many thin lines of the same strength drawn on a flat wall, and the upper arm lies sunk in the chest. Pictures `LOOK/pics/A_compare.png` (with the Stegosaurus) and `LOOK/pics/T8_compare.png` (frozen, changed, Tyrannosaurus at the same size).
6. **Width over the thighs.** Slightly narrower looks better: 701 in the sculptor's check, 693 after my changes. The table (682, range 600 to 800) is not too tight and should stay for both models; 685 to 695 is a good aim for the clay. What made the thigh look broad was not the number but the flat wall with lines on it.
7. **The pleats in the walk: weights or shape? Both.** With the same trial weights the frozen shape folds into three or four sharp pleats that meet in one point, the changed shape into one soft web. Sharpest bend of the skin over 16 mm at z 1320 and above, over the eight moments: 13 to 48 degrees before, 10 to 30 after. Lower down (z 1240 to 1180) my web bends more sharply in moments 1, 2, 3 and 8 (42 to 52 degrees against 28 to 41), so the real weights need a soft passage there. The sack under the belly at moment 8 is the same before and after: that is the weights. At moments 1 and 2 the hard edge of the skin of the knee becomes a soft line. Pictures `LOOK/pics/T8_walk.png`, `LOOK/pics/T6_walk_knee.png`, numbers `LOOK/numbers/T6_pleats.txt` (frozen), `LOOK/numbers/final_pleats.txt`.

## Findings

### 1. MUST FIX: a trench below and behind the eye
- **Where**: head x 140 to 230, z 80 to 240; `adult.json` `head.cuts` and `head_forms`.
- **Problem**: the face looks as if the hole of the skull behind the eye were open under the skin. That is mistake "holes of the skull as pits".
- **Proof**: 33 mm deep at z 170, walls of 61 degrees, where the evidence asks for 5 to 8 mm below the eye (`LOOK/numbers/A_head_trench.txt`, `LOOK/pics/A_face_l.png`, `LOOK/pics/A_face_34.png`). About 22 mm come from the table of cuts itself (at z 170: 96, 93, 92, 98, 123, 133 from x 230 to 115), the rest from the added hollows and bars, which all pull in the same direction.
- **Remedy** (tried, 18.7 mm deep and 33 degrees steep, inside the check of 7 mm): `head.cuts`, side points: x 205 z 250 95 -> 94.5, z 175 91 -> 94.5; x 180 z 175 90 -> 96, z 104 112 -> 114; x 160 z 252 102 -> 103, z 177 95 -> 101.5, z 113 118 -> 119.5; x 140 z 200 117 -> 113, z 141 128 -> 125; x 115 z 262 135 -> 134, z 190 132 -> 129, z 121 136 -> 134; x 90 z 180 137 -> 136. `head_forms`: delete `hollow_under_the_eye`, `hollow_behind_the_eye`, `bar_behind_the_eye`, `front_of_the_patch`; `bar_before_the_eye.rise` [-1, 3, 3, -2] -> [-6, -1.5, -1.5, -6], `blend` 22 -> 30; `cheek_bone.rise` [-6, 2, 4, 3, -6] -> [-8, -1, 0.5, -0.5, -8], `blend` 16 -> 26; `muscle_behind_the_eye.height` 6 -> 3; `patch_before_the_eye.height` -5 -> -2 (the soft hollow before the eye still measures 10 to 14 mm, `LOOK/numbers/T9_patch_depth.txt`).
- **For the lead to decide**: the text of the evidence (5 to 8 mm) and its table of cuts (22) contradict each other. A fuller cheek of 12 to 13 mm looks even better (`LOOK/pics/T5_head.png`), but then 90 places lie over 7 mm and the table has to change too.
- Pictures after: `LOOK/pics/FINAL_head.png`, `LOOK/pics/T9_head.png`; numbers `LOOK/numbers/final_head_trench.txt`. Witness: Nile crocodile and Komodo dragon, whose jaw muscle fills this field.

### 2. MUST FIX: the cords stand three to four times too high, a factor of two of it through one line in the kit
- **Where**: `tools/sculptkit/joints.py`, `unit()`, lines 57 and 58; used with a table of rows in `muscles.py` `_cord` (lines 64 and 65) and `folds.py` `_along` (line 61).
- **Problem**: `np.linalg.norm(a)` takes one length for the whole table. Every direction along a cord is then only 0.22 to 0.45 long, so the cord is not sunk by what its entry says and stands 1.6 to 2.5 times as high as it would with true directions. The entries themselves are 1.5 to 1.8 times too high as well (hip excepted). Together: three to four times the evidence. Calf and shin look like two sausages with a groove between them, the rim of the hip blade like a strap with hooked ends. Mistake "hip blades standing out". The wavering of the folds is 1.4 instead of 5 mm for the same reason, so they run like drawn with a ruler.
- **Proof** (mm; entry, real height, evidence; `LOOK/numbers/cords.txt`): rim of the hip 3.5, 14.5, 4; calf 17.8, 34.9, 11; shin 11, 28.1, 7; heel tendon 8.9, 15.1, 5; knee tendon 9, 17.5, 6; upper arm 8.9, 17.8, 6; forearm outside 9, 16.2, 5. Groove between calf and shin 29.3 mm at z 900, where the evidence has none. Pictures `LOOK/pics/A_hip_l.png`, `LOOK/pics/A_leg_l.png`.
- **Remedy** (tried): `def unit(a): a = np.asarray(a, float); return a / (np.linalg.norm(a) if a.ndim == 1 else np.linalg.norm(a, axis=-1, keepdims=True))`. In this form single vectors stay as they are to the last bit (200,000 tried); without the case for `ndim == 1` every ninth differs by 3e-16, and a rebuild of the finished animals would no longer be identical. No other animal hands it a table, I searched all scripts. Then set the heights by the join rule: `cords.hip_blade.rise` -> [-22, -9, -1, 0.5, -1, -10, -24], `half` -> [14, 24, 30, 32, 30, 24, 14], `thick` -> [6, 10, 12, 12, 12, 10, 6], `blend` 30 -> 18, shorter line; `calf_outer.rise` -> [-26, -3, 6, 9, 5, -4, -20], `calf_inner.rise` -> [-26, -3, 4, 6, 3, -6, -20], `shin_front.rise` -> [-26, 0, 4, 4, 1, -20], all three `blend` 14 -> 24; `heel_tendon.rise` -> [-12, 0, 3, 5, 5, 2, 1, 2, 3, 2, -4, -16], `blend` 9 -> 10; `knee_tendon.rise` -> [-16, 3, 5, -1, -14]; `upper_arm_front.rise` -> [-14, 2, 5, -9]; `forearm_outer.rise` -> [-11, 4, -10]; `forearm_front.rise` -> [-11, 3, -10]; `furrows.calf_against_shin` width [16, 26, 32, 30, 22, 12], depth [0, 1.5, 3, 3, 1.5, 0]. The lofts had been made slimmer to leave room for the cords, so shank, metatarsus and forearm get their flesh back (rows in `LOOK/numbers/changes_all.txt`).
- After: 4.7, 10.6, 8.1, 5.6, 7.1, 5.7, 4.8 mm (`LOOK/numbers/T8_cords.txt`), groove 5.2 mm, outer and rear side of the shank within 6 percent of the evidence (`LOOK/numbers/T8_slices.txt`). Pictures `LOOK/pics/T8_legs.png`, `LOOK/pics/T8_whole.png`. Witness: the drumstick of ostrich and emu, one tapering body, no cable.

### 3. MUST FIX: the furrow before the thigh is the seam of a costume
- **Where**: x 380 to 425, z 1800 to 1120, both sides; `muscle_edges.thigh_front`, `furrows.thigh_over_flank`, `webs.flank_to_knee`, `folds.lines.flank_*`, `furrows.rib_*`.
- **Problem and proof**: question 3; `LOOK/pics/A_hip_l.png`, `LOOK/pics/A_trunk_l.png`, `LOOK/numbers/A_body.txt`; and in the walk `LOOK/pics/T8_walk.png`.
- **Remedy** (tried): `muscle_edges.thigh_front.line` -> [[316, 300, 1900], [358, 300, 1780], [394, 300, 1630], [408, 300, 1480], [402, 300, 1340], [390, 300, 1215], [396, 300, 1110]]; `furrows.thigh_over_flank` line -> [[414, 300, 1660], [438, 300, 1520], [440, 300, 1390], [428, 300, 1275], [420, 300, 1180], [416, 300, 1120]], width [34, 50, 58, 50, 34] -> [70, 74, 66, 50, 36, 24], depth [0, 3, 5, 5, 1] -> [0, 2, 6, 12, 11, 2]; `webs.flank_to_knee` line -> [[452, 196, 1400], [468, 188, 1296], [466, 176, 1204], [446, 170, 1126], [410, 168, 1066]], radii [22, 38, 46, 42, 26] -> [18, 28, 34, 32, 22], blend 52 -> 40; two small folds a side instead of three and two, unlike left and right, none of which begins at the same place: `flank_1_left` [[452, 170, 1128], [512, 170, 1158], [590, 170, 1176], [680, 170, 1182], [770, 170, 1176]] half [14, 20, 26, 30, 32] deep [0.5, 5, 6, 3, 0]; `flank_2_left` [[474, 170, 1214], [522, 170, 1292], [562, 170, 1386], [588, 170, 1490]] half [14, 19, 24, 28] deep [1, 6.5, 4, 0]; `flank_1_right` [[456, 170, 1136], [524, 170, 1182], [608, 170, 1206], [700, 170, 1214], [790, 170, 1208]] same half and deep as left; `flank_2_right` [[462, 170, 1232], [494, 170, 1320], [512, 170, 1420], [514, 170, 1524]] half [14, 19, 24, 28] deep [1, 7, 4, 0]; `flank_3_left` deleted; all `waver` 5; ribs only on a part of their way, 11 and 12 gone.
- After: the furrow bows by about 50 mm, is 1.7 mm deep at z 1800, 12 at 1300 and 24 at 1200 (`LOOK/numbers/T8_half.txt`). Pictures `LOOK/pics/FINAL_whole.png`, `LOOK/pics/T8_legs.png`. Witness: the loose skin before the thigh of a monitor or a rhinoceros, flat above, deep only at the web.
- The entries of the small folds are 6 to 7 deep, the lower end of what the evidence chose (6 to 10). I tried them at 3.5 to 4.8 as well: what makes the costume is their common starting point, not their depth. Close picture `LOOK/pics/T13_flank.png`.

### 4. SHOULD FIX: the horn of the crest sits in a slot
- **Where**: head x 166 to 320, z 270 to 300; `head.py` `_bed`, `crests`, `head_forms.ramp_of_the_crest`, `fold_of_the_brow`, `head_furrows.border_of_the_horn`.
- **Proof**: question 2; `LOOK/pics/A_crests.png`, `LOOK/pics/A_crest_rear.png`.
- **Remedy** (tried): take the call of `_bed(h)` and the function out of `head.py`, delete `crests.bed` and `head_furrows.border_of_the_horn` (the repository has already done so); `ramp_of_the_crest` line -> [[330, 46, 297], [300, 52, 298], [262, 60, 301], [228, 62, 303], [196, 62, 303], [172, 64, 300]], half -> [6, 12, 16, 18, 16, 8], thick 12 -> 16, rise [-3, 2, 4, 5, 4, -2] -> [-14, -5, 5, 9, 8, -3], blend 14 -> 20; `fold_of_the_brow` line -> [[196, 98, 276], [181, 99, 282], [166, 102, 287], [149, 108, 287], [132, 113, 280], [118, 115, 265], [108, 115, 244]], half -> [6, 8, 11, 12, 11, 9, 6], rise -> [-5, -1, 4, 6, 4, 2, -4]; new `gutter_over_the_eye` {at [192, 103, 288], radii [36, 30, 11], height -7, pitch 0, out [0, 0.85, 0.5]}; `crests.ramp` 32 -> 36, `crests.steep` 1.4 -> 1.0.
- After: `LOOK/pics/T12_crest.png`. A first try (T9) had a crease at the front end of the horn and a dent of 4 mm on the side of the snout; both are gone (`LOOK/numbers/T12_sharp_edges.txt`, `LOOK/numbers/T12_dent.txt`).

### 5. SHOULD FIX: the eye lies in a box
- **Where**: head x 135 to 200, z 235 to 265; `head_forms`.
- **Problem and proof**: directly in front of and behind the opening the skin jumps from 20 to 32 mm over the middle of the ball within 3 mm and stands at 32 to 37, higher than the ball itself (31): an eye looking out of a hatch (`LOOK/numbers/A_face.txt`, `LOOK/pics/A_eye.png`).
- **Remedy** (tried): new `front_corner_of_the_eye` {at [196, 100, 247], radii [14, 40, 11], height -11, pitch 0, out [0.31, 0.95, 0.07]} and `rear_corner_of_the_eye` {at [150, 114, 254], radii [13, 40, 12], height -8, pitch 8, same out}. The skin then meets the ball at 20 to 21 mm, where the visible part of the ball begins, and rises to 30 only 36 mm away from its middle; the ball bulges, the opening stays 37 x 29 (evidence 38 x 30). `LOOK/pics/T9_head.png`, `LOOK/numbers/final_face.txt`. Witness: crocodile and hawk, where the corners sink and the ball is the highest point.

### 6. SHOULD FIX: the edge of a mask behind the jaw
- **Where**: neck rings 788 to 880, animal x 2080 to 2240, z 1845 to 2160; `folds.rings.neck`.
- **Problem and proof**: the folds are 422, 418, 345 mm long on the left and 379, 445, 315 on the right and run side by side; the evidence has three of 170 mm (`LOOK/numbers/A_folds_lips.txt`, `LOOK/pics/A_neck_l.png`). The head looks pulled over the neck.
- **Remedy** (tried): left 872, 838, 788 -> [884, 2, 54, -6, -14, 9, 5.0], [856, 72, 112, -22, -10, 9.5, 4.0], [812, 26, 80, -34, -12, 9.5, 4.5], branch -> [6, 0.6, 72, 24, 8, 2.2]; right 880, 826 -> [890, 8, 50, -4, -14, 9, 5.0], [846, 62, 106, -28, -10, 9.5, 4.4], branch -> [5, 0.6, 70, -22, 8, 2.2]; `rear_edge_of_the_skull.rise` [-6, 3, 3, 1, -6] -> [-6, 0, 0, -2, -6]. Picture `LOOK/pics/T13_neck.png`. These stand at 4.0 to 5.0 in the folder, a little under the 5 to 9 that the evidence chose. All of them at 5.0 to 5.5 stay calm too (`LOOK/try/p_neck14.py`: depths left 5.5, 5.0, 5.2, right 5.5, 5.0; `LOOK/pics/T14_edge.png`, middle): take these. What makes the mask is the length and the parallel course.

### 7. SHOULD FIX: a welt behind the corner of the mouth
- **Where**: head x 221 to 246, z -44 to 44; `head_forms.fold_behind_the_corner`.
- **Problem and proof**: shut it reads as a second corner of the mouth, at 28 and 55 degrees as a scar across the stretched skin (`LOOK/pics/A_corner.png`, `LOOK/pics/T5_mouth28.png`, `LOOK/pics/T5_mouth55.png`). The fold of 40 to 60 mm that the evidence wants at 25 degrees is the taut web of the mouth itself; it is there and good.
- **Remedy** (tried): delete the entry. Witness: Komodo dragon.

### 8. SHOULD FIX: the knobs of the ankle
- **Where**: z 400 to 480; `limbs.shank`, `limbs.metatarsus`, `bends.rows` "ankle".
- **Proof**: question 4; `LOOK/numbers/A_leg.txt`, `LOOK/pics/A_leg_b.png`, `LOOK/pics/A_foot_b.png`.
- **Remedy** (tried): shank half width row 1: 98.5 -> 89.5, row 1.08: 54.2 -> 49; metatarsus row -0.15: 55 -> 50, row 0: 100 -> 91; ["ankle", [4, 45, -4], [64, 50, 76], 26] -> ["ankle", [8, 42, 14], [46, 42, 58], 30]; ["ankle", [4, -44, -4], [66, 49, 78], 26] -> ["ankle", [-6, -42, -20], [56, 42, 70], 30]. Picture `LOOK/pics/T8_legs.png`. Witness: the ankle of ostrich and emu, outer knob higher and smaller than the inner one.

### 9. SHOULD FIX: the stout end of the tail
- **Where**: x -4300 to -4929; `stations.rows`, and the same rows in `evidence.stations.rows`, because that table follows an older guess and the check measures against it.
- **Proof**: question 1; `LOOK/pics/A_tail_tip.png`.
- **Remedy** (tried) [x, top, bottom, half width, widest at]: -4300 [1707, 1594, 33, 1646]; -4600 [1700, 1624, 25, 1657]; -4800 [1697, 1639, 18, 1665]; -4880 [1693.5, 1646, 14.5, 1668]; new -4910 [1684, 1658, 9, 1670.5]; -4929 [1676, 1670, 3, 1673]. Every single measure stays within 20 percent of the table; the area of the cut is 31 percent smaller at -4600 and 12 at -4300, so the check complains until the table is changed. Picture `LOOK/pics/T8_tail.png`; the very last 10 mm need the fine voxel. Witness: the whip of a monitor's tail.

### 10. SHOULD FIX: the upper arm lies sunk in the chest, and a star of folds starts at the elbow
- **Where**: x 950 to 1220, z 1290 to 1690; `muscles.triceps`, `muscles.shoulder_cap`, `webs.chest_to_arm`, `folds.lines.armpit_*`.
- **Proof**: `LOOK/pics/A_shoulder_l.png`, `LOOK/pics/A_shoulder_f34.png`, third column of `LOOK/pics/A_compare.png`: behind the arm no furrow at all, three folds from one point.
- **Remedy** (tried): new `furrows.behind_the_upper_arm` {line [[1216, 300, 1590], [1136, 300, 1522], [1060, 300, 1440], [1012, 300, 1356], [1006, 300, 1290]], width [22, 28, 32, 28, 18], depth [0, 4, 9, 12, 4], out [0, 1, 0]}; `muscles.triceps.high` -> [[-16, -8, -16], [0, 13, 4], [9, 20, 7], [7, 16, 5], [-14, -8, -14]]; `muscles.shoulder_cap.high` -> [[-16, -8, -16], [-2, 13, 1], [5, 24, 7], [5, 21, 6], [-14, -6, -14]]; `webs.chest_to_arm` line -> [[1006, 226, 1452], [1040, 216, 1384], [1066, 210, 1322]], radii [20, 30, 22] -> [16, 22, 16], blend 40 -> 34; two folds a side on the chest behind the arm (the evidence has two there), the three of the armpit belong on its inside. Pictures `LOOK/pics/T2_arm.png`, `LOOK/pics/T8_compare.png`. Witness: the shoulder of a monitor.

### 11. SHOULD FIX: the thigh is drawn on a flat wall
- **Where**: x -330 to 400, z 1100 to 1900; `muscles.thigh_front`, `thigh_middle`, `thigh_rear`, `furrows.thigh_over_tail`, `tail_before_the_thigh`, `stations.rows` -140 to -640.
- **Proof**: between front and middle muscle stands a welt of 3.4 to 5.1 mm with a valley behind it, where the evidence has no furrow; behind, the thigh ends in a cliff of 82 mm within 60 mm at z 1450 (`LOOK/numbers/A_leg.txt`, `LOOK/numbers/T8_half.txt`, `LOOK/pics/A_hip_l.png`, `LOOK/pics/A_hip_rear34.png`).
- **Remedy** (tried): the front muscle reaches under the middle one: new `muscle_edges.thigh_front_under` [[75, 300, 1996], [91, 300, 1800], [119, 300, 1620], [155, 300, 1450], [197, 300, 1300], [231, 300, 1180], [253, 300, 1085]] as its second edge; new `high` rows and softer joins (26, 26, 22); `furrows.thigh_over_tail.depth` -> [0, 0, 1, 4, 8, 8, 3], `tail_before_the_thigh.depth` -> [0, 0, 2, 5, 3]; bottoms of the stations -140 1084 -> 1091, -290 1107 -> 1118, -400 1157 -> 1168, -520 1229 -> 1237, -640 1288 -> 1292. After: welt 0.4 to 2.7 mm down to z 1500, cliff 62 mm. Pictures `LOOK/pics/T4_hip.png`, `LOOK/pics/T8_legs.png`. Witness: thigh of a crocodile walking high.

### 12. POLISH: the rims of the nose are a string of beads
- `nose_rims.lumps` and `blend`. Almost equal steps (15 to 20 mm) in one straight row, seen best from above and in front (`LOOK/pics/A_crests.png`). Tried: steps of 13 to 27 mm, `lumps.left` [[323, 17, 2.8], [344, 10, 2.0], [357, 13, 3.6], [384, 18, 4.4], [401, 10, 2.4], [424, 18, 5.0], [438, 11, 2.8], [455, 16, 3.4]], `lumps.right` [[330, 16, 3.4], [352, 11, 2.2], [371, 18, 4.6], [392, 12, 2.8], [405, 15, 4.2], [433, 18, 5.2], [452, 11, 3.0]], `blend` 7 -> 11, `under_the_rim_of_the_nose.depth` -> [0, 1.5, 2.2, 2.0, 1, 0]. Better, still a little regular (`LOOK/pics/T9_head.png`).

### 13. POLISH: the lips lie flush
- `head.cuts`, points of `side`, `lip`, `jaw` from x 310 to 640. The upper lip stands 0.1 to 0.3 mm over the lower one, between them a notch 1.5 to 2.6 deep: a drawn line (`LOOK/numbers/T5_lips.txt`). Tried: upper lip 2.5 mm out, lower lip 1.1 to 1.5 in; lap 2.3 to 3.4 mm, notch 0.2 to 1.0. Hardly visible in the clay (`LOOK/pics/T5_lips.png`), but it will carry a shadow under the paint. Witness: Komodo dragon.

### 14. POLISH: heel pad, soles and first toe
- From behind the heel is a flat slab with an upright wall, the soles end in a cut edge, the first toe is a straight rod (`LOOK/pics/A_foot_b.png`, `LOOK/pics/A_foot_in.png`, `LOOK/pics/A_sole.png`).
- Tried in a foot alone (`LOOK/try/p_foot12.py`, NOT in the drop-in folder, because my coarse check does not cover the feet): `animal.py` `sculpted()` `f.floor(0, 6)` -> `f.floor(0, 14)`; `foot.pads.rows[0]` [32, 254, 67.0, 74.3, 0, 58, 40] -> [34, 254, 68.0, 75.0, 0, 50, 22]; `toes.I.joints` middle [-24, 52, 104] -> [-31, 48, 107]. The outline of the foot stays (x -35 to 395, y 29 to 361), the place where it touches the ground shrinks by 5 mm all round (`LOOK/numbers/T12_foot.txt`). Picture `LOOK/pics/T12_foot.png`. Witness: emu and cassowary, whose pads bulge over the ground.

### 15. POLISH: a groove across the rump
- From [-182, 60, 2050] to [-124, 200, 1867] the front end of the upper muscle of the tail draws a straight groove 3 mm deep; in the frozen form the too high strap of the hip hides it, once that is right it shows. `muscles.tail_upper.high` first row [-14, -6, -16] -> [-28, -26, -30], `muscle_edges.tail_top` first point [-200, 40, 2040] -> [-60, 40, 2058], `tail_side` first point [-120, 300, 1800] -> [10, 300, 1808]. Tried: 3 -> 0.5 mm (`LOOK/numbers/T9_rump.txt`, `LOOK/pics/T9_rump.png`).

## What is right and must stay

@KEEP@

## Does it look like something else?

Not like a small Tyrannosaurus: long low head with two separate crests, long arms with three fingers and a thumb claw that stands apart, lean belly, tail more than half the length. Not like a dragon and not like a lizard on stilts: the legs stand under the body and carry it, ankle and toes take the weight. What pulls it toward a rubber toy are the sausages of the lower leg and the strap on the hip (2), toward a costume the seam before the thigh (3) and the mask edge (6), toward a film monster the trench under the eye (1) and the boxed eye (5).

Of the 18 common mistakes two are touched: holes of the skull as pits (finding 1) and hip blades standing out (finding 2). The others are avoided.

## State of my version, and its open flaws

@STATE@

## How to take it over

- `LOOK/try/sculpt_look/` is the frozen `sculpt` folder with my `adult.json` and a `head.py` without `_bed`. `LOOK/try/kit_look/sculptkit/joints.py` is the kit with the corrected `unit`. These two folders build as they stand. The builds and checks ran with the simpler form of `unit` (without the case for single vectors); the form that is in the folder now gives the same numbers for tables and differs by at most 3e-16 for single vectors.
- `LOOK/numbers/changes_all.txt` lists every changed entry, old -> new, by section. The section `evidence` is untouched.
- The sculptor has changed 14 of the same entries since the frozen copy, all at the face, and in the same direction. `LOOK/numbers/merge_with_repository.txt` shows frozen, repository (18:15) and mine side by side. **Do not take both** the repository's new `muscle_under_the_eye` (13 mm high) and my rows of `head.cuts` at x 205 to 115: each fills the same trench. Measure afterwards with `LOOK/tools/measure_head.py MESH.npz`.
- Take the line in the kit, the new cords and the new rows of the limbs in one step. The line alone brings the cords down to their entries, still 1.5 to 1.8 times the evidence; and the limbs had been made thin to leave room for the high cords, so they need their flesh back.
- The flesh has to be worked out anew (`animal.flesh()` has a cache).
- `stations.rows` of the tail end (finding 9) also into `evidence.stations.rows`, with the bones as the reason.

## Order of work

1. Kit line with the cords and lofts (2). 2. Trench (1) and eye (5). 3. Furrow, web and small folds (3) together with the thigh (11) and the rump (15). 4. Crest foot (4), welt (7), mask edge (6). 5. Ankle (8), tail end (9), arm (10). 6. The rest.

## Pictures

@PICTURES@

## Numbers and tools

@NUMBERS@

## Worth remembering (for the lead to decide)

- `unit()` of the kit took one length for a whole table of directions; the cords of this animal stood about twice as high as entered. Found by tracing the real height of every cord (`LOOK/tools/cords.py`), not by looking. A test with a table of rows would have caught it.
- `np.linalg.norm(a)` and `np.linalg.norm(a, axis=-1)` differ in the last bit for about every ninth single vector: a change in the kit that looks harmless can break an identical rebuild.
- A volume that is sunk under the skin still lifts the skin as long as it lies nearer than its blend, also sideways. That made the dent in the snout and the groove on the rump.
- The text of the evidence (5 to 8 mm below the eye) and its table of head cuts (about 22 mm) contradict each other.
- None of this comes from a memory note; all of it was measured in this review.
