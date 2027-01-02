# Allosaurus: where it stands

Files: `allosaurus_fragilis/sculpt/` (A). Working scripts, pictures and kept meshes: `S/build/allosaurus/work/` (W). `source W/env.sh`, then `py`.
`adult.json` is made by `W/adult_make.py` (with `tables.py` = numbers out of evidence.json, `forms.py` = muscles, `face_forms.py` = head,
`fold_forms.py` = webs, lump on the shin, folds, joints of hand and foot, `rig_forms.py` = joints, `docs.py` = basis, confidence, sources). Never edit it by hand.

## Done (2 January 2027): stage A
- `form/form.npz` is THE mesh, made by `make.py form S/build/allosaurus/form` (6 minutes, 440,476 triangles). `form/check.log`: 0 measures outside.
- Pictures: `clay_sheet.png`, `bones_sheet.png`, `jaw_sheet.png`, `bends_sheet.png`, `walk_sheet.png`, all from that mesh by `W/pictures.sh` (6 minutes).
- The last step of animal.py (smoothed) parts the few spots where lips or lining pass through themselves and rounds folds that are too sharp.
- Trial weights: `W/kept/rig.npz` and `.xml`, by `W/rigged.py`. No joint was moved.
- Limits: check.py asks 95 percent of the places to lie within the brief's 10 mm and 5 percent; a single place may lie 2.2 times as far, limbs have
  shares of their own. `W/strict.py FORM` lists everything beyond 10 mm or 5 percent: 9 of 289 measures (thighs +19 mm, outside of the knee, front of
  shin and ankle 11 to 13 mm, nape 11 mm, last 12 cm of the tail thin), and the chin 11 mm deeper, which is agreed.
- CODE_LESSONS.md: done (`W/kept/ranges_1.log` holds the ranges built at both ends; joints are one pose, docs.py says so). `W/same.py` proves that renames left the form as it was.

## How to look
`W/r.sh REGION OUT.png view ... --size 760x500` (adult.json + clay). Regions and views: animal.REGIONS, clay.VIEWS.
`W/big.sh OUT.npz` finished meshes of the whole animal (heavy.sh, 5 to 10 minutes); `W/final.py OUT.npz head` only the head (2 minutes).
`py $A/check.py FORM.npz --cuts`; `W/where.py`, `W/genus.py`, `W/gullet.py` crossings, tunnels, cuts of the lining; `W/rake.py MESH.npz OUT.png 34,12` from 8 m.
`W/rigged.py FORM RIG`, `W/bends.py FORM RIG OUT jaw neck tail arm leg`, `W/strides.py FORM RIG OUT` (walk): trial weights and pictures.

## Stage B (surface), begun 2 January 2027
- Findings A1 to A3 of the anatomy critic (crest, skin under the eye, rims of the nose) are in `W/face_forms.py` and adult.json.
  `form/form.npz` is still stage A. `W/kept/neck_A.npz` is head and neck with the corrections (`py final_neck.py OUT.npz`, 7 minutes).
  Measured with the critic's own scripts (copies in `W/critic/`): under the eye 7 to 16 mm deep, rims 7.5 to 8.9 mm over the side.
- Tables: `W/skin_tables.py` and `W/color_tables.py` -> sections `skin` and `colors` of adult.json. Never edit adult.json by hand.
- Modules in A: regions (51 patches, class Places), ways (course of the wrinkles), rows (scales in rows, layout), colors, accents, hide (painter),
  keratin (crests, claws, teeth), lining (mouth), charts (UV pieces), skin (facts, prepare, paint), figure (Blender). `make.py skin` is written.
- Head and neck in one go: `heavy.sh ./chain.sh NAME` lays the scales (5 minutes), bakes `W/trial_NAME/` (3) and photographs it into `W/pics/` (8).
  Newest: NAME = C (`W/kept/C.pkl`, `W/trial_C/`). `./head_page.sh C OUT.png` makes the page `head_painted.png` that the lead got.
  FORM=mesh.npz chooses the mesh for trial.py, bake_trial.py, eyeball.py and studio_head.py. Without it they take form/form.npz.
- Only colors or relief changed: `py eyeball.py kept/NAME.pkl pics/x.png head eye neck ... --size 1100x760` paints what the camera sees (2 minutes).
- Under the eye 12 places more than before lie 10 to 14 mm outside the evidence's grid, on purpose: see the notes of head_forms.
- Ranges not built at both ends: number and length of the teeth, height of the lips (W/ranges.py was stopped to free the machine).
- Never run or looked at yet: image `body`, rows on tail, toes and fingers, claws, colors of trunk, tail and limbs, mud, step `blend` of make.py.

## Next
1. After the lead's view of the head: the critics' merged points on the form (`S/review/allosaurus/form_A_review/judge/FINDINGS.md`) in one go,
   `make.py form`, check.py, then the body.
2. Whole animal at half size to the lead. Then scar on the left shin, rubbed patches on elbow, knee and inside of the thighs, plate edges of the feet.
For the rigger: groove over the heel pad at push-off, throat with the neck far down, belly fold with the thigh 55 degrees forward.

## To tell the lead at the end
- `mesh.Solid` takes the sign of the nearest place: beside a sharp edge it can be wrong. Worked around in body.Edged.
- `jaws.Mouth._parted` gives a corner like a wedge. Worked around in mouth.Rounded.
- Folds of the kit have no soft lips and look like cuts. Worked around in folds.Rolled.
- Evidence: fold_04 says "leaning back at the top", its coordinates lean the other way. fold_01 and fold_02 fall on the thigh of the finished skin,
  so they lie along its front edge; folds of armpit and chest lie behind the triceps for the same reason.
- The upright edge behind the thigh in pictures lit from the head side is the thigh's cast shadow.
