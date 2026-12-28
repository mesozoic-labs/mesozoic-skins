# Main project model of Allosaurus fragilis against the evidence

Model: `/home/user/mesozoic-labs/proportions/environments/allosaurus_fragilis` (commit daf4bb43 of 2026-12-27, nothing was changed there). Measured with MuJoCo from the compiled model in its home pose (`model_measured.json`, 279 quantities) and read in `scripts/build_anatomy.py` and `scripts/surface.py`. Evidence: `evidence.json`, blocks `recommendation.project_comparison` (all rows) and `recommendation.training_model_tables` (all tables below). This page is written by `scripts/check/pack/write_comparison.py`.

Axes, the same in both: x forward with x = 0 under the hip joints, y to the left of the animal, z up from the ground. Metres, degrees, kilograms.

Animal of the evidence: USNM 4734, Garden Park, the neotype. Its own bones give the lengths; what is missing comes from other animals of the species, scaled.

Words: **fits** = inside the range of the evidence (1 percent tolerance, angles 0.5 degrees). **off** = outside it by up to 10 percent of the value (angles 5 degrees). **clearly wrong** = outside it by more. Joint limits and walk are matters of control, never more than off. The range is the uncertainty of the evidence: published spread, spread between animals, or what is defensible.

Labels: measured = a table, a text or a figure with a scale gives the number; estimated = scaled, computed or drawn round the bones; chosen = nothing settles it.

Pictures: `figures/checked_model_against_evidence.png` (orange = present model, blue = evidence, from the side, from above, from the front) and `figures/checked_proposed_training_model.png` (the same with the proposed numbers).

Count: 134 rows, 53 fit, 19 are off, 62 are clearly wrong.

## In short

1. **The thigh is a third too long.** Hip to knee 0.887 instead of 0.670 m (0.655 to 0.695). Two errors add up: a whole bone was used as the distance between two joints, and the 880 mm of UUVP 6000 were measured along the outer curve of the bone (Madsen 1976, Table 5, note), not straight. Knee to ankle (0.743 against 0.737) and ankle to toes (0.378 against 0.365) are right. So the shank, not the thigh, must be the longest part of the leg: shank / thigh 1.10 instead of 0.84. The hip joints come down from 1.90 to 1.70 m.
2. **The hip joints stand twice too far apart:** 0.50 instead of 0.24 m (0.22 to 0.27; the sockets on the sacrum of this very animal). Everything above and around them became too wide: thighs 0.98 instead of 0.68 m, trunk 0.947 instead of 0.624, body at the hips 0.93 instead of 0.50, tail behind the hips 0.705 instead of 0.37 m. It also forces the broad track of the walk.
3. **The trunk is too short, too round and sits too high on the hips.** Hips to base of the neck 1.20 instead of 1.495 m; back 0.61 instead of 0.383 m above the hip joints; lowest place only 0.51 instead of 0.707 m below them: the pubic boot is missing. The depth itself (1.07 m) is right.
4. **The head is a third too long:** 0.854 instead of 0.637 m from the neck joint to the snout, 0.382 instead of 0.314 m wide. Eye 0.28 m too far back, eyes 0.37 instead of 0.21 m apart, mouth line twice as long as the row of teeth allows.
5. **Shoulder and arm.** The shoulder joint lies 0.145 m above the hip joints instead of 0.28 m below them and 0.21 m too far back; the upper arm is twice too long (0.526 instead of 0.272 m), the hand a third too short (0.269 instead of 0.421 m), the thumb claw is 68 instead of 140 mm long.
6. **The tail begins 0.23 m too far back** (0.52 instead of 0.29 m behind the hip joints) and is as wide as deep at its root; it must be twice as deep as wide (0.81 by 0.37 m).
7. **Lower leg and foot are too thin:** middle of the metatarsus 84 by 82 mm, although its three bones alone are 118 mm wide side by side (evidence with skin 122 by 156); shank above the ankle 110 by 97 instead of 140 by 137 mm. The joint of toe III lies 45 instead of 75 mm above the ground. Toe claws 15 to 37 percent too short.
8. **Weight.** The total of 1,482 kg is inside the published range, but it sits in the wrong parts: thigh 139 instead of 79 kg, head 61 instead of 42 kg; with the skin drawn, the trunk would have a density of 559 and the rear tail one of 1,849 kg/m3. The centre of mass lies 0.06 instead of 0.14 m below the hip joints; its place ahead of them (0.166 m) is defensible.
9. **The walk creeps:** 0.35 m/s with a stride of 0.35 m. Tracks and living animals give about 1.3 m/s and 2.0 m. That is control, not proportion.
10. **Right and to be kept:** total length, knee to ankle, ankle to toes, all standing angles of the leg, toes II and IV, width and place of the feet, depth of the trunk, distance between the shoulder joints, depth of the neck, size of the eye, length of the tail, flesh of thigh and knee, total weight.

Cause of points 1 and 2 and of much of point 3: the review page `docs/reviews/ALLOSAURUS_ANATOMICAL_REFERENCE.md` and the test compare joint distances with whole bone lengths ("within 2 percent of UUVP 6000r"). A femur of 770 mm turns about a point inside its head and rolls on knee knobs behind its lower end: only 670 mm lie between the two joint centres. On the shank it is the other way round, because the knee joint lies above the tibia and the ankle bone below it.

## Not worth changing

Inside the uncertainty: angle of the thigh (19.8 against 25 degrees, 15 to 32), of the metatarsus (17.7 against 13, 8 to 20), knee 133 (122 to 145), ankle 135 (132 to 150); spread of the toes; length of the tail behind its root (3.88 m, 3.7 to 4.86 defensible; 4.64 recommended because 48 vertebrae are the usual count); height of the tail tip and slope of the neck (pose); weight of 1,482 kg (1,000 to 1,700); centre of mass 0.166 m ahead of the hips (0 to 0.31); standing distance of the feet; straightest knee and ankle. If the parts are corrected they change by themselves; nobody has to aim at the middle of a range.

The height of the hips (1.90 m) and the neck chord (0.921 m) are only just outside, but follow from points 1 and 3.

## Proposed numbers

Tested: copies of the two builder files with these numbers were run in `work_check/model_try/` (`build_anatomy.py`, `surface.py`: compare them with the project's files by `diff`; script `scripts/check/pack/model_skin_try.py`). MuJoCo loads the model, it weighs 1,228.8 kg, stands for 60 s without control other than the home targets, no joint moves more than 0.24 degrees, the hips stay at 1.703 m, all eight contact surfaces carry weight. The skin follows the evidence within about 10 mm. It is a trial, not a finished model: see "Open points".

| line | what | now | proposed |
|---|---|---|---|
| `build_anatomy.py` 21 | FEMUR | (0.30, -0.015, -0.835) | (0.2633, 0.072, -0.6124) |
| 22 | TIBIA | (-0.34, -0.035, -0.66) | (-0.3324, -0.002, -0.6581) |
| 23 | METATARSUS | (0.115, -0.01, -0.36) | (0.071, 0, -0.3584) |
| 24 | HIP_Z | 1.8995 | 1.7033 |
| 25 to 29 | comment | 1482 kg, 1.9 m, 27 kN.m/rad | 1229 kg, 1.7 m, 19 kN.m/rad |
| 55 | place, mass, centre, inertia of the thigh | (0, 0.25, 0), 139, (0.106, 0.02, -0.27), (9.3, 10.8, 4.0) | (0, 0.12, 0), 78.9, (0.0967, 0.0543, -0.252), (2.723, 3.722, 1.985) |
| 57 | shin | 35, (-0.135, -0.014, -0.26), (2.15, 2.30, 0.90) | 27.5, (-0.1534, 0.0037, -0.2445), (1.006, 1.204, 0.336) |
| 59 | metatarsus | 8, (0.051, -0.005, -0.157), (0.098, 0.128, 0.052) | 7.5, (0.0289, 0.0025, -0.1739), (0.106, 0.104, 0.032) |
| 61 | foot | 5.6, (0.1, 0, -0.006), (0.028, 0.077, 0.092) | 4.1, (0.0901, -0.0108, -0.024), (0.031, 0.04, 0.064); y of the centre times sign: the call has no `mirror` yet |
| 68 | hip roll: limits, torque, kv | -0.38 to 0.38, 9500, 6390 | left -0.2 to 0.42, right -0.42 to 0.2 (outward is + on the left and - on the right), 6700, 3970 |
| 69 | hip pitch (+ = leg back) | -0.76 to 0.76, 12500, 7510 | -1.04 to 1.1, 8800, 4660 |
| 70 | knee (+ = bends) | -0.55 to 1.08, 11000, 2970 | -0.79 to 1.48, 7800, 2270 |
| 71 | ankle (+ = straightens) | -1.10 to 0.60, 8500, 964 | -1.4 to 0.57, 6000, 756 |
| 72 | base of the toes (+ = tips down) | -0.95 to 0.95, 4000, 313 | -0.46 to 1.55, 2800, 249 |
| 99, 100 | capsule of the thigh | (0.03, 0.02 s, -0.09, 0.23, 0, -0.67), .13 | `(0.03922, 0.011 * s, -0.09125, 0.2241, 0.061 * s, -0.5201)`, .125 |
| 106 | capsule of the shin | (-0.045, 0, -0.1, -0.29, -0.025 s, -0.56), .068 | `(-0.05005, 0 * s, -0.09851, -0.2823, -0.002 * s, -0.5596)`, .068 |
| 113, 114 | capsule of the metatarsus | (0, 0, -0.04, 0.09, -0.005 s, -0.28), .041 | `(0.007767, 0 * s, -0.04026, 0.05906, 0 * s, -0.292)`, .055 |
| 124, 125 | heel pad | (.014, 0, -.002), (.082, .072, .043) | (-0.020, 0.064 s, -0.035), (.064, .071, .040): the heel is the pad under the joint of toe IV |
| 129 to 131 | toe capsules: start, end, radius | II (.048, -.036) (.221, -.141) .030; III (.058, 0) (.295, 0) .031; IV (.044, .038) (.204, .14) .030 | II (.108, -.102) (.197, -.126) .029; III (.115, 0) (.287, .014) .035; IV (.059, .095) (.170, .138) .030 |
| 133, 147 | height of the toe capsules and toe sites | z = -0.045 + radius; -0.045 | z = -0.075 + radius; -0.075 |
| 152 | site of the first toe | (-0.05, -0.10 s, -0.29) | `(-0.02476, -0.156 * s, -0.3824)`: claw tip 41 mm above the ground (see tests) |
| 158 | site of the foot | .105 0 -.0445 | .17 0 -.07 |
| 245 | pelvis (trunk with arms): mass, centre, inertia | 621, (0.64, 0, 0.025), (88, 234, 218) | 508.6, (0.5836, 0, -0.1175), (45.2, 154.5, 128.9) |
| 247, 248 | collision bodies | .49 0 .06, 1.05 .34 .43; -.1 0 .11, .53 .38 .39 | .80 0 -.13, .70 .29 .45; 0 0 -.13, .42 .24 .48 |
| 250 | neck: place, mass, centre, inertia | (1.20, 0, 0.21), 104, (0.44, 0, 0.18), (2.3, 9.1, 8.5) | (1.495, 0, 0.088), 85.4, (0.3365, 0, 0.1018), (3.01, 6.12, 4.24) |
| 251 | head | (0.82, 0, 0.42), 61, (0.36, 0, 0.013), (1.7, 4.4, 4.1) | (0.75, 0, 0.323), 42.4, (0.2103, 0, -0.096), (0.686, 1.624, 1.279) |
| 252, 253 | collision body and tip of the head | .40 0 .02, .42 .115 .15; .84 0 .025 | .31 0 -.10, .31 .09 .17; .632 0 -.124 |
| 254 | tail_base | (-0.52, 0, 0.15), 233, (-0.62, 0, -0.075), (8.3, 57, 55) | (-0.29, 0, 0.095), 259.6, (-0.5832, 0, -0.14), (10.2, 54.8, 48.6) |
| 265 | tail_distal | (-1.53, 0, -0.135), 88, (-0.73, 0, -0.065), (1.5, 30.4, 30.1) | (-1.497, 0, -0.113), 96.8, (-0.8267, 0, -0.055), (0.88, 46.5, 46.15) |
| 261, 262, 271, 272 | stiffness and damping of the tail | 9600, 490; 2500, 175 | 10900, 555; 3630, 254 (same share of the inertia as now) |
| 276 to 278 | capsules and tip of the tail | -.04 0 -.015 -1.43 0 -.14, .125; 0 0 0 -2.22 0 .015, .034; -2.35 0 .035 | -.10 0 -.15 -1.45 0 -.14, .12; 0 0 -.03 -3.05 0 -.02, .03; -3.142 0 -.012 |
| 288, 291 | left_hold; limits | (445.91, 995.32, -898.16, 1481.99, 656.24); (9500, 12500, 11000, 8500, 4000) | (-351.74, 380.85, -1030.29, 893.96, 471.01); (6700, 8800, 7800, 6000, 2800) |
| 66 | comment on kv: own inertia of the joints (kg m2) | 107.4, 112.8, 20.0, 2.73, 0.613 | 58.763, 61.739, 16.581, 2.383, 0.555 |
| `surface.py` 179 to 187 | shaping of the head skin | from x 1.92, counted from 2.02; crest 0.133 high at 0.218 | from x 2.255, counted from 2.245; crest 0.105 at 0.195 (stands 46 mm above the roof), no widening for cheek and eye: the widths of the stations hold them already |
| 238 to 295 | stations of body, neck, tail, head | 57 rows | 61 rows below |
| 297, 305, 306 | origins and blends of the tail | -0.52, +0.15; -2.05, +0.015; blends at -2.05 and -0.52, 0.56 wide | -0.29, +0.095; -1.787, -0.018; blends at -1.787 and -0.29, 0.40 wide |
| 329 to 351 | eye, nostril, ear, mouth line | see file | places below |
| 380 to 420 | rings of the leg | see file | rings below |
| 423 to 548 | first toe, toes, claws, arm, hand | see file | `work_check/model_try/surface.py`, same functions |

(s = the `sign` of the side: +1 left, -1 right. Places of parts count from their parent, as in the file.)

The home pose of the training model has the same skeleton as the pack; only the whole leg is turned 1.76 degrees back about the hip joint with the foot flat (thigh 23.2, shank 26.8, metatarsus 11.2 degrees; all inside the ranges). Then the centre of mass stands 79 mm ahead of the bases of toe III and the load spreads over heel pad 32, toe II 31, toe III 15 and toe IV 22 percent. In the pose of the pack (thigh 25, shank 25, metatarsus 13 degrees) the model stands as well, but with 81 percent on the heel pads and no reserve behind.

### Stations for `axial_surface`: x, half width, belly z, back z, relative to the hip joints

```python
stations = [
    (-4.929, 0.004, -0.034, -0.026), (-4.880, 0.018, -0.063, -0.004), (-4.800, 0.022, -0.073, -0.001), (-4.600, 0.029, -0.090, 0.001),
    (-4.300, 0.035, -0.113, 0.006), (-4.000, 0.042, -0.143, 0.005), (-3.650, 0.051, -0.168, 0.008), (-3.300, 0.061, -0.185, 0.013),
    (-2.950, 0.076, -0.205, 0.021), (-2.600, 0.097, -0.232, 0.058), (-2.250, 0.117, -0.245, 0.097), (-1.900, 0.129, -0.247, 0.143),
    (-1.550, 0.140, -0.246, 0.192), (-1.250, 0.151, -0.247, 0.225), (-1.100, 0.156, -0.277, 0.244), (-0.950, 0.163, -0.308, 0.269),
    (-0.800, 0.170, -0.353, 0.297), (-0.640, 0.178, -0.415, 0.323), (-0.520, 0.185, -0.474, 0.337), (-0.400, 0.193, -0.546, 0.349),
    (-0.290, 0.206, -0.596, 0.364), (-0.140, 0.231, -0.619, 0.374), (0.000, 0.250, -0.642, 0.383), (0.140, 0.258, -0.668, 0.378),
    (0.280, 0.267, -0.696, 0.388), (0.400, 0.280, -0.707, 0.379), (0.520, 0.295, -0.663, 0.376), (0.640, 0.307, -0.625, 0.365),
    (0.760, 0.312, -0.600, 0.335), (0.880, 0.310, -0.574, 0.313), (1.000, 0.301, -0.540, 0.286), (1.120, 0.285, -0.498, 0.259),
    (1.240, 0.261, -0.451, 0.254), (1.330, 0.240, -0.405, 0.252), (1.420, 0.214, -0.336, 0.262), (1.497, 0.190, -0.242, 0.279),
    (1.550, 0.186, -0.214, 0.295), (1.600, 0.179, -0.187, 0.313), (1.680, 0.169, -0.143, 0.361), (1.760, 0.158, -0.099, 0.428),
    (1.840, 0.148, -0.054, 0.483), (1.920, 0.141, -0.001, 0.523), (2.000, 0.138, 0.063, 0.547), (2.070, 0.136, 0.108, 0.561),
    (2.140, 0.136, 0.127, 0.567), (2.210, 0.135, 0.138, 0.561), (2.262, 0.157, 0.139, 0.562), (2.300, 0.154, 0.124, 0.559),
    (2.340, 0.149, 0.108, 0.520), (2.380, 0.141, 0.102, 0.510), (2.430, 0.126, 0.102, 0.503), (2.480, 0.105, 0.104, 0.499),
    (2.540, 0.092, 0.121, 0.493), (2.600, 0.088, 0.145, 0.487), (2.660, 0.086, 0.158, 0.480), (2.720, 0.080, 0.163, 0.466),
    (2.770, 0.072, 0.169, 0.447), (2.810, 0.061, 0.176, 0.429), (2.840, 0.052, 0.195, 0.407), (2.860, 0.040, 0.210, 0.377),
    (2.877, 0.006, 0.257, 0.317),
]
```

Volumes with its ellipses: trunk 0.692, neck 0.089, head 0.037, tail 0.323 m3.

### Rings for `limb_surface`, home pose: x, y (outward), z from the own joint, half width across, half depth front to rear

```python
# thigh, from the hip joint
    (-0.009, 0.04, -0.004, 0.16, 0.282), (0.022, 0.047, -0.081, 0.166, 0.284), (0.054, 0.053, -0.158, 0.168, 0.28),
    (0.118, 0.063, -0.312, 0.157, 0.24), (0.181, 0.072, -0.466, 0.13, 0.182), (0.268, 0.078, -0.61, 0.108, 0.13),
# shin, from the knee
    (0.004, 0.006, -0.002, 0.108, 0.13), (-0.06, 0.006, -0.069, 0.11, 0.15), (-0.128, 0.006, -0.142, 0.11, 0.158),
    (-0.179, 0.005, -0.24, 0.102, 0.144), (-0.204, 0.005, -0.31, 0.089, 0.12), (-0.226, 0.004, -0.382, 0.077, 0.095),
    (-0.248, 0.003, -0.454, 0.069, 0.076), (-0.275, 0.002, -0.523, 0.069, 0.07), (-0.306, 0.001, -0.588, 0.081, 0.074),
    (-0.34, 0.001, -0.654, 0.101, 0.085),
# metatarsus, from the ankle
    (-0.009, 0.003, -0.002, 0.101, 0.085), (0.009, 0.004, -0.091, 0.086, 0.072), (0.031, 0.004, -0.18, 0.078, 0.061),
    (0.049, 0.003, -0.27, 0.093, 0.058), (0.065, -0.001, -0.36, 0.121, 0.062),
```

Two more rings close the thigh inside the trunk: (-0.02, -0.03, 0.21, 0.09, 0.15) and (-0.02, 0.01, 0.11, 0.14, 0.24). The last ring of the thigh and the last of the shin fall on the first ring of the next part: leave them out as the trial does.

### Places on the head, from the joint of the head (left side)

| what | x, y, z or size (m) |
|---|---|
| eyeball, middle | 0.149, 0.078, 0.049 |
| eyeball, diameter | 0.055 |
| opening of the lids, middle | 0.151, 0.105, 0.047 |
| opening of the lids, length x height | 0.038, 0.030 |
| nostril, middle | 0.591, 0.026, -0.053 |
| nostril, length x height | 0.028, 0.013 |
| ear, middle | -0.027, 0.127, -0.045 |
| top of the left crest (horn) | 0.191, 0.097, 0.137 |
| crest | two crests, one before each eye: 46 mm above the roof between them, high part 90 mm long, with the slope in front 165 mm; leaning 11 to 20 degrees outward |
| head_tip | 0.632, 0.000, -0.124 |
| line of the mouth, front to corner | (0.634, 0.016, -0.165); (0.578, 0.053, -0.162); (0.518, 0.068, -0.166); (0.448, 0.077, -0.172); (0.373, 0.081, -0.158); (0.299, 0.085, -0.135); (0.254, 0.092, -0.136); (0.241, 0.104, -0.143) |

### What else hangs on these numbers

- `tests/test_anatomy.py` line 22 (comment "Persons & Currie (2016), Table 2, UUVP 6000r: femur, tibia, metatarsal III") and line 26: `[0.880, 0.730, 0.375]` becomes `[0.670, 0.737, 0.365]`, joint distances of USNM 4734. Lines 40 and 56 ask that the claw of the first toe stays more than 80 mm above the ground: evidence 41 to 48 mm; 40 to 120 is defensible, so either keep the toe at 0.11 or lower the test to 30 mm. The centre of mass test (line 28) passes.
- `environments/shared/tests/test_mjcf_assets.py` line 29 and `environments/shared/tests/test_species_catalog.py` line 117: mass 1482.2 becomes 1228.8. Golden files `*allosaurus_anatomical.json` in `environments/shared/tests/fixtures/`, `data/reference_validation.json`, `scripts/reference_walk.py` (step lengths, heights), `configs/plant_versions.toml` (new plant version; note 28 explains the stiffness), generated files `configs/plant_manifest.generated.json`, `docs/SPECIES_CATALOG.md`, `media/species.generated.json`, the task files `configs/allosaurus_fragilis/anatomical/*.toml`. Height reward around 1.8995 m (`docs/reviews/ALLOSAURUS_HOLD_LOCOMOTE.md` line 58). Trained policies do not carry over.
- Texts that claim agreement: `README.md` of the model, lines 26 to 28; `docs/reviews/ALLOSAURUS_ANATOMICAL_REFERENCE.md`, rows "Hind-limb proportions", "Body proportions", "Trunk and balance"; on the website `docs/fossil-record/allosaurus_fragilis.md` line 10 (880, 730, 375 against 888, 743, 378 mm) and `docs/models/allosaurus_fragilis/anatomical.mdx`. True sentence for all of them: "The distances between the joint centres follow USNM 4734: 0.67 m from hip to knee, 0.74 m from knee to ankle, 0.365 m from ankle to the base of the middle toe. Whole bones: 0.77, 0.69 and 0.33 m."
- `surface.py` lines 121, 198 and 201 tie the pattern of the hide to the old heights (1.8, 1.26 and 0.56 m): shift them with the hips, or the thighs turn pale.

### If you would rather keep the larger animal

UUVP 6000 (femur 880 mm along the curve, about 800 straight, tibia 730, metatarsal III 375) and DINO 2560 are 4 to 15 percent larger. Their joint distances would be about 0.696, 0.781 and 0.419 m (sum 1.896, hips 1.82 m; estimated with the shares of USNM 4734). No verdict on a proportion changes: the thigh of the model stays 27 percent too long, hips, trunk, neck, head and arm stay wrong. USNM 4734 is the better choice: one animal, the neotype, with skull, spine, hips, arm and leg.

## Open points, not proportions

- **Walk.** 0.35 m a stride at 1 Hz with 62 percent of the time on both feet is creeping. Evidence: stride 2.0 m (1.8 to 2.4), 1.5 s (1.4 to 2.2), 1.33 m/s (0.95 to 1.6), foot on the ground for 70 percent, lines of the feet 0.16 m apart (0.08 to 0.27). Possible only with the hip joints 0.24 m apart.
- **Toe joints.** All toes of a foot turn together in one joint. Fine for standing and walking (the foot rolls over the toes with 1.55 rad of room); gripping or scratching would need a joint for each toe.
- **Neck, back, head and arms are stiff** in the model. The pack has 21 rig joints if they are wanted; for balance they are not needed.
- **Share of the tail.** 29 percent of the weight by the sections, 19 to 21 in two published models. With 21 percent the centre of mass moves to about 0.245 m ahead of the hips, still inside the range; then the whole leg must turn about 6 degrees forward (thigh 29, inside its range), or the animal falls on its snout.
- **Trial skin.** Rings of arm and fingers meet with open ends, the mouth line stands out 5 mm at the snout, eye and nostril are simple ovals.

## All rows


### Whole animal

| quantity | unit | model | evidence | range | label | difference | verdict | what to change | source |
|---|---|---|---|---|---|---|---|---|---|
| total length, snout to tail tip along x | m | 7.274 | 7.806 | 6.880 to 8.040 | estimated | -0.532 (-7 %) | fits | keep | gilmore1920, madsen1976 |
| height of the hip joints | m | 1.899 | 1.703 | 1.630 to 1.790 | estimated | +0.196 (+12 %) | off | 1.703: follows from the shorter thigh | gilmore1920, bishop2018_part3 |
| height of the back over the hips | m | 2.511 | 2.086 | 2.010 to 2.190 | estimated | +0.425 (+20 %) | clearly wrong | 2.09 | gilmore1920 plates 10, 13 |
| highest point of the animal | m | 2.830 | 2.264 | 1.950 to 2.550 | chosen (pose of the neck) | +0.566 (+25 %) | clearly wrong | lower with hips and neck base; crest top at 2.25 | snively2013, gilmore1920 |
| greatest width over the thighs | m | 0.980 | 0.682 | 0.600 to 0.800 | estimated | +0.298 (+44 %) | clearly wrong | 0.68: hips closer together | gilmore1920, bates2009 |
| hip height as share of the length | - | 0.261 | 0.218 | 0.204 to 0.259 | estimated | +0.043 (+20 %) | fits | keep | computed |

### Legs, joint to joint

| quantity | unit | model | evidence | range | label | difference | verdict | what to change | source |
|---|---|---|---|---|---|---|---|---|---|
| hip to knee | m | 0.887 | 0.670 | 0.655 to 0.695 | estimated from measured bones | +0.217 (+32 %) | clearly wrong | 0.670 (0.70 if you keep the larger animal DINO 2560). The present 0.887 is the whole bone, and even that length was taken along its curve | gilmore1920, madsen1976 table 5 and plate 50 |
| knee to ankle | m | 0.743 | 0.737 | 0.715 to 0.750 | estimated from measured bones | +0.006 (+1 %) | fits | keep | gilmore1920, madsen1976 plate 51 |
| ankle to base of toe III | m | 0.378 | 0.365 | 0.350 to 0.375 | estimated from measured bones | +0.013 (+4 %) | fits | keep | gilmore1920, madsen1976 plate 54 |
| sum of the three | m | 2.009 | 1.773 | 1.720 to 1.820 | estimated | +0.236 (+13 %) | clearly wrong | 1.773 | computed |
| shank as share of the thigh | - | 0.838 | 1.100 | 1.030 to 1.140 | estimated | -0.262 (-24 %) | clearly wrong | 1.10: the shank must be the longest part of the leg | computed; whole bones 0.90 (0.87 to 0.96) |
| foot as share of the thigh | - | 0.426 | 0.545 | 0.510 to 0.570 | estimated | -0.119 (-22 %) | clearly wrong | 0.545 | computed |
| distance between the hip joints | m | 0.500 | 0.240 | 0.220 to 0.270 | measured | +0.260 (+108 %) | clearly wrong | 0.24: middles of the sockets 0.238 to 0.243 on the sacrum of this animal (plate 10) | gilmore1920 plate 10 |
| distance between the knees | m | 0.470 | 0.384 | 0.368 to 0.460 | estimated | +0.086 (+22 %) | off | 0.384: just clear of the pubic boot (185 mm wide) | gilmore1920 plate 46 |
| distance between the ankles, standing | m | 0.400 | 0.380 | 0.240 to 0.500 | chosen | +0.020 (+5 %) | fits | keep | skeleton tables |
| distance between the bases of toe III, standing | m | 0.380 | 0.380 | 0.240 to 0.500 | chosen | +0.000 (+0 %) | fits | keep | skeleton tables |

### Standing angles

| quantity | unit | model | evidence | range | label | difference | verdict | what to change | source |
|---|---|---|---|---|---|---|---|---|---|
| thigh ahead of straight down | deg | 19.8 | 25 | 15 to 32 | estimated | -5.2 deg | fits | keep | bishop2018_part3 |
| shank behind straight down | deg | -27.3 | -25 | -30 to -18 | estimated | -2.3 deg | fits | keep | bishop2018_part3 |
| metatarsus ahead of straight down | deg | 17.7 | 13 | 8 to 20 | estimated | +4.7 deg | fits | keep | bishop2018_part3 |
| knee, inside angle | deg | 133 | 129.6 | 122 to 145 | estimated | +3.4 deg | fits | keep | bishop2018_part3 |
| ankle, inside angle | deg | 135 | 142.3 | 132 to 150 | estimated | -7.3 deg | fits | keep | bishop2018_part3 |
| thigh leaning outward in the front view | deg | -1 | 6.2 | 4 to 9 | estimated | -7.2 deg | clearly wrong | 6: comes with hips at 0.12 and knees at 0.192 m | bishop2018_part3 |
| hip height as share of the leg sum | - | 0.946 | 0.961 | 0.920 to 0.990 | estimated | -0.015 (-2 %) | fits | keep | computed |

### Feet

| quantity | unit | model | evidence | range | label | difference | verdict | what to change | source |
|---|---|---|---|---|---|---|---|---|---|
| toe II, base joint to claw tip | m | 0.323 | 0.328 | 0.300 to 0.350 | estimated | -0.005 (-2 %) | fits | keep | gilmore1920 p. 75, madsen1976 plate 54 |
| toe III, base joint to claw tip | m | 0.357 | 0.394 | 0.375 to 0.420 | estimated | -0.037 (-9 %) | off | 0.39 | gilmore1920 p. 75, madsen1976 plate 54 |
| toe IV, base joint to claw tip | m | 0.307 | 0.307 | 0.280 to 0.330 | estimated | +0.000 (+0 %) | fits | keep | gilmore1920 p. 75, madsen1976 plate 54 |
| toe II, turned inward | deg | 27.9 | 15 | 10 to 30 | estimated | +12.9 deg | fits | keep | razzolini2017 |
| toe IV, turned outward | deg | 29.8 | 21 | 14 to 31 | estimated | +8.8 deg | fits | keep | razzolini2017 |
| sole with the claw of toe III, rear pad to claw tip | m | 0.426 | 0.469 | 0.440 to 0.500 | estimated | -0.043 (-9 %) | off | 0.47 | razzolini2017, gilmore1920 |
| width over the claw tips II to IV | m | 0.324 | 0.327 | 0.290 to 0.360 | estimated | -0.003 (-1 %) | fits | keep | joint table |
| claw of toe II with horn, joint to tip | m | 0.080 | 0.126 | 0.121 to 0.143 | bone estimated, horn chosen | -0.046 (-37 %) | clearly wrong | 0.126 | madsen1976 plate 54 |
| claw of toe III with horn, joint to tip | m | 0.078 | 0.123 | 0.118 to 0.139 | bone estimated, horn chosen | -0.045 (-37 %) | clearly wrong | 0.123 | madsen1976 plate 54 |
| claw of toe IV with horn, joint to tip | m | 0.080 | 0.094 | 0.090 to 0.107 | bone estimated, horn chosen | -0.014 (-15 %) | clearly wrong | 0.094 | madsen1976 plate 54 |
| claw of toe I with horn, joint to tip | m | 0.059 | 0.071 | 0.068 to 0.081 | bone estimated, horn chosen | -0.012 (-17 %) | clearly wrong | 0.071 | madsen1976 plate 54 |
| base of toe III above the ground | m | 0.044 | 0.075 | 0.065 to 0.085 | estimated | -0.030 (-41 %) | clearly wrong | 0.075: middle of the joint over a pad 20 to 25 mm thick | gilmore1920, madsen1976 plate 54 |
| claw tip of the first toe above the ground | m | 0.110 | 0.040 | 0.030 to 0.120 | estimated | +0.070 (+176 %) | fits | keep | joint table |

### Trunk and hips

| quantity | unit | model | evidence | range | label | difference | verdict | what to change | source |
|---|---|---|---|---|---|---|---|---|---|
| greatest depth of the trunk | m | 1.068 | 1.086 | 1.050 to 1.130 | estimated | -0.018 (-2 %) | fits | keep | chure_loewen2020 Fig. 3E, gilmore1920 |
| greatest width of the trunk without limbs | m | 0.947 | 0.624 | 0.540 to 0.760 | estimated | +0.323 (+52 %) | clearly wrong | 0.62: too much of a barrel | madsen1976 plates 39, 40; bates2009, dempsey2025 |
| depth divided by width of the trunk | - | 1.128 | 1.740 | 1.420 to 2.000 | estimated | -0.613 (-35 %) | clearly wrong | 1.74 | computed |
| back above the hip joints | m | 0.611 | 0.383 | 0.350 to 0.420 | estimated | +0.228 (+60 %) | clearly wrong | 0.383: spine tips of the hip vertebrae 0.36 m above the joints, + 15 to 25 mm | gilmore1920 plates 10, 13 |
| lowest point of the trunk below the hip joints | m | 0.514 | 0.707 | 0.670 to 0.740 | estimated | -0.193 (-27 %) | clearly wrong | 0.71: the pubic boot hangs 0.68 m below the hip joints and shapes the belly line | gilmore1920 Fig. 46, plate 13 |
| width of the body at the hip joints, without thighs | m | 0.929 | 0.500 | 0.460 to 0.580 | estimated | +0.429 (+86 %) | clearly wrong | 0.50 | gilmore1920 plate 10 |
| hip joints to the base of the neck, along x | m | 1.200 | 1.495 | 1.450 to 1.540 | estimated from measured vertebrae | -0.295 (-20 %) | clearly wrong | 1.495: 14 back vertebrae and the front of the sacrum | gilmore1920 p. 43 to 46 |
| neck base above the hip joints | m | 0.210 | 0.088 | 0.030 to 0.160 | estimated | +0.122 (+139 %) | clearly wrong | 0.088 | gilmore1920, snively2013 |

### Shoulder and arm (skin only in the model)

| quantity | unit | model | evidence | range | label | difference | verdict | what to change | source |
|---|---|---|---|---|---|---|---|---|---|
| shoulder joint ahead of the hip joints | m | 1.100 | 1.310 | 1.240 to 1.360 | estimated | -0.210 (-16 %) | clearly wrong | 1.31 | senter_robins2015, dempsey2025, chure_loewen2020 |
| shoulder joint against the hip joints, up | m | 0.145 | -0.280 | -0.310 to -0.240 | estimated | +0.425 (+152 %) | clearly wrong | 0.28 m BELOW the hip joints; the model has it 0.145 m above them | senter_robins2015, dempsey2025 |
| distance between the shoulder joints | m | 0.370 | 0.370 | 0.320 to 0.440 | estimated | +0.000 (+0 %) | fits | keep | skeleton tables |
| shoulder to elbow | m | 0.526 | 0.272 | 0.262 to 0.282 | estimated from the measured bone (310 mm) | +0.254 (+93 %) | clearly wrong | 0.272: the arm is twice too long | gilmore1920 p. 61 |
| elbow to wrist | m | 0.294 | 0.248 | 0.238 to 0.258 | estimated from the measured bones | +0.046 (+19 %) | clearly wrong | 0.248 | gilmore1920 p. 61, 62 |
| elbow, inside angle | deg | 117.6 | 94 | 79 to 110 | estimated | +23.6 deg | clearly wrong | 94 | senter_robins2015, liang2024 |
| hand, wrist to claw tip of finger II along the bones | m | 0.269 | 0.421 | 0.400 to 0.450 | estimated from measured bones | -0.152 (-36 %) | clearly wrong | 0.42 | gilmore1920 p. 63 |
| thumb claw with horn, joint to tip | m | 0.068 | 0.140 | 0.129 to 0.171 | bone measured (118 mm), horn chosen | -0.072 (-51 %) | clearly wrong | 0.14: it must be the largest claw of the animal | gilmore1920 plate 7 |
| claw of finger II with horn, joint to tip | m | 0.084 | 0.113 | 0.104 to 0.138 | bone measured, horn chosen | -0.029 (-26 %) | clearly wrong | 0.113 | gilmore1920 p. 63 |
| claw of finger III with horn, joint to tip | m | 0.066 | 0.073 | 0.066 to 0.088 | bone measured, horn chosen | -0.007 (-10 %) | fits | keep | gilmore1920 p. 63 |

### Neck

| quantity | unit | model | evidence | range | label | difference | verdict | what to change | source |
|---|---|---|---|---|---|---|---|---|---|
| neck base to skull joint, straight | m | 0.921 | 0.817 | 0.780 to 0.850 | estimated from measured vertebrae | +0.105 (+13 %) | off | 0.817 | gilmore1920 p. 43 |
| neck along its curve | m | 1.005 | 0.836 | 0.800 to 0.870 | estimated from measured vertebrae | +0.169 (+20 %) | clearly wrong | 0.84 | gilmore1920 p. 43 |
| slope of the neck as a whole | deg | 27.1 | 23.3 | 10 to 40 | estimated (pose) | +3.8 deg | fits | keep | snively2013 |
| depth at the neck base | m | 0.811 | 0.521 | 0.480 to 0.570 | estimated | +0.290 (+56 %) | clearly wrong | 0.52 | chure_loewen2020 Fig. 3E |
| width at the neck base | m | 0.580 | 0.380 | 0.320 to 0.440 | chosen | +0.200 (+53 %) | clearly wrong | 0.38 | skeleton tables |
| depth at the middle of the neck | m | 0.547 | 0.537 | 0.490 to 0.580 | estimated | +0.010 (+2 %) | fits | keep | chure_loewen2020 Fig. 3E |
| width at the middle of the neck | m | 0.388 | 0.296 | 0.240 to 0.340 | chosen | +0.092 (+31 %) | clearly wrong | 0.30 | skeleton tables |
| depth right behind the head | m | 0.413 | 0.425 | 0.380 to 0.450 | estimated | -0.012 (-3 %) | fits | keep | snively2013 |
| width right behind the head | m | 0.294 | 0.270 | 0.240 to 0.300 | estimated | +0.024 (+9 %) | fits | keep | gilmore1920 p. 25 |

### Head

| quantity | unit | model | evidence | range | label | difference | verdict | what to change | source |
|---|---|---|---|---|---|---|---|---|---|
| skull joint to snout tip | m | 0.854 | 0.637 | 0.610 to 0.660 | estimated from measured bones | +0.217 (+34 %) | clearly wrong | 0.637 | gilmore1920 p. 25, madsen1976 |
| head as share of the total length | - | 0.117 | 0.082 | 0.076 to 0.096 | estimated | +0.036 (+44 %) | clearly wrong | 0.082 | computed |
| greatest depth with crest and lower jaw | m | 0.519 | 0.447 | 0.420 to 0.470 | estimated | +0.072 (+16 %) | clearly wrong | 0.45 | gilmore1920, madsen1976 |
| greatest width | m | 0.382 | 0.314 | 0.300 to 0.335 | estimated | +0.068 (+22 %) | clearly wrong | 0.314 | gilmore1920 plate 3 |
| depth at 25 percent from snout to skull joint | m | 0.299 | 0.307 | 0.288 to 0.325 | estimated | -0.007 (-2 %) | fits | keep | head tables |
| width at 25 percent from snout to skull joint | m | 0.220 | 0.161 | 0.150 to 0.172 | estimated | +0.059 (+37 %) | clearly wrong | 0.16 | head tables |
| depth at 50 percent from snout to skull joint | m | 0.369 | 0.377 | 0.354 to 0.400 | estimated | -0.008 (-2 %) | fits | keep | head tables |
| width at 50 percent from snout to skull joint | m | 0.238 | 0.181 | 0.168 to 0.194 | estimated | +0.058 (+32 %) | clearly wrong | 0.18 | head tables |
| depth at 75 percent from snout to skull joint | m | 0.516 | 0.427 | 0.402 to 0.453 | estimated | +0.089 (+21 %) | clearly wrong | 0.43 | head tables |
| width at 75 percent from snout to skull joint | m | 0.329 | 0.268 | 0.249 to 0.287 | estimated | +0.060 (+22 %) | clearly wrong | 0.27 | head tables |
| snout tip to middle of the eye | m | 0.767 | 0.490 | 0.475 to 0.505 | estimated | +0.277 (+56 %) | clearly wrong | 0.49 | gilmore1920, chure_loewen2020 |
| snout tip to middle of the nostril | m | 0.138 | 0.044 | 0.030 to 0.060 | estimated | +0.094 (+214 %) | clearly wrong | 0.044: the nostril sits at the front corner of its opening | witmer2001 |
| snout tip to ear | m | 0.886 | 0.662 | 0.640 to 0.690 | estimated | +0.224 (+34 %) | clearly wrong | 0.66 | head tables |
| mouth line, corner to front | m | 0.832 | 0.394 | 0.371 to 0.426 | chosen | +0.438 (+111 %) | clearly wrong | 0.39: the corner lies 26 mm behind the last upper tooth, not under the ear | head tables |
| outer face of one eye to the other | m | 0.372 | 0.210 | 0.190 to 0.230 | estimated | +0.162 (+77 %) | clearly wrong | 0.21 | head tables |
| visible eye, length | m | 0.044 | 0.038 | 0.032 to 0.048 | chosen | +0.006 (+16 %) | fits | keep | chure_loewen2020 |

### Tail

| quantity | unit | model | evidence | range | label | difference | verdict | what to change | source |
|---|---|---|---|---|---|---|---|---|---|
| first tail joint behind the hip joints | m | 0.520 | 0.290 | 0.270 to 0.310 | estimated from measured vertebrae | +0.230 (+79 %) | clearly wrong | 0.29: end of the sacrum | gilmore1920 p. 46 |
| tail from its first joint to the tip | m | 3.880 | 4.639 | 3.700 to 4.860 | estimated | -0.759 (-16 %) | fits | 4.64 if the hips move forward to their place; 3.88 is inside the range | madsen1976, gilmore1920 |
| tail tip against the hip joints, up | m | 0.047 | -0.030 | -0.500 to 0.400 | chosen | +0.077 (+257 %) | fits | keep | skeleton tables |
| depth of the tail 0.52 m behind the hips | m | 0.694 | 0.811 | 0.746 to 0.876 | estimated | -0.117 (-14 %) | off | 0.81: spines above and chevrons below set it | madsen1976 plates 28 to 36 |
| width of the tail 0.52 m behind the hips | m | 0.705 | 0.370 | 0.315 to 0.425 | estimated | +0.335 (+90 %) | clearly wrong | 0.37 | madsen1976, bates2009, dempsey2025 |
| depth of the tail 1.20 m behind the hips | m | 0.412 | 0.488 | 0.449 to 0.527 | estimated | -0.076 (-16 %) | off | 0.49: spines above and chevrons below set it | madsen1976 plates 28 to 36 |
| width of the tail 1.20 m behind the hips | m | 0.467 | 0.305 | 0.260 to 0.351 | estimated | +0.162 (+53 %) | clearly wrong | 0.31 | madsen1976, bates2009, dempsey2025 |
| depth of the tail 2.05 m behind the hips | m | 0.291 | 0.369 | 0.336 to 0.403 | estimated | -0.079 (-21 %) | clearly wrong | 0.37: spines above and chevrons below set it | madsen1976 plates 28 to 36 |
| width of the tail 2.05 m behind the hips | m | 0.260 | 0.248 | 0.211 to 0.285 | estimated | +0.012 (+5 %) | fits | keep | madsen1976, bates2009, dempsey2025 |
| depth of the tail 3.00 m behind the hips | m | 0.181 | 0.222 | 0.200 to 0.244 | estimated | -0.041 (-18 %) | off | 0.22: spines above and chevrons below set it | madsen1976 plates 28 to 36 |
| width of the tail 3.00 m behind the hips | m | 0.150 | 0.148 | 0.121 to 0.174 | estimated | +0.002 (+1 %) | fits | keep | madsen1976, bates2009, dempsey2025 |
| depth of the tail 4.00 m behind the hips | m | 0.086 | 0.148 | 0.130 to 0.166 | estimated | -0.062 (-42 %) | clearly wrong | 0.15: spines above and chevrons below set it | madsen1976 plates 28 to 36 |
| width of the tail 4.00 m behind the hips | m | 0.076 | 0.084 | 0.067 to 0.101 | estimated | -0.008 (-10 %) | fits | keep | madsen1976, bates2009, dempsey2025 |

### Flesh of the leg

| quantity | unit | model | evidence | range | label | difference | verdict | what to change | source |
|---|---|---|---|---|---|---|---|---|---|
| middle of the thigh, front to rear | m | 0.450 | 0.480 | 0.432 to 0.528 | estimated | -0.030 (-6 %) | fits | keep | chure_loewen2020 Fig. 3E, dempsey2025 |
| middle of the thigh, side to side | m | 0.319 | 0.314 | 0.267 to 0.361 | estimated | +0.005 (+2 %) | fits | keep | gilmore1920, madsen1976, dempsey2025 |
| knee, front to rear | m | 0.246 | 0.260 | 0.234 to 0.286 | estimated | -0.014 (-6 %) | fits | keep | chure_loewen2020 Fig. 3E, dempsey2025 |
| knee, side to side | m | 0.182 | 0.216 | 0.184 to 0.248 | estimated | -0.034 (-16 %) | fits | keep | gilmore1920, madsen1976, dempsey2025 |
| calf, front to rear | m | 0.247 | 0.316 | 0.284 to 0.348 | estimated | -0.069 (-22 %) | clearly wrong | 0.316 | chure_loewen2020 Fig. 3E, dempsey2025 |
| calf, side to side | m | 0.209 | 0.220 | 0.187 to 0.253 | estimated | -0.011 (-5 %) | fits | keep | gilmore1920, madsen1976, dempsey2025 |
| middle of the shank, front to rear | m | 0.195 | 0.240 | 0.216 to 0.264 | estimated | -0.045 (-19 %) | off | 0.240 | chure_loewen2020 Fig. 3E, dempsey2025 |
| middle of the shank, side to side | m | 0.161 | 0.179 | 0.158 to 0.200 | estimated | -0.018 (-10 %) | fits | keep | gilmore1920, madsen1976, dempsey2025 |
| shank above the ankle, front to rear | m | 0.110 | 0.140 | 0.126 to 0.154 | estimated | -0.030 (-21 %) | clearly wrong | 0.140 | chure_loewen2020 Fig. 3E, dempsey2025 |
| shank above the ankle, side to side | m | 0.097 | 0.137 | 0.121 to 0.153 | estimated | -0.040 (-29 %) | clearly wrong | 0.137 | gilmore1920, madsen1976, dempsey2025 |
| middle of the metatarsus, front to rear | m | 0.084 | 0.122 | 0.110 to 0.134 | estimated | -0.038 (-31 %) | clearly wrong | 0.122: the three bones side by side are 118 mm wide, the skin of the model only 82 | chure_loewen2020 Fig. 3E, dempsey2025 |
| middle of the metatarsus, side to side | m | 0.082 | 0.156 | 0.140 to 0.172 | estimated | -0.074 (-48 %) | clearly wrong | 0.156: the three bones side by side are 118 mm wide, the skin of the model only 82 | gilmore1920, madsen1976, dempsey2025 |

### Weight

| quantity | unit | model | evidence | range | label | difference | verdict | what to change | source |
|---|---|---|---|---|---|---|---|---|---|
| whole animal | kg | 1,482.2 | 1,230 | 1,000 to 1,700 | estimated | +252.2 (+20 %) | fits | 1,229 with the tables of this pack | sections; bates2009, snively2019, dempsey2025 |
| trunk with arms | kg | 621 | 508.6 | 400 to 640 | estimated | +112.4 (+22 %) | fits | 509 | sections |
| neck | kg | 104 | 85.4 | 65 to 110 | estimated | +18.6 (+22 %) | fits | 85 | sections; snively2013 |
| head | kg | 61 | 42.4 | 36 to 50 | estimated | +18.6 (+44 %) | clearly wrong | 42 | head volume 0.043 m3 x 990; snively2013 |
| tail | kg | 321 | 356.4 | 230 to 390 | estimated | -35.4 (-10 %) | fits | 356 | sections; bates2009, dempsey2025 |
| one thigh | kg | 139 | 78.9 | 62 to 120 | estimated | +60.1 (+76 %) | clearly wrong | 79 | sections; bates2009, dempsey2025 |
| one shank | kg | 35 | 27.5 | 21 to 38 | estimated | +7.5 (+27 %) | fits | 27.5 | sections |
| one metatarsus | kg | 8 | 7.5 | 6 to 9.5 | estimated | +0.5 (+7 %) | fits | 7.5 | sections |
| toes of one foot | kg | 5.6 | 4.1 | 3.2 to 6 | estimated | +1.5 (+37 %) | fits | 4.1 | sections |
| density that trunk weight and trunk skin give | kg/m3 | 559 | 811 | 740 to 1,000 | estimated | -252 (-31 %) | clearly wrong | 811: comes with the narrower trunk | snively2019, bates2009 |
| density of the rear tail | kg/m3 | 1,849 | 1,060 | 1,000 to 1,100 | estimated | +789 (+74 %) | clearly wrong | 1,060: 1,849 is denser than flesh and bone can be | snively2019 |
| density of the neck | kg/m3 | 682 | 930 | 850 to 1,000 | estimated | -248 (-27 %) | clearly wrong | 930 | snively2019 |
| centre of mass ahead of the hip joints | m | 0.166 | 0.084 | 0.000 to 0.310 | estimated | +0.082 (+98 %) | fits | 0.084 with the tables of this pack | sections; bates2009, dempsey2025 |
| centre of mass below the hip joints | m | 0.061 | 0.139 | 0.100 to 0.260 | estimated | -0.078 (-56 %) | clearly wrong | 0.139: weight sits lower once neck, tail base and thighs are right | sections; bates2009 0.141 |
| centre of mass ahead of the base of toe III | m | 0.091 | 0.032 | 0.020 to 0.150 | estimated | +0.059 (+184 %) | fits | 0.032; stands (tested) | sections |

### Joint limits (control)

| quantity | unit | model | evidence | range | label | difference | verdict | what to change | source |
|---|---|---|---|---|---|---|---|---|---|
| thigh farthest back | deg | -23.8 | -40 | -45 to -35 | chosen | +16.2 deg | off | -40 | manafzadeh2021 (Coelophysis, bones only -60) |
| thigh farthest forward | deg | 63.3 | 83 | 75 to 90 | estimated | -19.7 deg | off | +83 (90 from straight down only when resting) | manafzadeh2021 |
| knee most bent, inside angle | deg | 71.1 | 45 | 36 to 55 | estimated | +26.1 deg | off | 45 | manafzadeh2021 |
| knee straightest, inside angle | deg | 164.5 | 175 | 165 to 180 | estimated | -10.5 deg | fits | keep | manafzadeh2021 |
| ankle most bent, inside angle | deg | 72 | 62 | 55 to 75 | estimated | +10.0 deg | fits | keep | manafzadeh2021 |
| ankle straightest, inside angle | deg | 169.4 | 175 | 165 to 180 | estimated | -5.6 deg | fits | keep | manafzadeh2021 |
| leg swung inward from standing | deg | 21.8 | 11.2 | 9 to 13 | chosen | +10.6 deg | off | 11: farther in the knee meets the pubic boot | gilmore1920 plate 46 |
| leg swung outward from standing | deg | 21.8 | 23.8 | 20 to 45 | chosen | -2.0 deg | fits | keep | manafzadeh2021 |

### Walk (control)

| quantity | unit | model | evidence | range | label | difference | verdict | what to change | source |
|---|---|---|---|---|---|---|---|---|---|
| speed | m/s | 0.35 | 1.33 | 0.95 to 1.60 | estimated | -0.981 (-74 %) | off | 1.0 to 1.4; 0.35 is creeping | razzolini2016, bishop2017, vanbijlert2021 |
| stride, left print to left print | m | 0.350 | 2.000 | 1.800 to 2.400 | estimated | -1.650 (-82 %) | off | 2.0 | razzolini2016, lockley_mickelson1997 |
| time of a stride | s | 1 | 1.5 | 1.4 to 2.2 | chosen | -0.500 (-33 %) | off | 1.5 | computed |
| share of the stride on the ground | - | 0.816 | 0.700 | 0.650 to 0.780 | estimated | +0.116 (+17 %) | off | 0.70 | ren_hutchinson2008, grossi2014 |
| distance between the lines of the feet | m | 0.422 | 0.160 | 0.080 to 0.270 | estimated | +0.262 (+164 %) | off | 0.16 to 0.25, possible only with hips 0.24 m apart | razzolini2017 |
| height of the swinging foot | m | 0.062 | 0.058 | 0.030 to 0.100 | chosen | +0.004 (+7 %) | fits | keep | movement tables |
| hips up and down, in all | m | 0.002 | 0.036 | 0.024 to 0.040 | estimated | -0.034 (-95 %) | off | 0.036 | ren_hutchinson2008 |

## The corrected model

Axes: x forward with x = 0 under the hip joints, y to the left, z up from the ground; metres. Left side; the right side has -y. The first column is what the training model should have at home, the second the same skeleton in the pose of the pack.

### Places of the joints

| joint | home pose of the training model x, y, z | pose of the pack x, y, z | label |
|---|---|---|---|
| hip | 0.000, 0.120, 1.703 | 0.000, 0.120, 1.703 | estimated from measured bones; y measured |
| knee | 0.263, 0.192, 1.091 | 0.282, 0.192, 1.099 | estimated |
| ankle | -0.069, 0.190, 0.433 | -0.030, 0.190, 0.431 | estimated |
| base of toe III | 0.002, 0.190, 0.074 | 0.052, 0.190, 0.075 | estimated |
| base of toe II | -0.003, 0.118, 0.093 | 0.047, 0.118, 0.094 | estimated |
| base of toe IV | -0.004, 0.260, 0.098 | 0.046, 0.260, 0.099 | estimated |
| base of toe I (on the metatarsus) | -0.040, 0.078, 0.160 | 0.007, 0.078, 0.159 | estimated |
| base of the neck, C9/B1 (body neck) | 1.495, 0.000, 1.791 | 1.495, 0.000, 1.791 | estimated from measured vertebrae |
| skull on the neck (body head) | 2.245, 0.000, 2.114 | 2.245, 0.000, 2.114 | estimated; height chosen |
| end of the hips, S5/Ca1 (tail_base) | -0.290, 0.000, 1.798 | -0.290, 0.000, 1.798 | estimated from measured vertebrae |
| Ca13/Ca14 (tail_distal) | -1.787, 0.000, 1.685 | -1.787, 0.000, 1.685 | estimated; which joint is chosen |
| shoulder | 1.310, 0.185, 1.423 | 1.310, 0.185, 1.423 | estimated |
| elbow | 1.082, 0.255, 1.292 | 1.082, 0.255, 1.292 | estimated |
| wrist | 1.191, 0.235, 1.070 | 1.191, 0.235, 1.070 | estimated |
| lower jaw | 2.221, 0.000, 1.919 | 2.221, 0.000, 1.919 | estimated from measured bones |
| tip of the snout | 2.877, 0.000, 1.990 | 2.877, 0.000, 1.990 | estimated |
| tip of the tail | -4.929, 0.000, 1.673 | -4.929, 0.000, 1.673 | estimated |
| centre of mass | 0.081, 0.000, 1.564 | 0.084, 0.000, 1.564 | estimated |

### Lengths from joint to joint

| segment | now | should be | range | label |
|---|---|---|---|---|
| hip to knee | 0.887 | **0.670** | 0.655 to 0.695 | estimated from measured bones |
| knee to ankle | 0.743 | **0.737** | 0.715 to 0.750 | estimated from measured bones |
| ankle to base of toe III | 0.378 | **0.365** | 0.350 to 0.375 | estimated from measured bones |
| sum of the leg | 2.009 | **1.773** | 1.720 to 1.820 | estimated |
| toe II with its claw | 0.323 | **0.328** | 0.300 to 0.350 | estimated |
| toe III with its claw | 0.357 | **0.394** | 0.375 to 0.420 | estimated |
| toe IV with its claw | 0.307 | **0.307** | 0.280 to 0.330 | estimated |
| hip joint to hip joint | 0.500 | **0.240** | 0.220 to 0.270 | measured |
| hip joints to base of the neck, along x | 1.200 | **1.495** | 1.450 to 1.540 | estimated from measured vertebrae |
| neck along its curve | 1.005 | **0.836** | 0.800 to 0.870 | estimated from measured vertebrae |
| neck, straight | 0.921 | **0.817** | 0.780 to 0.850 | estimated from measured vertebrae |
| skull joint to snout | 0.854 | **0.637** | 0.610 to 0.660 | estimated from measured bones |
| hip joints to first tail joint | 0.520 | **0.290** | 0.270 to 0.310 | estimated from measured vertebrae |
| first tail joint to tail tip, along x | 3.880 | **4.639** | 3.700 to 4.860 | estimated |
| shoulder to elbow | 0.526 | **0.272** | 0.262 to 0.282 | estimated from the measured bone (310 mm) |
| elbow to wrist | 0.294 | **0.248** | 0.238 to 0.258 | estimated from the measured bones |
| wrist to claw tip of finger II along the bones | 0.269 | **0.421** | 0.400 to 0.450 | estimated from measured bones |
| total length along x | 7.274 | **7.806** | 6.880 to 8.040 | estimated |

### Masses

| body | now (kg) | should be (kg) | range (kg) | place in its parent (m) | centre of mass from its own origin (m) | inertia about its centre (kg m2) |
|---|---|---|---|---|---|---|
| pelvis (trunk with both arms) | 621 | **508.6** | 400 to 640 | world (0, 0, 1.7033) | 0.584, 0.000, -0.117 | 45.21, 154.47, 128.93 |
| neck | 104 | **85.4** | 65 to 110 | 1.495, 0, 0.088 | 0.337, 0.000, 0.102 | 3.01, 6.12, 4.24 |
| head | 61 | **42.4** | 36 to 50 | 0.750, 0, 0.323 | 0.210, 0.000, -0.096 | 0.69, 1.62, 1.28 |
| tail_base | 233 | **259.6** | 165 to 285 | -0.290, 0, 0.095 | -0.583, 0.000, -0.140 | 10.17, 54.79, 48.57 |
| tail_distal | 88 | **96.8** | 65 to 105 | -1.497, 0, -0.113 | -0.827, 0.000, -0.055 | 0.88, 46.50, 46.15 |
| each thigh | 139 | **78.9** | 62 to 120 | 0, 0.12, 0 | 0.097, 0.054, -0.252 | 2.723, 3.722, 1.985 |
| each shin | 35 | **27.5** | 21 to 38 | 0.2633, 0.072, -0.6124 | -0.153, 0.004, -0.244 | 1.006, 1.204, 0.336 |
| each metatarsus | 8 | **7.5** | 6 to 9.5 | -0.3324, -0.002, -0.6581 | 0.029, 0.003, -0.174 | 0.106, 0.104, 0.032 |
| each foot | 5.6 | **4.1** | 3.2 to 6 | 0.071, 0, -0.3584 | 0.090, -0.011, -0.024 | 0.031, 0.040, 0.064 |
| **whole animal** | 1482.2 | **1228.8** | 1000 to 1700 | - | 0.081, 0.000, -0.139 from the hip joints | 171, 1937, 1810 |

The ranges of the two tail parts divide the range of the whole tail (230 to 390 kg) as their weights stand to each other. The body drawn here holds 1.316 m3. If the model must keep 1,482 kg, the trunk has to be drawn fuller as well (0.72 to 0.76 instead of 0.624 m wide, still inside the range): in the present outlines 1,482 kg would be denser than flesh with lungs.

### Limits, counted from the home pose

Torques, kv, stiffness and damping are no evidence: they are the present values carried over to the new weight and leg (torques x 0.7055), so that the model behaves as before.

| joint of the left leg | + means | now (rad) | should be (rad) | what the two ends are | label | torque now, should be (N m) | holding torque at home (N m) | kv now, should be |
|---|---|---|---|---|---|---|---|---|
| hip roll | leg outward (right leg: inward) | -0.38 to 0.38 | **-0.2 to 0.42 (right leg -0.42 to 0.2)** | 5 degrees inward, 30 outward of straight down | chosen, from the pubic boot and Manafzadeh et al. 2021 | 9500, **6700** | -351.7 | 6390, **3970** |
| hip pitch | leg back | -0.76 to 0.76 | **-1.04 to 1.1** | thigh 83 degrees forward, 40 back of straight down | estimated and chosen | 12500, **8800** | 380.8 | 7510, **4660** |
| knee | bends | -0.55 to 1.08 | **-0.79 to 1.48** | inside angle 175 and 45 degrees | estimated | 11000, **7800** | -1030.3 | 2970, **2270** |
| ankle | straightens | -1.10 to 0.60 | **-1.4 to 0.57** | inside angle 62 and 175 degrees | estimated | 8500, **6000** | 894.0 | 964, **756** |
| base of the toes | tips down | -0.95 to 0.95 | **-0.46 to 1.55** | angle between metatarsus and toes 75 and 190 degrees | estimated | 4000, **2800** | 471.0 | 313, **249** |
| tail, first joint | tail to the left | -0.16 to 0.16 | keep (passive spring for balance); the pack allows 1.1 for the part it stands for | - | chosen | passive | - | stiffness 10900, damping 555 |
| tail, second joint | tail to the left | -0.25 to 0.25 | keep (passive spring for balance); the pack allows 2.1 | - | chosen | passive | - | stiffness 3630, damping 254 |
