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
quotation. **Chosen** means that no fossil decides it. What "can be defended" was worked out here and is not published.

| Feature | This animal | Basis |
| --- | --- | --- |
| Length | 316 mm with the arms laid straight. The body is 128 mm long from the mantle tip to the mouth, and 112 mm to the middle between the eyes | The sum is estimated, 305 to 327 mm can be defended. The body is measured on the photograph of the holotype in Fuchs 2020. Its scale is set so that the mantle has its published size of 112 by 63 mm, known only second-hand. By the ruler beside the fossil the two lengths would be 125 and 110 mm |
| Arms | 188 mm long from the mouth on average. The pairs, from the back to the belly, are 194, 187, 182 and 188 mm long | Measured on the drawing of Fuchs et al. 2009, laid over that photograph. Four arms reach a tip there, 180 to 194 mm from the mouth and 187 on average, but their last 3 to 63 mm are dotted: the authors inferred them. All four are left arms, and one of them may be cut off at the edge of the slab. Two right arms end in a curl at 159 and 168 mm and are left out of the mean. The pairs are chosen close to the four. Fuchs et al. 2009 give about 202 mm (second-hand). They seem to count from the eyes: from there their drawing gives 203 |
| Body width and height | 50 mm wide, 42 mm high | The width is estimated. The mantle is pressed to 63 mm, and a round sack gets wider when it is pressed. If it was pressed completely flat, it was 43 mm wide in life, and 63 if it did not widen at all. A wild *Octopus vulgaris* filmed as it swam would be 60 to 66 mm wide at this length, and 51 at the end of a jet (Amodio et al. 2021). The height is chosen, 36 to 53 mm can be defended |
| No neck | The head runs into the body without a collar or a narrow neck | Measured. The narrowest place of the outline is 0.7 times as wide as the widest, and head and mantle are grown together on the back (Donovan and Fuchs 2016) |
| Head and eyes | The head is 37 mm wide, 42 mm over the eyes. Eyeballs of 15 mm look sideways. By day the pupil is a level bar, wider at both ends | Estimated. The fossil shows both eyes as pressed capsules 14 and 16 mm long, and a head pressed to 43 mm. The skin around the eye and the pupil follow *Octopus vulgaris* (Hanke and Kelber 2020, Soto et al. 2020) |
| Arm thickness | 9 mm near the mouth, 6 mm after 85 mm, 3 mm after 160 mm, then a thread | Estimated. The pressed arms are 8.6 mm wide near the mouth. The nearly round section follows a measured arm of *Abdopus aculeatus* (West and Wardill 2025), its outline *Octopus bimaculoides* (Olson et al. 2025) |
| Suckers | Two rows, one shifted against the other by a third of the spacing. Each sucker is a shallow cup with a dark hole. It sits on a short, broad foot, not on a thin stalk as in squids, and has no horny ring | The two rows are measured on LI2011 (Fuchs et al. 2021). The shift is estimated, see [below](#where-the-sources-disagree). No ring is known from the fossils (Donovan and Fuchs 2016). The shape is estimated from *Octopus vulgaris* (Tramacere et al. 2013). In the fossil octopus *Palaeoctopus newboldi* some stand as high as they are wide (Woodward 1896) |
| Size and number of suckers | 196 on each arm. The largest, 19 mm from the mouth, are 4.9 mm wide. Halfway out they are 2 mm wide, near the tip less than 1 mm | Estimated, the sizes to within about 30 percent. They lie on one curve through the published 5 mm (second-hand), arcs of 4.2 mm on the holotype and disks of 3.0 mm on LI2011. The number follows from size and spacing, and 132 to 282 can be defended. These are small suckers. Even in *Callistoctopus xiaohongxu*, which has small ones too, the largest would be 6 to 8 mm wide at this mantle length (Zheng et al. 2022) |
| Fins | Two, 20 mm long on a root of 21 mm, 73 mm across both | Chosen, 15 to 28 mm can be defended. Outline and place follow *Palaeoctopus* (Woodward 1896), a relative from the same region, about 10 million years younger. They are made one and a half times as large, because this body is that much wider: pressed flat, 63 against 43 mm. Their thickness follows finned deep-sea octopuses (Vecchione and Young 1997). See [below](#where-the-sources-disagree) |
| Web | Short: 20 to 28 mm from the mouth to the middle of its edge | Chosen, 15 to 40 mm can be defended. Compared with the arms it is as deep as the faint trace that may be a web in *Palaeoctopus* (Woodward 1896). On the holotype the arms part 24 to 43 mm from the mouth, with bare rock between them from there on. The edge of the web follows *Callistoctopus xiaohongxu* (Zheng et al. 2022) |
| Funnel and mantle opening | The funnel reaches 21 mm beyond the edge of the mantle. Water flows in under this free edge, below and at the sides | Chosen after living octopuses (Zheng et al. 2022, Jimenez-Badillo et al. 2021), 13 to 34 mm of funnel can be defended. Fossils only show that the back is closed (Donovan and Fuchs 2016) |
| Inside | Two thin blades 16 mm long, the remains of a shell, with rayed crusts on them, ink sac, gills and the mass of the mouth. They are no part of the model: `clay.py` draws them | Measured on the holotype (Fuchs 2020, Donovan and Fuchs 2016, Fuchs et al. 2009). How they lie in the living body is estimated |
| Skin | Firm and smooth, with fine folds where the body bends | Chosen after living *Callistoctopus xiaohongxu* (Zheng et al. 2022) and *Tremoctopus violaceus* (Jimenez-Badillo et al. 2021). That muscle is preserved speaks for a firm body (Donovan and Fuchs 2016) |
| Color | Warm brown above, pale below with a faint silver sheen. Golden eyes in a yellow ring, pale suckers | Chosen after the two octopuses of the row above. The eyes follow *Octopus vulgaris* (Hanke and Kelber 2020), the funnel *Octopus bimaculoides* (Allen et al. 2014), and rims, holes, stalks and dots of the suckers *Octopus conispadiceus* (Fuchs et al. 2021) |
| Color cells | Fine dots, most of them 0.05 to 0.2 mm wide, about 45 on a square millimeter of the back. They are the red-brown and dark brown cells. The smaller yellow and orange ones are only in the color of the skin | Estimated from a grown *Octopus vulgaris*, which has about 230 of all colors on a square millimeter, up to 0.3 mm wide when open (Packard and Sanders 1971, quoted in Hadjisolomou et al. 2021). How many are dark and open is chosen. They keep this size at any size of the model: in a growing cuttlefish new ones appear between the old ones (Ukrow et al. 2025), so a larger octopus most likely has more of them, not larger ones |
| Weight | About 170 grams | Estimated. 196 cubic centimeters less 33 of water in the mantle, at 1.05 grams each. That density comes from squid (Becker and Warren 2015), and most of the volume hangs on how wide and high the body was. The formulas printed for four living species give 285 to 618 grams for a mantle this long (Onsoy and Salman 2022), in this project's judgment mostly because their arms are longer and thicker. A slim *Callistoctopus xiaohongxu* enlarged to this length would weigh only about 95 grams (Zheng et al. 2022), the low end of the range |
| Swimming | Mantle first, by pressing water out of the funnel: four jets in 5.4 seconds, 0.12 m/s | Estimated. Squeeze and speed come from a film of a wild *Octopus vulgaris* (Amodio et al. 2021), the rhythm from that film and from one of a larger animal (Fernandez et al. 2025), all scaled to this size. Both animals were fleeing from people. The mantle narrows by 11 to 15 percent in two thirds of each jet and fills again in the rest. 1.0 to 1.8 seconds for a jet and 0.08 to 0.19 m/s can be defended. Jets this gentle hold up only about 1 percent of the animal's weight. That is the light end, since squid flesh in water weighs 0.9 to 5.4 percent of its weight in air (Becker and Warren 2015). A heavier animal would have had to jet harder or sink between bouts |
| Arms in motion | They trail in two loose halves and open like a fan while the mantle fills, from 11 to 27 degrees between the outermost arms, seen from above | Estimated from the film of Fernandez et al. 2025: 8 to 15 degrees in the squeeze and 21 to 30 after it, in the picture from behind. Which tips curl up is chosen |
| Fins in motion | One beat with every jet | Chosen. When squids turn, one with small fins beats them about every other jet, one with large fins a little more than once in each (Ganley et al. 2023) |
| Poses | Gliding, resting, crawling, an umbrella of arms and web, defending | Chosen after films of living octopuses. Resting: Pophale et al. 2023, Fernandez et al. 2025. Crawling: Katija et al. 2025. Umbrella: Kazakidi et al. 2015. Defending: Amodio et al. 2021 |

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

Not known, so chosen:

- **How high the body was, and the size and shape of fins, web, funnel, lips and mantle opening.** No beak is shown.
- **Skin and color.** Neither is preserved. Every difference between left and right is chosen too.
- **Movement.** Nobody has seen this animal move. The beat of the fins, the curling tips and the slow drift were made to
  look right in water. The loop never ends, but jetting soon leaves a living octopus short of oxygen (Huffard 2006).
- **The place.** It swims in clear open water, 2.5 m above the ground. The fossils lie in the fine lime mud of small
  basins whose floor had no oxygen (Maksoud et al. 2025), so no octopus could rest there. The pale lime sand under the
  resting pose stands for the shallower shelf nearby. What it looked like is a choice.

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

## Sources

| Named above as | Work |
| --- | --- |
| Allen et al. 2014 | Allen JJ, Bell GRR, Kuzirian AM, Velankar SS, Hanlon RT 2014. Comparative morphology of changeable skin papillae in octopus and cuttlefish. J. Morphol. 275:371-390. https://doi.org/10.1002/jmor.20221 |
| Amodio et al. 2021 | Amodio P, Josef N, Shashar N, Fiorito G 2021. Bipedal locomotion in Octopus vulgaris: a complementary observation and some preliminary considerations. Ecology and Evolution 11:3679. https://doi.org/10.1002/ece3.7328 |
| Becker and Warren 2015 | Becker KN, Warren JD 2015. Material properties of Pacific hake, Humboldt squid, and two species of myctophids in the California Current. J. Acoust. Soc. Am. 137:2522-2532. https://doi.org/10.1121/1.4919308 |
| Donovan and Fuchs 2016 | Donovan DT, Fuchs D 2016. Part M, Chapter 13: Fossilized soft tissues in Coleoidea. Treatise Online 73:1-30. https://doi.org/10.17161/to.v0i0.5675 |
| Fernandez et al. 2025 | Fernández J, Gestoso I, Juijn H, Cabanellas-Reboredo M, Hernández-Urcera J 2025. First records of wild octopus (Octopus vulgaris) preying on adult invasive blue crabs (Callinectes sapidus). Ecology and Evolution 15:e70989. https://doi.org/10.1002/ece3.70989 |
| Fuchs 2020 | Fuchs D 2020. Part M, Chapter 23G: Systematic Descriptions: Octobrachia. Treatise Online 138:1-52. https://doi.org/10.17161/to.vi.14661 |
| Fuchs et al. 2009 | Fuchs D, Bracchi G, Weis R 2009. New octopods (Cephalopoda: Coleoidea) from the Late Cretaceous (Upper Cenomanian) of Hakel and Hadjoula, Lebanon. Palaeontology 52(1):65-81. https://doi.org/10.1111/j.1475-4983.2008.00828.x |
| Fuchs et al. 2016 | Fuchs D, Iba Y, Tischlinger H, Keupp H, Klug C 2016. The locomotion system of Mesozoic Coleoidea (Cephalopoda) and its phylogenetic significance. Lethaia 49(4):433-454. https://doi.org/10.1111/let.12155 |
| Fuchs et al. 2021 | Fuchs D, Hoffmann R, Klug C 2021. Evolutionary development of the cephalopod arm armature: a review. Swiss Journal of Palaeontology 140:27. https://doi.org/10.1186/s13358-021-00241-z |
| Ganley et al. 2023 | Ganley AM, Krueger PS, Bartol IK 2023. Faster is not always better: turning performance trade-offs in the inshore squids Doryteuthis pealeii and Illex illecebrosus. J. Exp. Mar. Biol. Ecol. 565:151913. https://doi.org/10.1016/j.jembe.2023.151913 |
| Hadjisolomou et al. 2021 | Hadjisolomou SP, El-Haddad RW, Kloskowski K, Chavarga A, Abramov I 2021. Quantifying the speed of chromatophore activity at the single-organ level in response to a visual startle stimulus in living, intact squid. Front. Physiol. 12:675252. https://doi.org/10.3389/fphys.2021.675252 |
| Hanke and Kelber 2020 | Hanke FD, Kelber A 2020. The eye of the common octopus (Octopus vulgaris). Front. Physiol. 10:1637. https://doi.org/10.3389/fphys.2019.01637 |
| Huffard 2006 | Huffard CL 2006. Locomotion by Abdopus aculeatus (Cephalopoda: Octopodidae): walking the line between primary and secondary defenses. J. Exp. Biol. 209:3697-3707. https://doi.org/10.1242/jeb.02435 |
| Jimenez-Badillo et al. 2021 | Jiménez-Badillo ML, Meiners-Mandujano C, Galindo-Cortes G, Morillo-Velarde PS, González-Gómez R, Barriga-Sosa IA, Pliego-Cárdenas R 2021. The first record of Tremoctopus violaceus sensu stricto Delle Chiaje, 1830 in southwestern Gulf of Mexico gives a hint of the taxonomic status of Tremoctopus gracilis. ZooKeys 1012:55-69. https://doi.org/10.3897/zookeys.1012.55718 |
| Katija et al. 2025 | Katija K, Huffard CL, Roberts PLD, Daniels J, Erickson J, Klimov D, Ruhl HA, Sherman AD 2025. In situ light-field imaging of octopus locomotion reveals simplified control. Nature 646:865. https://doi.org/10.1038/s41586-025-09379-z |
| Kazakidi et al. 2015 | Kazakidi A, Zabulis X, Tsakiris DP 2015. Vision-based 3D motion reconstruction of octopus arm swimming and comparison with an 8-arm underwater robot. IEEE International Conference on Robotics and Automation 2015, 1178-1183. https://doi.org/10.1109/icra.2015.7139340 |
| Maksoud et al. 2025 | Maksoud S, El Hossny T, Samankassou E, Cavin L, Abi Saad P, Azar D, Piuz A 2025. Biostratigraphy and palaeoenvironments of the Upper Cretaceous fossil fish Konservat-Lagerstätten of Lebanon. Research Square, preprint. https://doi.org/10.21203/rs.3.rs-7269932/v1 |
| Olson et al. 2025 | Olson CS, Moorjani A, Ragsdale CW 2025. Molecular and morphological circuitry of the octopus sucker ganglion. J. Comp. Neurol. 533(5):e70055. https://doi.org/10.1002/cne.70055 |
| Onsoy and Salman 2022 | Önsoy B, Salman A 2022. Length weight relationships of coleoid cephalopods from the eastern Mediterranean. Scientific Reports 12:12256. https://doi.org/10.1038/s41598-022-16611-7 |
| Pophale et al. 2023 | Pophale A, Shimizu K, Mano T, Iglesias TL, Martin K, Hiroi M, Asada K, Andaluz PG, Van Dinh TT, Meshulam L, Reiter S 2023. Wake-like skin patterning and neural activity during octopus sleep. Nature 619:129. https://doi.org/10.1038/s41586-023-06203-4 |
| Press text of 2009 | The Palaeontological Association 2009. Cretaceous octopus with ink and suckers - the world's least likely fossils? Press text of March 2009 with quotations of the lead author of Fuchs et al. 2009. https://www.sciencedaily.com/releases/2009/03/090317111902.htm |
| Soto et al. 2020 | Soto C, Kelber A, Hanke FD 2020. The pupillary response of the common octopus (Octopus vulgaris). Front. Physiol. 11:1112. https://doi.org/10.3389/fphys.2020.01112 |
| Tramacere et al. 2013 | Tramacere F, Beccai L, Kuba M, Gozzi A, Bifone A, Mazzolai B 2013. The morphology and adhesion mechanism of Octopus vulgaris suckers. PLOS ONE 8(6):e65074. https://doi.org/10.1371/journal.pone.0065074 |
| Ukrow et al. 2025 | Ukrow J, Renard MDM, Moghimi M, Laurent G 2025. A computational pipeline to track chromatophores and analyze their dynamics. eLife 14:RP106509. https://doi.org/10.7554/eLife.106509 |
| Vecchione and Young 1997 | Vecchione M, Young RE 1997. Aspects of the functional morphology of cirrate octopods: locomotion and feeding. Vie et Milieu 47:101-110 |
| Wang et al. 2026 | Wang C, Fang Z, Liu B, Ding Z, Chen X 2026. Dynamic climate and ecological expansion drive body morphology evolution in fossil and extant neocoleoid cephalopods. Commun. Biol. 9:1424. https://doi.org/10.1038/s42003-026-11173-0 |
| West and Wardill 2025 | West SL, Wardill TJ 2025. Diverse musculature layers in three species of octopus support precise motor control yet lack smooth muscle. Royal Society Open Science 12:250684. https://doi.org/10.1098/rsos.250684 |
| Woodward 1896 | Woodward H 1896. On a fossil octopus (Calais newboldi, J. de C. Sby. MS.) from the Cretaceous of the Lebanon. Quarterly Journal of the Geological Society of London 52:229-234, Plate VI. https://doi.org/10.1144/GSL.JGS.1896.052.01-04.12 |
| Zheng et al. 2022 | Zheng X, Xu C, Li J 2022. Morphological description and mitochondrial DNA-based phylogenetic placement of a new species of Callistoctopus Taki, 1964 (Cephalopoda, Octopodidae) from the southeast waters of China. ZooKeys 1121:1-15. https://doi.org/10.3897/zookeys.1121.86264 |
