# Handoff: Allosaurus fragilis, stage A (the form, no paint). Paused 2026-12-28 at the owner's request, at the very start

S = /tmp/claude-0/s/175075497205/scratchpad, A = /home/user/mesozoic-skins/allosaurus_fragilis/sculpt, W = S/build/allosaurus/work

## The task
- The instruction is S/next/allosaurus_prompt.md, with its reading list and the lead's rules (where to write, git, machine). Read that first.
- The lead added three points by message: (1) import the parts for two-legged animals (biped, claws, eyes) from tools/sculptkit, not from
  S/kit/biped; ruff.toml already knows this folder. (2) Report early when something in the evidence or the brief cannot be right, instead of
  building around it. (3) Next to the report, S/build/allosaurus/clay_sheet.png as in SCULPTOR.md, mouth open in one view and shut in another.
- The reading list was read completely. In evidence.json only the block "recommendation" counts.

## What exists
- A/adult.json: joints, stations (trunk, tail, neck), head cuts. A draft: no basis, confidence, range or sources yet, all other sections missing.
- A/adult.py: SPEC, SIDES, joint(), head_frame(). Finished as far as needed now; entries() and ORIGIN are not used yet.
- A/body.py: the core, one skin from tail tip to snout, stored as two distance grids (body 12 mm, head 4 mm). Runs; faults below.
- A/teeth.py: Tooth (a Claw with the outline of a blade) and meshes(). Never run: adult.json has no "teeth".
- A/mouth.py: lip line, roof and floor, Mouth and Opened of the kit. Never run: adult.json has no "mouth". _sections() is to be rewritten (plan 2).
- W/adult_make.py writes adult.json from the evidence (through tables.py, layout_json.py) and OVERWRITES it: change numbers there, not in the json,
  until adult.json is final. W/t1.py renders the core. W/env.sh sets the environment. W/pics has the two pictures so far.
- Missing: skeleton.py, muscles, legs, feet, arms, claws, crests, face, folds, animal.py, rigging.py, clay.py, check.py, make.py.
- Nothing has been measured against the evidence yet. No round on head, hips, hands or feet has been made.

## Learned, not written down elsewhere
- To report to the lead (worked out by hand from the tables, not on a mesh): the tip of upper tooth pm2 (626.6, 20.1, 23.6, head frame) lies only
  1-2 mm above the underside of the lower jaw's skin there (about z 22 between the rows x 625 and 640). The chin has to be deeper or the tooth shorter.
- The points of two head sections do not correspond by number. tables.py therefore cuts each section into five lines with fixed ends (roof edge, widest
  place, lip or cheek edge, lower edge of the jaw). Behind x 262 the upper and lower tables leave a small step; tables.py takes the middle.
- widest_at_z jumps from 1495 (x 280) to 1653 (x 140) in the body stations. Taken as it is, it makes a ledge on the lower flank.
- Between head x 10 and -45 the nape rises in a step; at -45 the head tables and the neck tables differ by about 13 mm on top and more below.
- Two coinciding surfaces blended with k swell by k/4. So the two grids of the core are laid with blend=0.
- Beside the big upper teeth the lip is only about 5 mm thick (skin y 64.5, outer face of mx1 y 59.4): no room for a groove between gum and lip.
- The upper lip's skin behind the corner lies on the cheekbone (lower edge z 60 at x 255, 46 at 230, 35 at 205, 22 at 180) and cannot stretch there. So the
  half-way line of the cheek should fall quickly behind the corner, with a short reach up (about 20) and a long one down (60-80).
- Mouth smooths its maps by 1.2 samples in x. At 2 mm spacing about a tenth of a 7 mm palate ridge is left, at 1 mm about half (calculated).
- Linear blending (as the rig does it) pulls the corner of the mouth about 30 mm toward the hinge at 55 degrees: a straight taut edge, which looks right.
- The inner side of the knee (y about 0.090 m) meets the pubic keel (half width about 0.0925 m). Expect contact in the walk; test it early.
- Trial pictures (S/kit/biped_build/trial): evidence muscles laid as creases are far too soft; collars give rings behind the head; toes are sausages on
  egg pads; the eye has slit holes at both corners; the outline of the teeth and the claws are good.

## Numbers I chose
- head.cuts, lower jaw at x 640 and 625: smoothed rows of mine REPLACE the evidence's (which zigzag); 656 and 650 are mine too (evidence has 648).
- head.cuts, roof at x 280 to 180: mine, so that the roof ends at the foot of the crest. The crests are to be separate closed blades on top.
- stations.keel (x -80 to 560, from 0.45, 0.34 narrower): aimed at the 185 mm wide pubic boot, not measured. stations.ridge follows section_shape.
- body.py: STEPS, STEP 12, ROOT, REACH and the smoothing (1.6 round a cut, 3.2 and 2.6 along) were set by judgment, tried once.

## The first pictures (W/pics/core.png, head_core.png): what is wrong
- A hard ring where the head begins (head x -45), widest at the angle of the jaw. A visible edge where neck meets chest (x about 1.5 m).
- A ledge on the lower flank at x 0.1-0.5 m, z about 1.35 m, and a faint upright line above it (keel rule and widest_at_z, see above).
- Two thin pins stick out of the sides of the head at about head x 70-80, z 285. Cause not found; I suspect the jump of the roof edge between the rows x 115,
  90 and 65.
- The snout is blunt and its nasal rims are soft: it looks like a bear or a hippo, not like a narrow roof. No crests, mouth line, eyes or limbs yet.

## Planned way
1. Core: smooth widest_at_z over about 0.3 m, let the last neck cuts run into head cut -45, find the pins, sharpen the nasal rims.
2. Mouth first. Work roof and floor out on the map from two distances, to the row of teeth (signed) and to the line of the lips, and hand them to Mouth as
   dense sections; spacing (1, 1). Untested values: palate above the tooth edge 18 at x 600, 28 at 560, 38 at 500, 45 at 400-300, falling behind; gullet rim
   (240,94) (215,78) (180,52) (130,36) (90,28) (60,18) (45,0); corner 48; cheek rows x, height, up, down: (262,64,14,60) (240,46,20,75) (215,30,24,80)
   (180,14,24,75) (130,0,26,60). Pocket floor about 5 mm under the longest upper tips, at least 11 mm inside the skin.
3. Fill "mouth" and "teeth" in adult_make.py from R["teeth"], R["head"]["tongue"], ["lips"], ["inside_of_the_mouth"]; run teeth.py and mouth.py; look at 0, 8,
   28 and 55 degrees, posed by linear blending.
4. animal.py with regions and previews, clay.py; then crests, nasal rims, eye, nostril, ear, lips, jaw muscles, folds behind the corner (left unlike right).
5. Legs, feet, arms, hands, claws. Muscles as volumes at most about 10 mm over the tables, furrows 10-15 mm deep, uneven edges. Then the folds of folds.list.
6. rigging.py early (S/kit/biped_build/trial/walks.py carries a mesh): jaw, neck, tail, leg at eight moments, arm; look for cuts.
7. skeleton.py, check.py (compares the mesh with evidence.json), make.py, words of origin in adult.json, common_mistakes, CODE_LESSONS.md, clay_sheet.png.

## Commands
- source W/env.sh (sets S, B, W, A and py, which is S/venv/bin/python with nice)
- py $W/adult_make.py                                              # under a second
- py $W/t1.py $W/pics/core.png $W/pics/head_core.png               # 45 s: grids 21 s, meshes 10 s, pictures the rest
- PYTHONPATH=/home/user/mesozoic-skins/tools:$A py -c "import mouth"
- $S/labs-venv/bin/ruff check allosaurus_fragilis; $S/labs-venv/bin/ruff format allosaurus_fragilis      # from the repository; both pass now
