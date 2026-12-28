# What the reviews of the first three animals taught us (for Stegosaurus stenops and Keuppia levante)

## Before sculpting
- Joint spacing is never the whole length of a bone. Work out joint centers from articulated specimens or from scans.
- Check a printed table against the photographs and drawings of the same paper (Velociraptor: the table was wrong).
- Say for every number: measured (source opened, gives the number), estimated or chosen. List what could not be opened.
- Fix the joint places once and use the same ones in the training model of the main repo, also in the tail.
- A sculptor gets the evidence as numbers per part. A second, independent reader checks numbers, sources and evidence words
  BEFORE the paint starts. Corrections of wording during the paint cost a round each.
- Check early how far head, frill, plates, wings or arms can move without going through the body. Plates of the
  Stegosaurus: tail and back joints must not drive plates into each other or into the skin.

## Shape
- Gaps between toes and fingers need a real cleft of at least 2 mm (small animal) that the mesh keeps. A web between
  toes tears open when they move.
- Muscles must be visible as volumes, not only as folds. Compare with a rhinoceros, an elephant, an ostrich.
- Folds: closer and finer than one thinks. Too wide folds make an animal look small and its skin look like cloth. Let them come
  in patches, never evenly over the whole body ("combed").

## Paint
- Streaks and bands have to follow the form. Streaks that run on their own look brushed (satin, wood).
- Compare every painted tone with the evidence by AREA, not by triangle count: L*, chroma and hue.
- Look at each tone in the light of the scene: brown can turn olive in water light, pink can turn orange.
- Write which edge is "front" and which is "rear" once and use one word for it. The octopus got its dark fin seam on the wrong
  edge because the evidence used "rear" for both.
- No scars, marks or scratches without a source.
- Eyes: no even ticks, no hard rings. One small reflection. Hide large lamps from mirror rays.
- Put the shading of small relief into the MuJoCo image, because MuJoCo and the website show no bumps.
- Do not cut the texture along a rounded rim. Move the cut 45 mm (large animal) onto the hidden side.
- Texel density: the hidden parts may be coarser, but the report has to say so.

## Joints, weights and movement
- Weights are smooth functions of the place. Look for jumps: move every point by 0.05 mm and see where the weights change.
- Test depth of collisions by the deepest point (winding number), not by the first hit.
- Left and right limbs in range_of_motion as mirror images AND each side by itself. Check pairs of limbs inward at the same time.
- The hip over the standing leg is the HIGHER one in elephants (Hutchinson 2006, figure 8A).
- Feet of heavy animals land nearly flat, before they carry the full load, and slow down before they touch.
- A walk is a pendulum: slowest at the highest point. Compute correlation of speed and height, and the energy recovered.
- Nod: head and neck go DOWN while one hand carries, up while both do (Loscher 2016). The tail follows, late and damped.
- Strides must differ a little (tempo, prints, body), or the loop looks copied.
- Birds hold the head still in space during single support, by neck joints and not by lifting it.
- Masses: do not weigh horn, frill, plates and skin as solid bone. Plates of the Stegosaurus are thin and porous.
- One tested block of values beats three lists of proposals: let one checker merge them.

## Working method
- One sculptor and one rigger per animal, working at the same time on frozen shapes. Critics who have not seen the animal, then
  one checker who tests and merges.
- Combine the review of the final shape with the review of the paint.
- 60 frames a second only for small, quick animals. The kit keeps half a second per joint at any rate.
- Write the guide with placeholders while the animal is still being built, and fill them at the end from the logs.
- Machine: 4 cores, 13.6 GB for all programs together. Big jobs only through the queue. A Blender picture takes 5 to 20 minutes when
  others compute.
- Never reword a comment in a file whose fingerprint a test keeps (main repo: test_assemble_recovery_profile.py).

## From the last reviews of the first three (24 December, afternoon)
- Painted seams between scales: darkest 2 % at 0.55 to 0.70 of the tone of the scale in the MuJoCo image, not lower. An even dark net reads as a
  stone wall. Break it: soft lumps and wrinkles that run on across scale borders, seams of changing strength. Folds, shoulder and hip
  have to stay the strongest lines on the animal.
- Many small raised cones, plates or caps: no drawn star or rim around each. Put them into the relief and let the light do it.
- Horn: long fine fibers and worn edges, no pale chips.
- Limit color by its largest channel and keep the hue. A limit per channel turns bright cream green and white.
- Down and hair: contrast between neighbors at most 3 to 4 L*. Splits and gaps never finer than one pixel of the image.
- Leave out triangles that poke through a neighbor. Count such holes from many directions in check.py.
- Eyelids: fold and rim must survive the paint. Everybody looks there first.
- Colors that touch (skin and feather, frill and neck) meet over a noisy border, never along a straight or smooth line.
- Test the first Blender pictures of the whole scene early: flakes, plants or dust in front of the animal, flares, pale patches.
- shadowsize 8192 draws black specks on thin overlapping layers. 4096 does not.
- make.py sets OPENBLAS_NUM_THREADS=1 before NumPy is imported. Without it a walk took 30 minutes instead of 38 s.
- Prints in the ground: tools/sculptkit/tracks.py. The stage gives press(), and before() if the standing prints have to go.
- Octopus (Keuppia): start from the Nanaimoteuthis scripts (arms, web, suckers, charts, swim.py). Keuppia is an incirrate octopus with an internal
  shell (gladius) and no fins as far as known: check this in the sources first.
- Time plan per animal: evidence 1 to 2 hours, clay to accepted form 5 to 8 hours with two reviews, paint 4 to 6 hours with one review, joints and
  movement 4 to 6 hours at the same time as the paint, last build with exports and checks 2 hours.

## Shared code worth moving when the next animal needs it (24 December, 16:20)

- `Frame`, `Laid`, `laid` and `angles` (triceratops_horridus/sculpt/frames.py): a part of the body described in its own upright frame. The Velociraptor's `Frame` in adult.py does a part of the same (`axes` = `rows`, `local` = `back`). Move the Triceratops's version into the kit when the Stegosaurus needs it.
- A turn about any axis: octopus `skeleton._turn`, Triceratops `skeleton.turned`. `rig.turn` knows only "x", "y", "z". Joining them moves numbers in the last digit, so do it only before a new build.
- Compare .blend files with `S/steps/same_blend.py OLD NEW` after a clean-up: it looks at every mesh, picture, material, action and setting (1.4 GB, 25 s).

- Web model, sides of the triangles (24 December, 16:55): with front sides only, the closed skins (T. rex, Triceratops, octopus) look the same from 35
  places and lose their dark specks; the thinned feathers of the Velociraptor need both sides (the background shows through). Test: `S/verify/sides/sides.cjs`.
- `check_web.cjs` has a near plane of 0.001 m, which draws scribbles near thin arm tips. 0.001 of the animal's length is enough.

## From the final builds (24 December, evening)
- Mesh names in lower case from the start, and the same name for mesh, image, material and array ("hooves", not "claws").
- One shared `steps.py` in the kit runs the steps of make.py (`steps.run(__doc__, STEPS, PAINTED)`). Use it from the first day, also in check.py and clay.py.
- Clean-ups of the scripts come BEFORE the last pictures and exports. Every later change costs a rebuild test (12 min Velociraptor, 20 octopus, 45 Triceratops).
- check.py: keep apart what adult.json asks for and what the finished mesh shows. A comparison of a number with itself proves nothing.
- A repair must not count its own success from the same places that it used. Count holes from other directions.
- Soft shade between layers (feathers, plates, web): one rule for both sides of a part, or the opened wing shows a dark patch.
- Feathers that cut through each other at an edge are still there (84 spots of 5 mm2 or more). Leaving out triangles does not help. Move points in the layers.
- Skin packs up to 85 MB are fine. A .blend stays under 100 MB.
- Two programs of more than 3.5 GB at the same time get killed. roomy.sh with NEED_MB = peak + 500.
- Do not add demo_skin/ and .blend to Git before the last build: each version stays in Git LFS for good.
- Every number in a guide has a place name in the draft ({WEIGHT}), and a script fills all of them from the finished files.
