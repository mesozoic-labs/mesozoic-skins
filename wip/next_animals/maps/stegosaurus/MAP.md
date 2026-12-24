# Map: what a correction of the *Stegosaurus stenops* reference would touch

Made on 2026-12-24 (UTC) by running and reading the code. Nothing in the repositories was changed.

| Short name | Path |
|---|---|
| R | /home/user/mesozoic-labs/proportions, commit e9f6c797 (main), clean before and after |
| E | R/examples/stegosaurus_stenops |
| W | /home/user/website, commit e70d98c, clean before and after |
| S | /tmp/claude-0/s/175075497205/scratchpad/maps/stegosaurus (this folder: `scripts/`, `out/`, `look/`, `copy/`) |

Line numbers are those of the two commits above. **Measured** = I ran it. **Inferred** = I concluded it from code. **Not checked** is said where it applies; the list is in section 5.4.
Working trees for the correction were made while I was writing: /home/user/mesozoic-labs/stego and /home/user/website-stego (both on `work-stegosaurus`), Python /tmp/claude-0/s/175075497205/scratchpad/venvs/stego/bin/python (imports `environments` from the stego tree; checked).

## 0. The short answer

1. The model is an **example, not a registered species**: no environment, config, plant revision, manifest, digest, catalog entry, golden, calibration, trained policy or Play exhibit depends on it. Its record is `validation.json`, which no test reads. The nearest precedent is the *Nanaimoteuthis* swimmer.
2. The model files are **generated** by `python -m examples.stegosaurus_stenops.build` from Python tables, in under a second, and the committed files come out byte for byte.
3. **Whole bones are used as joint spacing, in all four legs.** Humerus 450, radius 312, femur 868 and tibia 498 mm are the "Total length ... maxima" of Table 3 in Maidment et al. 2015 (I compared them with the paper's text). `limbs.py:35-36` uses them as the distances between joint centers, and a test pins them (`test_stegosaurus_reference.py:36`).
4. For the tests, a correction must change: `limbs.py` (and usually `walk.py`), the two generated XML files, and one line of one test. Everything else is texts, records and pictures that would be out of date without any test noticing.
5. **The walk survives a correction of the legs.** Thigh and shin x0.95 pass all 21 checks with the hips where they are. x0.90 fails 9 checks if the hips stay at 1.49 m (the foot is out of reach) and passes if the hips come down with the legs. Forelegs shorter than now need a shorter step, a more bent elbow or a deeper settle. The researchers' provisional joint places (section 7.5, not final) pass everything with one constant changed.
6. One validation takes 6 s (20 s walk) or 17 s (60 s walk), so tuning by trial is cheap.
7. Other mismatches with the model's own source, found on the way: plates 1 to 8 are 1.4 to 3.7 times as long as in Table 4 of the same paper (section 1.9), and the drawn trunk has 1.72 m3 for 1,123 kg (651 kg/m3), so outline and mass do not belong together.

## 1. The model as it is now

Measured with MuJoCo 3.10.0 on `E/model.xml` at `qpos0` (there is no keyframe; the neutral state is the home pose). Script `S/scripts/measure.py`, full listing `S/out/measure_base.txt`.
x points forward, y to the left, z up, floor at z = 0. The root body `torso` sits at (0, 0, 1.200) with a free joint.
nq 31, nv 30, nu 16, 19 bodies (with the world), 25 joints, 76 geoms, 27 meshes, 5 skins, 7 sites, 0 keyframes, time step 0.002 s, `implicitfast`, elliptic cone.

### 1.1 Bodies

| Body | World position x, y, z (m) | Own mass (kg) | With children (kg) | Center of mass x, z (m) |
|---|---|---|---|---|
| torso | 0, 0, 1.200 | 1,123 | 1,560 | -0.1898, 1.3063 |
| neck (with skull) | 1.058, 0, 0.956 | 48 | 48 | 1.5270, 0.8316 |
| tail_1 | -1.195, 0, 1.460 | 115 | 185 | -1.5050, 1.3645 |
| tail_2 | -1.860, 0, 1.310 | 48 | 70 | -2.2375, 1.2504 |
| tail_3 | -2.623, 0, 1.240 | 17 | 22 | -2.8590, 1.2309 |
| tail_4 | -3.121, 0, 1.240 | 5 | 5 | -3.3970, 1.2640 |
| lf_upper, rf_upper (shoulder) | 0.800, +-0.255, 0.950 | 16 | 25 | 0.7558, 0.7570 |
| lf_lower, rf_lower (elbow) | 0.69949, +-0.255, 0.51137 | 6 | 9 | 0.7437, 0.3814 |
| lf_foot, rf_foot (wrist) | 0.800, +-0.255, 0.216 | 3 | 3 | 0.8100, 0.0960 |
| lh_upper, rh_upper (hip) | -0.620, +-0.300, 1.490 | 54 | 77 | -0.5100, 1.1243 |
| lh_lower, rh_lower (knee) | -0.37009, +-0.300, 0.65875 | 17 | 23 | -0.4801, 0.4692 |
| lh_foot, rh_foot (ankle) | -0.620, +-0.300, 0.228 | 6 | 6 | -0.6100, 0.1080 |

Total 1,560.0 kg. Center of mass (-0.3376, 0, 1.2302): 0.282 m ahead of the hips, 19.9% of the 1.42 m from hip to shoulder, so statically 80.1% of the weight is on the hindfeet (80.49% in the simulated stand).
Sum: trunk 395 + 490 + 208 and armor 30, neck 48, tail 185, legs 2 x 25 and 2 x 77.

### 1.2 Joint-center to joint-center lengths (m)

| Segment | Fore | Hind | Fore/hind |
|---|---|---|---|
| upper (humerus, femur) | 0.450, 12.9 deg back | 0.868, 16.7 deg forward | 0.518 |
| lower (radius, tibia) | 0.312, 18.8 deg forward | 0.498, 30.1 deg back | 0.627 |
| wrist or ankle to the ground | 0.216 | 0.228 | |
| inner angle of elbow or knee | 148.3 deg | 133.2 deg | |
| joint height | shoulder 0.950 | hip 1.490 | |
| height / leg length available (`reach`) | 0.963 | 0.924 | |

Each foot stands straight below its shoulder or hip. Hip to shoulder: 1.420 along, 0.540 lower, 0.045 narrower, 1.519 apart. Tail joints 0.682, 0.766 and 0.498 apart. Neck joint 0.258 ahead of the shoulder. Hip to beak tip 2.680, hip to tail tip 3.110.

### 1.3 Visible surface

Whole animal x -3.730 to 2.060, y +-0.505, z 0.0018 to 2.729: **5.790 long, 1.010 wide, 2.727 high**. These three are the numbers of the website (`modelDimensions.generated.json`).
Hide without plates: 2.010 m high at x -0.69. Lowest belly 0.580 at x 0.39; the lowest part beside the feet is the lower end of the shin (contact capsule at z 0.187). The trunk is widest (1.010) at x -0.31.
Skins: `axial_hide` 3,194 vertices and 6,384 faces, each leg hide 1,056 and 2,108. All five are closed (every edge has two faces).

### 1.4 Feet

Rectangle around the sole pads: forefoot 0.161 long x 0.252 wide (0.0406 m2), hindfoot 0.393 x 0.278 (0.1093 m2), ratio 0.371. Forefoot: 3 ellipsoids, 2 nails. Hindfoot: heel and 3 toe ellipsoids, 3 hooves.
Hindfoot x -0.797 to -0.404, so the ankle stands above the middle of the sole.

### 1.5 Joints

| Joint | Range (rad) | Motor limit or spring k / damping c |
|---|---|---|
| `lf_roll`, `rf_roll`; `lh_roll`, `rh_roll` | +-0.55 | +-1,800 / +-4,200 N m |
| `*_pitch` | +-0.95 | same |
| `lf_flex`, `rf_flex` (elbow) | -1.50 to **0.50** (positive straightens) | +-1,800 |
| `lh_flex`, `rh_flex` (knee) | **-0.50** to 1.60 (negative straightens) | +-4,200 |
| `*_ankle` (wrist, ankle) | +-1.20 | same |
| neck_pitch, neck_yaw | +-0.21, +-0.29 | k 5,400 / 1,550, c 215 / 90 |
| tail_1_pitch, tail_1_yaw | +-0.14, +-0.21 | k 36,000 / 9,000, c 600 / 400 |
| tail_2_yaw | +-0.21 | k 2,550, c 110 |
| tail_3_pitch, tail_3_yaw | +-0.14, +-0.21 | k 1,840 / 460, c 36 / 24 |
| tail_4_yaw | +-0.21 | k 73, c 5 |

Leg joints: damping 9, armature 0.3. **Zero is the resting pose**, not a straight leg: the elbow rests 0.553 rad from straight and stops 3 deg short of straight; the knee rests 0.818 rad from straight and stops 18 deg short.

### 1.6 What is physical and what is only drawn

- Physical, in geom group 3 and so invisible: nine ellipsoids `axial_collision_*` (mass and contact), `trunk_armour_inertia` (30 kg, no contact), eight massless leg capsules `*_guard`, fourteen massless sole ellipsoids. The legs carry explicit inertials.
- Drawn only, massless: the five skins, 19 plates, 4 spikes, beak, lower jaw, eyes, nostrils, nails and hooves. `validate.py` still measures them for ground clearance.
- Volumes (Measured, `S/out/volumes_base.txt`): axial hide 1.970 m3. Torso part 1.725 m3 for 1,123 kg = **651 kg/m3**; tail_1 0.127 (908), tail_2 0.051 (937), tail_3 0.013 (1,329), tail_4 0.005 (1,058), neck and head 0.050 (965); a foreleg 0.0224 m3 for 25 kg (1,117), a hind leg 0.0945 m3 for 77 kg (815, part of it inside the trunk). Largest section 1.050 m2 at x -0.25. Whole drawn body about 2.20 m3 with overlaps, about 708 kg/m3.

### 1.7 Standing and walking (Measured)

- Standing 5 s: root -1.0 mm; forefoot 1,492 N each, hindfoot 6,160 N each. Elbow 168 of 1,800 N m, knee 1,487 of 4,200, all others below 60.
- The passive springs carry **no preload**: neck_pitch sags 2.3 deg, tail_1_pitch 1.9 deg, tail_3_pitch 2.4 deg. Snout 42 mm and tail tip 132 mm lower than drawn.
- Walk, 60 s: 13.94 m at 0.249 m/s, stride 0.460 m in 1.85 s, duty 0.758 to 0.778, three feet loaded 94.25% of the time and four 5.75%. The center of mass is outside the loaded support polygon in 47.8% of the samples, by up to 8.8 cm.
- Torque peaks in the steady walk (`S/out/torques_base.txt`): **hip roll 3,397 N m (81%)**, knee 3,184 (76%), hip pitch 1,086 (26%), shoulder pitch 838 (47%), shoulder roll 402 (22%), elbow 347 (19%). At the start (t 1.03 s) hip roll reaches 97%. The sideways balance asks slightly more of the hind motors than the knee does.
- Range used, steady (whole trial): elbow -33 to +20 deg (+25; limit +28.6), knee -2 to +17 deg (-12; limit -28.6).

### 1.8 Where the numbers come from, by the project's own words

| Number | In the code | What the project says | Checked by me |
|---|---|---|---|
| 5.79 m | `axial.py` tables, tip -3.730, beak 2.060 | README:3, :17 "Sophie's estimated length is 5.5-6 m" | |
| Legs 0.450/0.312, 0.868/0.498 | `limbs.py:35-36` | README:19-20 "Right forelimb / hindlimb long-bone measurements" | Maidment et al. 2015 Table 3 (all maxima): right humerus 450, right radius 312, right femur 868, right tibia 498 mm. Same table: ulna 412, fibula 467, metatarsals II-IV 78, 100, 79 mm |
| Shoulder 0.95, hip 1.49, feet straight below | `limbs.py:35-36` | README:21 "Reconstructed posture" | no source given |
| Wrist 0.216, ankle 0.228 above the ground | `limbs.py:35-36` | nothing | third metatarsal is 100 mm long |
| Hip x -0.62, shoulder x 0.80 | `axial.py:14`, `limbs.py:35-36` | nothing | |
| Skull 0.375 m | `axial.py:15`, SKULL :39-51 | README:18 "CT-measured skull length" (PMC4873811) | not checked in the paper |
| Trunk, neck and tail outlines | `axial.py:16-75` | README:25 "soft contours ... are reconstruction choices" | |
| 1,560 kg | sum of the proxies | README:25 Brassey et al. 2015, 95% interval 1,082-2,256 kg; 34 kg of it armor (:11) | |
| Split of the mass | `axial.py:440-442`, `:450-451`, `:468-474`, `:534-550`, `limbs.py:295` | README:11 "Soft-tissue volumes and segment inertias are estimates"; four fifths on the hindlimbs after Mallison 2014 | not checked in the paper |
| 19 plates, tallest 0.785 m | `axial.py:495-517` | README:22, :25 "armour dimensions come from the associated skeleton"; `axial.py:496` "Sizes and stations interpolate the fossil series" | Table 4: see 1.9 |
| Feet | `limbs.py:110-113`, `:245-281` | README:27 *Deltapodus* tracks, maker uncertain | |
| Walk: order, stride, period | `walk.py:12-17` | README:31 "engineering choices" | |
| Gains, springs, torque limits | `walk.py:33-34`, `axial.py:446-447`, `:468-480`, `limbs.py:314-333` | README:31 "approximate active and passive support" | |

### 1.9 The plates against the model's own source (Table 4, Maidment et al. 2015, mm)

Model = length along the back x height above the root line, from `axial.py:497-517`. The mesh continues 8% of the height below that line (`_plate`, profile v = -0.08), so plate 13 is 848 mm from buried root to tip.

| No. | Model | Paper | No. | Model | Paper |
|---|---|---|---|---|---|
| 1 | 100 x 95 | 45 x 103 | 11 | 490 x 575 | 447 x 445 |
| 2 | 130 x 115 | 48 x (damaged) | 12 | 520 x 639 | 460 x 535 |
| 3 | 170 x 155 | 54 x 112 | 13 | 530 x 785 | (none) x 785 |
| 4 | 210 x 216 | 57 x 126 | 14 | 490 x 559 | inferred plate, not found |
| 5 | 260 x 274 | 167 x 107 | 15 | 430 x 488 | 440 x 536 |
| 6 | 300 x 332 | 181 x 127 | 16 | 380 x 408 | (damaged) x 382 |
| 7 | 340 x 386 | 200 x 258 | 17 | 310 x 305 | damaged |
| 8 | 390 x 448 | 280 x 352 | 18 | 245 x 222 | 193 x 175 |
| 9 | 420 x 500 | 368 x 463 | 19 | 175 x 150 | damaged |
| 10 | 460 x 545 | 465 x 490 | | | |

Plates 1 to 4 are 2.2 to 3.7 times as long as measured, 5 and 6 are 2.6 times as high. A horn cover would add something, but the project does not claim one. So the sentence "The skull, long bones and armour dimensions come from the associated skeleton" (README:25) does not hold for the front plates. Spikes: cores 370 and 368 mm in the model; Table 5 gives 380 and 375 mm (front pair), 345 and 351 mm (rear pair).

## 2. How the model file is made

- **A generator, not hand-written XML.** `python -m examples.stegosaurus_stenops.build` from the repository root. `build_model()` (`build.py:12-89`) assembles an ElementTree: options and lights, `add_axial` (`axial.py:436-557`), `add_limbs` (`limbs.py:285-341`). `write_model(directory)` (`build.py:92-108`) writes `model.xml` and `limb_skins.xml` (the four leg skins, included by `model.xml`). The command writes into its own folder (`build.py:111-112`); to write elsewhere call `write_model(Path(...))`.
- **Reproduction:** both committed files byte for byte (Measured; the test at `test_stegosaurus_reference.py:10-13` does the same). Under 1 s.
- **Meshes, skins and textures are inline.** MuJoCo makes the textures at load time (`_materials`, `axial.py:102-149`: gradients with random marks). There is no asset folder and no picture file.
- **Skins** are MuJoCo skins made in the same run. The axial hide (`_skin`, `axial.py:224-262`) lofts one surface through TAIL, TRUNK, NECK and SKULL, joined at x -1.30, 1.17 and 1.685 (:228), from -3.73 to 1.996 (:229), with weights that blend over +-0.09, 0.11, 0.13, 0.18 and 0.14 m around the tail and neck joints (:248). The leg hides (`_limb_skin`, `limbs.py:129-198`) have 22 rings x 48 points that **follow the joint vectors** (`_outline` :49-107), so they adapt to new leg lengths by themselves.
- Beak and lower jaw, plates and spikes are rigid meshes on one body each.
- **The trunk does not follow the legs.** Its tables are absolute world coordinates and know nothing of `morphology()`. Lowering the hips moves the leg inside an unchanged trunk (picture `S/look/variants.png`, six bodies side by side). There is no knob for the height of the animal.
- History: added in 93fe00ad (2026-11-20); later only links changed (5a973436).

### 2.1 What each table decides

| What | Where | Follows by itself |
|---|---|---|
| Joint places, leg lengths, foot height | `limbs.py:31-36` `morphology` | leg bodies, leg skins, guards, leg inertials, the controller |
| Resting knee and elbow angle | result of hip height, lengths and foot height (`link_angles` :39-46) | |
| Leg skin radii | `limbs.py:54-55` and ring tables :58-104 | |
| Sole pads, nails | :110-113, :249, :252-254, :267-279 | sole of the skin (`_plantar_height`) |
| Leg masses, inertia radii | :295, :296, foot inertial :310 | |
| Joint limits, damping, motors | :314-333 | |
| Trunk outline | `axial.py:16-28` | hide, plate roots |
| Neck, skull, jaw outlines | :29-62 | hide, neck plates |
| Tail outline | :63-75 | hide, tail plates, spike roots, **tail proxies** (:481-489) |
| Trunk, neck and skull proxies | :440-442, :450-451 (placed by hand) | nothing |
| Neck joint, snout site, eyes, nostrils | :444, :452, :460-463 | |
| Tail joints, link masses, springs | :468-474 | |
| Plates | :497-517; shapes by x: `x > 0.85` :320, `x < -1.44` :336, apex sweep centered on x -0.84 :355; plate_apex site only for no. 13 :531 | roots sit on the outline (:526-529) |
| Armor mass 30 kg | :538-550 | |
| Spikes | :551-556 | |
| Tail tip site | :557, must equal the end of TAIL and the span at :229 | |
| Root height 1.20 | `limbs.py:13`, `build.py:83`, `axial.py:241`, `axial.py:438` (four copies) | |
| Shared constants of the walk | `walk.py:12-17`, inside `_trajectory` :53-67 | |
| Cameras | `render.py:52-57`, `:88`, `__main__.py:38-39`, `:49`, `build.py:16`, `:20` | |

## 3. Every file that depends on the model

### 3.1 MUST change, or a test fails

| File | What depends | How to bring it up to date |
|---|---|---|
| `E/limbs.py` | the correction itself: `morphology()` :35-36, flex limits :314 | edit |
| `E/axial.py` | only if trunk, neck, tail, plates or masses change | edit; keep the four 1.20 together |
| `E/walk.py` | settle :60, STRIDE :13, sway :57 | only if a check fails; see 7.3 to 7.5 |
| `E/model.xml`, `E/limb_skins.xml` | generated | `python -m examples.stegosaurus_stenops.build`. Without it `test_published_model_matches_builder` fails |
| `R/environments/shared/tests/test_stegosaurus_reference.py` | :36 pins the four segment lengths to 1 mm: **fails for every change of a leg length**. :22 length 5.5-6.0 m, :23-29 19 plates in order and alternating, 4 spikes, :43 forefoot wider than long and hindfoot longer than wide, :46 area ratio 0.25-0.50, :55-57 the 21 checks | edit by hand. Precedent: a new `test_stegosaurus_proportions.py` beside it with (value, low, high) per measure, as `test_nanaimoteuthis_proportions.py` does |
| `R/environments/shared/tests/test_locomotion_courses.py:40-69` | the walk over a mound at x 1.42, y 0.25: load above 100 N, one step per foot | passed for every body I tried, even one whose walk was broken (section 5.3). Move the mound only if a foot misses it |
| `W/static/models/stegosaurus_stenops-anatomical.glb` **and** `W/src/data/modelDimensions.generated.json:37-41` | shown by the 3D explorer (`W/src/components/SpecimenExplorer/index.tsx:4`, `:42`); must agree within 1 mm (`W/tests/specimen_models.test.mjs:30-49`) | both from `python -m tools.export_specimens stegosaurus_stenops-anatomical`; never one alone |
| `W/tests/specimen_models.test.mjs:60` | 5.79 m +-10% | only if the length leaves 5.21 to 6.37 m |

### 3.2 Would only be out of date (no test notices)

**Main repository**

| File | What depends | How |
|---|---|---|
| `E/validation.json` | the 60 s record behind the README | `python -m examples.stegosaurus_stenops.validate --walk-seconds 60 > examples/stegosaurus_stenops/validation.json` (17 s) |
| `E/README.md` | :3 length; :11 mass split; table :15-23 (length, head, bones, joint heights, plates, feet); :25 mass and what comes from the skeleton; table :37-45 and texts :35, :49, :51 (every number is in `validation.json` or in the four extra trials) | by hand from the new record and the trials of section 4. "Humerus / radius" and "Femur / tibia" must become joint distances with the bones beside them |
| `E/anatomy.jpg` | picture of the model | `python -m examples.stegosaurus_stenops.render --image examples/stegosaurus_stenops/anatomy.jpg` (3 s, `MUJOCO_GL=egl`) |
| `E/gait.png` (README:47) | forces, foot clearance and center of mass over two strides | **no script draws it, now or in the history.** A new one is needed: the `footfalls` part of `examples/triceratops_horridus/render_review.py` is the pattern |
| `E/render.py:51-57`, `:88`, `__main__.py:38-39` | camera places fit this body | look at the picture |
| `E/axial.py:1-15`, `:534-537` | comments with places and masses | by hand |
| `R/examples/shared/README.md:13-50` | example with this walk and mound, 3.5 cm | only if the mound moves |
| `R/examples/triceratops_horridus/README.md:64` | mentions the mound test | no number |
| `R/README.md:154-155`, `docs/ROADMAP.md:23`, `:527-550` | name the model; :535 "rearward center of mass" | wording only, if at all |
| `R/CHANGELOG.md` | new entry under "Changed" (:4308) and, as for the octopus, short ones under "Breaking changes" (:10) and "Migration" (:3545); :4342-4343 says the site still shows earlier pictures of five animals, this one among them | by hand; correct "all five" after new turntables |
| `R/docs/reviews/` | precedent: `NANAIMOTEUTHIS_PROPORTIONS_2026_12.md`, `TRICERATOPS_ADULT_PROPORTIONS_2026_12.md` with a figure folder each | new `STEGOSAURUS_PROPORTIONS_2026_12.md` and `stegosaurus_stenops_2026_12/` |
| `R/docs/README.md:169-183` | table of per-species model references; the Stegosaurus has no row | add one |
| `R/docs/BEHAVIOR_RECIPES_PLAN.md:1543-1550`, `:1637-1640` | decisions D-D85 to D-D88 | **D-D89 is free**, but the Keuppia correction runs at the same time and may want it |
| `R/environments/shared/tests/test_media_tools.py:14-25` | lists every module with `--site` | add the new `examples.stegosaurus_stenops.render_review` if it has the option |
| `R/tools/render_turntables.py:302` | cards are written only for the names in the sets at :298 and :302; this animal is in neither | add it to :302 to have its card made by the tool |

**Website** (second pull request)

| File | What depends | How |
|---|---|---|
| `src/pages/animals/stegosaurus.tsx` | :24-25 "5.79 m ... follows the proportions of Sophie"; :46 the walk; :48-50 0.25 m/s, 0.46 m, 80.5% | by hand |
| `docs/fossil-record/stegosaurus_stenops.md:10` | 19 plates, 5.79 m, 1,560 kg, "Sophie's limb measurements also give the 5.79 m model its short forelimbs and taller hips" | by hand; test `tests/built/specimen_references.test.mjs` needs the heading "Reconstructing the model" and linked references |
| `src/data/animals.ts:53-61`, `docs/intro.md:25` | name, picture path, no numbers | nothing |
| `static/img/animals/stegosaurus_stenops-anatomical.webp` | card, 1600 x 800 | `render_wide_card` (made by hand in November, near azimuth 77) |
| `static/videos/turntables/stegosaurus_stenops-anatomical{.mp4,-dark.mp4,.webp}` | rotating views | `python -m tools.render_turntables stegosaurus_stenops-anatomical --site DIR` (95 s) |
| `static/videos/stegosaurus_stenops_anatomical_reference_walk.mp4` and `static/img/posters/..._reference_walk.jpg` | film of the walk (960 x 600, 25 fps, 10 s) and its frame at 4.04 s (800 x 500) | `render --video`, then ffmpeg (section 4) |
| `static/img/animals/SOURCES.md:13` | links the model at commit 93fe00ad | by hand |
| `tests/specimen_models.test.mjs:80-94` | "rebuilt animals" within 1% | add length, height and width of the new body |
| `scripts/pull-labs-data.mjs:21-33` | copies review figures shown on pages; nothing of this animal today | add a line only if a page shows a new figure |

### 3.3 Not affected (checked by search and by running)

`configs/`, `media/`, `notebooks/`, `results/`, plant manifests, `docs/SPECIES_CATALOG.md`, the digest snapshot, `docs/KNOWN_ISSUES.md`, the Play exhibits, `labs-data.json` and `W/tests/built/linked_from_labs.test.mjs`: the animal does not occur in them.
Six shared test files use the name only as an **unknown species** (`test_config.py:164`, `test_train_entry_point.py:105-111`, `test_species_names.py:102`, `test_task_fingerprint_effective.py:92-93`, `test_phase_c_interface.py:1055-1058`, `test_species_registry.py:41`). They break only if somebody registers it.
No trained policy, benchmark or published result uses this model, so none is invalidated. What a user could have saved: joint angles (zero is the resting pose, so the same angle means another pose afterwards) and walks recorded with `WalkController`.

## 4. The commands, in order

Run them from the root of the correction's tree. `PY` = the Python of that tree (`venvs/stego/bin/python`, see the top; it also has `ruff` and `mypy`), `SITE` = its website tree, `export MUJOCO_GL=egl`. Times on this machine with a load of 5 to 12. **None of them needs a clean tree**; only `pull-labs-data.mjs` reads the committed HEAD of the labs checkout instead of the files, and a comparison picture with the old body needs the old commit (`git archive e9f6c797`).

| Step | Command | Time |
|---|---|---|
| 1 | edit `limbs.py`, `walk.py`, `axial.py` | |
| 2 | `PY S/scripts/reach.py '{...}'` (is every foot within reach along the whole path?) | 0.3 s |
| 3 | `PY -m examples.stegosaurus_stenops.build` | <1 s |
| 4 | `PY -m examples.stegosaurus_stenops.validate` (20 s walk, exit code 1 if a check fails) | 6 s |
| 5 | `... validate --walk-seconds 60 > examples/stegosaurus_stenops/validation.json` | 17 s |
| 6 | `... validate --roll-deg 2 --walk-seconds 24` and `--roll-deg -2` | 8 s each |
| 7 | friction 0.65 and 0.85: copy both XML files into a scratch folder, replace the first number of every `friction="1 ` in `model.xml`, then `... validate --model COPY/model.xml --walk-seconds 24` | 8 s each |
| 8 | `PY -m pytest environments/shared/tests/test_stegosaurus_reference.py environments/shared/tests/test_locomotion_courses.py environments/shared/tests/test_media_tools.py environments/shared/tests/test_documentation_links.py environments/shared/tests/test_landing_records.py` | 13 s |
| 9 | `ruff check` and `ruff format --check` on the seven paths of CONTRIBUTING.md:71-72 | 1.5 s |
| 10 | `mypy environments/ examples/ tools/ notebook_support/ .github/scripts/ conftest.py --ignore-missing-imports` | 61 s for the example and tools; the full list not timed |
| 11 | only to show that nothing else moved: `PY -m environments.shared.plant_contract --check` 21 s, `PY -m environments.shared.species_catalog --check` 1.3 s, `digest_snapshot --block-optional-backends --check` 138 s | |
| 12 | `PY -m examples.stegosaurus_stenops.render --image examples/stegosaurus_stenops/anatomy.jpg` | 3 s |
| 13 | gait figure and review figures: new script | |
| 14 | `PY -m examples.stegosaurus_stenops.render --video walk.mp4` (1080 x 674) | 117 s |
| 15 | `ffmpeg -i walk.mp4 -an -vf scale=960:600:flags=lanczos -c:v libx264 -preset slow -crf 27 -pix_fmt yuv420p -movflags +faststart SITE/static/videos/stegosaurus_stenops_anatomical_reference_walk.mp4` (settings found by comparison: 301,360 bytes against 297,807 of the published film) | 11 s |
| 16 | `ffmpeg -ss 4.04 -i FILM -frames:v 1 -vf scale=800:500:flags=lanczos SITE/static/img/posters/stegosaurus_stenops_anatomical_reference_walk.jpg` | 1 s |
| 17 | `PY -m tools.render_turntables stegosaurus_stenops-anatomical --site SITE` (with the name added at `render_turntables.py:302` it writes the card too, 9 s) | 95 s |
| 18 | `PATH=/opt/node24/bin:$PATH PYTHONPATH=$PWD:/tmp/claude-0/s/175075497205/scratchpad/maps/nanaimoteuthis/pytools PY -m tools.export_specimens stegosaurus_stenops-anatomical --site SITE --gltfpack /home/user/website/node_modules/.bin/gltfpack` | 2 s |
| 19 | in the website: `npx tsc --noEmit` 6 s, `npm test` 12 s, then behind `/tmp/claude-0/s/175075497205/scratchpad/scripts/heavy.sh`: `GA_MEASUREMENT_ID=G-A11YTEST npm run build` (108 s by the octopus map) and `CI=true CHROMIUM_PATH=/opt/pw-browsers/chromium-1243/chrome-linux64/chrome npm run test:a11y -- --grep-invert @scan` (port 4173, one at a time); the last two are copied from `labs/COMMON.md`, I did not run them | |
| 20 | after the last commit here, in the website: `node scripts/pull-labs-data.mjs --from TREE` (records the commit; copies nothing of this animal) | |

Dry runs into scratch (Measured, unchanged model): step 18 gives a GLB and dimensions **identical** to the published ones; step 12 matches `anatomy.jpg` up to fonts (mean difference 0.5 of 255); step 17 differs slightly from the site (1,054,272 against 1,041,664 bytes) because the tool has changed since.

## 5. Baseline, before any change

### 5.1 Tests (labs-venv, Python 3.12.3, one thread, `-p no:cacheprovider`)

| Run | Result | Time |
|---|---|---|
| `test_stegosaurus_reference.py` | 4 passed | 5.8-7.9 s (the walk 5.1-6.7) |
| `test_locomotion_courses.py` | 5 passed | 2.5 s (the mound 1.6) |
| `test_media_tools.py` | 7 passed, 1 skipped (trimesh missing) | 1.6 s |
| `test_documentation_links.py`, `test_landing_records.py` | 2 + 3 passed | 1.7 s |
| `test_config.py`, `test_train_entry_point.py`, `test_species_names.py`, `test_species_registry.py` | 276 passed | 31 s |
| `test_task_fingerprint_effective.py` | 18 passed | 1.2 s |
| `test_phase_c_interface.py -k restamp` | 4 passed | 9 s |
| `test_ci_tool_pins.py`, `test_import_boundaries.py` | 21 passed | 2.2 s |
| **Sum** | **340 passed, 1 skipped, 0 failed** | about 55 s |
| ruff check, ruff format --check (875 files) | clean | 0.7 s each |
| mypy on `examples/stegosaurus_stenops` and `tools` | clean | 61 s |
| `plant_contract --check`, `species_catalog --check`, `digest_snapshot --check` (1,024 lines) | current | 21, 1.3, 138 s |
| Website copy: `npm test` | 82 tests, 80 passed, 2 skipped (copy is not a Git checkout) | 12 s |
| Website copy: `npx tsc --noEmit` | clean | 6 s |

### 5.2 Validation

20 s walk: passed, 3.999 m, 5.8 s. 60 s: passed, 13.935 m, 16.7 s; all 72 numbers equal `validation.json` to 5.5e-13. Roll +2 and -2 deg, 24 s: passed, 4.976 and 4.980 m. Friction 0.65 and 0.85, 24 s: passed, 4.980 m each. The README's claims hold.

### 5.3 The same tests on changed copies (`S/scripts/realtests.sh`, `S/out/realtests*.txt`)

| Copy | Fails |
|---|---|
| `limbs.py` changed, build forgotten | `test_published_model_matches_builder` |
| thigh and shin x0.95 (hips kept, or same angles); x0.90 same angles; all legs x0.90 with stride 0.414; provisional set C (7.5) | `test_specimen_geometry_and_distinct_footprints` (:36) only |
| thigh and shin x0.90, hips kept | that one and `test_stegosaurus_can_stand_and_repeat_a_four_beat_walk` |
| any of them | `test_locomotion_courses.py` never fails |

### 5.4 Not checked

- The full test suite, Python 3.11 and 3.13, the CI jobs, `npm run build` and `npm run test:a11y`.
- The live viewer (`python -m examples.stegosaurus_stenops`): no display here. I read its code.
- A body with another trunk, neck or tail outline: my trials changed legs, places, masses and walk constants, never the tables of `axial.py`.
- The skull length, the mass estimate and Mallison's load share in their papers (only Tables 3, 4 and 5 of Maidment et al. 2015).
- Which program drew `gait.png` and the present card.
- Terrain, turning and pushes: the project has no test of these for this animal except the mound.

## 6. Traps

1. **An unreachable foot is silent.** `link_angles` clips (`limbs.py:43`), the leg goes straight and the foot hangs or drags. Neither the builder nor the walk reports it. Check the reach first (`S/scripts/reach.py`), over the whole foot path: the first steps (left fore at t 1.95 s, right hind at 2.42 s) stretch the legs more than the steady walk.
2. **Hip height and leg length are one decision.** `morphology` holds both, and the knee angle is what is left over. Shorter bones under the same hips mean a straighter leg.
3. **Joint limits are written relative to the resting bend** (`limbs.py:314`). With a straighter resting leg the fixed -0.50 rad allows the knee to bend the wrong way (set C: 15 deg from straight at rest, so 13 deg of overextension), and the check for joint limits cannot see it. With a more bent resting leg the same numbers cut the range short. Tie them to the rest bend (7.2).
4. **`validate --model OTHER.xml` still walks with this checkout's `morphology()`** (`walk.py:25`, `:31`, `:84`). To compare old and new, run each from its own checkout. `walk.py:10` imports the function by name, so a script that patches it must patch both modules.
5. **`validation.json` is read by no test.** It and the README can stay wrong with every test green. Compare after the last change of the model.
6. **`gait.png` has no script.** Do not leave the old picture in the README.
7. The number 1.20 stands in four places, and the ends of the hide (-3.73, 1.996) and the tail tip site in three.
8. Trunk tables are absolute, so after moving a hip or shoulder look at the picture. The hips lie well inside the trunk's section (0.41, where 1 is the surface), the shoulders nearer to the surface (0.60; 0.72 if lowered to 0.86 m). The top of the foreleg hide already stands out of the trunk (up to 1.21) and more so when lowered (1.35).
9. **Trunk, neck and skull proxies do not follow the outlines; tail proxies do.** Changing TAIL changes the inertia of the tail, changing TRUNK changes only the picture.
10. `trunk_armour_inertia` is centered at world z 2.08: above the back (2.01) and 0.14 m above the root line of plate 13 (1.944). Its comment says "centered below the tall pelvic plate bases".
11. Plate shapes switch at fixed x (0.85 and -1.44). Moving a plate or the whole trunk along x can change its outline. Eyes, nostrils and the hide's texture bands are fixed to x as well (`:198-200`, `:460-463`).
12. Plates are rigid on one body. Plate 14 (x -1.161) belongs to the torso but reaches 0.21 m behind the first tail joint (-1.195). The walk turns that joint by 2 deg only; a larger tail swing would move the back under the plate.
13. Springs have no preload. A longer or heavier tail or neck sags in proportion: sag = torque / k, now 1,217 N m / 36,000 = 1.9 deg at the tail base. Scale k with mass x length.
14. **Joint gains and motor limits are absolute numbers** (`walk.py:33-34`, `limbs.py:333`), while the gains on the body scale with the mass. With the present legs the motors saturate in 5.9% of the samples at 1,794 kg, and at 1,900 kg the animal falls (inferred: the hip roll, which has the highest demand now).
15. Results are not monotonic. Knee 150 deg fails, 155 and 160 pass, 165 fails, 170 passes. Do not interpolate between trials; run the exact values, and run them for 60 s.
16. A pass of the 21 checks says little about style: with a track of 0.6 of the present one all pass while the body rolls 7 deg.
17. The mound test passes even with a broken walk. It is no evidence that a new body walks well.
18. `labs-venv` has an editable install that points at **R**. In another tree use `python -m ...` from its root, or `venvs/stego`; a script started by its path would import `environments` from R.
19. `export_specimens` without names also wants two archived commits, and it needs trimesh, which labs-venv does not have.
20. GLB and dimensions must be committed together.
21. The Stegosaurus and the Keuppia corrections run in parallel and meet in CHANGELOG.md, docs/README.md, BEHAVIOR_RECIPES_PLAN.md (decision number), `test_media_tools.py`, `tools/render_turntables.py` and, on the site, `modelDimensions.generated.json`, `SOURCES.md` and `specimen_models.test.mjs`.
22. Registering the species later (ROADMAP) breaks the six tests of section 3.3 and would then need a plant revision, manifest, calibrations and a digest.
23. Texts: `test_landing_records.py` refuses "merged as #832" and similar in living docs; the maintainer is never named; "published" only for what a paper gives.

There are **no contract refusals, revision numbers, hashes or fingerprints** for this model.

## 7. The walk, experiments and advice

### 7.1 How the controller depends on the body (`walk.py`)

- Feet: planted straight below hips and shoulders (`homes` :25). They follow `morphology`, so new x and y need no change here.
- Leg angles: inverse kinematics from `morphology` for every step (:31, :84-90). Nothing to retune, as long as the feet are within reach.
- Mass: read from the model (:32). Root gains 8/22/65 and 5/8/13 per kg (:135), attitude -110/-12 times the inertia (:138). They scale.
- **Absolute numbers that do not scale:** STRIDE 0.46 m, PERIOD 1.85 s, DUTY 0.76 (:12-14), swing height 0.073 m (:53), sway 0.10 m (:57), settle 0.015 m (:60), advance 0.06 m (:62 and :67), joint gains (:33-34), motor limits (`limbs.py:333`).
- What limits it, in this order: (a) the stretch of the forelegs: 99.8% of their length in the first steps and 99.5% later, 1.3 and 4.0 mm to spare, 0.43 of the 0.50 rad to the elbow stop; the hind legs use 95.8% and 93.1% (58 and 95 mm to spare). (b) hip-roll torque, 81% steady and 97% at the start. (c) the share of weight on the hindfeet: of the trials that only moved mass, hips or shoulders along the body, all from 0.585 to 0.854 passed and one at 0.878 (mass moved back); 0.858 (hips moved forward) and 0.902 failed. (d) sway against track width.

### 7.2 Room in the 21 checks (`validate.py:316-361`, 60 s record)

| Check | Value | Limit | | Check | Value | Limit |
|---|---|---|---|---|---|---|
| four feet loaded | 4 | 4 | | speed | 0.249 m/s | >0.08 |
| weight carried, error | 0.005% | <2% | | yaw; side range | 0.45 deg; 0.223 m | <12; <0.35 |
| hind load | 0.805 | 0.55-0.95 | | track width | 0.502 / 0.568 m | >0 |
| center of mass inside | 0.363 m | >0.025 | | feet loaded, least | 3 | >=2 |
| foot drift | 0.56 mm | <25 | | order; steps per foot | right; 30 | right; >=3 |
| tilt | 0.66 deg | <15 | | time between steps | 0.42 s | >0.05 |
| load beside the feet | 0 | <0.001 | | stride | 0.460 m | >0.12 |
| body clearance | 0.182 m | >0.01 | | swing clearance | 0.072 m | >0.01 |
| visible soles | +0.4 mm | >-5 | | duty | 0.758-0.778 | 0.5-0.95 |
| beyond joint limits | 0 deg | <1 | | slip | 0.015 m/s | <0.08 |
| saturated samples | 0 | <1% | | | | |

The formal room is large everywhere. The checks that fail first in practice: `joints_stay_within_soft_limit_tolerance`, then `walk_repeats_lateral_sequence`, `walk_distinct_four_beats`, `walk_every_swing_clears_floor`, `walk_majority_stance_with_swing` together (a foot touches early), then `walk_motors_avoid_sustained_saturation`.

Code for limits tied to the rest bend, so that they keep their meaning when the resting pose changes (in place of `limbs.py:314`; tried on a copy, it gives today's four numbers to 0.0003 rad):

```python
rest = abs(angles[0] - angles[1])  # how far the knee or elbow is from straight at rest; angles from :290
limit = (rest - 2.053, rest - 0.053) if fore else (0.318 - rest, 2.418 - rest)
```

In words: today the elbow moves from 3 to 118 deg away from straight and the knee from 18 to 139 deg. For straighter hind legs 0.318 must become smaller (set C in 7.5 rests at 0.267).

### 7.3 The requested trial: thigh and shin scaled

14 s stand-and-walk validation, `S/out/v_legs.txt`. "motor" = peak share of the limit, steady / whole trial.

| Thigh and shin | Hip | Knee | Result | motor |
|---|---|---|---|---|
| as now | 1.490 | 133 | pass | 0.81 / 0.97 |
| **x0.95, hip kept** | 1.490 | 152 | **all 21 pass** | 0.78 / 0.97 |
| **x0.90, hip kept** | 1.490 | straight; the foot is out of reach by 33 mm at rest, 42 mm in the steady walk, 79 mm in the first steps | **9 fail**: visible_pads_clear_floor_within_5mm, joints_stay_within_soft_limit_tolerance, walk_motors_avoid_sustained_saturation (15.8% of samples), walk_no_flight_or_single_support, walk_repeats_lateral_sequence, walk_distinct_four_beats, walk_every_swing_clears_floor, walk_majority_stance_with_swing, walk_loaded_slip_bounded | 1.00 / 1.00 |
| x0.95, same angles | 1.427 | 133 | pass | 0.74 / 0.93 |
| x0.90, same angles | 1.364 | 133 | pass | 0.68 / 0.89 |
| x1.05 / x1.10, same angles | 1.553 / 1.616 | 133 | pass | 0.88 / 1.00, 0.97 / 1.00 |

### 7.4 More trials

- **Forelegs** (upper arm and forearm): x0.95 with the shoulder kept fails 9 checks, x0.90 fails 6 (out of reach by 10 and 48 mm at rest). x0.95 and x0.90 at the same angles fail one: the left elbow runs 2.6 and 3.7 deg past its stop at t 1.9 s. Each of these alone cures it: STRIDE in proportion, elbow 140 deg (tried at x0.90), settle 0.03 (tried at x0.95). x1.05 and x1.10 pass.
- **All legs at the same angles:** x0.95 with stride 0.437 and x0.90 with stride 0.414 pass (0.90 also over 60 s and from +-2 deg).
- **Single segments:** thigh x0.95, 0.90, 0.85 and shin x1.10 pass; upper arm x0.90 and 0.85 fail the elbow stop at 148 deg, and pass at 135 deg (also x0.80 at 135 and 125 deg).
- **Straighter hind leg** (same bones, higher hip): 125, 140, 145, 155, 160, 170 deg pass; 150 deg fails (1.6 deg past the knee stop); 165 deg fails sequence and duty. A deeper settle (0.03) cures the 150 deg cases.
- **Elbow** 120 to 160 deg pass; from 152 deg on the elbow touches its stop.
- **Foot heights** 0.20 and 0.19 m with hips and shoulders kept: pass, with 0.95 motor peak (the elbow is nearly straight).
- **Shoulder** x 0.60, 0.70, 0.90 pass (hind load 0.779, 0.793, 0.816). **Hip** x -0.72 and -0.57 pass (0.759, 0.830), -0.52 fails 3 checks (0.858), -0.42 fails 8 (0.919). -0.52 with the trunk mass 0.12 m further forward passes (0.795).
- **Trunk mass moved** -0.10, -0.15 m passes (hind load 0.854, 0.878), -0.20 fails 6 (0.902); +0.10 to +0.45 m passes (0.756 to 0.585).
- **Mass:** 1,082, 1,640 and 1,716 kg pass; 1,794 kg saturates; 1,900 and 2,256 kg fall. 1,900 kg passes with motor limits x1.22; 2,256 kg needs limits and joint gains x1.45. Tail x0.8 and x1.3, neck x1.5, legs x0.8 and x1.25, trunk x1.1 pass.
- **Track** (both girdles): x0.9 and x1.2 pass, x0.8 fails 4 and passes with sway 0.08, x0.6 passes while rolling 7 deg.
- **Timing:** stride 0.40 passes, 0.50 and 0.55 hit the elbow stop; period 1.6 s fails 3, 2.2 s fails 2.

Tables: `S/out/v_*.txt`, all numbers in the `.jsonl` beside them.

### 7.5 Three complete sets of corrected legs

| | A (a guess) | B (a guess) | **C (provisional evidence)** |
|---|---|---|---|
| thigh / shin / ankle height | 0.80 / 0.47 / 0.21 | 0.80 / 0.48 / 0.21 | 0.766 / 0.520 / 0.205 |
| hip height, knee | 1.440, 150 deg | 1.480, 165 deg | 1.480, 165 deg |
| upper arm / forearm / wrist height | 0.40 / 0.30 / 0.20 | 0.38 / 0.29 / 0.20 | 0.355 / 0.383 / 0.175 |
| shoulder height, elbow | 0.859, 140 deg | 0.848, 150 deg | 0.842, 129 deg |
| shoulder x | 0.80 | 0.80 | 0.72 |
| with today's `walk.py` | 1 fails: 2.4 deg past the knee stop | not run | **all 21 pass** (tilt 2.3 deg) |
| changed constants of the runs below | settle 0.03 | settle 0.05, stride 0.40, sway 0.08, track x0.8 | **settle 0.05** |
| 60 s; roll +2, -2 deg | pass; pass, pass | pass; pass, pass | pass; pass, pass |
| friction 0.65, 0.85 | not run | not run | pass, pass |
| motor peak steady / whole | 0.69 / 0.94 | 0.60 / 0.72 | 0.67 / 0.96 |
| hind load | 0.808 | 0.810 | 0.801 |

**C is not a result of mine and not final.** Its places are the ones that lay in `/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/work_skel/posed_joints.json` at 20:46 UTC (measured by the researchers on the scanned skeleton): hip (0, 1.480), knee (0.051, 0.716), ankle (-0.045, 0.205), shoulder (1.340, 0.842), elbow (1.133, 0.554), wrist (1.190, 0.175), x from the hip and z in meters. I used the lengths, kept the hips at x -0.62, put the feet straight below, and left the trunk alone. Take the final values from their brief. They say how large the correction may be: thigh x0.88, shin x1.04, upper arm x0.79, forearm x1.23 of today's joint spacing, shoulders 11 cm lower and 8 cm closer to the hips, legs straighter behind and more bent in front.
Further trials with C and settle 0.05: stride 0.40 and 0.55 pass (the bent elbow no longer limits the step); 1,200, 1,716 and 1,900 kg pass, 2,100 kg fails; hip track 0.259 with sway 0.08 passes with motors at 0.57 / 0.74. With a knee stop 1.5 deg short of straight it needs settle 0.07 or advance 0.04; with a stop 3 deg short, settle 0.07 passes. The project's mound test passes (3,420 N on the mound, tilt 1.5 deg, against 6,701 N and 3.8 deg now).
C's hind legs with today's forelegs fail 4 checks, so change all four legs together.

### 7.6 Which part is cheap, which is not

| Part | Code | Fallout |
|---|---|---|
| Plates, spikes | `axial.py:497-517`, `:551` | **Least.** Rebuild, pictures, GLB. Massless. Test wants 19 in order with alternating sides, 4 spikes. Height of the website model changes with plate 13 |
| Skull, jaw, beak, eyes | :39-62, :448-463 | Rebuild, pictures. Skull proxy and snout site by hand |
| Trunk and tail outline | :16-28, :63-75 | Trunk: pictures only, unless the proxies move too. Tail: its proxies and inertia follow. The belly is 0.58 m up; the clearance check (0.182 m, limit 0.01) is set by the shins |
| Length | tables, :229, :557 | test 5.5-6.0 m, texts, website (10%) |
| Masses and their places | :440-442, :450-451, :468-474, :543-545, `limbs.py:295` | No tuning needed within 1,082-1,716 kg and a hind load of 0.585-0.854 (measured). Numbers in README and record change |
| Leg skin thickness, foot shape | `limbs.py:49-107`, :110-113, :245-281 | Rebuild; the foot test (:43, :46); re-measure the walk |
| Tail and neck joints, springs | `axial.py:444-447`, `:468-480` | Passive, no controller. Watch the sag and the plates on both sides of a joint |
| **Leg lengths, hip and shoulder places** | `limbs.py:35-36`, `:314`, `walk.py:60` (and :13, :57) | The core of the correction. One to three constants of the walk, test :36, all numbers and pictures |
| More mass than 1,716 kg | `limbs.py:333`, `walk.py:33-34` | motors and gains |
| Hips closer to the center of mass, narrow track, longer steps, another rhythm | `walk.py:12-17`, `:53-67` | New tuning, not monotonic |

### 7.7 What I would do first

1. Wait for the final joint centers, joint heights and body outline, then put the leg numbers into `morphology()` and the limits into the form of 7.2. Run `reach.py`, build, validate: about 7 s per try, and it tells at once whether the walk needs more than `settle`.
2. Then the trunk as one step: outline, proxies, masses, neck joint, tail joints and springs from the same skeleton. Make 1.20 one constant first (import `ROOT_HEIGHT` from `limbs.py` in `axial.py` and `build.py`; tried on a copy, both files stay byte for byte the same). Let volumes and masses agree (0.65 kg per liter now) and keep the hind load near 0.80, which is what the project says it follows.
3. Replace the plate table with Table 4 of the paper.
4. Write the proportions test with ranges, and add two checks that are missing today: no foot of the walk's path out of reach, and `validation.json` equal to the model (length, mass, segment lengths).
5. Write a `render_review.py` after the Triceratops pattern (anatomy, views, footfalls in place of `gait.png`, film with ffmpeg settings and poster), so that every picture has a script.
6. Only then texts, record, website.

### 7.8 The precedent (pull request 832, merge e9f6c797, 185 files)

- **Nanaimoteuthis** (example without plant revision): 3428f064 body, 594ca9be skins, a0a510d5 documents (CHANGELOG, decision D-D88, KNOWN_ISSUES, marine plan, docs/README, two investigation notes, the review, example READMEs), d52f7074 pictures and website. New test `environments/shared/tests/test_nanaimoteuthis_proportions.py` (520 lines: value, low, high per measure; places, mirror symmetry, mass, skins bound to the present skeleton and closed). Review sections: what is known and what is not, what was wrong, evidence, what changed, pose, results old and new with one script, limits, what this breaks, what has not been trained, reproduction, sources.
- **Triceratops:** decision D-D87, `docs/reviews/TRICERATOPS_ADULT_PROPORTIONS_2026_12.md`, `environments/triceratops_horridus/tests/test_adult_proportions.py`, `examples/triceratops_horridus/render_review.py` (parts anatomy, plates, views, footfalls, courses, film; the old body from a `BASE` commit by git archive). There the joint distance came to 0.81 (thigh), 1.03 (shin), 0.75 (upper arm) and 0.88 (forearm) of the bone.
- **Website** pull request 6 (merge 4678d4e, 61 files): pages, fossil records, SOURCES.md, dimensions, GLBs, cards, turntables, films, posters, labs-data.json, `specimen_models.test.mjs`, `data_scripts.test.mjs`.
- Rules for texts and work: `/tmp/claude-0/s/175075497205/scratchpad/labs/COMMON.md`. The maps of the first three animals: `/tmp/claude-0/s/175075497205/scratchpad/maps/{nanaimoteuthis,triceratops,velociraptor}/MAP.md`.

## 8. Tools in this folder

`source S/scripts/env.sh` sets paths, threads and the function `v`.

| Script | Use |
|---|---|
| `scripts/measure.py`, `volumes.py`, `torques.py` | everything in section 1; run from the root of the tree to measure, with `PYTHONPATH` set to it |
| `scripts/reach.py '{"name": {"hind": {...}, "fore": {...}, "settle": .05}}'` | stretch of each leg over the whole path, 0.3 s |
| `v S/out/X.jsonl 20 '{"name": {...}}'` (`variants.py`) | builds a changed body in memory from `copy/base` and runs the 21 checks, 7 to 9 s; keys in its first lines (lengths, places, bends, masses, walk constants, limits, gains, friction, roll) |
| `scripts/realtests.sh NAME "file=>old=>new;;..."` | the project's own tests on a changed copy |
| `scripts/look.py`, `mound.py`, `jsondiff.py` | side views of variants, the mound with each body, comparison of two records |
