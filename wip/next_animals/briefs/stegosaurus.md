# Stegosaurus stenops: what is special about this one

S = /tmp/claude-0/s/175075497205/scratchpad

Folder in the repository: `stegosaurus_stenops/`. Finished file: `stegosaurus_stenops.blend`. Motion: `walk.npz`. Build folder: `S/build/stegosaurus/` (sculptor), `S/rig/stegosaurus/` (rigger).
Evidence: `S/evidence/stegosaurus/BRIEF.md` and `evidence.json` (checked; they win over every number below), with `figures/`, `skeleton.json`, `surface.json` and `movement.json` behind them.
Finished relative: `triceratops_horridus/`. What both need is in the kit now: `frames, limbs, folding, horns, jaws, mesh, patches, scales, layout, fibers, joints, masses, walk, plants, mud` in `tools/sculptkit/`. Read its README on large animals first.

**The animal.** One real individual: the skeleton NHMUK PV R36730 in London, called "Sophie", the most complete *Stegosaurus stenops* there is. A young adult, 5.7 m from beak to tail tip, 1.48 m high at the hip joints, 2.4 m at the tip of the highest plate, about 1.6 tonnes.
Full-grown ones reached 6.5 to 7 m; the guide says so. The feeling: a high-hipped, narrow, deep-chested plant eater as heavy as a black rhinoceros, that carries a small head low on a long slim neck, a level tail with four spikes, and a row of tall thin plates that catch the light like sails. Calm, alert, quite able to defend
itself. Not the old picture of a fat dome on short legs with a dragging tail.

**The skeleton is real data.** `S/evidence/stegosaurus/standing_bones_sophie.npz` (and `_lite`) holds the bones of a surface scan of the mounted skeleton, taken apart and put into the recommended standing pose: 186 bones, names, points in meters. Build every part over these bones, and draw them into your check pictures. The scan is a supplement to Maidment,
Brassey and Barrett 2015 (PLOS ONE 10(10): e0138352) under CC BY 4.0: what goes into `sculpt/` as data carries the authors, the title, the license and what was changed (taken apart, posed, scaled, thinned) in the file itself and in `adult.json`. Left fore leg, both hands, left hip blade, tail vertebrae 4 to 19 and plate 14 are replicas in that mount: say so
where it matters.

## Axes and names (settled, do not change)
- Millimeters while sculpting, finished meshes in meters. **Origin on the ground below the hip joints, +x forward, +y the animal's left, +z up.** This is the frame of the evidence (there x and z in meters) and of the finished Triceratops.
- Bodies of the rig in the style of the Triceratops: `trunk`, `back_1...` if the back bends, `cervicals_1 ... cervicals_6`, `skull`, `dentary`, `caudals_1 ... caudals_14`, and for each side `left_scapula, left_fore_upper, left_fore_lower, left_manus, left_fingers, left_hind_upper, left_hind_lower, left_pes, left_toes`.
  The training model of the main project calls them `torso, neck, tail_1 ... tail_4, {lf,rf,lh,rh}_{upper,lower,foot}`. The guide gets a small table with both.
- Plates carry the numbers 1 (behind the head) to 19 (before the spikes) of the evidence. Even ones form the left row, odd ones the right row. "Front" of a plate is the edge toward the head.

## Meshes in the Skin collection
- `body` and `head` (head and neck with their own picture for about 0.5 mm a pixel), or one `hide` if the pictures show that this is enough. The hide has 11 to 13 square meters: one 4096 picture gives about 1.1 mm a pixel.
- `plates`: 19 closed, thin blades of horn, each one built from its own outline and its own map of thickness, with its foot 9 to 11 cm deep in the back. Smooth horn over bone, a collar of skin 20 to 40 mm high at the foot, edges 2.5 mm thick (never a paper edge, never thicker than the evidence says).
- `horn`: the four spikes with their sheaths, and the beak. `hooves`: three on each hind foot, two on each fore foot. `eyes`. `mouth` (lining, tongue, teeth) if the mouth opens. It should: the feeding pose needs 12 degrees.

## Points that people who know Stegosaurus will check
1. **Plates.** 19, in two rows that alternate. No two are alike and none are pairs. Small and round on the neck, tall over back and hips, the largest behind the hips, small again before the spikes. They stand 5 to 15 degrees outward on the back beside the midline, they grow in the skin and do not touch the spine. The outlines are the digitized ones of this animal,
   slightly larger because of the horn. Table 4 of the paper gives diagonals for plates 12, 13 and 15, not heights.
2. **Spikes.** Two pairs near the end of the tail that point backward and outward and only 25 to 30 degrees upward. Not straight up, not like a crown.
3. **Fore legs much shorter than hind legs**, so that the back falls from the hips to the neck. Hind legs straight like columns with a flat, high thigh, knee nearly straight (166 degrees). Fore legs with a very broad flat upper arm that slopes back, elbow bent (136 degrees) and pointing back and a little out, with a pointed knob behind.
4. **Hips.** The hip blades spread far out and forward: with skin the animal is widest (1.32 m) half a meter in front of the hip joints, wider than its ribs (0.98 m). A soft shelf, not a sharp edge. Seen from above it draws in between this place and the thighs.
5. **Back and chest.** High, narrow back like a steep roof over ribs that first rise and then fall: a deep trunk with flat sides, never a barrel. The highest place of the back without plates is above the hips at 1.90 m, and the line of the back has one long quiet arch.
6. **Feet.** Hind foot: three short blunt toes with hooves over one broad pad. Hand: a half ring of upright bones in one cover like the foot of a small elephant, hooves only on the two inner digits, nothing that spreads. Feet and hands turned 20 degrees outward.
7. **Head.** 375 mm long, low and narrow, a horn beak without teeth in front, small leaf-shaped teeth far in behind it, no cheeks with muscle, the eye set high and far back. The face of the scanned skull is too short in front of the eye: follow `surface.json` (front rim of the socket 210 to 215 mm behind the tip).
8. **Neck.** Nearly 1 m long, 13 vertebrae, in a gentle S. Flat bony scales (about 13 mm) like a pavement on throat and lower sides of the neck: other animals of this species have them, none were found with this one. A choice, and the guide says so.
9. **Tail.** Level, high off the ground, slim (narrower than high), ending in a thin tip behind the spikes.
10. **Skin.** Very small scales: 4 to 5 mm, with single domed ones of 13 to 19 mm in a ring of small ones, only high on the flank, on the back, the shoulder and the upper arm. From some meters away the hide looks finely grained and nearly smooth, like a black rhinoceros. **Do not enlarge the scales to make them visible.** The picture lives from form, folds, plates, horn and color.
    Only seven large folds in the whole side view (before the thigh, two behind the upper arm, one above the forearm, one or two at the foot of the neck, one between thigh and tail), fine rings at the joints.

## Shape of the flesh
`skeleton.json`: `body_stations` (top, bottom, half width, height of the widest place, fill), `section_skin_x...` outlines, `limb_slices`, `head_stations`, `bony_points` (where bone lies right under the skin). These outlines are a guide with a volume that fits the weight, not a finished animal: they are straight lines between stations.
You make living flesh from them: the thigh muscle from the hip blade, the big tail muscle that runs behind the thigh, the shoulder over the ribs, nape and throat, belly with weight. Ribs and spines must not show as a row of sticks. Volume 1.8 cubic meters, 1,500 to 2,060 kg are defensible.

## Colors and stage
All colors are chosen: dark brown back, warm middle brown flanks, paler belly, dark mask on the head, pale throat, plates amber to brown with darker streaks along the grooves and a pale edge, spikes pale at the foot and dark at the tip, mud to 0.15 to 0.30 m. Tables in `surface.json`. Nothing garish. Plates are horn, so they shine a little and glow faintly
at their edges when the sun stands behind them (paint a hint of it for MuJoCo and the website).
Stage: the muddy edge of a shallow pond in a clearing of a tall river forest, Red Canyon Ranch Quarry, Wyoming, Morrison Formation, about 150 million years ago. Ferns, horsetails with their feet in the water, a few low cycads, trunks of giant araucarias far behind in haze. No grass, no flowers, no palms. Late morning sun 45 to 50 degrees high. It is a different place, light and
composition from the Triceratops and the T. rex.

## Joints and movement
- The small rig of `movement.json` (`joints_of_a_small_rig`): 6 joints in the neck and one at the skull, up to 5 in the back (or none, then the back is one piece), 14 in the tail. Each takes the sum of the real joints around it and each plate belongs to exactly one bone. A plate turns only with its own vertebra and never bends.
  Move the feet of plates 1 to 8 by 5 mm and of 13 to 19 by 10 mm away from the midline, as `movement.json` says: then nothing collides at the limits. The skin slides under the ends of the long plate feet: weights that blend over that length.
- **Walk:** 1.15 m a stride in 2.0 s (0.58 m/s), 48 frames at 24 a second, feet land in the order left hind, left fore, right hind, right fore. Three strides that differ by 3 to 5 percent. Hind feet carry about two thirds of the weight. Tables for every joint in `movement.json`, in the form of the Triceratops's block `movement`. The plates sway with the back: that is what one sees first.
- Named poses: `standing` (at rest, a little uneven), `feeding` (beak at 0.2 m), `watching` (head high), `striking` (tail bent to the left and raised, spikes ready), `looking_back` if it looks right. No rearing.
- At rest the head is carried at about 1.1 m, not near the ground.

## Before the paint starts
Show the lead: neck to all sides and down to feeding, tail to both sides and raised to strike, both with the plates on (gaps between neighbors, plate feet in the skin), the walk at eight moments, the mouth closed and open 12 degrees, and the animal from above and from the front with the bones drawn inside.
