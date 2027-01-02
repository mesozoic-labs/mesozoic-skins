# How this Nanaimoteuthis was made

**Only lower jaws of this animal are known.** No arm, sucker, fin, eye, skin or upper jaw of it has been described.
*Nanaimoteuthis haggarti* lived in the North Pacific 86 to 72 million years ago. Ikegami et al. 2026 read its jaws as
those of a finned octopus (Cirrata), the group of today's dumbo octopuses, which swim with two fins. The lower jaw of
this model follows the largest one found, at its true size and with its broken parts restored. It is the fossil KMNH
IvP 902,001 of the Kitakyushu museum, from Hokkaido in Japan.

Everything else is a reconstruction. Its proportions follow living finned octopuses, above all *Cirrothauma magna*.
*Cirrothauma murrayi*, *Cirroteuthis muelleri*, *Grimpoteuthis*, *Stauroteuthis*, *Cirroctopus* and *Opisthoteuthis*
fill the gaps. What none of them settles was chosen. Living ones are much smaller: the longest one measured was 1.7 m
long (Collins et al. 2001), though one in a photograph was estimated at more than 4 m (Tree of Life, tolweb.org).

**Its length of 8.0 m is a choice.** It is measured from the tip of the mantle, the sack that holds the organs, to the
tip of the longest arm, with the arms laid straight. Published body lengths, worked out from the same jaw, run from
6.6 to 18.6 m (Ikegami et al. 2026).

Its weight depends on the web, the skin between the arms:

- **About 3.6 tonnes:** this sculpture with its web folded, from its volume and the density of seawater.
- **About 4.2 tonnes (3.7 to 4.7):** the same animal with its whole web, about 70 square meters as worked out from how
  far it reaches along the arms. The folds sculpted here hold only 21, so the sculpture is too light.
- **3.2 tonnes:** the training model in [mesozoic-labs](https://github.com/mesozoic-labs/mesozoic-labs), a simpler
  body that swims in a simulation. Its web has no mass.

What is known stands under [Evidence](#evidence), what had to be assumed and the reason for it under
[Assumptions, and why](#assumptions-and-why), and every work that was used under [References](#references).

## Build it

Set up as the [front page](../../README.md#build-the-large-files) says. Then, from the root of the repository:

```bash
SCULPT=nanaimoteuthis_haggarti/sculpt OUT=build/nanaimoteuthis_haggarti
venv/bin/python $SCULPT/make.py form $OUT     # sculpt the shape and measure it: form.npz
venv/bin/python $SCULPT/make.py rig $OUT      # joints, swimming, a sweep through all joints: rig.npz, swim.npz
venv/bin/python $SCULPT/make.py skin $OUT     # lay the skin out flat and paint it: skin.npz, textures/
venv/bin/python $SCULPT/make.py blend $OUT    # fix the skin to the joints, everything in one file: animal.blend
```

This takes about 9 minutes on four cores and up to 2.5 GB of memory. The animal has 511,000 triangles. Each build
overwrites `animal.blend`, so keep a file that you painted by hand under another name. After the
[export](../../README.md#export) of the skin,
`venv/bin/python $SCULPT/make.py model $OUT nanaimoteuthis_haggarti/demo_skin` rewrites `adult.xml` and `swim.npz`.

Sizes, colors and the movement stand in `adult.json`, each with its basis and source, and so does the pose, which is
chosen as a whole. Change them there and run all steps again. For colors and wrinkles, `skin` and `blend` are enough.
Some entries, such as the total length, are only compared with the result: the length itself follows from
`size.tip_to_mouth` and `arms.lengths`. To judge a step or try something out:

```bash
venv/bin/python $SCULPT/clay.py $OUT/form.npz sheet.png whole                       # all sides in gray, or: details
venv/bin/python $SCULPT/clay.py $OUT/form.npz look.png eye crown --size 1200x800    # single views, names in clay.py
venv/bin/python $SCULPT/check.py $OUT                                               # sizes beside those in adult.json
venv/bin/python $SCULPT/painted.py $OUT                                             # the same for the paint
venv/bin/python $SCULPT/make.py skin $OUT --size 0.5 --only inside                  # a quick try of one image
```

| File | What it holds |
| --- | --- |
| `adult.json`, `adult.py` | The numbers and traced lines with their sources, and the code that reads them |
| `skeleton.py`, `rigging.py`, `swim.py` | The middle lines of body and arms. The joints, how far they turn, what each part weighs and how the skin follows. The swimming movement |
| `body.py`, `mouth.py`, `eyes.py`, `fins.py`, `beak.py` | Mantle, head, eyelids and funnel, the tube that lets water out. Lips. Eyeballs. Fins. The two jaws |
| `arms.py`, `web.py`, `umbrella.py`, `suckers.py` | The cross-section of an arm, the folds of the web, and the mesh of both. The 584 suckers and the 944 cirri, soft fingers beside them |
| `animal.py`, `even.py` | Join body, fins, arms and web to one closed skin of even triangles |
| `charts.py`, `flow.py`, `skin.py`, `details.py`, `stage.py` | Lay the skin out flat, say which way its wrinkles run, and paint it. Small images for suckers, cirri, eyes and jaws. Materials, water, lamps and cameras |
| `make.py`, `clay.py`, `check.py`, `painted.py` | The commands above |
| [`tools/sculptkit/`](../../tools/sculptkit/README.md) | The tools that all animals here except the T. rex share, with some [for soft animals of the sea](../../tools/sculptkit/README.md#soft-animals-of-the-sea) |

## Open the web in Blender

Eight yellow rings float outside the web of the finished `.blend`, one for each arm. In Pose Mode, select one and press
R, then X twice, to turn it around its own axis, down to -20 degrees. It leads the root of its arm outward, and the web
takes the other arms along.

`camera_front` renders. `camera_crown` looks into the open web from behind. Each has its own lamps, which come on when
you make it the active camera. In the viewport you see that after the next change of frame.

## Evidence

**Measured** means that a source was opened and gives the number, or that it was read off a published picture with its
own scale. **Estimated** means scaled, computed or taken from relatives. **Chosen** means that no fossil decides it.
What was chosen, and why, is listed [further down](#assumptions-and-why). Only what is left of the lower jaw is
measured. What was measured on a living octopus is an estimate for this animal. Most ranges in `adult.json` were worked
out for this model and are not published.

| Feature | This animal | Basis |
| --- | --- | --- |
| Lower jaw, as found | About 87 mm wide. From the point it is 78 mm to the end of the hood, its outer plate, and 90 mm to the rear end of its crest, the ridge along its middle | Measured, KMNH IvP 902,001: Tanabe et al. 2015. Outlines traced from Ikegami et al. 2026 |
| Lower jaw, wear | Blunt: about 11 mm of the point are gone. Seen as it swims, mantle first, the right biting edge is ground lower than the left | The lost point is estimated: Ikegami et al. 2026 work it out from the fine lines on the surface of this jaw. The edges are measured on their picture |
| Lower jaw, restored | The tips of the wings, which rise beside the mouth, the side walls at the rear, and the rear edge of the hood. With them the jaw is about 15 cm long from the point to its far corner | Estimated. Wing tips and rear walls are lost in this fossil and follow the drawing of Ikegami et al. 2026, who used other jaws too. The edge of the hood follows a ridge in their photograph |
| Upper jaw | 16 cm long, bites inside the lower one | Estimated, none is known. Shape of *Grimpoteuthis imperator*: Ziegler and Sagorny 2021 |
| Weight | About 3.6 tonnes as sculpted, about 4.2 with all of its web | Estimated from the volume, 3.5 and 4.1 cubic meters. No published weight of a large finned octopus was found. The only long-bodied ones found with both length and weight, seven *Stauroteuthis gilchristi* up to 0.6 m long, would make 1.5 to 3.2 tonnes at 8.0 m, but their mantles are much smaller (Tree of Life, tolweb.org) |
| Mantle and head | Mantle 1.9 m long from its tip to the eyes, 1.05 m wide and 0.94 m high. Head as wide and 0.88 m high | Estimated. Total length divided by 4.2: Ikegami et al. 2026. Height from living *Cirrothauma magna* (NOAA EX2104). Width from living *Cirroteuthis muelleri* (NOAA Hidden Ocean) and museum *Cirrothauma magna* (Guerra et al. 1998) |
| No neck | Mantle and head run into each other | Estimated. None of the living long-bodied ones that were traced has one. Descriptions report none (*Grimpoteuthis imperator*: Ziegler and Sagorny 2021) or only a weak narrowing (O'Shea 1999). The painting in Ikegami et al. 2026 shows one |
| Arms | 5.5 to 5.8 m long, 24 cm wide a fifth of the way out, 13 cm at four fifths, about 1.2 times as high as wide. Four pairs, none on the midline above or below | Estimated. The longest arm is what remains of the 8.0 m beyond the mouth. The shares of the four pairs and the taper follow *Cirrothauma magna* (Guerra et al. 1998), made a tenth narrower so that eight arms fit around the mouth. Height from sections of *Stauroteuthis syrtensis* and *Cirroctopus glacialis* (Vecchione and Young 1997). Living species have web on the midlines: O'Shea 1999 |
| Web, reach | 5.2 m from the mouth between the upper arms, 4.1 m between the lower ones. The last 35 to 40 cm of six arms are free, and about 75 cm of the lowest two | Estimated. *Cirrothauma magna*, drawn in Guerra et al. 1998 and photographed alive (NOAA EX2104) |
| Suckers | One row of 73 on each arm, up to 7 cm across. Short cylinders near the mouth, then dishes on stalks, then barrels | Estimated. *Cirrothauma magna*: Guerra et al. 1998 |
| Cirri | 59 pairs on each arm, up to about 0.65 m long | Estimated. A third of the mantle length, as in a fresh *Cirrothauma magna*: Ziegler and Sagorny 2023 |
| Fins | 1.14 m long, 0.73 m wide, 3.3 m from tip to tip, leaning 12 degrees toward the arms. 18 cm thick in the inner third, 11 cm at seven tenths, thin at the rim | Estimated. Length from living *Cirroteuthis muelleri* (NOAA Hidden Ocean) and a fresh *Cirrothauma magna* (Ziegler and Sagorny 2023). Outline from *Cirrothauma murrayi*: Aldred et al. 1983. Thickness from sections of the same two species as for the arms: Vecchione and Young 1997 |
| Eyes | Ball 24 cm across, opening 13 by 17 cm | Estimated. 52 mm in a fresh *Cirrothauma magna* (Ziegler and Sagorny 2023). Enlarged with the body it would be 52 cm, about twice the largest eye of a living animal. The two growth rules for squid eyes in Schmitz et al. 2013 make 19 or 29 cm of it, and this model takes the middle. Shape of the opening from living *Opisthoteuthis* (NOAA still 2021) |
| Funnel | 38 cm long. Leaves the mantle through a slit 33 cm wide | Estimated. A fresh *Cirrothauma magna*: Ziegler and Sagorny 2023 |
| Fin stroke | Both fins beat together: up for 33 percent of a stroke, hold for 16, down for 31, hold for 20. The root of a fin swings from 44 degrees below the side of the body to 47 above it, and its soft tip and rear edge follow a little later | Estimated. In a filmed *Grimpoteuthis*, one with some damage on an arm and a fin, both fins beat together: up 33 percent of the time, hold 16, down 31, hold 20 (NOAA EX1703). Small living finned octopuses take about 3 to 9 seconds a stroke when they swim or hang in the water, up to 15 while they feed just above the seafloor, and 2 to 4 when they take off: Vecchione and Young 1997, Golikov et al. 2023, NOAA Hidden Ocean and EX1703 |
| Tilt and nod | The mantle points 15 degrees up and nods by 4.5 degrees in each stroke | Estimated. In the film NOAA EX1703 the body points about 15 degrees up and nods by 4.6 degrees in a stroke, while the arms hold nearly still |

### Where the sources disagree

| Question | What the sources say | This model |
| --- | --- | --- |
| How long was it? | The 6.6 and 18.6 m are not a small and a large animal, but one jaw read against 12 living species. By the graph of Ikegami et al. 2026 *Cirrothauma magna* gives about 9 m, and the middle of all twelve is about 11 m | Keeps the 8.0 m of the training model |
| What was it? | Tanabe et al. 2015 described the same jaw, with a short but sharp point, as a species of its own, *N. hikidai*. They took it for a relative of the vampire squid and got a mantle of 0.7 m. Ikegami et al. 2026 join it with *N. haggarti*, put it among the finned octopuses and call the point blunt | Follows the newer study, with a mantle of 1.9 m |
| Which living relative should it follow? | Its broad wings put the jaw into the long-bodied group of finned octopuses (Ikegami et al. 2026). Four living families belong to it, and they differ in build. Two were compared for this model. *Cirrothauma magna*, called *Inopinoteuthis magna* in that study, has a web almost to the arm tips, long cirri and small suckers. *Cirroctopus* has a web about half as deep, short cirri and larger suckers | Follows the first, because it needs less enlargement: 8.0 m is 4.7 times the length of the longest one measured, but 16 times that of the longest *Cirroctopus* with a published length, 0.49 m. The second is as defensible: Ikegami et al. 2026 read the heavy wear as the mark of crushed shells and bones, and in this project's view that suits the muscular *Cirroctopus* better |
| Fresh or preserved animals? | Years in a jar shortened the mantles of 14 animals by about 42 percent, between 15 and 63, but the fins by only about 9 (middle values, worked out from Table 1 of Ziegler and Sagorny 2023). The fins varied widely, and six of them measured longer than before. Ikegami et al. 2026 do not say in the paper which kind stands behind their body lengths. If they used preserved ones, this animal was longer than they give | Living and fresh animals count for more, because museum ones seem to have long fins |

### What could not be opened or checked

The supplement of Ikegami et al. 2026 could not be opened. It holds the measurements of living species behind the body
length, and the case for calling the genus a finned octopus. No scan of this jaw was found: the public ones are of
other jaws. Its form was worked out from photographs of three sides. Guerra et al. 1998 and Aldred et al. 1983 were
read only as far as the Tree of Life pages copy them, and Collins et al. 2001 and Johnsen 2002 only as abstracts. Check
what rests on them before you quote it.

NOAA says that scientists believe the animal of EX2104 to be *Cirrothauma magna*. It calls the one in the Hidden Ocean
video only a dumbo octopus, taken here for *Cirroteuthis muelleri*, the only finned octopus described from the Arctic
Ocean (Golikov et al. 2023). NOAA's pictures have no scale, so only proportions come from them.

## Assumptions, and why

No fossil decides these points. The ones that change the size or the look most come first, and most ranges in the last
column were worked out for this model and are not published. Nearly all estimates in the table above are assumptions
too: that this animal was built like the living ones it was scaled from.

| Assumed | Why | What would also fit |
| --- | --- | --- |
| **Length:** 8.0 m with the arms laid straight, 7.4 m as sculpted | The size of the training model, inside the range of Ikegami et al. 2026 | 6.6 to 18.6 m, from the same jaw. See [above](#where-the-sources-disagree) |
| **Build:** that of *Cirrothauma magna*, and with it nearly every length outside the mouth | It needs less enlargement than the other relative that was compared. See [above](#where-the-sources-disagree) | *Cirroctopus*, which is as defensible: a web up to 3.2 m deep, cirri up to 12 cm long, suckers up to 10 cm across |
| **Pose:** gliding, mantle first. Arms and web trail behind as a folded tube that opens at its end | After living *Cirrothauma magna* (NOAA EX2104), *Cirrothauma murrayi* (NOAA EX1502) and *Cirroteuthis muelleri* (NOAA Hidden Ocean) | The web open like an umbrella, or all arms wound into rings. The same *Cirrothauma murrayi* did both |
| **Color:** mauve-red, dark above, paler below, darkest inside the web. Pale suckers, brown cirri | None is preserved. After *Cirroctopus hochbergi* (O'Shea 1999) and preserved *Grimpoteuthis tuftsi* (Voss and Pearcy 1990). If it hunted deep down, red would have hidden it best (Johnsen 2002). Suckers and cirri after *Cirrothauma magna* (Guerra et al. 1998), the red rims of the suckers after a *Cirrothauma* from New Zealand (O'Shea 1999). For the look, the cirri were made darker, and the fins mauve below: living ones are more orange there, which turns olive brown in blue light | Dusty pink to brown-red, as in living relatives. *Cirrothauma magna* itself ranges from pale white to purple (Guerra et al. 1998). The inside of the web pale mauve-gray, as in a living *Grimpoteuthis* (NOAA EX1703) |
| **Web:** about 30 mm thick a third of the way out, 18 mm halfway, 7 mm near the edge. Between 1 and 2 m from the mouth it is shut and stands in 23 to 24 ridges, with valleys 5 to 8.5 cm deep. Near the rim fewer, broader folds are left | So thin that it can fold between the closed arms. Number and depth of the ridges are chosen too | 12 to 25 mm halfway, 4 to 10 mm at the edge. 20 to 22 ridges, by their spacing in the photograph of a living *Cirrothauma magna* (NOAA EX2104) |
| **Place of the mouth:** 2.19 m behind the mantle tip, which also sets the length of the arms | 1.15 times the length of the mantle, chosen between 0.98 in a fresh *Cirrothauma magna* (Ziegler and Sagorny 2023) and 1.29 to 1.51 in preserved ones (Guerra et al. 1998) | 1.9 to 2.5 m |
| **Marks on the skin:** a pale patch under each eye and at the root of each fin, a deep red seam along the edge of the fin toward the mantle tip, faint freckles, soft clouds | Patches as in *Cirroctopus* (O'Shea 1999), two to three times as long as in living relatives, but only their middle stands out. The seam after Ziegler and Sagorny 2021 and O'Shea 1999. A fresh *Grimpoteuthis imperator* had red spots on its mantle and funnel (Ziegler and Sagorny 2023). The clouds follow no named animal | Patches 15 to 25 cm long, in proportion with living relatives |
| **Skin:** smooth, with fine wrinkles around the eyes, on the web and on the fins | *Cirrothauma magna* and *Cirroteuthis muelleri* look smooth as they swim (NOAA EX2104 and Hidden Ocean). Rings around the eye as in *Opisthoteuthis* (NOAA still 2021). The height of wrinkles is not preserved. The finest creases were added for the look: without them the skin looks like rubber at life size | Folds 3 to 8 mm high on mantle and head, for an animal at rest |
| **Light in the flesh:** none passes through mantle and arms, some through the rims of web and fins and through the cirri | In *Cirrothauma magna* the arms and mantle are partly see-through (Guerra et al. 1998, NOAA EX2104), but at this size they are too thick for that | Not worked out |
| **No second web** | In the family of *Cirrothauma* a second, narrow web joins each arm to the main one (Tree of Life, tolweb.org). It folds away when the arms are together, so it is left out | One 15 to 40 cm high at mid arm, or none at all, as in *Grimpoteuthis* and *Cirroctopus* (Vecchione and Young 1997) |
| **End of the mantle:** soft and round, up to 17 percent wider than traced from gliding animals | In living ones it is a soft sac behind the shell (Voss and Pearcy 1990), in *Stauroteuthis* broad and round at rest and more pointed in the glide (Vecchione and Young 1997) | A more pointed end |
| **Mouth:** lips that form a ring 22 cm across, and jaws that are slightly open | Wide enough for the jaws. How far it is open is chosen too | A ring of 17 to 32 cm |
| **The water:** open sea by day, about 100 m below the surface, with a few drifting flakes, and with lamps beside the camera | Whether it lived near the bottom or in open water is not known. The jaws lay in quiet deposits on the outer continental shelf (Ikegami et al. 2026) | 100 to 400 m |
| **Density:** that of seawater, 1,025 kg per cubic meter | Living *Stauroteuthis syrtensis* are 92 to 96 percent water (Jacoby et al. 2009) | Not worked out |
| **Stroke of the fins:** 12 seconds | The strokes of small living ones, listed in the table above, slowed down for the size and quickened for warmer water, about 18 degrees Celsius instead of about 4. In its time the sea floor off Japan had about 18.8 (Moriya et al. 2002) | 7 to 25 seconds |
| **Speed:** 0.15 m/s, a slow search | Drawn by eye. No measured speed of one that swims with its fins was found. By a rough calculation push and drag balance between 0.09 and 0.16 m/s | 0 to 0.2 m/s, with the web shut up to 0.8. Two speeds are published, 0.13 and 0.63 m/s, but their authors took these animals to be jetting (Roper and Brundage 1972) |
| **Arms, web and cirri in motion:** the arms trail behind and sway, by about 4 cm near the head and up to 19 cm near their tips. Two of them slowly unroll, and their tips move by about half a meter. The rim of the web billows, and waves run through the cirri | Nobody has seen this animal move, so all this is drawn by eye. One arm of a filmed *Grimpoteuthis* slowly unrolled its tip (NOAA EX1703), and the cirri of living ones bend in waves toward the mouth (Tree of Life, tolweb.org) | Arms that hold nearly still, as in that film |
| **Open web:** the arms spread up to 58 degrees from the axis of the body | Drawn by eye, between the closed web and the flat umbrella of living ones (NOAA EX1502 and Hidden Ocean). Its edge hangs in as in photographs (Roper and Brundage 1972) | 0 to 85 degrees |
| **How far the joints turn:** the numbers stand in `rigging.py` | Outward the arms open the web like an umbrella. Inward and to the sides they stop where long cirri begin to come out through it. The fins allow the 160 degrees that a living one used as it hung in the water (NOAA Hidden Ocean) | A mantle that bends farther: living ones at rest lay it flat on the sea floor. The skin here lacks the folds for that |
| **Small things:** every difference between left and right except in the lower jaw, the places of small chips on the jaw, slow swings of the body, how much one stroke differs from the next, a breath every 8 seconds, how the fins tilt on the way up, and their rear edge, which follows 0.14 of a stroke later | Nothing that floats holds quite still, and no two filmed strokes were alike (NOAA EX1703). The tilt on the way up mirrors the filmed one on the way down. In living ones nobody has measured the breath or the delay of the edge | 8 to 12 seconds, 0.08 to 0.25 of a stroke |

With the web wide open, two cirri of one arm come through it by about half a centimeter. Jaws, eyes and suckers have no
joints of their own.

## Data from others

The folder holds no scan and no picture by others, only lines in `adult.json` traced from such pictures.

| In `adult.json` | Traced from, and what was changed | Rights to the picture |
| --- | --- | --- |
| `jaws.lower_*` | Ikegami et al. 2026, Figs. 1B and 3. Turned to the position in life, size unchanged | © the authors, some rights reserved, licensee AAAS |
| `jaws.upper_*` | Ziegler and Sagorny 2021, Fig. 2. Enlarged and cut to fit the lower jaw | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |
| `arms.width`, `web.depth`, `suckers.row`, `cirri.line`, `shell` | Drawings of Guerra et al. 1998 on tolweb.org. Enlarged, all but the curve of a cirrus. The arms made a tenth narrower | © Bulletin of Marine Science |
| `fin.outline` | Drawing of Aldred et al. 1983 on tolweb.org. Enlarged and stretched | © the authors |
| `fin.thickness`, `arms.height_over_width` | Vecchione and Young 1997, Fig. 4. Mean of two species, the thickness enlarged | © the publisher or authors |
| `body.stations` | NOAA EX2104 and NOAA Hidden Ocean. Straightened and enlarged | Public domain, credit as below |

## References

A note says so if a work was used only in `adult.json`, or could not be read in full.

| Cited as | Work |
| --- | --- |
| Aldred et al. 1983 | Aldred RG, Nixon M, Young JZ. 1983. *Cirrothauma murrayi* Chun, a finned octopod. Philosophical Transactions of the Royal Society of London B 301:1-54. [10.1098/rstb.1983.0021](https://doi.org/10.1098/rstb.1983.0021). Not opened, known from what the Tree of Life pages copy |
| Carranza et al. 2026 | Carranza A, Sellanes J, Scarabino F, Trinchin R, Tapia-Guerra JM. 2026. First record of a cirrate octopus (Cephalopoda: Cirroteuthidae) in the Argentine Basin (Uruguay). Marine and Fishery Sciences 39:119-124. [10.47193/mafis.3912026010105](https://doi.org/10.47193/mafis.3912026010105). In `adult.json`, for how high on the body the fins stand |
| Collins et al. 2001 | Collins MA, O'Dea M, Henriques C. 2001. A large *Cirroteuthis magna* (Cephalopoda: Cirroctopoda) caught on the Cape Verde Terrace (North Atlantic). Journal of the Marine Biological Association of the United Kingdom 81:357-358. [10.1017/S0025315401003915](https://doi.org/10.1017/S0025315401003915). Abstract only |
| Golikov et al. 2023 | Golikov AV, Stauffer JB, Schindler SV, Taylor J, Boehringer L, Purser A, Sabirov RM, Hoving H-JT. 2023. Miles down for lunch: deep-sea in situ observations of Arctic finned octopods *Cirroteuthis muelleri* suggest pelagic-benthic feeding migration. Proceedings of the Royal Society B 290:20230640. [10.1098/rspb.2023.0640](https://doi.org/10.1098/rspb.2023.0640). Its table S2, with measurements of living animals, could not be opened |
| Guerra et al. 1998 | Guerra A, Villanueva R, Nesis KN, Bedoya J. 1998. Redescription of the deep-sea cirrate octopod *Cirroteuthis magna* Hoyle, 1885, and considerations on the genus *Cirroteuthis* (Mollusca: Cephalopoda). Bulletin of Marine Science 63:51-81. Not opened, known from what the Tree of Life pages copy |
| Ikegami et al. 2026 | Ikegami S, Mutterlose J, Sugiura K, Takeda Y, Derin MO, Kubota A, Tainaka K, Harada T, Nishida H, Iba Y. 2026. Earliest octopuses were giant top predators in Cretaceous oceans. Science 392:406-410. [10.1126/science.aea6285](https://doi.org/10.1126/science.aea6285). Its supplement could not be opened |
| Jacoby et al. 2009 | Jacoby CA, Youngbluth MJ, Frost JR, Flood PR, Uiblein F, Båmstedt U, Pagès F, Shale D. 2009. Vertical distribution, behavior, chemical composition and metabolism of *Stauroteuthis syrtensis* (Octopoda: Cirrata) in the northwest Atlantic. Aquatic Biology 5:13-22. [10.3354/ab00117](https://doi.org/10.3354/ab00117) |
| Johnsen 2002 | Johnsen S. 2002. Cryptic and conspicuous coloration in the pelagic environment. Proceedings of the Royal Society of London B 269:243-256. [10.1098/rspb.2001.1855](https://doi.org/10.1098/rspb.2001.1855). Abstract only |
| Moriya et al. 2002 | Moriya K, Nishi H, Kawahata H, Tanabe K, Takayanagi Y. 2002. Vertical thermostructure of Late Cretaceous (Campanian) northwestern Pacific: implications for ammonoid paleoecology. Geological Society of America Abstracts with Programs 34(6):168. [Abstract](https://gsa.confex.com/gsa/2002AM/webprogram/Paper41034.html) |
| NOAA EX1502 | NOAA Okeanos Explorer, Oceano Profundo 2015: Exploring Puerto Rico's Seamounts, Trenches, and Troughs (EX1502): video of *Cirrothauma murrayi*, 13 April. [Video](https://archive.oceanexplorer.noaa.gov/okeanos/explorations/ex1502/dailyupdates/media/video/ex1502-0413-dumbo/ex1502-0413-dumbo.html) |
| NOAA EX1703 | NOAA Office of Ocean Exploration and Research, Discovering the Deep: Exploring Remote Pacific Marine Protected Areas (EX1703), dive 14, 22 March 2017: video of a *Grimpoteuthis* sp. near Winslow Reef. [Video](https://archive.oceanexplorer.noaa.gov/okeanos/explorations/ex1703/dailyupdates/media/video/dive14_octopus/octopus.html) |
| NOAA EX2104 | NOAA Ocean Exploration 2021, North Atlantic Stepping Stones (EX2104), dive 7: photograph of an octopod at 2,484 m. [Photograph](https://oceanexplorer.noaa.gov/multimedia/okeanos-explorations-ex2104-dives-dive07-media-octopod/) |
| NOAA Hidden Ocean | NOAA Ocean Exploration, The Hidden Ocean 2016: Chukchi Borderlands, Oceaneering-DSSI: video of a dumbo octopus at 900 m, July 2016, taken here for *Cirroteuthis muelleri*. [Video](https://archive.oceanexplorer.noaa.gov/video_playlist/arctic-dumbo.html) |
| NOAA still 2021 | NOAA Ocean Exploration, Windows to the Deep 2021, dive 9: photograph of a living *Opisthoteuthis* sp. at 959 m. [Photograph](https://oceanexplorer.noaa.gov/multimedia/daily-image-media-20211203/) |
| O'Shea 1999 | O'Shea S. 1999. The marine fauna of New Zealand: Octopoda (Mollusca: Cephalopoda). NIWA Biodiversity Memoir 112:1-280. [PDF](https://webstatic.niwa.co.nz/library/Memoir%20112_The%20Marine%20Fauna%20of%20New%20Zealand_Octopoda%20-%201999.pdf) |
| Roper and Brundage 1972 | Roper CFE, Brundage WL. 1972. Cirrate octopods with associated deep-sea organisms: new biological data based on deep benthic photographs (Cephalopoda). Smithsonian Contributions to Zoology 121:1-46. [10.5479/si.00810282.121](https://doi.org/10.5479/si.00810282.121) |
| Schmitz et al. 2013 | Schmitz L, Motani R, Oufiero CE, Martin CH, McGee MD, Gamarra AR, Lee JJ, Wainwright PC. 2013. Allometry indicates giant eyes of giant squid are not exceptional. BMC Evolutionary Biology 13:45. [10.1186/1471-2148-13-45](https://doi.org/10.1186/1471-2148-13-45) |
| Tanabe et al. 2015 | Tanabe K, Misaki A, Ubukata T. 2015. Late Cretaceous record of large soft-bodied coleoids based on lower jaw remains from Hokkaido, Japan. Acta Palaeontologica Polonica 60:27-38. [10.4202/app.00052.2013](https://doi.org/10.4202/app.00052.2013) |
| Tree of Life, tolweb.org | Young RE, Vecchione M and others. Tree of Life Web Project, pages of the Cirrata. [Pages](http://tolweb.org/Cirrata), [copy of May 2025](https://web.archive.org/web/20250507164541/http://tolweb.org/Cirrata/) |
| Vecchione and Young 1997 | Vecchione M, Young RE. 1997. Aspects of the functional morphology of cirrate octopods: locomotion and feeding. Vie et Milieu 47:101-110. [Free copy](https://hal.sorbonne-universite.fr/hal-03103514) |
| Voss and Pearcy 1990 | Voss GL, Pearcy WG. 1990. Deep-water octopods (Mollusca: Cephalopoda) of the northeastern Pacific. Proceedings of the California Academy of Sciences 47:47-94. [Scanned paper](https://archive.org/details/biostor-15) |
| Ziegler and Sagorny 2021 | Ziegler A, Sagorny C. 2021. Holistic description of new deep sea megafauna (Cephalopoda: Cirrata) using a minimally invasive approach. BMC Biology 19:81. [10.1186/s12915-021-01000-9](https://doi.org/10.1186/s12915-021-01000-9) |
| Ziegler and Sagorny 2023 | Ziegler A, Sagorny C. 2023. Effects of fixation and long-term preservation on finned octopods (Cephalopoda: Cirrata). Marine Biology 170:152. [10.1007/s00227-023-04276-3](https://doi.org/10.1007/s00227-023-04276-3) |
