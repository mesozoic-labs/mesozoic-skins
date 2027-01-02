# How this Triceratops was made

This is an adult *Triceratops horridus*, a plant-eater that lived in the west of North America 68 to 66 million years
ago: 6.8 m from beak to tail tip, 2.6 m high at the back and about 5.8 tonnes. It is built on "Hatcher" (USNM PAL
500000), a skeleton put together from about ten animals, whose scan the Smithsonian made free for any use. Its skin
follows "Lane" (HMNS PV.1506), a skeleton of the same species that was found with large pieces of its skin.

The long bones, the shape of the skull and the scales of the flanks are known well. How thick the flesh was, how the
forelegs were held and how far the horns grew beyond their bone are not. Nothing is known about the color.

What is known stands under [Evidence](#evidence), what had to be assumed and the reason for it under
[Assumptions, and why](#assumptions-and-why), and every work that was used under [References](#references).

## Build it and change it

The [front page](../../README.md#build-the-large-files) explains the setup and runs the first four steps in one go. To
run single steps, start from the root of the repository:

```bash
S=triceratops_horridus/sculpt OUT=build/triceratops_horridus
venv/bin/python $S/make.py form $OUT     # sculpt the animal and print its sizes beside the evidence: form.npz
venv/bin/python $S/make.py rig $OUT      # joints, a sweep through their ranges, and the walk: rig.npz, walk.npz
venv/bin/python $S/make.py skin $OUT     # lay the skin out flat, paint its color and relief: skin.npz, textures/
venv/bin/python $S/make.py blend $OUT    # put shape, paint and joints into one Blender file: animal.blend
venv/bin/python $S/make.py model $OUT triceratops_horridus/demo_skin          # adult.xml and walk.npz, beside demo_skin

venv/bin/python $S/clay.py head build/head.png head_side head_34 --voxel 7    # only the head, coarse, needs no build
venv/bin/python $S/clay.py $OUT/form.npz build/clay.png sheet                 # the finished shape from all sides
venv/bin/python $S/check.py $OUT/form.npz                                     # sizes and weight beside the evidence
```

This takes about 15 minutes on four cores and up to 4.3 GB of memory. The animal has 483,000 triangles. Each build
overwrites `animal.blend`, so keep a file that you changed by hand under another name. `model` writes the display model
for MuJoCo and needs the [exported](../../README.md#export) skin.

Sizes, angles and colors stand in `adult.json`, finer shapes in the scripts. Each group of numbers says whether it was
measured, estimated or chosen, what it rests on, and often how far it can go. The groups `evidence`, `outline_evidence`
and `head_evidence` only serve for comparison. After a change, run the steps again. For new colors, `skin` and `blend`
are enough. To try them, add `--size 0.5` to `skin` for smaller images, or `--only head`.

`REGIONS` in `animal.py` lists other parts than `head`, `VIEWS` in `clay.py` other views. With `side --bones` instead of
`sheet`, `clay.py` draws the skeleton in the body. `check.py` also names the bones that lie closest to the skin.

| File | What it holds |
| --- | --- |
| `adult.json`, `spec.py` | The numbers of the animal, and the code that reads them and sets head and feet level to work on them |
| `head_bones.npz`, `body_bones.npz`, `bones.py`, `skeleton.py` | The scanned bones, corrections to the skull, the living pose, and the joints |
| `body.py`, `legs.py`, `feet.py`, `folds.py` | Neck, trunk and tail; limbs; hands, feet and hooves; folds of the skin |
| `head.py`, `face.py`, `mouth.py`, `nape.py`, `horn.py` | Skin over the skull; eyes, nostrils and ears; the lips and the hollow of the mouth; where neck and frill meet; horns and beak |
| `animal.py` | The whole animal in one piece, and how large its triangles are |
| `regions.py`, `rows.py`, `cones.py` | Which skin covers each place, the rows of larger scales on head and toes, and the cones of the large ones |
| `hide.py`, `colors.py`, `accents.py`, `keratin.py`, `lining.py` | The paint: relief, dust and mud; colors; lids, lips and the edge of the frill; horns and hooves; the inside of the mouth |
| `charts.py`, `skin.py`, `figure.py` | The flat pieces of the skin, the painting from start to end, and the painted animal in Blender |
| `rigging.py`, `gait.py` | How the skin goes with the bones and how heavy each part is; the numbers of the walk, and of the poses in which the animal stands and grazes |
| `stage.py` | The place it stands in: damp ground with puddles, plants, fallen leaves and footprints, and the light and the cameras |
| `make.py`, `check.py`, `clay.py` | The commands above |
| [`tools/sculptkit/`](../../tools/sculptkit/README.md) | The tools that all animals here except the T. rex share, with a part for [large animals on four legs](../../tools/sculptkit/README.md#large-animals-on-four-legs) |

## Evidence

**Measured** means that a source was opened and gives the number, or that it was read off a published figure or scan
with its own scale. **Estimated** means scaled, computed or taken from relatives. What no fossil decides is listed
[further down](#assumptions-and-why). A range that "can be defended" was worked out here and is not published. "The
scan" is that of "Hatcher". Codes such as USNM 2100 are the catalog numbers of fossils in museums.

| Feature | This animal | Basis |
| --- | --- | --- |
| Length | 6.8 m in a straight line from beak to tail tip. The brow horns reach about 0.3 m farther | Estimated from the scan with its head lowered and its tail completed. 6.6 to 7.4 m can be defended |
| Weight | About 5.8 tonnes, a little less than half of it on the hands | Estimated from the volume of this body and the [densities](#assumptions-and-why) that Dempsey et al. 2025 assume for its parts. See [below](#where-the-sources-disagree) |
| Leg bones | Thigh bone 1.16 m long, upper arm bone 0.79 m | Measured on the scan. In a bone bed with at least five animals of the same species the thigh bone is 1.00 to 1.13 m long: de Rooij 2024 |
| Skull | 1.9 m from the beak to the upper corner of the frill, frill 1.4 m wide | Measured on the bare skull of this mount, USNM 2100: 1.88 m long, 1.31 m wide, Hatcher et al. 1907. The scan, reduced to the size of that skull, is 1.36 m wide. Skin and horn caps add the rest |
| Bone inside the brow horns | 0.70 m long | Measured on this skull: Hatcher et al. 1907. They give 45 degrees as the rise of the horns of *Triceratops*. In six skulls the horns rise by 18 to 64 degrees, the least in the scan |
| Nose horn | 18 cm high, short and blunt | Estimated from the bone inside, 11 to 14 cm high in four animals of this species: Hatcher et al. 1907, Bell et al. 2022. It is lower in two others. The nose horn of the scan is plaster. A long one marks *T. prorsus* |
| Beak and mouth | A hooked beak with a blunt edge. The teeth stand deep inside and show only when the mouth is open. Skin closes the gap between cheek horn and jaw | Hatcher et al. 1907 describe the blunt edge for this species. In that gap scars on the bones of relatives point to a band of tissue: Sharpe et al. 2025 |
| Nostrils and ears | Nostrils about 80 by 50 mm, low at the front of the large opening in the bone. Ears behind the cheek horns | Nostrils: estimated from Witmer 2001. Ears: their place is estimated from Hay 1909 |
| Frill | Thin skin with small scales over the bone. Along the edge 19 low pieces of bone, each under a cap of horn | Skin: estimated from a small piece of scaly skin found with the frill of CMN FV 56508, listed as *T. prorsus*: Bell et al. 2022. They print no size for its scales. Pieces: measured, counted on plate XXX of Hatcher et al. 1907, which shows this skull. In young animals they are triangles with a narrow base: Horner and Goodwin 2006, Longrich and Field 2012. The caps are estimated |
| Hips | 1.6 m wide with the thighs | Estimated from the scan |
| Stiff trunk | It moves as one piece | Bony tendons ran along the back of YPM 1834, today *T. prorsus*, and along the hips of USNM 4928, today *T. horridus*: Hatcher et al. 1907. That it does not bend at all is an [assumption](#assumptions-and-why) |
| Tail | 2.5 m long. The opening under its root is a slit along the body | Estimated, 2.2 to 2.8 m can be defended. No complete *Triceratops* tail is known. The number of vertebrae, 46, is that of AMNH 5351, a *Centrosaurus*, another horned dinosaur: Brown 1917. The slit follows *Psittacosaurus*, a small early relative: Bell et al. 2022, Vinther et al. 2021 |
| Hind feet | Four hoofed toes on a thick pad, print about 0.55 by 0.5 m | Estimated from the scan, 0.48 to 0.65 m can be defended for the length. The bones above the toes stand pressed together, as in UALVP 42, another horned dinosaur: Theurer et al. 2026. Smaller relatives left prints of 0.64 to 0.75 m in soft ground: Bell et al. 2025 |
| Hands | Five fingers, hooves on the first three | Hooves: Fujiwara 2009 |
| Scales of back and upper flanks | About 55 mm wide, most with five or six sides | Measured on "Lane": 47 scales in Figure 9k of Bell et al. 2022 are 33 to 79 mm wide, 56 mm on average. The authors give up to 90 mm. The picture shows the flank. The back is given the same scales |
| Large scales | About 115 mm wide on back and upper flanks, 90 to 130 mm elsewhere, scattered without rows about 20 cm apart. Each has one blunt cone | Back and upper flanks measured on "Lane": more than 100 mm wide, cones 10 to 30 mm high, Bell et al. 2022. Elsewhere the widths are estimated or chosen. The authors give an even spacing of 15 to 20 cm. Photographs show an uneven one, which is followed here. The authors find it unlikely that the cones carried bristles, so there are none |
| Other scales | 84 mm on the rump, 40 on the lower flanks, 36 to 45 on the neck, 28 on the belly, 24 to 50 on the legs. In rows on the tail and round the ankles | Estimated. Rump: photograph of a cast of "Lane", Greenfield 2019. The rest is scaled from relatives: Bell et al. 2022, Enriquez et al. 2025. The rows follow relatives as well |
| Rows of large scales on the head | On each side three over the eye and five behind it, five along the middle of the frill, one between beak and nose horn | Estimated from marks on the skulls of relatives: Hieronymus et al. 2009 |
| Balance in the walk | The ground always pushes inside the area that the standing feet enclose, at least 12 cm from its edge. The body sways 0.27 m from side to side and rises and falls by 3 cm | Calculated from the weight of all parts. It sways so far because the feet stand wide apart. Asian elephants at this speed rise and fall by 1 to 4 cm: Genin et al. 2010, read off their figures |
| Head in the walk | It is lowest while one hand stands alone | Estimated from walking hoofed animals: Loscher et al. 2016 |
| Where it lived | A floodplain with mostly broad-leaved plants | Horned dinosaurs of this time are found in mudstone almost twice as often as in sandstone, so they lived on the floodplain, away from the rivers: Lyson and Longrich 2011. About nine of ten kinds of leaves from there belong to broad-leaved plants (Johnson 2006). At one site with a dinosaur a dawn redwood came third, after two broad-leaved trees (Beatty et al. 2022) |

### Where the sources disagree

| About | What the sources say | What this animal follows |
| --- | --- | --- |
| Weight | For this very skeleton, there called USNM 4842, Dempsey et al. 2025 compute 5.3 to 10 tonnes from the volume of the body, and prefer 6.6 or 8.3. The girth of its upper arm and thigh bones gives them 11.6. They take such gaps as a sign that these dinosaurs had thick leg bones for their weight. Maganuco et al. 2026 count 1050 kg per cubic meter for a whole body, because the relatives of *Triceratops* had few or no air spaces in their bones | The volume, which is a choice. The flesh is thin, which puts this animal near the light end. With the density of Maganuco et al. it would weigh about 6.8 tonnes |
| Forelegs | Paul and Christiansen 2000 hold them nearly upright. Fujiwara and Hutchinson 2012 count *Triceratops* among the upright animals, by the lever of its elbow muscles. Maganuco et al. 2026 bend them strongly and spread them partly | A pose in between, which is a choice: the upper arm slopes 43 degrees down, the elbow is bent to 112. Thompson and Holmes 2007 set a half-size model of the arm of *Chasmosaurus*, a relative, on scaled hand prints of a horned dinosaur. Its elbow stood at 92 degrees and opened to 114 at the end of a step |
| Slope of the head | With the joint behind the skull halfway through its range, the upper teeth slope 29 to 35 degrees down, computed from Hatcher et al. 1907. The inner ear tilts the base of the braincase about 45 degrees down: Sakagami and Kawabe 2020. Read off their Figure 5, that is 35 to 45 degrees for the teeth | The joint, with 30 degrees. The inner ear is the weaker guide: Maganuco et al. 2026 keep its 45 degrees, but quote studies that doubt it |
| Skin of the frill | Hatcher et al. 1907 cover the frill with a sheet of horn, because blood vessels left grooves in the bone. Bell et al. 2022 reject such a sheet, because the skin of CMN FV 56508 has scales | Bell et al. 2022: only the edge has horn |

### What could not be opened

- **"Lane".** The fossil itself was not seen. Its flank scales come from a photograph with a scale bar, Figure 9k of
  Bell et al. 2022. Photographs of casts in the blog of Greenfield 2019 have none, so the scales of the rump may be off
  by 12 percent. The spacing of the large scales also follows a news picture, Rapid City Journal 2013, whose text could
  not be opened. The cones follow a cast on a shop page, Black Hills Institute. Not found were the full description that
  Bell et al. announce, and the only abstract about this skin, Larson et al. 2007.
- **"Horridus"** (Museums Victoria P 256878) is one of the most complete *Triceratops* skeletons. No measurements of its
  bones were found, only rounded numbers in a news report: nearly 7 m long, Live Science 2022.
- **Abstract only:** Fujiwara 2009 on the hooves of the hand, Paul and Christiansen 2000 on the forelegs, Horner and
  Goodwin 2006 on the edge of the frill, Vinther et al. 2021 on the vent of *Psittacosaurus*. Johnson 2006 and Beatty et
  al. 2022 on the plants were printed as abstracts only.
- **Not opened:** Lockley and Hunt 1995, known here only through later papers, and Forster 1996, who separates the two
  species by measurements. The marks used here, a short nose horn and a blunt beak, come from Hatcher et al. 1907.

## Assumptions, and why

No fossil decides these points. The ones that change the look most come first. An estimate in the table above is an
assumption too: that one animal was built like this skeleton, which was put together from about ten, and like the
relatives and living animals that the estimate was taken from. Ranges in the last column were worked out here and are
not published, unless a work is named.

| Assumed | Why | What would also fit |
| --- | --- | --- |
| **Color:** gray-brown, darker on back and face, paler on the belly, two rust fields on the frill, dark tips on the horns, warm brown eyes | No pigment has been reported from *Triceratops*. Dark above and pale below follows two other dinosaurs, *Psittacosaurus* (Vinther et al. 2016) and *Borealopelta* (Brown et al. 2017). The dark face follows the first, the tones rhinoceroses, elephants, cattle and large reptiles. The rust fields are invented | No pale belly: living plant-eaters of more than about a tonne generally have none. *Borealopelta*, with more than 1.3 tonnes, had one (Brown et al. 2017) |
| **Brow horns:** 0.9 m long above the eye socket, rising by about 45 degrees from the line of the teeth, tips 0.76 m apart | They are 1.3 times as long as their bone, the average of the six cattle horns with the longest bones in the data of Brown 2017, computed here. The rise is near the middle of six [skulls](#evidence). The distance of the tips follows five pairs of horns in Hatcher et al. 1907 and Osborn 1933 | 1.15 to 1.5 times the length of the bone, a rise of 20 to 65 degrees, tips 0.50 to 0.85 m apart |
| **Species:** the skeleton counts as *T. horridus*, so the nose horn is short | The museum lists it under this name. But it was put together from about ten animals, and Hatcher et al. 1907 call the mount *T. prorsus*. The nose horn of the scan, which would help to tell the two apart, is plaster | *T. prorsus*, with a long nose horn |
| **Cheek horns:** 0.83 m from tip to tip | Between the scan, where they span half the length of the skull, and four other skulls with little more than a third: Hatcher et al. 1907 | 0.66 to 0.95 m |
| **Slope of the head:** upper teeth sloping 30 degrees down | The joint behind the skull [speaks for it](#where-the-sources-disagree) | 10 to 45 degrees |
| **Forelegs:** shoulder joint 1.27 m above the ground, elbow bent to 112 degrees and pointing a little outward | A pose between the [sources](#where-the-sources-disagree), which disagree | The shoulder joint at 0.99 to 1.35 m, the elbow at 95 to 125 degrees |
| **Hind legs:** hip joint 2.06 m above the ground, knee bent to 146 degrees, ankle to 134, thighs spread by 9.5 | From the side it is close to a digital skeleton of SMA 0401, which belongs to the other species, *T. prorsus*: Maganuco et al. 2026. Their spread of about 20 degrees would set the feet wider than the trackways of up to 1.25 m that they quote | The hip joint at 2.00 to 2.18 m, the knee at 140 to 155 degrees |
| **Belly and flesh:** trunk about 1.4 m wide, belly 0.80 m above the ground, ribs and muscles showing faintly. The frill hides most of the neck | Over the ribs the scan gives 1.2 m, its better, left side doubled. Muscle, fat and skin add the rest. No fossil shows how low the belly hung, so it follows two outlines of SMA 0401 in Maganuco et al. 2026. As drawn there, the neck fills the space under the frill, and it is broad enough to carry the frill without a waist. The size of the muscles is judgment, for a lean, strong animal. How much of the skull shows through follows rhinoceroses and elephants | A trunk 1.27 to 1.69 m wide, the belly at 0.75 to 0.92 m |
| **Curve of the tail:** hanging at first and level at its end, 0.87 m above the ground | It leaves the hips 24 degrees down, in line with the last hip vertebrae, and slopes by 41 at most | About 45 degrees at its root, 38 in its middle: text and drawing in Maganuco et al. 2026 |
| **Beak, lips and cheeks:** horn of the beak 10 mm thick on the sides, reaching 17 to 30 mm past the bone at edges and tip. Lips that end about 0.5 m behind the tip. No cheek farther forward than the gap between cheek horn and jaw | No horn of a beak and no lips are preserved. With the mouth closed the bony beaks of the scan stay 4 to 6.5 cm apart, and the horn closes that space. The band of tissue between [cheek horn and jaw](#evidence) is no evidence for a cheek farther forward | Horn of 3 to 12 mm on the sides, 5 to 40 at edges and tip. Lips that end anywhere between the horn of the beak and the front of the eye |
| **Eyes and ears:** eyeballs 85 mm wide, 58 by 38 mm of them in sight. Each ear a slit about 2 cm long | The bony sockets of five skulls are 110 to 185 mm across (Hatcher et al. 1907). A rule from living birds gives eyeballs of 80 to 105 mm for them (Herne et al. 2026). No ear of a horned dinosaur is preserved. The slits follow crocodiles and large lizards | Eyeballs of 60 to 105 mm, 45 by 30 to 70 by 48 in sight. Slits of 1.5 to 2.5 cm |
| **Relief of the scales:** where flat and where domed ones lie, their fine pits and slight tilt. Cones 12 to 26 mm high on a scale of 115 mm, lower beside the ridge of the back, none on it | "Lane" has both kinds. In photographs domed ones seem to lie where skin folds, flat ones where it is stretched. Shadows hint at their height, and one picture shows pits and small steps. Tall cones near the ridge would look like a row of spikes | Cones of 10 to 30 mm, as in Bell et al. 2022 |
| **Size of some scales:** 4 mm on the frill, 12 on the snout, 4 on the eyelids, 15 on the throat, 5 to 9 round beak, nostrils, ears and horns | On the frill it is a guess. A cast on a shop page, Bigfoot Casts, has scales of 2.2 to 2.9 mm. The snout lies between frill and cheek, the throat between head and neck. Eyelids and nostrils follow living reptiles | Scales of 2 to 10 mm on the frill, 6 to 20 on the snout, 2 to 8 on the eyelids, 8 to 25 on the throat |
| **Folds** at neck and joints, webs of skin behind the arm and before the thigh, only a low fold under the throat | No fossil shows them. They follow rhinoceroses and elephants. A hanging dewlap is not known from any horned dinosaur | Folds 1 to 2.5 cm deep round the neck, 1 to 2 at elbow and knee |
| **Hands and feet** turned outward by 24 and 15 degrees. Prints of the hands about 0.4 m long and wide | The second finger then points nearly straight ahead, as in Thompson and Holmes 2007. *Centrosaurus* turned its toes out as well (Brown 1917, without a number). The prints are drawn round the finger bones, because no measured hand print of a horned dinosaur could be opened | Hand prints 0.27 to 0.48 m long, 0.36 to 0.49 m wide |
| **Weight of the tissues:** 800 kg per cubic meter in the neck, 850 in the trunk, 2,000 in the horns, 1,400 in the frill, 1,000 elsewhere | After Dempsey et al. 2025, to allow for lungs and airways. Only the 1,400 were set here: the frill is a thin plate of bone between skin and flesh, the horns are solid bone | 5.3 to 8.3 tonnes for the whole animal. 97 kg more with 2,000 in the frill |
| **Limits of the joints** in degrees: the neck 35 down, 10 up and 25 to each side, the head 30 down, 20 up, 10 to each side and a roll of 20, the jaw 20, the trunk not at all, the tail 30 to each side, the elbow 80 to 150, the knee 120 to 155, the ankle 110 to 150 | No published ranges for *Triceratops* could be opened. Up and to the side the frill stops the head, measured on this sculpture. Downward the beak must reach the ground, as the joint behind the skull allows (Hatcher et al. 1907). The elbow must cover a step, 87 to 114 degrees in Thompson and Holmes 2007. Bony [tendons](#evidence) stiffened the trunk. The others follow no source | The head 35 up and 30 to each side, if the flesh of the neck gives way. The jaw 25, the trunk 3 to each side |
| **Slow walk:** 0.58 m/s with strides of 1.65 m, each foot on the ground for 77 to 78 percent of the time. Each hip rises by 3.4 cm in a step | The stride follows a trackway of a horned dinosaur: Lockley and Hunt 1995, as scaled by Thompson and Holmes 2007. The order of the feet follows elephants (Hutchinson et al. 2006), because it suits a slow animal with limbs of unequal length. The hips rise less than theirs, because the steps are short and more would cost energy | Strides of 1.4 to 2.4 m, 0.35 to 1.0 m/s, 74 to 82 percent, hips that rise by 8 to 18 cm. Diagonal feet set down at about the same time, as in hippopotamuses: Hutchinson and Pringle 2024 |
| **Movement drawn by eye:** the swing of shoulder blades and tail, the nod of the head by up to 7 degrees, the look to one side, the small differences between the three strides, how wide the skin gives way where legs and trunk meet, and how the animal stands and grazes | The shoulder blades swing as in living mammals. When the hand lands, the upper arm slopes 64 degrees down instead of 43 as in the casts of Thompson and Holmes 2007, because of the place of the joints, the steep shoulder blade and the narrow trackway. To graze, the animal sets one hand ahead and lowers its front, so that the neck bends by only 19 degrees | Not worked out |
| **Small things:** the shape of hooves, pads, eyelids, lips, tongue, palate and the front of the snout, the skin round the foot of the horns, the rows of scales over the toes, wear, dust and mud, the differences between left and right. The frill stands free of the neck by 20 to 25 cm at the top and 7 to 12 down the sides | None of the soft parts is preserved, and the front of the snout is plaster in the scan. The hooves are as wide as they can be without touching. The pads follow prints of smaller relatives (Bell et al. 2025), the eyelids living reptiles, the edge of the skin at the horns the bones of relatives (Hieronymus et al. 2009). At the top the free rim follows marks of blood vessels up to 20 cm from the edge in YPM 1822, *T. prorsus* (Hatcher et al. 1907). No reason is on record for the rest | Hooves 1.0 to 1.7 times as wide as their bone, here 1.2 |
| **Surroundings:** a floodplain of damp silt after rain, with scattered trees in the haze | After the place where it [lived](#evidence). No source that was opened names grass, so there is none. Where things stand, the puddles, the colors and the light follow no source | Trees of 10 to 25 m |

The limits of the other joints are in `adult.json`, part `movement`. Where the table names living animals without a
work, none is on record.

## Data from others

`head_bones.npz` and `body_bones.npz` hold bones from the Smithsonian's scan of "Hatcher", license CC0. Hatcher et al.
1907 call this mount *T. prorsus*. The museum lists it as *T. horridus* today.

| Part | The scan | Here |
| --- | --- | --- |
| Head | The skull had been enlarged by 15 percent. The tip of the beak, the front of the snout and the nose horn are plaster | Skull at its original size, the better right half mirrored, mouth closed, rear ends of the lower jaw moved outward to meet the skull, brow horns turned inward by 5 degrees. The scripts then move the cheek horns in, replace the nose horn and rebuild the brow horns: as thick as in the scan, but steeper and closer together |
| Body | The right ribs are crushed, most trunk vertebrae are overlapping casts, and the tail is short | The single vertebrae of neck, trunk and tail are scaled copies of four of its vertebrae. In the trunk they stand 12 cm apart instead of 11. The 14 pairs of ribs are scaled copies of eight of its ribs, set as far out as on its better left side. The tail has 46 vertebrae instead of 36, and 30 small bones below them instead of 12, all copies of one |
| Limbs | The hind feet, and as far as can be told the hands, are casts of other *Triceratops* fossils that the museum does not name. Wrist bones and breast plates are missing | One bone of each pair is used on both sides: the left shoulder blade, hip blade and hind foot, otherwise the right bone. The scripts turn two thumb bones so that the hoof bone lies flatter, inside its hoof. A gap stands for the wrist, the breast plates are left out |

`adult.json` also holds numbers read off published figures, such as the frill's edge from Hatcher et al. 1907 (public
domain in the United States), scales from Bell et al. 2022 and the belly from Maganuco et al. 2026 (both [CC BY
4.0](https://creativecommons.org/licenses/by/4.0/)). No picture by others is in this folder. The scripts paint the whole
skin.

## References

A note says so if a work could not be read in full.

| Cited as | Work |
| --- | --- |
| Beatty et al. 2022 | Beatty W, Ruhland NE, Davitt SE, Khatri SI, Schroeder AJ. 2022. Megaflora fossils from a dinosaur excavation site in the Late Cretaceous Hell Creek Formation of western North Dakota. Geological Society of America Abstracts with Programs 54(5). [10.1130/abs/2022AM-383445](https://doi.org/10.1130/abs/2022AM-383445). Printed as an abstract only |
| Bell et al. 2022 | Bell PR, Hendrickx C, Pittman M, Kaye TG, Mayr G. 2022. The exquisitely preserved integument of *Psittacosaurus* and the scaly skin of ceratopsian dinosaurs. Communications Biology 5:809. [10.1038/s42003-022-03749-3](https://doi.org/10.1038/s42003-022-03749-3) |
| Bell et al. 2025 | Bell PR, Pickles BJ, Ashby SC, Walker IE, Hurst S, Rampe M, Durkin P, Brown CM. 2025. A ceratopsid-dominated tracksite from the Dinosaur Park Formation (Campanian) at Dinosaur Provincial Park, Alberta, Canada. PLOS ONE 20:e0324913. [10.1371/journal.pone.0324913](https://doi.org/10.1371/journal.pone.0324913) |
| Bigfoot Casts | *Triceratops* frill with skin impression, cast replica. The fossil is not named. Only a photograph with a ruler was used. [Shop page](https://bigfootcasts.com/products/triceratops-frill-with-skin-impression-cast-replica) |
| Black Hills Institute | *Triceratops* sp. LANE Skin Impression, Display Replica, BHI #100129206. [Shop page](https://fossilcatalog.com/products/triceratops-sp-lane-skin-impression-display-replica) |
| Brown 1917 | Brown B. 1917. A complete skeleton of the horned dinosaur *Monoclonius*, and description of a second skeleton showing skin impressions. Bulletin of the American Museum of Natural History 37:281-306. [Scanned paper](https://archive.org/details/bulletin-american-museum-natural-history-37-281-306). The skeleton is called *Centrosaurus* today |
| Brown 2017 | Brown CM. 2017. An exceptionally preserved armored dinosaur reveals the morphology and allometry of osteoderms and their horny epidermal coverings. PeerJ 5:e4066. [10.7717/peerj.4066](https://doi.org/10.7717/peerj.4066) |
| Brown et al. 2017 | Brown CM, Henderson DM, Vinther J, Fletcher I, Sistiaga A, Herrera J, Summons RE. 2017. An exceptionally preserved three-dimensional armored dinosaur reveals insights into coloration and Cretaceous predator-prey dynamics. Current Biology 27:2514-2521. [10.1016/j.cub.2017.06.071](https://doi.org/10.1016/j.cub.2017.06.071) |
| de Rooij 2024 | de Rooij J. 2024. Bringing fossils back to life: new insights on the biology of the iconic dinosaur *Triceratops*. PhD thesis, Utrecht University. [10.33540/2206](https://doi.org/10.33540/2206) |
| Dempsey et al. 2025 | Dempsey M, Cross SRR, Maidment SCR, Hutchinson JR, Bates KT. 2025. New perspectives on body size and shape evolution in dinosaurs. Biological Reviews 100:1829-1860. [10.1111/brv.70026](https://doi.org/10.1111/brv.70026) |
| Enriquez et al. 2025 | Enriquez NJ, Campione NE, Hendrickx C, Bell PR. 2025. Epidermal scale growth, allometry and function in non-avian dinosaurs and extant reptiles. Journal of Anatomy 247:250-283. [10.1111/joa.14247](https://doi.org/10.1111/joa.14247) |
| Forster 1996 | Forster CA. 1996. Species resolution in *Triceratops*: cladistic and morphometric approaches. Journal of Vertebrate Paleontology 16:259-270. [10.1080/02724634.1996.10011313](https://doi.org/10.1080/02724634.1996.10011313). Not opened |
| Fujiwara 2009 | Fujiwara S. 2009. A reevaluation of the manus structure in *Triceratops* (Ceratopsia: Ceratopsidae). Journal of Vertebrate Paleontology 29:1136-1147. [10.1671/039.029.0406](https://doi.org/10.1671/039.029.0406). Abstract only |
| Fujiwara and Hutchinson 2012 | Fujiwara S, Hutchinson JR. 2012. Elbow joint adductor moment arm as an indicator of forelimb posture in extinct quadrupedal tetrapods. Proceedings of the Royal Society B 279:2561-2570. [10.1098/rspb.2012.0190](https://doi.org/10.1098/rspb.2012.0190) |
| Genin et al. 2010 | Genin JJ, Willems PA, Cavagna GA, Lair R, Heglund NC. 2010. Biomechanics of locomotion in Asian elephants. Journal of Experimental Biology 213:694-706. [10.1242/jeb.035436](https://doi.org/10.1242/jeb.035436) |
| Greenfield 2019 | Greenfield T. 2019. *Triceratops* skin photos. Blog Incertae Sedis, not peer reviewed. [Page](https://incertaesedisblog.wordpress.com/2019/11/26/triceratops-skin-photos/) |
| Hatcher et al. 1907 | Hatcher JB, Marsh OC, Lull RS. 1907. The Ceratopsia. US Geological Survey Monograph 49. [10.3133/m49](https://doi.org/10.3133/m49). [Scanned book](https://archive.org/details/ceratopsia00hatc) |
| Hay 1909 | Hay OP. 1909. On the skull and the brain of *Triceratops*, with notes on the brain-cases of *Iguanodon* and *Megalosaurus*. Proceedings of the United States National Museum 36:95-108. [10.5479/si.00963801.36-1660.95](https://doi.org/10.5479/si.00963801.36-1660.95). [Scanned paper](https://archive.org/details/biostor-79175) |
| Herne et al. 2026 | Herne MC, Bevitt JJ, Milan L, Hocknull SA, Tait AM, Allen CM, Rozefelds AC, Molnar RE, Weisbecker V, Bell PR. 2026. Cranial anatomy, palaeoneurology, palaeobiology and stratigraphic age of the large-bodied ornithopod, *Muttaburrasaurus langdoni* Bartholomai and Molnar, 1981, from the mid-Cretaceous of Australia. PeerJ 14:e20794. [10.7717/peerj.20794](https://doi.org/10.7717/peerj.20794) |
| Hieronymus et al. 2009 | Hieronymus TL, Witmer LM, Tanke DH, Currie PJ. 2009. The facial integument of centrosaurine ceratopsids: morphological and histological correlates of novel skin structures. The Anatomical Record 292:1370-1396. [10.1002/ar.20985](https://doi.org/10.1002/ar.20985) |
| Horner and Goodwin 2006 | Horner JR, Goodwin MB. 2006. Major cranial changes during *Triceratops* ontogeny. Proceedings of the Royal Society B 273:2757-2761. [10.1098/rspb.2006.3643](https://doi.org/10.1098/rspb.2006.3643). Abstract only |
| Hutchinson and Pringle 2024 | Hutchinson JR, Pringle EV. 2024. Footfall patterns and stride parameters of common hippopotamus (*Hippopotamus amphibius*) on land. PeerJ 12:e17675. [10.7717/peerj.17675](https://doi.org/10.7717/peerj.17675) |
| Hutchinson et al. 2006 | Hutchinson JR, Schwerda D, Famini DJ, Dale RHI, Fischer MS, Kram R. 2006. The locomotor kinematics of Asian and African elephants: changes with speed and size. Journal of Experimental Biology 209:3812-3827. [10.1242/jeb.02443](https://doi.org/10.1242/jeb.02443) |
| Johnson 2006 | Johnson KR. 2006. Paleobotany of an extraordinary pond deposit from the middle Hell Creek Formation (upper Maastrichtian; Upper Cretaceous) of Harding County, northwestern South Dakota. Geological Society of America Abstracts with Programs 38(7):380. [Abstract](https://gsa.confex.com/gsa/2006AM/webprogram/Paper116412.html). Printed as an abstract only |
| Larson et al. 2007 | Larson P, Larson M, Ott C, Bakker R. 2007. Skinning a *Triceratops*. Journal of Vertebrate Paleontology 27(3), supplement: 104A. Not found |
| Live Science 2022 | Weisberger M. 2022. Meet "Horridus," one of the most complete *Triceratops* fossils ever found. Live Science. [News report](https://www.livescience.com/horridus-triceratops-display-melbourne-museum). The skeleton is Museums Victoria P 256878 |
| Lockley and Hunt 1995 | Lockley MG, Hunt AP. 1995. Ceratopsid tracks and associated ichnofauna from the Laramie Formation (Upper Cretaceous: Maastrichtian) of Colorado. Journal of Vertebrate Paleontology 15:592-614. [10.1080/02724634.1995.10011251](https://doi.org/10.1080/02724634.1995.10011251). Not opened |
| Longrich and Field 2012 | Longrich NR, Field DJ. 2012. *Torosaurus* is not *Triceratops*: ontogeny in chasmosaurine ceratopsids as a case study in dinosaur taxonomy. PLOS ONE 7:e32623. [10.1371/journal.pone.0032623](https://doi.org/10.1371/journal.pone.0032623) |
| Loscher et al. 2016 | Loscher DM, Meyer F, Kracht K, Nyakatura JA. 2016. Timing of head movements is consistent with energy minimization in walking ungulates. Proceedings of the Royal Society B 283:20161908. [10.1098/rspb.2016.1908](https://doi.org/10.1098/rspb.2016.1908) |
| Lyson and Longrich 2011 | Lyson TR, Longrich NR. 2011. Spatial niche partitioning in dinosaurs from the latest Cretaceous (Maastrichtian) of North America. Proceedings of the Royal Society B 278:1158-1164. [10.1098/rspb.2010.1444](https://doi.org/10.1098/rspb.2010.1444) |
| Maganuco et al. 2026 | Maganuco S, Fabbri M, Bindellini G, Borchi F, Manucci F, Ji Z, Duan E, Lania A, Auditore M, Knötschke N, Warner J, Schicker-Siber Y, Fang F, Ibrahim N. 2026. A gigantic specimen of *Triceratops prorsus* with implications for the anatomy, body size, and palaeobiology of the species (Ceratopsia, Chasmosaurinae). Swiss Journal of Palaeontology 145:1247-1272. [10.3897/sjp.145.209325](https://doi.org/10.3897/sjp.145.209325) |
| Osborn 1933 | Osborn HF. 1933. Mounted skeleton of *Triceratops elatus*. American Museum Novitates 654:1-14. [Scanned paper](https://archive.org/details/mountedskeletonno65osbo) |
| Paul and Christiansen 2000 | Paul GS, Christiansen P. 2000. Forelimb posture in neoceratopsian dinosaurs: implications for gait and locomotion. Paleobiology 26:450-465. [10.1666/0094-8373(2000)026<0450:fpindi>2.0.co;2](https://doi.org/10.1666/0094-8373%282000%29026%3C0450:fpindi%3E2.0.co%3B2). Abstract only |
| Rapid City Journal 2013 | Gahagan K. 2013. Replica of rare *Triceratops* skin goes on display in Hill City. Rapid City Journal. [News report](https://rapidcityjournal.com/news/replica-of-rare-triceratops-skin-goes-on-display-in-hill/article_2b66c924-bcce-5c0d-bcbb-806cec3d1209.html). Only its photographs and captions were used |
| Sakagami and Kawabe 2020 | Sakagami R, Kawabe S. 2020. Endocranial anatomy of the ceratopsid dinosaur *Triceratops* and interpretations of sensory and motor function. PeerJ 8:e9888. [10.7717/peerj.9888](https://doi.org/10.7717/peerj.9888) |
| Sharpe et al. 2025 | Sharpe HS, Wang Y, Dudgeon TW, Powers MJ, Whitebone SA, Coppock CC, Dyer AD, Sullivan C. 2025. Skull morphology and histology indicate the presence of an unexpected buccal soft tissue structure in dinosaurs. Journal of Anatomy 247:790-818. [10.1111/joa.14242](https://doi.org/10.1111/joa.14242) |
| The scan | Smithsonian Institution 3D Digitization. *Triceratops horridus* Marsh, 1889, "Hatcher" (USNM PAL 500000), CC0. [Scan](https://3d.si.edu/object/3d/triceratops-horridus-marsh-1889%3Ad8c623be-4ebc-11ea-b77f-2e728ce88125). Articles of the museum beside it give the age ("About *Triceratops*"), the ten animals and the enlarged skull ("Are These Fossils Real?") and the casts ("How We Created a Digital *Triceratops*") |
| Theurer et al. 2026 | Theurer B, Tanke DH, Bastiaans D, Nguyen K, Currie P, Sullivan C. 2026. Morphology and articular configuration of the ceratopsid (Dinosauria: Ornithischia) lower hindlimb as revealed by a specimen from the Upper Cretaceous Dinosaur Park Formation of southern Alberta, Canada. PLOS ONE 21:e0353362. [10.1371/journal.pone.0353362](https://doi.org/10.1371/journal.pone.0353362) |
| Thompson and Holmes 2007 | Thompson S, Holmes R. 2007. Forelimb stance and step cycle in *Chasmosaurus irvinensis* (Dinosauria: Neoceratopsia). Palaeontologia Electronica 10(1):5A. [Paper](https://palaeo-electronica.org/2007_1/step/) |
| Vinther et al. 2016 | Vinther J, Nicholls R, Lautenschlager S, Pittman M, Kaye TG, Rayfield E, Mayr G, Cuthill IC. 2016. 3D camouflage in an ornithischian dinosaur. Current Biology 26:2456-2462. [10.1016/j.cub.2016.06.065](https://doi.org/10.1016/j.cub.2016.06.065) |
| Vinther et al. 2021 | Vinther J, Nicholls R, Kelly DA. 2021. A cloacal opening in a non-avian dinosaur. Current Biology 31:R182-R183. [10.1016/j.cub.2020.12.039](https://doi.org/10.1016/j.cub.2020.12.039). Abstract only |
| Witmer 2001 | Witmer LM. 2001. Nostril position in dinosaurs and other vertebrates and its significance for nasal function. Science 293:850-853. [10.1126/science.1062681](https://doi.org/10.1126/science.1062681) |
