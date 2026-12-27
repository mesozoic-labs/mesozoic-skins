# How this Triceratops was made

This is an adult *Triceratops horridus*, a plant-eater that lived in the west of North America 68 to 66 million years
ago: 6.8 m from beak to tail tip, 2.6 m high at the back and about 5.8 tonnes. It is built on "Hatcher" (USNM PAL
500000), a skeleton put together from about ten animals, whose scan the Smithsonian made free for any use. Its skin
follows "Lane" (HMNS PV.1506), a skeleton of the same species that was found with large pieces of its skin.

The long bones, the shape of the skull and the scales of the flanks are known well. How thick the flesh was, how the
forelegs were held and how far the horns grew beyond their bone are not. Nothing is known about the color.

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
with its own scale. **Estimated** means scaled, computed or taken from relatives. **Chosen** means that no fossil
decides it. A range that "can be defended" was worked out here and is not published. "The scan" is that of "Hatcher".
Codes such as USNM 2100 are the catalog numbers of fossils in museums.

| Feature | This animal | Basis |
| --- | --- | --- |
| Length | 6.8 m in a straight line from beak to tail tip. The brow horns reach about 0.3 m farther | Estimated from the scan with its head lowered and its tail completed. 6.6 to 7.4 m can be defended |
| Weight | About 5.8 tonnes, a little less than half of it on the hands | Estimated from the volume of this body and the densities that Dempsey et al. 2025 assume for its parts. See [below](#where-the-sources-disagree) |
| Hind legs | Thigh bone 1.16 m long, hip joint 2.06 m above the ground, knee bent to 146 degrees, ankle to 134 | Thigh bone measured on the scan. In a bone bed with at least five animals of the same species it is 1.00 to 1.13 m long: de Rooij 2024. The pose is chosen. From the side it is close to a digital skeleton of SMA 0401, which belongs to the other species, *T. prorsus*: Maganuco et al. 2026. They spread the thighs by about 20 degrees. Here it is 9.5, because 20 would set the feet wider than the trackways of up to 1.25 m that they quote |
| Forelegs | Upper arm bone 0.79 m long, shoulder joint 1.27 m above the ground, elbow bent to 112 degrees and pointing a little outward | Bone measured on the scan. The pose is chosen, see [below](#where-the-sources-disagree). 0.99 to 1.35 m can be defended for the shoulder joint |
| Skull | 1.9 m from the beak to the upper corner of the frill, frill 1.4 m wide, upper teeth sloping 30 degrees down | Measured on the bare skull of this mount, USNM 2100: 1.88 m long, 1.31 m wide, Hatcher et al. 1907. The scan, reduced to the size of that skull, is 1.36 m wide. Skin and horn caps add the rest. The slope is chosen, see [below](#where-the-sources-disagree). 10 to 45 degrees can be defended |
| Brow horns | 0.9 m long above the eye socket, tips 0.76 m apart | The bone inside is measured on this skull: 0.70 m, Hatcher et al. 1907. The rest is chosen. The horn is 1.3 times as long as its bone, the average of the six cattle horns with the longest bones in the data of Brown 2017, computed here. 1.15 to 1.5 can be defended. The horns of the scan rise the least of six skulls. These rise by about 45 degrees from the line of the teeth, near the middle of the six. Hatcher et al. 1907 give 45 for *Triceratops* |
| Nose horn | 18 cm high, short and blunt | Estimated from the bone inside, 11 to 14 cm high in four animals of this species: Hatcher et al. 1907, Bell et al. 2022. It is lower in two others. The nose horn of the scan is plaster. A long one marks *T. prorsus* |
| Cheek horns | 0.83 m from tip to tip | Chosen, 0.66 to 0.95 m can be defended. In the scan they span half the length of the skull, in four other skulls little more than a third: Hatcher et al. 1907 |
| Beak and mouth | A hooked beak with a blunt edge. The jaw opens up to 20 degrees | Hatcher et al. 1907 describe the blunt edge for this species. Skin closes the gap between cheek horn and jaw, because scars on the bones of relatives point to a band of tissue there: Sharpe et al. 2025. That band is no evidence for a cheek farther forward, so there is none. The teeth stand deep inside and show only when the mouth is open. The lips and the thickness of the horn are chosen |
| Eyes, nostrils and ears | Eyeballs 85 mm wide. Nostrils about 80 by 50 mm, low at the front of the large opening in the bone. Each ear a slit about 2 cm long behind the cheek horn | Eyes: chosen, 60 to 105 mm can be defended. The bony sockets of five skulls are 110 to 185 mm across: Hatcher et al. 1907. Nostrils: estimated from Witmer 2001. Ears: their place is estimated from Hay 1909, their size is chosen |
| Frill | Thin skin with small scales over the bone. Along the edge 19 low pieces of bone, each under a cap of horn | Skin: estimated from a small piece of scaly skin found with the frill of CMN FV 56508, listed as *T. prorsus*: Bell et al. 2022. They print no size, so the 4 mm used here are a guess. Pieces: measured, counted on plate XXX of Hatcher et al. 1907, which shows this skull. In young animals they are triangles with a narrow base: Horner and Goodwin 2006, Longrich and Field 2012. The caps are estimated |
| Trunk and neck | Trunk about 1.4 m wide, hips and thighs 1.6 m, belly 0.80 m above the ground. The frill hides most of the neck | The width of the hips is estimated from the scan, the rest is chosen. The better, left side of the scan gives 1.2 m over the ribs when doubled. No fossil shows how low the belly hung, so it follows two outlines of SMA 0401 in Maganuco et al. 2026. 0.75 to 0.92 m can be defended |
| Tail | 2.5 m long, hanging at first and level at its end. The opening under its root is a slit along the body | Estimated, 2.2 to 2.8 m can be defended. No complete *Triceratops* tail is known. The number of vertebrae, 46, is that of AMNH 5351, a *Centrosaurus*, another horned dinosaur: Brown 1917. The curve is chosen. The slit follows *Psittacosaurus*, a small early relative: Bell et al. 2022 |
| Hind feet | Four hoofed toes on a thick pad, print about 0.55 by 0.5 m | Estimated from the scan, 0.48 to 0.65 m can be defended for the length. The bones above the toes stand pressed together, as in UALVP 42, another horned dinosaur: Theurer et al. 2026. Smaller relatives left prints of 0.64 to 0.75 m in soft ground: Bell et al. 2025 |
| Hands | Five fingers, hooves on the first three, print about 0.4 m long and wide | Hooves: Fujiwara 2009. The print is chosen, because no measured hand print of a horned dinosaur could be opened. 0.27 to 0.48 m can be defended for the length, 0.36 to 0.49 m for the width |
| Scales of back and upper flanks | About 55 mm wide, most with five or six sides | Measured on "Lane": 47 scales in Figure 9k of Bell et al. 2022 are 33 to 79 mm wide, 56 mm on average. The authors give up to 90 mm. The picture shows the flank. The back is given the same scales |
| Large scales | About 115 mm wide on back and upper flanks, 90 to 130 mm elsewhere, scattered without rows about 20 cm apart. Each has one blunt cone, 12 to 26 mm high on a scale of 115 mm. Beside the ridge of the back the cones are lower, and none stands on the ridge | Back and upper flanks measured on "Lane": more than 100 mm wide, cones 10 to 30 mm high, Bell et al. 2022. Elsewhere the widths are estimated or chosen. The heights used here are chosen. The authors give an even spacing of 15 to 20 cm. Photographs show an uneven one, which is followed here. The authors find it unlikely that the cones carried bristles, so there are none |
| Other scales | 84 mm on the rump, 40 on the lower flanks, 36 to 45 on the neck, 28 on the belly, 24 to 50 on the legs | Estimated. Rump: photograph of a cast of "Lane", Greenfield 2019. The rest is scaled from relatives: Bell et al. 2022, Enriquez et al. 2025. Snout, eyelids and throat are chosen |
| Rows of large scales on the head | On each side three over the eye and five behind it, five along the middle of the frill, one between beak and nose horn | Estimated from marks on the skulls of relatives: Hieronymus et al. 2009 |
| Color | Gray-brown, darker on back and face, paler on the belly, two rust fields on the frill | Chosen. No pigment has been reported from *Triceratops* |
| Joints | The neck bends 35 degrees down, 10 up and 25 to each side. The head bends 30 down, 20 up and 10 to each side, and rolls by 20. The tail swings 30 to each side. The elbow moves between 80 and 150 degrees, the knee between 120 and 155, the ankle between 110 and 150. The rest is in `adult.json`, part `movement`. The trunk stays stiff | Chosen. No published ranges for *Triceratops* could be opened. Bony tendons ran along the back of YPM 1834, today *T. prorsus*, and along the hips of USNM 4928, today *T. horridus*: Hatcher et al. 1907 |
| Slow walk | 0.58 m/s with strides of 1.65 m, each foot on the ground for 77 to 78 percent of the time | Chosen. The stride follows a trackway of a horned dinosaur: Lockley and Hunt 1995, as scaled by Thompson and Holmes 2007. The order of the feet follows elephants: Hutchinson et al. 2006. Hippopotamuses set diagonal feet down at about the same time: Hutchinson and Pringle 2024 |
| Balance in the walk | The ground always pushes inside the area that the standing feet enclose, at least 12 cm from its edge. The body sways 0.27 m from side to side and rises and falls by 3 cm | Calculated from the weight of all parts. It sways so far because the feet stand wide apart. Asian elephants at this speed rise and fall by 1 to 4 cm: Genin et al. 2010, read off their figures |
| Head in the walk | It nods by up to 7 degrees and is lowest while one hand stands alone | Estimated from walking hoofed animals: Loscher et al. 2016. How far it nods is chosen |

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
- **Abstract only:** Fujiwara 2009 on the hooves of the hand, Paul and Christiansen 2000 and Fujiwara and Hutchinson
  2012 on the forelegs, Horner and Goodwin 2006 on the edge of the frill, Loscher et al. 2016 on the nod of the head.
- **Not opened:** Lockley and Hunt 1995, known here only through later papers, and Forster 1996, who separates the two
  species by measurements. The marks used here, a short nose horn and a blunt beak, come from Hatcher et al. 1907.

### Not known, so chosen

- **Color.** Dark above and pale below follows *Psittacosaurus*: Vinther et al. 2016. The rust fields are invented.
- **Folds.** No fossil shows them. They follow rhinoceroses and elephants.
- **Flat and domed scales.** "Lane" has both. Where each kind lies is chosen. Shadows on photos hint at their height.
- **Hooves, pads, eyelids, lips and tongue:** their shape. Also the rows of scales over the toes, wear, dust and mud.
- **Movement drawn by eye:** the swing of shoulder blades and tail, the look to one side, the small differences between
  the three strides, and how the animal stands and grazes. The arm does not quite follow the casts of Thompson and
  Holmes 2007: when the hand lands, the upper arm slopes 64 degrees down instead of 43.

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

## Sources

| Named here | Work |
| --- | --- |
| Bell et al. 2022 | Bell PR, Hendrickx C, Pittman M, Kaye TG, Mayr G. 2022. The exquisitely preserved integument of *Psittacosaurus* and the scaly skin of ceratopsian dinosaurs. Communications Biology 5:809. [10.1038/s42003-022-03749-3](https://doi.org/10.1038/s42003-022-03749-3) |
| Bell et al. 2025 | Bell PR et al. 2025. A ceratopsid-dominated tracksite from the Dinosaur Park Formation (Campanian) at Dinosaur Provincial Park, Alberta, Canada. PLOS ONE. [10.1371/journal.pone.0324913](https://doi.org/10.1371/journal.pone.0324913) |
| Black Hills Institute | Triceratops sp. LANE Skin Impression, Display Replica, BHI #100129206. [Shop page](https://fossilcatalog.com/products/triceratops-sp-lane-skin-impression-display-replica) |
| Brown 1917 | Brown B. 1917. A complete skeleton of the horned dinosaur *Monoclonius*, and description of a second skeleton showing skin impressions. Bulletin of the American Museum of Natural History 37:281-306. The skeleton is called *Centrosaurus* today |
| Brown 2017 | Brown CM. 2017. An exceptionally preserved armored dinosaur reveals the morphology and allometry of osteoderms and their horny epidermal coverings. PeerJ 5:e4066. [10.7717/peerj.4066](https://doi.org/10.7717/peerj.4066) |
| de Rooij 2024 | de Rooij J. 2024. Bringing fossils back to life: New insights on the biology of the iconic dinosaur Triceratops. PhD thesis, Utrecht University. [10.33540/2206](https://doi.org/10.33540/2206) |
| Dempsey et al. 2025 | Dempsey M, Cross S, Maidment S, Hutchinson JR, Bates KT. 2025. New perspectives on body size and shape evolution in dinosaurs. Biological Reviews 100:1829. [10.1111/brv.70026](https://doi.org/10.1111/brv.70026) |
| Enriquez et al. 2025 | Enriquez NJ, Campione NE, Hendrickx C, Bell PR. 2025. Epidermal scale growth, allometry and function in non-avian dinosaurs and extant reptiles. Journal of Anatomy 247:250. [10.1111/joa.14247](https://doi.org/10.1111/joa.14247) |
| Forster 1996 | Forster CA. 1996. Species resolution in *Triceratops*: cladistic and morphometric approaches. Journal of Vertebrate Paleontology 16:259-270. [10.1080/02724634.1996.10011313](https://doi.org/10.1080/02724634.1996.10011313). Not opened |
| Fujiwara 2009 | Fujiwara S. 2009. A reevaluation of the manus structure in *Triceratops* (Ceratopsia: Ceratopsidae). Journal of Vertebrate Paleontology 29:1136-1147. [10.1671/039.029.0406](https://doi.org/10.1671/039.029.0406). Abstract only |
| Fujiwara and Hutchinson 2012 | Fujiwara S, Hutchinson JR. 2012. Elbow joint adductor moment arm as an indicator of forelimb posture in extinct quadrupedal tetrapods. Proceedings of the Royal Society B 279:2561-2570. [10.1098/rspb.2012.0190](https://doi.org/10.1098/rspb.2012.0190). Abstract only |
| Genin et al. 2010 | Genin JJ, Willems PA, Cavagna GA, Lair R, Heglund NC. 2010. Biomechanics of locomotion in Asian elephants. Journal of Experimental Biology 213:694-706. [10.1242/jeb.035436](https://doi.org/10.1242/jeb.035436) |
| Greenfield 2019 | Greenfield T. 2019. Triceratops skin photos. Blog Incertae Sedis, not peer reviewed. [Page](https://incertaesedisblog.wordpress.com/2019/11/26/triceratops-skin-photos/) |
| Hatcher et al. 1907 | Hatcher JB, Marsh OC, Lull RS. 1907. The Ceratopsia. US Geological Survey Monograph 49. [Scanned book](https://archive.org/details/ceratopsia00hatc) |
| Hay 1909 | Hay OP. 1909. On the skull and the brain of *Triceratops*, with notes on the brain-cases of *Iguanodon* and *Megalosaurus*. Proceedings of the United States National Museum 36:95-108. [Scanned paper](https://archive.org/details/biostor-79175) |
| Hieronymus et al. 2009 | Hieronymus TL, Witmer LM, Tanke DH, Currie PJ. 2009. The facial integument of centrosaurine ceratopsids: morphological and histological correlates of novel skin structures. The Anatomical Record 292:1370-1396. [10.1002/ar.20985](https://doi.org/10.1002/ar.20985) |
| Horner and Goodwin 2006 | Horner JR, Goodwin MB. 2006. Major cranial changes during *Triceratops* ontogeny. Proceedings of the Royal Society B 273:2757-2761. [10.1098/rspb.2006.3643](https://doi.org/10.1098/rspb.2006.3643). Abstract only |
| Hutchinson and Pringle 2024 | Hutchinson JR, Pringle E. 2024. Footfall patterns and stride parameters of common hippopotamus (*Hippopotamus amphibius*) on land. PeerJ 12:e17675. [10.7717/peerj.17675](https://doi.org/10.7717/peerj.17675) |
| Hutchinson et al. 2006 | Hutchinson JR et al. 2006. The locomotor kinematics of Asian and African elephants: changes with speed and size. Journal of Experimental Biology 209:3812-3827. [10.1242/jeb.02443](https://doi.org/10.1242/jeb.02443) |
| Larson et al. 2007 | Larson, Larson, Ott, Bakker. 2007. Skinning a *Triceratops*. Journal of Vertebrate Paleontology 27(3), supplement: 104A. Not found |
| Live Science 2022 | "Horridus," one of the most complete *Triceratops* fossils ever found (Museums Victoria P 256878). [News report](https://www.livescience.com/horridus-triceratops-display-melbourne-museum) |
| Lockley and Hunt 1995 | Lockley MG, Hunt AP. 1995. Ceratopsid tracks and associated ichnofauna from the Laramie Formation (Upper Cretaceous: Maastrichtian) of Colorado. Journal of Vertebrate Paleontology 15:592-614. Not opened |
| Longrich and Field 2012 | Longrich NR, Field DJ. 2012. *Torosaurus* is not *Triceratops*: ontogeny in chasmosaurine ceratopsids as a case study in dinosaur taxonomy. PLoS ONE 7:e32623. [10.1371/journal.pone.0032623](https://doi.org/10.1371/journal.pone.0032623) |
| Loscher et al. 2016 | Loscher DM et al. 2016. Timing of head movements is consistent with energy minimization in walking ungulates. Proceedings of the Royal Society B 283:20161908. [10.1098/rspb.2016.1908](https://doi.org/10.1098/rspb.2016.1908). Abstract only |
| Maganuco et al. 2026 | Maganuco S, Fabbri M, Bindellini G, Borchi F, Manucci F, et al. 2026. A gigantic specimen of *Triceratops prorsus* with implications for the anatomy, body size, and palaeobiology of the species (Ceratopsia, Chasmosaurinae). Swiss Journal of Palaeontology 145:1247-1272. [10.3897/sjp.145.209325](https://doi.org/10.3897/sjp.145.209325) |
| Paul and Christiansen 2000 | Paul GS, Christiansen P. 2000. Forelimb posture in neoceratopsian dinosaurs: implications for gait and locomotion. Paleobiology 26:450-465. Abstract only |
| Rapid City Journal 2013 | Replica of rare triceratops skin goes on display in Hill City. [News report](https://rapidcityjournal.com/news/replica-of-rare-triceratops-skin-goes-on-display-in-hill/article_2b66c924-bcce-5c0d-bcbb-806cec3d1209.html) |
| Sakagami and Kawabe 2020 | Sakagami R, Kawabe S. 2020. Endocranial anatomy of the ceratopsid dinosaur *Triceratops* and interpretations of sensory and motor function. PeerJ 8:e9888. [10.7717/peerj.9888](https://doi.org/10.7717/peerj.9888) |
| Sharpe et al. 2025 | Sharpe HS et al. 2025. Skull morphology and histology indicate the presence of an unexpected buccal soft tissue structure in dinosaurs. Journal of Anatomy. [10.1111/joa.14242](https://doi.org/10.1111/joa.14242) |
| The scan | Smithsonian Institution 3D Digitization. *Triceratops horridus* Marsh, 1889, "Hatcher" (USNM PAL 500000), CC0. [Scan](https://3d.si.edu/object/3d/triceratops-horridus-marsh-1889%3Ad8c623be-4ebc-11ea-b77f-2e728ce88125). Articles of the museum beside it give the age ("About *Triceratops*"), the ten animals and the enlarged skull ("Are These Fossils Real?") and the casts ("How We Created a Digital *Triceratops*") |
| Theurer et al. 2026 | Theurer B, Tanke DH, Bastiaans D, Nguyen K, Currie P, Sullivan C. 2026. Morphology and articular configuration of the ceratopsid (Dinosauria: Ornithischia) lower hindlimb as revealed by a specimen from the Upper Cretaceous Dinosaur Park Formation of southern Alberta, Canada. PLOS ONE 21. [10.1371/journal.pone.0353362](https://doi.org/10.1371/journal.pone.0353362) |
| Thompson and Holmes 2007 | Thompson S, Holmes R. 2007. Forelimb stance and step cycle in *Chasmosaurus irvinensis* (Dinosauria: Neoceratopsia). Palaeontologia Electronica 10(1):5A. [Paper](https://palaeo-electronica.org/2007_1/step/) |
| Vinther et al. 2016 | Vinther J, Nicholls R, Lautenschlager S, Pittman M, Kaye TG, Rayfield E, Mayr G, Cuthill IC. 2016. 3D camouflage in an ornithischian dinosaur. Current Biology 26:2456-2462. [10.1016/j.cub.2016.06.065](https://doi.org/10.1016/j.cub.2016.06.065) |
| Witmer 2001 | Witmer LM. 2001. Nostril position in dinosaurs and other vertebrates and its significance for nasal function. Science 293:850-853. [10.1126/science.1062681](https://doi.org/10.1126/science.1062681) |
