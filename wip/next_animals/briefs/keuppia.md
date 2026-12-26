# Keuppia levante: what is special about this one

S = /tmp/claude-0/s/175075497205/scratchpad

Folder in the repository: `keuppia_levante/`. Finished file: `keuppia_levante.blend`. Motion: `swim.npz`. Build folder: `S/build/keuppia/` (sculptor), `S/rig/keuppia/` (rigger).
Evidence: `S/evidence/keuppia/BRIEF.md` and `evidence.json` (checked; they win over every number below), with `figures/`, `fossils.json`, `surface.json` and `movement.json` behind them.
Finished relative: `nanaimoteuthis_haggarti/`, the giant finned octopus. What both need is in the kit now: `arm, strips, cups, creases, dense, crossing, soft, swimming, sea, measure, tones` in `tools/sculptkit/`. Read its README on them first.

**The animal.** A small, firm, muscular octopus of the Late Cretaceous, about 95 million years old, from Lebanon. Only ONE flattened fossil, the holotype MSNM i26320a, shows the outline of the body and the arms, with eyes, ink sac and two shell
blades in the back; a second one shows only arms with suckers. The guide has to say so. 316 mm from the mantle tip to the tips of the arms laid straight, body 50 mm wide, about 170 g: it fits into two hands. It is NOT a small copy of the giant octopus. That one is soft, deep-webbed, one-rowed and slow. This one is an ordinary-looking,
quick, smooth-skinned octopus with two rows of small suckers, a shallow web, arms that are thin for its body, and the bar-shaped pupil of an octopus. The feeling: alert, elegant, wet and firm, a living animal that a diver has just met.

## Axes, sides and names (settled, do not change)
- Millimeters while sculpting, finished meshes in meters. **Origin = the mouth. +x toward the arms, +y the animal's own left, +z its back.** The mantle tip is at x = -128. This is the frame of the evidence and the direction of the training model of the main project.
- **It swims mantle first, so toward -x.** The giant octopus has x the other way round (toward its mantle tip). Never copy a sign from its scripts without thinking. The way of a loop is negative here (`rig.write_rig(..., way=-0.67)`).
- "Left" is always the animal's own left, as octopus workers count their arms (I dorsal to IV ventral, left and right). Seen from behind the mantle, looking toward the arms with the back up, left is left.
- Arms in the order round the mouth: `left_1, left_2, left_3, left_4, right_4, right_3, right_2, right_1`. This is also the order of `arm0 ... arm7` in the training model. Bones: `mantle` (root), then the head, `left_arm_1_section_0 ...`, `funnel_...`,
  `left_fin_...`, all in the style of the giant octopus. A body of the head contains the word `head`.
- "Front" and "rear" of a fin, an eye or the mantle edge: front = toward the arms (+x), rear = toward the mantle tip. Use only these two words.

## Meshes in the Skin collection
- `hide`: mantle, head with lids, funnel, eight arms and the web in ONE closed skin. The arms are free tubes along curves (`arm.laid`, `strips`), not cut from a grid: the grid carries only body, head, funnel and the ring of arm bases. About 60,000 triangles for the body and 12,000 to 16,000 for each arm.
  The mantle is open below and at the sides (a slit about 54 mm long along the curve, front edge at x -36 below and -32 at the sides, lip 1 mm thick, closed on the back). It has a dark pocket behind the lip, at least 12 mm deep, so that it can gape when the animal fills itself.
- `suckers`: 2 rows of 98 on each arm, 1,568 in all, places and diameters one by one in `evidence.json` (`recommendation.suckers.positions`; the first two stand one behind the other, the rows part from 17 mm on). About 100 triangles for a large one, fewer below 1.5 mm. No ring of horn, no hooks, no cirri. The whole animal stays below 450,000 triangles.
- `eyes`: two balls of 15 mm with iris and a level bar pupil, 7.2 mm wide, a little wider at both ends. Opening between the lids 10.5 x 8 mm. The dome of the eye stands 5.9 mm over the skin round it.
- `fins`: a pair of small fins, **a separate closed part that can be switched off**. No fossil of Keuppia shows their outline. It is inferred from crusts on the shell blades and from a relative. They stand on finished skin that is complete without them. Their root is a thin skirt that lies flush on the skin, so
  that no crease shows. On in every picture unless said otherwise; `view.py --without-fins` and a collection of their own in the .blend.
- `mouth` only if something can be seen: a dark dimple of 2 to 4 mm inside two soft lip rings, at most the black tip of the beak.

## Neutral pose
The one in the evidence (`neutral_pose`): body straight along x, arms spread evenly in a slender cone, each with its own small deviation and up to 4 % difference in length. No arm touches another. All eight arms leave the head at 22.5, 67.5, 112.5 and 157.5 degrees from the back, their bases melted together.

## Points that people who know octopuses will check
1. Two rows of suckers in a loose zigzag (shifted by a third of their spacing), largest 4.9 mm at 19 mm from the mouth, 3.6 at 48, 2.5 at 74, 2.05 at 90, 1.15 at 147 mm. SMALL suckers, smaller than in most living octopuses: no reef-octopus arms. They stand on short stalks, lean outward, and each is a cup with a rim, a dish and a small dark hole.
2. Eight arms of nearly equal length, 188 mm from the mouth, almost even in width for the first quarter, then tapering fast to long thin tips. Arm section nearly round. Nothing like a tentacle.
3. The mantle is broad and round at its end, never pointed. No neck and no fold on the back: mantle and head run into each other. Widest 40 mm in front of the mantle tip.
4. Eyes on the sides of the head, set high, bulging a little, with a smooth thin lid. No horns, no warts, no beard.
5. The mantle opening is only below and at the sides. The funnel comes out of it on the midline under the head and points toward the arms, 20 mm free, 15 mm wide at the opening of the mantle and 9 mm at its end, with a thin lip.
6. A shallow web, 20 to 28 mm from the mouth, thinner than a millimeter at its edge, that goes on as a low crest along the arms.
7. Skin smooth and clear with a grain below 0.05 mm and wrinkles only where the body folds. Seen close it is a fabric of **color dots of 0.06 to 0.30 mm**, which is what tells the eye that this animal is small. Large cells or plain paint make it a giant or a rubber toy.

## Surface
- Colors are chosen after living smooth-skinned octopuses: reddish brown above, warm and dark on head and mantle end, paler on the flanks, nearly white below with a faint silver sheen, whitish suckers. Tables in the evidence. **Either the average colors without dots, or the base colors "between dots" with the dots painted on top.
  Never both**, or the animal gets too dark.
- The hide has about 47,000 square mm: one 4096 x 4096 picture gives 0.06 mm for a pixel. Try early at the distance of the closest camera whether that shows the dots. Two pictures (body, arms) are allowed if it does not.
- Optics as in the evidence: light goes about 1 to 2 mm into the flesh, thin web edges, fin rims and arm tips glow against bright water. MuJoCo and the website show none of that: paint paler, warmer thin edges into the picture.
- Firm and wet: a clear coat with small highlights. Eyes with one small reflection, no milky disc.

## Stage
Open water a few meters above a pale, flat floor of lime mud, 30 to 40 m deep, clear and blue-green, daylight from above, lit from close by with two or three white lamps like a diver's photograph. No reef, no sea grass, no weeds. Small fish and shrimps of the same beds are allowed at true size far behind if they are well made. A sense of size: this is a small animal seen
from 0.4 m, so depth of field and fine flecks in the water belong to it. Haze belongs in the world or compositor, not in the materials of the skin.

## Joints and movement
- 14 joints on each arm at the distances in the evidence, each with two hinges (toward the suckers and sideways), a small twist and, if it stays simple, a slide for stretching. Head and arm crown bend against the mantle over three joints, together 110 degrees down (a sitting octopus needs that), 30 up, 40 to a side. Four walls of the mantle (left, right, back, belly) on slides squeeze it, the edge of the
  opening gapes at the sides. The funnel turns to all sides. Each fin has a root and a tip that bend.
- **Main motion: a slow cruise by jets, mantle first, arms trailing**, 5.4 s with four jets that differ a little, 0.67 m a loop. Mantle squeezes for two thirds of a jet and refills in the last third. The arms close to a slim bundle while it jets and open a little while it glides. One soft beat of the fins with each jet. All tables and the working formula:
  `movement.json` and `S/evidence/keuppia/scripts/mv_loop.py`. The fins do not row, the arms do not wave like ribbons, no two arms do the same.
- Named poses: `gliding` (as in the motion), `resting` (on its arms, head up), `crawling`, `umbrella` (web wide open), and `defending` if it looks right. Points of all arms and body lines: `recommendation.poses` (ground poses: only the corrected picture `poses_recommended_3_rest_and_crawl_corrected.png` counts).
- Everything about the movement comes from living octopuses. Say so.

## Before the paint starts
Show the lead: the bends of point 8 of the common brief (all arms curled in, spread flat, reflected back over the head; crown bent down 110 degrees over its three joints; mantle squeezed to 0.85 and filled to 1.08; funnel to all sides; fins folded back), and suckers of neighboring arms in the slim bundle of the cruise. Nothing may go through anything.
