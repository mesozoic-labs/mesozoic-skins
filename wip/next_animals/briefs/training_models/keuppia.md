# Keuppia levante: the correction and its decisions

S = /tmp/claude-0/s/175075497205/scratchpad. Map: S/maps/keuppia/MAP.md ("the map"). Evidence: S/evidence/keuppia (BRIEF.md, evidence.json, MODEL_COMPARISON.md: "the evidence"; `fossils.json`, `surface.json`, `movement.json`
behind them hold the tables). K = examples/keuppia_levante. If a number here differs from evidence.json, evidence.json wins and you say so in your report.

## What is known

One flattened fossil, the holotype MSNM i26320a, shows the whole outline of the animal: mantle, eight arms, eyes, ink sac and shell blades. A second one, LI2011, shows arms with their two rows of suckers in ultraviolet light. Lengths in the plane of the stone can be measured on them. Thickness, the shape of the living body, weight, colors, the web and any fins are not preserved: they are estimated from living octopuses, or chosen. The texts must keep saying that.

## What the evidence says about the present model

The evidence puts the mouth at x = 0 and the mantle tip at x = -128, arms toward +x, millimeters. The model shows an octopus that sits with its mouth down and its arms spread flat, so **the mouth is the middle of the crown ring, (-14, 0, 0) in the crown frame, under the eyes, and the head is bent down over it.**

| proportion | now | evidence [range] | verdict |
|---|---|---|---|
| mantle tip to the eyes | 97.5 mm | 112.3 (measured) | 15 mm too short: the published 112 mm end at the eyes, the model lets them end in front of the head |
| mantle tip to the mouth | 100 mm (to the middle of the ring) | 128 (measured) | too short |
| arm from the mouth | 219.5 mm (202 from the first hinge + 17.5; the straight arm 216) | 188 [180-195] (measured) | too long: the published 202 mm count from about the eyes |
| body width | 63 mm | 50 [43-63] | 63 is the width of the crushed fossil, used as the width of a living body |
| body depth | 50 mm | 42 [36-53] | too deep for its width |
| volume of mantle and head | 184.7 cm3 | 141.5 | follows |
| arms round the mouth | 0, 58, 86, 116, 150, -105, -65, -31 degrees: one on the midline, four left, three right | four mirrored pairs (measured); 22.5, 67.5, 112.5, 157.5 (chosen) | wrong |
| arm thickness from the base (0, .25, .45, .75, .95 of the length) | 10.0, 7.8, 6.0, 3.3, 1.5 mm; drawn 13 at the base | 9.4, 8.5, 6.0, 3.6, 1.6 | fine; follows the length |
| suckers | 51 aligned pairs on each arm, 4.9 mm at the base, 3.0 at 90 mm from the mouth, spacing 5.1 there | 98 [66-141] in each row, largest 4.94 mm at 19 mm from the mouth, 2.05 at 90 mm, spacing 1.2 diameters, rows shifted by 0.33 of the spacing [0.08-0.5] | too few, too large on the outer half |
| eye opening; pupil | 10 x 5.4 mm; 8.2 x 1.4 | 10.5 x 8 [6-10 high]; a bar 7.2 [6-9] x 1.2 to 2.3 | opening too low |
| web, fins | none | no trace of a web, no outline of a fin in any fossil; small fins are an inference (about 6 to 4 for them) | leaving them out is as defensible as showing them: they stay out |
| mass that moves in the water | 0.239 kg | 0.204 [0.13-0.29] (0.170 on a scale and 33 cm3 of water in the mantle) | inside; becomes 0.186 |
| total length, stretched out | 316 mm | 316 | right by chance: body too short, arms too long |

## Decisions (final unless a measurement shows that one is impossible)

1. **Body:** one ellipsoid with semi-axes **64 x 25 x 21 mm centered at (-64, 0, 15)** in the crown frame, `mantle_rear` at (-128, 0, 15). Its rear end lies 112.3 mm behind the eyes (which stand at x -15.7), its belly stays at -6 mm, and its axis runs 15 mm above the mouth, as the eyes stand 15.6 mm from it. Volume 140.7 cm3 against 141.5 in the evidence.
2. **Arms:** `ARM_LENGTH` **0.172**. The first hinges lie on the ring (semi-axes 14 x 18 mm, kept), 14.7 mm (pairs I and IV) and 17.5 mm (II and III) from the mouth, so the arms measure 186.7 and 189.5 mm from it, 188 on average. MODEL_COMPARISON.md proposes 0.188 from the first hinge, with the mouth at the start of arm0. That is not taken: the arm bases stand round the mouth, and
   on the fossil the arms were measured from the mouth, so arms of 0.188 behind a ring of 14 to 18 mm would again be 7 percent too long. `ROOT_RADIUS` 0.005, the straight taper 0.90, `LINKS` 10 and `ACTIVE_LINKS` 8 stay.
   Run `edge.py` for the rounding trap (map trap 22) and use 0.1715 or 0.1725 if it bites.
3. **Four mirrored pairs, none on the midline:** ring angles of arm0 ... arm7 = +22.5, +67.5, +112.5, +157.5, -157.5, -112.5, -67.5, -22.5 degrees (left I, II, III, IV, right IV, III, II, I, as octopus workers count). Names, order, joints, motors and observations stay. arm0 keeps its job as the straight arm with the tendons and points along +x, although its root now lies a little left of
   the midline (y about 6.9 mm): say so. The resting curls of the passive arms are mirrored left and right (arm0 is the exception), so that the center of mass comes to the midline (map 7d has a rehearsal). Neighboring arms overlap at the base today by up to 1.9 mm: not more than that afterwards.
4. **Total length:** 316 mm along the animal (112.3 to the eyes, 15.7 to the mouth, 188 of arm). From the mantle's rear to the tip of arm0 along x it is only about 300 mm, because the head is bent down. The README, the tests (`test_keuppia_reference.py:17-18`) and the website say which of the two they mean. "31.6 cm" stays as the length of the animal stretched out.
5. **One table:** outline of the body, arm lengths, taper, eyes and funnel come from one table at the top of one file, read by `build.py` and `surface.py`, so that drawing and physics cannot drift apart again (map 0, point 8).
6. **Drawn parts are skins, never geoms** (map 0, point 4): body with its head and eyes from the evidence's stations, bent over the mouth without a neck (the table `BODY_SECTIONS` in MODEL_COMPARISON.md fits decision 1 and is a good start); eyes at about (-15.6, +-13, 23) with an opening of 10.5 x 8 mm, a level bar pupil a little wider at its ends, no horn and no brow ridge; the funnel stays beside the head, as a sitting octopus may hold it, and moves with the head (the comment in surface.py:184 says left, it is the animal's right);
   about 95 suckers in each of the two rows, sizes from the table `CUPS`, spacing 1.2 diameters, rows shifted by a third of the spacing, few facets for the small ones so that `model.xml` stays below about 10 MB (8.2 now). **No web and no fins:** nothing in the fossils shows them. The review says that they can be added later as skins without touching the physics, and that the sculpture in mesozoic-skins shows small fins as a labelled, removable inference.
7. **Physics that follows. Joint stiffness and damping scale with 20.2 mm over the length of a link** (x 1.174 at 172 mm): the law in build.py:56, 65 was written for one piece of arm 20.2 mm long, and the same tissue in a shorter piece bends through a smaller angle. The pulls of the dry trial (0.32 and 0.15 N, validate.py:22-26) scale with the same ratio, so that the arm curls
   through the same angles as before. The coordinator rehearsed both (S/labs/rehearsal/keuppia: `try_dry.py`, `pulls.py`, `run.sh`, picture `both.png`): without the rule the arm of 172 mm comes back only within 11.4 mm and fails the trial, with it within 1.7 mm, tip displacement 123.6 mm, shortening 2.93 mm. Write the rule into the code, not a new pair of numbers. `TENDON_N` of the swimmer stays:
   its straight arm then curls about 15 percent less for the same pull; measure that and state it.
   Also: the three jet lines by the rule of OPEN_WATER.md:54-58 (`setjets.py`), the 40 mm rule for `jet_lateral`, the trim command in proportion to the mass, the command speeds below about 80 percent of the speed at which the forward drag equals the jet. Keep `JET_N`, `TENDON_N`, `NET_WEIGHT_FRACTION`, joint ranges and densities. The rehearsal gave 0.1862 kg, center of mass (-52.7, -0.6, 11.6) mm (the straight arm0 pulls it 0.6 mm to the right), jet lines (-18, -1.9, 9.6), (-5, 0, 6.06), (-52.66, -0.63, 0), tilt 0.01 degree after 10 s of trim, forward drag equal to the jet at 0.0541 m/s (0.04 is 74 percent of it), no value on a rounding edge, no overlap between arms at rest (six today).
8. **Left out on purpose, named as open points** in docs/KNOWN_ISSUES.md and the review: positive `jet_forward` moves the animal arms first, living octopuses jet mantle first; the drag is about ten times what the evidence gives for a trailing octopus; the weight in water (0.05 percent) is far below the 1 percent or more of a living one; the arms are flat in one plane. None of these is a proportion. Do not change them here.
9. **Numbers:** no plant revision exists for this example; `validation.json` and the fingerprint are its record. The new fingerprint refuses every checkpoint of the old body: say that in the README and the changelog. Decision **D-D90** (Stegosaurus takes D-D89 in the same week).
10. **Tests:** the pinned values that a physics change moves (map 3.1), each with the reason. A new environments/shared/tests/test_keuppia_proportions.py: every proportion of the table with range and source, mirror symmetry, no arm on the midline, drawn body against the ellipsoid with a stated tolerance, jet lines and trim against the rules that they follow (nothing checks them today), suckers in two rows with their sizes,
    `validation.json` equal to a fresh run.
11. **Pictures:** every picture gets a script: `examples/keuppia_levante/render_review.py` after the pattern of examples/nanaimoteuthis_haggarti and examples/triceratops_horridus. `docs/media/keuppia_levante-comparison.webp` is hand-made from an old commit: replace it with one that a script draws, or say what it shows.

## Acceptance (the body)

* Dry trial (`validate`): tip moves more than 50 mm, tendon shortens more than 0.5 mm, the tip comes back within 10 mm with a margin like today's (1.3 mm). The limits stay.
* Swimmer: hover, trim within 0.1 degree over 10 s, lift and nozzle study (`validate_jet`), steering and holding screens as good as before by the map's scripts (`trim.py`, `topspeed.py`, `sens.py`, `tow.py`). Old and new beside each other in one table.
* The straight arm has room: no arm passes through a neighbor by more than today.
* Pictures from above, the side, the front and close to the head beside the evidence's outline.
* All tests that the map lists pass, and every test that imports the model.

## Stages

1. **Body:** build.py, the outline table, swim.py, validate_jet.py, tests that pin physics, the parts of the new proportions test that concern physics. Commit.
2. **Skins:** surface.py: body with head, eyes, funnel, suckers; the rest of the proportions test; pictures. Commit.
3. Reviews and corrections of the body. The coordinator looks at it.
4. **Record, pictures, texts, website:** validation.json, arm.gif, README, OPEN_WATER.md, SWIMMING.md, KNOWN_ISSUES.md, plan and review notes, docs/hardware/README.md:59, changelog in three places, decision row, review docs/reviews/KEUPPIA_PROPORTIONS_2026_12.md with figures in docs/reviews/keuppia_levante_2026_12/, docs/README.md, website (map 3.3: animal page, fossil page,
   aquatic-models, GLB with dimensions, card, turntables, gif, SOURCES.md, tests). Commit in both trees.
5. Independent reviews, corrections, final check.
