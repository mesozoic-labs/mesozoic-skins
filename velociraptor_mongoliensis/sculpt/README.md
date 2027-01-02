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

What is known stands under [Evidence](#evidence), what had to be assumed and the reason for it under
[Assumptions, and why](#assumptions-and-why), and every work that was used under [References](#references).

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
own scale. **Estimated** means scaled, computed or taken from relatives. **Chosen** means that no fossil decides it.
What was chosen, and why, is listed [further down](#assumptions-and-why). A range that is "possible" was worked out here
and is not published. IGM and MPC-D are two names of the same collection in Mongolia. *Deinonychus*, *Bambiraptor*,
*Linheraptor*, *Shri devi*, *Zhenyuanlong*, *Daurlong*, *Tianyuraptor*, *Microraptor* and *Changyuraptor* belong to the
same family as Velociraptor. *Anchiornis* and *Jianianhualong* are small feathered relatives, and *Sinosauropteryx* is a
more distant one.

| Feature | This animal | Basis |
| --- | --- | --- |
| Thigh bone | 189 mm | Measured on photographs of IGM 100/986: Norell and Makovicky 1999, figure 10. See [below](#where-the-sources-disagree) |
| Length | 1.60 m along the bones. As it stands, 1.72 m from the snout to the last tail feather | Estimated: skull, neck, trunk and tail added up |
| Weight | 14.6 kg without feathers | Estimated: 16.1 liters at chosen densities. Published for IGM 100/986 are 15 kg (listed by Dececchi et al. 2020 from an older study) and 16.9 kg, from the girth of its thigh bone (Dececchi and Larsson 2011). Published for others are 14.4 kg for a digitized skeleton of nearly this size, a mount whose number the study does not give (Macaulay et al. 2023), and 18.8 kg for MPC-D 100/25, again from the girth of the thigh bone (Benson et al. 2014) |
| Legs | 168, 228 and 103 mm from hip to knee to ankle to toe base. Hips 0.44 m above the ground | The first is measured on figure 10 of Norell and Makovicky 1999, from the center of one joint to that of the next. The other two are estimated from the bones of the same skeleton, IGM 100/986. The shin bone was read off photographs too: 227.5 mm, where the table prints 255. For such legs, rules from living ground birds put the hips 0.43 or 0.44 m high (Bishop et al. 2018a). 0.41 to 0.47 m are possible |
| Skull | 230 mm long, 77 mm wide | Measured, MPC-D 100/25: Barsbold and Osmolska 1999. Outline from Turner et al. 2012, apart from the upturn of the snout, which is chosen |
| Eye sockets | About 47 mm across in a drawing, 50 mm in a photograph | Read off figures of MPC-D 100/25: the drawing in Barsbold and Osmolska 1999, the photograph in Turner et al. 2012 |
| Trunk | 0.37 m long, 0.18 m wide and up to 0.21 m deep under the feathers. The belly runs on behind the legs | Estimated. Length from the printed lengths of 8 of the 13 back bones (IGM 100/986 and 976). Depth read at an angle off IGM 100/982, so rather too much than too little (Norell and Makovicky 1999). Width from the breastbone of MPC-D 100/25 (Barsbold 1983) and from the weight. The pubic bone points back (IGM 100/985, Norell and Makovicky 1997), and the flesh follows it as in *Anchiornis* (Wang et al. 2017) |
| Neck | 0.25 m, curved like an S | Estimated from *Linheraptor* (Xu et al. 2010), *Shri devi* (Turner et al. 2021) and the digitized Velociraptor (Macaulay et al. 2023). 0.21 to 0.29 m are possible. No relative shows how thick it was |
| Tail | 0.77 m, 37 bones | Estimated. The first 25 bones, 0.60 m, are those of IGM 100/986, 23 of them with a printed length. Long bony rods stiffen all but the first five or six. Still, this tail was found in a smooth S, so it could swing sideways (Norell and Makovicky 1999). The same authors name 36 to 40 bones for *Deinonychus*, Senter et al. 2012 about 30 for Velociraptor. The other 12 bones are chosen |
| Shoulder to elbow to wrist | 127 and 98 mm | Estimated. IGM 100/982 shows at least 126 mm of the upper arm bone (Norell and Makovicky 1999). Benson et al. 2014 list 130 mm for it and 104 mm for the forearm in a skeleton with a thigh bone of 187 mm, and 88 mm for the forearm of MPC-D 100/25. The bones of 135 and 95 mm used here follow these and the proportions of *Linheraptor* (Xu et al. 2010). The 180 mm that Benson et al. list for the upper arm bone of MPC-D 100/25 fit no relative and were not followed |
| Hand | 182 mm long without the horn of the claws. The palms face each other, the second and third finger share one skin | Half of its bones are measured in IGM 100/986, the others scaled from IGM 100/982: Norell and Makovicky 1999. The palms are estimated from meat-eating dinosaurs in general, as summed up by Senter and Robins 2015, and the shared skin from *Microraptor*: Grosmougin et al. 2025 |
| Feet | 155 mm from heel pad to claw tip. They stand on two toes and hold the second up | Most bones are measured in IGM 100/986: Norell and Makovicky 1999. The raised toe follows two-toed tracks of relatives (Kim et al. 2018). In IGM 100/985 its second bone is folded back by 150 degrees (Norell and Makovicky 1997), and the two standing toes are 0 to 5 degrees apart, in tracks 5 to 27 (Xing et al. 2024). Here both angles are chosen |
| Sickle claw | 98 mm along the outer curve | Estimated. In IGM 100/986 the tip is broken off. The bone, about 75 mm, is scaled from IGM 100/985 (Norell and Makovicky 1999). That of MPC-D 100/25, an animal of the same size, is only about 64 mm long, read off a drawing (Barsbold 1983). How much the horn adds to it is chosen |
| Flesh of the limbs | Thigh up to about 145 mm and calf up to about 70 mm from front to back | Estimated. Lower legs and forearms follow *Anchiornis*, whose skin shows under laser light (Wang et al. 2017). Thighs follow *Microraptor* (Chotard et al. 2025), but are deeper by choice |
| Large wings | 10 feathers on each hand and 20 on each forearm, up to about 290 mm long | Estimated. *Zhenyuanlong*, with a thigh bone of 193 mm, had about as many, more than 242 mm long (Lu and Brusatte 2015). Turner et al. 2007 infer 14 on the forearm from the bumps on a bone that they published as Velociraptor but that [may belong to a relative](#where-the-sources-disagree). Yet 14 would cover only about half of it. A rule from living birds gives 286 mm for the longest (Nudds et al. 2011), and 220 to 340 mm are possible. The layers follow *Microraptor* (Grosmougin et al. 2025) |
| Body feathers | Usually 5 mm long in front of the eyes, 78 mm on the lower back and 87 mm on the hips, single ones up to 117 mm | Estimated for 12 of 29 parts of the body from *Daurlong* (Wang et al. 2022), *Microraptor* (Hone et al. 2010, Chotard et al. 2025) and *Jianianhualong* (Xu et al. 2017), scaled by a rule worked out here from the weight of feathers in 85 living birds (Moller 2015). On nape, lower back and hips the rule gives 63, 94 and 109 mm, but they were kept shorter by choice. Chosen for the other 17 parts |
| Tail feathers | 25 pairs, 84 to 185 mm long, in one flat row on each side | Estimated, with little to go by. *Zhenyuanlong* has long vaned feathers at the root of its tail, 97 mm or more (Lu and Brusatte 2015), *Daurlong* only short ones (Wang et al. 2022). The flat rows were read here off pictures of *Jianianhualong* (Xu et al. 2017) and *Changyuraptor* (Han et al. 2014). Kiat and O'Connor 2024 work out 25 pairs for the common ancestor of these animals and birds, but count nine in *Microraptor*. In *Microraptor* the last ones are 0.37 and in *Changyuraptor* 0.52 as long as the tail (Han et al. 2014). Here they were chosen shorter |
| Scales on feet and hands | 0.2 to 2.4 mm | Estimated from *Microraptor*: Pittman et al. 2022, Grosmougin et al. 2025 |
| How far the tail bends sideways and the second toe turns | In `adult.json`, part `movement` | Estimated. The sideways bends of the tail stay within the S of IGM 100/986 (Norell and Makovicky 1999). The second toe turns no farther than a model of *Deinonychus* (Bishop 2019) and the folded toe of IGM 100/985 (Norell and Makovicky 1997) allow. The limits of its claw are chosen |
| Walk | 0.94 m/s with 0.66 m strides, feet nearly in line | Estimated for a speed that is chosen. At 0.93 m/s, strides of living ground birds would be 0.67 m long at this hip height, by a fit made here to the data of Bishop et al. 2018a. The poses of the legs were worked out here from walking emus (Goetz et al. 2008), ostriches (Zhang et al. 2017) and quail (Andrada et al. 2022). The narrow track is that of relatives: Kim et al. 2018 |
| Balance in the walk | In every frame the ground pushes inside the area that the toes touching it enclose, at least 4.9 mm from its edge. The body is slowest while one foot carries it and fastest while both do | Calculated from this skin. Its center of mass lies 12 cm ahead of the hips, against 8 to 11 cm in the digitized skeleton of Macaulay et al. 2023 |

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
- **Read as abstracts only:** Cullen et al. 2023 on the lips, Mason et al. 2023 on the colors of larks, and Schmitz and
  Motani 2011 on the eyes. That Schmitz and Motani take Velociraptor for a hunter of the night is known here from press
  reports.
- **Known only from later papers:** Saitta et al. 2018 on the feathers of *Anchiornis*, quoted in Roy et al. 2020, and
  Senter 2006 on the wrists of *Deinonychus* and *Bambiraptor*, quoted in Sullivan et al. 2010.
- **Not identified:** the older study from which Dececchi et al. 2020 take the 15 kg for IGM 100/986. Their table 1
  calls it Persons and Currie 2014, but their references lack it.

## Assumptions, and why

No fossil decides these points. The ones that change the size or the look most come first. An estimate in the table
above is an assumption too: that Velociraptor was built like the relative it was scaled from. Ranges in the last column
were worked out here and are not published, unless a work is named.

| Assumed | Why | What would also fit |
| --- | --- | --- |
| **Size:** everything is built for a thigh bone of 189 mm | In one paper the printed length and the scale bar disagree. Why the bar was followed stands [above](#where-the-sources-disagree) | 238 mm, as printed there |
| **Color:** sandy red-brown, a pale belly, dull brown skin, dark claws, amber eyes | No color of the species is known, nor the color of bare skin in any relative. Red-brown suits the bright red sandstone around IGM 100/986 (Norell and Makovicky 1999), and larks are redder on redder soil (Mason et al. 2023). The tones follow photographs of living desert birds (Wikimedia Commons). *Sinosauropteryx* had a pale belly (Roy et al. 2020). Many living birds that hunt have amber eyes | Gray like the body of *Anchiornis*, or glossy black like *Microraptor* (Roy et al. 2020). Red-brown does not suit the white sands of Tugrugeen Shireh (Norell and Makovicky 1999), where MPC-D 100/25 was found (Barsbold and Osmolska 1999) |
| **Pattern:** a rust-red crown, a dark band through the eye, fine streaks on neck and breast, bars on wings, tail, flanks and thighs | Meant to hide a hunter among dunes. *Anchiornis* had a red-brown crown and dark tips on pale wing feathers, *Sinosauropteryx* a dark band through the eye and a red-brown tail with pale bands (Roy et al. 2020). In *Anchiornis* those tips line up as bars (Kiat et al. 2025). The streaks are those of many larks and birds of prey. Bars on flanks and thighs and a faint streak at the mouth are free choices | Not worked out |
| **Large wings and a tail fan:** rounded wing tips, last tail feathers a quarter as long as the tail | No feather of the species is known, and no tail fan of a large animal from its branch of the family. Why large wings are likely stands [above](#where-the-sources-disagree). Specimens of *Microraptor* differ in which feather of the wing tip is longest. Relatives with a longer tail fan were small fliers, and a runner that drags it would break it | Smaller wings, with feathers of 165 mm on the forearm and of 180 to 220 mm on the hand, or larger ones with a longest feather of 340 mm. Last tail feathers of 90 to 310 mm |
| **Length of the body feathers:** chosen for 17 of 29 parts of the body, and shorter than the [rule](#evidence) on nape, lower back and hips | No length was found for crown, cheeks, flanks, belly and upper arms of any relative, and no fossil shows the long ones that close a gap over the shoulder. The shorter ones let skull and thigh show | 32 to 78 mm on the nape, 47 to 115 on the lower back, 63 to 128 on the hips, 59 to 109 over the shoulder |
| **Bare skin and loose feathers:** snout, lips, tip of the chin, a ring around the eyes and the feet are bare, with flat scales of 0.6 to 1.2 mm on the snout. Belly and thighs are downy, the feathers of wings and tail smooth and closed | No fossil shows where the feathers end. The face follows secretary birds, caracaras and ground hornbills, the rest living ground birds. Long feathers on the foot belong to small climbers and gliders such as *Microraptor*. Cassowaries, tinamous and secretary birds have none there (table in Chotard et al. 2025). The feathers of *Anchiornis* are described as fluffy (Roy et al. 2020), probably with open vanes (Saitta et al. 2018) | An edge anywhere between nostril and eye. Short feathers of 13 to 35 mm on the foot |
| **Flesh:** how far muscle and skin stand out over the bones, about 17 mm on each side of the neck | No close relative keeps the outline of head, neck or chest. Chest, hips and thighs were filled out to come near the published weights. The thighs are about 15 mm deeper from front to back than in *Microraptor*, for muscles that bend the knee. No source was opened for these. The upper arms follow the weight of the arms in the digitized model of Macaulay et al. 2023 | A chest 168 to 184 mm wide. Thighs 0 to 20 mm deeper than in *Microraptor* |
| **Missing bones:** neck, arms and parts of hands and feet have the proportions of [other skeletons and of relatives](#evidence). The last 12 of 37 tail bones are made up | No tail is complete. The last known bone, the 25th, is still about 21 mm long, so an end soon after it would be abrupt | 30 to 40 tail bones and 0.68 to 0.84 m |
| **Carriage:** thigh 47 degrees below level, knee bent to 111 degrees, ankle to 136, back rising 8 degrees, head 7 degrees down, height and curve of the neck, a straight tail | A model of a troodontid, a close relative, has the thigh at 55 degrees and a chicken at 35: Bishop et al. 2018b. Knee and ankle bring the hips to the [height](#evidence) that fits living ground birds. The head is tilted for a level gaze | Thigh 45 to 60 degrees, knee 105 to 130, ankle 130 to 152, head 0 to 15, a tail in long smooth bends |
| **Folded wings:** upper arm 35 degrees off the shoulder blade, elbow bent to 46, wrist to 80. The blade rises 27 degrees from the line of the hips | The shoulder of IGM 100/982 shows 30 degrees. Skeletons of relatives average 54, 46 and 99 (Senter and Robins 2015), but then the outer feathers of the hand would reach about 4 cm into the ground. A steep blade lifts them: 27 is the upper end of the 15 to 27 in that study | Shoulder 30 to 58 degrees, elbow 43 to 90, wrist 77 to 108. Casts of two relatives bent only to 118 (Senter 2006). Norell and Makovicky 1999 describe the blade as nearly level |
| **Closed lips** cover the teeth. The mouth does not open and has no inside. Half of the upturn of the snout was kept, nostrils are narrow, ears covered | The lips follow Cullen et al. 2023 on meat-eating dinosaurs in general. The skull was crushed from side to side, which exaggerates the upturn (Turner et al. 2012). The nostrils follow birds and crocodiles, the ears living birds | The corner of the mouth 123 to 156 mm behind the snout, here 143. A straighter snout, as in IGM 100/982 |
| **Eyes:** open about 25 by 21 mm, turned 65 degrees off straight ahead, pupils of medium size | To fit the sockets of the skull. The pupil is a choice between two studies: one says that Velociraptor hunted by night (Schmitz and Motani 2011), a larger one leaves it open (Choiniere et al. 2021) | Open 22 to 30 by 17 to 25 mm, turned 55 to 75 degrees |
| **Toes:** the second bone of the raised toe is folded back by 136 degrees, the standing toes are 12 degrees apart | The fold lies between that of a [fossil foot](#evidence) and the 102 degrees that a model of *Deinonychus* allows (Bishop 2019). Standing toes spread under load | Standing toes 5 to 27 degrees apart, as in tracks (Xing et al. 2024, Mudroch et al. 2011) |
| **Horn of the claws:** makes the sickle claw 1.3 times as long as its bone, the others 1.35 times | In a *Microraptor* the sickle claw is 1.45 times as long, read off figure 2 of Pittman et al. 2022, but its horn may have slid forward. With their horn its hand claws curve through an arc 1.35 times as large (Grosmougin et al. 2025) | 1.2 to 1.45 times. Living birds of prey have about 1.25. A sickle claw of 90 to 109 mm |
| **Weight of the tissues** in kg per cubic meter: trunk 850, neck 880, head 890, tail 1,000, limbs 1,040 | Air sacs and hollow bones lighten trunk, neck and head. No work is noted for the numbers | 850 to 950 for the whole animal, here about 900 |
| **Walk:** an easy one at 0.94 m/s. How the toes roll off the ground, the way of the foot through the air, the sway of tail and wings, three looks aside, small differences between the steps | Nobody has seen it walk, so it follows living ground birds. The prints lie almost on one line, so the foot passes higher than theirs and the hips turn less | 0.62 m/s with strides of 0.54 m, or 1.25 m/s with 0.77 m |
| **Nod of the head:** it pauses a little in every step | Only a hint, because nobody knows what this animal did. Pigeons, cranes and fowl hold the head still while only one foot is on the ground and push it forward around the landing of the other. Hawks, owls and geese do not nod (Necker 2007). For quail see Nyakatura and Andrada 2014 | A full nod, or none |
| **How far the other joints turn:** in `adult.json`, part `movement` | What the bones allow was not found. Breastbone and belly ribs lie across the trunk, so it bends little. The legs turn as far as the walk needs and a little more, neck and arms as far as the feathers stay closed. Up and down, the tail bends by up to 5 degrees at each real joint in front of its sixth bone and by 1 behind it, where the bony rods run. The wrist bends only toward the little finger (Sullivan et al. 2010). Nobody knows how it used its wings | Not worked out |
| **Surroundings:** red dunes with low dry shrubs, no grass, a low sun | The rock was wind-blown sand, red to pale orange (Dingus et al. 2008). Fossil roots show that plants grew on the dunes (Dashzeveg et al. 2005), but not which ones. No opened work mentions grass there. Nobody knows whether it hunted by day or by night, so the sun is low | Scattered tufts of plants at the foot of the dunes |
| **Small things:** lashes on the upper lids only, knees and elbows a little out to the sides, the first finger 22 degrees off the others | Lashes as in ostriches, seriemas and secretary birds. Belly and ribs push knees and elbows out. In IGM 100/982 too the first finger stands off the others (Norell and Makovicky 1999) | The first finger 10 to 40 degrees off the others |

What the table says of living birds without naming a work is general knowledge. No source was opened for it.

## Data from others

`bones.npz` holds 16 outlines that were traced from published figures: thigh and shin bone of IGM 100/986 (Norell and
Makovicky 1999), hip bones of IGM 100/985 (Norell and Makovicky 1997), skull and lower jaw of MPC-D 100/25 (Turner et
al. 2012). They were scaled to millimeters, and the hip bones enlarged to the size of IGM 100/986. Most widths of the
skull in `bones.py` and the outline of the head, the line of the lips and the places of eye and nostril in `adult.json`
were read off the same figures. These papers are copyright of the American Museum of Natural History and name no open
license. Three widths of the skull come from a table in Barsbold and Osmolska 1999, and the lengths of most upper teeth
were read off a drawing there. No picture from any of them is stored here.

## References

A note says so if a work was used only in `adult.json` or a script, or could not be read in full.

| Cited as | Work |
| --- | --- |
| Andrada et al. 2022 | Andrada E, Mothes O, Stark H, Tresch MC, Denzler J, Fischer MS, Blickhan R. 2022. Limb, joint and pelvic kinematic control in the quail coping with steps upwards and downwards. Scientific Reports 12:15901. [10.1038/s41598-022-20247-y](https://doi.org/10.1038/s41598-022-20247-y). Read without its figures, except for figure 5, which `adult.json` quotes |
| Barsbold 1983 | Barsbold R. 1983. Carnivorous dinosaurs from the Cretaceous of Mongolia (in Russian). Transactions of the Joint Soviet-Mongolian Palaeontological Expedition 19:1-117 |
| Barsbold and Osmolska 1999 | Barsbold R, Osmólska H. 1999. The skull of *Velociraptor* (Theropoda) from the Late Cretaceous of Mongolia. Acta Palaeontologica Polonica 44:189-219. [Free copy](https://app.pan.pl/archive/published/app44/app44-189.pdf) |
| Benson et al. 2014 | Benson RBJ, Campione NE, Carrano MT, Mannion PD, Sullivan C, Upchurch P, Evans DC. 2014. Rates of dinosaur body mass evolution indicate 170 million years of sustained ecological innovation on the avian stem lineage. PLOS Biology 12:e1001853, Dataset S1. [10.1371/journal.pbio.1001853](https://doi.org/10.1371/journal.pbio.1001853) |
| Bindellini et al. 2025 | Bindellini G, Moscarella A, Makovicky P, Manucci F, Romano M. 2025. *Velociraptor*: the state of the art 100 years after the discovery of this iconic dinosaur. Italian Journal of Geosciences 144:460-486. [10.3301/IJG.2025.22](https://doi.org/10.3301/IJG.2025.22) |
| Bishop 2019 | Bishop PJ. 2019. Testing the function of dromaeosaurid (Dinosauria, Theropoda) 'sickle claws' through musculoskeletal modelling and optimization. PeerJ 7:e7577. [10.7717/peerj.7577](https://doi.org/10.7717/peerj.7577) |
| Bishop et al. 2018a | Bishop PJ, Graham DF, Lamas LP, Hutchinson JR, Rubenson J, Hancock JA, Wilson RS, Hocknull SA, Barrett RS, Lloyd DG, Clemente CJ. 2018a. The influence of speed and size on avian terrestrial locomotor biomechanics: predicting locomotion in extinct theropod dinosaurs. PLOS ONE 13:e0192172. [10.1371/journal.pone.0192172](https://doi.org/10.1371/journal.pone.0192172) |
| Bishop et al. 2018b | Bishop PJ, Hocknull SA, Clemente CJ, Hutchinson JR, Farke AA, Barrett RS, Lloyd DG. 2018b. Cancellous bone and theropod dinosaur locomotion. Part III: inferring posture and locomotor biomechanics in extinct theropods, and its evolution on the line to birds. PeerJ 6:e5777. [10.7717/peerj.5777](https://doi.org/10.7717/peerj.5777) |
| Choiniere et al. 2021 | Choiniere JN, Neenan JM, Schmitz L, Ford DP, Chapelle KEJ, Balanoff AM, Sipla JS, Georgi JA, Walsh SA, Norell MA, Xu X, Clark JM, Benson RBJ. 2021. Evolution of vision and hearing modalities in theropod dinosaurs. Science 372:610-613. [10.1126/science.abe7941](https://doi.org/10.1126/science.abe7941). Read as the accepted manuscript |
| Chotard et al. 2025 | Chotard M, Wang X, Zheng X, Kaye TG, Grosmougin M, Barlow L, Kundrát M, Dececchi TA, Habib MB, Zariwala J, Hartman S, Xu X, Pittman M. 2025. New information on the hind limb feathering, soft tissues and skeleton of *Microraptor* (Theropoda: Dromaeosauridae). BMC Ecology and Evolution 25:37. [10.1186/s12862-025-02372-0](https://doi.org/10.1186/s12862-025-02372-0) |
| Cullen et al. 2023 | Cullen TM, Larson DW, Witton MP, Scott D, Maho T, Brink KS, Evans DC, Reisz R. 2023. Theropod dinosaur facial reconstruction and the importance of soft tissues in paleobiology. Science 379:1348-1352. [10.1126/science.abo7877](https://doi.org/10.1126/science.abo7877). Abstract only |
| Dashzeveg et al. 2005 | Dashzeveg D, Dingus L, Loope DB, Swisher CC, Dulam T, Sweeney MR. 2005. New stratigraphic subdivision, depositional environment, and age estimate for the Upper Cretaceous Djadokhta Formation, southern Ulan Nur Basin, Mongolia. American Museum Novitates 3498:1-31. [10.1206/0003-0082(2005)498[0001:NSSDEA]2.0.CO;2](https://doi.org/10.1206/0003-0082%282005%29498%5B0001:NSSDEA%5D2.0.CO;2) |
| Dececchi and Larsson 2011 | Dececchi TA, Larsson HCE. 2011. Assessing arboreal adaptations of bird antecedents: testing the ecological setting of the origin of the avian flight stroke. PLOS ONE 6:e22292. [10.1371/journal.pone.0022292](https://doi.org/10.1371/journal.pone.0022292) |
| Dececchi et al. 2016 | Dececchi TA, Larsson HCE, Habib MB. 2016. The wings before the bird: an evaluation of flapping-based locomotory hypotheses in bird antecedents. PeerJ 4:e2159. [10.7717/peerj.2159](https://doi.org/10.7717/peerj.2159) |
| Dececchi et al. 2020 | Dececchi TA, Mloszewska AM, Holtz TR, Habib MB, Larsson HCE. 2020. The fast and the frugal: divergent locomotory strategies drive limb lengthening in theropod dinosaurs. PLOS ONE 15:e0223698. [10.1371/journal.pone.0223698](https://doi.org/10.1371/journal.pone.0223698) |
| Dingus et al. 2008 | Dingus L, Loope DB, Dashzeveg D, Swisher CC, Minjin C, Novacek MJ, Norell MA. 2008. The geology of Ukhaa Tolgod (Djadokhta Formation, Upper Cretaceous, Nemegt Basin, Mongolia). American Museum Novitates 3616:1-40. [10.1206/442.1](https://doi.org/10.1206/442.1) |
| Fowler et al. 2011 | Fowler DW, Freedman EA, Scannella JB, Kambic RE. 2011. The predatory ecology of *Deinonychus* and the origin of flapping in birds. PLOS ONE 6:e28964. [10.1371/journal.pone.0028964](https://doi.org/10.1371/journal.pone.0028964). In `adult.json`, for how far the claws of the first and the second toe curve |
| Goetz et al. 2008 | Goetz JE, Derrick TR, Pedersen DR, Robinson DA, Conzemius MG, Baer TE, Brown TD. 2008. Hip joint contact force in the emu (*Dromaius novaehollandiae*) during normal level walking. Journal of Biomechanics 41:770-778. [10.1016/j.jbiomech.2007.11.022](https://doi.org/10.1016/j.jbiomech.2007.11.022). Read without its figures |
| Grosmougin et al. 2025 | Grosmougin M, Wang X, Zheng X, Kaye TG, Chotard M, Barlow LA, Dececchi TA, Habib MB, Zariwala J, Hartman SA, Xu X, Pittman M. 2025. Forelimb feathering, soft tissues, and skeleton of the flying dromaeosaurid *Microraptor*. BMC Ecology and Evolution 25:65. [10.1186/s12862-025-02397-5](https://doi.org/10.1186/s12862-025-02397-5) |
| Han et al. 2014 | Han G, Chiappe LM, Ji S-A, Habib M, Turner AH, Chinsamy A, Liu X, Han L. 2014. A new raptorial dinosaur with exceptionally long feathering provides insights into dromaeosaurid flight performance. Nature Communications 5:4382. [10.1038/ncomms5382](https://doi.org/10.1038/ncomms5382) |
| Hone et al. 2010 | Hone DWE, Tischlinger H, Xu X, Zhang F. 2010. The extent of the preserved feathers on the four-winged dinosaur *Microraptor gui* under ultraviolet light. PLOS ONE 5:e9223. [10.1371/journal.pone.0009223](https://doi.org/10.1371/journal.pone.0009223) |
| Kiat and O'Connor 2024 | Kiat Y, O'Connor JK. 2024. Functional constraints on the number and shape of flight feathers. Proceedings of the National Academy of Sciences 121:e2306639121. [10.1073/pnas.2306639121](https://doi.org/10.1073/pnas.2306639121) |
| Kiat et al. 2025 | Kiat Y, Wang X, Zheng X, Wang Y, O'Connor J. 2025. Wing morphology of *Anchiornis huxleyi* and the evolution of molt strategies in paravian dinosaurs. Communications Biology 8:1633. [10.1038/s42003-025-09019-2](https://doi.org/10.1038/s42003-025-09019-2) |
| Kim et al. 2018 | Kim KS, Lim JD, Lockley MG, Xing L, Kim DH, Piñuela L, Romilio A, Yoo JS, Kim JH, Ahn J. 2018. Smallest known raptor tracks suggest microraptorine activity in lakeshore setting. Scientific Reports 8:16908. [10.1038/s41598-018-35289-4](https://doi.org/10.1038/s41598-018-35289-4) |
| Loope et al. 1999 | Loope DB, Mason JA, Dingus L. 1999. Lethal sandslides from eolian dunes. The Journal of Geology 107:707-713. [10.1086/314377](https://doi.org/10.1086/314377). Read as the authors' proof copy. In `stage.py`, for the steep side of the dunes |
| Lu and Brusatte 2015 | Lü J, Brusatte SL. 2015. A large, short-armed, winged dromaeosaurid (Dinosauria: Theropoda) from the Early Cretaceous of China and its implications for feather evolution. Scientific Reports 5:11775. [10.1038/srep11775](https://doi.org/10.1038/srep11775) |
| Macaulay et al. 2023 | Macaulay S, Hoehfurtner T, Cross SRR, Marek RD, Hutchinson JR, Schachner ER, Maher AE, Bates KT. 2023. Decoupling body shape and mass distribution in birds and their dinosaurian ancestors. Nature Communications 14:1575. [10.1038/s41467-023-37317-y](https://doi.org/10.1038/s41467-023-37317-y) |
| Mason et al. 2023 | Mason NA, Riddell EA, Romero FG, Cicero C, Bowie RCK. 2023. Plumage balances camouflage and thermoregulation in horned larks (*Eremophila alpestris*). The American Naturalist 201:E23-E40. [10.1086/722560](https://doi.org/10.1086/722560). Abstract only |
| Moller 2015 | Møller AP. 2015. The allometry of number of feathers in birds changes seasonally. Avian Research 6:2. [10.1186/s40657-015-0012-3](https://doi.org/10.1186/s40657-015-0012-3) |
| Mudroch et al. 2011 | Mudroch A, Richter U, Joger U, Kosma R, Idé O, Maga A. 2011. Didactyl tracks of paravian theropods (Maniraptora) from the ?Middle Jurassic of Africa. PLOS ONE 6:e14642. [10.1371/journal.pone.0014642](https://doi.org/10.1371/journal.pone.0014642) |
| Napoli et al. 2026 | Napoli JG, Powers MJ, Ruebenstahl AA, Voris JT, Forcellati MR, Chinzorig T, Bhullar BAS, Makovicky PJ, Turner AH, Currie PJ, Flynn JJ, Norell MA. 2026. Cryptic species in the dinosaur fossil record. Proceedings of the National Academy of Sciences 123:e2614968123. [10.1073/pnas.2614968123](https://doi.org/10.1073/pnas.2614968123). Not opened |
| Necker 2007 | Necker R. 2007. Head-bobbing of walking birds. Journal of Comparative Physiology A 193:1177-1183. [10.1007/s00359-007-0281-3](https://doi.org/10.1007/s00359-007-0281-3) |
| Norell and Makovicky 1997 | Norell MA, Makovicky PJ. 1997. Important features of the dromaeosaur skeleton: information from a new specimen. American Museum Novitates 3215:1-28. [Free copy](https://archive.org/details/importantfeatur3215nore) |
| Norell and Makovicky 1999 | Norell MA, Makovicky PJ. 1999. Important features of the dromaeosaurid skeleton II: information from newly collected specimens of *Velociraptor mongoliensis*. American Museum Novitates 3282:1-45. [Free copy](https://archive.org/details/importantfeatur3282nore) |
| Nudds et al. 2011 | Nudds RL, Kaiser GW, Dyke GJ. 2011. Scaling of avian primary feather length. PLOS ONE 6:e15665. [10.1371/journal.pone.0015665](https://doi.org/10.1371/journal.pone.0015665) |
| Nyakatura and Andrada 2014 | Nyakatura JA, Andrada E. 2014. On vision in birds: coordination of head-bobbing and gait stabilises vertical head position in quail. Frontiers in Zoology 11:27. [10.1186/1742-9994-11-27](https://doi.org/10.1186/1742-9994-11-27) |
| Persons and Currie 2014 | Not identified, see [above](#what-could-not-be-opened) |
| Persons and Currie 2016 | Persons WS, Currie PJ. 2016. An approach to scoring cursorial limb proportions in carnivorous dinosaurs and an attempt to account for allometry. Scientific Reports 6:19828. [10.1038/srep19828](https://doi.org/10.1038/srep19828) |
| Pittman et al. 2022 | Pittman M, Bell PR, Miller CV, Enriquez NJ, Wang X, Zheng X, Tsang LR, Tse YT, Landes M, Kaye TG. 2022. Exceptional preservation and foot structure reveal ecological transitions and lifestyles of early theropod flyers. Nature Communications 13:7684. [10.1038/s41467-022-35039-1](https://doi.org/10.1038/s41467-022-35039-1) |
| Roy et al. 2020 | Roy A, Pittman M, Saitta ET, Kaye TG, Xu X. 2020. Recent advances in amniote palaeocolour reconstruction and a framework for future research. Biological Reviews 95:22-50. [10.1111/brv.12552](https://doi.org/10.1111/brv.12552) |
| Saitta et al. 2018 | Saitta ET, Gelernter R, Vinther J. 2018. Additional information on the primitive contour and wing feathering of paravian dinosaurs. Palaeontology 61:273-288. [10.1111/pala.12342](https://doi.org/10.1111/pala.12342). Not opened, quoted in Roy et al. 2020 |
| Schmitz and Motani 2011 | Schmitz L, Motani R. 2011. Nocturnality in dinosaurs inferred from scleral ring and orbit morphology. Science 332:705-708. [10.1126/science.1200043](https://doi.org/10.1126/science.1200043). Abstract only |
| Senter 2006 | Senter P. 2006. Comparison of forelimb function between *Deinonychus* and *Bambiraptor* (Theropoda: Dromaeosauridae). Journal of Vertebrate Paleontology 26:897-906. [10.1671/0272-4634(2006)26[897:COFFBD]2.0.CO;2](https://doi.org/10.1671/0272-4634%282006%2926%5B897:COFFBD%5D2.0.CO;2). Not opened, quoted in Sullivan et al. 2010 |
| Senter and Robins 2015 | Senter P, Robins JH. 2015. Resting orientations of dinosaur scapulae and forelimbs: a numerical analysis, with implications for reconstructions and museum mounts. PLOS ONE 10:e0144036. [10.1371/journal.pone.0144036](https://doi.org/10.1371/journal.pone.0144036) |
| Senter et al. 2012 | Senter P, Kirkland JI, DeBlieux DD, Madsen S, Toth N. 2012. New dromaeosaurids (Dinosauria: Theropoda) from the Lower Cretaceous of Utah, and the evolution of the dromaeosaurid tail. PLOS ONE 7:e36790. [10.1371/journal.pone.0036790](https://doi.org/10.1371/journal.pone.0036790) |
| Stony Brook University 2026 | Stony Brook University. 2026. Multiple species of the fearsome *Velociraptor* existed. [Press release](https://www.newswise.com/articles/multiple-species-of-the-fearsome-velociraptor-existed), December 7, 2026 |
| Sullivan et al. 2010 | Sullivan C, Hone DWE, Xu X, Zhang F. 2010. The asymmetry of the carpal joint and the evolution of wing folding in maniraptoran theropod dinosaurs. Proceedings of the Royal Society B 277:2027-2033. [10.1098/rspb.2009.2281](https://doi.org/10.1098/rspb.2009.2281) |
| Turner et al. 2007 | Turner AH, Makovicky PJ, Norell MA. 2007. Feather quill knobs in the dinosaur *Velociraptor*. Science 317:1721. [10.1126/science.1145076](https://doi.org/10.1126/science.1145076) |
| Turner et al. 2012 | Turner AH, Makovicky PJ, Norell MA. 2012. A review of dromaeosaurid systematics and paravian phylogeny. Bulletin of the American Museum of Natural History 371:1-206. [10.1206/748.1](https://doi.org/10.1206/748.1) |
| Turner et al. 2021 | Turner AH, Montanari S, Norell MA. 2021. A new dromaeosaurid from the Late Cretaceous Khulsan locality of Mongolia. American Museum Novitates 3965:1-46. [10.1206/3965.1](https://doi.org/10.1206/3965.1) |
| Wang et al. 2017 | Wang X, Pittman M, Zheng X, Kaye TG, Falk AR, Hartman SA, Xu X. 2017. Basal paravian functional anatomy illuminated by high-detail body outline. Nature Communications 8:14576. [10.1038/ncomms14576](https://doi.org/10.1038/ncomms14576) |
| Wang et al. 2022 | Wang X, Cau A, Guo B, Ma F, Qing G, Liu Y. 2022. Intestinal preservation in a birdlike dinosaur supports conservatism in digestive canal evolution among theropods. Scientific Reports 12:19965. [10.1038/s41598-022-24602-x](https://doi.org/10.1038/s41598-022-24602-x) |
| Wikimedia Commons | Photographs of a [greater roadrunner](https://en.wikipedia.org/wiki/Greater_roadrunner), a [MacQueen's bustard](https://en.wikipedia.org/wiki/MacQueen%27s_bustard), a [Pallas's sandgrouse](https://en.wikipedia.org/wiki/Pallas%27s_sandgrouse) and a [desert lark](https://en.wikipedia.org/wiki/Desert_lark), opened on these pages in December 2026. Only for the tones of the feathers |
| Wikipedia | *Velociraptor*. [Article](https://en.wikipedia.org/wiki/Velociraptor). Only for the number IGM 100/976, see [above](#what-could-not-be-opened) |
| Xing et al. 2024 | Xing L, Niu K, Lockley MG, Romilio A, Deng K, Persons WS. 2024. Deinonychosaur trackways in southeastern China record a possible giant troodontid. iScience 27:109598. [10.1016/j.isci.2024.109598](https://doi.org/10.1016/j.isci.2024.109598) |
| Xu et al. 2010 | Xu X, Choiniere JN, Pittman M, Tan Q, Xiao D, Li Z, Tan L, Clark JM, Norell MA, Hone DWE, Sullivan C. 2010. A new dromaeosaurid (Dinosauria: Theropoda) from the Upper Cretaceous Wulansuhai Formation of Inner Mongolia, China. Zootaxa 2403:1-9. [10.11646/zootaxa.2403.1.1](https://doi.org/10.11646/zootaxa.2403.1.1) |
| Xu et al. 2017 | Xu X, Currie P, Pittman M, Xing L, Meng Q, Lü J, Hu D, Yu C. 2017. Mosaic evolution in an asymmetrically feathered troodontid dinosaur with transitional features. Nature Communications 8:14972. [10.1038/ncomms14972](https://doi.org/10.1038/ncomms14972) |
| Zhang et al. 2017 | Zhang R, Ji Q, Luo G, Xue S, Ma S, Li J, Ren L. 2017. Phalangeal joints kinematics during ostrich (*Struthio camelus*) locomotion. PeerJ 5:e2857. [10.7717/peerj.2857](https://doi.org/10.7717/peerj.2857). Read without its figures |
