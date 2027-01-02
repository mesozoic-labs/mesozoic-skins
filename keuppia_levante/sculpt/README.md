# How this Keuppia was made

**Only one known fossil shows the body and arms of this species in outline, and it is pressed flat.** It is MSNM i26320a
in the natural history museum of Milan, the holotype, on which the species is based. A second one, LI2011 in the Upper
Austrian state museum in Linz, shows only arms with two rows of suckers. The thickness of the body, its funnel (the tube
that lets water out), its web (the skin between the arms), its skin, color and movement are not known.

*Keuppia levante* was a small octopus, about 32 cm long with its arms laid straight. It lived about 95 million years ago
in the sea where Lebanon is today (Fuchs et al. 2009, press text of 2009). Its family is extinct. Fuchs 2020 places it
in the Incirrata, the group of all living octopuses without fins, whose early members, he writes, still had them.

**Whether this one had fins is not known.** In this project's judgment the odds are about 6 to 4 that it did. The small
fins of the model follow a younger relative and can be [left out](#leave-out-the-fins-or-hold-a-pose).

Two lengths are measured on the holotype, to about 3 percent. From the tip of the mantle, the sack that holds the
organs, to the mouth it is 128 mm, read off a photograph. From there to the arm tips it is about 188 mm, read off the
authors' drawing: the mean of four arms, whose thin ends they inferred. The sum, 316 mm, is an estimate. So is the
living width of 50 mm, worked out from the flattened sack. It is the slender end: 50 to 58 mm are equally defensible.

No published weight of a *Keuppia* was found. By its volume this sculpture would weigh **about 170 grams** (95 to 245),
or about 204 with the water in its mantle. In [mesozoic-labs](https://github.com/mesozoic-labs/mesozoic-labs), the
training model, a simpler body that swims in a simulation, weighs **186 grams**. Its mantle and head are solid, so the
water in them counts. Its suckers are only drawn and weigh nothing, and it has no web and no fins.

What is known stands under [Evidence](#evidence), what had to be assumed and the reason for it under
[Assumptions, and why](#assumptions-and-why), and every work that was used under [References](#references).

## Build it

Set up as the [front page](../../README.md#build-the-large-files) says. Then, from the root of the repository:

```bash
SCULPT=keuppia_levante/sculpt OUT=build/keuppia_levante
venv/bin/python $SCULPT/make.py form $OUT     # sculpt the shape and measure it: form.npz
venv/bin/python $SCULPT/make.py rig $OUT      # joints, swimming, a sweep through all joints: rig.npz, swim.npz
venv/bin/python $SCULPT/make.py skin $OUT     # lay the skin out flat and paint it: skin.npz, textures/
venv/bin/python $SCULPT/make.py blend $OUT    # skin, joints, water and lamps in one file: animal.blend
```

This takes about 14 minutes on four cores and up to 2.5 GB of memory. The animal has 446,000 triangles, half of
them in its suckers. Each build overwrites `animal.blend`, so keep a file that you painted by hand under another name.
After the [export](../../README.md#export) of the skin,
`venv/bin/python $SCULPT/make.py model $OUT keuppia_levante/demo_skin` rewrites `adult.xml` and `swim.npz`.

Sizes, colors and movement stand in `adult.json`, each with its basis and source. Change them there and run all steps
again. For colors and wrinkles, `skin` and `blend` are enough, for joints and movement `rig` and `blend`.
`size.mantle_width` alone sets how wide and high the mantle is. The fins move out with it, but not their joints: move
those in `joints.fin`. The length of the arms stands in `arms.lengths`, not in `size.arm_length`, the shape of the body
in `body.stations` and, for the last 14 mm of the mantle, in `ROUND_END` in `body.py`, the poses in `movement.poses`.
`check.py` has numbers of its own, so it also reports what you changed on purpose. After a try with `--size`, run `skin`
in full before `blend`. To judge a step or try something out:

```bash
venv/bin/python $SCULPT/clay.py $OUT/form.npz sheet.png clay                        # all sides, or: inside (the organs)
venv/bin/python $SCULPT/clay.py $OUT/form.npz look.png eye crown --size 1200x800    # single views, names in clay.py
venv/bin/python $SCULPT/check.py $OUT                                               # sizes beside the evidence
venv/bin/python $SCULPT/painted.py $OUT                                             # the same for the paint
venv/bin/python $SCULPT/make.py skin $OUT --size 0.5 --only arms                    # a quick try, or: body, fins
```

| File | What it holds |
| --- | --- |
| `adult.json`, `adult.py` | The numbers with their sources, and the code that reads them |
| `skeleton.py`, `rigging.py`, `swim.py` | The middle lines of body and arms and the places of the joints. How far they turn, what each part weighs and how the skin follows. The swimming movement, the poses and the cameras in MuJoCo |
| `body.py`, `funnel.py`, `eyes.py`, `fins.py` | Mantle and head with the free edge of the mantle and the ring of skin around each eye, which can close like a lid. The funnel. The eyeballs. The two fins |
| `crown.py`, `arms.py`, `suckers.py`, `lathe.py` | The bases of the arms with web and mouth between them. The free arms. Where the 1,568 suckers stand, and their round shapes |
| `animal.py`, `mending.py`, `inside.py` | Join body and arms to one closed skin, and take tiny tunnels and slivers out of it. Shell blades, organs and joints, only for a look through the skin |
| `charts.py`, `packing.py`, `flow.py`, `skin.py`, `cells.py`, `details.py`, `stage.py`, `sand.py` | Cut the skin into flat pieces and fit them into two images. Say which way its folds run, and paint it with its color cells. Small images for suckers and eyes. Materials, water, lamps and cameras. The sand under the resting pose |
| `make.py`, `clay.py`, `check.py`, `painted.py` | The commands above |
| [`tools/sculptkit/`](../../tools/sculptkit/README.md) | The tools that all animals here except the T. rex share, with some [for soft animals of the sea](../../tools/sculptkit/README.md#soft-animals-of-the-sea) |

## Leave out the fins or hold a pose

The skin beneath the fins is whole. In the [environment for MuJoCo](../../README.md#watch-an-animal-in-mujoco):

```bash
python keuppia_levante/view.py --without-fins     # swim without fins
python keuppia_levante/view.py --still resting    # hold a pose, or: gliding, crawling, umbrella, defending
python keuppia_levante/view.py --film pose.png --still resting --camera ground    # a picture of it, or of: crawling
python keuppia_levante/view.py --film pose.png --still umbrella --camera far      # with arms spread wide, or: defending
```

To hide the fins in Blender, click the eye icon and the camera icon of `fins` in the Skin collection. Show them again
before you export the skin, because the exporter stops at a hidden mesh. Besides the swimming (324 frames) and the sweep
through all joints, the rig has a third animation, `poses`, with one pose on each of its five frames: gliding, resting,
crawling, umbrella, defending. `camera_whole` renders at first and swims along. Move it back a little for the last two.
Only `camera_resting` sees resting and crawling, the second not quite whole, and only with it does the sand appear. Each
camera has its own lamps, which the viewport shows after the next change of frame. The
[front page](../../README.md#render-an-animal-in-blender) says how to change camera and animation. If you turn joints by
hand, some must move together, or the skin goes through itself: see the note of `movement.limits` in `adult.json`.
`body`, `arms`, `fins` and `eyes` have [two color images](../../README.md#change-a-skin): paint a change into both. Keep
the two vertex groups of `eyes`. Weights that the [export](../../README.md#export) fills in come from the skin around
them, so the eyes would only follow the head.

## Evidence

**Measured** means that a source was opened and gives the number, or that it was read off a published picture with its
own scale. **Estimated** means scaled, computed, taken from relatives, or known only second-hand, from somebody else's
quotation. **Chosen** means that no fossil decides it. What was chosen, and why, is listed
[further down](#assumptions-and-why). What "can be defended" was worked out here and is not published.

| Feature | This animal | Basis |
| --- | --- | --- |
| Length | 316 mm with the arms laid straight. The body is 128 mm long from the mantle tip to the mouth, and 112 mm to the middle between the eyes | The sum is estimated, 305 to 327 mm can be defended. The body is measured on the photograph of the holotype in Fuchs 2020. Its scale is set so that the mantle has its published size of 112 by 63 mm, known only second-hand. By the ruler beside the fossil the two lengths would be 125 and 110 mm |
| Arms | 188 mm long from the mouth on average | Measured on the drawing of Fuchs et al. 2009, laid over that photograph. Four arms reach a tip there, 180 to 194 mm from the mouth and 187 on average, but their last 3 to 63 mm are dotted: the authors inferred them. All four are left arms, and one of them may be cut off at the edge of the slab. Two right arms end in a curl at 159 and 168 mm and are left out of the mean. Fuchs et al. 2009 give about 202 mm (second-hand). They seem to count from the eyes: from there their drawing gives 203 |
| Body width | 50 mm | Estimated. The mantle is pressed to 63 mm, and a round sack gets wider when it is pressed. If it was pressed completely flat, it was 43 mm wide in life, and 63 if it did not widen at all. A wild *Octopus vulgaris* filmed as it swam would be 60 to 66 mm wide at this length, and 51 at the end of a jet (Amodio et al. 2021) |
| No neck | The head runs into the body without a collar or a narrow neck | Measured. The narrowest place of the outline is 0.7 times as wide as the widest, and head and mantle are grown together on the back (Donovan and Fuchs 2016) |
| Head and eyes | The head is 37 mm wide, 42 mm over the eyes. Eyeballs of 15 mm look sideways. By day the pupil is a level bar, wider at both ends | Estimated. The fossil shows both eyes as pressed capsules 14 and 16 mm long, and a head pressed to 43 mm. The skin around the eye and the pupil follow *Octopus vulgaris* (Hanke and Kelber 2020, Soto et al. 2020) |
| Arm thickness | 9 mm near the mouth, 6 mm after 85 mm, 3 mm after 160 mm, then a thread | Estimated. The pressed arms are 8.6 mm wide near the mouth. The nearly round section follows a measured arm of *Abdopus aculeatus* (West and Wardill 2025), its outline *Octopus bimaculoides* (Olson et al. 2025), its thin tip *Octopus vulgaris* (Imperadore et al. 2022) |
| Suckers | Two rows, one shifted against the other by a third of the spacing. Each sucker is a shallow cup with a dark hole. It sits on a short, broad foot, not on a thin stalk as in squids, and has no horny ring | The two rows are measured on LI2011 (Fuchs et al. 2021). The shift is estimated, see [below](#where-the-sources-disagree). No ring is known from the fossils (Donovan and Fuchs 2016). The shape is estimated from *Octopus vulgaris* (Tramacere et al. 2013), the width of its rim also from Kier and Smith 1990. In the fossil octopus *Palaeoctopus newboldi* some stand as high as they are wide (Woodward 1896) |
| Size and number of suckers | 196 on each arm. The largest, 19 mm from the mouth, are 4.9 mm wide. Halfway out they are 2 mm wide, near the tip less than 1 mm | Estimated, the sizes to within about 30 percent. They lie on one curve through the published 5 mm (second-hand), arcs of 4.2 mm on the holotype and disks of 3.0 mm on LI2011. The number follows from size and spacing, and 132 to 282 can be defended. Living octopuses have 103 to 302 on an arm (Amor et al. 2014, Gonzalez-Gomez et al. 2018, Zheng et al. 2022). These are small suckers. Even in *Callistoctopus xiaohongxu*, which has small ones too, the largest would be 6 to 8 mm wide at this mantle length (Zheng et al. 2022) |
| Inside | Two thin blades 16 mm long, the remains of a shell, with rayed crusts on them, ink sac, gills and the mass of the mouth. They are no part of the model: `clay.py` draws them | Measured on the holotype (Fuchs 2020, Donovan and Fuchs 2016, Fuchs et al. 2009). How they lie in the living body is estimated |
| Color cells | Fine dots, most of them 0.05 to 0.2 mm wide, about 45 on a square millimeter of the back. They are the red-brown and dark brown cells. The smaller yellow and orange ones are only in the color of the skin | Estimated from a grown *Octopus vulgaris*, which has about 230 of all colors on a square millimeter, up to 0.3 mm wide when open (Packard and Sanders 1971, quoted in Hadjisolomou et al. 2021). They keep this size at any size of the model: in a growing cuttlefish new ones appear between the old ones (Ukrow et al. 2025), so a larger octopus most likely has more of them, not larger ones |
| Weight | About 170 grams | Estimated. 196 cubic centimeters less 33 of water in the mantle, at 1.05 grams each. Most of the volume hangs on how wide and high the body was. The formulas printed for four living species give 285 to 618 grams for a mantle this long (Onsoy and Salman 2022), in this project's judgment mostly because their arms are longer and thicker. A slim *Callistoctopus xiaohongxu* enlarged to this length would weigh only about 95 grams (Zheng et al. 2022), the low end of the range |
| Swimming | Mantle first, by pressing water out of the funnel: four jets in 5.4 seconds, 0.12 m/s | Estimated. Squeeze and speed come from a film of a wild *Octopus vulgaris* (Amodio et al. 2021), the rhythm from that film and from one of a larger animal (Fernandez et al. 2025), all scaled to this size. Both animals were fleeing from people. The mantle narrows by 11 to 15 percent in two thirds of each jet and fills again in the rest. 1.0 to 1.8 seconds for a jet and 0.08 to 0.19 m/s can be defended. Jets this gentle hold up only about 1 percent of the animal's weight. That is the light end, since squid flesh in water weighs 0.9 to 5.4 percent of its weight in air (Becker and Warren 2015). A heavier animal would have had to jet harder or sink between bouts |
| Arms in motion | They trail in two loose halves and open like a fan while the mantle fills, from 11 to 27 degrees between the outermost arms, seen from above | Estimated from the film of Fernandez et al. 2025: 8 to 15 degrees in the squeeze and 21 to 30 after it, in the picture from behind |

### Where the sources disagree

| Question | What the sources say | This model |
| --- | --- | --- |
| Did it have fins? | For: rayed crusts beside the shell blades of both named species, *Keuppia levante* and *Keuppia hyperbolaris*, are read as the cartilage at the base of a fin (abstract of Fuchs et al. 2009, Donovan and Fuchs 2016). Fuchs 2020 gives the family fins, and *Palaeoctopus* has them. Against: no *Keuppia* shows the outline of a fin, and on the photograph of the holotype the rock beside the left shell blade is undamaged and empty. Donovan and Fuchs 2016 write that fins are "assumed" in *Keuppia*. The abstract of 2009 puts the loss of fins before the age of these rocks, and in the press text of 2009 Fuchs himself said that the new fossils show "that they didn't have these structures". *Styletoctopus* has such crusts too (same abstract), but Fuchs 2020 places it in a family without fins. Wang et al. 2026 count *Keuppia* among the animals that lack fins | Small fins that can be left out |
| Do the two rows of suckers alternate? | Not by the text of Fuchs et al. 2009 (second-hand), and its drawing shifts them by only 0.08 to 0.21 of their spacing. Later works say yes: Donovan and Fuchs 2016 call the suckers of LI2011 alternating, Fuchs et al. 2021 see a zigzag, and on their photograph the shift is 0.31 and 0.34 | 0.33, because a photograph counts for more than a drawing. 0.08 to 0.5 can be defended |

### What could not be opened or checked

Of the original description, Fuchs et al. 2009, only the abstract and some figures could be opened. What is called
second-hand above comes from quotations of its text: check the original before you rely on it. The lengths were measured
anew on figures, so only their scale depends on it. Its text may change what is said here about fins, body and way of
life. Another large fossil, MSNM i26742, a *Keuppia* without a species name, is also known here only from quotations.
Fuchs et al. 2016, which most likely discusses the fins, and Becker and Warren 2015 were read only as abstracts. Maksoud
et al. 2025 is a preprint that other scientists had not checked when it was posted. No scan of a *Keuppia* was found.

## Assumptions, and why

No fossil decides these points. The ones that change the look or the size most come first, and most ranges in the last
column were worked out here and are not published. The estimates in the table above are assumptions too: that this
animal was built, and swam, like the living octopuses it was compared with.

| Assumed | Why | What would also fit |
| --- | --- | --- |
| **Fins:** two, 20 mm long on a root of 21 mm, 73 mm across both | Whether it had any is not known. In this project's judgment it is more likely than not, about 6 to 4. See [above](#where-the-sources-disagree). Outline and place follow *Palaeoctopus* (Woodward 1896), a relative from the same region, about 10 million years younger. They are made one and a half times as large, because this body is that much wider: pressed flat, 63 against 43 mm. Their thickness follows finned deep-sea octopuses (Vecchione and Young 1997), their round edge a bobtail squid (Sanchez et al. 2019) | No fins: they can be [left out](#leave-out-the-fins-or-hold-a-pose). Or fins 15 to 28 mm long |
| **Height of the body:** 42 mm, 0.84 of its width | The fossil is pressed flat and shows no height. A sack 50 mm wide and 42 mm high has the same girth as the pressed one, if that kept some of its thickness | 36 to 53 mm |
| **Color:** warm brown above, pale below with a faint silver sheen. Golden eyes in a yellow ring, with a dark bar toward the arms. Pale suckers | None is preserved. After two living octopuses with a smooth skin, *Callistoctopus xiaohongxu* (Zheng et al. 2022) and *Tremoctopus violaceus* of the open water (Jimenez-Badillo et al. 2021). The eyes follow *Octopus vulgaris* (Hanke and Kelber 2020), the funnel *Octopus bimaculoides* (Allen et al. 2014), rims, holes, stalks and dots of the suckers *Octopus conispadiceus* (Fuchs et al. 2021), the pale outer part of the fins a bobtail squid (Sanchez et al. 2019) | Not worked out |
| **Skin:** firm and smooth, with fine folds where the body bends | None is preserved. After the first two octopuses of the row above. Even octopuses that can raise warts smooth their skin when they swim (Roper and Hochberg 1988). That muscle is preserved speaks for a firm body (Donovan and Fuchs 2016) | Not worked out |
| **Pattern:** soft clouds and pale spots, bands on the arms, and how many color cells are dark and open | Chosen freely. They follow no animal | Not worked out |
| **Web:** short, 20 to 28 mm from the mouth to the middle of its edge, 0.35 to 1 mm thick | Compared with the arms it is as deep as the faint trace that may be a web in *Palaeoctopus* (Woodward 1896). On the holotype the arms part 24 to 43 mm from the mouth, with bare rock between them from there on. The edge of the web follows *Callistoctopus xiaohongxu* (Zheng et al. 2022). No thickness of the web of an octopus was found | 15 to 40 mm deep, 0.2 to 2 mm thick |
| **Way of moving:** it swims by jets, mantle first, and does not rely on its fins | Filmed octopuses swim this way (Huffard 2006, Amodio et al. 2021, Fernandez et al. 2025). The fossil has an ink sac and mantle muscle, which suits an animal that flees by jet. By a rough calculation its fins are much too small to carry it | Crawling, or closing all arms at once, as living octopuses do too. Here both are only poses |
| **Funnel and mantle opening:** the funnel reaches 21 mm beyond the edge of the mantle. Water flows in under this free edge, below and at the sides | After living octopuses (Zheng et al. 2022, Jimenez-Badillo et al. 2021, Allen et al. 2014). Fossils only show that the back is closed (Donovan and Fuchs 2016) | 13 to 34 mm of funnel. An opening 40 to 73 mm long instead of 54 |
| **Poses:** gliding, resting, crawling, an umbrella of arms and web, defending | After films of living octopuses. Resting: Pophale et al. 2023, Fernandez et al. 2025. Crawling: Katija et al. 2025, Levy and Hochner 2017, Huffard 2006. Umbrella: Kazakidi et al. 2015. Defending: Amodio et al. 2021. Which arm does what is chosen | Not worked out |
| **The place:** clear open water by day, about 30 m deep, 2.5 m above the ground, with lamps beside the camera. Pale lime sand under the resting pose | The fossils lie in the fine lime mud of small basins whose floor had no oxygen (Maksoud et al. 2025), so no octopus could rest there. The sand stands for the shallower shelf nearby. No opened source describes it, so its look is made up. The real sea has far fewer flecks that one can see: they make the water look alive | 2 to 5 m above the ground, in water 20 to 100 m deep |
| **Lengths of the arms:** the pairs, from the back to the belly, are 194, 187, 182 and 188 mm long | Close to the four arms of the fossil that reach a tip, each within 4 percent of their mean, so that they do not look copied | Not worked out |
| **Stand of the suckers:** 0.65 of their width high, leaning outward by 12 degrees | In *Octopus conispadiceus* it is at least 0.43 (Fuchs et al. 2021). Living ones lean by 25 to 40 degrees (Olson et al. 2025), but 12 keeps the rims as close together as in the fossil | 0.4 to 1.0 of their width |
| **Face:** lips 5 mm across, a smooth ring 1.5 mm wide around each eye, eyes that look 10 degrees up. No beak is shown | Living octopuses have two soft rings as lips, but no size was found. Their eyes lie at the sides of the head (Hanke and Kelber 2020) | Lips of 4 to 8 mm. Eyes level, or up to 20 degrees up |
| **Light in the flesh:** it spreads about twice as far as in the muscle of mammals (Jacques 2013) | No value for octopus flesh was found. It was taken to be clearer than that of mammals, because squid flesh turns opaque only as the animal dies (Kear et al. 1995). The web follows *Callistoctopus* (Zheng et al. 2022), the fins a bobtail squid (Sanchez et al. 2019) and a cuttlefish (Roper and Hochberg 1988) | Half to twice as far as here |
| **Weight of the flesh:** 1.05 grams per cubic centimeter, and 33 cubic centimeters of water in the mantle | The density comes from squid (Becker and Warren 2015), since no octopus was measured in an opened source. A mean jet needs 29 cubic centimeters of water, and some always stays | 1.03 to 1.08 grams, the range in squid |
| **Tilt, funnel and head:** in a jet the mantle points 9 to 11 degrees up, the funnel opens to 9 mm and the head is drawn in by 2 mm | After squids. One tilts by 6 to 10 degrees, and its funnel, enlarged to this size, would open to about 8 mm (Bartol et al. 2001). With 9, push and drag balance. The funnel opens and closes as in Choi et al. 2026, and the head moves as in Thompson and Kier 2001, but gently | 5 to 15 degrees up, 0 to 4 mm for the head |
| **Beat of the fins:** one with every jet, the soft tip a tenth of a beat late | Made to look right in water. When squids turn, one with small fins beats them about every other jet, one with large fins a little more than once in each (Ganley et al. 2023). The tip of a finned octopus trails by 0.06 of a beat (NOAA EX1703) | Up to 2.6 beats in each jet, as in a small squid with large fins that swims slowly (Bartol et al. 2018) |
| **Arms in motion:** which tips curl up, the slow drift, and the whole ring of arms turned by 11 degrees | Made to look right in water. In the film of Fernandez et al. 2025 one or two tips are hooked. Without the turn one would see through long slots between the arms | Not worked out |
| **How far the joints bend:** in `adult.json`, parts `joints.limits` and `movement.limits` | So far that the poses fit. The neck bends about as far as in a resting octopus (Pophale et al. 2023), the arms curl as tightly as in a filmed defense (Amodio et al. 2021). Living arms bend more in their outer two thirds than near the mouth (Kennedy et al. 2020) | A funnel that turns 130 degrees down and 90 to the side, instead of 96 and 60 |
| **Small things:** every difference between left and right, slow swings of the body, small bends of each arm, and how much one jet differs from the next | No two arms of a living octopus are alike, and nothing that floats holds quite still. The jets differ less than in films, because this animal is calm | Not worked out |

Nobody has seen this animal move. The loop never ends, but jetting soon leaves a living octopus short of oxygen (Huffard
2006).

## Data from others

No scan or picture by others is kept here, only numbers read off them, in `adult.json` and `check.py`. The main ones:

| In `adult.json` | Read from, and what was changed | Rights to the picture |
| --- | --- | --- |
| `size`, `body.stations`, `inside.blade`, `inside.crust`, `inside.ink_sac` | Fuchs 2020, fig. 31,2, photographs first printed in Fuchs et al. 2009; Donovan and Fuchs 2016, fig. 13c. Widths taken about 0.8 times, both sides made alike | © the publishers or authors, free to read |
| `arms.lengths`, `arms.stations`, `eye.ball`, `inside.gills`, `inside.mouth_mass` | Drawing in Fuchs et al. 2009, fig. 2, laid over that photograph | © the publisher or authors |
| `suckers.places`, sucker colors | Fuchs et al. 2021, figs. 1k and 1i. One smooth curve of sizes through these disks, the arcs on the holotype and the published 5 mm, the same on every arm | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |
| `fin.outline`, `fin.stations` | Woodward 1896, Plate VI: mean of both fins, made one and a half times as large. The thickness: Vecchione and Young 1997, fig. 4 | Public domain. The second © the publisher |
| `arms.section` | Drawn after Olson et al. 2025, fig. 1a, and West and Wardill 2025, fig. 2A, not traced: the back is half a circle, the sucker side flatter | [CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/) and CC BY 4.0 |
| `web.beside`, `mouth.dimple`, `eye.opening`, `eye.pupil`, the shape in `suckers`, most of `colors` | Zheng et al. 2022, figs. 2C and 5; Jimenez-Badillo et al. 2021; Hanke and Kelber 2020; Soto et al. 2020; Tramacere et al. 2013, figs. 2A and 4C; for the funnel Allen et al. 2014, fig. 9A. Scaled to this animal, some colors warmed or lightened | CC BY 4.0. Allen et al. 2014 © the publisher |
| `movement.jets`, `movement.way`, `movement.wide`, `movement.speed`, `movement.fan`, `movement.bundle`, `movement.gape`, `joints.gape`, the umbrella in `movement.poses` | Films that come with Amodio et al. 2021, Fernandez et al. 2025 and Pophale et al. 2023, read off single pictures and scaled. The swing of the speed is taken 0.7 times, and the curves between the readings are drawn by hand. The umbrella: Kazakidi et al. 2015, fig. 2d, the course of each arm fitted to the joints of this animal | CC BY 4.0. Kazakidi et al. 2015 © IEEE |

## References

A note says so if a work could not be read in full.

| Cited as | Work |
| --- | --- |
| Allen et al. 2014 | Allen JJ, Bell GRR, Kuzirian AM, Velankar SS, Hanlon RT. 2014. Comparative morphology of changeable skin papillae in octopus and cuttlefish. Journal of Morphology 275:371-390. [10.1002/jmor.20221](https://doi.org/10.1002/jmor.20221) |
| Amodio et al. 2021 | Amodio P, Josef N, Shashar N, Fiorito G. 2021. Bipedal locomotion in *Octopus vulgaris*: a complementary observation and some preliminary considerations. Ecology and Evolution 11:3679-3684. [10.1002/ece3.7328](https://doi.org/10.1002/ece3.7328) |
| Amor et al. 2014 | Amor MD, Norman MD, Cameron HE, Strugnell JM. 2014. Allopatric speciation within a cryptic species complex of Australasian octopuses. PLOS ONE 9:e98982. [10.1371/journal.pone.0098982](https://doi.org/10.1371/journal.pone.0098982) |
| Bartol et al. 2001 | Bartol IK, Patterson MR, Mann R. 2001. Swimming mechanics and behavior of the shallow-water brief squid *Lolliguncula brevis*. Journal of Experimental Biology 204:3655-3682. [10.1242/jeb.204.21.3655](https://doi.org/10.1242/jeb.204.21.3655) |
| Bartol et al. 2018 | Bartol IK, Krueger PS, York CA, Thompson JT. 2018. New approaches for assessing squid fin motions: coupling proper orthogonal decomposition with volumetric particle tracking velocimetry. Journal of Experimental Biology 221:jeb176750. [10.1242/jeb.176750](https://doi.org/10.1242/jeb.176750) |
| Becker and Warren 2015 | Becker KN, Warren JD. 2015. Material properties of Pacific hake, Humboldt squid, and two species of myctophids in the California Current. The Journal of the Acoustical Society of America 137:2522-2532. [10.1121/1.4919308](https://doi.org/10.1121/1.4919308). Abstract only |
| Choi et al. 2026 | Choi D, Singh P, Bergerson I, Kim M, Park J, Wallace HJ, Zhang K, Hsieh SY, Asberry AT, Uyeno TA, Gilly WF, Park H, Kang D, Bose C, Bhamla S. 2026. Squid funnels time their elastic recoil to amplify pulsed jets. arXiv, preprint. [10.48550/arXiv.2605.03239](https://doi.org/10.48550/arXiv.2605.03239) |
| Donovan and Fuchs 2016 | Donovan DT, Fuchs D. 2016. Part M, chapter 13: fossilized soft tissues in Coleoidea. Treatise Online 73:1-30. [10.17161/to.v0i0.5675](https://doi.org/10.17161/to.v0i0.5675) |
| Fernandez et al. 2025 | Fernández J, Gestoso I, Juijn H, Cabanellas-Reboredo M, Hernández-Urcera J. 2025. First records of wild octopus (*Octopus vulgaris*) preying on adult invasive blue crabs (*Callinectes sapidus*). Ecology and Evolution 15:e70989. [10.1002/ece3.70989](https://doi.org/10.1002/ece3.70989) |
| Fuchs 2020 | Fuchs D. 2020. Part M, chapter 23G: systematic descriptions: Octobrachia. Treatise Online 138:1-52. [10.17161/to.vi.14661](https://doi.org/10.17161/to.vi.14661) |
| Fuchs et al. 2009 | Fuchs D, Bracchi G, Weis R. 2009. New octopods (Cephalopoda: Coleoidea) from the Late Cretaceous (Upper Cenomanian) of Hâkel and Hâdjoula, Lebanon. Palaeontology 52:65-81. [10.1111/j.1475-4983.2008.00828.x](https://doi.org/10.1111/j.1475-4983.2008.00828.x). Only the abstract and some figures |
| Fuchs et al. 2016 | Fuchs D, Iba Y, Tischlinger H, Keupp H, Klug C. 2016. The locomotion system of Mesozoic Coleoidea (Cephalopoda) and its phylogenetic significance. Lethaia 49:433-454. [10.1111/let.12155](https://doi.org/10.1111/let.12155). Abstract only |
| Fuchs et al. 2021 | Fuchs D, Hoffmann R, Klug C. 2021. Evolutionary development of the cephalopod arm armature: a review. Swiss Journal of Palaeontology 140:27. [10.1186/s13358-021-00241-z](https://doi.org/10.1186/s13358-021-00241-z) |
| Ganley et al. 2023 | Ganley AM, Krueger PS, Bartol IK. 2023. Faster is not always better: turning performance trade-offs in the inshore squids *Doryteuthis pealeii* and *Illex illecebrosus*. Journal of Experimental Marine Biology and Ecology 565:151913. [10.1016/j.jembe.2023.151913](https://doi.org/10.1016/j.jembe.2023.151913) |
| Gonzalez-Gomez et al. 2018 | González-Gómez R, Barriga-Sosa IA, Pliego-Cárdenas R, Jiménez-Badillo L, Markaida U, Meiners-Mandujano C, Morillo-Velarde PS. 2018. An integrative taxonomic approach reveals *Octopus insularis* as the dominant species in the Veracruz Reef System (southwestern Gulf of Mexico). PeerJ 6:e6015. [10.7717/peerj.6015](https://doi.org/10.7717/peerj.6015) |
| Hadjisolomou et al. 2021 | Hadjisolomou SP, El-Haddad RW, Kloskowski K, Chavarga A, Abramov I. 2021. Quantifying the speed of chromatophore activity at the single-organ level in response to a visual startle stimulus in living, intact squid. Frontiers in Physiology 12:675252. [10.3389/fphys.2021.675252](https://doi.org/10.3389/fphys.2021.675252) |
| Hanke and Kelber 2020 | Hanke FD, Kelber A. 2020. The eye of the common octopus (*Octopus vulgaris*). Frontiers in Physiology 10:1637. [10.3389/fphys.2019.01637](https://doi.org/10.3389/fphys.2019.01637) |
| Huffard 2006 | Huffard CL. 2006. Locomotion by *Abdopus aculeatus* (Cephalopoda: Octopodidae): walking the line between primary and secondary defenses. Journal of Experimental Biology 209:3697-3707. [10.1242/jeb.02435](https://doi.org/10.1242/jeb.02435) |
| Imperadore et al. 2022 | Imperadore P, Galli R, Winterhalder MJ, Zumbusch A, Uckermann O. 2022. Imaging arm regeneration: label-free multiphoton microscopy to dissect the process in *Octopus vulgaris*. Frontiers in Cell and Developmental Biology 10:814746. [10.3389/fcell.2022.814746](https://doi.org/10.3389/fcell.2022.814746) |
| Jacques 2013 | Jacques SL. 2013. Optical properties of biological tissues: a review. Physics in Medicine and Biology 58:R37-R61. [10.1088/0031-9155/58/11/R37](https://doi.org/10.1088/0031-9155/58/11/R37) |
| Jimenez-Badillo et al. 2021 | Jiménez-Badillo ML, Meiners-Mandujano C, Galindo-Cortes G, Morillo-Velarde PS, González-Gómez R, Barriga-Sosa IA, Pliego-Cárdenas R. 2021. The first record of *Tremoctopus violaceus* sensu stricto Delle Chiaje, 1830 in southwestern Gulf of Mexico gives a hint of the taxonomic status of *Tremoctopus gracilis*. ZooKeys 1012:55-69. [10.3897/zookeys.1012.55718](https://doi.org/10.3897/zookeys.1012.55718) |
| Katija et al. 2025 | Katija K, Huffard CL, Roberts PLD, Daniels J, Erickson J, Klimov D, Ruhl HA, Sherman AD. 2025. In situ light-field imaging of octopus locomotion reveals simplified control. Nature 646:865-871. [10.1038/s41586-025-09379-z](https://doi.org/10.1038/s41586-025-09379-z) |
| Kazakidi et al. 2015 | Kazakidi A, Zabulis X, Tsakiris DP. 2015. Vision-based 3D motion reconstruction of octopus arm swimming and comparison with an 8-arm underwater robot. IEEE International Conference on Robotics and Automation 2015:1178-1183. [10.1109/icra.2015.7139340](https://doi.org/10.1109/icra.2015.7139340) |
| Kear et al. 1995 | Kear AJ, Briggs DEG, Donovan DT. 1995. Decay and fossilization of non-mineralized tissue in coleoid cephalopods. Palaeontology 38:105-131. [Scanned paper](https://archive.org/details/biostor-166106) |
| Kennedy et al. 2020 | Kennedy EBL, Buresch KC, Boinapally P, Hanlon RT. 2020. Octopus arms exhibit exceptional flexibility. Scientific Reports 10:20872. [10.1038/s41598-020-77873-7](https://doi.org/10.1038/s41598-020-77873-7) |
| Kier and Smith 1990 | Kier WM, Smith AM. 1990. The morphology and mechanics of octopus suckers. The Biological Bulletin 178:126-136. [10.2307/1541971](https://doi.org/10.2307/1541971) |
| Levy and Hochner 2017 | Levy G, Hochner B. 2017. Embodied organization of *Octopus vulgaris* morphology, vision, and locomotion. Frontiers in Physiology 8:164. [10.3389/fphys.2017.00164](https://doi.org/10.3389/fphys.2017.00164) |
| Maksoud et al. 2025 | Maksoud S, El Hossny T, Samankassou E, Cavin L, Abi Saad P, Azar D, Piuz A. 2025. Biostratigraphy and palaeoenvironments of the Upper Cretaceous fossil fish Konservat-Lagerstätten of Lebanon. Research Square, preprint. [10.21203/rs.3.rs-7269932/v1](https://doi.org/10.21203/rs.3.rs-7269932/v1) |
| NOAA EX1703 | NOAA Office of Ocean Exploration and Research, Discovering the Deep: Exploring Remote Pacific Marine Protected Areas (EX1703), dive 14, 22 March 2017: video of a *Grimpoteuthis* sp. near Winslow Reef. [Video](https://archive.oceanexplorer.noaa.gov/okeanos/explorations/ex1703/dailyupdates/media/video/dive14_octopus/octopus.html). Not opened for this animal. It was timed for the [*Nanaimoteuthis*](../../nanaimoteuthis_haggarti/sculpt/README.md) of this repository |
| Olson et al. 2025 | Olson CS, Moorjani A, Ragsdale CW. 2025. Molecular and morphological circuitry of the octopus sucker ganglion. Journal of Comparative Neurology 533:e70055. [10.1002/cne.70055](https://doi.org/10.1002/cne.70055) |
| Onsoy and Salman 2022 | Önsoy B, Salman A. 2022. Length weight relationships of coleoid cephalopods from the eastern Mediterranean. Scientific Reports 12:12256. [10.1038/s41598-022-16611-7](https://doi.org/10.1038/s41598-022-16611-7) |
| Packard and Sanders 1971 | Packard A, Sanders GD. 1971. Body patterns of *Octopus vulgaris* and maturation of the response to disturbance. Animal Behaviour 19:780-790. [10.1016/S0003-3472(71)80181-1](https://doi.org/10.1016/S0003-3472%2871%2980181-1). Not opened, quoted in Hadjisolomou et al. 2021 |
| Pophale et al. 2023 | Pophale A, Shimizu K, Mano T, Iglesias TL, Martin K, Hiroi M, Asada K, Andaluz PG, Van Dinh TT, Meshulam L, Reiter S. 2023. Wake-like skin patterning and neural activity during octopus sleep. Nature 619:129-134. [10.1038/s41586-023-06203-4](https://doi.org/10.1038/s41586-023-06203-4) |
| Press text of 2009 | The Palaeontological Association. 2009. Cretaceous octopus with ink and suckers - the world's least likely fossils? Press text of March 2009 with quotations of the lead author of Fuchs et al. 2009. [Page](https://www.sciencedaily.com/releases/2009/03/090317111902.htm) |
| Roper and Hochberg 1988 | Roper CFE, Hochberg FG. 1988. Behavior and systematics of cephalopods from Lizard Island, Australia, based on color and body patterns. Malacologia 29:153-193. [Scanned paper](https://archive.org/details/biostor-246277) |
| Sanchez et al. 2019 | Sanchez G, Jolly J, Reid A, Sugimoto C, Azama C, Marlétaz F, Simakov O, Rokhsar DS. 2019. New bobtail squid (Sepiolidae: Sepiolinae) from the Ryukyu islands revealed by molecular and morphological analysis. Communications Biology 2:465. [10.1038/s42003-019-0661-6](https://doi.org/10.1038/s42003-019-0661-6) |
| Soto et al. 2020 | Soto C, Kelber A, Hanke FD. 2020. The pupillary response of the common octopus (*Octopus vulgaris*). Frontiers in Physiology 11:1112. [10.3389/fphys.2020.01112](https://doi.org/10.3389/fphys.2020.01112) |
| Thompson and Kier 2001 | Thompson JT, Kier WM. 2001. Ontogenetic changes in mantle kinematics during escape-jet locomotion in the oval squid, *Sepioteuthis lessoniana* Lesson, 1830. The Biological Bulletin 201:154-166. [10.2307/1543330](https://doi.org/10.2307/1543330) |
| Tramacere et al. 2013 | Tramacere F, Beccai L, Kuba M, Gozzi A, Bifone A, Mazzolai B. 2013. The morphology and adhesion mechanism of *Octopus vulgaris* suckers. PLOS ONE 8:e65074. [10.1371/journal.pone.0065074](https://doi.org/10.1371/journal.pone.0065074) |
| Ukrow et al. 2025 | Ukrow J, Renard MDM, Moghimi M, Laurent G. 2025. A computational pipeline to track chromatophores and analyze their dynamics. eLife 14:RP106509. [10.7554/eLife.106509](https://doi.org/10.7554/eLife.106509) |
| Vecchione and Young 1997 | Vecchione M, Young RE. 1997. Aspects of the functional morphology of cirrate octopods: locomotion and feeding. Vie et Milieu 47:101-110. [Free copy](https://hal.sorbonne-universite.fr/hal-03103514) |
| Wang et al. 2026 | Wang C, Fang Z, Liu B, Ding Z, Chen X. 2026. Dynamic climate and ecological expansion drive body morphology evolution in fossil and extant neocoleoid cephalopods. Communications Biology 9:1424. [10.1038/s42003-026-11173-0](https://doi.org/10.1038/s42003-026-11173-0) |
| West and Wardill 2025 | West SL, Wardill TJ. 2025. Diverse musculature layers in three species of octopus support precise motor control yet lack smooth muscle. Royal Society Open Science 12:250684. [10.1098/rsos.250684](https://doi.org/10.1098/rsos.250684) |
| Woodward 1896 | Woodward H. 1896. On a fossil octopus (*Calais newboldi*, J. de C. Sby. MS.) from the Cretaceous of the Lebanon. Quarterly Journal of the Geological Society of London 52:229-234, Plate VI. [10.1144/GSL.JGS.1896.052.01-04.12](https://doi.org/10.1144/GSL.JGS.1896.052.01-04.12) |
| Zheng et al. 2022 | Zheng X, Xu C, Li J. 2022. Morphological description and mitochondrial DNA-based phylogenetic placement of a new species of *Callistoctopus* Taki, 1964 (Cephalopoda, Octopodidae) from the southeast waters of China. ZooKeys 1121:1-15. [10.3897/zookeys.1121.86264](https://doi.org/10.3897/zookeys.1121.86264) |
