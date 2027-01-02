# Allosaurus fragilis, form_A: technique and movement to come

Reviewed: the frozen copy `S/review/allosaurus/form_A` (S = /tmp/claude-0/s/175075497205/scratchpad). Everything of mine lies below
`R = S/review/allosaurus/form_A_review/technique`: pictures in `pics/`, scripts in `work/`, tries in `tries/`. The frozen copy and the
repository are untouched. Places are mm of the animal (x ahead, 0 under the hips; y left; z up) or, where it says "head", mm of the frame of
the head. "Tried" means: built with changed scripts in `work/`, then measured and looked at.

The sculptor went on while I read. What he has already corrected in the repository (typed numbers in check.py, place of the crest foot, toe claw
constants, names used twice, ranges built at both ends) is not listed again.

## Verdict
The mesh is technically ready for the paint: every part closed or joined as it should be, skin and lining pass through nothing at any opening of
the jaw (only six lower front teeth reach 1 to 6 mm into the palate while the mouth is quite shut, unseen), the soles are flat, two builds give the
same animal. I found no shape that has to change so that the animal can move: with
soft, long weights neck, back, tail and arms reach their limits and the legs their whole walk, and the pleats and the hard edge of the walk sheet come
from the trial weights. Only the extremes of the hip remain to be proven by the real weights. What has to change before the paint is small and local: the last quarter meter of the tail (blunt, 14 to 20 mm more flesh
under the last bones than needed), the rear of the mouth (the last upper tooth on the left is drowned in the gum and a ragged crease runs along
the palate), and the ankle (216 instead of 202 mm wide, which makes the two knobs). One number of the movement is wrong against the evidence:
the limits of the wrist were not counted from the standing pose. And the painter should lay the charts of head and mouth on the animal with its
jaw at 30 degrees, or the paint at the corner of the mouth becomes two to five times coarser than on the rest of the face when the mouth opens wide.

## Findings
| id | grade | place | tried |
|---|---|---|---|
| T1 | must fix | limits of the wrist, adult.json movement.limits.hand.wrist | yes |
| T2 | should fix | end of the tail, x -4924 to -4400, stations.rows | yes |
| T3 | should fix | last upper teeth, head (288 to 326, 78 to 84, 75 to 89), mouth.gums.upper | yes |
| T4 | should fix | crease and hanging ridge in the rear of the palate, head (180 to 340, 50 to 70, 45 to 110) | yes |
| T5 | should fix | ankle (-30, 190, 431), limbs.shank, limbs.metatarsus, bends.rows | yes |
| T6 | should fix, before the paint | corner of the mouth, head (130 to 280, 98 to 143, 0 to 80), charts | yes |
| T7 | polish | border and edge of the crests, head (150 to 306, 85 to 100, 292 to 341) | yes |
| T8 | polish | first flank fold, (390 to 434, 1126 to 1600) | yes |
| T9 | polish | tips of the teeth, teeth.MESH | yes |
| T10 | polish | three small things in the scripts | no |

### T1 Limits of the wrist (must fix: wrong against the evidence, and the rig is being made now)
- `movement.limits.hand.wrist` is [-20, 40] from the standing pose. The evidence (`joint_limits`, wrist) gives -40 to 20 counted from "in line
  with the forearm", and the hand stands at -15. Turned into the signs of the rig that is [-35, 25].
- All other rows of `starting_values.limits` are counted from the standing pose (elbow 72 to 146 at 94 became [-22, 52]); this row alone was only
  turned round. The limit itself is chosen in the evidence (no one has published one), so the fault is one of counting. It is in the evidence file and was copied by `W/rig_forms.py` (`"hand": {"wrist": START["wrist"]}`).
- Measured on the rig (`work/wrist.py`): the hand stands 13.2 degrees down. With the limits as they are it can go 53 degrees down (40 allowed)
  and only 7 degrees up (20 allowed).
- Remedy: `"hand": {"wrist": [-35, 25]}` in `W/rig_forms.py`, and the same in `starting_values.limits.wrist` of evidence.json. 40 down and 20 up
  both bend without a crossing (`work/bend_b.txt`).
- To know: the joint turns about the y axis (kit `joints.AXES`). The palm faces inward, so this swings the hand along its own palm, while the
  fingers bend about their own axes. That agrees with "bent 10 to 20 degrees downward" in the evidence, not with "to the palm".

### T2 End of the tail (question 1)
Pictures `pics/tail_end.png` (side by side), `pics/tail_profile.png` (bones and both outlines).
- The mesh follows the table within 1 to 3 mm, so the bluntness stands in the table: 54 x 33 mm at 40 mm before the tip, 68 x 42 at 100, 98 x 61
  at 400, 154 x 88 at 1,000 (height x width).
- Bones (Madsen 1976, plates 29 to 37, in evidence `tail_height_madsen`, `chevron_drop_madsen`): height of the whole vertebra 52 mm in caudal 43,
  42 in 46, 36 in 51. Caudals 43 to 48 of USNM 4734 are only 69 to 38 mm long where Madsen's are 87 to 69, which makes them about 41, 28 and 20 mm
  high (43, 46, 48). With their chevrons: 77 mm (43), 45 to 62 (46), 21 to 29 (48). The skin stands 91, 73 and 58 mm high there.
- Above the spines lie only 5 to 9 mm of skin, so the upper line has to stay. Below, 14 to 20 mm are to spare behind caudal 43. In crocodiles and
  monitors the last tenth of the tail is little more than bone, tendon and scales (general knowledge, I have measured no specimen), so a few
  millimeters under the last bones are enough.
- Remedy, tried: `stations.rows`, first five rows (x, top, bottom, half width, height of the widest place):
  `[-4929, 1677, 1669, 4, 1673], [-4908, 1690, 1661, 9.5, 1675], [-4880, 1698, 1650, 14.5, 1672], [-4800, 1701, 1642, 18, 1670], [-4600, 1704, 1621, 25, 1660]`
  instead of `[-4929, 1677, 1669, 4, 1673], [-4880, 1699, 1640, 18, 1667], [-4800, 1702, 1630, 22, 1663], [-4600, 1704, 1613, 29, 1656]`.
- Result: 20 mm before the tip 38 x 24 becomes 30 x 19, at 40 mm 54 x 33 becomes 43 x 26, at 100 mm 68 x 42 becomes 56 x 34, at 200 mm 80 x 50
  becomes 68 x 41, at 400 mm 98 x 61 becomes 92 x 55, unchanged from x -4324 on. The rows lie 9 to 19 percent below the old ones, inside the 20 percent;
  only between the first two, 20 mm before the tip, the width ends 21 percent lower.
  check.py compares areas with 5 percent: let it pass 20 percent behind x -4500.

### T3 The last upper teeth are drowned in the gum
- The evidence lets the gum hide 8 mm of a tooth, but 5 mm of the small ones at the rear (column `beyond_gum`). `mouth.gums.upper` is 8 for all.
- Out of the gum, mesh against evidence: left maxillary tooth 15 7.4 mm against 11, tooth 16 5.4 against 11, tooth 17 none at all (1.6 mm under
  the gum) against 3.4; right 2.6 against 7 and 0.3 against 7. One counts 16 teeth in the left maxilla where there are 17.
- Remedy, tried: `mouth.gums.upper` as rows over x `[[640, 8], [340, 8], [326, 5], [288, 5]]`, and in `mouth.heights()`
  `gum = bone - _through(c["gums"]["upper"])(p[:, 0]) - c["gums"]["scallop"] / 2 * upper.scallops(number)`.
- Result: teeth 14 to 17 on the left stand 22, 12, 11 and 1 mm out of the gum (were 18, 7, 7, -1); on the right 16 and 17 should stand out by 8 mm each
  by the same formula (not measured). The last one only just breaks through, because
  the root of the lip lies beside it; 3 instead of 5 mm at x 288 changes nothing more. `pics/palate_final3.png`, lower row: the small tip
  that appears between the long teeth; `pics/crease_trial2.png`, upper row.

### T4 Crease and hanging ridge in the rear of the palate
Pictures `pics/palate_final3.png` and `pics/gullet_final3.png` (finished meshes, now and tried, jaw at 55), `pics/lining_b.png`, `pics/lining_sections.png`,
`pics/crease_trial2.png` (the hollow alone).
- In the closed mouth the roof hangs down to z 47 at head (260, 60) where `heights()` asks for 103, to 61 at (288, 55) where it asks for 113, and
  to 72 at (307, 55) instead of 112. Right beside it, 10 mm farther out, it rises again by 30 to 41 mm. The lining is folded there: behind the
  last teeth 177 edges are bent by more than 60 degrees, the sharpest by 157 at head (307, 64, 100), and with the mouth open one sees a dark,
  ragged slit.
- Cause: the kit (`jaws.Mouth`) lets the hollow be no higher than 0.7 times the distance to its rim, measured from the middle between roof and
  floor, and the groove beside the tongue (-48 to -68) pulls that middle down. The evidence gives these numbers as the underside of the
  tongue, which is tied to the floor, not as the depth of a groove beside it; and the built floor never gets there (-10 at head (288, 55)).
- Remedy, tried, three steps (`work/patch_final3.py`, `work/patch_mouth3.py`):
  1. `mouth.tongue.sections`, fourth column: x 340 -48 to -20, 290 -62 to -15, 240 -68 to -12, 200 -62 to -20, 160 -48 to -36. Leave x 120 and the
     rest: a first try with -15 at 160 and -22 at 120 made the gullet cross itself at head (140, 36, 6).
  2. The gum of T3.
  3. In `mouth.Rounded` an `__init__` that draws the notch round:
     `super().__init__(*a, **k); x, _ = self._axes(); inside, middle, half = self.maps[:3]`
     `how = (step(x, 150, 180) * (1 - step(x, 330, 350)))[:, None] * step(inside, 6, 16)`
     `middle, half = (m + how * (gaussian_filter(m, 6.0, mode="nearest") - m) for m in (middle, half))`
     `self.maps = [m.astype(np.float32) for m in (inside, middle, half, *np.gradient(middle, *self.spacing))]`
- Result: the roof runs level (92 to 94 at x 288 from y 55 to 70, 80 to 84 at x 260; `tries/roof_built.txt`), slit and ridge are gone. No tooth comes nearer to the other
  side than the nearest
  did before; of those that move, upper tooth 14 comes nearest and keeps 3.8 mm.
- In the finished mesh (head built with `animal.meshes(part="head")`, 265 s, 1.6 GB): with the jaw at 55 degrees 121 edges of the lining bend by more than
  60 degrees instead of 271, behind the last teeth 6 instead of 113, the sharpest 74 degrees instead of 157. No crossing with the jaw at 0, 5, 28 and
  55 (`work/head_check.py`, `tries/head_check_new3.txt`). One speck of 4 edges over 90 degrees stays at the root of the tongue, head (171, 43, 16), the
  sharpest 165. The hollow alone has nothing over 80 there, so it comes from merging the triangles; `mesh.unfold` or `mend` should take it (not tried). 
  The lining needs 42,056 triangles instead of 49,561, which pays for T9. The tongue still stands out, with a shallow furrow beside it, as the tongue of a crocodile does, which is tied to the floor along its whole length.

### T5 Ankle (question 4)
Pictures `pics/ankle_behind.png`, `pics/ankle_trial2.png` (now and tried).
- At the joint the mesh is 216 mm wide and 191 deep, the evidence says 202 and 170 (10 percent more or less): 7 and 13 percent more. The shank
  above it is right (134 against 137), so the knob is 1.61 times as wide as the shank instead of 1.47. From behind one sees a cord between two
  round balls.
- The balls in `bends.rows` are not what does it: smaller ones alone take away 3 mm (`pics/ankle_trial.png`). Shank and middle foot both reach their
  full width at the joint and swell where they flow into each other.
- Remedy, tried: `limbs.shank.rows` at share 1 half width, behind, in front 98.5, 89, 71 to 90, 83, 62; `limbs.metatarsus.rows` at share 0 100, 92, 74
  to 91, 85, 64, at 0.25 85, 70, 62 to 82, 68, 60; `bends.rows` ankle `[[2, 45, -4], [54, 42, 64], 22]` and `[[2, -44, -4], [56, 41, 64], 22]`.
- Result: 198 wide and 179 deep; front 81 (76 asked), behind 98 (94), inner side 98 (98), outer side 100 (104). I had also taken share 0.9 of the
  shank down to 75; leave it at 78.5, it was right.

### T6 Charts for the corner of the mouth (before the paint)
- The mesh was laid with the jaw at 30 degrees and then closed. So its skin lies folded in at rest. At 55 degrees 427 cm2 of skin on each side
  are stretched to more than twice their length, 159 cm2 to more than four times (from 32 cm2 at rest), 36 to more than eight times; at 28
  degrees 173 and 32 cm2. The lining of the mouth does the same: 158 cm2 to more than four times at 55 (`work/corner.py`, `corner_mouth.py`).
- `charts.lay_out` and `skin.paint_piece` in the repository lay the closed mesh flat. I laid the left face flat both ways in an image of 4096
  (`work/corner_uv.py`, `tries/corner_uv.txt`): laid closed, a pixel covers 0.33 mm on the face, but at the corner of the mouth with the jaw at 55
  1.36 mm (the worst tenth) to 1.72 mm. Laid with the jaw at 30 it is 0.42 to 0.46 there, and 0.35 instead of 0.32 on the rest of the face.
- Remedy, tried: give `charts.lay_out(...)` and `atlas.unwrap(...)` for head and mouth the places with the jaw at `mouth.LAID` degrees:
  `q = head_frame().back(v); wide = head_frame()(q + jaw[:, None] * (jaws.turned(q, np.zeros(3), mouth.LAID) - q))`, with `jaw` from `hide_jaw` or
  `mouth_jaw`. Only the laying flat changes, atlas.bake() keeps the closed places. Not tried, but the same thought: lay the scales there on `wide`
  too (`scales.Ground`), or they become four to eight times as long when the mouth opens.

### T7 Crests (question 2)
Pictures `pics/crest_sections.png`, `pics/crests_now.png`, `pics/crest_trial.png`.
- There is no gap: the lowest outer row of the horn lies 1.4 to 16 mm under the skin all along, the inner one 11 to 22 mm. The dark patch behind
  is the horn's own cast shadow, it goes when the light comes from behind. From the front they are what the evidence describes: 39 mm thick at the
  foot (40 asked), 21 halfway (18), leaning out by 14 degrees (11 to 20), top at 341, edge 97 mm beside the midline. So the "ears" are the animal.
- What is left is small: under the horn lies a lip 2 to 3 mm high beside a shallow trough, and the trough ends in a pit at x 172. And the edge is 12
  mm across where the evidence has 10, because `blunt` is a radius.
- Remedy, tried on the frozen form: in `head._bed` 16 places from x 306 to 150, radius `13 * np.interp(np.arange(16), (0, 5, 12, 15), (0.25, 1, 1, 0.2))`, blend 7 instead
  of 3 (`crests.bed` where [306, 150], radius 13). `crests.blunt` 6 to 5: the edge is then 10 mm across 4 mm below the top.
- In the repository the sculptor has taken out `_bed` and `crests.bed` altogether since (seen at 18:20). Pit and trough should be gone with them; I have not
  looked at that version. What the bed was made for has to be checked there: that the skin does not cover the foot of the horn. `blunt` is still 6.

### T8 Flank fold (question 3)
Pictures `pics/flank_rest.png`, `pics/flank_trial.png`.
- On the right it reads as loose skin: several folds fan out from the knee. On the left the first fold runs straight (13 mm off a straight line over
  476 mm) and lies exactly on the upright front border of the thigh. That border is what reads as a seam.
- Remedy, tried: `folds.lines.flank_1_left` x 430, 434, 430, 416, 400, 390 to 424, 450, 458, 446, 420, 392 and `flank_2_left` x 448, 468, 490, 514, 540 to
  450, 484, 516, 540, 562 (`W/fold_forms.py`). The fold then leaves the border, bows forward by 38 mm and belongs to the fan.

### T9 Tips of the teeth
Picture `pics/tooth_rows.png`.
- 10 rows of 12 places, evenly spread, and 39 percent of the triangles lie in the gum. Corners are cut off by 0.6 mm on the middle tooth, which shows
  on the crowns of `pics/lining_b.png`.
- Remedy, tried: rows closer toward the tip, in `Claw.mesh` `t = 1 - (1 - np.linspace(0, 1, rows)) ** 1.8` for teeth, and `MESH = 12, 14`: 0.30 mm on the
  middle tooth, 0.61 on the worst, 7,600 triangles more (448,000 in all). With 10 x 12 as now 0.38 mm, but 1.2 on the worst, near the gum.
- The note of `teeth.blunt` says "thickness of the tip in mm". It is a share of the size at the base: 0.12 makes tips of 1 to 2 mm.

### T10 Small things in the scripts
- The size 5.5 mm of the lining stands twice: `animal.LINING` and `mouth.spacing()`.
- `_even` in body.py and `_even` in muscles.py have one name for nearly one job (equal steps along a line, the second draws it smooth first), and
  `arms.frames` and `feet.frames` are the same but for the axis. One function each would do.
- Otherwise clean: every entry of adult.json is read by the build except `joints.jaw`, which now says so itself (`work/reads.txt`).

## The seven questions
1. **Tail end**: yes, it is stouter than its bones. See T2 for the heights, the new rows and the new tip.
2. **Crests**: no gap and no step; the patch is a shadow; width, root and lean are those of the evidence. Small corrections in T7.
3. **Flank fold**: right loose skin, left nearly a seam. T8.
4. **Ankle**: yes, 7 percent too wide and 13 too deep. T5.
5. **As alive as the finished ones?** In the clay on a level with Triceratops and Stegosaurus; head, hands and feet better. Trunk and neck are
   smoother than the Triceratops with its many folds; that is the animal, and the evidence asks for no more folds there. Triangles on the trunk are
   as fine as those of the Stegosaurus (16.1 mm against 17.2).
6. **701 or 682 mm**: 682 should stay in the table, for it is the evidence and the training model shares it. The skin is 2.8 percent wider, far inside
   the range (+15, -10). Nothing has to change. Who wants it nearer takes 4.5 mm off the offset and off the half width of `limbs.thigh.rows` from
   share 0.125 to 0.5 (not tried).
7. **Walk**: the weights alone. With my own weights, which spread the leg over a longer way, the upright pleats of moments 5 to 8 become an oblique
   stretch from knee to flank, and the hard edge behind the knee of moments 1 and 2 is gone (`pics/flank_walk_trial.png`, `flank_walk_own.png`,
   `knee_back_rest.png`, `knee_back_own.png`, `walk_knee_trial.png`, `walk_own.png`). The shape has enough skin. The upright line that stays in some
   pictures is the cast shadow of the thigh.

## The meshes
| check | result |
|---|---|
| triangles | 440,476: hide 337,347, mouth 49,561, teeth 20,064 (76), claws 18,080 (14), crests 8,928 (2), eyes 6,496 (2); 98 percent of 450,000 |
| closed, right way round | yes: teeth, claws, crests, eyes closed; hide and mouth one piece each with one open ring of 903 edges; nothing double |
| border of hide and mouth | no step: 0.0 mm apart, the same share in the jaw, no crack at 55 degrees; together one closed surface without a tunnel |
| passes through itself, jaw at 0, 5, 8, 18, 28, 35, 55 | never |
| teeth through skin or teeth, jaw at 0 to 55 | never through the skin. With the jaw at 0 six lower front teeth go 1 to 6 mm into the roof, none from 2 degrees on |
| claws, crests, eyes, teeth where they leave the skin | closed rings round all 14 claws, both crests, both eyes, 75 of 76 teeth (T3) |
| slivers | hide: 24 triangles with an angle below 5 degrees. mouth 136, teeth 1,194 (tips), claws 352 |
| roughness of the hide | 1.5 percent of the edges bend more than 25 degrees, 47 edges more than 60, 39 of them at the corners of the mouth |
| hidden triangles | 19,700 (4.5 percent): eyes 68, crests 49, teeth 39, claws 17 percent. Affordable |
| built twice | the same 440,476 triangles; teeth, claws, crests, eyes, shares identical, one build equals the frozen form to the last bit, the other lies within 0.006 mm of it (6 percent of the vertices of the hide). 768 and 932 s on the busy machine, 370 and 425 s of processor, 1.7 GB |

## Movement
Own weights: `work/own2.py`, smooth shares by distance from the limbs, one chain from tail to skull, four bones to a vertex (`own/rig2.npz`). Crossings are
pairs of edge and triangle; "stretch" is the range of 99.8 percent of the edges.

| pose, at the limit | trial weights | own weights |
|---|---|---|
| neck down 74 | 116 crossings, one pleat at the throat | none, stretch 0.59 to 1.38, volume -0.6 percent |
| neck up | none, 604 edges longer than 1.8 times at the throat | none, 9 edges |
| neck left, neck and skull left, skull up, skull rolled 20, back left, back up | none | none |
| skull down 45 | 1,476 | 782, the jaw pressed into the throat in one clean fold (`pics/neck_own.png`) |
| back down | 146 in the armpits | none |
| tail half a ring, quarter up and down | none, 0.93 to 1.07 | none, 0.93 to 1.09 |
| jaw 55 | none | none |
| elbow 72 and 146, arm forward 81 with the elbow at 72, arm out 45, wrist 20 up and 40 down | none, 4 at 146 | none |
| fingers closed, fingers opened | 178, 282, all inside the bends of the finger joints; the fold over the thumb claw laps over the base of its horn from 34 of 37 degrees on | the same |
| arm back to 3 with the elbow at 94 | 828, the finger claws 40 mm in the skin of the belly | 527, the claws as deep: a limit of the pose |
| hip 83 forward, knee 110 | 756, stretch 0.41 to 2.4, volume -5.9 percent | 1,065, stretch 0.51 to 5.0, volume -4.8 percent; 590 and -1.1 percent when the thigh also goes 20 degrees out |
| hip 55 forward, knee 90 | 339, stretch to 1.6 | 160, stretch to 2.8; spreading does not help |
| hip 40 back | 260, stretch to 3.2 | 298, stretch to 5.8 |
| knee 135 | 687, calf against thigh | 693 |
| ankle 118, toes down 190 | 141, 288 (groove over the heel pad) | the same |
| ankle 5, knee 5, toes up, closed and wide, hip out 30, thigh turned out 32 | none | none |
| hip 5 in, thigh turned in 25 | the feet touch each other | a limit of the pose |
| the two legs in the walk | | never nearer than 85 mm (`work/clear_walk.txt`) |

Where skin meets skin in this table it folds in a bend where living skin folds too, and what crosses lies inside the fold. The evidence says itself that
the thigh presses into the belly from 75 degrees on. **So no shape has to change for the movement.** In the walk, neck, back, tail and arms that is
shown. At the three extremes of the hip it is a judgement: there my quick weights are no better than the trial ones and stretch single edges beside
the knee, at (233, 87, 973), 7 to 19 times. That is a hard border between two shares and not a lack of skin, but only the real weights will prove it.

For the rigger:
- One chain hips, back, neck, skull without a border at neck_1; the border to the skull as a plane that leans back behind the jaw.
- The share of the shin only near the shank ahead of the knee (the trial gives skin of the belly at (612, 2, 1070) 0.15 of each shin, which tears it eight
  times longer), but a wide border behind the knee, about 0.21 m.
- With four bones to a vertex the backbone's share jumps on the midline at x 659 to 676 and 1208 to 1221. Blur after the cut to four.
- Arm back: with the elbow as it stands the finger claws are 93 mm from the trunk at 40 degrees behind the standing pose, touch it at 50
  (`work/arm_back.py`) and stand 40 mm deep in the skin at the limit of 57. So stop at 45, or open the elbow on the way.
- At push-off (moments 4 and 8 of the walk) the groove over the heel pad closes over itself: 91 and 110 crossings near (-10, 180, 49) and its mirror
  place, hidden in the groove. More share for the foot there, or leave it.
- Hip 5 in and the thigh turned in only when the other foot is not beside: already one leg alone at this limit stands in the other foot.
- Thumb claw opened: 32 degrees are free, from 34 of the 37 on the fold of skin over it laps over the base of the horn (`work/hand_open.py`).

For the painter: T6. No seam lacks edges: they are 9 mm long round the foot of the neck, 4 at the ankle, 8.5 at the wrist and 14 along the middle of the
back (median, `work/cuts_edges.py`). The trunk has triangles of 14 to 20 mm, so all relief there has to come from the image, as on the finished animals.

## What is right and must stay
- All meshes as they are: closed, no crossing, one border between hide and mouth, flat soles.
- Head, hands and feet with their triangles of 3 to 5 mm; 44 percent of the hide's triangles lie where one looks.
- Width, thickness and lean of the crests; the free horn with its own mesh.
- The upper line of the tail, the whole tail ahead of x -4400, the table of the thighs (682).
- Neck, back, tail and elbow: they bend without any help of the shape.
- The folds of throat, flank and the hollow of the knee: with wide weights they open and close evenly.
- Labels: every section of adult.json says honestly what is measured, estimated and chosen.

## Pictures
All in /tmp/claude-0/s/175075497205/scratchpad/review/allosaurus/form_A_review/technique/pics/ with the ending .png:
mouth05, mouth55 (jaw at 5 and 55); lining_a, lining_b (lining of the mouth); lining_sections, lining_sections2 (cuts through the closed mouth);
crease_trial, crease_trial2, palate_final3, gullet_final3 (T3, T4; palate_final is a first try with a fault in the gullet); crest_sections, crests_now, crest_trial (T7); tail_end, tail_profile (T2); ankle_behind, ankle_trial, ankle_trial2 (T5);
flank_rest, flank_trial (T8); tooth_rows (T9); neck_down (trial weights), neck_own (own); legs_limits, hands_limits (limits, trial weights); flank_walk_trial,
flank_walk_own, walk_knee_trial, walk_own, knee_back_rest, knee_back_own (question 7).

## How I worked
No file outside `R` was changed, and git was only asked for its state. The scripts that bend the whole animal took 1.8 GB. I saw that only at the end: the runs before that
did not go through heavy.sh, as the rule for more than 1.5 GB asks; the last ones did.
