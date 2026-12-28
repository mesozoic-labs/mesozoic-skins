# How this Velociraptor was made

This is an adult *Velociraptor mongoliensis*, a meat-eater that lived among the dunes of Mongolia, probably about 75 to
71 million years ago (Dashzeveg et al. 2005). It is 1.5 m long from snout to tail tip, 1.7 m with the feathers of its
tail, and 0.44 m high at the hips. It weighs about 14.6 kg without its feathers.

Legs, hips, most of the tail and half of the hand bones are those of the skeleton IGM 100/986, a grown animal: the parts
of its back bones are fully fused (Norell and Makovicky 1999). The skull is that of MPC-D 100/25, the Velociraptor of
the "Fighting Dinosaurs", which was found locked together with a plant-eating *Protoceratops* and was as large. Apart
from the question of size below, this is known well. The arms, the neck and the width of the chest are estimated. No
feather, skin or color of the species has been found, so its whole surface follows relatives or is chosen.

**The size rests on one thigh bone.** The paper that describes it shows it in four photographs under a single scale bar.
By that bar it is 189 mm long, but the table of the same paper prints 238 mm. This animal follows the photographs, for
[these reasons](#where-the-sources-disagree). At 238 mm it would be a quarter larger and twice as heavy.

## Build it and change it

[Set up Python](../../README.md#build-the-large-files) first. Then run, from the root of the repository:

```bash
S=velociraptor_mongoliensis/sculpt OUT=build/velociraptor_mongoliensis
venv/bin/python $S/make.py form $OUT     # sculpt the shape and measure it: form.npz
venv/bin/python $S/make.py rig $OUT      # give it joints and a walk: rig.npz, walk.npz
venv/bin/python $S/make.py skin $OUT     # lay the skin out flat and paint it: skin.npz, textures/
venv/bin/python $S/make.py blend $OUT    # put everything into one file: animal.blend
```

This takes about 8 minutes on four cores and up to 3.3 GB of memory. The animal has about 17,000 feathers and
519,000 triangles. Each build overwrites `animal.blend`, so keep a file that you painted by hand under another
name. After the [export](../../README.md#export) of the skin,
`venv/bin/python $S/make.py model $OUT velociraptor_mongoliensis/demo_skin` rewrites `adult.xml` and `walk.npz`.

Sizes, colors, markings and movement are in `adult.json`, each number with its basis and its source or reason. Change
them there and run the steps again. For colors, `skin` and `blend` are enough. The parts `check` and `reference` only
serve for comparison: changing the 189 mm there changes nothing, because the thigh is built from `hip_to_knee` in the
part `leg`. The skin of the head is drawn in `head.py`.

`venv/bin/python $S/check.py $OUT` prints each size beside the one asked for in `adult.json`. A star marks what lies
outside the range given there or, where there is none, more than 5 percent and 3 mm away.
`venv/bin/python $S/clay.py $OUT/form.npz look.png side head foot` makes a picture without paint. Instead of
`side head foot`, write `sheet` or `details` for many views at once, `side --bones` for the skeleton inside the body, or
`outline` for skin and coat beside the points asked for. To try colors, add `--size 0.5` to the `skin` step for smaller
images, or `--only plumage` to paint one part again.

| File | What it holds |
| --- | --- |
| `adult.json`, `adult.py` | The numbers with their sources, and where they put every joint |
| `skeleton.py`, `rigging.py`, `gait.py` | The joints, how the skin follows them, and the walk |
| `body.py`, `legs.py`, `arms.py`, `head.py`, `claws.py` | The body under the feathers. The horn of the claws comes from the `claws.py` of the shared tools |
| `plumage.py`, `coat.py`, `wings.py`, `layers.py`, `backs.py`, `pokes.py` | The feathers: which grow where, which way they point and where the skin stays bare, the coat, the long feathers of wings and tail, a bend for those that would pass through each other, a back for those seen from behind, and what leaves out the few that would still poke through |
| `markings.py`, `vanes.py`, `bare.py`, `horn.py`, `eyes.py`, `shade.py`, `skin.py` | Where the animal is dark or pale, the paint for feathers, bare skin, claws and eyes, the soft shade between the feathers, and the images of all parts |
| `bones.py`, `bones.npz` | The skeleton inside the body, to check that it fits |
| `stage.py` | Materials, light, cameras, and dunes that take a print wherever a foot comes down |
| `animal.py`, `make.py`, `check.py`, `clay.py` | Put the parts together, run the steps, measure the shape and show it in clay |
| [`tools/sculptkit/`](../../tools/sculptkit/README.md) | The tools that all animals here except the T. rex share |

## Evidence

**Measured** means that a source was opened and gives the number, or that it was read off a published figure with its
own scale. **Estimated** means scaled, computed or taken from relatives. **Chosen** means that no fossil decides it. A
range that is "possible" was worked out here and is not published. IGM and MPC-D are two names of the same collection in
Mongolia. *Deinonychus*, *Linheraptor*, *Shri devi*, *Zhenyuanlong*, *Daurlong*, *Tianyuraptor*, *Microraptor* and
*Changyuraptor* belong to the same family as Velociraptor. *Anchiornis* and *Jianianhualong* are small feathered
relatives, and *Sinosauropteryx* is a more distant one.

| Feature | This animal | Basis |
| --- | --- | --- |
| Thigh bone | 189 mm | Measured on photographs of IGM 100/986: Norell and Makovicky 1999, figure 10. See [below](#where-the-sources-disagree) |
| Length | 1.60 m along the bones. As it stands, 1.72 m from the snout to the last tail feather | Estimated: skull, neck, trunk and tail added up |
| Weight | 14.6 kg without feathers | Estimated: 16.1 liters at chosen densities. Published for IGM 100/986 are 15 kg (listed by Dececchi et al. 2020 from an older study) and 16.9 kg, from the girth of its thigh bone (Dececchi and Larsson 2011). Published for others are 14.4 kg for a digitized skeleton of nearly this size, a mount whose number the study does not give (Macaulay et al. 2023), and 18.8 kg for MPC-D 100/25, again from the girth of the thigh bone (Benson et al. 2014). Chest, hips and thighs were filled out to come near these weights |
| Legs | 168, 228 and 103 mm from hip to knee to ankle to toe base. Hips 0.44 m above the ground | The first is measured on figure 10 of Norell and Makovicky 1999, from the center of one joint to that of the next. The other two are estimated from the bones of the same skeleton, IGM 100/986. The shin bone was read off photographs too: 227.5 mm, where the table prints 255. For such legs, rules from living ground birds put the hips 0.43 or 0.44 m high (Bishop et al. 2018a). 0.41 to 0.47 m are possible |
| Skull | 230 mm long, 77 mm wide | Measured, MPC-D 100/25: Barsbold and Osmolska 1999. Outline from Turner et al. 2012. Half of the upturn of its snout was kept, a choice: the skull was crushed from side to side, which exaggerates the upturn (Turner et al. 2012) |
| Trunk | 0.37 m long, 0.18 m wide and up to 0.21 m deep under the feathers. The belly runs on behind the legs | Estimated. Length from the printed lengths of 8 of the 13 back bones (IGM 100/986 and 976). Depth read at an angle off IGM 100/982, so rather too much than too little (Norell and Makovicky 1999). Width from the breastbone of MPC-D 100/25 (Barsbold 1983) and from the weight. The pubic bone points back (IGM 100/985, Norell and Makovicky 1997), and the flesh follows it as in *Anchiornis* (Wang et al. 2017) |
| Neck | 0.25 m, curved like an S | Estimated from *Linheraptor* (Xu et al. 2010), *Shri devi* (Turner et al. 2021) and the digitized Velociraptor (Macaulay et al. 2023). 0.21 to 0.29 m are possible. No relative shows how thick it was |
| Tail | 0.77 m, 37 bones | Estimated. The first 25 bones, 0.60 m, are those of IGM 100/986, 23 of them with a printed length. Long bony rods stiffen all but the first five or six. Still, this tail was found in a smooth S, so it could swing sideways (Norell and Makovicky 1999). The other 12 bones are chosen, because no tail is complete: 30 to 40 bones and 0.68 to 0.84 m are possible. The same authors name 36 to 40 for *Deinonychus*, Senter et al. 2012 about 30 for Velociraptor |
| Shoulder to elbow to wrist | 127 and 98 mm | Estimated. IGM 100/982 shows at least 126 mm of the upper arm bone (Norell and Makovicky 1999). Benson et al. 2014 list 130 mm for it and 104 mm for the forearm in a skeleton with a thigh bone of 187 mm, and 88 mm for the forearm of MPC-D 100/25. The bones of 135 and 95 mm used here follow these and the proportions of *Linheraptor* (Xu et al. 2010). The 180 mm that Benson et al. list for the upper arm bone of MPC-D 100/25 fit no relative and were not followed |
| Hand | 182 mm long without the horn of the claws. The palms face each other, the second and third finger share one skin | Half of its bones are measured in IGM 100/986, the others scaled from IGM 100/982: Norell and Makovicky 1999. The palms are estimated from meat-eating dinosaurs in general, as summed up by Senter and Robins 2015, and the shared skin from *Microraptor*: Grosmougin et al. 2025 |
| Feet | 155 mm from heel pad to claw tip. They stand on two toes and hold the second up | Most bones are measured in IGM 100/986: Norell and Makovicky 1999. The raised toe follows two-toed tracks of relatives (Kim et al. 2018). How far it is raised is a choice: its second bone is folded back by 136 degrees, against 150 in IGM 100/985 (Norell and Makovicky 1997). So are the 12 degrees between the two standing toes: 0 to 5 in that fossil foot, 5 to 27 in tracks (Xing et al. 2024) |
| Sickle claw | 98 mm along the outer curve | Estimated. In IGM 100/986 the tip is broken off. The bone, about 75 mm, is scaled from IGM 100/985 (Norell and Makovicky 1999). That of MPC-D 100/25, an animal of the same size, is only about 64 mm long, read off a drawing (Barsbold 1983). The horn makes it 1.3 times as long, a choice. In a *Microraptor* it is 1.45 times as long, read off figure 2 of Pittman et al. 2022 |
| Flesh of the limbs | Thigh up to about 145 mm and calf up to about 70 mm from front to back | Estimated. Lower legs and forearms follow *Anchiornis*, whose skin shows under laser light (Wang et al. 2017). Thighs follow *Microraptor* (Chotard et al. 2025) but are about 15 mm deeper from front to back, a choice |
| Large wings | 10 feathers on each hand and 20 on each forearm, up to about 290 mm long | Estimated. *Zhenyuanlong*, with a thigh bone of 193 mm, had about as many, more than 242 mm long (Lu and Brusatte 2015). Turner et al. 2007 infer 14 on the forearm from the bumps on a relative's bone, but 14 would cover only about half of it. A rule from living birds gives 286 mm for the longest (Nudds et al. 2011), and 220 to 340 mm are possible. The layers follow *Microraptor* (Grosmougin et al. 2025). Which feather is longest is a choice for a rounded tip, because specimens of *Microraptor* differ |
| Body feathers | Usually 5 mm long in front of the eyes, 78 mm on the lower back and 87 mm on the hips, single ones up to 117 mm | Estimated for 12 of 29 parts of the body from *Daurlong* (Wang et al. 2022), *Microraptor* (Hone et al. 2010, Chotard et al. 2025) and *Jianianhualong* (Xu et al. 2017), scaled by a rule worked out here from the weight of feathers in 85 living birds (Moller 2015). On nape, lower back and hips the rule gives 63, 94 and 109 mm. They were kept shorter, a choice, so that skull and thigh still show. Chosen for the other 17 parts |
| Tail feathers | 25 pairs, 84 to 185 mm long, in one flat row on each side | Estimated, with little to go by. *Zhenyuanlong* has long vaned feathers at the root of its tail, 97 mm or more (Lu and Brusatte 2015), *Daurlong* only short ones (Wang et al. 2022). The flat rows were read here off pictures of *Jianianhualong* (Xu et al. 2017) and *Changyuraptor* (Han et al. 2014). Kiat and O'Connor 2024 work out 25 pairs for the common ancestor of these animals and birds, but count nine in *Microraptor*. The last feathers are a quarter as long as the tail, a choice: in *Microraptor* they are 0.37 and in *Changyuraptor* 0.52 of it (Han et al. 2014) |
| Scales on feet and hands | 0.2 to 2.4 mm | Estimated from *Microraptor*: Pittman et al. 2022, Grosmougin et al. 2025 |
| Eyes | Open about 25 by 21 mm, turned 65 degrees off straight ahead, pupils of medium size | Chosen to fit the socket of MPC-D 100/25, about 47 mm across in the drawing of Barsbold and Osmolska 1999 and 50 mm in the photograph of Turner et al. 2012. The pupil is a choice between two studies: one says that Velociraptor hunted by night (Schmitz and Motani 2011), a larger one leaves it open (Choiniere et al. 2021) |
| Closed lips cover the teeth | The mouth does not open and has no inside | Chosen, after Cullen et al. 2023 on meat-eating dinosaurs in general |
| Color | Sandy red-brown with a pale belly, a rust-red crown, a dark band through the eye and bars on wings and tail | Chosen, see [below](#not-known-so-chosen) |
| Standing pose | Thigh 47 degrees below level, back rising 8 degrees | Chosen. A model of a troodontid, a close relative, has the thigh at 55 degrees and a chicken at 35: Bishop et al. 2018b |
| Folded wings | Upper arm 35 degrees off the shoulder blade, elbow bent to 46, wrist to 80 | Chosen. The shoulder of IGM 100/982 shows 30 degrees. Skeletons of relatives average 54, 46 and 99 (Senter and Robins 2015), but then the outer feathers of the hand would reach about 4 cm into the ground. The shoulder blade rises 27 degrees from the line of the hips, the upper end of the 15 to 27 in the same study. Norell and Makovicky 1999 describe it as nearly level |
| How far the joints turn | In `adult.json`, part `movement` | Chosen, with two exceptions. The sideways bends of the tail stay within the S of IGM 100/986 (Norell and Makovicky 1999). The second toe turns no farther than a model of *Deinonychus* (Bishop 2019) and the folded toe of IGM 100/985 (Norell and Makovicky 1997) allow |
| Walk | 0.94 m/s with 0.66 m strides, feet nearly in line | The speed is a choice for an easy walk. At 0.93 m/s, strides of living ground birds would be 0.67 m long at this hip height, by a fit made here to the data of Bishop et al. 2018a. The poses of the legs were worked out here from walking emus (Goetz et al. 2008), ostriches (Zhang et al. 2017) and quail (Andrada et al. 2022). The narrow track is that of relatives: Kim et al. 2018 |
| Balance in the walk | In every frame the ground pushes inside the area that the toes touching it enclose, at least 4.9 mm from its edge. The body is slowest while one foot carries it and fastest while both do | Calculated from this skin. Its center of mass lies 12 cm ahead of the hips, against 8 to 11 cm in the digitized skeleton of Macaulay et al. 2023 |
| Head in the walk | It pauses a little in every step | Chosen, and only a hint, because nobody knows what this animal did. Pigeons, cranes and fowl hold the head still while only one foot is on the ground and push it forward around the landing of the other. Hawks, owls and geese do not nod (Necker 2007). For quail see Nyakatura and Andrada 2014 |

### Where the sources disagree

**Is the thigh bone 189 or 238 mm long?** The table of Norell and Makovicky 1999 prints 238 mm for IGM 100/986. By the
2 cm bar of their figure 10, which shows this bone from four sides, it is 189 mm long, give or take 4 mm. A bar alone
would not settle it: in the same paper the bars of figures 8, 16 and 20 do not fit the tables, by 6, 17 and about 70
percent, and there this animal follows the tables. For the thigh bone other facts support the bar:

- The widths of the bone in the same table fit that bar within 3 percent, and also the bar of a close-up, figure 10F.
- Without any bar, the shape of the bone and its printed widths give 172 to 207 mm, 189 on average.
- At 189 mm it is 1.30 times as long as the hip blade (145.8 mm, the authors' own estimate for a damaged bone), close to
  the 1.34 read off the photograph of IGM 100/982. At 238 mm it would be 1.63.
- Benson et al. 2014 list three more thigh bones of the species: 157, 187 and 190 mm. The last is that of MPC-D 100/25.

No correction was found. Persons and Currie 2016 print 238 mm again, and Turner et al. 2021 calculate with it: they tell
*Shri devi* from Velociraptor by its longer foot bones, 44 against 35 percent of the thigh bone for the second of them.
With 189 mm IGM 100/986 reaches 45 percent, and that difference is gone. Only a new measurement can settle it.

**Did it have large wings?** Turner et al. 2007 found six bumps, where wing feathers were fixed, on a forearm bone from
the same rock formation but another place, and published it as Velociraptor. A review lists it only as "?Velociraptor",
because the skeleton is too incomplete (Bindellini et al. 2025), and Napoli et al. 2026 are reported to give it to a new
genus, *Pterolestes*. Then no bone of Velociraptor itself proves feathers. Large wings are still likely, because
relatives such as *Zhenyuanlong* had them. A few show only short arm feathers, 108 mm in *Tianyuraptor* (Dececchi et al.
2016), but these may be incomplete.

**Are all these skeletons one species?** Perhaps not. Bindellini et al. 2025 write that IGM 100/982 may be another
species, one without a name. It gave this animal half of the hand, the shoulder blade and the depth of the chest, and it
is a check for the thigh bone. Napoli et al. 2026 are reported to name it, and to make IGM 100/976 a further new species
of Velociraptor. That skeleton gave this animal the length of one back bone and the width of the wishbone. What they say
about IGM 100/986 could not be checked.

### What could not be opened

- **Napoli et al. 2026.** A press release tells of the new genus and two new species of Velociraptor, one of them named
  after its find spot, Volcano (Stony Brook University 2026). IGM 100/982 was found near it (Norell and Makovicky 1999).
  That the other is IGM 100/976 is known here from [Wikipedia](https://en.wikipedia.org/wiki/Velociraptor) alone.
- **Read as abstracts only:** Cullen et al. 2023 on the lips, and Schmitz and Motani 2011 on the eyes. That the latter
  take Velociraptor for a hunter of the night is known here from press reports.

### Not known, so chosen

- **Color.** The red-brown suits the bright red sandstone around IGM 100/986, but not the white sands of Tugrugeen
  Shireh (Norell and Makovicky 1999), where MPC-D 100/25 was found (Barsbold and Osmolska 1999). *Anchiornis* had a
  red-brown crown and dark tips on pale wing feathers, *Sinosauropteryx* a pale belly, a dark band through the eye and a
  red-brown tail with pale bands. But *Anchiornis* had a gray body and *Microraptor* was glossy black (Roy et al. 2020).
- **Where the feathers end** on the snout, around the eyes and at the ankles. *Microraptor* had them on the foot too.
  Living ground birds such as cassowaries, tinamous and secretary birds do not (table in Chotard et al. 2025).
- **How loose the feathers are.** Those of *Anchiornis* are described as fluffy (Roy et al. 2020).
- **Face:** the color of the eyes and the shape of lips, ears and nostrils.
- **Carriage:** the curve of the neck, the tilt of the head and the straight tail.
- **Walk:** how the toes roll off the ground, the way of the foot through the air, the hint of a nod, the sway of tail
  and wings, three looks aside and the small differences between the steps.
- **Surroundings:** the shrubs and the light. Fossil roots show that plants grew on the dunes (Dashzeveg et al. 2005).

## Data from others

`bones.npz` holds 16 outlines that were traced from published figures: thigh and shin bone of IGM 100/986 (Norell and
Makovicky 1999), hip bones of IGM 100/985 (Norell and Makovicky 1997), skull and lower jaw of MPC-D 100/25 (Turner et
al. 2012). They were scaled to millimeters, and the hip bones enlarged to the size of IGM 100/986. Most widths of the
skull in `bones.py` and the outline of the head, the line of the lips and the places of eye and nostril in `adult.json`
were read off the same figures. These papers are copyright of the American Museum of Natural History and name no open
license. Three widths of the skull come from a table in Barsbold and Osmolska 1999, and the lengths of most upper teeth
were read off a drawing there. No picture from any of them is stored here.

## Sources

| | Works named here |
| --- | --- |
| A, B | Andrada E, Mothes O, Stark H, Tresch MC, Denzler J, Fischer MS 2022. Limb, joint and pelvic kinematic control in the quail coping with steps upwards and downwards. Scientific Reports 12. [10.1038/s41598-022-20247-y](https://doi.org/10.1038/s41598-022-20247-y)<br>Barsbold R 1983. Carnivorous dinosaurs from the Cretaceous of Mongolia (in Russian). Transactions of the Joint Soviet-Mongolian Palaeontological Expedition 19: 1-117.<br>Barsbold R, Osmolska H 1999. The skull of Velociraptor (Theropoda) from the Late Cretaceous of Mongolia. Acta Palaeontologica Polonica 44: 189-219. [Free copy](https://app.pan.pl/archive/published/app44/app44-189.pdf)<br>Benson RBJ et al. 2014. Rates of dinosaur body mass evolution indicate 170 million years of sustained ecological innovation on the avian stem lineage. PLoS Biology 12:e1001853, Dataset S1. [10.1371/journal.pbio.1001853](https://doi.org/10.1371/journal.pbio.1001853)<br>Bindellini G, Moscarella A, Makovicky P, Manucci F, Romano M 2025. Velociraptor: the state of the art 100 years after the discovery of this iconic dinosaur. Italian Journal of Geosciences 144(3): 460-486. [10.3301/IJG.2025.22](https://doi.org/10.3301/IJG.2025.22)<br>Bishop PJ et al. 2018a. The influence of speed and size on avian terrestrial locomotor biomechanics: predicting locomotion in extinct theropod dinosaurs. PLoS ONE 13. [10.1371/journal.pone.0192172](https://doi.org/10.1371/journal.pone.0192172)<br>Bishop PJ et al. 2018b. Cancellous bone and theropod dinosaur locomotion. Part III: inferring posture and locomotor biomechanics in extinct theropods, and its evolution on the line to birds. PeerJ 6: e5777. [10.7717/peerj.5777](https://doi.org/10.7717/peerj.5777)<br>Bishop PJ 2019. Testing the function of dromaeosaurid (Dinosauria, Theropoda) 'sickle claws' through musculoskeletal modelling and optimization. PeerJ 7: e7577. [10.7717/peerj.7577](https://doi.org/10.7717/peerj.7577) |
| C | Choiniere JN, Neenan JM, Schmitz L et al. 2021. Evolution of vision and hearing modalities in theropod dinosaurs. Science 372:610-613. [10.1126/science.abe7941](https://doi.org/10.1126/science.abe7941)<br>Chotard M et al. 2025. New information on the hind limb feathering, soft tissues and skeleton of Microraptor (Theropoda: Dromaeosauridae). BMC Ecology and Evolution. [10.1186/s12862-025-02372-0](https://doi.org/10.1186/s12862-025-02372-0)<br>Cullen TM, Larson DW, Witton MP et al. 2023. Theropod dinosaur facial reconstruction and the importance of soft tissues in paleobiology. Science 379:1348-1352. [10.1126/science.abo7877](https://doi.org/10.1126/science.abo7877) |
| D | Dashzeveg D et al. 2005. New stratigraphic subdivision, depositional environment, and age estimate for the Upper Cretaceous Djadokhta Formation, southern Ulan Nur Basin, Mongolia. American Museum Novitates 3498. [10.1206/0003-0082(2005)498[0001:NSSDEA]2.0.CO;2](https://doi.org/10.1206/0003-0082%282005%29498%5B0001:NSSDEA%5D2.0.CO;2)<br>Dececchi TA, Larsson HCE 2011. Assessing arboreal adaptations of bird antecedents: testing the ecological setting of the origin of the avian flight stroke. PLoS ONE 6. [10.1371/journal.pone.0022292](https://doi.org/10.1371/journal.pone.0022292)<br>Dececchi TA, Larsson HCE, Habib MB 2016. The wings before the bird: an evaluation of flapping-based locomotory hypotheses in bird antecedents. PeerJ 4:e2159. [10.7717/peerj.2159](https://doi.org/10.7717/peerj.2159)<br>Dececchi TA et al. 2020. The fast and the frugal: divergent locomotory strategies drive limb lengthening in theropod dinosaurs. PLoS ONE 15. [10.1371/journal.pone.0223698](https://doi.org/10.1371/journal.pone.0223698) |
| G, H | Goetz JE, Derrick TR, Pedersen DR, Robinson DA, Conzemius MG, Baer TE et al. 2008. Hip joint contact force in the emu (Dromaius novaehollandiae) during normal level walking. Journal of Biomechanics 41: 770-778. [10.1016/j.jbiomech.2007.11.022](https://doi.org/10.1016/j.jbiomech.2007.11.022)<br>Grosmougin M et al. 2025. Forelimb feathering, soft tissues, and skeleton of the flying dromaeosaurid Microraptor. BMC Ecology and Evolution 25. [10.1186/s12862-025-02397-5](https://doi.org/10.1186/s12862-025-02397-5)<br>Han G, Chiappe LM, Ji S-A, Habib M, Turner AH, Chinsamy A, Liu X, Han L 2014. A new raptorial dinosaur with exceptionally long feathering provides insights into dromaeosaurid flight performance. Nature Communications 5:4382. [10.1038/ncomms5382](https://doi.org/10.1038/ncomms5382)<br>Hone DWE, Tischlinger H, Xu X, Zhang F 2010. The extent of the preserved feathers on the four-winged dinosaur Microraptor gui under ultraviolet light. PLoS ONE 5:e9223. [10.1371/journal.pone.0009223](https://doi.org/10.1371/journal.pone.0009223) |
| K | Kiat Y, O'Connor JK 2024. Functional constraints on the number and shape of flight feathers. PNAS 121:e2306639121. [10.1073/pnas.2306639121](https://doi.org/10.1073/pnas.2306639121)<br>Kim KS et al. 2018. Smallest known raptor tracks suggest microraptorine activity in lakeshore setting. Scientific Reports 8. [10.1038/s41598-018-35289-4](https://doi.org/10.1038/s41598-018-35289-4) |
| L, M | Lu J, Brusatte SL 2015. A large, short-armed, winged dromaeosaurid (Dinosauria: Theropoda) from the Early Cretaceous of China and its implications for feather evolution. Scientific Reports 5:11775. [10.1038/srep11775](https://doi.org/10.1038/srep11775)<br>Macaulay S et al. 2023. Decoupling body shape and mass distribution in birds and their dinosaurian ancestors. Nature Communications 14. [10.1038/s41467-023-37317-y](https://doi.org/10.1038/s41467-023-37317-y)<br>Moller AP 2015. The allometry of number of feathers in birds changes seasonally. Avian Research 6:2. [10.1186/s40657-015-0012-3](https://doi.org/10.1186/s40657-015-0012-3) |
| N | Napoli JG, Powers MJ, Ruebenstahl AA et al. 2026. Cryptic species in the dinosaur fossil record. PNAS 123(51):e2614968123. [10.1073/pnas.2614968123](https://doi.org/10.1073/pnas.2614968123)<br>Necker R 2007. Head-bobbing of walking birds. Journal of Comparative Physiology A 193: 1177-1183. [10.1007/s00359-007-0281-3](https://doi.org/10.1007/s00359-007-0281-3)<br>Norell MA, Makovicky PJ 1997. Important features of the dromaeosaur skeleton: information from a new specimen. American Museum Novitates 3215: 1-28. [Free copy](https://archive.org/details/importantfeatur3215nore)<br>Norell MA, Makovicky PJ 1999. Important features of the dromaeosaurid skeleton II: information from newly collected specimens of Velociraptor mongoliensis. American Museum Novitates 3282: 1-45. [Free copy](https://archive.org/details/importantfeatur3282nore)<br>Nudds RL, Kaiser GW, Dyke GJ 2011. Scaling of avian primary feather length. PLoS ONE 6:e15665. [10.1371/journal.pone.0015665](https://doi.org/10.1371/journal.pone.0015665)<br>Nyakatura JA, Andrada E 2014. On vision in birds: coordination of head-bobbing and gait stabilises vertical head position in quail. Frontiers in Zoology 11: 27. [10.1186/1742-9994-11-27](https://doi.org/10.1186/1742-9994-11-27) |
| P, R | Persons WS, Currie PJ 2016. An approach to scoring cursorial limb proportions in carnivorous dinosaurs and an attempt to account for allometry. Scientific Reports 6. [10.1038/srep19828](https://doi.org/10.1038/srep19828)<br>Pittman M, Bell PR, Miller CV, Enriquez NJ, Wang X, Zheng X, Tsang LR, Tse YT, Landes M, Kaye TG 2022. Exceptional preservation and foot structure reveal ecological transitions and lifestyles of early theropod flyers. Nature Communications 13:7684. [10.1038/s41467-022-35039-1](https://doi.org/10.1038/s41467-022-35039-1)<br>Roy A, Pittman M, Saitta ET, Kaye TG, Xu X 2020. Recent advances in amniote palaeocolour reconstruction and a framework for future research. Biological Reviews 95:22-50. [10.1111/brv.12552](https://doi.org/10.1111/brv.12552) |
| S | Schmitz L, Motani R 2011. Nocturnality in dinosaurs inferred from scleral ring and orbit morphology. Science 332:705-708. [10.1126/science.1200043](https://doi.org/10.1126/science.1200043)<br>Senter P et al. 2012. New dromaeosaurids (Dinosauria: Theropoda) from the Lower Cretaceous of Utah, and the evolution of the dromaeosaurid tail. PLoS ONE 7. [10.1371/journal.pone.0036790](https://doi.org/10.1371/journal.pone.0036790)<br>Senter PJ, Robins JH 2015. Resting orientations of dinosaur scapulae and forelimbs: a numerical analysis, with implications for reconstructions and museum mounts. PLoS ONE 10:e0144036. [10.1371/journal.pone.0144036](https://doi.org/10.1371/journal.pone.0144036)<br>Stony Brook University 2026. Multiple Species of the Fearsome Velociraptor Existed. [Press release](https://www.newswise.com/articles/multiple-species-of-the-fearsome-velociraptor-existed), December 7, 2026 |
| T | Turner AH, Makovicky PJ, Norell MA 2007. Feather quill knobs in the dinosaur Velociraptor. Science 317: 1721. [10.1126/science.1145076](https://doi.org/10.1126/science.1145076)<br>Turner AH, Makovicky PJ, Norell MA 2012. A review of dromaeosaurid systematics and paravian phylogeny. Bulletin of the American Museum of Natural History 371: 1-206. [10.1206/748.1](https://doi.org/10.1206/748.1)<br>Turner AH, Montanari S, Norell MA 2021. A new dromaeosaurid from the Late Cretaceous Khulsan locality of Mongolia. American Museum Novitates 3965: 1-46. [10.1206/3965.1](https://doi.org/10.1206/3965.1) |
| W, X, Z | Wang X, Pittman M, Zheng X, Kaye TG, Falk AR, Hartman SA, Xu X 2017. Basal paravian functional anatomy illuminated by high-detail body outline. Nature Communications 8:14576. [10.1038/ncomms14576](https://doi.org/10.1038/ncomms14576)<br>Wang X et al. 2022. Intestinal preservation in a birdlike dinosaur supports conservatism in digestive canal evolution among theropods. Scientific Reports 12:19965. [10.1038/s41598-022-24602-x](https://doi.org/10.1038/s41598-022-24602-x)<br>Xing L et al. 2024. Deinonychosaur trackways in southeastern China record a possible giant troodontid. iScience 27:109598. [10.1016/j.isci.2024.109598](https://doi.org/10.1016/j.isci.2024.109598)<br>Xu X, Choiniere JN, Pittman M, Tan Q, Xiao D, Li Z, Tan L, Clark JM, Norell MA, Hone DWE, Sullivan C 2010. A new dromaeosaurid (Dinosauria: Theropoda) from the Upper Cretaceous Wulansuhai Formation of Inner Mongolia, China. Zootaxa 2403: 1-9. [10.11646/zootaxa.2403.1.1](https://doi.org/10.11646/zootaxa.2403.1.1)<br>Xu X et al. 2017. Mosaic evolution in an asymmetrically feathered troodontid dinosaur with transitional features. Nature Communications 8:14972. [10.1038/ncomms14972](https://doi.org/10.1038/ncomms14972)<br>Zhang R, Ji Q et al. 2017. Phalangeal joints kinematics during ostrich (Struthio camelus) locomotion. PeerJ 5: e2857. [10.7717/peerj.2857](https://doi.org/10.7717/peerj.2857) |
