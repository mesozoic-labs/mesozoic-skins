# Main project model of Stegosaurus stenops against the evidence

Model: `/home/user/mesozoic-labs/stego/examples/stegosaurus_stenops` (state of 2026-12-24, nothing was changed there). Measured with mujoco from the compiled model (`work_check/model_measured.json`) and read in its source tables. Evidence: `evidence.json`, blocks `recommendation.project_comparison` (all rows) and `recommendation.training_model_tables` (all tables below). This page is written by `scripts/check/pack/write_comparison.py` from that file.

Axes: the hip joints of the model stand at x = -0.62, those of the evidence at 0: **model x = evidence x - 0.62**. Heights and y are the same.

Words: **fits** = inside the range of the evidence (1 per cent tolerance). **off** = outside it by up to 10 per cent of the value (places of plates and spikes: up to 0.15 m). **clearly wrong** = outside it by more. Exception: stride, speed, ranges of neck and tail and the direction of the feet are matters of control or simplifications of the model, no proportions: never more than off. Ranges: published or measured ranges where they exist; else 8 per cent on depths of the trunk (gut and its fill are unknown), 5 per cent on its widths (ribs and hip blades set them), 12 per cent on the flesh of tail, neck and limbs, 3 per cent plus 3 mm on plates, 0.10 m on places of plates.

Labels: measured = the bone, the scan or a table gives the number; estimated = scaled, computed or drawn round the bones; chosen = nothing settles it.

Picture: `figures/chk_model_against_evidence.png` (blue = evidence, orange = model, from the side, from above and from the front).

Count: 153 rows, 38 fit, 41 are off, 74 are clearly wrong (41 of these are lengths, heights, places and thicknesses of single plates).

## In short

1. **Whole bones were used as distances between joints.** Hip to knee 0.868 instead of 0.767 m (+13 %), shoulder to elbow 0.45 instead of 0.355 (+27 %), elbow to wrist 0.312 instead of 0.3845 (-19 %). That is why the model crouches behind (knee 133 instead of 165 degrees) and stands too straight in front (elbow 148 instead of 135). Its shoulder joints are 0.95 instead of 0.842 m above the ground.
2. **The trunk is too deep, and the shelf of the hip blades is missing.** Depth at the hip joints 1.267 instead of 0.887 m (+43 %); lowest place of the belly 0.58 instead of 0.696 m above the ground. The hip blades spread to 1.322 m half a metre in front of the hip joints; the model is 1.01 m wide there.
3. **Neck and tail leave the trunk too low.** Joint at the root of the neck 0.956 instead of 1.168 m high and 0.223 m too far forward; middle of the tail 1.31 instead of 1.613 m high; tail tip 0.225 m too far back. The tail is about a third too wide and hangs 0.3 m too low.
4. **The plates have other sizes, shapes and places than the bones.** Plates 1 to 8 are 1.4 to 3.7 times as long as the bones; plate 13 is 0.785 instead of 0.616 m high (0.785 is its longest slanting measure, not its height on the back); plates 1 to 12 stand 0.22 to 0.85 m too far back, 14 to 19 0.24 to 0.63 m too far forward; only number 13 stands in its place. They are up to 87 mm thick, the bones 7 to 32 at the base. The highest tip is 2.729 instead of 2.38 m.
5. **The spikes rise too steeply** (front 40 instead of 25, rear 35 instead of 28 degrees), and the rear pair points too far outward (54 instead of 41). Their lengths are nearly right.
6. **The weight lies too far back.** Centre of mass 0.282 instead of 0.38 to 0.43 m ahead of the hip joints; 80.5 instead of 67 % (61 to 70) of the weight on the hind feet. The four fifths of the project text come from an older model of a mount put together from several animals, with the plates of this one, whose trunk its author calls undersized (Mallison 2014); the newest study is of this very skeleton (D25). The head weighs 19 instead of 6 kg, each fore limb 25 instead of 36 to 41.
7. **Right and to be kept:** total length (5.79 against 5.7 m), height of the hip joints, length of the head, weight of 1,560 kg, length of the front spikes, width of the neck, masses of trunk, tail and neck with head as wholes, time for a stride and share of the stride on the ground.

## Proposed numbers

Tried with the functions of the model itself (`scripts/check/pack/try_tables.py`: `_loft_surface` and `link_angles`, read only): the stations rise in order, the hide runs from x -3.505 to 2.192, is 1.322 m wide at the hip blades and 1.895 m high at its highest place; the flat legs give a knee of 164.6 and an elbow of 135.1 degrees and end 0.205 and 0.175 m above the ground.

| where | what | now | proposed |
|---|---|---|---|
| `limbs.py` line 38 | shoulder joint; upper arm, forearm; wrist height | (0.80, 0.255, 0.95); 0.450, 0.312; 0.216 | **(0.72, 0.280, 0.842); 0.355, 0.3845; 0.175** |
| `limbs.py` line 39 | hip joint; thigh, shin; ankle height | (-0.62, 0.30, 1.49); 0.868, 0.498; 0.228 | **(-0.62, 0.259, 1.480); 0.767, 0.520; 0.205** |
| `limbs.py` line 293, `walk.py` | place of the foot at rest | straight below the joint | **wrist 0.150 m behind the shoulder joint, ankle 0.045 m behind the hip joint** (first value of `link_angles`): knee 164.6, elbow 135.1 degrees. Straight below them it would be 164.0 and 128.8 |
| `limbs.py` line 317 | limits of knee and elbow, counted from rest | hind (-0.50, 1.6), fore (-1.5, 0.50) rad | knee 60 to 175 and elbow 60 to 170 degrees inside angle: **hind (-0.182, 1.826), fore (-1.311, 0.609) rad** |
| `axial.py` lines 18 to 77 | TRUNK, NECK, SKULL, DENTARY, TAIL | see file | **tables below**; line 230 joins the lists with fixed x limits (-1.30, 1.17, 1.685) and a fixed span: with these tables simply TAIL + TRUNK + NECK + SKULL |
| `axial.py` line 446 | joint of the neck | (1.058, 0, 0.956) | **(0.835, 0, 1.168)**, between C13/D1 |
| `axial.py` lines 472 to 475 | joints of the tail (x, z) | (-1.195, 1.46) (-1.860, 1.31) (-2.623, 1.24) (-3.121, 1.24) | **(-1.110, 1.582) (-1.759, 1.615) (-2.469, 1.590) (-2.899, 1.572)**, between Cd5/Cd6, Cd14/Cd15, Cd24/Cd25, Cd32/Cd33 |
| `axial.py` lines 454 and 559 | sites snout and tail_tip | (2.060, 0, 0.677) and (-3.730, 0, 1.275) | **(2.195, 0, 1.085) and (-3.505, 0, 1.529)** |
| `axial.py` lines 499 to 519 | the 19 plates | (x, width, height) and one common shape | **table below, outlines `plate_NN_side` of evidence.json** |
| `axial.py` line 553 | spikes (x, dx, dy, dz) | (-3.095, -0.135, 0.251, 0.236) and (-3.360, -0.178, 0.242, 0.213) | **(-3.030, -0.189, 0.286, 0.159) and (-3.217, -0.232, 0.204, 0.162)**, bases at y 0.029, z 1.597 and y 0.022, z 1.568; all on tail_4 |
| `axial.py` lines 442 to 444, 452, 453 | masses of torso, neck, skull, tail (kg) | 1,123 (with 30 of armour); 29; 19; 115, 48, 17, 5 | **1013; 83.3; 5.9; 110.4, 57.6, 14.8, 9.8** |
| `limbs.py` line 298 | masses of a limb (kg) | fore 16, 6, 3; hind 54, 17, 6 | **fore 23.3, 10.5, 7.4; hind 62.0, 18.7, 10.7** |
| `limbs.py` line 52 | skin of the legs, soles | generic rings | **rings below**; soles 330 x 297 mm behind, 195 x 290 mm in front |

### Trunk, neck, tail, head

Columns: x, half width, bottom, top (the form of `axial.py`), then height of the widest place, exponent below and above it. A direct paste needs the first four columns only: `_profile` hands back as many values as the table has columns, and its callers expect three. The builder of the model draws ellipses about the middle height. With them the volume of trunk, neck and tail comes out nearly right (1.65 instead of 1.61 m3), but the shape does not: sections up to 16 % too large (x -0.82) and the half width up to 165 mm off, because the back is a roof and the hip blades are a shelf. Better: two halves of superellipses that meet at the widest place, half width(t) = half_width (1 - t^n)^(1/n), t = distance from the widest place divided by the distance to bottom or top. That stays within 30 mm everywhere except at the hips and the shoulders (x -0.82 to 0.04, 0.40 to 0.88: up to 93 mm); there take `half_widths` of `recommendation.body_stations`. Head: exponent 3.2, about the middle height.

```python
TAIL = [
    (-3.505, 0.006, 1.520, 1.538, 1.529, 1.98, 1.98), (-3.450, 0.020, 1.507, 1.549, 1.529, 1.99, 1.98),
    (-3.220, 0.036, 1.474, 1.594, 1.532, 2.31, 2.24), (-3.020, 0.048, 1.456, 1.640, 1.548, 2.38, 2.18),
    (-2.820, 0.058, 1.441, 1.688, 1.560, 2.37, 2.38), (-2.620, 0.068, 1.428, 1.734, 1.569, 2.35, 2.40),
    (-2.420, 0.082, 1.413, 1.772, 1.579, 2.36, 2.57), (-2.220, 0.098, 1.405, 1.796, 1.593, 2.35, 2.31),
    (-2.020, 0.115, 1.396, 1.812, 1.588, 2.20, 2.07), (-1.820, 0.135, 1.386, 1.836, 1.585, 2.10, 1.78),
    (-1.620, 0.159, 1.368, 1.860, 1.575, 1.98, 1.80), (-1.420, 0.191, 1.338, 1.886, 1.559, 1.95, 1.71),
    (-1.220, 0.238, 1.288, 1.892, 1.543, 1.95, 1.62), (-1.070, 0.300, 1.215, 1.888, 1.499, 2.04, 1.27),
]
TRUNK = [
    (-0.940, 0.415, 1.115, 1.892, 1.504, 1.97, 1.20), (-0.820, 0.502, 1.055, 1.895, 1.475, 1.86, 1.21),
    (-0.700, 0.532, 1.010, 1.890, 1.484, 2.35, 1.21), (-0.570, 0.512, 0.965, 1.852, 1.478, 2.41, 1.43),
    (-0.420, 0.478, 0.905, 1.828, 1.456, 3.05, 1.66), (-0.300, 0.570, 0.862, 1.814, 1.525, 2.51, 1.34),
    (-0.200, 0.645, 0.832, 1.807, 1.490, 2.01, 1.36), (-0.120, 0.661, 0.812, 1.799, 1.491, 1.92, 1.37),
    (-0.050, 0.585, 0.796, 1.791, 1.410, 2.37, 1.53), (0.040, 0.523, 0.778, 1.777, 1.278, 2.62, 1.90),
    (0.180, 0.508, 0.752, 1.744, 1.170, 2.08, 1.94), (0.330, 0.488, 0.728, 1.706, 1.141, 2.11, 1.94),
    (0.400, 0.478, 0.719, 1.678, 1.120, 2.09, 2.07), (0.480, 0.466, 0.708, 1.646, 1.095, 2.06, 2.43),
    (0.560, 0.449, 0.702, 1.605, 1.097, 2.10, 2.57), (0.630, 0.434, 0.696, 1.570, 1.087, 2.11, 2.25),
    (0.760, 0.386, 0.700, 1.480, 1.045, 3.05, 2.00),
]
NECK = [
    (0.880, 0.310, 0.730, 1.392, 1.042, 3.25, 1.89), (0.980, 0.242, 0.786, 1.306, 1.036, 2.07, 1.91),
    (1.100, 0.190, 0.840, 1.232, 1.044, 2.11, 1.96), (1.240, 0.158, 0.884, 1.200, 1.048, 2.10, 1.97),
    (1.380, 0.135, 0.928, 1.218, 1.073, 2.08, 2.00), (1.530, 0.118, 0.984, 1.262, 1.123, 2.08, 2.00),
    (1.680, 0.106, 1.050, 1.306, 1.178, 2.10, 1.97), (1.800, 0.098, 1.092, 1.338, 1.215, 2.11, 1.96),
]
SKULL = [
    (1.850, 0.092, 1.219, 1.312), (1.880, 0.092, 1.134, 1.312), (1.910, 0.090, 1.146, 1.295), (1.940, 0.087, 1.141, 1.277),
    (1.980, 0.078, 1.141, 1.258), (2.020, 0.068, 1.134, 1.234), (2.060, 0.056, 1.112, 1.207), (2.100, 0.049, 1.095, 1.186),
    (2.130, 0.044, 1.093, 1.166), (2.160, 0.036, 1.084, 1.138), (2.180, 0.025, 1.084, 1.114), (2.192, 0.015, 1.080, 1.096),
]
DENTARY = [
    (1.841, 0.062, 1.122, 1.137), (1.870, 0.063, 1.109, 1.143), (1.900, 0.066, 1.104, 1.165), (1.940, 0.061, 1.096, 1.173),
    (1.980, 0.054, 1.093, 1.170), (2.020, 0.050, 1.092, 1.167), (2.060, 0.041, 1.083, 1.145), (2.100, 0.036, 1.075, 1.128),
    (2.130, 0.030, 1.063, 1.115), (2.155, 0.030, 1.060, 1.100), (2.170, 0.022, 1.067, 1.085),
]
```

SKULL: upper part of the head without lower jaw, skin of the pack, lower edge = upper jaw; exponent 3.2 fits the sections better than an ellipse. DENTARY: lower jaw, mouth closed: outlines of the scan plus 4 mm at the sides and 6 mm below.

### Legs

left leg, foot straight ahead; middle of the ring = point of the line hip-knee-ankle (shoulder-elbow-wrist) at height z plus the two offsets; superellipse of exponent 2.4: z, half length (front to back), half width (side to side), offset of the middle from the joint line in x and y. All in metres.

```python
HIND_RINGS = [
    (1.380, 0.255, 0.172, -0.007, 0.053), (1.300, 0.248, 0.168, -0.004, 0.050), (1.200, 0.240, 0.156, -0.001, 0.039),
    (1.100, 0.223, 0.145, 0.001, 0.031), (1.020, 0.205, 0.137, 0.003, 0.025), (0.940, 0.182, 0.131, 0.004, 0.018),
    (0.860, 0.160, 0.132, 0.005, 0.009), (0.790, 0.139, 0.139, 0.003, 0.002), (0.720, 0.114, 0.146, -0.015, -0.004),
    (0.660, 0.105, 0.149, -0.020, -0.012), (0.600, 0.102, 0.145, -0.023, -0.006), (0.530, 0.101, 0.120, -0.020, 0.007),
    (0.460, 0.102, 0.099, -0.011, 0.017), (0.400, 0.095, 0.096, -0.009, 0.018), (0.330, 0.089, 0.096, -0.007, 0.017),
    (0.270, 0.089, 0.102, -0.006, 0.013), (0.220, 0.088, 0.110, -0.003, 0.007), (0.170, 0.091, 0.113, -0.006, -0.002),
    (0.120, 0.107, 0.124, -0.008, -0.013), (0.070, 0.145, 0.149, 0.005, -0.031), (0.030, 0.166, 0.155, 0.007, -0.035),
    (0.000, 0.165, 0.144, 0.005, -0.029),
]
FORE_RINGS = [
    (0.900, 0.169, 0.123, -0.033, 0.033), (0.840, 0.165, 0.125, -0.009, 0.035), (0.770, 0.172, 0.132, 0.019, 0.042),
    (0.720, 0.188, 0.131, 0.036, 0.047), (0.660, 0.199, 0.124, 0.054, 0.043), (0.600, 0.168, 0.110, 0.032, 0.020),
    (0.555, 0.120, 0.103, 0.001, 0.002), (0.500, 0.119, 0.099, -0.020, -0.008), (0.440, 0.110, 0.089, -0.022, -0.004),
    (0.380, 0.101, 0.080, -0.020, -0.001), (0.310, 0.085, 0.081, -0.015, 0.000), (0.250, 0.077, 0.096, -0.010, 0.002),
    (0.190, 0.076, 0.106, -0.009, 0.013), (0.150, 0.080, 0.113, -0.002, 0.025), (0.100, 0.096, 0.138, 0.017, 0.031),
    (0.050, 0.098, 0.145, 0.045, 0.000), (0.000, 0.098, 0.145, 0.045, 0.000),
]
```

### Plates

`base` = middle of the lowest edge of the bone, model axes. Direction along the foot = (cos p, 0, sin p); direction upward = (-sin p cos l, side sin l, cos p cos l), with pitch p, lean l, side +1 left, -1 right. Outline point (x, y in mm) of `plate_NN_side`: base + x/1000 along + y/1000 upward. The bases already stand 5 to 10 mm farther out than in the mount so that nothing touches: do not move them again. Even numbers left, odd right, as plate 13 stands in the mount (the model has it the other way round; a mirror image is as good). The longer slope and the overhang point to the rear. Number 14 was never found (chosen).

| no. | body | side | over | base x, y, z (m) | pitch p | lean l | length x height, bone (mm) | in the skin (mm) | thickness base, middle, top (mm) | height with horn (mm) |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | neck | right | C2 | 1.779, -0.012, 1.297 | 14.4 | 5 | 45 x 99 | 33 | 11, 6, 2 | 107 |
| 2 | neck | left | C3 | 1.731, 0.012, 1.280 | 16.7 | 5 | 48 x 109 | 36 | 7, 8, 4 | 118 |
| 3 | neck | right | C4 | 1.679, -0.014, 1.266 | 17.1 | 5 | 54 x 109 | 36 | 15, 8, 2 | 117 |
| 4 | neck | left | C5 | 1.622, 0.013, 1.247 | 17.2 | 6 | 57 x 121 | 39 | 10, 7, 3 | 130 |
| 5 | neck | right | C5 | 1.538, -0.020, 1.226 | 16.3 | 8 | 162 x 118 | 35 | 26, 17, 4 | 127 |
| 6 | neck | left | C7 | 1.414, 0.019, 1.191 | 13.2 | 15 | 185 x 125 | 35 | 17, 11, 3 | 135 |
| 7 | neck | right | C9 | 1.262, -0.017, 1.150 | 3.9 | 14 | 199 x 262 | 52 | 14, 7, 3 | 282 |
| 8 | neck | left | C11 | 1.084, 0.018, 1.167 | -15.9 | 13 | 283 x 353 | 67 | 24, 8, 6 | 381 |
| 9 | torso | right | D1 | 0.859, -0.010, 1.302 | -35.3 | 14 | 376 x 461 | 83 | 20, 8, 6 | 498 |
| 10 | torso | left | D5 | 0.541, 0.012, 1.516 | -24.4 | 13 | 473 x 496 | 89 | 28, 14, 10 | 536 |
| 11 | torso | right | D9 | 0.110, -0.012, 1.675 | -12.6 | 15 | 488 x 469 | 84 | 20, 8, 4 | 504 |
| 12 | torso | left | D13 | -0.367, 0.014, 1.734 | -6 | 14 | 464 x 487 | 88 | 27, 9, 4 | 524 |
| 13 | torso | right | Cd3 | -0.877, -0.024, 1.783 | 1.4 | 11 | 584 x 616 | 111 | 17, 12, 6 | 659 |
| 14 | tail_1 | left | Cd10 | -1.394, 0.020, 1.783 | 3.7 | 13 | 600 x 580 | 104 | 35, 14, 11 | 620 |
| 15 | tail_2 | right | Cd16 | -1.880, -0.019, 1.733 | 6.8 | 13 | 446 x 530 | 95 | 26, 9, 5 | 567 |
| 16 | tail_2 | left | Cd22 | -2.292, 0.023, 1.719 | 6.8 | 11 | 428 x 373 | 67 | 32, 12, 6 | 399 |
| 17 | tail_3 | right | Cd27 | -2.608, -0.023, 1.689 | 11.8 | 12 | 272 x 239 | 45 | 20, 9, 5 | 255 |
| 18 | tail_3 | left | Cd31 | -2.802, 0.023, 1.654 | 13.2 | 8 | 206 x 169 | 36 | 21, 11, 4 | 180 |
| 19 | tail_4 | right | Cd33 | -2.944, -0.022, 1.632 | 13.5 | 6 | 114 x 96 | 24 | 13, 8, 4 | 102 |

The model may keep the plain bone sizes. If the horn is drawn, use `plate_NN_living_horn`: 8 to 43 mm higher, 4 to 15 mm wider in front and behind, 3 to 4 mm thicker on each face (chosen).

### Masses at 1,560 kg

Volumes of the body above, cut at the new joints, times the published densities (neck 800, trunk 850, everything else 1,000 kg/m3, plates and spikes 2,000), times one common factor of 0.9346. Before the factor: 1669 kg. The centre of mass then lies 0.383 m ahead of the hip joints and 0.234 m below them. Published for this skeleton: 0.381 and 0.428 ahead, 0.134 and 0.178 below (D25; two models). The model may also be brought to 1,680 kg, the sum of the published parts.

| body | mass (kg) | of it plates and spikes (kg) | centre x, y, z (m, model axes) | published part at 1,560 kg |
|---|---|---|---|---|
| tail_4 | 9.8 | 5 | -3.142, 0.000, 1.604 | - |
| tail_3 | 14.8 | 2.1 | -2.668, 0.000, 1.604 | - |
| tail_2 | 57.6 | 10.4 | -2.086, 0.000, 1.661 | - |
| tail_1 | 110.4 | 11.4 | -1.391, 0.000, 1.631 | - |
| torso | 1013.0 | 30 | -0.072, 0.000, 1.314 | - |
| neck | 83.3 | 4.6 | 1.154, 0.000, 1.080 | 47.2 |
| skull | 5.9 | 0 | 1.971, 0.000, 1.171 | 6.1 |
| each thigh | 62.0 | 0 | -0.595, 0.311, 1.104 | 83.5 |
| each shank | 18.7 | 0 | -0.626, 0.298, 0.493 | 22 |
| each foot | 10.7 | 0 | -0.656, 0.264, 0.081 | 4 |
| each upper arm | 23.3 | 0 | 0.660, 0.324, 0.731 | 21.3 |
| each forearm | 10.5 | 0 | 0.524, 0.286, 0.378 | 10.1 |
| each hand | 7.4 | 0 | 0.603, 0.283, 0.074 | 6.2 |

The thigh and the upper arm count here with the muscle up to their joints inside the trunk; only 23.9 and 18.4 kg of them lie outside the trunk. The published parts are cut elsewhere: neck 47.2 kg without the shoulders, thigh 83.5 kg with all muscle from the hip blade. The published tail of 232 kg (at 1,560) begins at the hips; behind the new first joint lie 193 kg. Cut at the joints of the PRESENT model the new body gives tail 174, trunk 1144, neck and head 49 kg: the present 185, 1,123 and 48 fit.

## Open points, not proportions

- **Walk.** 0.46 m a stride in 1.85 s is slow and short for a living animal: 1.15 m (1.05 to 1.3) in 2 s, 0.575 m/s (estimated from tracks and from living heavy animals). Order of the feet and share of the stride on the ground are right. It is a matter of control: name it, do not change it with the body.
- **Feet point straight ahead** in the model and its legs bend in one upright plane. In the evidence hands and feet turn 20 degrees outward (10 to 35, chosen) and the knee stands 41 mm farther out than the hip joint. Say so in the text of the model.
- **Range of neck and tail.** One joint of 16.6 degrees and four of 12 are enough for the walk, not for a strike or for looking back (evidence, chosen: 78 and 139.5 degrees to each side over all joints).
- **Plate 14.** 18 plates were found. Maidment et al. 2015 infer a nineteenth from a gap, Galton 2020 holds the 18 for the whole series. Keep 19 and say that number 14 is a choice.
- Springs of neck and tail follow the new masses and lengths; no evidence sets them.

## All rows

### Size and posture

| quantity | unit | model | evidence | range | label | difference | verdict | what to change | source |
|---|---|---|---|---|---|---|---|---|---|
| total length, level, beak to tail tip | m | 5.79 | 5.7 | 5.5 to 6 | estimated | +2 % | **fits** | keep | M15 M15-S1 |
| hip joints above the ground | m | 1.49 | 1.48 | 1.45 to 1.51 | estimated | +1 % | **fits** | 1.48; keep if easier | M15-S1 |
| shoulder joints above the ground | m | 0.95 | 0.842 | 0.76 to 0.9 | estimated | +13 % | **off** | 0.842 | M15-S1 |
| shoulder joints ahead of the hip joints | m | 1.42 | 1.34 | 1.27 to 1.42 | estimated | +6 % | **fits** | 1.34 | M15-S1 |
| distance between the two hip joints | m | 0.6 | 0.518 | 0.5 to 0.54 | estimated | +16 % | **clearly wrong** | 0.518 | M15-S1 |
| distance between the two shoulder joints | m | 0.51 | 0.56 | 0.46 to 0.6 | estimated | -9 % | **fits** | 0.56, together with the wider chest | M15-S1 |
| knee, inside angle at rest | deg | 133 | 165 | 160 to 172 | estimated | -19 % | **clearly wrong** | follows from the joint spacings and the place of the ankle; straighten | M15-S1 ML10 |
| elbow, inside angle at rest | deg | 148 | 135 | 110 to 145 | estimated | +10 % | **off** | follows; bend a little more | M15-S1 ML10 |
| knee ahead of the hip joint | m | 0.25 | 0.051 | 0 to 0.1 | estimated | +390 % | **clearly wrong** | 0.05: 0.25 makes a crouched leg | M15-S1 ML10 |
| elbow behind the shoulder joint | m | 0.101 | 0.207 | 0.16 to 0.25 | estimated | -51 % | **clearly wrong** | 0.207: the upper arm slopes 36 degrees back | M15-S1 ML10 |
| ankles beside the midline | m | 0.3 | 0.285 | 0.21 to 0.29 | estimated | +5 % | **off** | follows from the narrower hips | M15-S1 |
| wrists beside the midline | m | 0.255 | 0.27 | 0.25 to 0.31 | estimated | -6 % | **fits** | keep | M15-S1 |

### Distances between joints

| quantity | unit | model | evidence | range | label | difference | verdict | what to change | source |
|---|---|---|---|---|---|---|---|---|---|
| hip joint to knee joint | m | 0.868 | 0.767 | 0.75 to 0.78 | measured | +13 % | **clearly wrong** | 0.767: 0.868 is the whole thigh bone | M15-S1, M15 Table 3 |
| knee joint to ankle joint | m | 0.498 | 0.52 | 0.515 to 0.537 | measured | -4 % | **off** | 0.520: 0.498 is the shin bone without the ankle bones | M15-S1, M15 Table 3 |
| shoulder joint to elbow joint | m | 0.45 | 0.355 | 0.345 to 0.365 | measured | +27 % | **clearly wrong** | 0.355: 0.450 is the whole upper arm bone | M15-S1, M15 Table 3 |
| elbow joint to wrist joint | m | 0.312 | 0.3845 | 0.375 to 0.395 | measured | -19 % | **clearly wrong** | 0.3845: 0.312 is the radius alone | M15-S1, M15 Table 3 |
| ankle joint above the ground | m | 0.228 | 0.205 | 0.18 to 0.21 | estimated | +11 % | **off** | 0.205 | M15-S1 |
| wrist joint above the ground | m | 0.216 | 0.175 | 0.155 to 0.18 | estimated | +23 % | **clearly wrong** | 0.175 | M15-S1 |

### Trunk without plates

| quantity | unit | model | evidence | range | label | difference | verdict | what to change | source |
|---|---|---|---|---|---|---|---|---|---|
| highest place of the back | m | 2.01 | 1.895 | 1.86 to 1.92 | estimated | +6 % | **off** | 1.895 at x -0.20 (model -0.82); the tops of the spines reach 1.877 m | M15-S1 ML11 D25 |
| lowest place of the belly | m | 0.58 | 0.696 | 0.62 to 0.8 | chosen | -17 % | **off** | 0.70 between the elbows, rising to 0.81 at the hip blades and 0.97 at the hip joints | M15-S1 ML11 D25 |
| greatest width, over the front corners of the hip blades | m | 1.01 | 1.322 | 1.28 to 1.36 | estimated | -24 % | **clearly wrong** | 1.32 half a metre in front of the hip joints: the shelf is missing | M15, M15-S1 |
| depth of the trunk behind the hip joints (x -0.20) | m | 1.123 | 0.84 | 0.773 to 0.907 | estimated | +34 % | **clearly wrong** | from the table of sections | M15-S1 ML11 D25 |
| width of the trunk behind the hip joints (x -0.20) | m | 0.92 | 1.004 | 0.954 to 1.054 | estimated | -8 % | **off** | from the table of sections | M15-S1 ML11 D25 |
| depth of the trunk at the hip joints (x 0.05) | m | 1.267 | 0.887 | 0.816 to 0.958 | chosen | +43 % | **clearly wrong** | from the table of sections | M15-S1 ML11 D25 |
| width of the trunk at the hip joints (x 0.05) | m | 0.985 | 1.024 | 0.973 to 1.075 | estimated | -4 % | **fits** | from the table of sections | M15-S1 ML11 D25 |
| depth of the trunk at the front corners of the hip blades (x 0.50) | m | 1.32 | 0.987 | 0.908 to 1.066 | chosen | +34 % | **clearly wrong** | from the table of sections | M15-S1 ML11 D25 |
| width of the trunk at the front corners of the hip blades (x 0.50) | m | 1.006 | 1.322 | 1.256 to 1.388 | estimated | -24 % | **clearly wrong** | from the table of sections | M15-S1 ML11 D25 |
| depth of the trunk over the ribs (x 0.95) | m | 1.163 | 0.978 | 0.9 to 1.056 | chosen | +19 % | **clearly wrong** | from the table of sections | M15-S1 ML11 D25 |
| width of the trunk over the ribs (x 0.95) | m | 0.939 | 0.976 | 0.927 to 1.025 | estimated | -4 % | **fits** | from the table of sections | M15-S1 ML11 D25 |
| depth of the trunk at the shoulders (x 1.25) | m | 0.972 | 0.874 | 0.804 to 0.944 | chosen | +11 % | **off** | from the table of sections | M15-S1 ML11 D25 |
| width of the trunk at the shoulders (x 1.25) | m | 0.786 | 0.868 | 0.825 to 0.911 | estimated | -9 % | **off** | from the table of sections | M15-S1 ML11 D25 |
| volume of the whole body without plates | m3 | 1.99 | 1.81 | 1.6 to 2.05 | estimated | +10 % | **fits** | follows | M15-S1 ML11 D25 B15 |

### Tail and neck

| quantity | unit | model | evidence | range | label | difference | verdict | what to change | source |
|---|---|---|---|---|---|---|---|---|---|
| width of the tail at x -0.6 | m | 0.644 | 0.476 | 0.419 to 0.533 | estimated | +35 % | **clearly wrong** | slimmer; from the table of sections | M15-S1 ML11 |
| height of the tail at x -0.6 | m | 0.693 | 0.604 | 0.544 to 0.664 | estimated | +15 % | **off** | from the table of sections | M15-S1 ML11 |
| width of the tail at x -1.0 | m | 0.412 | 0.318 | 0.28 to 0.356 | estimated | +30 % | **clearly wrong** | slimmer; from the table of sections | M15-S1 ML11 |
| height of the tail at x -1.0 | m | 0.469 | 0.492 | 0.443 to 0.541 | estimated | -5 % | **fits** | from the table of sections | M15-S1 ML11 |
| width of the tail at x -1.6 | m | 0.26 | 0.196 | 0.172 to 0.22 | estimated | +33 % | **clearly wrong** | slimmer; from the table of sections | M15-S1 ML11 |
| height of the tail at x -1.6 | m | 0.327 | 0.391 | 0.352 to 0.43 | estimated | -16 % | **off** | from the table of sections | M15-S1 ML11 |
| width of the tail at x -2.2 | m | 0.169 | 0.116 | 0.102 to 0.13 | estimated | +46 % | **clearly wrong** | slimmer; from the table of sections | M15-S1 ML11 |
| height of the tail at x -2.2 | m | 0.208 | 0.247 | 0.222 to 0.272 | estimated | -16 % | **off** | from the table of sections | M15-S1 ML11 |
| middle of the tail above the ground at x -1.24 | m | 1.31 | 1.613 | 1.5 to 1.72 | chosen | -19 % | **clearly wrong** | raise by 0.3 m: the tail leaves the hips level | M15-S1 C98 |
| tail tip above the ground | m | 1.275 | 1.529 | 1.3 to 1.9 | chosen | -17 % | **off** | 1.53 | M15-S1 C98 |
| tail tip behind the hip joints | m | 3.11 | 2.885 | 2.8 to 2.95 | estimated | +8 % | **off** | 2.885 | M15-S1 |
| joint at the root of the neck ahead of the hip joints | m | 1.678 | 1.455 | 1.4 to 1.51 | estimated | +15 % | **clearly wrong** | 1.455, between C13 and D1 | M15-S1 |
| joint at the root of the neck above the ground | m | 0.956 | 1.168 | 1.1 to 1.24 | estimated | -18 % | **clearly wrong** | 1.168 | M15-S1 |
| width of the neck at x 1.86 | m | 0.308 | 0.316 | 0.278 to 0.354 | estimated | -2 % | **fits** | keep | M15-S1 ML11 |
| width of the neck at x 2.15 | m | 0.223 | 0.236 | 0.208 to 0.264 | estimated | -5 % | **fits** | keep | M15-S1 ML11 |

### Head

| quantity | unit | model | evidence | range | label | difference | verdict | what to change | source |
|---|---|---|---|---|---|---|---|---|---|
| length, bone to the tip of the beak (the horn adds 6 to 12 mm) | m | 0.375 | 0.375 | 0.37 to 0.39 | measured | +0 % | **fits** | keep | L16, M15-S1 |
| greatest width with skin | m | 0.212 | 0.184 | 0.176 to 0.196 | estimated | +15 % | **off** | 0.184 | L16 M15-S1 |
| beak tip ahead of the hip joints | m | 2.68 | 2.815 | 2.7 to 2.85 | estimated | -5 % | **fits** | 2.815 with horn | L16 M15-S1 |
| beak tip above the ground at rest | m | 0.677 | 1.085 | 0.6 to 1.3 | chosen | -38 % | **fits** | inside the range, but 0.68 is a feeding pose; 1.085 for a relaxed stand | L16 M15-S1 |

### Weight and balance

| quantity | unit | model | evidence | range | label | difference | verdict | what to change | source |
|---|---|---|---|---|---|---|---|---|---|
| weight | kg | 1560 | 1680 | 1560 to 2120 | estimated | -7 % | **fits** | keep: published for this individual (B15) | B15, D25 |
| centre of mass ahead of the hip joints | m | 0.282 | 0.4 | 0.38 to 0.43 | estimated | -30 % | **clearly wrong** | 0.38 to 0.43 | D25 |
| centre of mass below the hip joints | m | 0.26 | 0.18 | 0.13 to 0.25 | estimated | +44 % | **off** | 0.13 to 0.25: published 0.134 and 0.178, own outline with the published densities 0.23 | D25 |
| share of the weight on the hind feet at rest | % | 80.5 | 67 | 61 to 70 | estimated | +20 % | **clearly wrong** | 61 to 70 per cent. Four fifths belongs to an older model of a mount put together from several animals (ML14) | D25 |
| mass of neck and head, ahead of the present neck joint | kg | 48 | 49 | 42 to 56 | estimated | -2 % | **fits** | fits; moves with the new joint, see the ready table | body of the pack cut at the joints of the present model, published densities, total 1,560 kg |
| mass of the trunk between the present joints | kg | 1123 | 1144 | 1030 to 1259 | estimated | -2 % | **fits** | fits; see the ready table | body of the pack cut at the joints of the present model, published densities, total 1,560 kg |
| mass of the tail with plates and spikes, behind the present tail joint | kg | 185 | 174 | 148 to 201 | estimated | +6 % | **fits** | fits. The published 249 kg count the tail from the hips on; the first joint of the model lies 0.58 m farther back | body of the pack cut at the joints of the present model, published densities, total 1,560 kg |
| mass of the head alone | kg | 19 | 6 | 5 to 8 | estimated | +222 % | **clearly wrong** | 6 kg; the other 13 kg belong to the neck | D25 |
| mass of all plates and spikes | kg | 35 | 64 | 34 to 90 | estimated | -45 % | **fits** | fits: 34 kg is the bone alone (Brassey et al. 2015), 64 the free part with horn, 90 the published model of 2025 | B15 D25 |
| mass of each hind limb | kg | 77 | 91 | 53 to 109 | estimated | -16 % | **fits** | a matter of where the thigh ends: 53 kg outside the trunk, 91 with the muscle up to the hip joint, 109 published | D25 |
| mass of each fore limb | kg | 25 | 41 | 36 to 41 | estimated | -39 % | **clearly wrong** | a third too light: 36 kg outside the trunk, 41 with the shoulder muscle, 38 published | D25 |

### Plates (bone)

| quantity | unit | model | evidence | range | label | difference | verdict | what to change | source |
|---|---|---|---|---|---|---|---|---|---|
| plate 1, place along the back (x) | m | 2.168 | 2.391 | 2.291 to 2.491 | estimated | -0.223 m | **off** | model x 1.771 | M15 M15-S1 GA20 |
| plate 1, height | m | 0.095 | 0.099 | 0.093 to 0.105 | measured | -4 % | **fits** | 0.099 | M15, M15-S1 |
| plate 1, length | m | 0.1 | 0.045 | 0.041 to 0.049 | measured | +122 % | **clearly wrong** | 0.045 | M15, M15-S1 |
| plate 2, place along the back (x) | m | 2.012 | 2.341 | 2.241 to 2.441 | estimated | -0.329 m | **clearly wrong** | model x 1.721 | M15 M15-S1 GA20 |
| plate 2, height | m | 0.115 | 0.109 | 0.103 to 0.115 | measured | +6 % | **fits** | 0.109 | M15, M15-S1 |
| plate 2, length | m | 0.13 | 0.048 | 0.044 to 0.052 | measured | +171 % | **clearly wrong** | 0.048 | M15, M15-S1 |
| plate 3, place along the back (x) | m | 1.834 | 2.288 | 2.188 to 2.388 | estimated | -0.454 m | **clearly wrong** | model x 1.668 | M15 M15-S1 GA20 |
| plate 3, height | m | 0.155 | 0.109 | 0.103 to 0.115 | measured | +42 % | **clearly wrong** | 0.109 | M15, M15-S1 |
| plate 3, length | m | 0.17 | 0.054 | 0.049 to 0.059 | measured | +215 % | **clearly wrong** | 0.054 | M15, M15-S1 |
| plate 4, place along the back (x) | m | 1.659 | 2.231 | 2.131 to 2.331 | estimated | -0.572 m | **clearly wrong** | model x 1.611 | M15 M15-S1 GA20 |
| plate 4, height | m | 0.216 | 0.121 | 0.114 to 0.128 | measured | +79 % | **clearly wrong** | 0.121 | M15, M15-S1 |
| plate 4, length | m | 0.21 | 0.057 | 0.052 to 0.062 | measured | +268 % | **clearly wrong** | 0.057 | M15, M15-S1 |
| plate 5, place along the back (x) | m | 1.477 | 2.148 | 2.048 to 2.248 | estimated | -0.671 m | **clearly wrong** | model x 1.528 | M15 M15-S1 GA20 |
| plate 5, height | m | 0.274 | 0.118 | 0.111 to 0.125 | measured | +132 % | **clearly wrong** | 0.118 | M15, M15-S1 |
| plate 5, length | m | 0.26 | 0.162 | 0.154 to 0.17 | measured | +60 % | **clearly wrong** | 0.162 | M15, M15-S1 |
| plate 6, place along the back (x) | m | 1.298 | 2.026 | 1.926 to 2.126 | estimated | -0.728 m | **clearly wrong** | model x 1.406 | M15 M15-S1 GA20 |
| plate 6, height | m | 0.332 | 0.125 | 0.118 to 0.132 | measured | +166 % | **clearly wrong** | 0.125 | M15, M15-S1 |
| plate 6, length | m | 0.3 | 0.185 | 0.176 to 0.194 | measured | +62 % | **clearly wrong** | 0.185 | M15, M15-S1 |
| plate 7, place along the back (x) | m | 1.101 | 1.879 | 1.779 to 1.979 | estimated | -0.778 m | **clearly wrong** | model x 1.259 | M15 M15-S1 GA20 |
| plate 7, height | m | 0.386 | 0.262 | 0.251 to 0.273 | measured | +47 % | **clearly wrong** | 0.262 | M15, M15-S1 |
| plate 7, length | m | 0.34 | 0.199 | 0.19 to 0.208 | measured | +71 % | **clearly wrong** | 0.199 | M15, M15-S1 |
| plate 8, place along the back (x) | m | 0.898 | 1.722 | 1.622 to 1.822 | estimated | -0.824 m | **clearly wrong** | model x 1.102 | M15 M15-S1 GA20 |
| plate 8, height | m | 0.448 | 0.353 | 0.339 to 0.367 | measured | +27 % | **clearly wrong** | 0.353 | M15, M15-S1 |
| plate 8, length | m | 0.39 | 0.283 | 0.272 to 0.294 | measured | +38 % | **clearly wrong** | 0.283 | M15, M15-S1 |
| plate 9, place along the back (x) | m | 0.679 | 1.526 | 1.426 to 1.626 | estimated | -0.847 m | **clearly wrong** | model x 0.906 | M15 M15-S1 GA20 |
| plate 9, height | m | 0.5 | 0.461 | 0.444 to 0.478 | measured | +8 % | **off** | 0.461 | M15, M15-S1 |
| plate 9, length | m | 0.42 | 0.376 | 0.362 to 0.39 | measured | +12 % | **off** | 0.376 | M15, M15-S1 |
| plate 10, place along the back (x) | m | 0.453 | 1.197 | 1.097 to 1.297 | estimated | -0.744 m | **clearly wrong** | model x 0.577 | M15 M15-S1 GA20 |
| plate 10, height | m | 0.545 | 0.496 | 0.478 to 0.514 | measured | +10 % | **off** | 0.496 | M15, M15-S1 |
| plate 10, length | m | 0.46 | 0.473 | 0.456 to 0.49 | measured | -3 % | **fits** | 0.473 | M15, M15-S1 |
| plate 11, place along the back (x) | m | 0.223 | 0.748 | 0.648 to 0.848 | estimated | -0.525 m | **clearly wrong** | model x 0.128 | M15 M15-S1 GA20 |
| plate 11, height | m | 0.575 | 0.469 | 0.452 to 0.486 | measured | +23 % | **clearly wrong** | 0.469 | M15, M15-S1 |
| plate 11, length | m | 0.49 | 0.488 | 0.47 to 0.506 | measured | +0 % | **fits** | 0.488 | M15, M15-S1 |
| plate 12, place along the back (x) | m | -0.02 | 0.262 | 0.162 to 0.362 | estimated | -0.282 m | **clearly wrong** | model x -0.358 | M15 M15-S1 GA20 |
| plate 12, height | m | 0.639 | 0.487 | 0.469 to 0.505 | measured | +31 % | **clearly wrong** | 0.487 | M15, M15-S1 |
| plate 12, length | m | 0.52 | 0.464 | 0.447 to 0.481 | measured | +12 % | **off** | 0.464 | M15, M15-S1 |
| plate 13, place along the back (x) | m | -0.269 | -0.26 | -0.36 to -0.16 | estimated | -0.009 m | **fits** | model x -0.880 | M15 M15-S1 GA20 |
| plate 13, height | m | 0.785 | 0.616 | 0.595 to 0.637 | measured | +27 % | **clearly wrong** | 0.616 | M15, M15-S1 |
| plate 13, length | m | 0.53 | 0.584 | 0.563 to 0.605 | measured | -9 % | **off** | 0.584 | M15, M15-S1 |
| plate 14, place along the back (x) | m | -0.541 | -0.781 | -0.881 to -0.681 | chosen | +0.240 m | **off** | model x -1.401 | M15 M15-S1 GA20 |
| plate 14, height | m | 0.559 | 0.58 | 0.56 to 0.6 | chosen | -4 % | **fits** | 0.580 | M15, M15-S1 |
| plate 14, length | m | 0.49 | 0.6 | 0.579 to 0.621 | chosen | -18 % | **clearly wrong** | 0.600 | M15, M15-S1 |
| plate 15, place along the back (x) | m | -0.796 | -1.271 | -1.371 to -1.171 | estimated | +0.475 m | **clearly wrong** | model x -1.891 | M15 M15-S1 GA20 |
| plate 15, height | m | 0.488 | 0.53 | 0.511 to 0.549 | measured | -8 % | **off** | 0.530 | M15, M15-S1 |
| plate 15, length | m | 0.43 | 0.446 | 0.43 to 0.462 | measured | -4 % | **fits** | 0.446 | M15, M15-S1 |
| plate 16, place along the back (x) | m | -1.078 | -1.68 | -1.78 to -1.58 | estimated | +0.602 m | **clearly wrong** | model x -2.300 | M15 M15-S1 GA20 |
| plate 16, height | m | 0.408 | 0.373 | 0.359 to 0.387 | measured | +9 % | **off** | 0.373 | M15, M15-S1 |
| plate 16, length | m | 0.38 | 0.428 | 0.412 to 0.444 | measured | -11 % | **off** | 0.428 | M15, M15-S1 |
| plate 17, place along the back (x) | m | -1.365 | -1.997 | -2.097 to -1.897 | estimated | +0.632 m | **clearly wrong** | model x -2.617 | M15 M15-S1 GA20 |
| plate 17, height | m | 0.305 | 0.239 | 0.229 to 0.249 | measured | +28 % | **clearly wrong** | 0.239 | M15, M15-S1 |
| plate 17, length | m | 0.31 | 0.272 | 0.261 to 0.283 | measured | +14 % | **off** | 0.272 | M15, M15-S1 |
| plate 18, place along the back (x) | m | -1.622 | -2.19 | -2.29 to -2.09 | estimated | +0.568 m | **clearly wrong** | model x -2.810 | M15 M15-S1 GA20 |
| plate 18, height | m | 0.222 | 0.169 | 0.161 to 0.177 | measured | +31 % | **clearly wrong** | 0.169 | M15, M15-S1 |
| plate 18, length | m | 0.245 | 0.206 | 0.197 to 0.215 | measured | +19 % | **clearly wrong** | 0.206 | M15, M15-S1 |
| plate 19, place along the back (x) | m | -1.872 | -2.33 | -2.43 to -2.23 | estimated | +0.458 m | **clearly wrong** | model x -2.950 | M15 M15-S1 GA20 |
| plate 19, height | m | 0.15 | 0.096 | 0.09 to 0.102 | measured | +56 % | **clearly wrong** | 0.096 | M15, M15-S1 |
| plate 19, length | m | 0.175 | 0.114 | 0.108 to 0.12 | measured | +54 % | **clearly wrong** | 0.114 | M15, M15-S1 |
| highest place of the animal, bone of plate 13 | m | 2.729 | 2.38 | 2.3 to 2.45 | estimated | +15 % | **clearly wrong** | 2.38 | M15 M15-S1 GA20 |
| thickness of plate 13 in its lower half | m | 0.087 | 0.017 | 0.012 to 0.03 | measured | +412 % | **clearly wrong** | 17 mm at the base, 12 in the middle, 6 near the top; with horn 23, 20, 14 | M15-S1 |
| thickness of plate 10 in its lower half | m | 0.076 | 0.028 | 0.02 to 0.032 | measured | +171 % | **clearly wrong** | 28 mm at the base, 14 in the middle, 10 near the top | M15, M15-S1 |

### Spikes (bone)

| quantity | unit | model | evidence | range | label | difference | verdict | what to change | source |
|---|---|---|---|---|---|---|---|---|---|
| front pair, base (x) | m | -2.485 | -2.41 | -2.46 to -2.36 | estimated | -0.075 m | **off** | model x -3.030 | M15-S1 C98 GA20 |
| front pair, length | m | 0.371 | 0.378 | 0.37 to 0.385 | measured | -2 % | **fits** | keep | M15 Table 5 |
| front pair, rise above level | deg | 40 | 25 | 20 to 30 | estimated | +60 % | **clearly wrong** | 25 | C98, M15-S1 |
| front pair, outward from the tail, seen from above | deg | 62 | 57 | 50 to 72 | estimated | +9 % | **fits** | 57 | C98, M15-S1 |
| rear pair, base (x) | m | -2.751 | -2.597 | -2.65 to -2.55 | estimated | -0.154 m | **off** | model x -3.217 | M15-S1 C98 GA20 |
| rear pair, length | m | 0.37 | 0.348 | 0.34 to 0.356 | measured | +6 % | **off** | 0.348 | M15 Table 5 |
| rear pair, rise above level | deg | 35 | 28 | 23 to 33 | estimated | +25 % | **off** | 28 | C98, M15-S1 |
| rear pair, outward from the tail, seen from above | deg | 54 | 41 | 31 to 45 | estimated | +32 % | **clearly wrong** | 41 | C98, M15-S1 |

### Legs and feet

| quantity | unit | model | evidence | range | label | difference | verdict | what to change | source |
|---|---|---|---|---|---|---|---|---|---|
| hind leg at z 0.72, front to back | m | 0.246 | 0.228 | 0.201 to 0.255 | estimated | +8 % | **fits** | 0.228 | M15-S1 |
| hind leg at z 0.72, side to side | m | 0.225 | 0.291 | 0.256 to 0.326 | estimated | -23 % | **clearly wrong** | 0.291 | M15-S1 |
| hind leg at z 0.40, front to back | m | 0.176 | 0.19 | 0.167 to 0.213 | estimated | -7 % | **fits** | 0.190 | M15-S1 |
| hind leg at z 0.40, side to side | m | 0.175 | 0.192 | 0.169 to 0.215 | estimated | -9 % | **fits** | 0.192 | M15-S1 |
| hind leg at z 0.22, front to back | m | 0.164 | 0.176 | 0.155 to 0.197 | estimated | -7 % | **fits** | 0.176 | M15-S1 |
| hind leg at z 0.22, side to side | m | 0.171 | 0.219 | 0.193 to 0.245 | estimated | -22 % | **off** | 0.219 | M15-S1 |
| fore leg at z 0.72, front to back | m | 0.21 | 0.376 | 0.331 to 0.421 | estimated | -44 % | **clearly wrong** | 0.376 | M15-S1 |
| fore leg at z 0.72, side to side | m | 0.176 | 0.262 | 0.231 to 0.293 | estimated | -33 % | **clearly wrong** | 0.262 | M15-S1 |
| fore leg at z 0.38, front to back | m | 0.152 | 0.202 | 0.178 to 0.226 | estimated | -25 % | **clearly wrong** | 0.202 | M15-S1 |
| fore leg at z 0.38, side to side | m | 0.139 | 0.159 | 0.14 to 0.178 | estimated | -13 % | **fits** | 0.159 | M15-S1 |
| fore leg at z 0.19, front to back | m | 0.123 | 0.153 | 0.135 to 0.171 | estimated | -20 % | **off** | 0.153 | M15-S1 |
| fore leg at z 0.19, side to side | m | 0.135 | 0.212 | 0.187 to 0.237 | estimated | -36 % | **clearly wrong** | 0.212 | M15-S1 |
| hind sole, length | m | 0.389 | 0.33 | 0.3 to 0.38 | estimated | +18 % | **off** | 0.330 | M15-S1 Guillaume2022 Castanera2024 Mateus2011 |
| hind sole, width | m | 0.271 | 0.297 | 0.25 to 0.3 | estimated | -9 % | **fits** | 0.297 | M15-S1 Guillaume2022 Castanera2024 Mateus2011 |
| fore sole, length | m | 0.174 | 0.195 | 0.177 to 0.205 | estimated | -11 % | **off** | 0.195 | M15-S1 Guillaume2022 Castanera2024 Mateus2011 |
| fore sole, width | m | 0.254 | 0.29 | 0.24 to 0.3 | estimated | -12 % | **fits** | 0.290 | M15-S1 Guillaume2022 Castanera2024 Mateus2011 |
| feet turned outward | deg | 0 | 20 | 10 to 35 | chosen | -20 deg | **off** | a simplification of the model; say so in its text | M15-S1 Guillaume2022 Castanera2024 Mateus2011 |

### Walk

| quantity | unit | model | evidence | range | label | difference | verdict | what to change | source |
|---|---|---|---|---|---|---|---|---|---|
| stride | m | 0.46 | 1.15 | 1.05 to 1.3 | estimated | -60 % | **off** | the walk is a matter of control, not of proportion: name it as an open point | Castanera2024 hutchinson2006 dePolo2020 |
| time for a stride | s | 1.85 | 2 | 1.8 to 2.6 | estimated | -7 % | **fits** | keep | Castanera2024 hutchinson2006 dePolo2020 |
| speed | m/s | 0.249 | 0.575 | 0.45 to 0.75 | estimated | -57 % | **off** | as the stride | Castanera2024 hutchinson2006 dePolo2020 |
| share of the stride on the ground | share | 0.77 | 0.74 | 0.68 to 0.78 | estimated | +4 % | **fits** | keep | Castanera2024 hutchinson2006 dePolo2020 |

### Joint limits

| quantity | unit | model | evidence | range | label | difference | verdict | what to change | source |
|---|---|---|---|---|---|---|---|---|---|
| tail, all joints together, to each side | deg | 48 | 139.5 | 85 to 187 | chosen | -66 % | **off** | four joints of 12 degrees; enough for the walk, not for a strike | ML11 C98 |
| neck, all joints together, to each side | deg | 16.6 | 78 | 70 to 91 | chosen | -79 % | **off** | one joint; enough for the walk | ML11 |

## Texts and tests that repeat the old numbers

- `examples/stegosaurus_stenops/README.md` line 3 and line 17: 5.79 m becomes 5.70 m; line 18: the head is then 6.6 % of the length.
- Same file, lines 19 and 20: 0.450 / 0.312 and 0.868 / 0.498 m are lengths of whole bones (humerus, radius, femur, tibia) and right as such. As distances between joints they are wrong: 0.355 / 0.385 and 0.767 / 0.520 m.
- Same file, line 21: joint heights 0.95 / 1.49 m become 0.842 / 1.480 m. Line 22: "tallest nominal blade 0.785 m" becomes 0.616 m; 0.785 m is the greatest slanting measure of plate 13 in Table 4. Line 23: soles become 0.195 x 0.290 and 0.330 x 0.297 m.
- Same file, line 11: "roughly four-fifths of the standing load on the hindlimbs" comes from an older reconstruction (Mallison 2014). For this skeleton 61 to 70 % follow from Dempsey et al. 2025. Lines 39 to 45 are measured results of the old body.
- `environments/shared/tests/test_stegosaurus_reference.py` line 36 locks 0.450, 0.312, 0.868, 0.498. Its other tests hold with the new numbers: length between 5.5 and 6.0 m, plates in order from front to rear, sides alternating, 19 plates, 4 spikes, a broader fore sole and a longer hind sole. Ratio of the soles 0.59: the limit of 0.50 in line 46 must become 0.65.
- `validation.json`, `anatomy.jpg`, `gait.png` and every film belong to the old body.
- `/home/user/website/docs/fossil-record/stegosaurus_stenops.md` line 10: 5.79 m. Line 6 ("Eighteen plates and four tail spikes were found in place"): plate 15 lay about 2 m from the tail (Galton 2020, p. 333); one sentence about his 18 would be fair.
- `/home/user/website/src/pages/animals/stegosaurus.tsx` line 25 (5.79 m) and lines 48 to 50 (0.25 m/s, 0.46 m, 80.5 %). `src/data/modelDimensions.generated.json` line 37 and `static/img/animals/SOURCES.md` line 13 must be made again with the new body.

## Not worth changing

- total length by itself: 5.70 or 5.79 m, both inside 5.5 to 6.0. It follows from neck, trunk and tail
- the height of the hip joints: 1.48 or 1.49 m
- the weight: 1,560 kg is published for this individual (Brassey et al. 2015); 1,680 kg follows from the newer study
- the length of the head and of the front spikes, the width of the neck
- the distance between the shoulder joints (0.51 against 0.56, range 0.46 to 0.60), as long as the chest is not made narrower
- the width of the trunk over the ribs and at the hip joints
- a horn cover on the plates: 8 to 52 mm beyond the tips of the bones, not known from any stegosaur
- rhythm and order of the walk
- which side the odd plates stand on, unless the plates are built anew anyway
- skin and colours: nothing is known for this animal
