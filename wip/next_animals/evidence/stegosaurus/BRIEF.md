# Stegosaurus stenops: brief for sculptor and rigger
Checked pack, 26 December 2026. One real animal: NHMUK PV R36730 ("Sophie", Natural History Museum, London), a young adult, sex unknown. Every number here is also in `evidence.json` (same folder) with its source; all outlines and the long tables are only there. Start with `recommendation`; names in `code letters` without an ending are its blocks. Of 1,506 numbers, outlines and claims, 1,422 held, 71 were corrected, 12 rejected, and 1 could not be tested.
**Labels.** measured (m) = a paper, its data or a scan gives it. estimated (e) = scaled, computed, or read off a drawing. chosen (c) = nothing settles it; the range is what can be defended. Words like (M15) are source keys, list in section 15.
**World axes.** Metres; x forward from the hip joints, y to the animal's left, z up, ground at z = 0. The right side is the mirror image; only the plates differ (even numbers left, odd ones right). C1 to C13 neck, D1 to D14 back, S1 to S4 hips, Cd1 to Cd46 tail. Plate 1 is the first behind the head, 19 the last before the spikes.
**Bones.** `standing_bones_checked.npz` (v, f, bone, names; metres, world axes) holds the scanned skeleton in the pose of this brief; its left limb bones are mirror images of the right ones. Do not use the older `standing_bones_sophie.npz`, nor `skeleton.json`, `movement.json`, `surface.json`: they hold superseded numbers.
**What is real.** Skull, most of the backbone, the right limbs, 18 plates, 4 spikes. Replicas in the mount: left fore leg, both hands, left hip blade, right coracoid, tail vertebrae 4 to 19, plate 14, some small bones. Of the skin of this species only the bony grains of throat and neck are known; all scales come from relatives. All colours are chosen.
**First picture:** `figures/checked_animal_three_views.png` (side, top and front, with a scale bar).
## 1. What the check changed
| part | first version | now | why (source) |
|---|---|---|---|
| tail, limit to each side | 187.5 deg | 139.5 deg; 98 for a strike | at 187 deg no plate touches another, but the skin would slide 3 to 4.5 cm under the long plate feet; the only drawing with plates bends 85 deg (C98 Fig. 5B; own contact test) |
| neck up; tail down | 40; 90 deg | 28; 81 deg | with the horn on, plates 6 and 8 cut into each other above that; the same limit keeps the tail plates free (own contact test) |
| weight | 1,600 kg (1,500 to 2,060) | 1,680 kg (1,560 to 2,120) | sum of the published parts of this very skeleton; the 1,560 kg of the older study may stay (D25, B15) |
| centre of mass; weight on the hind legs | 0.42 m ahead, 0.12 below; 65 % | 0.38 to 0.43 m ahead, 0.13 to 0.25 below; 67 % (61 to 70) | two models had been mixed (D25) |
| length along the backbone | 5.56 m | 5.84 m | shorter than the straight length: added up again (M15-S1) |
| soles, length x width | hind 380 x 285, fore 177 x 270 mm | hind 330 x 297, fore 195 x 290 mm | bones with horn, side cover and pad; the older ones followed rules for track makers (hip height divided by 4) (M15, G14) |
| hind feet in the bone file and the sections | straight ahead | turned 20 deg outward | the text said so, the tables did not (Castanera2024) |
| shoulder blades | 8 to 12 cm off the ribs, as in the mount | turned 8 deg inward about the shoulder joint, upper end at (1.144, 0.302, 1.540) | they stuck out of the skin (M15-S1) |
| ribs D3 to D9 | lower ends up to 21 cm out of the skin | bent in | straightened by crushing (B15) |
| sections of the body | 37 stations | 39 stations, seven changed | bones stood out at shoulders and hip blades (M15-S1) |
| sections of the head | plain ellipses | exponent 3.2; tops at the rear up to 22 mm higher | brow and cheek corners lay bare (M15-S1) |
| feet of the plates | base middle 7 to 14 mm from the midline | 5 mm farther out (1 to 4, 7, 8), 10 mm (5, 6, 13 to 19) | smallest move that keeps all limits free with the horn on (own contact test) |
| plate 14 | taken as certain ("19 plates", labelled measured) | chosen, a separate object | 18 plates were found; one of two studies takes them for the whole series (GA20 p. 333) |
| horn of the spikes | 90 mm beyond the bone, 466 to 490 mm long | 40 mm beyond the bone, 416 to 440 mm long | the only argument from Stegosaurus itself says less than 10 mm, the old drawings about 40 (GA20 p. 362, G14) |
| bony grains of throat and neck | one kind, 13 mm | throat 22 mm, close; sides of the neck 13.4 mm | two finds from two places of the body (C98 p. 142, G14 pl. 22) |
| knee; elbow; elbow beside the shoulder joint | 166; 136 deg; 0.05 m | 165; 135 deg; 0.02 m | did not agree with the table of joints (M15-S1) |
| upper arm, inward | 15 deg | 22 deg | the walk needs 17; the relative Kentrosaurus had about 50 (ML10 p. 227) |
| face | "too short": eye socket 210 to 215 mm behind the beak tip | the scan is right: 182 to 185 mm | the long face came from photographs taken 30 to 40 deg from the front (M15-S1, L16) |
| front spikes move with | Cd36 | Cd35 | the vertebra on which the pair stands (M15-S1) |
| weight of adults | 2.4 to 2.9 t | 2.6 to 3.1 t | follows from the new weight (B15) |
| height of the shoulder joints, range | 0.80 to 0.90 in one table, 0.76 to 0.86 m in another | 0.76 to 0.90 m everywhere | one range for one thing (M15-S1) |
## 2. Size
| what | use | label | source | range or comparison |
|---|---|---|---|---|
| thigh bone, sets the scale | 0.868 m (right), 0.857 (left) | measured | M15 Table 3 | adults of the species over 1.0 m |
| length from beak to tail tip, straight | 5.7 m | estimated | M15, M15-S1 | 5.5 to 6.0; posed scan with horn on the beak; M15 give 5.5 to 6 m |
| length along the backbone, beak tip to tail tip | 5.84 m | estimated | M15-S1 | beak tip to head joint 0.353, head joint to the middle of C1 0.034, middles C1 to Cd46 5.402, rest of the tail 0.054 m |
| height of the hip joints | 1.48 m | estimated | M15-S1 | 1.45 to 1.51; thigh 0.767, shank 0.520, ankle 0.205 m, knee 165 degrees |
| height of the shoulder joints | 0.842 m | estimated | M15-S1 | 0.76 to 0.90; elbow at 110 degrees 0.76, a fully straight fore leg 0.88 to 0.90 m |
| hip joints to shoulder joints: forward; down | 1.34; 0.638 m | estimated | M15-S1, D25 | 1.27 to 1.42; 0.52 to 0.70; D25: 1.280 and 0.522 m |
| highest place of the back without plates | 1.895 m | estimated | M15-S1 | 1.86 to 1.92; at x -0.20; highest spine top 1.877 m |
| lowest place of the belly | 0.696 m | chosen | M15-S1, D25 | 0.62 to 0.80; at x 1.25, between the elbows; 0.70 to 0.73 from there to x 0.95 |
| greatest width with skin, over the front corners of the hip blades | 1.322 m | estimated | M15, M15-S1 | 1.28 to 1.36; at x 0.50; bone alone about 1.26 m |
| width over the ribs with skin | 0.976 m | estimated | M15-S1 | 0.94 to 1.02; at x 0.95 |
| width in front of the hip joints, the waist seen from above | 0.956 m | estimated | M15-S1 | at x 0.20, between the hip joints and the front corners of the hip blades |
| distance between the hip joints; between the shoulder joints | 0.518; 0.56 m | estimated | M15-S1 | 0.50 to 0.54; 0.46 to 0.60; balls of thigh bone and upper arm bone |
| height of the beak tip with horn | 1.085 m | chosen | M15-S1 | 0.6 to 1.3; relaxed stand |
| length of the head with beak | 0.375 m | measured | L16, M15-S1 | 0.37 to 0.39; bone; the horn of the beak adds 6 to 12 mm in front |
| greatest width of the skull bone; of the head with skin | 0.153; 0.184 m | measured | M15-S1 | skin: estimated |
| highest point of the animal: top of plate 13, bone; with horn | 2.38; 2.42 m | estimated | M15, M15-S1 | 2.30 to 2.45; 2.30 to 2.60; at x -0.58; bone height 616 mm, 111 mm of it in the skin, the plate leans outward |
| weight; volume without plates and spikes | 1,680 kg; 1.81 m3 | estimated | D25, B15 | 1,560 to 2,120 kg; 1.60 to 2.05 m3; the 1,560 kg of B15 may stay |
- **Full-grown animals** were 1.15 to 1.22 times as large: about 6.6 to 7 m long and 2.6 to 3.1 t (estimated: cube of the scale). Differences: shoulder blade and coracoid fused, elbow hook larger, spikes relatively longer (0.52 of the thigh bone in the type, 0.44 here) with a rough foot, plates in the same proportion.
## 3. Head and face
**Head axes.** mm; origin = ball at the back of the skull, world (2.483, 0.000, 1.239). hx forward along the skull, hy left, hz up. World: x = 2.483 + (hx cos t + hz sin t)/1000, y = hy/1000, z = 1.239 + (-hx sin t + hz cos t)/1000 with t = 20 degrees beak-down (chosen, 0 to 40 defensible). The face outlines `plan_*` of the pack have their own axes, see `frames`.
| landmark | hx, hy, hz | world | label | landmark | hx, hy, hz | world | label |
|---|---|---|---|---|---|---|---|
| neck joint | 0, 0, 0 | 2.483, 0.000, 1.239 | m | rear end of the wing behind the temple | -24, +-44, 9 | 2.464, +-0.044, 1.256 | m |
| beak tip, bone | 351, 0, -32 | 2.802, 0.000, 1.089 | m | first upper tooth | 278, +-26, -50 | 2.727, +-0.026, 1.096 | e |
| nostril, middle | 296, +-27, -12 | 2.757, +-0.027, 1.126 | m | last upper tooth | 178, +-40, -46 | 2.635, +-0.040, 1.134 | e |
| eye socket, middle | 124, +-62, -4 | 2.598, +-0.062, 1.193 | m | lower jaw: front tip, closed | 346, 0, -43 | 2.793, 0.000, 1.080 | m |
| top of the skull above the eye | 124, 0, 40 | 2.613, 0.000, 1.234 | m | lower jaw: lower edge at the front | 333, 0, -63 | 2.774, 0.000, 1.066 | m |
| highest point of the skull | 82, 0, 48 | 2.577, 0.000, 1.256 | m | lower jaw: lower edge below the nostril | 286, +-18, -67 | 2.729, +-0.018, 1.078 | m |
| cheek corner (jaw joint, left) | 39, +-62, -91 | 2.489, +-0.062, 1.140 | m | lower jaw: lower edge below the eye | 132, +-41, -99 | 2.573, +-0.041, 1.101 | m |
| widest point of the skull | 29, +-77, 12 | 2.514, +-0.077, 1.241 | m | lower jaw: rear end | 14, +-59, -108 | 2.460, +-0.059, 1.132 | m |
**Skin sections of the head** (`head.stations`, estimated; each a superellipse of exponent 3.2, not a plain ellipse; metres; the outer edge of brow and cheek lies on the bone, cut nothing off):
| x | top | bottom | half width | x | top | bottom | half width |
|---|---|---|---|---|---|---|---|
| 2.5 | 1.312 | 1.085 | 0.092 | 2.74 | 1.176 | 1.061 | 0.046 |
| 2.56 | 1.277 | 1.086 | 0.087 | 2.79 | 1.128 | 1.056 | 0.034 |
| 2.62 | 1.248 | 1.086 | 0.074 | 2.815 | 1.092 | 1.074 | 0.012 |
| 2.68 | 1.207 | 1.077 | 0.056 |  |  |  |  |
- **Length of the face**: keep the scan. Front rim of the eye socket 182 to 185 mm behind the beak tip = half of the head. Longer faces come from photographs taken 30 to 40 degrees from the front.
- **Beak** (chosen; outlines `plan_beak_upper_horn`, `plan_beak_lower_horn`): horn only on the toothless front. Upper: 60 mm back along the jaw edge, 55 mm above the nostril, only 31 mm right before it. Lower: 67 mm back; its edge hides 5 to 7 mm inside the upper one. 3 mm thick on the sides, 7 mm at the tip; width 52, 60, 66 mm at 10, 30 and 50 mm behind the bone tip. Edge radius 1.5 mm, shallow notch in the middle. No horn along the teeth.
- **Mouth** (chosen; `plan_mouth_line`): from the beak to 181 mm behind the tip, corner at (2.624, 0.051, 1.132). Closed: no tooth, gum or tongue to be seen. Low soft rim of small scales, no fleshy lips. Skin nearly straight between cheek bone and lower jaw: no puffed cheek, no cheek muscle. The jaw turns about the line through (2.489, +-0.062, 1.140).
- **Nostril** (estimated): 15 x 13 mm, slit-like oval at (2.764, 0.025, 1.116), low and in front, right behind the horn. The rest of the bony hole (49 x 23 mm) is covered by skin with a shallow dent.
- **Eye** (ball estimated, rest chosen): ball 50 mm (40 to 58), centre (2.589, 0.041, 1.195); visible opening 35 x 24 mm; iris 30 mm, brown amber; pupil round, 10 mm. Faces 22 degrees forward of straight sideways. Brow: low ridge of three rough scales of 25 x 17 mm that shades the upper third. Lids 5 to 6 mm thick, rim 1.5 to 2 mm, dark and moist.
- **Ear** (place estimated): shallow oval dent 10 x 14 mm at (2.478, 0.068, 1.231), no flap. **Throat**: skin hangs 15 to 25 mm below the bone between the lower jaws, no sack.
## 4. Neck, trunk and tail
**Sections** (`body_stations`, estimated: outline round the bones with muscle and skin, without limbs, plates and spikes). Bottom, top and widest place; 1/4, 1/2, 3/4 = half width at that share of the height between bottom and top. The pack gives the half width at 43 heights of each station and closed outlines `section_skin_x...`. Straight between stations.
| x | bottom | top | half width at z | 1/4 | 1/2 | 3/4 | x | bottom | top | half width at z | 1/4 | 1/2 | 3/4 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| -2.885 | 1.520 | 1.538 | 0.006 at 1.53 | 0.005 | 0.006 | 0.005 | 0.42 | 0.832 | 1.807 | 0.645 at 1.49 | 0.476 | 0.545 | 0.615 |
| -2.83 | 1.507 | 1.549 | 0.020 at 1.53 | 0.017 | 0.020 | 0.018 | 0.50 | 0.812 | 1.799 | 0.661 at 1.49 | 0.477 | 0.544 | 0.645 |
| -2.60 | 1.474 | 1.594 | 0.036 at 1.53 | 0.033 | 0.036 | 0.032 | 0.57 | 0.796 | 1.791 | 0.585 at 1.41 | 0.486 | 0.549 | 0.521 |
| -2.40 | 1.456 | 1.640 | 0.048 at 1.55 | 0.044 | 0.048 | 0.043 | 0.66 | 0.778 | 1.777 | 0.523 at 1.28 | 0.490 | 0.523 | 0.443 |
| -2.20 | 1.441 | 1.688 | 0.058 at 1.56 | 0.053 | 0.058 | 0.053 | 0.80 | 0.752 | 1.744 | 0.508 at 1.17 | 0.469 | 0.503 | 0.413 |
| -2.00 | 1.428 | 1.734 | 0.068 at 1.57 | 0.063 | 0.068 | 0.061 | 0.95 | 0.728 | 1.706 | 0.488 at 1.14 | 0.454 | 0.482 | 0.396 |
| -1.80 | 1.413 | 1.772 | 0.082 at 1.58 | 0.076 | 0.082 | 0.075 | 1.02 | 0.719 | 1.678 | 0.478 at 1.12 | 0.443 | 0.472 | 0.411 |
| -1.60 | 1.405 | 1.796 | 0.098 at 1.59 | 0.091 | 0.098 | 0.088 | 1.10 | 0.708 | 1.646 | 0.466 at 1.09 | 0.431 | 0.461 | 0.409 |
| -1.40 | 1.396 | 1.812 | 0.115 at 1.59 | 0.106 | 0.115 | 0.098 | 1.18 | 0.702 | 1.605 | 0.449 at 1.10 | 0.413 | 0.445 | 0.393 |
| -1.20 | 1.386 | 1.836 | 0.135 at 1.58 | 0.124 | 0.134 | 0.106 | 1.25 | 0.696 | 1.570 | 0.434 at 1.09 | 0.396 | 0.432 | 0.371 |
| -1.00 | 1.368 | 1.860 | 0.159 at 1.57 | 0.145 | 0.157 | 0.124 | 1.38 | 0.700 | 1.480 | 0.386 at 1.04 | 0.350 | 0.384 | 0.323 |
| -0.80 | 1.338 | 1.886 | 0.191 at 1.56 | 0.175 | 0.187 | 0.143 | 1.50 | 0.730 | 1.392 | 0.310 at 1.04 | 0.277 | 0.309 | 0.258 |
| -0.60 | 1.288 | 1.892 | 0.238 at 1.54 | 0.215 | 0.233 | 0.174 | 1.60 | 0.786 | 1.306 | 0.242 at 1.04 | 0.215 | 0.242 | 0.203 |
| -0.45 | 1.215 | 1.888 | 0.300 at 1.50 | 0.272 | 0.287 | 0.174 | 1.72 | 0.840 | 1.232 | 0.190 at 1.04 | 0.166 | 0.190 | 0.166 |
| -0.32 | 1.115 | 1.892 | 0.415 at 1.50 | 0.345 | 0.415 | 0.255 | 1.86 | 0.884 | 1.200 | 0.158 at 1.05 | 0.138 | 0.158 | 0.138 |
| -0.20 | 1.055 | 1.895 | 0.502 at 1.48 | 0.406 | 0.502 | 0.309 | 2.00 | 0.928 | 1.218 | 0.135 at 1.07 | 0.119 | 0.135 | 0.117 |
| -0.08 | 1.010 | 1.890 | 0.532 at 1.48 | 0.454 | 0.531 | 0.356 | 2.15 | 0.984 | 1.262 | 0.118 at 1.12 | 0.104 | 0.118 | 0.102 |
| 0.05 | 0.965 | 1.852 | 0.512 at 1.48 | 0.445 | 0.509 | 0.439 | 2.30 | 1.050 | 1.306 | 0.106 at 1.18 | 0.094 | 0.106 | 0.091 |
| 0.20 | 0.905 | 1.828 | 0.478 at 1.46 | 0.443 | 0.471 | 0.449 | 2.42 | 1.092 | 1.338 | 0.098 at 1.22 | 0.087 | 0.098 | 0.084 |
| 0.32 | 0.862 | 1.814 | 0.570 at 1.52 | 0.468 | 0.510 | 0.543 |  |  |  |  |  |  |  |
- **Shape**: the back is a narrow roof over the spines, never a flat table. The shelf of the hip blades is the widest place of the animal (1.322 m at x 0.50) and stands over a narrower belly; the trunk draws in to 0.956 m in front of the thighs. Deepest place of the belly at x 1.25 between the elbows and the ribs, z 0.696. Model the muscles into the sections and keep top, bottom, width and area within 10 mm and 5 per cent.
- **Skin on the bone** (least cover, mm): chevron 27 1.1, skull 1.5, foot left 2.3, foot right 2.3, hip block 3.7, hand left 4.4, hand right 4.4, rib D3 left 5.0, chevron 34 5.6. Do not smooth these places away.
- **Middle of the vertebra bodies** (estimated, x:z at y = 0): C1 2.45:1.23, C2 2.41:1.22, C3 2.37:1.21, C4 2.32:1.19, C5 2.22:1.16, C6 2.14:1.13, C7 2.06:1.11, C8 1.98:1.09, C9 1.89:1.07, C10 1.78:1.07, C11 1.69:1.08, C12 1.61:1.10, C13 1.51:1.14.
- D1 1.40:1.20, D2 1.34:1.24, D3 1.26:1.28, D4 1.17:1.33, D5 1.06:1.37, D6 0.96:1.40, D7 0.86:1.43, D8 0.77:1.46, D9 0.66:1.48, D10 0.55:1.50, D11 0.44:1.52, D12 0.34:1.54, D13 0.25:1.56, D14 0.18:1.56, S1 0.10:1.56, S2 0.03:1.55, S3 -0.04:1.55, S4 -0.12:1.55.
- Cd1 -0.19:1.54, Cd4 -0.39:1.57, Cd7 -0.58:1.59, Cd10 -0.79:1.60, Cd13 -1.03:1.61, Cd16 -1.25:1.61, Cd19 -1.47:1.60, Cd22 -1.68:1.59, Cd25 -1.88:1.59, Cd28 -2.02:1.59, Cd31 -2.20:1.58, Cd34 -2.36:1.56, Cd35 -2.40:1.56, Cd37 -2.52:1.55, Cd39 -2.60:1.54, Cd40 -2.63:1.54, Cd43 -2.74:1.53, Cd46 -2.83:1.53 (all 46 in `spine_centres`).
**Bony points that shape the skin** (left side; measured on the posed scan, the upper end of the shoulder blade estimated):
| place | x, y, z | place | x, y, z | place | x, y, z |
|---|---|---|---|---|---|
| front tip of the hip blade | 0.51, 0.62, 1.48 | lowest point of the shoulder girdle | 1.41, 0.22, 0.74 | shin, front crest below the knee | 0.08, 0.31, 0.50 |
| hip blade, outer edge half way to the tip | 0.30, 0.53, 1.53 | crest of the upper arm bone | 1.41, 0.43, 0.71 | ankle, outer knob | -0.08, 0.38, 0.24 |
| hip blade, narrowest place | 0.10, 0.40, 1.55 | elbow, tip of the ulna | 1.02, 0.32, 0.52 | ankle, inner knob | -0.04, 0.21, 0.23 |
| hip blade, flange above the hip joint | 0.00, 0.50, 1.53 | elbow, outer knob of the upper arm bone | 1.12, 0.39, 0.57 | thigh bone, outer corner below the hip blade | -0.02, 0.46, 1.43 |
| hip blade, widest point behind the joint | -0.10, 0.51, 1.51 | wrist, outer edge | 1.16, 0.35, 0.24 | front end of the pubis | 0.48, 0.29, 1.30 |
| hip blade, rear end | -0.29, 0.39, 1.51 | wrist, inner edge | 1.18, 0.20, 0.23 | rear end of the ischium | -0.28, 0.04, 1.19 |
| highest spine tops | -0.15, 0.00, 1.88 | knee, outer knob of the thigh bone | 0.05, 0.42, 0.73 | rear end of the pubis | -0.28, 0.04, 1.14 |
| upper end of the shoulder blade | 1.14, 0.30, 1.54 | knee, inner knob of the thigh bone | 0.05, 0.18, 0.71 |  |  |
| front corner of the shoulder girdle | 1.51, 0.17, 0.84 | knee, front edge of the thigh bone | 0.10, 0.28, 0.72 |  |  |
## 5. Limbs
**Joint centres** (`joints`, estimated on the posed scan; right side: y negative):
| joint | x, y, z | joint | x, y, z | joint | x, y, z |
|---|---|---|---|---|---|
| hip | 0.000, 0.259, 1.480 | hoof tip III bone | 0.112, 0.311, 0.012 | finger base III | 1.275, 0.332, 0.039 |
| knee | 0.051, 0.300, 0.716 | hoof tip IV bone | 0.029, 0.418, 0.015 | finger base IV | 1.244, 0.377, 0.056 |
| ankle | -0.045, 0.285, 0.205 | shoulder | 1.340, 0.280, 0.842 | finger base V | 1.190, 0.404, 0.074 |
| toe base II | 0.023, 0.216, 0.078 | elbow | 1.133, 0.301, 0.554 | jaw | 2.489, 0.062, 1.140 |
| toe base III | 0.023, 0.282, 0.065 | wrist | 1.190, 0.270, 0.175 | skull on neck | 2.483, 0.000, 1.239 |
| toe base IV | -0.040, 0.339, 0.068 | finger base I | 1.203, 0.239, 0.068 | beak tip bone | 2.803, 0.000, 1.089 |
| hoof tip II bone | 0.118, 0.183, 0.018 | finger base II | 1.274, 0.277, 0.045 |  |  |
- **Distances between joints** (measured on the scan): hip to knee 0.767, knee to ankle 0.520, shoulder to elbow 0.355, elbow to wrist 0.3845 m. These are NOT the bone lengths (0.868, 0.498, 0.450, 0.312). Estimated: ankle to toe base III 0.156, wrist to finger base II 0.155.
**Level cuts through the left limbs** (`limb_slices`, estimated; superellipse of exponent 2.4 inside the box; turn = the hind cut turns outward about the upright line through (-0.045, 0.285)):
| hind z | rear | front | inner y | outer y | turn | fore z | rear | front | inner y | outer y |
|---|---|---|---|---|---|---|---|---|---|---|
| 1.38 | -0.255 | 0.255 | 0.145 | 0.490 | 0 | 0.90 | 1.180 | 1.518 | 0.185 | 0.432 |
| 1.30 | -0.240 | 0.256 | 0.150 | 0.487 | 0 | 0.84 | 1.165 | 1.495 | 0.190 | 0.440 |
| 1.20 | -0.222 | 0.258 | 0.157 | 0.470 | 0 | 0.77 | 1.135 | 1.480 | 0.195 | 0.459 |
| 1.10 | -0.197 | 0.249 | 0.165 | 0.455 | 0 | 0.72 | 1.100 | 1.476 | 0.205 | 0.467 |
| 1.02 | -0.171 | 0.239 | 0.172 | 0.446 | 0 | 0.66 | 1.065 | 1.462 | 0.212 | 0.460 |
| 0.94 | -0.142 | 0.222 | 0.175 | 0.437 | 0 | 0.60 | 1.030 | 1.366 | 0.208 | 0.427 |
| 0.86 | -0.114 | 0.206 | 0.170 | 0.433 | 0 | 0.555 | 1.015 | 1.255 | 0.200 | 0.405 |
| 0.79 | -0.090 | 0.188 | 0.160 | 0.437 | 0 | 0.50 | 1.003 | 1.240 | 0.190 | 0.388 |
| 0.72 | -0.078 | 0.150 | 0.150 | 0.441 | 0 | 0.44 | 1.018 | 1.238 | 0.198 | 0.377 |
| 0.66 | -0.085 | 0.125 | 0.137 | 0.436 | 0 | 0.38 | 1.038 | 1.240 | 0.206 | 0.365 |
| 0.60 | -0.095 | 0.108 | 0.146 | 0.436 | 0 | 0.31 | 1.070 | 1.240 | 0.200 | 0.363 |
| 0.53 | -0.105 | 0.097 | 0.182 | 0.422 | 0 | 0.25 | 1.092 | 1.245 | 0.182 | 0.374 |
| 0.46 | -0.110 | 0.094 | 0.210 | 0.409 | 0 | 0.19 | 1.102 | 1.255 | 0.178 | 0.390 |
| 0.40 | -0.112 | 0.078 | 0.213 | 0.405 | 0 | 0.15 | 1.108 | 1.268 | 0.182 | 0.408 |
| 0.33 | -0.118 | 0.060 | 0.210 | 0.402 | 0 | 0.10 | 1.112 | 1.302 | 0.170 | 0.432 |
| 0.27 | -0.128 | 0.050 | 0.198 | 0.402 | 7.5 | 0.05 | 1.125 | 1.362 | 0.110 | 0.430 |
| 0.22 | -0.133 | 0.043 | 0.183 | 0.402 | 13.8 | 0 | 1.132 | 1.350 | 0.125 | 0.418 |
| 0.17 | -0.142 | 0.040 | 0.170 | 0.396 | 20 |  |  |  |  |  |
| 0.12 | -0.160 | 0.055 | 0.148 | 0.396 | 20 |  |  |  |  |  |
| 0.07 | -0.185 | 0.105 | 0.105 | 0.402 | 20 |  |  |  |  |  |
| 0.03 | -0.203 | 0.128 | 0.095 | 0.405 | 20 |  |  |  |  |  |
| 0 | -0.205 | 0.125 | 0.112 | 0.400 | 20 |  |  |  |  |  |
- **Into the body**: the hind cuts enter the trunk from z 0.92 and vanish in it at 1.32. The fore cuts enter from z 0.73; the uppermost still stands 0.10 m out at its front outer corner: let this bulge run out over the shoulder up to z 1.1. No step anywhere. Near the ground take the shape of the hand from the outline `left_fore_sole`, not from the box.
## 6. Feet and hands
- **Hind sole** (estimated; outline `left_hind_sole`, world axes, mm): 330 x 297 mm (300 to 380 x 250 to 300), turned 20 degrees outward (chosen, 10 to 35). Three short blunt toes, free for 60 to 80 mm: II inner, III middle, IV outer (weaker, 58 mm further back). One soft heel pad 45 to 60 mm thick, rear edge upright as in an elephant.
- **Fore sole** (estimated; `left_fore_sole`): 195 x 290 mm (177 to 205 x 240 to 300), half moon, hollow behind by 30 to 35 mm, turned 20 degrees outward. The five hand bones stand upright in a half ring inside one cover, like a column; no free fingers.
- **Hooves** (length x width x height, mm; outlines `left_hind_hoof_II` to `left_fore_hoof_II`; side view `plan_hoof_hind_III_side`): hind II 84 x 68 x 50, III 80 x 68 x 48, IV 72 x 62 x 44; fore I 68 x 70 x 48, II 72 x 72 x 50. Fore I sits 10 to 20 mm above the ground. Digits III to V of the hand: only soft swellings of 3 to 5 mm.
- **Shape of a hoof** (chosen): low blunt spade, wedge from the side; the top falls 15 to 25 degrees, then turns down and ends nearly upright in the lowest 20 mm; worn edge radius 4 to 6 mm; skin covers the rear 25 mm. Horn over the bone: 8 mm at the sides, 10 in front, 14 below. Not: claws, long nails, a fourth hind toe, hooves on fingers III to V.
- **The hands of the scan are replicas** whose inner finger points to the midline: turn finger I forward until it ends under hoof I.
## 7. Plates and spikes
**Placing a plate.** p = pitch of the foot line (front end up +), l = lean outward, s = +1 left, -1 right. forward = (cos p, 0, sin p); up = (-sin p cos l, s sin l, cos p cos l). A point (X, Y) in mm of the outline `plate_NN_side` (bone) or `plate_NN_living_horn` (with horn) stands at base + X/1000 forward + Y/1000 up. The bases are final: do not move them again. Make every plate a separate object.
| no., side, over | base x, y, z | p / l | bone height x length | in the skin | free, with horn | thick: foot, middle, top | top z |
|---|---|---|---|---|---|---|---|
| 1 right C2 | 2.399, -0.012, 1.297 | 14.4 / 5 | 99 x 45 | 33 (32) | 74 x 52 | 15, 12, 8 | 1.40 |
| 2 left C3 | 2.351, 0.012, 1.280 | 16.7 / 5 | 109 x 48 | 36 (37) | 82 x 56 | 11, 14, 10 | 1.39 |
| 3 right C4 | 2.299, -0.014, 1.266 | 17.1 / 5 | 109 x 54 | 36 (36) | 81 x 61 | 19, 14, 8 | 1.38 |
| 4 left C5 | 2.242, 0.013, 1.247 | 17.2 / 6 | 121 x 57 | 39 (39) | 91 x 64 | 14, 13, 9 | 1.37 |
| 5 right C5 | 2.158, -0.020, 1.226 | 16.3 / 8 | 118 x 162 | 35 (34) | 92 x 170 | 30, 23, 10 | 1.33 |
| 6 left C7 | 2.034, 0.019, 1.191 | 13.2 / 15 | 125 x 185 | 35 (34) | 100 x 192 | 21, 17, 9 | 1.32 |
| 7 right C9 | 1.882, -0.017, 1.150 | 3.9 / 14 | 262 x 199 | 52 (52) | 230 x 213 | 20, 15, 11 | 1.42 |
| 8 left C11 | 1.704, 0.018, 1.167 | -15.9 / 13 | 353 x 283 | 67 (66) | 314 x 301 | 30, 16, 14 | 1.53 |
| 9 right D1 | 1.479, -0.010, 1.302 | -35.3 / 14 | 461 x 376 | 83 (82) | 415 x 400 | 26, 16, 14 | 1.72 |
| 10 left D5 | 1.161, 0.012, 1.516 | -24.4 / 13 | 496 x 473 | 89 (90) | 447 x 498 | 34, 22, 18 | 1.99 |
| 11 right D9 | 0.730, -0.012, 1.675 | -12.6 / 15 | 469 x 488 | 84 (82) | 420 x 515 | 26, 16, 12 | 2.18 |
| 12 left D13 | 0.253, 0.014, 1.734 | -6 / 14 | 487 x 464 | 88 (84) | 436 x 491 | 33, 17, 12 | 2.26 |
| 13 right Cd3 | -0.257, -0.024, 1.783 | 1.4 / 11 | 616 x 584 | 111 (92) | 548 x 621 | 23, 20, 14 | 2.42 |
| 14 left Cd10 | -0.774, 0.020, 1.783 | 3.7 / 13 | 580 x 600 | 104 (92) | 516 x 641 | 41, 22, 19 | 2.37 |
| 15 right Cd16 | -1.260, -0.019, 1.733 | 6.8 / 13 | 530 x 446 | 95 (84) | 472 x 471 | 32, 17, 13 | 2.27 |
| 16 left Cd22 | -1.672, 0.023, 1.719 | 6.8 / 11 | 373 x 428 | 67 (61) | 332 x 456 | 38, 20, 14 | 2.09 |
| 17 right Cd27 | -1.988, -0.023, 1.689 | 11.8 / 12 | 239 x 272 | 45 (37) | 210 x 282 | 24, 15, 11 | 1.92 |
| 18 left Cd31 | -2.182, 0.023, 1.654 | 13.2 / 8 | 169 x 206 | 36 (28) | 144 x 218 | 25, 17, 10 | 1.81 |
| 19 right Cd33 | -2.324, -0.022, 1.632 | 13.5 / 6 | 96 x 114 | 24 (18) | 78 x 117 | 17, 14, 10 | 1.73 |
- mm except base and top. **Labels**: bone size, outline and thickness measured (plate 14: chosen after the type); place along the back estimated (range +-0.05 m); side, lean (0 to 25 defensible), depth and horn chosen. In the skin: at the middle line of the back; in brackets where the blade meets the plain section beside it: let the skin rise by the difference as a collar 20 to 40 mm high.
- **Number**: 18 plates were found. No. 14 fills a gap that one study sees (M15) and another denies (GA20). For 18 plates leave it out and use `plates.variant_with_18`. The type and the Denver skeleton have 17 preserved. **Side**: a mirror image is equally defensible. **Facing**: longer slope and overhang point to the REAR.
- **Horn over the bone** (chosen): tip + 8.5 per cent of the bone height (8 to 52 mm; 0 to 33 per cent defensible), front and rear edges + 3 per cent (4 to 15 mm), faces + 3 mm (1 to 6, 17 to 19) or + 4 mm. Gaps between the bone fingers of the edge are bridged by one smooth line. Edge of a large plate 2.5 mm thick, 5 at 5 mm, 9 at 15 mm, 12 at 30 mm inward.
| zone of the plate | where | colour (chosen) | relief | roughness |
|---|---|---|---|---|
| collar | skin, 20 to 40 mm high on both faces and round the front and rear ends | collar #4c382a | scales of 8 mm (5 to 12), two or three folds parallel to the foot | 0.75 |
| base band | 0 to 15 per cent of the free height | plate_base #543d2b | thin horn edge over the skin, grooves half hidden under dust | 0.60 |
| centre, outer face | 15 to 75 per cent of the free height | plate_centre #805d3c, plate_streak #573c28 | grooves from base to tip, 2 to 4 mm apart, at most 0.5 mm deep; low swells 8 to 25 mm apart that fan out toward the tip, with dark streaks | 0.48 |
| centre, inner face | as before, face toward the midline | plate_centre_inner #755436, plate_streak #573c28 | the same, about 10 per cent darker, cleaner | 0.45 |
| upper zone | 75 to 100 per cent of the free height without the edge | plate_upper #94744e | the same grooves, closer | 0.42 |
| edge band | outermost 6 to 24 mm (0.04 of the bone height) of front, rear and apex | plate_edge #ad9169, plate_rim #bda680 | lines run out over the edge; outermost 3 mm rubbed smooth | 0.38 |
| small plates of the neck (1-6) and tail end (18-19) | whole free part; colour half way between the two | plate_base #543d2b, plate_centre #805d3c | lines 2 to 3 mm apart, 0.3 mm deep; no strong streaks | 0.55 |
- **Why horn**: impression on a plate of Hesperosaurus, smooth with fine parallel lines (measured, CT2010); the authors call it an interpretation. Not: blood-red veins, scales, bone texture, holes, eye spots, teeth along the edge.
**Spikes** (`spikes`): point at distance s from the base = base + s direction; width front to back along `front_edge_unit`.
| spike | over | base | direction | rise / outward | bone, with horn, free mm | tip with horn | front to back x side at 2, 25, 50, 75, 95 % of the free length |
|---|---|---|---|---|---|---|---|
| left front | Cd35 | -2.410, 0.029, 1.597 | -0.50, 0.76, 0.42 | 25 / 57 | 378, 440, 380 | -2.63, 0.36, 1.78 | 87x59, 71x54, 51x44, 35x33, 14x14 |
| right front | Cd35 | -2.410, -0.029, 1.597 | -0.50, -0.76, 0.42 | 25 / 57 | 378, 437, 377 | -2.63, -0.36, 1.78 | 84x57, 69x52, 48x41, 31x29, 13x13 |
| left rear | Cd39 | -2.597, 0.022, 1.568 | -0.67, 0.58, 0.46 | 28 / 41 | 348, 420, 380 | -2.88, 0.27, 1.76 | 53x56, 58x59, 44x44, 29x29, 13x13 |
| right rear | Cd39 | -2.597, -0.022, 1.568 | -0.67, -0.58, 0.46 | 28 / 41 | 348, 416, 376 | -2.87, -0.27, 1.76 | 55x58, 50x51, 39x39, 31x31, 13x13 |
- **Labels**: bone measured, place and direction estimated, horn chosen (40 mm beyond the completed bone tip; 5 to 130 defensible). The skin rises as a mound round each foot, 47 mm along the front and 29 mm along the rear spikes. Front pair: blunt keel on the front edge up to half the length. Tip radius 5 mm.
- **Zones** (chosen): collar (skin 20 to 30 mm high): collar #4c382a, roughness 0.75; foot (0 to 30 per cent of the free length): spike_base #66503c, roughness 0.50; middle (30 to 70 per cent): spike_middle #9e8767, roughness 0.42; tip (70 to 100 per cent): spike_tip #4c3d30, roughness 0.28. Lengthwise lines 2.5 to 3.4 mm apart at the foot, fading to the middle, none at the tip.
## 8. Skin
Scale sizes are distances from centre to centre, groove included. Small = ground scales, typical (range), mm. Large = single domed scales: size (range), distance from one to the next. Folds: distance; depth. l. = label of the region (`skin_map`; polygons `region_NN`; picture `figures/plan_skin_regions_NHMUK_R36730.png`). Measured on skin: only ribs (Hesperosaurus, CT2010), upper arm and elbow (Gigantspinosaurus, Xing2008), sole (track casts, Guillaume2022), grains of neck and throat (S. stenops, G14, C98).
| region | small | large | folds | l. | region | small | large | folds | l. |
|---|---|---|---|---|---|---|---|---|---|
| 1 snout behind the beak | 4 (3 to 6) | - | 8 to 12; 1 to 2 | c | 20 thigh | 5.5 (4 to 8) | 14 (10 to 18), 150 | - | c |
| 2 edge of the mouth | 3 (2 to 4) | - | - | c | 21 knee | 6.5 (5 to 9) | - | 15 to 60; 2 to 13 | c |
| 3 cheek and side of the lower jaw | 4.5 (3 to 6) | - | 10 to 15; 2 to 3 | c | 22 shin and calf | 5 (4 to 7) | - | - | c |
| 4 brow | 4.5 (3 to 6) | 25 (20 to 30), 29 | - | c | 23 ankle and top of the hind foot | 5.5 (4 to 8) | - | 17 to 30; 3 to 7 | c |
| 5 top and rear of the head | 5 (4 to 8) | - | - | c | 24 upper arm | 7.5 (5.7 to 9.2) | 18 (14.3 to 24.4), 70 | - | e |
| 6 eyelids | 2 (1.5 to 3) | - | 3 to 4; 0.5 to 1 | c | 25 elbow | 7.5 (5.7 to 9.2) | 16 (14.3 to 17), 60 | 27 to 54; 7 to 13 | e |
| 7 throat under the lower jaw | 4 (3 to 5) | 22 (4 to 29), 24 | 15 to 30; 3 to 5 | c | 26 forearm | 6 (4 to 9) | - | one; 8 to 12 | c |
| 8 under side of the neck | 3.5 (2.5 to 5) | - | 35 to 60; 5 to 10 | c | 27 wrist and back of the hand | 5 (4 to 7) | - | 17 to 30; 3 to 6 | c |
| 9 side of the neck | 4 (3 to 5) | 14 (8 to 35), 15 | 60 to 120; 3 to 5 | c | 28 tail root, side | 5 (4 to 7) | 16 (12 to 20), 120 | 40 to 75; 3 to 8 | c |
| 10 top of the neck | 6 (4 to 10) | - | 25 to 40; 2 to 4 | c | 29 middle of the tail | 5 (3.5 to 7) | 13 (10 to 16), 150 | 30 to 50; 1 to 3 | c |
| 11 shoulder | 6.5 (5 to 9) | 19 (14 to 24), 80 | 90 to 140; 4 to 8 | c | 30 end of the tail | 5 (4 to 7) | - | 25 to 40; 1 to 3 | c |
| 12 chest and foot of the neck in front | 5 (4 to 7) | - | 120 to 180; 10 to 15 | c | 31 under side of the tail and vent | 4 (3 to 6) | - | 40 to 75; 3 to 8 | c |
| 13 back beside the plates | 5.5 (4 to 8) | 17 (12 to 24), 90 | - | c | 32 sole and edge of the hind foot | 4 (2 to 7) | - | 15 to 25; 1 to 2 | e |
| 14 upper flank | 4.5 (2 to 7) | 15 (10 to 20), 105 | - | e | 33 sole and edge of the fore foot | 4 (2 to 7) | - | - | e |
| 15 lower flank | 4 (2 to 7) | - | - | e | 34 collar at the foot of a plate | 8 (5 to 12) | - | 6 to 12; 2 to 4 | c |
| 16 belly | 3 (2 to 5) | - | 40 to 70; 3 to 6 | c | 35 collar at the foot of a spike | 8 (5 to 12) | - | 8 to 12; 2 to 3 | c |
| 17 behind the arm and armpit | 2.7 (2 to 4) | - | 80; 8 to 15 | c | 36 seam behind the horn beak | 2.5 (2 to 3) | - | - | c |
| 18 hip and rump | 5.5 (4 to 8) | 17 (12 to 24), 100 | one; 12 to 20 | c | 37 band above the hooves | 4 (3 to 5) | - | 8 to 12; 2 to 3 | c |
| 19 groin and web before the thigh | 2.5 (2 to 4) | - | one; 20 to 30 | c | 38 ear patch | 2 (1.5 to 3) | - | - | c |
- **Pattern** (chosen, built from measured parts; `figures/plan_skin_patches.png`): net of six-sided low domes, 1.17 times as long as wide, sizes +-14 per cent, centres moved at random by a tenth; one set of rows rises forward at 45 to 50 degrees on the lower flank, no clear rows above; no overlap, no keel. Groove 0.5 to 0.8 mm wide and 0.5 to 1 mm deep (measured on Gigantspinosaurus). Height of small scales 0.3 to 0.9 mm, large ones 1.5 to 3 mm, each inside a ring of 9 to 14 small scales.
- **From far the animal looks finely grained, nearly smooth, like a black rhinoceros.** Do not enlarge the scales to make them visible; show them in a close picture (0.5 mm per pixel or finer). A texture needs 0.8 to 0.9 mm per pixel for 4.5 mm scales; the skin has about 13 m2.
- **Bony grains** (put on: chosen; none were found with Sophie). Throat, between and behind the lower jaws, 0.4 x 0.2 m on each side: six-sided, in rosettes, 22 mm (15 to 28), 1,700 per m2, gaps 5 mm (measured on the Denver skeleton, C98). Sides of the neck from the plate feet to one fifth above the lower line: rounder, 13.4 mm (8 to 21), 3,200 per m2, gaps 2 to 6 mm (measured on the type, G14). One flat scale over each. Nowhere else on the body.
- **Folds** (all chosen, after living rhinoceroses; lines `fold_NN`, `figures/plan_folds_NHMUK_R36730.png`): only seven large ones in the side view, everything between is smooth. Length and depth in mm: flank fold before the thigh 520, 20 to 30; behind the upper arm front 382, 10 to 15; behind the upper arm rear 293, 8 to 12; above the forearm 217, 8 to 12; foot of the neck rear 389, 10 to 15; foot of the neck front 283, 6 to 10; between thigh and tail 356, 12 to 20. A fold is a soft wave with a narrow dark bottom, 1.3 to 2.5 times as wide as deep; never evenly spaced. Knee and elbow three short ones each, rings at ankle and wrist 17 to 30 mm apart.
## 9. Colour: all chosen, nothing is known for Stegosaurus
sRGB 0 to 1 (`colours`; picture `figures/plan_colours_side_NHMUK_R36730.png`). Guides: Borealopelta (reddish brown above, pale below, pale long spine; Brown2017cb), Psittacosaurus (Vinther2016), living rhinoceros, turtle, cattle horn.
| part | sRGB | hex | part | sRGB | hex | part | sRGB | hex |
|---|---|---|---|---|---|---|---|---|
| back strip | 0.28, 0.20, 0.15 | #493428 | tail under: under side of the tail to its middle | 0.53, 0.43, 0.34 | #876f57 | hoof rim: worn lower edge of the hooves | 0.45, 0.39, 0.31 | #73634f |
| back: back and upper flank above 0.72 of the trunk height | 0.34, 0.25, 0.19 | #554030 | tail end: end of the tail round the spikes | 0.30, 0.23, 0.17 | #4c392d | beak: horn beak | 0.26, 0.21, 0.17 | #42372d |
| flank: middle of the flank | 0.42, 0.33, 0.25 | #6b5340 | collar: skin collar at plates and spikes | 0.30, 0.22, 0.17 | #4c382a | beak edge: cutting edge of the beak | 0.46, 0.39, 0.29 | #75624a |
| flank low: low flank | 0.50, 0.41, 0.32 | #806750 | plate base: lowest 15 per cent of the plates | 0.33, 0.24, 0.17 | #543d2b | iris: iris | 0.52, 0.33, 0.14 | #855424 |
| belly: belly | 0.60, 0.51, 0.41 | #998267 | plate centre: centre of the outer face | 0.50, 0.36, 0.23 | #805d3c | iris rim: outer part of the iris | 0.30, 0.18, 0.09 | #4c2f16 |
| leg upper: thigh and upper arm | 0.39, 0.29, 0.23 | #624b3a | plate streak: streaks along the vessel grooves | 0.34, 0.23, 0.15 | #573c28 | pupil: pupil | 0.02, 0.02, 0.01 | #050504 |
| leg lower: shin | 0.33, 0.26, 0.21 | #544336 | plate upper: upper quarter | 0.58, 0.46, 0.30 | #94744e | lid rim: lid edge | 0.16, 0.12, 0.10 | #29201b |
| foot skin: feet | 0.30, 0.24, 0.20 | #4c3e33 | plate edge: edge band | 0.68, 0.57, 0.41 | #ad9169 | nostril: inside of the nostril | 0.14, 0.10, 0.08 | #241814 |
| leg inner: inner sides of the legs | 0.50, 0.41, 0.33 | #806953 | plate rim: outermost 3 mm | 0.74, 0.65, 0.50 | #bda680 | mouth: inside of the mouth | 0.50, 0.35, 0.32 | #805952 |
| head mask: snout behind the beak | 0.25, 0.19, 0.15 | #403026 | plate centre inner: centre of the inner face | 0.46, 0.33, 0.21 | #755436 | dust: dry dust on the back | 0.62, 0.54, 0.42 | #9e886b |
| cheek: cheek and side of the lower jaw | 0.37, 0.28, 0.22 | #5e4938 | spike base: lowest third of the spikes | 0.40, 0.32, 0.23 | #66503c | mud dry: dried mud on the legs | 0.40, 0.39, 0.31 | #66624f |
| throat | 0.56, 0.47, 0.36 | #8f785d | spike middle: middle of the spikes | 0.62, 0.53, 0.41 | #9e8767 | mud wet: wet mud on hooves and soles | 0.22, 0.21, 0.17 | #38362a |
| neck ossicle: flat scales over the bony grains | 0.50, 0.42, 0.34 | #806b55 | spike tip: upper third | 0.30, 0.24, 0.19 | #4c3d30 |  |  |  |
| large scale: large domed scales on back | 0.39, 0.30, 0.23 | #624c3b | hoof: hooves | 0.28, 0.24, 0.20 | #473d34 |  |  |  |
- **Pattern**: h = height on the trunk between belly line (0) and ridge (1). Above 0.93 back strip, at 0.72 back, at 0.50 flank, at 0.30 flank low, below 0.14 belly; soft change, borders wander by 0.03 to 0.05. Four to six vague darker saddles over the back, 0.2 to 0.4 m wide, at most 15 per cent darker. Dark mask on snout and brow, pale throat, last quarter of the tail dark all round, inner legs pale. No two plates alike: mean tone +-4 to 6 per cent.
- **Dirt**: dust on back, plate feet and brow; olive-grey mud on the legs to 0.15 to 0.30 m. **Not**: sharp stripes, rows of spots, bright red, blue or green. **As defensible**: a nearly even grey-brown animal, or much stronger show colours in the plates.
- **Roughness** (0 mirror, 1 matt): ground scales, top 0.60, grooves and folds 0.80, large scales, top 0.50, flat neck scales, top 0.52, collars 0.75, beak 0.40, beak edge 0.32, hooves 0.60, eye (wet) 0.05, lid rim 0.35, wet mud 0.30, dust 0.95. Metal 0. Only the outermost 10 to 50 mm of the large plates shine through faintly against the sun.
- **Setting** (chosen after Gee2025, Richmond2023): Shell, Wyoming, 150 million years ago, then about 47 degrees north. Edge of a pond on damp olive-grey mud, wall of giant araucarias (65 to 78 m high, measured nearby) 40 to 80 m behind, ferns, horsetails, cycads, few tree ferns. Late morning, sun 45 to 50 degrees high, thin haze. No grass, flowers, broad-leaved trees, palms or desert.
## 10. Posture and motion
- **Standing** (estimated; pose chosen; degrees, limb angles from straight down between joint centres): thigh 4 (0 to 8) forward, knee inside angle 165 (160 to 172), shank 11 (6 to 14) back, foot 18 (10 to 25) forward; upper arm 36 (30 to 45) back, elbow 135 (110 to 145), forearm 9 (0 to 12) forward, hand 10 (0 to 15) forward. Feet 0.285 (0.21 to 0.29) m and hands 0.27 (0.25 to 0.31) m beside the midline. Tail level, neck in a gentle S.
**Limits of the limbs** (`joint_limits`; degrees; "swing" values of the rig count from the standing pose, these here from the zero in the third column):
| joint | limit | zero | in the walk | l. | joint | limit | zero | in the walk | l. |
|---|---|---|---|---|---|---|---|---|---|
| skull down / up | -25 to 15 | standing pose | +-1 | c | fingers up / down | -50 to 20 | level on the ground | 40 up at take-off | c |
| jaw open | 0 to 20 | closed | 0 | c | thigh back / forward | -32 to 48 | straight down | -9 to 27 | e |
| shoulder blade swing | -5 to 5 | standing pose | +-4 | c | thigh in / out | -10 to 20 | vertical plane | +-6 | e |
| upper arm back / forward | -75 to 0 | straight down | -60 to 0 | e | knee inside angle | 60 to 175 | 180 = straight | 128 to 167 | e |
| upper arm in / out | -22 to 30 | vertical plane | 17 in, 18 out | e | ankle down / up | -20 to 70 | in line with the shank; standing 29 | 0 to 43 | e |
| elbow inside angle | 60 to 170 | 180 = straight | 95 to 167 | e | ankle tilt (rig) | -10 to 10 | standing pose | 7 each way | c |
| wrist forward / back | -15 to 55 | in line with the forearm | 0 to 45 back | c | toes up / down | -55 to 25 | level on the ground | 42 up at take-off | c |
| wrist tilt (rig) | -20 to 22 | in line with the forearm | 16 in, 15 out | c |  |  |  |  |  |
- Skull also 20 to each side, 15 roll. The forearm cannot turn (measured, Maidment and Barrett 2014). **Wrist and ankle tilt: the animal could do about 8**; the rest is a technical margin so that the feet of a stiff rig lie flat. Never show it. Nothing is published for neck up and down, jaw, wrist and toes of any stegosaur.
- **Backbone, each real joint** (chosen; sideways, up, down): neck C1 to C5 6, 4, 4; C5 to C8 6, 2, 4; C8 to D1 6, 1, 7. Back 2, 2, 3. Tail Cd1 to Cd6 1.5, 2, 1.8; Cd6 to Cd20 2, 2, 1.8; Cd20 to Cd46 4, 2, 1.8. **Sums**: neck 78, 28, 70; back 26, 26, 39; tail 139.5, 90, 81. A strike uses 0.7 of the tail limit = 98 degrees.
- **Neck rule**: sideways / 78 + up / 28 at most 1, or plates 6 and 8 cut into each other. Down is free with any side; back and tail are free in every combination.
**Small rig** (`small_rig`): 25 joints instead of 71, each with the sum of the real joints it covers; every plate and spike hangs on exactly one body.
| body | pivot x, z | side, up, down | carries | body | pivot x, z | side, up, down | carries |
|---|---|---|---|---|---|---|---|
| back_1 | 0.295, 1.549 | 6, 6, 9 | - | caudals_3 | -0.490, 1.582 | 3.5, 4, 3.6 | - |
| back_2 | 0.609, 1.490 | 4, 4, 6 | plate 11 | caudals_4 | -0.683, 1.598 | 6, 6, 5.4 | plate 14 |
| back_3 | 0.816, 1.445 | 4, 4, 6 | - | caudals_5 | -0.907, 1.611 | 6, 6, 5.4 | - |
| back_4 | 1.012, 1.387 | 4, 4, 6 | plate 10 | caudals_6 | -1.139, 1.615 | 6, 6, 5.4 | plate 15 |
| back_5 | 1.215, 1.305 | 8, 8, 12 | plate 9 and the shoulders | caudals_7 | -1.363, 1.608 | 6, 6, 5.4 | - |
| cervicals_1 | 1.455, 1.168 | 9, 1.5, 10.5 | - | caudals_8 | -1.573, 1.599 | 10, 6, 5.4 | plate 16 |
| cervicals_2 | 1.649, 1.089 | 9, 1.5, 10.5 | plate 8 | caudals_9 | -1.849, 1.590 | 20, 10, 9 | plate 17 |
| cervicals_3 | 1.839, 1.072 | 12, 2, 14 | plate 7 | caudals_10 | -2.045, 1.586 | 16, 8, 7.2 | plate 18 |
| cervicals_4 | 1.934, 1.083 | 12, 3, 11 | plate 6 | caudals_11 | -2.279, 1.572 | 8, 4, 3.6 | plate 19 and the front spikes |
| cervicals_5 | 2.099, 1.120 | 12, 4, 8 | plate 4, 5 | caudals_12 | -2.434, 1.558 | 12, 6, 5.4 | - |
| cervicals_6 | 2.271, 1.171 | 24, 16, 16 | plate 1, 2, 3 and the skull | caudals_13 | -2.533, 1.546 | 12, 6, 5.4 | rear spikes |
| caudals_1 | -0.222, 1.550 | 3, 4, 3.6 | plate 13 | caudals_14 | -2.679, 1.532 | 28, 14, 12.6 | - |
| caudals_2 | -0.358, 1.566 | 3, 4, 3.6 | - |  |  |  |  |
- Plate 12 stays on the trunk (hips). Limbs: scapula (0.3 of the way down the blade), fore_upper, fore_lower, manus, fingers; hind_upper, hind_lower, pes, toes; pivots at the joint centres. Limits and walk in the form of the shared kit: `starting_values`. Blend the skin over the whole length of a plate foot (0.4 to 0.6 m); **never bend a plate**.
| pose (`named_poses`) | neck left, up | tail left, up | skull left, up | beak tip | highest spike tip | note |
|---|---|---|---|---|---|---|
| standing at rest | 4, -2 | -6, 0 | 4, -2 | 2.79, 0.08, 1.05 | -2.66, 0.26, 1.78 | left hind 0.10 and right fore 0.10 m ahead, right hind 0.08 and left fore 0.05 m back |
| feeding low | 0, -57 | 0, -3 | 0, 15 | 2.46, 0.00, 0.20 | -2.62, 0.36, 1.80 | trunk 3 down in front, elbow 111 |
| tail raised to strike | 65, 4.2 | 97.6, 41.9 | 15, 0 | 2.34, 0.82, 1.06 | -2.12, 1.19, 2.73 | trunk 1.5 down in front, fore legs 12 outward, elbow 124 |
| head high, watching | 0, 24 | 0, 0 | 0, 10 | 2.78, 0.00, 1.44 | -2.63, 0.36, 1.78 |  |
| looking back | 78, 0 | 0, 0 | 15, 0 | 2.20, 0.90, 1.09 | -2.63, 0.36, 1.78 | optional |
- Strike as a movement (estimated): from 98 degrees on one side to 98 on the other in 1.0 s (0.6 to 1.5), slow at both ends; spike tips 4.1 (front) and 5.1 m/s (rear) in the middle. Rearing is a hypothesis without any track or bone: not shown.
- **Walk** (`walk`; estimated from trackways): stride 1.15 m (1.05 to 1.30), 2 s (1.8 to 2.6), speed 0.575 m/s (0.45 to 0.75), feet on the ground 0.74; 0.70 of the time (hind; fore). Landing: left hind 0, left fore 0.23, right hind 0.50, right fore 0.73 of the stride. Toes land first, 6 degrees up.
- Prints beside the midline: feet 0.21 m (0.17 to 0.25), hands 0.285 m (0.25 to 0.32), turned 25 outward (measured on trackway 1CA: 15 to 35). Lift of the toe joint 0.075 behind, 0.084 m in front.
- Body in the walk: hips 1.412 to 1.466 m high, lowest at 0.12 and 0.62 of the stride; shoulders 5 cm lower than in standing; sideways +-0.09 m, farthest left at 0.45; roll +-2.2, turn +-2.5 degrees; head nods 4 cm. The tail follows passively, about 1.5 degrees to each side in every third of its length, later toward the tip. Before a hind foot is lifted in standing the body must move at least 0.11, better 0.13 m to the other side.
- **Weight of the parts** (`masses`; measured on the published model of this skeleton, D25; kg): head 6.5, neck 50.7, trunk with hips and shoulders 1053.4, tail 249.1, each upper arm 22.9, each forearm 10.8, each hand 6.7, each thigh 89.7, each shank 23.6, each foot 4.3, plates and spikes (already inside) 97.1. Sum 1,676. Centre of mass 0.38 to 0.43 m ahead of and 0.13 to 0.25 m below the hip joints; 67 per cent (61 to 70) of the weight on the hind legs. For 1,560 kg multiply all by 0.931.
## 11. Checks for the finished mesh
- [ ] Straight length 5.70 m, hips 1.48, shoulders 0.842, back 1.895, belly 0.696, plate 13 with horn 2.42 m high; widest place 1.322 m at x 0.50 (all +-0.01).
- [ ] Every bone of `standing_bones_checked.npz` inside the skin (plates and spikes not counted). Soles on z 0, joints within 2 per cent of the distances in section 5.
- [ ] Volume without plates and spikes 1.60 to 2.05 m3; with the densities of `masses` the weight lies inside 1,560 to 2,120 kg.
- [ ] Left and right alike except the plates. 19 plates, no two of one shape, each 24 to 111 mm deep in the back; large ones at most 38 mm thick at the foot (no. 14: 41).
- [ ] At all limits and in all named poses no plate touches another: least gap 16 mm between bones, 3 mm with horn (plates 6 and 8, neck to the left); front spikes stay 9 mm clear of plate 19 in the standing pose.
- [ ] In the walk no foot slides and no joint leaves its limits (tested with `starting_values`: feet at most 0.01 mm off, 73 joints).
- [ ] The pack itself passed 143 tests from its own numbers (`check_summary.self_check`).
## 12. Figures to look at (in `figures/`; private working copies, never publish the scans and pages of others)
- **START HERE** `checked_animal_three_views.png`: the recommended animal from the side, above and in front, over the bones, with a scale bar. Good for: the whole.
- `chk_control_side.png`: side view from the numbers alone, over the bones. Good for: body, plates, spikes, joints. `chk_control_top.png`: from above. Good for: widths, places of the plates, feet. `chk_control_front.png`: from the front. Good for: lean of the plates, stand of the legs.
- `chk_control_limits.png`: tail at its limits and in the strike, neck at its limits. Good for: joint limits. `chk_feet_final.png`: soles and hooves over the bones. Good for: feet. `computed_walk_eight_moments_from_left.png`: eight moments of a stride with the real bones. Good for: walk.
- `plan_plate_horn_outlines_NHMUK_R36730.png`: all 19 plates: bone, horn, line of the skin. Good for: shapes. `chk_plates_galton2020_fig7.png`: the 18 real plates in side view with the quarry map. Good for: which way round they stand. `plates_thickness_maps_NHMUK_R36730.png`: thickness maps from the scan. Good for: thickness.
- `maidment2015_fig82_plates12_13_15_NHMUK_R36730.jpg`: plates 12, 13 and 15 (bar 5 cm, not 10). Good for: edge fingers and grooves of the largest plates. `gilmore1914_pl24_fig3_plate_surface.png`: a plate of another animal, 660 x 620 mm. Good for: the clearest grooves. `ct2010_fig6_plate_cover_SMA0018.png`: impression of the horn, bar 1 cm. Good for: fine lines of the horn.
- `maidment2015_fig84_tail_spikes_NHMUK_R36730.jpg`: the four spikes, bar 5 cm. Good for: surface, broken tips. `chk_tail_bend_carpenter1998.png`: tail bent with and without plates; spikes from above and behind. Good for: direction of the spikes.
- `overlay_recommended_face_on_scan_NHMUK_R36730.png`: beak, mouth line, nostril, eye, brow and ear on the scanned head. Good for: face. `papers/lautenschlager2016_figs/s4d-31.png`: restored skull with the horn beak apart; the colours are stresses. Good for: beak.
- `plan_skin_patches.png`: three pieces of the skin at true scale, 200 x 150 mm. Good for: pattern close up. `ct2010_fig5_rosette_SMA0018.png`: large scale with its ring, bar 1 cm. Good for: upper flank. `ct2010_fig4_ground_scales_SMA0018.png`: ground scales, bar 2 cm. Good for: lower flank. `chk_throat_ossicles_DMNH2818.png`: grains of the throat. Good for: throat. `gilmore1914_pl22_fig3_ossicles_neck_USNM4934_inner_side.png`: grains of the neck from inside. Good for: neck.
- `plan_skin_regions_NHMUK_R36730.png`: the 38 regions. Good for: skin map. `plan_folds_NHMUK_R36730.png`: the folds as lines. Good for: folds. `living_model_black_rhino_folds_side.png`: black rhinoceros from the side. Good for: how few and soft the folds are. `plan_colours_side_NHMUK_R36730.png`: the colours without light. Good for: paint.
- `plan_feet_and_hooves_NHMUK_R36730.png`: hoof from the side with the bone inside (its hind sole is the older, larger one). Good for: shape of the hooves. `chk_model_against_evidence.png`: training model and recommended animal over each other. Good for: what to change in the training model, with `MODEL_COMPARISON.md`.
## 13. Common mistakes
1. All plates of one shape, or in pairs. The 18 found plates are all different; they alternate left and right and lean 5 to 15 degrees outward.
2. Building plate 13 0.785 m tall. That is its diagonal; standing on its base it is 0.616 m high and 0.584 m long, with horn 0.66 m.
3. Thick plates. The bone of the found plates is 7 to 32 mm thick at the foot and 2 to 10 mm near the top; living plates are at most 38 mm thick at the foot (41 mm on the chosen no. 14) and end in an edge of 2 to 2.5 mm.
4. Plates that end on the skin. They sit 24 to 111 mm deep in it.
5. Largest plates in the middle of the back. The largest stand just behind the hips.
6. Taking whole bone lengths as joint spacing (0.868, 0.498, 0.450, 0.312 m). Joint to joint it is 0.767, 0.520, 0.355, 0.385 m.
7. Crouched hind legs. The hind leg is a column, knee 165 degrees.
8. Front legs spread like a lizard or straight like a post. The upper arm slopes 36 degrees back, the elbow has 135 degrees and points back.
9. A barrel belly close to the ground. The trunk is 0.88 m deep and 1.04 m wide at the hip joints and 1.0 m deep half a metre in front of them; the lowest place of the belly is 0.70 m above the ground.
10. Forgetting the hip shelf. The widest place of the animal (1.32 m) is the front end of the hip blades, half a metre in front of the hip joints.
11. A dragging or a drooping tail. It leaves the hips level, 1.5 to 1.6 m above the ground.
12. Spikes that point upward. They point back and outward and rise only 25 to 28 degrees.
13. Spikes far longer than their bone. 440 and 418 mm with horn, 376 to 380 mm of it free.
14. Head near the ground at rest, or high like a horse. Beak at 1.09 m in a relaxed stand; 1.50 m is the highest reach on four feet.
15. A longer face than the scan has. Photographs of the skull were taken 30 to 40 degrees from the front.
16. Cheeks with muscle, lips, visible teeth with a closed mouth, or a big eye. The eyeball is about 50 mm.
17. Claws, or five free fingers. Three blunt hooves behind (II, III, IV), two in front (I, II), the hand is a column.
18. Bony studs on flanks and back, or shoulder spines. Bony grains are known from throat and neck only.
19. Scales large enough to be seen in a picture of the whole animal. They are 4 to 5 mm.
20. Bending a plate, or hanging it on two bones of a rig. Each plate turns with one vertebra.
21. Lifting the neck and bending it to the side fully at the same time: plates 6 and 8 cut into each other.
22. Showing wrist or ankle tilted to the full limit of the rig. More than 8 degrees is a technical margin.
## 14. Where the sources disagree (all 75 cases with reasons: `conflicts`)
- **Number of plates**: 19 with a lost one (M15 p. 93) or 18 as the whole series (GA20 p. 333). Used: 19, no. 14 separate.
- **Places of the plates**: evenly spread in the mount, or as in the quarry map and the type, 1 to 5 vertebrae away. Used: the finds, evened out. **Height of plate 13**: 785 mm in Table 4 of M15 is the longest slanting measure; it stands 616 mm high.
- **Scale bars** of Figs 78 to 84 in M15 say 10 cm, are 5 cm (tables, scan and volumes agree). The bar of the skull figure in L16 is wrong too; its text (375 mm) and the scan agree.
- **Weight**: volume models 1,560 (B15), 1,676 and 2,063 kg (D25); girth of the limb bones 2,355 to 3,751 kg (B15), a rule for adults. Used: 1,680. **On the hind legs**: 80 to 96 per cent in older models (ML14, maidment2014), 61 to 70 from this skeleton (D25). Used: 67.
- **Tail sideways**: 85 to a side in a drawing with plates (C98), 85 to 90 in the mount, 180 for the relative Kentrosaurus (ML10). Used: 139.5 as the limit, 98 for a strike. **Tail at rest**: raised in the mount, level in D25 and ML10. Used: level.
- **Height of neck and head**: skull joint at 1.24 m as the bones fit together in the mount; about 0.2 m higher in the drawing of D25. Used: 1.24 (0.95 to 1.50 defensible).
- **Arms**: elbows out and strongly bent (G14, Maidment and Barrett 2012), or nearly upright (ML10, S10, trackways). Used: upper arm 36 degrees back, elbow 0.02 m out. **Tracks**: hands farther out than the feet (measured, Castanera2024), against an older prediction.
- **Horn of the spikes**: less than 10 mm beyond the bone (healed tips, in GA20 p. 362), 40 in old drawings, 105 to 132 by the rule of the armoured Borealopelta. Used: 40. **Grains**: on the throat (C98) or beside the neck (G14). Used: both.
- **Eye socket**: 0.56 of the head behind the tip in the crushed type skull, 0.49 to 0.50 in this one. Used: this one. **Climate**: half-dry plain or wet river forest; for Shell, Wyoming the wet reading (Gee2025, Richmond2023).
## 15. Sources (key: citation, DOI). Opened in full text:
- **M15**: Maidment S.C.R., Brassey C. & Barrett P.M. 2015. The postcranial skeleton of an exceptionally complete individual of the plated dinosaur Stegosaurus stenops from the Upper Jurassic Morrison Formation of Wyoming, U.S.A. PLOS ONE 10(10): e0138352, doi 10.1371/journal.pone.0138352; **M15-S1**: Supporting information of M15: 3D PDF with the surface scan of all bones of the mounted skeleton (228 pieces, 260,000 triangles after decoding). 1 file unit = 10 m, doi 10.1371/journal.pone.0138352.s001; **B15**: Brassey C.A., Maidment S.C.R. & Barrett P.M. 2015. Body mass estimates of an exceptionally complete Stegosaurus: comparing volumetric and linear bivariate mass estimation methods. Biology Letters 11: 20140984, doi 10.1098/rsbl.2014.0984; **B15-S**: Electronic supplement of B15 (Tables S1 to S4: volumes of every bone and of the hulls, regressions, bone lengths), doi 10.1098/rsbl.2014.0984.
- **D25**: Dempsey M., Cross S.R.R., Maidment S.C.R., Hutchinson J.R. & Bates K.T. 2025. New perspectives on body size and shape evolution in dinosaurs. Biological Reviews 100: 1829-1860, with supporting information (Tables S1 to S7, Fig S2). The published ..., doi 10.1111/brv.70026; **L16**: Lautenschlager S., Brassey C.A., Button D.J. & Barrett P.M. 2016. Decoupled form and function in disparate herbivorous dinosaur clades. Scientific Reports 6: 26495 (skull of NHMUK PV R36730 from CT), doi 10.1038/srep26495; **G14**: Gilmore C.W. 1914. Osteology of the armored Dinosauria in the United States National Museum, with special reference to the genus Stegosaurus. Bulletin of the United States National Museum 89: 1-143, doi 10.5479/si.03629236.89.i; **ML10**: Mallison H. 2010. CAD assessment of the posture and range of motion of Kentrosaurus aethiopicus Hennig 1915. Swiss Journal of Geosciences 103: 211-233, doi 10.1007/s00015-010-0024-2.
- **ML14**: Mallison H. 2014. Osteoderm distribution has low impact on the centre of mass of stegosaurs. Fossil Record 17: 33-39, doi 10.5194/fr-17-33-2014; **ML11**: Mallison H. 2011. Defense capabilities of Kentrosaurus aethiopicus Hennig, 1915. Palaeontologia Electronica 14 (2) 10A: 25 p; **S10**: Senter P. 2010. Evidence for a sauropod-like metacarpal configuration in stegosaurian dinosaurs. Acta Palaeontologica Polonica 55: 427-432, doi 10.4202/app.2009.1105; **W19**: Woodruff D.C., Trexler D. & Maidment S.C.R. 2019. Two new stegosaur specimens from the Upper Jurassic Morrison Formation of Montana, USA. Acta Palaeontologica Polonica 64: 461-480, doi 10.4202/app.00585.2018.
- **CC**: City of Canon City, pages "Fossils: scientific findings" and "History" on the Small Quarry Stegosaurus stenops (DMNH 2818), written after Carpenter 1998; **maidment2014**: Maidment SCR, Henderson DM, Barrett PM. 2014. What drove reversions to quadrupedality in ornithischian dinosaurs? Testing hypotheses using centre of mass modelling. Naturwissenschaften 101: 989-1001, doi 10.1007/s00114-014-1239-2; **Castanera2024**: Castanera D, Mampel L, Cobos A. 2024. The complexity of tracking stegosaurs and their gregarious behavior. Scientific Reports 14: 14833, doi 10.1038/s41598-024-64298-9; **dePolo2020**: dePolo PE et al. 2020. Novel track morphotypes from new tracksites indicate increased Middle Jurassic dinosaur diversity on the Isle of Skye, Scotland. PLOS ONE 15: e0229640, doi 10.1371/journal.pone.0229640.
- **maidment_barrett2012**: Maidment SCR, Barrett PM. 2012. Does morphological convergence imply functional similarity? A test using the evolution of quadrupedalism in ornithischian dinosaurs. Proceedings of the Royal Society B 279: 3765-3771, doi 10.1098/rspb.2012.1040; **dempsey2023**: Dempsey M, Maidment SCR, Hedrick BP, Bates KT. 2023. Convergent evolution of quadrupedality in ornithischian dinosaurs was achieved through disparate forelimb muscle mechanics. Proceedings of the Royal Society B 290: 20222435, doi 10.1098/rspb.2022.2435; **maidment2012**: Maidment SCR, Linton DH, Upchurch P, Barrett PM. 2012. Limb-bone scaling indicates diverse stance and gait in quadrupedal ornithischian dinosaurs. PLOS ONE 7: e36904, doi 10.1371/journal.pone.0036904; **maidment_barrett2014**: Maidment SCR, Barrett PM. 2014. Osteological correlates for quadrupedality in ornithischian dinosaurs. Acta Palaeontologica Polonica 59: 53-70, doi 10.4202/app.2012.0065.
- **thompson_holmes2007**: Thompson S, Holmes R. 2007. Forelimb stance and step cycle in Chasmosaurus irvinensis (Dinosauria: Neoceratopsia). Palaeontologia Electronica 10 (1) 5A: 17 p; **hutchinson2006**: Hutchinson JR, Schwerda D, Famini DJ, Dale RHI, Fischer MS, Kram R. 2006. The locomotor kinematics of Asian and African elephants: changes with speed and size. Journal of Experimental Biology 209: 3812-3827, doi 10.1242/jeb.02443; **ren_hutchinson2008**: Ren L, Hutchinson JR. 2008. The three-dimensional locomotor dynamics of African (Loxodonta africana) and Asian (Elephas maximus) elephants reveal a smooth gait transition at moderate speed. Journal of the Royal Society Interface 5: 195-211, doi 10.1098/rsif.2007.1095; **genin2010**: Genin JJ, Willems PA, Cavagna GA, Lair R, Heglund NC. 2010. Biomechanics of locomotion in Asian elephants. Journal of Experimental Biology 213: 694-706, doi 10.1242/jeb.035436.
- **usherwood2017**: Usherwood JR, Self Davies ZT. 2017. Work minimization accounts for footfall phasing in slow quadrupedal gaits. eLife 6: e29495, doi 10.7554/eLife.29495; **hippo2024**: Hutchinson JR, Pringle EV. 2024. Footfall patterns and stride parameters of common hippopotamus (Hippopotamus amphibius) on land. PeerJ 12: e17675, doi 10.7717/peerj.17675; **loscher2016**: Loscher DM, Meyer F, Kracht K, Nyakatura JA. 2016. Timing of head movements is consistent with energy minimization in walking ungulates. Proceedings of the Royal Society B 283: 20161908, doi 10.1098/rspb.2016.1908; **feeding2026**: Saleiro A, Winkler DE, Rotatori FM, Costa F, Daasch A, Kaiser TM and others. 2026. From the bottom to the top: feeding height drives niche partition among Jurassic herbivorous dinosaurs. Proceedings of the Royal Society B, doi 10.1098/rspb.2026.0382.
- **Reichel2010**: Reichel M. 2010. A model for the bite mechanics in the herbivorous dinosaur Stegosaurus (Ornithischia, Stegosauridae). Swiss Journal of Geosciences 103: 235-240, doi 10.1007/s00015-010-0025-1; **Guillaume2022**: Guillaume ARD, Costa F, Mateus O. 2022. Stegosaur tracks from the Upper Jurassic of Portugal: new occurrences and perspectives. Ciencias da Terra / Earth Sciences Journal 20: 37-60, doi 10.21695/cterraesj.v20i1.437; **Mateus2011**: Mateus O, Milan J, Romano M, Whyte MA. 2011. New finds of stegosaur tracks from the Upper Jurassic Lourinha Formation, Portugal. Acta Palaeontologica Polonica 56: 651-658, doi 10.4202/app.2009.0055; **mateus_milan2010**: Mateus O, Milan J. 2010. A diverse Upper Jurassic dinosaur ichnofauna from central-west Portugal. Lethaia 43: 245-257 (one stegosaur foot cast, 40 x 37 cm; no trackway).
- **fujiwara_hutchinson2012**: Fujiwara S, Hutchinson JR. 2012. Elbow joint adductor moment arm as an indicator of forelimb posture in extinct quadrupedal tetrapods. Proceedings of the Royal Society B 279: 2561-2570 (no stegosaur in the sample), doi 10.1098/rspb.2012.0190; **arbour2009**: Arbour VM. 2009. Estimating impact forces of tail club strikes by ankylosaurid dinosaurs. PLOS ONE 4: e6738 (tails of ankylosaurs swing 90 to 100 deg in all: comparison), doi 10.1371/journal.pone.0006738; **smithsonian2011**: Smithsonian Magazine, 30 March 2011: Watch Out for That Thagomizer! (popular text on Carpenter et al. 2005 and McWhinney et al. 2001); **CT2010**: Christiansen, N.A. & Tschopp, E. 2010. Exceptional stegosaur integument impressions from the Upper Jurassic Morrison Formation of Wyoming. Swiss Journal of Geosciences 103: 163-171, doi 10.1007/s00015-010-0026-0.
- **Farlow2010**: Farlow, J.O., Hayashi, S. & Tattersall, G.J. 2010. Internal vascularity of the dermal plates of Stegosaurus (Ornithischia, Thyreophora). Swiss Journal of Geosciences 103: 173-185, doi 10.1007/s00015-010-0021-5; **Saitta2025pre**: Saitta, E.T. et al. 2025. Preprint on stegosaur osteoderms. bioRxiv 2025.04.10.648273 (not peer reviewed), doi 10.1101/2025.04.10.648273; **Brown2017peerj**: Brown CM 2017. An exceptionally preserved armored dinosaur reveals the morphology and allometry of osteoderms and their horny epidermal coverings. PeerJ 5:e4066, doi 10.7717/peerj.4066; **Hieronymus2009**: Hieronymus TL, Witmer LM, Tanke DH, Currie PJ 2009. The facial integument of centrosaurine ceratopsids: morphological and histological correlates of novel skin structures. Anatomical Record 292: 1370-1396, doi 10.1002/ar.20985.
- **Sanchez2025**: Sanchez-Fenollosa S, Cobos A 2025. New insights into the phylogeny and skull evolution of stegosaurian dinosaurs: an extraordinary cranium from the European Late Jurassic. Vertebrate Zoology 75: 165-189, doi 10.3897/vz.75.e146618; **Sharpe2025**: Sharpe HS et al. 2025. Skull morphology and histology indicate the presence of an unexpected buccal soft tissue structure in dinosaurs. Journal of Anatomy 247: 790-818, doi 10.1111/joa.14242; **Buchholz2001**: Buchholz P 2001. Letter to the Dinosaur Mailing List, 23 February 2001 ("Ornithischian cheeks and turtle beaks"): an opinion, not a reviewed work; **Witmer1998press**: Ohio University 1998. Report on a talk of L. Witmer (beaks instead of cheeks), ScienceDaily, 2 October 1998.
- **Barrett2009comment**: Barrett P 2009. Reader comment under "Ceratopsian dinosaurs: cheeky or beaky?" (Tetrapod Zoology blog), points to his chapter of 2001 in "The Armored Dinosaurs"; **Herne2026**: Herne MC et al. 2026. Cranial anatomy ... of Muttaburrasaurus langdoni. PeerJ 14:e20794 (rule for the eye after Schmitz 2009), doi 10.7717/peerj.20794; **Witmer2001**: Witmer LM 2001. Nostril position in dinosaurs and other vertebrates and its significance for nasal function. Science 293: 850-853, doi 10.1126/science.1062681; **Xing2008**: Xing LD, Peng GZ, Shu CK 2008. Stegosaurian skin impressions from the Upper Jurassic Shangshaximiao Formation, Zigong, Sichuan, China: a new observation. Geological Bulletin of China 27(7): 1049-1053 (in Chinese, English abstract).
- **Gee2025**: Gee CT, Xie A, Howell MM 2025. The whole plant of Araucaria delevoryasii and Agathoxylon hoodii - giant trees with silicified wood ... from the Upper Jurassic Morrison Formation of the Howe-Stephens Quarry, Wyoming, USA. Geology of the ..., doi 10.31711/giw.v12.pp293-314; **Richmond2023**: Richmond DR 2023. Stratigraphy, sedimentology, and paleoclimatic proxies of the Upper Jurassic Morrison Formation of central Montana. Geology of the Intermountain West 10: 223-276, doi 10.31711/giw.v10.pp223-276; **NPSmorrison**: U.S. National Park Service: pages "The Morrison Formation" and "Morrison Formation" (Dinosaur National Monument); **Brown2017cb**: Brown CM, Henderson DM, Vinther J, Fletcher I, Sistiaga A, Herrera J, Summons RE 2017. An exceptionally preserved three-dimensional armored dinosaur reveals insights into coloration and Cretaceous predator-prey dynamics. Current Biology 27: ..., doi 10.1016/j.cub.2017.06.071.
- **Vinther2016**: Vinther J, Nicholls R, Lautenschlager S, Pittman M, Kaye TG, Rayfield E, Mayr G, Cuthill IC 2016. 3D camouflage in an ornithischian dinosaur. Current Biology 26: 2456-2462, doi 10.1016/j.cub.2016.06.065; **Rossi2026**: Rossi V, McNamara ME 2026. The colour of sauropod skin. A comment on: "Fossilized melanosomes reveal colour patterning of a sauropod dinosaur" (2025) by Gallagher et al. Royal Society Open Science 13, doi 10.1098/rsos.260429; **Main2005press**: University of California, Berkeley, press release of 16 May 2005 on: Main RP, de Ricqles A, Horner JR, Padian K 2005. The evolution and function of thyreophoran dinosaur scutes: implications for plate function in stegosaurs. Paleobiology 31: 291-314; **Saitta2015**: Saitta ET 2015. Evidence for sexual dimorphism in the plated dinosaur Stegosaurus mjosi (Ornithischia, Stegosauria) from the Morrison Formation (Upper Jurassic) of western USA. PLOS ONE 10(4): e0123503, doi 10.1371/journal.pone.0123503.
- **Rowe2017**: Rowe JW et al. 2017. Spectral reflectance of Blanding's Turtle. Herpetological Conservation and Biology 12(2); **Plochocki2017**: Plochocki JH, Ruiz S, Rodriguez-Sosa JR, Hall MI 2017. Histological study of white rhinoceros integument. PLOS ONE 12(4): e0176327, doi 10.1371/journal.pone.0176327; **Schulz2024**: Schulz AK, Kaufmann LV, Reveyaz N, Ritter C, Hildebrandt T, Brecht M 2024. Elephants develop wrinkles through both form and function. Royal Society Open Science 11: 240851, doi 10.1098/rsos.240851; **RhinoMass2026**: Body mass records of zoo-managed rhinoceros as compared to field data of free-ranging specimens. Zoo Biology 2026, doi 10.1002/zoo.70034.
- **Benz2005**: Benz A 2005. The elephant's hoof: macroscopic and microscopic morphology of defined locations under consideration of pathological changes. Dissertation, Vetsuisse-Fakultaet Universitaet Zuerich; **C98**: Carpenter K. 1998. Armor of Stegosaurus stenops, and the taphonomic history of a new specimen from Garden Park, Colorado. Modern Geology 23: 127-144; **GA20**: Galton P.M. 2020. Dermal armor of plated ornithischian dinosaur Stegosaurus from Morrison Formation (Upper Jurassic) of Colorado and Wyoming (based mostly on bones collected in 1877-1889 for O. C. Marsh), and Utah. Revue de Paleobiologie 39(2): ..., doi 10.5281/zenodo.4460690.
**Only the abstract, only the figures, or not opened:**
- **SI**: Smithsonian 3D: two scans "Stegosaurus stenops Marsh, 1887: A / B: Tail Spike" (3d_package 68adcbc1-84bc-4e3c-9f85-a08c81a5a820 and 49a64b98-2d21-4d9b-a1e0-b0360fcb9e2d) (abstract only); **ren2008**: Ren L, Butler M, Miller C, Paxton H, Schwerda D, Fischer MS, Hutchinson JR. 2008. The movements of limb segments and joints during locomotion in African and Asian elephants. Journal of Experimental Biology 211: 2735-2751, doi 10.1242/jeb.018820 (abstract only); **alexander_formula**: Alexander RM. 1976. Estimates of speeds of dinosaurs. Nature 261: 129-130 (formula as used and printed in Castanera et al. 2024 and dePolo et al. 2020), doi 10.1038/261129a0 (not opened); **bakker_gsa2014**: Bakker RT, Zoehfeld K, Mossbrucker MT. 2014. Stegosaurian martial arts: a Jurassic carnivore stabbed by a tail spike, evidence for dynamic interactions between a live herbivore and a live predator. GSA Annual Meeting, abstract 221-6 (abstract only); **Herrero2017**: Herrero Gascon, J. & Perez-Lorente, F. 2017. Hoof-like unguals, skin, and foot movements deduced from Deltapodus casts of the Galve Basin (Upper Jurassic-Lower Cretaceous, Teruel, Spain). Ichnos 24: 146-161, doi 10.1080/10420940.2016.1223655 (abstract only).
- **Nabavizadeh2020**: Nabavizadeh A 2020. New reconstruction of cranial musculature in ornithischian dinosaurs: implications for feeding mechanisms and buccal anatomy. Anatomical Record 303: 347-362, doi 10.1002/ar.23988 (abstract only); **Czerkas1999**: Czerkas S 1999. The beaked jaws of stegosaurs and their implications for other ornithischians. In: Gillette DD (ed.) Vertebrate Paleontology in Utah. Utah Geological Survey Miscellaneous Publication 99-1: 143-150 (not opened); **Parrish2004**: Parrish JT, Peterson F, Turner CE 2004. Jurassic "savannah" - plant taphonomy and climate of the Morrison Formation (Upper Jurassic, Western USA). Sedimentary Geology 167: 137-162, doi 10.1016/j.sedgeo.2004.01.004 (abstract only); **Turner2004**: Turner CE, Peterson F 2004. Reconstruction of the Upper Jurassic Morrison Formation extinct ecosystem - a synthesis. Sedimentary Geology 167: 309-355, doi 10.1016/j.sedgeo.2004.01.009 (abstract only); **Gorman2007**: Gorman MA et al. 2007. Talk on the flora of Temple Canyon, Morrison Formation. Geological Society of America Annual Meeting, paper 125466 (abstract only).
- **Gallagher2025**: Gallagher et al. 2025. Fossilized melanosomes reveal colour patterning of a sauropod dinosaur. Royal Society Open Science (not opened); **Hayashi2012**: Hayashi S, Carpenter K, Watabe M, McWhinney LA 2012. Ontogenetic histology of Stegosaurus plates and spikes. Palaeontology 55: 145-161, doi 10.1111/j.1475-4983.2011.01122.x (abstract only); **RhinoPhoto2024**: King'ori et al. 2024. Risk factors for Stephanofilaria-caused lesions in black and white rhinoceros in Kenya. Transboundary and Emerging Diseases 2024: 2655970, Fig. 3 (two photographs of a standing and a walking black rhinoceros), doi 10.1155/2024/2655970 (figures only); **Sereno2025**: Sereno PC et al. 2025. Duck-billed dinosaur fleshy midline and hooves reveal terrestrial clay-template mummification. Science, doi 10.1126/science.adw3536 (figures only); **Arbour2014**: Arbour VM, Burns ME, Bell PR, Currie PJ 2014. Epidermal and dermal integumentary structures of ankylosaurian dinosaurs. Journal of Morphology 275: 39-50, doi 10.1002/jmor.20194 (abstract only).
## 16. What nobody could give us (all 47 entries: `not_found`)
- **Not opened**: Siber and Moeckli 2009 (book with the first quarry map of this skeleton), McWhinney et al. 2001 and Carpenter et al. 2005 (spike wounds, swing of the tail; known through ML11 and GA20), Hayashi et al. 2009 (growth of the plates), Buffrenil et al. 1986 and Main et al. 2005 (bone tissue of the plates), Brassey et al. 2017 (hind leg muscles of this very animal), Czerkas 1999 (beak), Galton and Upchurch 2004.
- **Body**: true curve of the ribs and so the width of the belly; tail vertebrae 4 to 19; hand and wrist of this animal; most small toe bones; shape of the breastbone; plate 14 and the true side of any plate; the lost front edge of plate 13.
- **Outside**: how far the horn went beyond the bone of plates and spikes; whether Sophie had bony grains; scales and folds of Stegosaurus itself; mouth corner, lips, tongue, eye; any pigment.
- **Motion**: range of any single joint of Stegosaurus; neck up and down, wrist, toes and jaw of any stegosaur; a trackway that surely belongs to Stegosaurus; anything about rearing, lying or running.
