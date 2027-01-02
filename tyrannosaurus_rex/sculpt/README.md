# How this T. rex was made

This is an adult *Tyrannosaurus rex* the size of "Sue" (FMNH PR 2081): 12.3 m long, 3.0 m high at the hips and about
9.2 tonnes. `adult.json` holds the measurements it was built to, each with its source. The scripts shape, unwrap and
paint the animal in `../tyrannosaurus_rex.blend`, which Git LFS stores. Run them to build that
file, and to change the anatomy or the skin pattern everywhere at once.

What is known stands under [Evidence](#evidence), what had to be assumed and the reason for it under
[Assumptions, and why](#assumptions-and-why), and every work that was used under [References](#references).

```bash
python3.13 -m venv venv
venv/bin/pip install bpy==5.2.6 mujoco==3.10.0 numpy numba scipy scikit-image pillow
venv/bin/python make.py form OUT      # sculpt the shape: OUT/form.npz
venv/bin/python make.py rig OUT       # skeleton, walk and joint sweep: OUT/rig.npz, OUT/walk.npz
venv/bin/python make.py skin OUT      # adult proportions, bone weights, UV map and textures: OUT/skin.npz, OUT/textures/
venv/bin/python make.py blend OUT     # everything in one file: OUT/animal.blend
```

The steps take about 6 minutes on four cores. `OUT/animal.blend` holds no hand edits, and each rebuild overwrites it. To
use it, keep your painted `.blend` under another name, copy `animal.blend` over `../tyrannosaurus_rex.blend` and export
the skin. Then `venv/bin/python make.py model OUT ../demo_skin` rewrites `../adult.xml` and `../walk.npz`.

| File | What it holds |
| --- | --- |
| `adult.json`, `adult.py` | The measurements, and the code that gives the sculpt those proportions |
| `skeleton.py` | The MuJoCo display model, the walk and the joint sweep |
| `head.py`, `torso.py`, `legs.py`, `arms.py` | The anatomy: bones, muscles, folds and claws |
| `paint.py` | Scales, wrinkles, colors, pattern and dirt |
| `parts.py` | Eyes and claw textures |
| `beauty.py` | Skin material, light, trees, ground and camera |
| `rigging.py` | How the skin follows each bone |
| `field.py`, `mesh.py`, `unwrap.py`, `animal.py`, `make.py` | The tools the others use |

The anatomy files work in millimeters on the skeleton of the training model as it was up to physics r12, at about a
quarter of life size. Its legs were about a third too long for an adult.
`adult.py` then moves every part to its measured place, in meters. `clay.py` renders the shape before that step, which
makes the anatomy easier to judge.

## Evidence

"Measured" means a paper or its data was opened and gives the number. "Estimated" means it was scaled from another
animal or read from a drawing. What no fossil decides is listed [further down](#assumptions-and-why).

| Feature | This animal | Basis |
| --- | --- | --- |
| Length along the spine | 12.29 m | Measured, Sue: Hutchinson et al. 2011. Behind its 27th bone the tail is reconstructed. The parts, read off figures, add up to 0.19 m less, so neck, trunk and root of the tail were each made a little longer |
| Leg joints | 1.12, 1.13 and 0.63 m apart | Measured, "Stan" (BHI 3033): data of Sellers et al. 2017, scaled to Sue by thigh bone length |
| Hip height | 2.98 m in the modeling pose, 2.94 m standing, 2.87 m on average in the walk | Estimated from those lengths and the leg angles of *Daspletosaurus*: Bishop et al. 2018 |
| Upper arm bone | 0.39 m | Measured, Sue: data of Palma Liberona et al. 2019 |
| Hand | Two fingers, claws about 0.12 m | Estimated from a young *Albertosaurus*: Mallon et al. 2020 |
| Palms face each other | | Senter and Robins 2015 |
| Head | 1.33 m from the front teeth to the jaw joint | Measured, Sue: Gignac and Erickson 2017. Outline from their scan of Stan |
| Trunk outline | Chest 1.45 m wide, 1.94 m deep | Estimated from Bates et al. 2009, Snively et al. 2019 and Hutchinson et al. 2011. The older mount of Sue is wider, which Hutchinson calls an artifact |
| Belly without a tucked waist | | The belly ribs link breastbone and pubis: Bates et al. 2009 |
| Thick tail base | 0.75 m wide | Estimated from the same models. The muscle from tail to thigh fills it: Persons and Currie 2011 |
| Foot | 0.80 m long, toes 57 degrees apart | Estimated from tracks of smaller tyrannosaurs (McCrea et al. 2014) and Stan |
| Eye | 12.5 cm eyeball, 53 degrees off straight ahead | Estimated from the skull |
| Flat scales, armor-like skin on the snout and brow, horn behind the eye | | Estimated from the bone texture of *Daspletosaurus*: Carr et al. 2017 |
| Tiny scales on the body | | Measured on "Wyrex" (HMNS 2006.1743.01), another *T. rex*: scales of 1 mm or less in clusters about 7 mm wide, from neck, hip and tail. Bell et al. 2017. One painted scale stands for a whole cluster |
| Slow walk | 1.28 m/s with 3.6 m strides, feet nearly in line | Estimated from separate studies. Speed: van Bijlert et al. 2021, who pair it with 3.9 m strides. The 3.6 m were chosen at the short end of what tracks show: a smaller animal in McCrea et al. 2014, which walked faster, made strides of about 3.5 m. The narrow track follows the same tracks |
| Balance in the walk | The feet carry the body within about 10 cm of its center of mass | Calculated from this skin, the tissue densities in `adult.json` and an assumed roll of the load from heel to toes. The center of mass lies 0.39 m ahead of the hips. Hutchinson et al. 2011 give 0.57 to 0.80 m for Sue and 0.38 to 0.57 m for three other adults, so this one is at the rear edge |
| The heel lifts while the front of the toes stays down | | Living ground birds: Zhang et al. 2017 |

### What could not be opened

Cullen et al. 2023 and Persons and Currie 2011 are known here only from their abstracts and from later papers. Brochu
2003, the main description of Sue, and Hutchinson and Garcia 2002 are known only from later papers, and Johnson 2006 was
printed as an abstract only. Check what rests on them before you quote it.

## Assumptions, and why

No fossil decides these points. The ones that change the look most come first. An estimate in the table above is an
assumption too: that Sue was built like the animal it was scaled from.

| Assumed | Why | What would also fit |
| --- | --- | --- |
| **Color:** gray-brown with a paler belly, faint bars on back and tail, a darker mask through the eye, dark brown horn behind it, amber eyes with round pupils | No color of *T. rex* is known. The plain gray-brown follows large living animals. The paler belly is a choice. The bars, the mask, the horn and the eyes are invented | Any other color, also one without a paler belly |
| **Closed lips** cover the teeth | Disputed. Skull length and tooth size fit together as in living monitor lizards, whose lips cover the teeth, and the fine structure of its teeth points the same way: Cullen et al. 2023 | Teeth in sight while the mouth is closed. Carr et al. 2017 drew the face without lips |
| **No feathers** | The skin known from *T. rex* and its close relatives, from neck, belly, hips and tail, has scales: Bell et al. 2017 | A partly feathered back. If these animals had feathers at all, the same study limits them to the back |
| **Flesh:** how far muscle, belly and skin stand out over the bones | No outline of the body is preserved. Trunk, tail and legs stay close to three published models: Bates et al. 2009, Hutchinson et al. 2011 and Snively et al. 2019. How far the belly hangs below its ribs, and how thick the arms are, is a judgment. The skin on the head is as thick as in Komodo dragons: Pérez et al. 2021 | A chest 1.35 to 1.65 m wide, 1.20 to 1.55 m over hips and thighs, a neck 0.62 to 1.0 m wide, a tail base of 0.53 to 0.91 m, thighs 0.30 to 0.55 m thick from side to side |
| **Leg angles:** thighs 70 degrees below level, knees bent to 139 degrees, ankles to 146 | Nearly the posture that fits the inner structure of the leg bones of its relative *Daspletosaurus* best: Bishop et al. 2018 | Hips 2.9 to 3.1 m high. That study tried thighs at 65 to 75 degrees, knees at 125 to 145 and ankles at 107.5 to 151. McCrea et al. 2014 use 110 for the knee and 140 for the ankle of a track maker, after Hutchinson and Garcia 2002 |
| **Level tail** | Van Bijlert et al. 2021 assume the same: in their model the ligaments between its bones hold it so | The tip up to half a meter below the hips |
| **Shoulders:** joints 2.2 m ahead of the hips, shoulder blades rising at 60 degrees | The sources disagree. The place follows newer reconstructions of Sue. The blades rise at 67 degrees in the drawing of Sue in Snively et al. 2019 and at 21 in Senter and Robins 2015, a value for a whole group of dinosaurs | Joints up to half a meter farther forward, as in older skeleton mounts. Blades at 21 to 67 degrees |
| **Arms:** elbow bent to 101 degrees | The angle follows the mounted skeleton of Stan, in the data of Sellers et al. 2017. The arms stand 5 to 12 cm farther out than in the sources, because they would sink into the ribs otherwise | 90 to 106 degrees, after Senter and Robins 2015 and White et al. 2015 |
| **Neck and head:** the curve of the neck, and the head tilted 5 degrees down | No fossil fixes the curve. With one canal of its inner ear held level, the head of *T. rex* points slightly down: Bever et al. 2011. That is a weak guide, because this canal varies a lot between dinosaurs: Marugán-Lobón et al. 2013 | The head 0 to 10 degrees down |
| **Soft parts of the face:** an eye opening of 70 by 55 mm, nostrils low at the front of the opening in the bone, the corner of the mouth 0.9 m behind the tip of the snout | Only the bone around them is known: Gignac and Erickson 2017, Carr et al. 2017 | Eyeballs of 12 to 17 cm, turned 49 to 65 degrees off straight ahead. The corner of the mouth 0.8 to 1.0 m behind the tip |
| **Horn of the claws:** makes them about 1.3 times as long as their bones | After the claws of living birds: Hedrick et al. 2019 | Not worked out |
| **Weight of the tissues:** 740 kg per cubic meter for the trunk with its lungs and air sacs, 930 for the neck, 990 for the head, 1,060 for hips, tail and limbs | After Snively et al. 2019. With them this body weighs about 9.2 tonnes | 8.3 to 9.7 tonnes, the span of the models in Snively et al. 2019. Mallon and Hone 2024 have 8.5. In Hutchinson et al. 2011 the leanest model weighs 9.5 tonnes and the fattest, meant as an extreme, 18.5 |
| **Standing pose:** the middle of each foot 0.24 m from the midline, one foot 0.65 m ahead of the other | No tyrannosaur track shows one standing still. One foot is ahead so that the inner toes have room | 0.15 to 0.25 m from the midline |
| **Walk:** the sway of body, neck and tail, the way of the foot through the air, and how long it stays on the ground, 67 percent of each stride | The sway is drawn by eye. For the rest no source is noted, and no track shows it | A foot on the ground for about 74 percent, as in ostriches at the same relative speed. No work is noted for this number |
| **How far the joints turn:** the neck, for example, 25 degrees up and down and 20 to each side | Set only to test the skin. No source is noted | Not worked out |
| **Small things:** folds, the heel pad, the wide scales on top of the toes, the size of the face scales, a low rough ridge on the snout, five healed bites on snout, jaw and cheek | Folds and scales follow living reptiles and birds. The sizes on the snout are guesses from the texture of its bone, and the size of the heel pad is a judgment. The ridge is low because it wears smooth in old adults. The bites are invented | Not worked out |
| **Surroundings:** bare earth at the edge of a conifer wood with ferns | Made for the picture. No source was used | Mostly broad-leaved trees. In the rocks that hold *T. rex*, about nine of ten kinds of leaves belong to broad-leaved plants: Johnson 2006 |

The mouth stays closed and the arms do not move, because the skeleton has no joints there. The tail bends at three
places and each toe at two, not at every bone.

## Data from others

The folder holds no scan and no picture by others, only numbers in `adult.json` that were read off published data,
figures and tables:

| In `adult.json` | Read from, and what was changed | Rights |
| --- | --- | --- |
| `joints` | Sellers et al. 2017, data file s004: joint centers of the scanned Stan, enlarged 1.0266 times. Snively et al. 2019, Fig. 1, for trunk, shoulder and base of the neck. Gignac and Erickson 2017, Figs. 2 and 3, Tables 1 and S2, for the head. Van Bijlert et al. 2021, Fig. 1, for the tail | CC BY |
| `lengths` | Hutchinson et al. 2011, Table 3: body, tail and thigh bone of Sue. Longrich et al. 2026: its shin bone. Palma Liberona et al. 2019, data file: its upper arm bone. Persons and Currie 2016 and Dececchi et al. 2020: middle foot bones of other adults, scaled by the thigh bone | CC BY. Dececchi et al. CC0 |
| `angles` | Bishop et al. 2018, Fig. 4. Senter and Robins 2015 and White et al. 2015 for the range of the elbow | CC BY |
| `body_stations`, `limb_sections` | Snively et al. 2019, Fig. 1. Bates et al. 2009, Figs. 5 and 6, enlarged 1.027 times. Hutchinson et al. 2011, Figs. 2, 3, 4 and 7. Van Bijlert et al. 2021, Fig. 1c, for the tail | CC BY |
| `head_stations` | Gignac and Erickson 2017, Snively et al. 2019, Fig. 1, and Wolff et al. 2009, Fig. 1, for the lower jaw | CC BY |
| `eye`, `nostril`, `ear`, `mouth_corner` | Gignac and Erickson 2017, Fig. 2C and the place of the last upper tooth. Snively et al. 2019, Fig. 1, for the eye. Carr et al. 2017, Fig. 4, for nostril, ear and mouth | CC BY |
| `foot`, `hand` | McCrea et al. 2014: tracks, enlarged to Sue. Sellers et al. 2017, data file s004: claw bones of the feet. Mallon et al. 2020, Table 1: proportions of the bones of toes and fingers | CC0. The second CC BY, the third CC BY-NC |
| `masses_kg` | Hutchinson et al. 2011, Tables 4 to 6. Snively et al. 2019, Table 5 and the densities. Mallon and Hone 2024, Table S1 | CC BY |

## References

A note says so if a work was used only in `adult.json`, or could not be read in full.

| Cited as | Work |
| --- | --- |
| Bates et al. 2009 | Bates KT, Manning PL, Hodgetts D, Sellers WI. 2009. Estimating mass properties of dinosaurs using laser imaging and 3D computer modelling. PLOS ONE 4:e4532. [10.1371/journal.pone.0004532](https://doi.org/10.1371/journal.pone.0004532) |
| Bell et al. 2017 | Bell PR, Campione NE, Persons WS, Currie PJ, Larson PL, Tanke DH, Bakker RT. 2017. Tyrannosauroid integument reveals conflicting patterns of gigantism and feather evolution. Biology Letters 13:20170092. [10.1098/rsbl.2017.0092](https://doi.org/10.1098/rsbl.2017.0092) |
| Bever et al. 2011 | Bever GS, Brusatte SL, Balanoff AM, Norell MA. 2011. Variation, variability, and the origin of the avian endocranium: insights from the anatomy of *Alioramus altai* (Theropoda: Tyrannosauroidea). PLOS ONE 6:e23393. [10.1371/journal.pone.0023393](https://doi.org/10.1371/journal.pone.0023393) |
| Bishop et al. 2018 | Bishop PJ, Hocknull SA, Clemente CJ, Hutchinson JR, Farke AA, Barrett RS, Lloyd DG. 2018. Cancellous bone and theropod dinosaur locomotion. Part III: inferring posture and locomotor biomechanics in extinct theropods, and its evolution on the line to birds. PeerJ 6:e5777. [10.7717/peerj.5777](https://doi.org/10.7717/peerj.5777) |
| Brochu 2003 | Brochu CA. 2003. Osteology of *Tyrannosaurus rex*: insights from a nearly complete skeleton and high-resolution computed tomographic analysis of the skull. Journal of Vertebrate Paleontology 22(sup4):1-138. [10.1080/02724634.2003.10010947](https://doi.org/10.1080/02724634.2003.10010947). Not opened |
| Carr et al. 2017 | Carr TD, Varricchio DJ, Sedlmayr JC, Roberts EM, Moore JR. 2017. A new tyrannosaur with evidence for anagenesis and crocodile-like facial sensory system. Scientific Reports 7:44942. [10.1038/srep44942](https://doi.org/10.1038/srep44942) |
| Cullen et al. 2023 | Cullen TM, Larson DW, Witton MP, Scott D, Maho T, Brink KS, Evans DC, Reisz R. 2023. Theropod dinosaur facial reconstruction and the importance of soft tissues in paleobiology. Science 379:1348-1352. [10.1126/science.abo7877](https://doi.org/10.1126/science.abo7877). Abstract only |
| Dececchi et al. 2020 | Dececchi TA, Mloszewska AM, Holtz TR, Habib MB, Larsson HCE. 2020. The fast and the frugal: divergent locomotory strategies drive limb lengthening in theropod dinosaurs. PLOS ONE 15:e0223698. [10.1371/journal.pone.0223698](https://doi.org/10.1371/journal.pone.0223698). In `adult.json`, for the length of the middle foot bone |
| Gignac and Erickson 2017 | Gignac PM, Erickson GM. 2017. The biomechanics behind extreme osteophagy in *Tyrannosaurus rex*. Scientific Reports 7:2012. [10.1038/s41598-017-02161-w](https://doi.org/10.1038/s41598-017-02161-w) |
| Hedrick et al. 2019 | Hedrick BP, Cordero SA, Zanno LE, Noto C, Dodson P. 2019. Quantifying shape and ecology in avian pedal claws: the relationship between the bony core and keratinous sheath. Ecology and Evolution 9:11545-11556. [10.1002/ece3.5507](https://doi.org/10.1002/ece3.5507) |
| Hutchinson and Garcia 2002 | Hutchinson JR, Garcia M. 2002. *Tyrannosaurus* was not a fast runner. Nature 415:1018-1021. [10.1038/4151018a](https://doi.org/10.1038/4151018a). Not opened, quoted in McCrea et al. 2014 |
| Hutchinson et al. 2011 | Hutchinson JR, Bates KT, Molnar J, Allen V, Makovicky PJ. 2011. A computational analysis of limb and body dimensions in *Tyrannosaurus rex* with implications for locomotion, ontogeny, and growth. PLOS ONE 6:e26037. [10.1371/journal.pone.0026037](https://doi.org/10.1371/journal.pone.0026037) |
| Johnson 2006 | Johnson KR. 2006. Paleobotany of an extraordinary pond deposit from the middle Hell Creek Formation (upper Maastrichtian; Upper Cretaceous) of Harding County, northwestern South Dakota. Geological Society of America Abstracts with Programs 38(7):380. [Abstract](https://gsa.confex.com/gsa/2006AM/webprogram/Paper116412.html). Printed as an abstract only |
| Lautenschlager 2022 | Lautenschlager S. 2022. Functional and ecomorphological evolution of orbit shape in Mesozoic archosaurs is driven by body size and diet. Communications Biology 5:754. [10.1038/s42003-022-03706-0](https://doi.org/10.1038/s42003-022-03706-0). In `adult.json`, for the place of the eye in its socket |
| Longrich et al. 2026 | Longrich NR, Dalman S, Lucas SG, Fiorillo AR. 2026. A large tyrannosaurid from the Late Cretaceous (Campanian) of North America. Scientific Reports 16:8371. [10.1038/s41598-026-38600-w](https://doi.org/10.1038/s41598-026-38600-w). In `adult.json`, for the length of the shin bone of Sue, which it takes from Brochu 2003 |
| Mallon and Hone 2024 | Mallon JC, Hone DWE. 2024. Estimation of maximum body size in fossil species: a case study using *Tyrannosaurus rex*. Ecology and Evolution 14:e11658. [10.1002/ece3.11658](https://doi.org/10.1002/ece3.11658) |
| Mallon et al. 2020 | Mallon JC, Bura JR, Schumann D, Currie PJ. 2020. A problematic tyrannosaurid (Dinosauria: Theropoda) skeleton and its implications for tyrannosaurid diversity in the Horseshoe Canyon Formation (Upper Cretaceous) of Alberta. The Anatomical Record 303:673-690. [10.1002/ar.24199](https://doi.org/10.1002/ar.24199) |
| Marugán-Lobón et al. 2013 | Marugán-Lobón J, Chiappe LM, Farke AA. 2013. The variability of inner ear orientation in saurischian dinosaurs: testing the use of semicircular canals as a reference system for comparative anatomy. PeerJ 1:e124. [10.7717/peerj.124](https://doi.org/10.7717/peerj.124) |
| McCrea et al. 2014 | McCrea RT, Buckley LG, Farlow JO, Lockley MG, Currie PJ, Matthews NA, Pemberton SG. 2014. A "terror of tyrannosaurs": the first trackways of tyrannosaurids and evidence of gregariousness and pathology in Tyrannosauridae. PLOS ONE 9:e103613. [10.1371/journal.pone.0103613](https://doi.org/10.1371/journal.pone.0103613) |
| Palma Liberona et al. 2019 | Palma Liberona JA, Soto-Acuña S, Mendez MA, Vargas AO. 2019. Assessment and interpretation of negative forelimb allometry in the evolution of non-avian Theropoda. Frontiers in Zoology 16:44. [10.1186/s12983-019-0342-9](https://doi.org/10.1186/s12983-019-0342-9) |
| Pérez et al. 2021 | Pérez S, Encinoso M, Corbera JA, Morales M, Arencibia A, González-Rodríguez E, Déniz S, Melián C, Suárez-Bonnet A, Jaber JR. 2021. Cranial structure of *Varanus komodoensis* as revealed by computed-tomographic imaging. Animals 11:1078. [10.3390/ani11041078](https://doi.org/10.3390/ani11041078) |
| Persons and Currie 2011 | Persons WS, Currie PJ. 2011. The tail of *Tyrannosaurus*: reassessing the size and locomotive importance of the *M. caudofemoralis* in non-avian theropods. The Anatomical Record 294:119-131. [10.1002/ar.21290](https://doi.org/10.1002/ar.21290). Abstract only |
| Persons and Currie 2016 | Persons WS, Currie PJ. 2016. An approach to scoring cursorial limb proportions in carnivorous dinosaurs and an attempt to account for allometry. Scientific Reports 6:19828. [10.1038/srep19828](https://doi.org/10.1038/srep19828). In `adult.json`, for the length of the middle foot bone |
| Sellers et al. 2017 | Sellers WI, Pond SB, Brassey CA, Manning PL, Bates KT. 2017. Investigating the running abilities of *Tyrannosaurus rex* using stress-constrained multibody dynamic analysis. PeerJ 5:e3420. [10.7717/peerj.3420](https://doi.org/10.7717/peerj.3420) |
| Senter and Robins 2015 | Senter P, Robins JH. 2015. Resting orientations of dinosaur scapulae and forelimbs: a numerical analysis, with implications for reconstructions and museum mounts. PLOS ONE 10:e0144036. [10.1371/journal.pone.0144036](https://doi.org/10.1371/journal.pone.0144036) |
| Snively et al. 2019 | Snively E, O'Brien H, Henderson DM, Mallison H, Surring LA, Burns ME, Holtz TR, Russell AP, Witmer LM, Currie PJ, Hartman SA, Cotton JR. 2019. Lower rotational inertia and larger leg muscles indicate more rapid turns in tyrannosaurids than in other large theropods. PeerJ 7:e6432. [10.7717/peerj.6432](https://doi.org/10.7717/peerj.6432) |
| van Bijlert et al. 2021 | van Bijlert PA, van Soest AJ, Schulp AS. 2021. Natural Frequency Method: estimating the preferred walking speed of *Tyrannosaurus rex* based on tail natural frequency. Royal Society Open Science 8:201441. [10.1098/rsos.201441](https://doi.org/10.1098/rsos.201441) |
| White et al. 2015 | White MA, Bell PR, Cook AG, Barnes DG, Tischler TR, Bassam BJ, Elliott DA. 2015. Forearm range of motion in *Australovenator wintonensis* (Theropoda, Megaraptoridae). PLOS ONE 10:e0137709. [10.1371/journal.pone.0137709](https://doi.org/10.1371/journal.pone.0137709) |
| Wolff et al. 2009 | Wolff EDS, Salisbury SW, Horner JR, Varricchio DJ. 2009. Common avian infection plagued the tyrant dinosaurs. PLOS ONE 4:e7288. [10.1371/journal.pone.0007288](https://doi.org/10.1371/journal.pone.0007288) |
| Zhang et al. 2017 | Zhang R, Ji Q, Luo G, Xue S, Ma S, Li J, Ren L. 2017. Phalangeal joints kinematics during ostrich (*Struthio camelus*) locomotion. PeerJ 5:e2857. [10.7717/peerj.2857](https://doi.org/10.7717/peerj.2857) |
