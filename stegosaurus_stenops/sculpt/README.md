# How this Stegosaurus was made

**The bones of this animal are known well. What covered them is not: nobody has described scales of its species, and the
color of no stegosaur is known.** It is a young adult *Stegosaurus stenops* of unknown sex, a plant-eater that lived
about 150 million years ago in what is now Wyoming. The model follows one skeleton, "Sophie" (NHMUK PV R36730) in the
Natural History Museum in London, one of the two most complete of its kind (Maidment et al. 2015).

The shape rests on the published scan of this skeleton as it is mounted, and not all of the mount is bone. Replicas are
the head, the left foreleg, both hands, the left hip blade, the right coracoid (a bone of the shoulder), tail vertebrae
4 to 19 and the bodies of 1 to 3, plate 14, 34 of the 36 small bones below the tail, several neck ribs and some toe
bones. The real skull is in pieces and kept apart (IFLScience 2024). The front bone of its lower jaw and parts of its
palate were not preserved (Lautenschlager et al. 2016). The left legs of the model are mirror images of the right ones.

In its living pose it is 5.7 m long in a straight line from beak to tail tip, 1.9 m high at the back and 2.4 m at the
highest plate, all estimated. It weighed **about 1,680 kg** (1,560 to 2,120), estimated from published volumes of this
very skeleton. This sculpture comes to 1,711 kg by its own volume. The training model in
[mesozoic-labs](https://github.com/mesozoic-labs/mesozoic-labs), a simpler body that walks in a simulation, weighs 1,560
kg, the value of Brassey et al. 2015. Full-grown animals were about 1.15 to 1.22 times as long.

What is known stands under [Evidence](#evidence), what had to be assumed and the reason for it under
[Assumptions, and why](#assumptions-and-why), and every work that was used under [References](#references).

## Build it

Set up as the [front page](../../README.md#build-the-large-files) says. Then, from the root of the repository:

```bash
SCULPT=stegosaurus_stenops/sculpt OUT=build/stegosaurus_stenops
venv/bin/python $SCULPT/make.py form $OUT     # sculpt the shape and measure it: form.npz
venv/bin/python $SCULPT/make.py rig $OUT      # joints, a sweep through their ranges, the walk: rig.npz, walk.npz
venv/bin/python $SCULPT/make.py skin $OUT     # lay the skin out flat and paint it: skin.npz, textures/
venv/bin/python $SCULPT/make.py blend $OUT    # skin, joints, shore and light in one file: animal.blend
```

This takes about 23 minutes on four cores and up to 3.5 GB of memory. The animal has 445,000 triangles. Each build
overwrites `animal.blend`, so keep a file that you painted by hand under another name. All meshes but `teeth` have
[two color images](../../README.md#change-a-skin): paint a change into both. To see a new build in MuJoCo, copy
`animal.blend` to `stegosaurus_stenops/stegosaurus_stenops.blend`, [export](../../README.md#export) the skin and run
`venv/bin/python $SCULPT/make.py model $OUT stegosaurus_stenops/demo_skin`, which rewrites `adult.xml` and `walk.npz`.

Sizes, colors and movement stand in `adult.json`, each group with its basis and sources. Change them there and run all
steps again. The part `about` names units and axes. For example, `low` and `middle` in `colors.plates` are the main
colors of the plates, `length` in `spikes.rows` is the length of a spike and `movement.feeding.turns` the angles of a
pose. After a change in `skin` or `colors`, the steps `skin` and `blend` are enough. After one in `movement`, run `rig`
and `blend`, and for MuJoCo go on as above. `joints`, `stations` and `limb_slices` (cuts through body and legs), the
place of the head and the tables of the mouth describe one pose of one skeleton: change all of them or none, with the
muscles and folds that lie on them. Change other sizes one at a time, within the `range` of their group.

`check.py` compares the finished shape with the part `evidence`, sizes set down before the sculpting, so it also reports
what you changed on purpose. Leave `evidence` as it is: `rig` weighs the body with it. To judge a step or try something
out (the last command needs a full `skin` first and leaves small images: run `skin` in full again before `blend`):

```bash
venv/bin/python $SCULPT/clay.py $OUT/form.npz sheet.png sheet            # from all sides, or: details, close
venv/bin/python $SCULPT/clay.py $OUT/form.npz bones.png side --bones     # the skeleton inside the body
venv/bin/python $SCULPT/clay.py head head.png face face_34 --voxel 3     # only the head, coarse: minutes, no build
venv/bin/python $SCULPT/check.py $OUT/form.npz --stations                # sizes beside the evidence
venv/bin/python $SCULPT/make.py skin $OUT --size 0.25 --only plates      # a quick try of the paint
```

| File | What it holds |
| --- | --- |
| `adult.json`, `bones.npz`, `adult.py`, `bones.py` | The numbers with their sources, the scanned bones in their living pose, and the code that loads them |
| `body.py`, `muscles.py`, `legs.py`, `feet.py`, `folds.py` | Trunk, neck and tail. The muscles that show. The legs. Hands, feet and hooves. The folds, and the loose skin between body and legs |
| `head.py`, `face.py`, `mouth.py`, `beak.py` | Skin over the skull. Eyes, nostrils, ears and the line of the mouth. The cut of the mouth and the teeth. The horn of the beak |
| `plates.py`, `animal.py` | The 19 plates, the four spikes, and the collar of skin at the foot of each. The code that joins all flesh to one closed skin and sets plates, horn, hooves, eyes and teeth into it |
| `skin.py`, `charts.py`, `regions.py`, `bosses.py`, `ossicles.py` | The painting from start to end. The flat pieces of the hide, which is two meshes: `near` is head, neck and the legs below knee and elbow, `body` the rest. Which scales cover each place. The large domed scales. The flat scales over bony grains |
| `hide.py`, `colors.py`, `accents.py`, `blades.py`, `keratin.py`, `lining.py` | The paint: relief, dust and mud. Colors of the hide. Lids, nostrils, ears and the edge of the mouth. Plates. Beak, spikes and hooves. The inside of the mouth |
| `skeleton.py`, `rigging.py`, `gait.py`, `figure.py`, `stage.py` | The joints. How the skin follows them and what each part weighs. The walk and the poses. The painted animal in Blender. The shore, the plants, the light and the cameras |
| `make.py`, `clay.py`, `check.py` | The commands above |
| [`tools/sculptkit/`](../../tools/sculptkit/README.md) | The tools that all animals here except the T. rex share, with a part for [large animals on four legs](../../tools/sculptkit/README.md#large-animals-on-four-legs) |

## Hold a pose

`python stegosaurus_stenops/view.py --still feeding` holds a pose in
[MuJoCo](../../README.md#watch-an-animal-in-mujoco). Add `--film pose.png` to save a picture of it. There are five:
`standing`, `feeding`, `watching`, `striking` and `looking_back`. In Blender the rig has three animations: the walk
(`recorded_motion`, 144 frames), the sweep through the joints (`range_of_motion`), and `poses`, which shows the five in
this order on its frames 1 to 5. The [front page](../../README.md#render-an-animal-in-blender) says how to switch.

## Evidence

**Measured** means that a source was opened and gives the number, or that it was read off a published picture or scan
with its own scale. **Estimated** means scaled, computed, taken from relatives, or known only second-hand. What no
fossil decides is listed [further down](#assumptions-and-why). What "can be defended" was worked out here and is not
published. Codes such as DMNH 2818 are the catalog numbers of fossils in museums. USNM 4934 is the skeleton on which
the species is based.

| Feature | This animal | Basis |
| --- | --- | --- |
| Length | 5.7 m, with horn on the beak | Estimated from the scan in its living pose. 5.5 to 6 m can be defended, the range that Maidment et al. 2015 give. The thigh bone of DMNH 2818, a full-grown animal, is over 1.0 m long, that of USNM 4934 1.06 m, that of Sophie 0.87 m. Animals of their size were therefore about 6.6 to 7 m long. YPM 1853, larger still, has a thigh bone of 1.35 m (Brassey et al. 2015, supplement) |
| Weight | 1,711 kg, about 30 percent of it on the hands | Estimated: the volume of this body times the [densities](#assumptions-and-why) that Dempsey et al. 2025 assume for its parts. Other results stand [below](#where-the-sources-disagree). A full-grown animal of the same shape would weigh about 2.6 to 3.1 tonnes |
| Number and size of the plates | 19, no two alike. The largest, number 13, stands just behind the hips and 0.53 m out of the skin | 18 were found. Their outlines are measured on photographs in Maidment et al. 2015, rebuilt parts included: number 2 and all from 7 on are broken or partly filled with plaster, the size of 17 cannot be told and 19 has lost its edges. On them, the bone of number 13 is 0.62 m high and 0.58 m long as it is today. In the scan it is 5 percent larger. One of its edges is lost, so it was larger (Galton 2020). Maidment et al. print 0.785 m as its height. By their own photograph that is a slanting measure. The nineteenth plate is [assumed](#assumptions-and-why) |
| Rows and places of the plates | Two rows that alternate | Two rows: measured, because rock lay between the lower ends of plates that overlap (Carpenter 1998, Galton 2020). Order and places: estimated, evened out between USNM 4934, whose plates lay in order (Gilmore 1914), and the map of Sophie's quarry (Maidment et al. 2015). Plates 4 to 12 therefore stand 0.15 to 0.45 m farther forward than in the mount, and 14 to 18 stand 0.1 to 0.2 m farther back. Which edge points forward follows the photographs in Maidment et al. 2015. For 8 to 10 it is uncertain, and number 10 fits the picture in Galton 2020 better turned around. One edge of number 13 runs out in fingers of bone. The text of Maidment et al. puts it behind. Here it is in front, as on their photograph and in Galton 2020 |
| Horn on the plates | Smooth, with fine grooves | That horn covered the plates is estimated: both faces of the bones are full of grooves of blood vessels, as under horn (Gilmore 1914), and one plate of a relative, *Hesperosaurus* SMA 0018, kept the print of a smooth cover with fine parallel lines. Its authors take it for horn but say that this is not proven (Christiansen and Tschopp 2010) |
| Use of the plates | Not known | Giving off heat is possible as a side effect (Farlow et al. 2010). Defense (Gilmore 1914), display and recognition (Carpenter 1998) have been proposed. None of these is shown |
| Spikes | Four, pointing back and outward and rising by 25 to 28 degrees. 0.42 to 0.44 m long with their horn, 0.38 m of it outside the skin | Bones measured: 345 to 380 mm without their lost tips, Maidment et al. 2015. For these 3 cm were added, an estimate. Directions estimated from the mount and from Carpenter 1998: a photograph of spikes of DMNH 2818 as they were found, and drawings of the tail of the species. How far the horn went beyond the bone is [assumed](#assumptions-and-why) |
| Hind legs | Columns, almost straight. Hip joint 1.48 m above the ground, knee at 165 degrees | Thigh bone measured: 0.868 m, Maidment et al. 2015. That is not the distance between the joints: hip and knee lie 0.767 m apart, knee and ankle 0.520 m, read off the scan. The angle follows from these lengths and is an estimate, 160 to 172 can be defended. A straight knee was possible in its relative *Kentrosaurus*: Mallison 2010 |
| Forelegs | Shoulder joint 0.84 m above the ground, upper arm sloping 36 degrees back, elbow bent to 135 degrees | Estimated from the fit of the scanned bones. From joint to joint it is 0.355 m to the elbow and 0.385 m from there to the wrist. See [below](#where-the-sources-disagree) |
| Trunk | 0.98 m wide over the ribs, 1.31 m over the front ends of the hip blades, its widest place | Estimated from the scan. The mount in the museum looks different. Some of its ribs look straightened, probably by crushing (Brassey et al. 2015, supplement), and its shoulder blades stand 8 to 12 cm off them. Here the lower ends of ribs 3 to 9 of the back are bent in, and the shoulder blades are turned inward by 8 degrees |
| Root of the tail | Its bones speak for a level tail | The rear face of the last hip vertebra looks upward and the first tail vertebra is wedge-shaped (Carpenter 1998, Galton 2020). The tails of USNM 4934 and *Kentrosaurus* leave the hips straight (Gilmore 1914, Mallison 2010), and no prints of a dragging tail are known |
| Skull | 375 mm long, small and narrow. The head is 18 cm wide with its skin | Length measured on the skull that Lautenschlager et al. 2016 put together on the computer from its loose bones. The head in the scan, a replica, is 153 mm wide at that length. The skin over it is estimated |
| Beak and mouth | Horn on the toothless front of both jaws. Small teeth, 4 to 9 mm inside the face. Behind them a firm band under the skin joins cheek bone and lower jaw | The toothless bone at the tip of the lower jaw is pitted, the one above it rather smooth, both seen on USNM 4934. Both probably carried horn: Gilmore 1914. The place of the teeth is measured on the replica of the head in the scan. Sharpe et al. 2025 propose the band for dinosaurs, and a flange on the cheek bone of *Stegosaurus* fits it |
| Eyes, nostrils and ears | Eyeballs 50 mm wide. Nostrils low, right behind the horn | Eyeballs estimated: a rule for birds (Herne et al. 2026) gives 55 mm, and 50 are taken because the sockets are only 48 to 55 mm high. 40 to 58 mm can be defended. Nostrils estimated after living animals: Witmer 2001. The place of the ears is estimated from the bones |
| Feet and hands | Three toes with blunt hooves in front of a thick heel pad, sole 33 cm long and 29 wide. In the hands five bones stand upright in a half ring, with hooves only on the two inner fingers, sole 20 cm long and 29 wide | Toes measured on the bones: Gilmore 1914, Maidment et al. 2015. Hands estimated from other skeletons of *Stegosaurus*, because no bone of these hands was found: Senter 2010, Gilmore 1914. Pads and sizes estimated with footprints that are ascribed to stegosaurs: Castanera et al. 2024, Guillaume et al. 2022. The latter suggest that relatives of *Dacentrurus* made the type with a long heel (*Deltapodus*), and the group of *Stegosaurus* one with a shorter heel (*Stegopodus*). The heel pad here lies between the two |
| Scales | 750,000 scales, painted as color and relief, not modeled. They are 4 to 4.5 mm wide on the flanks, 6.4 on the upper arm and 7.1 at the elbow. Between them lie 591 domed ones, mostly 7 to 23 mm wide | Estimated from two relatives. The ribs of *Hesperosaurus* SMA 0018 have scales of 2 to 7 mm, mostly 4 to 5 (Christiansen and Tschopp 2010), a patch of skin of *Gigantspinosaurus* ZDM 0019, which its authors think may come from elbow, upper arm and the side of the body beside them, 5.7 to 9.2 mm (Xing et al. 2008). The domed scales are about as wide as those of the two relatives, 10 to 24 mm. The soles follow casts of footprints: Guillaume et al. 2022, Mateus et al. 2011. No scales are known from the head, back, belly, hips, thighs or tail of a stegosaur |
| Bony grains in the skin | Known from the species, not from this animal | Five other finds of the species have them, and Maidment et al. 2015 count them among its marks. Where they sat is disputed: Gilmore 1914 puts those of USNM 4934 on the sides of the neck, Carpenter 1998 those of DMNH 2818 under the throat, and Galton 2020 thinks that the ones beside the neck had moved there |
| Joints | The elbow moves between 60 and 170 degrees, the knee between 60 and 175. The rest is in `adult.json`, part `movement` | No published range for a joint of *Stegosaurus* was found. Upper arm, elbow, thigh, knee and ankle are estimated from *Kentrosaurus*, whose forearm could not turn: Mallison 2010. Maidment and Barrett 2014 say so of four-footed ornithischians, the large group of plant-eaters to which it belongs |
| Slow walk | 0.58 m/s with strides of 1.15 m, each foot on the ground for about 70 to 74 percent of the time. The body as a whole (its center of mass) sways 0.17 m from side to side and rises and falls by 2 cm, the hips by 5 cm | Estimated, and animated, not simulated. Stride and order of the feet follow trackways, rows of footprints, that are thought to be of stegosaurs (Castanera et al. 2024). The stride is scaled to this animal and shortened from 1.24 to 1.15 m, because the forelegs hardly reach farther. The time on the ground is that of upright mammals (Usherwood and Self Davies 2017). The feet come down nearly flat, as those of elephants do (Hutchinson et al. 2006). 0.45 to 0.75 m/s can be defended. How the body moves is calculated from the weight of all parts: the point on which it rests always lies at least 10 cm inside the area between the standing feet. The head is lowest while one hand stands alone, as in walking horses: Loscher et al. 2016. A wrist tilts by up to 12 degrees while its hand stands. That is a technical margin for a hand made in one stiff piece, not a movement of the animal |
| Place of the find | Perhaps a pond or a cut-off bend of a river, in a land of giant araucarias, conifers like the living monkey puzzle tree | The animal may have died there, and the rock just below the find, part of the Morrison Formation, is mostly olive-green clay: Maidment et al. 2015. Araucarias at least 64 to 78 m high grew in the same basin (Gee et al. 2025). Ferns, horsetails and cycads (plants like small palms) are known from that formation: National Park Service, Richmond 2023 |

### Where the sources disagree

| Question | What the sources say | This model |
| --- | --- | --- |
| How many plates? | Maidment et al. 2015 infer a lost plate from a gap above the front of the tail. The finders thought that a bulldozer may have destroyed one, quoted by Galton 2020. He himself fills the gap with plate 15, which lay 2 m away, takes the 18 for the whole series and counts 17 for three other skeletons of the species | 19, a choice. The plates then overlap a little, as in skeletons found in place. With 18, four of the others would move and five would change sides, so it is not enough to take out number 14 |
| How heavy? | From the volume of the body Brassey et al. 2015 compute 1,560 kg (1,082 to 2,256), Dempsey et al. 2025 get 1,676 and 2,063. From the girth of the limb bones Brassey et al. get 2,355 to 3,751 kg | The volume. Brassey et al. offer an explanation: the animal was still growing, and the rule for the girth was made for full-grown animals. Corrected for growth, the girth gives 1,823 and 2,158 kg |
| Forelegs bent or upright? | Gilmore 1914 bends them strongly. Maidment and Barrett 2012 turn the elbows outward by about 30 degrees. Mallison 2010 finds those of *Kentrosaurus* nearly upright in the walk. Dempsey et al. 2023 find less leverage in *Stegosaurus* than in *Kentrosaurus* for the muscles that pull the elbow inward. In living animals much of it goes with sprawling legs, but they warn that muscles alone do not settle a posture | Nearly upright. In one trackway thought to be of a stegosaur, measured here on the map in Castanera et al. 2024, the hands stand only 1.38 times as far out as the feet |
| Horn along the jaws, and cheeks? | Czerkas 1999 wanted horn along the whole jaw and no cheeks. Reichel 2010 reports that others have suggested cheeks, supported by a ridge on the upper jaw. Beside the lower teeth, too, runs a ridge of bone, up to 17 mm high, with a row of holes for nerves and vessels (Gilmore 1914). Buchholz 2001 takes it for damage by crushing, but argues for cheeks as well. The upper teeth of most stegosaurs are set in from the edge of the jaw (Sanchez-Fenollosa and Cobos 2025), read here as room for a fold of skin. Nabavizadeh 2020 rejects a cheek of muscle | Horn on the toothless front only, and beside the teeth a nearly flat fold of skin without muscle. Both are choices |
| How long was the horn of the spikes? | Probably less than 10 mm beyond the bone, because broken bone tips had healed: McWhinney et al. 2001, quoted by Galton 2020. About 40 mm as drawn in Gilmore 1914. Brown 2017 expects horn that made plates and spines of stegosaurs much longer. If it grew as on his *Borealopelta* it would be about 105 to 132 mm, computed here from his table, whose values scatter widely | 40 mm, a choice between them. No horn of a spike has been found |

### What could not be opened or checked

McWhinney et al. 2001 on injured spikes, Czerkas 1999 on the beak and Brassey et al. 2017 on the hind leg muscles of
this very skeleton could not be opened. The first two are known here only through Galton 2020 and Buchholz 2001, a
letter to a mailing list, and the muscles of the thighs are estimated without the third. Of Nabavizadeh 2020, Parrish et
al. 2004 and Herrero Gascón and Pérez-Lorente 2017 only the abstract was read, of the map of the quarry only the small
prints in Maidment et al. 2015 and Galton 2020. The skeleton itself was seen only as a scan and on photographs. No
trackway is known that is surely of *Stegosaurus*.

## Assumptions, and why

No fossil decides these points. The ones that change the look most come first. An estimate in the table above is an
assumption too: that the replicas in the mount have the right size, and that Sophie was built, and moved, like the
relatives and living animals that the estimate was taken from. Ranges in the last column were worked out here and are
not published, unless a work is named.

| Assumed | Why | What would also fit |
| --- | --- | --- |
| **Color:** gray-brown, dark and faintly patched on the back, paler on the belly, with a dark face and a pale throat. Orange-brown plates with a dark upper border and pale worn edges, pale spikes with dark ends | No color of a stegosaur is known. Dark above and pale below follows two other dinosaurs, *Borealopelta* (Brown et al. 2017) and *Psittacosaurus* (Vinther et al. 2016). Flanks and belly are kept pale, so that this shows from afar. The tones follow the animals listed below the table | An evenly gray-brown animal: living plant-eaters of more than about a tonne generally lack dark above and pale below (Brown et al. 2017). Or much stronger colors in the plates |
| **A nineteenth plate:** number 14, 0.58 m high and 0.60 m long | Nothing was found of it. It fills a gap, see [above](#where-the-sources-disagree), and has the outline of the largest plate of USNM 4934 in Gilmore 1914, made smaller | 18 plates, as Galton 2020 counts them. Or a number 14 that is 0.47 to 0.67 m high |
| **How the plates sit:** even numbers on the left, leaning outward by 5 to 15 degrees, 2 to 11 cm deep in the skin | The bones do not tell the sides (Maidment et al. 2015), so they are as in the mount. Only skin held the plates, so the lean is open. The depth follows the rough scars at their foot (Maidment et al. 2015, Carpenter 1998) | A mirror image. Numbers 8 to 10 turned around, see [above](#evidence). 0 to 25 degrees of lean. A third of each plate in the skin (quoted by Galton 2020) |
| **Horn beyond the bone:** up to 5 cm at the top of a plate, about 8.5 percent of its height, 1.5 cm at its edges, 4 cm at the tip of a spike | No fossil shows where it ended. Gilmore 1914 drew 13 to 14 percent at the top of a plate. With less than here, more and more of the scanned bones would stick out of it. On the spikes it lies between the [sources](#where-the-sources-disagree) | 0 to 33 percent at the top of a plate, as much as on the longest spine of *Borealopelta* (Brown 2017). 0.5 to 13 cm on a spike |
| **Neck and head** held low: beak 1.09 m above the ground in the sculpture, about 1.0 m in the walk. Head tilted 20 degrees down | The neck bones lie as they fit together in the mount, and the trunk is tilted up in front by 5.5 degrees. In the mount the beak hangs lower, because its forelegs are strongly bent. The head tilts like that of a plant-eater that looks ahead | The beak at 0.6 to 1.3 m. The trunk tilted by 3 to 8 degrees, the head by 0 to 40 |
| **Tail** level, its tip 1.53 m above the ground | The bones of its root speak for that, see [above](#evidence). In the mount it climbs by 18 to 31 degrees | The tip at 1.3 to 1.9 m |
| **Belly and flesh:** the belly 0.69 m above the ground, muscle and skin drawn round the bones | Nothing of them is preserved. The muscles follow the bones, living rhinoceroses and elephants, and the volumes in Brassey et al. 2015 and Dempsey et al. 2025. Reptiles have hardly any flesh on the face, so the skin lies close there | The belly at 0.62 to 0.80 m. Skin 1 cm higher, lower or wider. Muscles that stand out half or twice as far |
| **Stance:** forelegs nearly upright, elbows 2 cm outside the shoulder joints, hands and feet turned outward by 20 degrees | On the forelegs the [sources](#where-the-sources-disagree) disagree. In the trackway that was measured here the feet turn outward by 25 degrees on average, in the text of Castanera et al. 2024 by about 35. For an animal that stands still, a little less was taken | Upper arms that slope back by 30 to 45 degrees, elbows up to 10 cm outside. Feet turned by 10 to 35 |
| **Beak, lips and cheeks:** horn to 6 or 7 cm behind the tip. No teeth in sight while the mouth is closed: a low soft edge of skin covers them. The mouth ends just behind the last tooth, 18 cm behind the tip. No fleshy lips and no cheeks | None of this is preserved. The horn follows the only published model, Lautenschlager et al. 2016, the soft edge lizards and tortoises. No living reptile or bird has a muscle in its cheek | Horn that ends 45 to 75 mm behind the tip, a mouth that ends 15 to 21.5 cm behind it. Horn along the whole jaw, or cheeks, see [above](#where-the-sources-disagree) |
| **Bony grains in the skin:** about 20 mm wide on the throat, 13 on the sides of the neck, each under a flat scale | None were found with Sophie, and whether this animal had them is not known (Maidment et al. 2015). Both disputed places are shown, with the sizes of both finds | A neck without them: in `adult.json`, set `sown` to 0 for both regions in `skin.grains` |
| **All other scales:** from 2 mm on the eyelids to 8 at the foot of the plates. How high the domed ones stand, 1.5 to 2.8 mm, and where they lie | The sizes lie between those of the two relatives. No height of a domed scale has been published | Not worked out |
| **Folds:** seven large ones on each side, short fine ones at neck, tail root and joints | None are preserved. They lie where joints bend and follow photographs of black rhinoceroses (King'ori et al. 2024) and the wrinkles of elephants (Schulz et al. 2024) | Not worked out |
| **Eyes, nostrils and ears:** three rough scales above each eye, 35 by 24 mm of the eyeball in sight between the lids, nostrils of 17 by 8.5 mm, and ears that are only shallow dents | The scales follow the small bones above the eye, lids and ears follow tortoises and crocodiles. No skin from the head of a stegosaur is known, and no ear opening | Two to four scales. 30 by 20 to 40 by 28 mm of the eyeball in sight. Nostrils of 10 by 8 to 20 by 15 mm |
| **Weight of the tissues:** 800 kg per cubic meter in the neck, 850 in the trunk, 2,000 in plates and spikes, 1,000 elsewhere | Dempsey et al. 2025 assume them for a model of this very skeleton, to allow for lungs and airways | 1,560 to 2,120 kg for the whole animal |
| **Other limits of the joints:** the neck 70 degrees down, 28 up and 78 to each side, the tail 140 to each side, the jaw 20 | Neck and tail stop before one plate touches another. To the side the tail stops earlier: its root has tight joints (Gilmore 1914), and the long feet of the plates tie its bones together (Carpenter 1998). The others are wide enough for the walk and the poses | The neck up to 91 degrees to a side. The tail 85, as drawn in Carpenter 1998, to 187. The jaw 12 to 25 |
| **Movement:** the five poses. In the walk the head nods by 3 degrees and looks to its left once in the loop, the tail swings, a foot lands on its rear edge with the toes 4 degrees up, and the three strides differ a little | The nod is small because head and neck are light. The tail swings as if it hung behind the body like a chain. No track shows the first touch of a foot, so it follows elephants (Panagiotopoulou et al. 2016). The strides of a real trackway differ more (Castanera et al. 2024). The poses stay inside the limits of the joints | A foot set down level, as by white rhinoceroses (Panagiotopoulou et al. 2019). Half the swing of the tail |
| **Small things:** tongue, vent, the rim of the mouth, the collar of skin at the foot of each plate and spike, the look of pads and hooves, dust, mud, and the thickness, nicks and wear of all horn | None of them is preserved. The collars lie on the rough foot of the plates, the pads follow elephants and rhinoceroses, and the thickness of the horn on the plates follows *Borealopelta* (Brown 2017). For the others no reason is recorded | Collars of 2 to 4 cm at the large plates |
| **Surroundings:** the muddy shore of a pond with ferns, horsetails and cycads, before giant araucarias of up to 46 m | After the place of the find, see [above](#evidence). There is no grass, flower or broad-leaved tree, because none are known from that time. Where things stand, the colors and the light follow no source | Taller araucarias, see [above](#evidence). A half-dry plain with low plants and little wood, as Parrish et al. 2004 describe the formation. That fits mostly its south |

Models for the paint: *Psittacosaurus* for the dark face, turtles for the pale throat, black rhinoceroses and giant
tortoises for the hide, elephants for the feet, black rhinoceroses for the hooves, the shell of hawksbill turtles and
cattle horn for the plates, the skin at the foot of a cattle horn for the collars, the horns of cattle and African
buffalo for the spikes, giant tortoises for the beak, tortoises and large birds for the eyes.

If you turn the joints by hand, do not lift the neck fully and bend it fully to one side at once: plates 6 and 8 would
cut into each other. The prints in the mud belong to the stance of the sculpture, and in the five poses the feet stand
up to 12 cm beside them.

## Data from others

`bones.npz` holds bones and replicas from the scan, which Maidment et al. 2015 published as supporting information S1
under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), thinned to about 111,000 points and changed:

| Part | The scan | Here |
| --- | --- | --- |
| Pose | The mount: forelegs strongly bent, feet at different heights, tail climbing, some ribs straightened, probably by crushing | Taken apart and set up on level ground, trunk tilted up in front, tail level. One limb of each pair is used on both sides. The hind feet are turned outward, the half ring of the hand is closed by 1 cm, seven pairs of ribs are bent in and the shoulder blades turned inward |
| Sizes | Lengths up to 6 percent off those printed in the papers | Head, a replica, enlarged by 3 percent and set straight, the hip blades with the vertebrae joined to them enlarged by 4. Thigh bone, upper arm and shin made 2 to 4 percent smaller |
| Plates | Nine stand turned around, compared with the photographs in the paper. Number 14 is a modeled replica | Turned back, brought to their sizes on these photographs (5 percent smaller to 3 percent larger) and set to their new places. Number 14 is a plain sheet |

In `adult.json` the joints, the cross-sections of body and limbs and most of the head were read off these bones or drawn
around them. The outlines of the 18 found plates were traced on photographs in the same paper, that of plate 14 on a
drawing in Gilmore 1914 (public domain). All were widened by the horn. The folder holds no picture by others.

## References

A note says so if a work was used only in `adult.json`, or could not be read in full.

| Cited as | Work |
| --- | --- |
| Benz 2005 | Benz A. 2005. The elephant's hoof: macroscopic and microscopic morphology of defined locations under consideration of pathological changes. Dissertation, Vetsuisse-Fakultät, Universität Zürich. [Dissertation](https://www.elephantcare.org/_files/ugd/5c07e7_2e070cc4804a41599c4645b163d7360f.pdf). In `adult.json`, for the soles of feet and hands |
| Brassey et al. 2015 | Brassey CA, Maidment SCR, Barrett PM. 2015. Body mass estimates of an exceptionally complete *Stegosaurus* (Ornithischia: Thyreophora): comparing volumetric and linear bivariate mass estimation methods. Biology Letters 11:20140984. [10.1098/rsbl.2014.0984](https://doi.org/10.1098/rsbl.2014.0984) |
| Brassey et al. 2017 | Brassey CA, Maidment SCR, Barrett PM. 2017. Muscle moment arm analyses applied to vertebrate paleontology: a case study using *Stegosaurus stenops* Marsh, 1887. Journal of Vertebrate Paleontology 37:e1361432. [10.1080/02724634.2017.1361432](https://doi.org/10.1080/02724634.2017.1361432). Not opened |
| Brown 2017 | Brown CM. 2017. An exceptionally preserved armored dinosaur reveals the morphology and allometry of osteoderms and their horny epidermal coverings. PeerJ 5:e4066. [10.7717/peerj.4066](https://doi.org/10.7717/peerj.4066) |
| Brown et al. 2017 | Brown CM, Henderson DM, Vinther J, Fletcher I, Sistiaga A, Herrera J, Summons RE. 2017. An exceptionally preserved three-dimensional armored dinosaur reveals insights into coloration and Cretaceous predator-prey dynamics. Current Biology 27:2514-2521. [10.1016/j.cub.2017.06.071](https://doi.org/10.1016/j.cub.2017.06.071) |
| Buchholz 2001 | Buchholz P. 2001. Ornithischian cheeks and turtle beaks. Letter to the Dinosaur Mailing List, an opinion and not a reviewed work. [Letter](https://dml.reptilis.net/2001Feb/msg00770.html) |
| Carpenter 1998 | Carpenter K. 1998. Armor of *Stegosaurus stenops*, and the taphonomic history of a new specimen from Garden Park, Colorado. Modern Geology 23:127-144. [Paper](https://www.canoncity.gov/DocumentCenter/View/3194) |
| Castanera et al. 2024 | Castanera D, Mampel L, Cobos A. 2024. The complexity of tracking stegosaurs and their gregarious behavior. Scientific Reports 14:14833. [10.1038/s41598-024-64298-9](https://doi.org/10.1038/s41598-024-64298-9) |
| Christiansen and Tschopp 2010 | Christiansen NA, Tschopp E. 2010. Exceptional stegosaur integument impressions from the Upper Jurassic Morrison Formation of Wyoming. Swiss Journal of Geosciences 103:163-171. [10.1007/s00015-010-0026-0](https://doi.org/10.1007/s00015-010-0026-0) |
| Czerkas 1999 | Czerkas S. 1999. The beaked jaws of stegosaurs and their implications for other ornithischians. In: Gillette DD (ed.), Vertebrate Paleontology in Utah. Utah Geological Survey Miscellaneous Publication 99-1:143-150. Not opened |
| Dempsey et al. 2023 | Dempsey M, Maidment SCR, Hedrick BP, Bates KT. 2023. Convergent evolution of quadrupedality in ornithischian dinosaurs was achieved through disparate forelimb muscle mechanics. Proceedings of the Royal Society B 290:20222435. [10.1098/rspb.2022.2435](https://doi.org/10.1098/rspb.2022.2435) |
| Dempsey et al. 2025 | Dempsey M, Cross SRR, Maidment SCR, Hutchinson JR, Bates KT. 2025. New perspectives on body size and shape evolution in dinosaurs. Biological Reviews 100:1829-1860. [10.1111/brv.70026](https://doi.org/10.1111/brv.70026) |
| Farlow et al. 2010 | Farlow JO, Hayashi S, Tattersall GJ. 2010. Internal vascularity of the dermal plates of *Stegosaurus* (Ornithischia, Thyreophora). Swiss Journal of Geosciences 103:173-185. [10.1007/s00015-010-0021-5](https://doi.org/10.1007/s00015-010-0021-5) |
| Galton 2020 | Galton PM. 2020. Dermal armor of plated ornithischian dinosaur *Stegosaurus* from Morrison Formation (Upper Jurassic) of Colorado and Wyoming (based mostly on bones collected in 1877-1889 for O. C. Marsh), and Utah. Revue de Paléobiologie 39(2):311-370. [10.5281/zenodo.4460690](https://doi.org/10.5281/zenodo.4460690) |
| Gee et al. 2025 | Gee CT, Xie A, Howell MM. 2025. The whole plant of *Araucaria delevoryasii* and *Agathoxylon hoodii*: giant trees with silicified wood, gently tapering trunks, araucarian seed and pollen cones, and *Brachyphyllum*-type leaves with cuticle from the Upper Jurassic Morrison Formation of the Howe-Stephens Quarry, Wyoming, USA. Geology of the Intermountain West 12:293-314. [10.31711/giw.v12.pp293-314](https://doi.org/10.31711/giw.v12.pp293-314) |
| Gilmore 1914 | Gilmore CW. 1914. Osteology of the armored Dinosauria in the United States National Museum, with special reference to the genus *Stegosaurus*. Bulletin of the United States National Museum 89:1-143. [10.5962/bhl.title.63658](https://doi.org/10.5962/bhl.title.63658) |
| Guillaume et al. 2022 | Guillaume ARD, Costa F, Mateus O. 2022. Stegosaur tracks from the Upper Jurassic of Portugal: new occurrences and perspectives. Ciências da Terra 20:37-60. [10.21695/cterraesj.v20i1.437](https://doi.org/10.21695/cterraesj.v20i1.437) |
| Herne et al. 2026 | Herne MC, Bevitt JJ, Milan L, Hocknull SA, Tait AM, Allen CM, Rozefelds AC, Molnar RE, Weisbecker V, Bell PR. 2026. Cranial anatomy, palaeoneurology, palaeobiology and stratigraphic age of the large-bodied ornithopod, *Muttaburrasaurus langdoni* Bartholomai and Molnar, 1981, from the mid-Cretaceous of Australia. PeerJ 14:e20794. [10.7717/peerj.20794](https://doi.org/10.7717/peerj.20794) |
| Herrero Gascón and Pérez-Lorente 2017 | Herrero Gascón J, Pérez-Lorente F. 2017. Hoof-like unguals, skin, and foot movements deduced from *Deltapodus* casts of the Galve Basin (Upper Jurassic-Lower Cretaceous, Teruel, Spain). Ichnos 24:146-161. [10.1080/10420940.2016.1223655](https://doi.org/10.1080/10420940.2016.1223655). In `adult.json`, for the three blunt toes of the footprints. Abstract only |
| Hutchinson et al. 2006 | Hutchinson JR, Schwerda D, Famini DJ, Dale RHI, Fischer MS, Kram R. 2006. The locomotor kinematics of Asian and African elephants: changes with speed and size. Journal of Experimental Biology 209:3812-3827. [10.1242/jeb.02443](https://doi.org/10.1242/jeb.02443) |
| IFLScience 2024 | Higgs E. 2024. Are dinosaur skeletons in museums the real thing? IFLScience. [News report](https://www.iflscience.com/are-dinosaur-skeletons-in-museums-the-real-thing-75146). Called Higgs 2024 in `adult.json` |
| King'ori et al. 2024 | King'ori E, Waiguchu G, Ruoro M, Muriithi K, Mumbi C, Omondi M, Aminga D, Angwenyi S, Mijele D, Chiyo PI. 2024. Identifying risk factors for *Stephanofilaria*-caused ulcerative dermal lesions, in black and white rhinoceros' meta-population in Kenya. Transboundary and Emerging Diseases 2024:2655970. Only its photographs were used. [10.1155/2024/2655970](https://doi.org/10.1155/2024/2655970) |
| Lautenschlager et al. 2016 | Lautenschlager S, Brassey CA, Button DJ, Barrett PM. 2016. Decoupled form and function in disparate herbivorous dinosaur clades. Scientific Reports 6:26495. [10.1038/srep26495](https://doi.org/10.1038/srep26495) |
| Loscher et al. 2016 | Loscher DM, Meyer F, Kracht K, Nyakatura JA. 2016. Timing of head movements is consistent with energy minimization in walking ungulates. Proceedings of the Royal Society B 283:20161908. [10.1098/rspb.2016.1908](https://doi.org/10.1098/rspb.2016.1908) |
| Maidment and Barrett 2012 | Maidment SCR, Barrett PM. 2012. Does morphological convergence imply functional similarity? A test using the evolution of quadrupedalism in ornithischian dinosaurs. Proceedings of the Royal Society B 279:3765-3771. [10.1098/rspb.2012.1040](https://doi.org/10.1098/rspb.2012.1040) |
| Maidment and Barrett 2014 | Maidment SCR, Barrett PM. 2014. Osteological correlates for quadrupedality in ornithischian dinosaurs. Acta Palaeontologica Polonica 59:53-70. [10.4202/app.2012.0065](https://doi.org/10.4202/app.2012.0065) |
| Maidment et al. 2015, the scan | Maidment SCR, Brassey C, Barrett PM. 2015. The postcranial skeleton of an exceptionally complete individual of the plated dinosaur *Stegosaurus stenops* (Dinosauria: Thyreophora) from the Upper Jurassic Morrison Formation of Wyoming, U.S.A. PLOS ONE 10(10):e0138352. [10.1371/journal.pone.0138352](https://doi.org/10.1371/journal.pone.0138352). The scan is its supporting information S1 |
| Mallison 2010 | Mallison H. 2010. CAD assessment of the posture and range of motion of *Kentrosaurus aethiopicus* Hennig 1915. Swiss Journal of Geosciences 103:211-233. [10.1007/s00015-010-0024-2](https://doi.org/10.1007/s00015-010-0024-2) |
| Mallison 2011 | Mallison H. 2011. Defense capabilities of *Kentrosaurus aethiopicus* Hennig, 1915. Palaeontologia Electronica 14(2):10A. [Paper](https://palaeo-electronica.org/2011_2/255/). In `adult.json`, for the cross-sections of the body |
| Mateus et al. 2011 | Mateus O, Milàn J, Romano M, Whyte MA. 2011. New finds of stegosaur tracks from the Upper Jurassic Lourinhã Formation, Portugal. Acta Palaeontologica Polonica 56:651-658. [10.4202/app.2009.0055](https://doi.org/10.4202/app.2009.0055) |
| McWhinney et al. 2001 | McWhinney LA, Rothschild BM, Carpenter K. 2001. Posttraumatic chronic osteomyelitis in *Stegosaurus* dermal spikes. In: Carpenter K (ed.), The Armored Dinosaurs: 141-156. Indiana University Press, Bloomington. Not opened |
| Nabavizadeh 2020 | Nabavizadeh A. 2020. New reconstruction of cranial musculature in ornithischian dinosaurs: implications for feeding mechanisms and buccal anatomy. The Anatomical Record 303:347-362. [10.1002/ar.23988](https://doi.org/10.1002/ar.23988). Abstract only |
| National Park Service | U.S. National Park Service. Morrison Formation. Dinosaur National Monument. [Page](https://www.nps.gov/dino/learn/nature/morrison-formation.htm) |
| Panagiotopoulou et al. 2016 | Panagiotopoulou O, Pataky TC, Day M, Hensman MC, Hensman S, Hutchinson JR, Clemente CJ. 2016. Foot pressure distributions during walking in African elephants (*Loxodonta africana*). Royal Society Open Science 3:160203. [10.1098/rsos.160203](https://doi.org/10.1098/rsos.160203) |
| Panagiotopoulou et al. 2019 | Panagiotopoulou O, Pataky TC, Hutchinson JR. 2019. Foot pressure distribution in white rhinoceroses (*Ceratotherium simum*) during walking. PeerJ 7:e6881. [10.7717/peerj.6881](https://doi.org/10.7717/peerj.6881) |
| Parrish et al. 2004 | Parrish JT, Peterson F, Turner CE. 2004. Jurassic "savannah": plant taphonomy and climate of the Morrison Formation (Upper Jurassic, Western USA). Sedimentary Geology 167:137-162. [10.1016/j.sedgeo.2004.01.004](https://doi.org/10.1016/j.sedgeo.2004.01.004). Abstract only |
| Reichel 2010 | Reichel M. 2010. A model for the bite mechanics in the herbivorous dinosaur *Stegosaurus* (Ornithischia, Stegosauridae). Swiss Journal of Geosciences 103:235-240. [10.1007/s00015-010-0025-1](https://doi.org/10.1007/s00015-010-0025-1) |
| Richmond 2023 | Richmond DR. 2023. Stratigraphy, sedimentology, and paleoclimatic proxies of the Upper Jurassic Morrison Formation of central Montana. Geology of the Intermountain West 10:223-276. [10.31711/giw.v10.pp223-276](https://doi.org/10.31711/giw.v10.pp223-276) |
| Sanchez-Fenollosa and Cobos 2025 | Sanchez-Fenollosa S, Cobos A. 2025. New insights into the phylogeny and skull evolution of stegosaurian dinosaurs: an extraordinary cranium from the European Late Jurassic. Vertebrate Zoology 75:165-189. [10.3897/vz.75.e146618](https://doi.org/10.3897/vz.75.e146618) |
| Schulz et al. 2024 | Schulz AK, Kaufmann LV, Reveyaz N, Ritter C, Hildebrandt T, Brecht M. 2024. Elephants develop wrinkles through both form and function. Royal Society Open Science 11:240851. [10.1098/rsos.240851](https://doi.org/10.1098/rsos.240851) |
| Senter 2010 | Senter P. 2010. Evidence for a sauropod-like metacarpal configuration in stegosaurian dinosaurs. Acta Palaeontologica Polonica 55:427-432. [10.4202/app.2009.1105](https://doi.org/10.4202/app.2009.1105) |
| Sharpe et al. 2025 | Sharpe HS, Wang Y, Dudgeon TW, Powers MJ, Whitebone SA, Coppock CC, Dyer AD, Sullivan C. 2025. Skull morphology and histology indicate the presence of an unexpected buccal soft tissue structure in dinosaurs. Journal of Anatomy 247:790-818. [10.1111/joa.14242](https://doi.org/10.1111/joa.14242) |
| Usherwood and Self Davies 2017 | Usherwood JR, Self Davies ZT. 2017. Work minimization accounts for footfall phasing in slow quadrupedal gaits. eLife 6:e29495. [10.7554/eLife.29495](https://doi.org/10.7554/eLife.29495) |
| Vinther et al. 2016 | Vinther J, Nicholls R, Lautenschlager S, Pittman M, Kaye TG, Rayfield E, Mayr G, Cuthill IC. 2016. 3D camouflage in an ornithischian dinosaur. Current Biology 26:2456-2462. [10.1016/j.cub.2016.06.065](https://doi.org/10.1016/j.cub.2016.06.065) |
| Witmer 2001 | Witmer LM. 2001. Nostril position in dinosaurs and other vertebrates and its significance for nasal function. Science 293:850-853. [10.1126/science.1062681](https://doi.org/10.1126/science.1062681) |
| Xing et al. 2008 | Xing LD, Peng GZ, Shu CK. 2008. Stegosaurian skin impressions from the Upper Jurassic Shangshaximiao Formation, Zigong, Sichuan, China: a new observation. Geological Bulletin of China 27(7):1049-1053. [Paper](http://www.xinglida.net/pdf/XING_et_al_2008_Stegosaurian_skin.pdf). In Chinese |
