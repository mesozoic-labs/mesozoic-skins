# Keuppia levante: what a correction of its proportions touches

Checked on 24 December 2026 by reading, running and measuring; nothing in the two repositories was changed. Every
experiment ran in scratch clones.

| Short | Meaning |
| --- | --- |
| `$R` | `/home/user/mesozoic-labs/proportions`, main project at `e9f6c797` (a linked git worktree with the full history) |
| `$W` | `/home/user/website`, at `e70d98c` |
| `$S` | `/tmp/claude-0/s/175075497205/scratchpad/maps/keuppia`, my scratch folder (scripts in section 9) |
| `$P` | `/tmp/claude-0/s/175075497205/scratchpad/labs-venv/bin/python` (Python 3.12, MuJoCo 3.10.0) |
| `K/` | `$R/examples/keuppia_levante/` |
| `T/` | `$R/environments/shared/tests/` |
| "the precedent" | *Nanaimoteuthis* in pull request 832: commits `3428f064` (body), `594ca9be` (skins), `a0a510d5` (docs), `d52f7074` (pictures) |

Lengths are in mm unless a unit is given. "Crown frame" is the frame of the body `arm_crown` (called `mantle` in the
swimmer): origin at world (0, 0, 10), **+X toward the straight arm 0, −X toward the mantle's rear, +Y left, +Z up**.
The file `model.xml` writes meters.

## 0. Short answer

1. **One generator makes the whole model.** `K/build.py` (physics) and `K/surface.py` (skin) write `K/model.xml` in 1.8 s,
   byte for byte equal to the committed file. A test demands that equality (`T/test_keuppia_reference.py:13`).
2. **One file, two animals.** The dry tabletop trial reads `model.xml` as it is. The swimmer is made from it when it is
   loaded (`K/swim.py:20-77`). The same geometry change acts differently on each: the mantle is massless in the dry model
   (its size has no effect on that trial) and is 79% of the swimmer's mass.
3. **Drawn parts and physics are separate.** Skins are not part of the plant fingerprint. Adding fins as a skin changed
   no number, no fingerprint and no test in my trial, and a policy trained on the present body still loaded.
4. **Never add a drawn part as a `<geom>`.** `swim.py:49-50` turns every geom under the crown into a fluid ellipsoid,
   even a massless one of the class `visual`. Two small fins added that way raised the drag by 4.5 to 7% and changed the plant.
5. **There is no plant revision to raise**, no golden fixture, no digest snapshot, no catalog entry and no Play exhibit for
   this animal. Its record is `K/validation.json` plus the fingerprint, and the fingerprint refuses every earlier checkpoint
   as soon as physics changes (checked with a real checkpoint, exit 1 after 2 s).
6. **No trained policy is published for it.** The only learned results are the short pilots in
   `docs/investigations/swimmer_hydrodynamics_2026_12/`. Nothing has to be retrained to keep a claim true.
7. **Few tests pin the body, and two traps are silent.** The three jet lines (`swim.py:62-66`) and the trim 0.078
   (`validate_jet.py:78`) are typed by hand for the present center of mass. After a change of the mantle no test says that
   they are wrong, but a constant trim thrust then tilted the animal by 2 to 25° within 10 s in my trials (limit 15°; now 0.02°).
   `$S/setjets.py` computes the lines.
8. **The same outline is typed twice**: mantle in `build.py:162-166` and `surface.py:20-34`, arm taper 0.90 in
   `build.py:25` and `surface.py:229, 250`. Nothing checks that they agree.
9. **The model has no separate head.** The 112 mm "mantle", the head and the crown share the same 112 to 125 mm. The eyes
   sit inside the mantle ellipsoid, and only 2 mm lie between the mantle's front and the arm bases (section 1.7).
10. **A rehearsal with the researchers' first numbers** (section 7d) took the swimmer from 239 g to 184–192 g and broke at most six test lines,
    all named in 3.1. Finer suckers, fins and a web, added as skins, left physics and the dry trial identical.

## 1. The model as it is now

Measured with `$S/measure.py`, `measure_skin.py`, `measure_volume.py` and `plant.py`. The home pose is `qpos0`; the dry
model has no keyframe, the swimmer gets a key `home` with the same pose (`swim.py:56`).

### 1.1 Counts, mass and center of mass

| | Dry model, `model.xml` | Swimmer, `load_swimmer()` |
| --- | --- | --- |
| bodies / joints / `nq` / `nv` | 90 / 160 / 160 / 160 | 90 / 161 (one free) / 167 / 166 |
| actuators | 3 tendon motors, 0–1.8 N, gear −1 | the same 3 at 0–0.16 N, plus 3 jet motors at ±0.015 N |
| geoms | 84 (background, plinth, deck, mantle, 80 capsules) | 81, all `fluidshape="ellipsoid"`, none collides |
| skins / sites / sensors / keys | 21 / 36 / 0 / 0 | 21 / 40 / 2 / 1 |
| step, integrator | 2 ms, implicitfast, elliptic cone, `impratio` 1 | 4 ms in the file, 2 ms in training, Euler |
| medium | none | density 1025, viscosity 0.00105 (`examples/shared/still_seawater.xml`) |
| total mass | **49.2186 g** (arms only; the mantle has mass 0) | **238.5624 g** = mantle 189.3438 + 8 arms × 6.1523 |
| center of mass, crown frame | (−1.405, 8.950, 0.000) | **(−46.324, 1.846, 15.080)** |
| weight | 0.4828 N | 2.3403 N in air, **1.170 mN** in water (`gravcomp` 0.9995 on every body) |
| contacts at rest | 6: passive arms overlap by up to 1.87 mm (review K4) | none |

Swimmer only: hover ceiling `JET_N/(m g)` = **0.6409%** of the weight; trim command `0.0005 m g / JET_N` = **0.07801**;
observation 340 numbers (`nq−7 + nv−6 + 20`); mantle inertia (6.124e-5, 1.4242e-4, 1.5633e-4) kg·m²; added mass of the
mantle 39.7 / 106.7 / 165.5 g along x / y / z; virtual inertias of the arm links from 1.41e-11 down to 4.6e-13 m⁵.
**Plant fingerprint `ca245abec09e1898392b76c8d971bac5211e14e016df3f49b859bea942fe2434`.**

Drag of the resting pose when towed at 5 cm/s: 15.10 mN along x (line through y 7.01, z 6.51), 16.20 mN along y
(x −21.33, z 7.51), 17.71 mN along z (x −22.32, y 6.34). The drag along x uses up the whole jet budget of 15 mN at
0.0498 m/s, so the fastest command, 0.04 m/s, is 80% of that speed.

### 1.2 Mantle, head and crown

| Part | Physics | Drawn |
| --- | --- | --- |
| Mantle | one ellipsoid, center (−58, 0, 19), semi-axes 56 × 31.5 × 25: x −114…−2, **112 long, 63 wide, 50 deep**, 184.7 cm³ | one closed skin for mantle, head and crown, x −114…+11: **125 long**, widest **63.0** at x −67, deepest **48.05** at x −64, 183.8 cm³ |
| Mantle rear | site `mantle_rear` (−114, 0, 19) | tip at (−114, 0, 15) |
| Head | none | not set apart: the outline narrows to 42.8 wide and 33.2 deep at x −24, then 43.3 at the eyes |
| Eyes | none | orbital folds centered at (−16.5, ±18.6, 18.1), 19.4 × 9.0 × 12.8; iris 10.0 × 4.65; pupil 8.2 × 1.4, horizontal |
| Funnel | none (the jet is three force sites) | right side of the body, x −38…−12.8, y −25.5…−4.2, z −2.4…8.5 |
| Fins, web, beak | none | none |

Drawn width × height by x: −104 42.1 × 34.3; −94 54.7 × 41.9; −84 60.2 × 45.4; −74 62.7 × 47.5; −64 62.8 × 48.1;
−54 59.5 × 47.1; −44 53.8 × 43.2; −34 46.8 × 37.6; −24 42.8 × 33.2; −14 43.3 × 29.9; −4 37.7 × 22.4; +6 21.2 × 12.6.
25.9 cm³ of the drawn body lie outside all physics shapes, 29.1 cm³ of the ellipsoid outside the drawn body.

### 1.3 Arms

Eight equal arms, each ten links of **20.2 mm from joint center to joint center**, 202.0 mm from first joint to tip.
Every link has two hinges at the same point (yaw about z, pitch about y), range ±0.8 rad = ±45.8°, armature 6e-8.

| Link | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| radius (capsule) | 4.775 | 4.325 | 3.875 | 3.425 | 2.975 | 2.525 | 2.075 | 1.625 | 1.175 | 0.725 |
| mass, g | 1.5193 | 1.2464 | 1.0005 | 0.7817 | 0.5898 | 0.4248 | 0.2869 | 0.1760 | 0.0920 | 0.0350 |
| stiffness, mN·m/rad | 9.160 | 6.922 | 5.105 | 3.664 | 2.556 | 1.738 | 1.165 | 0.793 | 0.580 | 0.480 |
| damping, mN·m·s/rad | 0.402 | 0.366 | 0.330 | 0.294 | 0.258 | 0.222 | 0.186 | 0.150 | 0.114 | 0.078 |

World x, y of every joint center (z is 10.0 for all of them, so all arms lie flat in one plane):

| Arm (root angle) | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | tip |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 (0°) | 0.0, 0.0 | 20.2, 0.0 | 40.4, 0.0 | 60.6, 0.0 | 80.8, 0.0 | 101.0, 0.0 | 121.2, 0.0 | 141.4, 0.0 | 161.6, 0.0 | 181.8, 0.0 | 202.0, 0.0 |
| 1 (58°) | −6.6, 15.3 | 4.1, 32.4 | 13.7, 50.2 | 22.5, 68.4 | 31.2, 86.6 | 40.7, 104.4 | 53.3, 120.2 | 70.1, 131.4 | 90.0, 135.2 | 109.3, 129.4 | 122.5, 114.0 |
| 2 (86°) | −13.0, 18.0 | −11.6, 38.1 | −10.8, 58.3 | −9.6, 78.5 | −7.3, 98.5 | −3.8, 118.4 | −1.8, 138.5 | −4.8, 158.5 | −15.5, 175.6 | −33.7, 184.4 | −53.3, 179.7 |
| 3 (116°) | −20.1, 16.2 | −29.0, 34.3 | −37.2, 52.8 | −44.3, 71.7 | −50.2, 91.0 | −55.5, 110.5 | −58.7, 130.5 | −57.8, 150.6 | −50.8, 169.6 | −36.3, 183.6 | −16.3, 186.6 |
| 4 (150°) | −26.1, 9.0 | −43.6, 19.1 | −60.4, 30.3 | −76.6, 42.4 | −92.7, 54.6 | −109.2, 66.3 | −127.5, 74.8 | −147.6, 77.2 | −166.9, 71.5 | −181.4, 57.4 | −185.8, 37.7 |
| 5 (−105°) | −17.6, −17.4 | −22.9, −36.9 | −28.8, −56.2 | −34.6, −75.6 | −39.4, −95.2 | −43.0, −115.1 | −48.0, −134.6 | −57.4, −152.5 | −73.1, −165.2 | −93.2, −167.6 | −110.2, −156.7 |
| 6 (−65°) | −8.1, −16.3 | 0.5, −34.6 | 9.5, −52.7 | 19.5, −70.2 | 30.7, −87.1 | 42.4, −103.5 | 56.1, −118.4 | 72.5, −130.2 | 91.7, −136.4 | 111.7, −133.7 | 126.6, −120.1 |
| 7 (−31°) | −2.0, −9.3 | 15.3, −19.7 | 33.3, −28.9 | 51.7, −37.2 | 70.3, −45.1 | 88.7, −53.4 | 105.3, −64.9 | 117.5, −81.0 | 122.2, −100.6 | 117.0, −120.1 | 101.9, −133.6 |

From root to tip in a straight line the curled arms measure 162 to 170 mm. Arm 0 points straight ahead **on the
midline**, four arms lie on the left (1–4) and three on the right (5–7): the arms are no mirrored pairs, which is why the
center of mass lies 1.85 mm left of the midline. `build.py:15` calls the fan a display pose. The three tendons of arm 0 run
through nine guides each, end on link 7 (160.6 mm from the base) and measure 162.6 mm.

Drawn arms: center line 211 to 212 mm (9 mm are buried in the crown). Diameter at 0 / 20 / 50 / 100 / 150 / 200 mm from
the base: **13.07 / 8.95 / 7.64 / 5.45 / 3.26 / 1.07**, against 10.0 / 9.11 / 7.77 / 5.54 / 3.32 / 1.09 in the taper law.
Each drawn arm holds 7.02 cm³; the mass of a simulated arm equals 5.86 cm³ at 1050 kg/m³.

Suckers (drawn only): 102 per arm in 51 aligned pairs, 816 in all. The first pair sits 6 mm from the base. Outer diameter
4.87 falling to 0.56, spacing along the arm 7.90 falling to 1.49 (1.62 to 2.5 diameters), the two rows 5.54 apart at the base.

### 1.4 Whole animal

Visible surface: **387.9 long (x −185.9…202.0) × 355.7 wide (y −168.9…186.9) × 49.7 high (z 2.3…52.0)**, the same
numbers as `modelDimensions.generated.json`. The length is that of the pose: arm 4 reaches back past the mantle. Mantle rear
to tip of arm 0 is **316.0** along x (316.6 in space), the "31.6 cm" of all texts. 21 skins, 80,808 vertices, 144,872 faces.
The whole drawn animal holds 226.0 cm³ = 231.6 g of seawater, 0.971 of the simulated mass, so drawing and physics agree today.

### 1.5 Jet sites (swimmer, crown frame)

| Site | Position | How it stands to the body now |
| --- | --- | --- |
| `jet_forward` | (−18, 4.7, 12.5) | 55% of the way in y and 30% in z from the center of mass to the drag line at 0.04 m/s |
| `jet_lateral` | (−5, 0, 7.47) | height of the sideways drag line; 41.3 mm ahead of the center of mass |
| `jet_vertical` | (−46.324, 1.846, 0) | x and y of the center of mass |

The rule is written in `OPEN_WATER.md:54-58`. `$S/setjets.py $R` applies it to the present body and returns exactly these numbers.

### 1.6 Where the numbers come from

| Number | Source according to `K/README.md:56-87`, comments and docs |
| --- | --- |
| mantle 112 × 63, arms about 202, 10 mm thick at the base, suckers about 5 mm at the base in two aligned rows | Fuchs, Bracchi and Weis 2009, doi 10.1111/j.1475-4983.2008.00828.x (figure 3B for the rows) |
| mantle depth 50, poses, stiffness, damping, deck friction, colors, sucker spacing, resting curls | "modeling choices" and "artistic choices" (README L62-63, L83-84) |
| eye folds, horizontal pupils, funnel | living octopuses (README L82; pupil study PMC7530272) |
| taper of the arms to 10% | `build.py:24-25`, no source given |
| arm density 1050 (`build.py:68`), mantle density 1025 (`swim.py:46`) | no source given for 1050; 1025 is the water |
| net weight 0.05%, jet 15 mN, tendons 0.16 N, station limits | "unsourced enabling assumption", modeling choices, "provisional engineering targets" (`OPEN_WATER.md:17-26, 54-60`; `SWIMMING.md:131-133`) |
| web and fins | "The amount of webbing and the fin outline are unresolved in this specimen" (README L78); "whether *Keuppia* had fins is undetermined" (`docs/MARINE_TRAINING_PLAN_2026_12.md:489-490`) |

### 1.7 Bone lengths, and what the published lengths are laid on

The animal has no bones, so the mistake corrected in the T. rex, *Velociraptor* and Triceratops (whole bone length used as
distance between joints) does not occur as such. Its relatives are worth a check against the researchers' numbers:

- **The arm's 202 mm run from the first hinge to the tip**, and the first hinge lies on the crown ring (semi-axes 14 × 18 mm around
  (−14, 0)), not at the mouth. If the published length runs from the mouth, or along the free arm beyond the web, the model is off by
  that difference.
- **No head length.** Mantle front (x −2) and arm base (x 0) are 2 mm apart: 112 + 2 + 202 = 316. The eyes at x −16.5 lie inside the
  112 mm that the docs call mantle. If the fossil's 112 mm is the mantle alone, head and arm crown are missing from the total length.
- **63 mm is the width of a flattened fossil** (`$W/docs/fossil-record/keuppia_levante.md:6` says "flattened"). The model uses it as the
  width of a living, 50 mm deep body.
- **The researchers' unfinished files** (seen at 21:08, not checked by me) read the fossil as 112 mm from the mantle's end to *between the eyes*, 128 mm to the
  mouth, and 188 mm from the *mouth* to the arm's tip. In the model the eyes are 97.5 mm from the mantle's end, the first hinge of arm 0 is 114 mm from it and the
  middle of the crown ring 100 mm. Both ways the total is 316 mm (128 + 188 or 114 + 202), so the 31.6 cm can stay while its parts move.
- The depth (50), the taper and all resting curls are free choices, so a correction can move them without contradicting a source.

## 2. How the model and its skin are made

**Generator:** `python -m examples.keuppia_levante.build` from the repository root (module form is needed because of the
relative import, `build.py:7`). It overwrites `K/model.xml` (8,161,148 bytes, sha256 `75b6d8ab…`). `write_model(path)`
(`build.py:182-185`) writes elsewhere, which is what the test does. Nothing in `model.xml` is edited by hand.
Checked with `$S/repro.py`: identical bytes, 1.8 s.

| What | Where in `K/build.py` |
| --- | --- |
| `ARM_LENGTH` 0.202, `ROOT_RADIUS` 0.005, `LINKS` 10, `ACTIVE_LINKS` 8, `ARM_ANGLES` | L10, L11, L12, L14, L16 |
| taper: `arm_radius`, 0.90 of the radius lost at the tip | L24-25 |
| arm root on the crown ring `(-0.014(1−cos θ), 0.018 sin θ, 0)` and root yaw | L42-43 |
| resting curls of the passive arms (`rest_yaw`), arm 0 straight | L52 |
| stiffness `0.010 (r/ROOT_RADIUS)³ + 0.00045`, range ±0.8, damping `0.0004 r/ROOT_RADIUS + 0.00002` | L56, L63, L65 |
| segment mass `π r² · 20.2 mm · 1050`, capsule from 0.6 r to 20.2 − 0.6 r | L68, L69-80 |
| tendon guides at 0.95 of a link, 0.60 r off the center line, 120° apart | L28-33, L47, L81-82 |
| armature, friction, `solref`; class `visual` (no contact, mass 0) | L93-94, L96-97 |
| background, plinth, deck (center x 35, half size 205 × 211), cameras, `statistic extent` .36 | L117-149, L150-154, L91 |
| **mantle ellipsoid** `pos -.058 0 .019`, `size .056 .0315 .025`, class `visual`, group 3 | **L156-165** |
| site `mantle_rear` `-.114 0 .019` | L166 |
| tendons and motors, `ctrlrange 0 1.8` | L169-176 |
| call of the skin: `add_integument(root, 8 arms, 10 links, 20.2, 5)` in millimeters | L177 |

**Skin:** `K/surface.py`, in millimeters, through the shared `environments/shared/skin_builder.py` (`SkinBuilder`; other
animals use it too, so do not change it). The skins are written **into** `model.xml` (vertices rounded to 1 µm, weights to five
decimals, group 1). There are no `.skn` or `.png` files, unlike the precedent.

| Drawn part | Where in `K/surface.py` | Bound to |
| --- | --- | --- |
| colors | `PALETTE` L12-17 | |
| **outline of mantle, head and crown**: 13 sections (x, half width, lower z, upper z) | **`BODY_SECTIONS` L20-34**, lofted by `mantle` L62-110 | rigid to `arm_crown` |
| pigment patches (seed 187, x −113…10), brow ridge at x −16 | L84-89, L105 | same |
| eyes: origin (−16.5, ±17.8, 17.6), tilt, rings | `eyes` L128-179, origin L136 | same |
| funnel: ten rings with absolute coordinates | `funnel` L182-205, rings L187-198 | same |
| arms: roll, stations, taper 0.90, root flare 1.9 mm | `arm_surface` L218-243; L224, L226, L229, L233 | blended over two neighboring links, `arm_weights` L208-215 |
| suckers: first pair at 6.0, rows at ±0.62 rad, outer radius `0.50 r`, step `1.50 r + 0.60` | L247-272; L254, L259, L272 | same as the arm at that place |
| list of all parts | `add_integument` L275-288 | |

The arm skins receive arm length and root radius from `build.py:177`, so they follow `ARM_LENGTH`, `ROOT_RADIUS` and
`LINKS` by themselves. **Mantle, head, eyes and funnel do not follow the ellipsoid.** `_bind_bodies` in the shared builder
(L45-49) adds up body positions and ignores rotations, so every arm is authored straight along +X from its root and bends
into place through its bones. Useful for fins: `builder.tube()` (L65-122) and `builder.ellipsoid()` (L124-131).

**Swimmer:** `K/swim.py:20-77` edits the parsed XML before compiling: removes the world geoms (L33-34), renames
`arm_crown` to `mantle` also in the skins' bones (L35-39), adds the free joint (L40), gives the mantle density 1025 and drops
its class `visual` (L43-46), sets `gravcomp` on every body (L47-48), makes **every geom below the crown** a fluid ellipsoid
without contact (L49-50), adds imu, sensors and key (L52-56), sets the tendon range (L69-70) and adds the three jet sites and
motors (L62-73). `apply_action` (L104-113) maps the four actions to six controls.

**Other files of the example:** `validate.py` (dry trial: tension profile L22-26, checks L60-65), `validate_jet.py`
(lift and nozzle study), `render.py` (GIF, 832 × 365, 76 frames, own overhead camera at L19), `validation.json` (740 bytes, no
hashes), `arm.gif` (292,128 bytes), `README.md`, `OPEN_WATER.md`.

## 3. Everything that depends on the model

### 3.1 What MUST change for tests and checks to pass

"Trigger" says which edit makes it necessary. All failures were produced in scratch clones (sections 7d and 8).

| File | Trigger | What to do |
| --- | --- | --- |
| `K/model.xml` | any edit of `build.py` or `surface.py`, also a pure color change | `python -m examples.keuppia_levante.build`; else `T/test_keuppia_reference.py:13` fails |
| `T/test_keuppia_reference.py:17` | mantle length or width (112 × 63; depth is not tested) | new pair of numbers |
| `T/test_keuppia_reference.py:18` | mantle rear, arm length, arm 0 not straight ahead (0.316 m along x) | new distance; if arm 0 leaves the midline the line needs a new definition |
| `T/test_keuppia_swim.py:39` | total mass outside **0.23655–0.24133 kg** (`JET_N/weight` = 0.0064 ± 1%) | new ratio, and the text "0.64%" (3.2) |
| `T/test_keuppia_swim.py:30` | total mass outside 0.23–0.25 kg | new window |
| `T/test_keuppia_swim.py:24, 28` | new joints (nv 166), new geoms (81) | new counts |
| `T/test_keuppia_hydrodynamics.py:28, 29` | **any** physics change, even of the resting curls. Two lifts pinned at 1e-6: L28 = 2.7818534e-5 N comes from the mantle alone, L29 = 1.1578484e-3 N is 60% mantle and 40% arms | copy both values from the first line of `python -m examples.keuppia_levante.validate_jet` (or `$P $S/tow.py REPO`, 1 s) |
| `T/test_keuppia_hydrodynamics.py:51` | lateral jet less than **40.0 mm** ahead of the vertical jet (now 41.3): `JET_N/2 · Δx > 3e-4` N·m | when the center of mass moves forward by more than 1.3 mm and `jet_vertical` follows it, move `jet_lateral` forward too, or set a new limit |
| `T/test_marine_plant.py:166` | longer arms: the test wants at least 30 virtual inertias below 1.5e-12 (now 32; 16 with arms of 222 mm; still 32 with arms 10% thicker) | raise the bound in L165 to fit the new links |
| `T/test_marine_plant.py:157` | bad luck: a link's inertia lies on the edge of the fingerprint's rounding (trap 22; happened with arms of 188.0 mm) | change a free size by 0.1 mm, not the test. `$P $S/edge.py REPO` shows the value |
| `T/test_keuppia_reference.py:33` through `K/validate.py:61-63` | new arms: the dry trial must still move the tip by more than 50 mm, shorten the tendon by more than 0.5 mm and bring the tip back within 10 mm (now 107.4, 2.23, 1.26) | adjust the arm or the pull `validate.py:22-26`, and say so |
| `T/test_swim_sensitivity.py:28-32, 45` and `examples/shared/swim_sensitivity.py:38-46` | fins as geoms. The probe counts a geom of the body `mantle` as hull and any other as arm, the test goes by names, so L45 fails | give the fins a group of their own in both |
| `K/swim.py:10, 81, 84-90, 104-113` and the list in 7(b) | a fin motor | see 7(b) |
| `K/validation.json` | arm length, thickness, taper, guides, friction (another curl changes the last digits only). Not the mantle | `python -m examples.keuppia_levante.validate --json examples/keuppia_levante/validation.json`. No test compares it, but the website prints it |
| `$W/docs/aquatic-models.md:54` | a new tip displacement in `validation.json` | the built-site test wants the number with one decimal (now `107.4`) on this page **and** on the profile (`$W/tests/built/aquatic_profiles.test.mjs:18, 27-30`); the profile reads the JSON, this page is typed by hand |
| `$W/src/data/studies/keuppia_levante/{validation.json,arm.gif}`, `$W/labs-data.json` | a new `validation.json` or `arm.gif` in the main project | `node scripts/pull-labs-data.mjs --from $R` after the commit there. The weekly check `labs-data.yml` compares them |
| `$W/src/pages/animals/keuppia_levante.tsx:45` | another GIF size than 832 × 365 | same test, L37-49 |
| `$W/static/models/keuppia_levante-robot.glb` with `$W/src/data/modelDimensions.generated.json:27-31` | any visible change | always both together, `python -m tools.export_specimens` (section 4); `$W/tests/specimen_models.test.mjs:29-49` compares them within 1 mm |
| `$W/tests/specimen_models.test.mjs:74-77` | overall length below 0.316 or from 0.43 m on (now 0.3879) | new range; the precedent also added a row to the table at L80-94 |

### 3.2 What nothing checks but must be measured again

| Where | What is stale after a physics change | How |
| --- | --- | --- |
| **`K/swim.py:62-66`** jet lines | set by hand for the present center of mass and drag | `$P $S/setjets.py REPO` prints them, `--write` puts them in; `$P $S/trim.py REPO` must then show about 0.02° after 10 s in its block "trim, as coded" |
| **`K/validate_jet.py:78`** and `OPEN_WATER.md:72, 87` | trim command 0.078 = `0.0005 m g / 0.015` | 0.078 × new mass / 0.23856 |
| `K/swim.py:13-15` comment, `OPEN_WATER.md:13-14, 21-22`, `docs/KNOWN_ISSUES.md:3506, 3511` | 0.23856 kg, 1.17 mN, 0.64% | `$P $S/plant.py REPO OUT.json` |
| `OPEN_WATER.md:72-75` | 0.126 m, 0.039 m/s, 70 mm, 35° of the constant command | no script in the repository prints them; `$P $S/doc_numbers.py REPO` does (13.6 s) |
| `OPEN_WATER.md:80-94` | 0.028 and 1.158 mN, 0.310 mN·m, the table | `python -m examples.keuppia_levante.validate_jet` (37 s) |
| `K/README.md:58-61, 65-67, 72-85, 93-96, 101-107` | sizes, anatomy, 107.4 / 2.23 / 1.26 mm, the friction paragraph | `validate` and `doc_numbers.py` |
| `K/arm.gif` | the picture of the dry trial, for every visible change | `MUJOCO_GL=egl python -m examples.keuppia_levante.render --output examples/keuppia_levante/arm.gif` (72 s) |
| `examples/shared/SWIMMING.md:333-336` | 192 and 173 mm, 2.2 s and 2.4 s of the drag and weight sweep | `python -m examples.shared.swim_sensitivity > FILE`; only this species with `$P $S/sens.py REPO` (94 s) |
| `examples/shared/swim_screen.py:48`, `SWIMMING.md:138, 159` | station limits 0.05 and 0.2 m, command speed 0.02–0.04 m/s | keep 0.04 below about 80% of the speed at which the forward drag equals 15 mN: `$P $S/topspeed.py REPO` (now 0.0498 m/s) |

### 3.3 Merely out of date

Main project (each line was read):

| File | Lines and content |
| --- | --- |
| `CHANGELOG.md` | new entries in three places, as in the precedent: breaking changes (L25-30), migration (L3563-3569), changed (L4391-4409). Older entries (L216, 255-261, 378-397, 4340, 8874-8880) are history: leave them |
| `docs/BEHAVIOR_RECIPES_PLAN.md` | decisions end at **D-D88** (L1640): the next free row is D-D89, or D-D90 if the *Stegosaurus* change lands first. The precedent also has a paragraph at L1543-1550 |
| new `docs/reviews/KEUPPIA_PROPORTIONS_2026_12.md` + a row like `docs/README.md:178` | template `docs/reviews/NANAIMOTEUTHIS_PROPORTIONS_2026_12.md` (220 lines: what is known, what was wrong, evidence table with ranges, what changed, results of both bodies, limits, what this breaks, what has not been trained, reproduction, sources) |
| `docs/KNOWN_ISSUES.md` | L3502-3512 (numbers above); L3513-3525 (creep, overlaps, guides: measurements of the present arms); a dated note like L3421; new entries "the fins have no mass and feel no water", "size and depth are choices" as in L3491-3495 |
| `docs/MARINE_TRAINING_PLAN_2026_12.md` | L489-490 (fins undetermined); a dated note like L52-58. L430-451 is the plan for a certified *Keuppia* and names no size |
| `docs/reviews/CEPHALOPOD_PHYSICS_REVIEW_2026_12.md` | §3 K1–K8 (L180-191) and §4 (L193-207) describe the present arms: add a dated note, do not rewrite |
| `docs/investigations/swimmer_hydrodynamics_2026_12/HOLD_PILOTS.md` (L5, 19-24, 37, 50), `hold_pilots.csv`, `compare_hold.py` | pilots of the present body, and scripts that load the current one. Add a dated note like the precedent's in the `README.md` of that folder (L5: "every number here belongs to the body of commit …"). No SHA256SUMS in this folder |
| `docs/hardware/README.md:59` | "8 arms, 3 tendons in one active arm · 31.6 cm" |
| `docs/media/keuppia_levante-comparison.webp` | 1464 × 1274, made by hand from commit `8c6e534`, shown in `K/README.md:89`; no script makes it |
| `README.md:147`, `docs/SPECIES_NAMING.md:51`, `CONTRIBUTING.md:183`, `deploy/batch/README.md:243-263`, `notebooks/sb3_training.ipynb`, `notebook_support/sb3/marine_training.py:97` | name the animal without a size: no change |

Website:

| File | Lines and content |
| --- | --- |
| `$W/src/pages/animals/keuppia_levante.tsx` | L27 (31.6 cm, "the other seven arms"), L29 and L51 alt texts, L52-54 (11.2 cm mantle, 20.2 cm arms, 16 cm anchor, what is reconstructed) |
| `$W/docs/fossil-record/keuppia_levante.md` | L6 (112 × 63, seven arms of about 202 mm), L10 (31.6 cm; "The fossil supplies the mantle dimensions"), L18-19 sources. If fins are added, their evidence belongs here |
| `$W/docs/aquatic-models.md` | L15 (31.6 cm), L52 ("eight arms roughly 202 mm long", which disagrees with the seven of the fossil page), L54 (all trial numbers), L77-81 (after a physics change add *Keuppia* to the sentence that no policy has trained on the rebuilt body), L103-115 commands |
| `$W/src/data/animals.ts:63-71` | "31.6 cm" in the summary, which must keep matching `/tabletop\|bench/i` (`tests/animal_images.test.mjs:80`) |
| `$W/static/img/animals/keuppia_levante-robot.webp` | card, 800 × 450, 64,934 bytes: from the turntable tool |
| `$W/static/videos/turntables/keuppia_levante-robot{.mp4,-dark.mp4,.webp}` | from the turntable tool |
| `$W/static/img/animals/keuppia_levante-detail.webp` | 1400 × 730, 54,694 bytes: **no script makes it** |
| `$W/static/img/animals/SOURCES.md` | L31, L33: how the pictures were made |
| `$W/docs/intro.md:12, 25`, `$W/docs/getting-started/quick-start.md:16-31`, `$W/src/pages/index.tsx:46, 105`, `$W/src/components/SpecimenExplorer/index.tsx:146`, `$W/README.md:43` | name the animal without a size: no change |
| `$W/src/pages/timeline.tsx:52` | "moved its arm tip 107 mm" on 5 December 2026: history, leave it |

### 3.4 Checked and not affected

- `configs/plant_versions.toml`, plant manifests, `configs/digest_snapshot.generated.txt`, `docs/SPECIES_CATALOG.md`,
  `species.generated.json`, golden fixtures, stage configs, `results/`, `media/`: *Keuppia* appears in none of them.
- `configs/swimmer_training.toml:5-6` (Hold budget 11,000,000) and `environments/shared/swimmer_config.py`: no body data.
- `$W/static/exhibits` (Play page): only `triceratops_robot` and `tyrannosaurus_rex`.
- `examples/shared/README.md` does not name the animal (the precedent edited it for the other one).
- `examples/shared/hydrodynamics.py`, `marine_plant.py`, `swim_observation.py`: they read the compiled model.
- `T/test_swimmer_saturation.py`, `test_swim_report.py`, `test_zero_cache.py`, `test_marine_notebook.py`,
  `test_swimmer_learning.py`, `test_headless_session.py`, the `deploy` tests: they use the animal's name, its four actions and the
  limits 0.015 and 0.16 N, not its shape. They stayed green in every trial that kept actions and limits.

### 3.5 What the precedent changed, and its counterpart here

| Precedent (*Nanaimoteuthis*) | Counterpart for *Keuppia* |
| --- | --- |
| `model.xml` by hand, `build_surfaces.py`, `visual/*.skn`, `surfaces.xml` | `build.py`, `surface.py`, one generated `model.xml` |
| `physics.py` servo gains and fin coefficients re-derived from the inertia of the new fins in water | jet lines `swim.py:62-66` and the trim re-derived from the new center of mass |
| `training.py`, `swim_screen.py` command speeds rescaled with the new top speed | `swim_screen.py:48`, only if the speed at 15 mN changes much |
| new `T/test_nanaimoteuthis_proportions.py` (18 tests: sizes against a table of value, low, high; mirror images; closed skins; hulls close to the drawing; drawn volume) | new `T/test_keuppia_proportions.py`. Worth copying: `within` L132, `test_left_and_right_are_mirror_images` L253, `test_the_drawn_skins_are_closed_and_mirrored` L500, `test_the_drawn_body_holds_the_volume_of_the_estimate` L515 |
| pinned numbers in seven test files and two helpers measured again | the rows of 3.1 |
| decision D-D88, review with evidence table, KNOWN_ISSUES, plan note, notes in two investigations (one of them hashed in `SHA256SUMS`) | the same without the hash: the *Keuppia* files of the investigation are not in a `SHA256SUMS` |
| `render_review.py` (detail, comparison, anatomy, crown), row in `T/test_media_tools.py:14-25`, `docs/reviews/nanaimoteuthis_haggarti_2026_12/*.png` | the same new script for *Keuppia*. Its published detail and comparison pictures have the same sizes (1400 × 730, 1464 × 1274) |
| website: model page, fossil page, aquatic guide, dimensions, study copies, card, detail, GLB, three turntable files, `SOURCES.md`, row in `specimen_models.test.mjs`, `labs-data.json` | the same list, see 3.3 |
| arms renamed and reordered, so 96 of 124 inputs changed their meaning; changelog warns against `--allow-plant-change` | keep the names and the order of the arms, or give the same warning |

How it solved the three questions: its **web, suckers and cirri are drawn only** ("The web has no mass and feels no water",
listed as a limit in the review, the changelog and KNOWN_ISSUES). Its **fins are real bodies** because they are the propulsion:
bodies `left_fin` and `right_fin` with hinges for flap (±60°) and pitch (±65°), one ellipsoid blade each and four position servos
(`examples/nanaimoteuthis_haggarti/model.xml:59-70`), blade coefficients (0.5, 0.25, 0.5, 1, 0) in
`examples/nanaimoteuthis_haggarti/physics.py:9-15, 29`, gains scaled by hinge inertia in water. The drawn fin is a separate skin bound to those bodies. Number of actions and actuators stayed 4.

## 4. The exact commands, in order

Run in the main project's root, `PY` = its Python with the test, train and viz extras. Times measured here at load 4 to 9
with `nice -n 15` and one thread; "earlier map" = `…/maps/nanaimoteuthis/MAP.md`, load 7 to 15.

| # | Command | Time | Writes / needs |
| --- | --- | --- | --- |
| 0 | record the old numbers: `$P $S/plant.py $R old.json`, `$P $S/doc_numbers.py $R` | 1 s, 14 s | reads only |
| 1 | edit `K/build.py`, `K/surface.py`; `PY -m examples.keuppia_levante.build` | 2 s | writes `K/model.xml` |
| 2 | `$P $S/look.py REPO out.png` to see the result | 2 s | |
| 3 | physics changed: `$P $S/plant.py REPO new.json`, `$P $S/setjets.py REPO --write`, `$P $S/trim.py REPO`, `$P $S/topspeed.py REPO`, `$P $S/edge.py REPO` | 1 + 1 + 7 + 1 + 1 s | `--write` edits `K/swim.py:63-65` |
| 4 | edit `validate_jet.py:78` (trim); `PY -m examples.keuppia_levante.validate_jet` | 37 s | numbers for `OPEN_WATER.md` and the hydrodynamics test |
| 5 | `PY -m examples.keuppia_levante.validate --json examples/keuppia_levante/validation.json` | 1.5 s | exit 1 if a check fails |
| 6 | `$P $S/doc_numbers.py REPO`, `$P $S/sens.py REPO` | 14 s, 94 s | numbers for README, `OPEN_WATER.md`, `SWIMMING.md` |
| 7 | edit the tests of 3.1; `PY -m pytest -p no:cacheprovider T/test_keuppia_*.py T/test_marine_plant.py T/test_swim_sensitivity.py T/test_swimmer_hydrodynamics.py T/test_swimmer_saturation.py T/test_swimmer_pilot.py T/test_cephalopod_surfaces.py` | about 30 s | |
| 8 | `MUJOCO_GL=egl PY -m examples.keuppia_levante.render --output examples/keuppia_levante/arm.gif` | 72 s | writes the GIF |
| 9 | the complete list of section 5 | about 9 min | |
| 10 | smoke run: `PY -m examples.shared.train_marine keuppia_levante --behavior hold --timesteps 5120 --seed 42 --workers 1 --output NEWDIR` | 177 s | writes only `NEWDIR`, which must not exist |
| 11 | new `render_review.py`: comparison, anatomy, detail (`--site`) | not timed (does not exist yet) | needs the old commit in the history (`git archive`), so no shallow clone |
| 12 | `ruff check …`, `ruff format --check …` and `mypy …` with the paths of `.github/workflows/python-ci.yml:102, 105, 108` | 1 s, 1 s, 81 s | all pass today |
| 13 | documents: README, `OPEN_WATER.md`, review, decision row, changelog in three places, KNOWN_ISSUES, `SWIMMING.md`, plan and pilots notes, hardware README | | then `T/test_species_names.py` (25 s), `T/test_species_catalog.py` (59 s), which read the docs |
| 14 | `PY -m environments.shared.plant_contract --check`, `PY -m environments.shared.species_catalog --check`, `PY -m environments.shared.harnesses.digest_snapshot --block-optional-backends --check` | 58, 6, 358 s (earlier map) | must stay green unchanged: the animal is in none of them |
| 15 | **commit in the main project** | | step 18 reads the committed files |
| 16 | `PYTHONPATH=REPO PY -m tools.export_specimens --site $W --gltfpack $W/node_modules/.bin/gltfpack keuppia_levante-robot` | 2.5 s | needs `trimesh`, which this Python lacks (I put `…/maps/nanaimoteuthis/pytools` on `PYTHONPATH`; gltfpack is also in `…/maps/nanaimoteuthis/npmtools/node_modules/.bin`); writes the GLB **and** `modelDimensions.generated.json` |
| 17 | `MUJOCO_GL=egl PY -m tools.render_turntables --site $W keuppia_levante-robot` | 180 s | writes card, poster, two MP4; needs ffmpeg |
| 18 | in `$W`: `node scripts/pull-labs-data.mjs --from REPO` | 0.3 s | copies GIF and JSON **from the committed HEAD**, writes `labs-data.json`; refuses a shallow clone |
| 19 | edit the pages and tests of 3.1 and 3.3; `npx tsc --noEmit`, `npm test` | 8 s, 13 s | |
| 20 | `npm run build` (= `tsc`, `npm test`, `docusaurus build`, `node --test tests/built/*.test.mjs && cf build`) | site 74 s, built tests under 1 s; `cf build` not run | writes `build/` |
| 21 | `node scripts/pull-labs-data.mjs --from REPO --check` | 0.2 s | after the main project is merged, run 18 again so that the record names the merge |

I met no command that refuses a dirty tree: generator, checks, tests, exporter and trainer all ran in an edited clone. Two depend on
**committed** state: 11 (old body from the history) and 18 (new files from HEAD).
`tools.*` default to a checkout at `REPO/../website` (`environments/shared/review_media.py`), so always pass `--site`.
A change of drawn parts only needs steps 1, 2, 7 (all green without edits), 8, 11, 12, 13, 15 to 21.

## 5. Baseline before any change

Tree `e9f6c797`, one file per run, `$S/runtests.sh` (`-p no:cacheprovider`, no bytecode, one thread, `nice -n 15`), load 3 to 9.
**Everything passes; nothing fails.** Logs `$S/logs/base_*.log`.

| Group | Files: passed (seconds) |
| --- | --- |
| the model's own | keuppia_reference 2 (3.5), keuppia_swim 7 (1.7), keuppia_hydrodynamics 5 (1.1) |
| name it or run it | cephalopod_surfaces 2 (0.2), marine_plant 17 (6.2), swimmer_hydrodynamics 17 (1.4), swimmer_saturation 13 (2.6), swimmer_learning 5 (7.4), swimmer_pilot 3 (1.4), swim_sensitivity 8 (6.8), zero_cache 10 (50), swimming 35 (19.7), swim_report 23 (23), swimmer_report 21 (4.9), saved_reports 31 (0.2), headless_session 5 (3.6), notebook_evaluation 4 (2.0), notebook_experiment 17 (2.4), marine_notebook 116 (9.7), marine_training_ppo 16 (41) |
| shared marine and docs | marine_runner 39 (8.4), marine_cli 15 (0.3), swimmer_config 17 (0.2), marine_training 13 (170), hold_endurance 14 (4.2), compare_hold_endurance 6 (2.9), media_tools 7 + 1 skipped (2.2), species_names 13 (25), species_catalog 81 (59), landing_records 3 (0.3) |
| swimmer files that do not name it | open_water_reference 6, swimmer_forces 7, swimmer_hold 15, swimmer_hold_eval 2, swimmer_motion 12, swimmer_motion_metrics 9, swimmer_motion_plot 4, swimmer_report_plot 2, nanaimoteuthis_proportions 18 (together about 35) |
| `deploy/batch/tests` | test_launch 85 (0.6). test_authorize, test_swimmer_storage and test_swimmer_worker cannot be collected in this environment (`google.auth`, `googleapiclient` missing): not a fault of the model |
| lint | `ruff check` and `ruff format --check` clean, `mypy` clean (81 s) |
| website (scratch copy, node 22; the CI uses 24) | `npm test` 82: 81 pass, 1 skipped (13 s); `tsc` clean (8 s); `docusaurus build` succeeds (74 s); `tests/built` 7 pass; `pull-labs-data --check` "24 files match" |

Reproduced from the unchanged tree: `model.xml`, `validation.json`, GLB and dimensions **byte for byte**; `arm.gif` 291,967
instead of 292,128 bytes and the same to the eye; every number of README L93-107, `OPEN_WATER.md` L72-94 and `SWIMMING.md` L333-336.
The turntables come out **22 of 255 levels darker** than the published ones (outline identical): the tool changed on 23 December
(`keep_ramps`, `CHANGELOG.md:4340`) and this animal was never rendered again. The card goes from 64,934 to 59,130 bytes.

## 6. Traps

1. **Every geom under the crown swims.** `swim.py:49-50`. The class `visual`, `mass="0"` and group 3 do not protect a decoration.
2. **Skins do not count, geoms always do.** The fingerprint takes `ngeom` and every geom array because the water has a density
   (`environments/shared/plant_contract/physics_layer.py:46-58, 77-93`); skins are not in it.
3. **Stale trim is silent.** See 0.7 and 3.2. `test_keuppia_swim.py:100-106` swims for only 0.5 s and stays green with a wrong line.
4. **40 mm rule.** `test_keuppia_hydrodynamics.py:51` has 3% of room. It passes while the jet lines are stale and fails as soon as
   `jet_vertical` follows a center of mass ahead of x −45.0 (seen with the slimmer mantle and with thicker arms).
5. **The byte test runs on Python 3.11, 3.12 and 3.13.** The generator uses NumPy (`np.exp`, `np.gradient`) and rounds to 1 µm.
   A coordinate that falls on a rounding edge could differ on another CPU. It has not happened with the present file; if CI alone
   fails on `test_keuppia_reference.py:13`, look for differences in the last digit.
6. **A pure color or comment change still moves things.** Every byte of `model.xml` and of `swim.py` enters the key of the zero-action
   cache (`examples/shared/zero_cache.py:80-86`): the first screen recomputes the neutral pairs, with the same results. A new
   module imported by `swim.py` must be added to that list. The code part of the fingerprint ignores comments.
7. **Old checkpoints.** `check_plant` names the changed arrays and refuses (`examples/shared/marine_plant.py:171-183`). `--allow-plant-change`
   lets an equal-shaped policy through although its body differs; with new joints the observation (340) no longer fits at all.
8. **No revision number to raise.** Do not look for one in `configs/plant_versions.toml`. The precedent's wording for the decision row:
   "The model has no plant revision. `validation.json` is its record, and the plant fingerprint refuses every earlier checkpoint."
9. **`validation.json` can go stale unnoticed.** It has no hashes, and no test compares it with a new run. The website shows a copy.
10. **`$W/docs/aquatic-models.md:54` is typed by hand** and a test wants its number equal to the JSON.
11. **The website reads the commit, not the folder.** `pull-labs-data` says "Nothing changed" if the main project was not committed.
12. **Turntables will look darker** than the present ones even without a change of the model. Say so in the changelog or in
    `SOURCES.md`, or the reviewer will take it for a mistake. Render card, poster, GLB, detail and GIF in one go.
13. **Stiffness and damping do not follow the radius.** Both laws use `r / ROOT_RADIUS`, so thicker arms get heavier and dragged
    more, but not stiffer. Longer arms (more link length) have the same joint stiffness over a longer lever.
14. **`LINKS` is spread over the project**: `ACTIVE_LINKS`, tests with `range(10)`, `8 * 10 * 2`, the observation size. Keep 10.
15. **Deck, plinth, cameras and `statistic` are absolute numbers.** The deck ends at x −170…240, y ±211. Arm 4 already hangs over
    its rear edge (tip x −185.8); longer arms leave it too, and a dry trial of arm 0 needs it under the tip (x 202).
16. **Do not mix in the open findings of the physics review** (friction `impratio` 1000, overlaps of passive arms, guide pairs, K1 to
    K5, §4 L193-207). Each moves the published trial numbers and "belongs in its own change".
17. **Do not change `JET_N`, `TENDON_N` or `NET_WEIGHT_FRACTION`** to repair a test: 0.015 and 0.16 are pinned in
    `test_swimmer_saturation.py:44-61`, 0.0005 in `test_keuppia_swim.py:37`, and the texts name all three.
18. **Arm 0 is special**: it carries the tendons, lies along +X, defines the 31.6 cm, the camera of the GIF and "forward" in
    `OPEN_WATER.md:42`. Its feature names (`arm0_*`, `arm0_tip`, `guide_*`) are used by `validate.py`, `render.py` and the tests, its
    skin `arm0_mantle` by `T/test_cephalopod_surfaces.py:15`.
19. **History stays.** Older changelog entries, the physics review, the pilots' CSV and `$W/src/pages/timeline.tsx:52` describe the old body: add dated notes, change no old number.
20. **The next decision number** may be taken by the *Stegosaurus* change of the same days. Check the end of the table again.
21. `$R` is a linked worktree: `.git` is a file. `pull-labs-data` and `git archive` work with it (the first was run).
22. **Rounding edge.** `test_marine_plant.py:157` wants the same digest after every inertia moved by its last bit. The digest keeps 12 digits, and the
    generator's short decimals can end exactly on a 5 in the 13th: with arms of 188.0 mm link 4 has 2.406958696875e-09, and the test fails with
    `bodies.body_inertia`. With 188.1 mm it passes. `$P $S/edge.py REPO` lists such values (none in the present body).
23. **Drawn parts sit at absolute places.** Eyes, brow, funnel and pigment patches (`surface.py:136, 105, 187-198, 85`) do not follow `BODY_SECTIONS`.
    In the rehearsal the eyes stood out of the narrower head, and the mantle behind x −113 had no patches.
24. **Bones are bound unrotated** (`environments/shared/skin_builder.py:45-49, 152`). A drawn part shared by two arms, such as a web, cannot be written in
    world coordinates; see 7(d).
25. **File size.** With 118 suckers per row `model.xml` grows from 8.2 to 15.2 MB and the GLB from 425 to 755 kB; no test limits either. The pre-commit hook
    `check-added-large-files --maxkb=500` looks at new files only (its documented default), so it would refuse a new large `.skn` file, not `model.xml`. CI does not run it.

## 7. Advice

### (a) Fins as visible surface only

**Where:** a function `fins(builder)` in `K/surface.py`, called in `add_integument` after `funnel(builder)` (L279). Two
`builder.tube(...)` calls bound to `"arm_crown"` are enough. For a path that runs sideways the fourth station value is measured
along z and the fifth along x, so give thin, then wide. Tried (invented sizes, 24 mm long and 26 mm out from the hull):
`(-92, ±18, 17, 2.6, 9), (-93, ±25, 17, 2.2, 11.5), (-95, ±33, 17, 1.6, 12), (-97, ±40, 17, 1.0, 8), (-98.5, ±44, 17, 0.2, 0.5)`;
picture `$S/out/fins_flat.png`. Keep the center line within 23° of straight sideways: beyond that `tube()` swaps the two axes
(`environments/shared/skin_builder.py:102`) and the fin twists by 90°. Start the root inside the hull (half width 21 at x −104, 29 at x −88). Arm 4 passes the mantle on
the left at y 56 (x −95), 17 mm lower than these fins, so nothing touches at rest; the right side is free. A tube has an
elliptical section and a straight outline between stations. The precedent draws its fins from tables of outline and thickness
(`examples/nanaimoteuthis_haggarti/build_surfaces.py:71-106`).

| Item | Changes? |
| --- | --- |
| plant fingerprint, mass, center of mass, drag, trim, observation, trial numbers | **no** (identical) |
| tests of the main project | **none fails** (18 files run) once `model.xml` is regenerated |
| a policy trained on the present body | still loads and runs (`--timesteps 0`, exit 0, 137 s) |
| `K/model.xml` | yes, +112 kB; `nskin` 21 → 23 |
| `sources_sha256` of the zero cache | yes (`493fb5bf…` → other), harmless |
| `K/arm.gif`, `docs/media/keuppia_levante-comparison.webp` | yes, render again |
| `$W/static/models/keuppia_levante-robot.glb` | yes (425,184 → 431,688 bytes); its test passes |
| `modelDimensions.generated.json` | **no**: the arms define all three extents |
| `validation.json`, `labs-data.json` | JSON no; `labs-data.json` names the new commit, GIF copy changes |
| card, poster, two MP4, detail picture | yes |
| texts | README L78-79, plan L489-490, fossil page, profile (alt text, L52-54), `SOURCES.md`, a limit in KNOWN_ISSUES |

### (b) Fins with mass, passive fluid forces, or a motor

| Step | Code | Result in the trial |
| --- | --- | --- |
| Rigid, with mass and fluid force | two ellipsoid geoms after `build.py:166`; in `swim.py` after L46 give them density 1025 | +2.4 g (0.24097 kg, inside the mass window), center of mass 0.5 mm back, drag +5 / +5 / +7%, hover ceiling 0.6345%, trim 0.0788. Fail: `keuppia_swim:28`, `keuppia_hydrodynamics:28`, `swim_sensitivity:45`. Constant trim with the old jet line: 1.9° after 10 s |
| Passive hinge | a body per fin with one hinge | `nv` 166 → 168, observation 340 → 344. Also fails `keuppia_swim:24` |
| Motor | actuators after the jets | `nu` 6 → 8. 18 tests fail in four files: `apply_action` writes three values into five (`swim.py:113`), `_command_model` refuses the order (`swim.py:88-89`) |

A motor also means: `ACTION_NAMES` and `MOTOR_NAMES` (`swim.py:10, 81`), `apply_action` (L104-113), action space `(4,)`
(`examples/shared/swimming.py:93`), saved actions of length 4 (`swim_screen.py:173`, names L200-205), scripted probes
(`swim_sensitivity.py:84`, `swim_plant_report.py:52-58`), force metrics (`swim_saturation.py:78-124`, `swim_learning.py:134-135`),
the tests of four commands, `SWIMMING.md` and `OPEN_WATER.md` tables, and a new stroke design: the example has no gait for
fins, and the observation's phase is the stroke clock of the other animal (`swim_observation.py:10-16`).

On the training contract: there is **no plant revision and no certificate** to update. Every variant of (b) changes the fingerprint, so all
earlier checkpoints are refused, and there is no published one. Jet lines, trim and hover ceiling must be measured again. A hinge
changes the observation size, a motor also the number of actions, so a policy cannot be carried over even with the override. Fin
blades would also need fluid coefficients with a basis: the precedent keeps the default 0.5 and 0.25 but sets angular drag 0.5 (default 1.5) and
no Magnus force (default 1), `examples/nanaimoteuthis_haggarti/physics.py:9, 29`.

### (c) What physics uses and what is only drawn

| Feature | Dry trial | Swimmer | Drawn from |
| --- | --- | --- | --- |
| mantle length, width, depth, position | no (massless, no contact) | **yes**: 79% of the mass, inertia, drag, added mass, trim | own table `BODY_SECTIONS` |
| arm length | **yes** | **yes** | follows `ARM_LENGTH` |
| arm thickness and taper | **yes**: mass, guides, contact | **yes**: mass, inertia, drag, added mass | radius follows `ROOT_RADIUS`; the taper 0.90 is typed again |
| arm roots, angles, curls | **yes** (overlaps, deck contact) | **yes** (center of mass, drag lines) | follows |
| joint stiffness, damping, range | **yes** | **yes** | — |
| head, crown, brow, eyes, funnel, root flare | no | no | absolute numbers |
| **sucker size, spacing, number, rows** | no | no | `surface.py:247-272` |
| colors, pattern | no | no | `PALETTE`, `mottling`, patches |
| web, fins | absent | absent | to be added: 7(a), 7(d) |

Predict a body before building it: mantle mass in g = 1.025 · π/6 · L · W · D (cm); arms 49.22 g × length/202 × (radius/5)² while the taper stays; center of mass x = (mantle × its
center − 1.405 × arms) / total. This met seven trials to 0.01 g, and the center to 0.2 mm. With today's arms the mass tests stay green while L · W · D lies
between 349.0 and 358.0 cm³ (now 352.8).

### By part: how the change looks, and what it costs

| Part | Code | Fallout |
| --- | --- | --- |
| suckers | `surface.py:247` start, L254 row angle, L259 `0.50 r` (outer diameter = r), L272 step | none in tests or fingerprint; file size grows with the count (9.4 MB in the trial) |
| eyes, funnel, brow | L136, L187-198, L105: move them together with the head sections | none |
| outline of mantle, head, crown | `BODY_SECTIONS` L20-34 | none, but it should stay near the ellipsoid (now 184 cm³ both) |
| mantle length, width, depth | `build.py:162-163, 166` **and** `BODY_SECTIONS` | reference L17-18, swim L30 and L39, hydrodynamics L28-29; jet lines, trim, 0.64%; not the dry trial |
| a head between mantle and arms | shift the ellipsoid and `mantle_rear` back, stretch the front half of `BODY_SECTIONS`, move eyes, brow, funnel; if it is to have mass, a second ellipsoid (then `ngeom` 82 and "hull" 2) | with the mantle moved 15 mm: only reference L18 fails, while the trim line is 12 mm off and tilts the animal by 22° |
| arm length | `build.py:10` | trial numbers, GIF, website number, reference L18, swim L39, hydrodynamics L29, marine_plant L166 |
| arm thickness | `build.py:11` (taper L25 with `surface.py:229, 250`) | trial numbers, swim L39, hydrodynamics L29, 40 mm rule |
| arms of different length | `ARM_LENGTH` is one number: needs a table in `add_arm` (L36), `arm_radius` (L24), `add_integument` (L177, `surface.py:275`) and the loop of reference L19-23 | as arm length |
| four mirrored pairs instead of one arm on the midline | `ARM_ANGLES` L16 and `rest_yaw` L52 | center of mass on the midline (y 0), so the jet lines get y 0; trial 101.7 mm; reference L18 (0.300), hydrodynamics L29; the meaning of "forward arm", GIF camera and texts |
| second sucker row shifted along the arm | both rows share `distance` (`surface.py:247-272`): give each side its own | none in tests or fingerprint |

### (d) A rehearsal with the researchers' first numbers

Their files `…/scratchpad/evidence/keuppia/surface.json`, `work_fossils/geo.json` and `geo2.json` were unfinished at 21:08. I took sizes from them only to
try the whole path once, and **did not check them**. Use their final numbers.

| | First numbers | Model now |
| --- | --- | --- |
| mantle end to between the eyes / to the mouth | 112 / 128 | 97.5 / 114 (first hinge) or 100 (middle of the ring) |
| mouth to arm tip | 188 | 202 (first hinge) or 216 (middle of the ring) |
| living body, width × depth; volume | 49.5 × 42; 141.5 cm³ (62.6 wide as a flat fossil) | 63 × 50; 184.7 cm³ |
| arm width | 9.4 at the mouth, 8.5 at a quarter, 6.0 at 45%, 3.6 at 75%, 0.5 at the tip: no straight cone | straight cone 10 → 1 |
| suckers | 118 per row, largest 4.9, rows shifted by a quarter of the spacing | 51 per row, largest 4.87, aligned |
| fins; web | root 20.7 long at x −122…−102.5, 20.1 from root to tip, 73 across both; 20 to 33 deep | none; none |

**First decide which point of the model is the mouth.** An ellipsoid of 128 × 49.5 × 42 has 139.3 cm³, close to their body volume, so one ellipsoid still does.

| | A: the first hinge of arm 0 | B: the middle of the crown ring |
| --- | --- | --- |
| code | `ARM_LENGTH` 0.188, center x −64, rear −128 | `ARM_LENGTH` 0.174 (188 − 14), center −78, rear −142 |
| mass; center of mass | 0.19169 kg; −48.16, 2.19, 14.16 | 0.18352 kg; −61.31, 1.77, 14.79 |
| hover ceiling; trim | 0.798%; 0.0627 | 0.833%; 0.0600 |
| drag at 5 cm/s, x / y / z; speed at 15 mN | 13.98 / 15.49 / 16.77 mN; 0.0518 m/s | 12.83 / 14.36 / 15.55 mN; 0.0541 m/s |
| tilt after 10 s of trim, old jet lines → new | 5.0° → 0.01° | **24.8°** → 0.01° |
| new jet lines (`setjets.py`) | (−18, 4.9, 11.6), (−5, 0, 7.23), (−48.161, 2.191, 0) | (−18, 4.3, 12.2), (−5, 0, 7.8), (−61.308, 1.771, 0) |
| dry trial | 84.6 / 1.82 / 0.78 | 103.1 / 2.24 / **8.67** (limit 10) |
| failing test lines | reference L17; swim L30, L39; hydrodynamics L28 (then L29); marine_plant L157 (trap 22) | the same without marine_plant |
| test files run | 21, all others green | 9, all others green |

The arm table replaces the taper in three places: `arm_radius` (`build.py:24-25`) and `surface.py:229, 250`. Drawn suckers, fins and web on top changed neither the
fingerprint nor the dry trial; the website's model test passed (362.7 × 333.5 × 44.5 mm for A).

**Web, drawn only:** a tested recipe is in `$S/rehearse_web.py` (functions `home_frames`, `bind_point`, `web`; picture `$S/out/likely_web.png`). Each point is bound to
both neighboring arms with `arm_weights` and written at the bind position v that solves (Σ w R) v = target − Σ w (p − R b), where p and R are the bone's place
and rotation at rest and b its bind position. The sheets stand where they should and follow arm 0. They have no rim yet, so they are not closed.

### What I would do first

1. **Settle three readings with the researchers** before touching code: where the published 112 mm end, how wide the living body was (63 mm is a
   flattened width), and which point of the model is the mouth. They decide whether the swimmer keeps its mass or loses a fifth to a quarter of it.
2. **First commit: drawing only** (suckers, eye and funnel details, fins and web as skins). No fingerprint, no test, no trial number moves.
   Record "the fins have no mass and feel no water", as the precedent did for its web.
3. **Second commit: physics**, all of it at once (mantle with its drawn outline and head parts, arms, roots), because each step moves the same
   pinned numbers. Then `setjets.py`, `edge.py`, trim, `validate_jet`, `validate`, the test numbers from real measurements, never by widening a tolerance.
4. **Add what is missing today**: `T/test_keuppia_proportions.py` with evidence ranges, equality of drawn and simulated outline, closed
   and mirrored skins, and one test that `jet_vertical` passes within 0.1 mm of the center of mass.
5. Third commit: documents, pictures, then the website.
6. Leave fins with mass or motor (b) for a separate decision: the water forces of two small paddles are a few percent of the drag, less than the
   uncertainty of the coefficients, and a motor would need a stroke that no source gives.

## 8. The trials behind sections 3 and 7

Scratch clone, `model.xml` regenerated each time, 18 test files in the longer runs. "Trial" = displacement / shortening / return error in mm.

| Edit | Mass, kg | Center of mass, mm | Hover, trim | Trial | Failing tests |
| --- | --- | --- | --- | --- | --- |
| none | 0.23856 | −46.32, 1.85, 15.08 | 0.641%, 0.0780 | 107.4 / 2.23 / 1.26 | none |
| fins as skin | same | same | same | same | none; fingerprint same |
| suckers 0.42 r, step 1.20 r + 0.50 | same | same | same | same | none; fingerprint same |
| fins as massless geoms | same | same | same | same | swim L28, hydrodynamics L28, sensitivity |
| fins rigid with mass | 0.24097 | −46.83, 1.83, 15.11 | 0.635%, 0.0788 | same | the same three |
| mantle 112 → 123.2 long | 0.25750 | −51.71, 1.71, 15.37 | 0.594%, 0.0842 | same | reference L17, swim L30 L39, hydrodynamics L28 |
| mantle 50 → 55 deep | 0.25750 | −47.18, 1.71, 15.37 | 0.594%, 0.0842 | same | swim L30 L39, hydrodynamics L28 |
| mantle 63 × 50 → 45 × 45 | 0.17094 | −41.70, 2.58, 13.53 | 0.894%, 0.0559 | same | reference L17, swim L30 L39, hydrodynamics L28; L51 once the jets follow |
| mantle 15 mm farther back | 0.23856 | −58.23, 1.85, 15.08 | 0.641%, 0.0780 | same | reference L18 only |
| arms 202 → 222 | 0.24344 | −45.20, 2.14, 14.78 | 0.628%, 0.0796 | 114.4 / 2.81 / 2.20 | reference L18, swim L39, hydrodynamics L29, marine_plant L166 |
| arms 10 → 11 thick | 0.24890 | −44.46, 2.14, 14.45 | 0.614%, 0.0814 | 113.3 / 3.96 / 2.60 | swim L39, hydrodynamics L29; L51 once the jets follow |
| curl 0.065 → 0.050 | 0.23856 | −46.38, 1.79, 15.08 | same | same | hydrodynamics L29 |
| four mirrored pairs of arms | 0.23856 | −48.78, 0.00, 15.08 | same | 101.7 / 2.10 / 2.42 | reference L18, hydrodynamics L29 |

Constant trim thrust for 10 s with the present jet lines left in place: tilt 0.02° (present body), 1.9° (rigid fins), 3.5° (deeper), 3.8° (longer
arms), 6.3° (thicker arms), 10.2° (mirrored arms), 11.8° (45 × 45), 13.7° (longer mantle), 22.5° (mantle 15 mm back). After `setjets.py`: 0.02° again.

## 9. My scripts, and what I did not check

In `$S`, each run as `$P $S/NAME REPO …`; they write only where stated: `measure.py`, `measure_skin.py`, `measure_volume.py [GRID_MM] [REPO]`,
`joints.py` (table of 1.3), `plant.py REPO OUT.json` (fingerprint, mass, drag lines), `jets.py`, `setjets.py REPO [--write]`, `topspeed.py`,
`trim.py`, `tow.py` (the two pinned lifts), `edge.py` (rounding edges), `doc_numbers.py`, `sens.py`, `look.py REPO OUT.png`, `repro.py REPO OUT`,
`runtests.sh REPO LOG ARGS`, and `apply.py`, `variant.sh`, `rehearse.py CLONE a|b`, `rehearse_drawn.py`, `rehearse_web.py`, which refuse to work outside my scratch folder.

Not checked:

- **The evidence itself.** Whether the numbers taken from the paper are right, whether 112 mm includes the head, and whether the animal had fins.
  The researchers' folder was still being filled; I used its first numbers only for the rehearsal in 7(d).
- The test suite on Python 3.11 and 3.13 and on another CPU; the full suite in one run; the plant, catalog and digest checks (times from the earlier map).
- `npm run build` as one command, its `cf build` part, the accessibility tests (`npm run test:a11y`), and the three `deploy` test files named in section 5.
- A long training run with any changed body. Only a 5,120-step smoke run of the present one, and a reload with drawn fins.
- How fins with the researchers' outline should be shaped in detail. My trial shapes are rough tubes.
- The published detail and comparison pictures could not be reproduced: their camera settings are not in the repository.
