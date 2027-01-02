# Allosaurus, stage A (form): where it stands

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
- Not done: CODE_LESSONS.md point by point, and no range of adult.json was built at both ends.

## How to look
`W/r.sh REGION OUT.png view ... --size 760x500` (adult.json + clay). Regions and views: animal.REGIONS, clay.VIEWS.
`W/big.sh OUT.npz` finished meshes of the whole animal (heavy.sh, 5 to 10 minutes); `W/final.py OUT.npz head` only the head (2 minutes).
`py $A/check.py FORM.npz --cuts`; `W/where.py`, `W/genus.py`, `W/gullet.py` crossings, tunnels, cuts of the lining; `W/rake.py MESH.npz OUT.png 34,12` from 8 m.
`W/rigged.py FORM RIG`, `W/bends.py FORM RIG OUT jaw neck tail arm leg`, `W/strides.py FORM RIG OUT` (walk): trial weights and pictures.

## Next
1. The critics' points on the form.
2. Stage B: scales, relief with the fine wrinkles (front of the knee, root of the tail), paint.
For the rigger: groove over the heel pad at push-off, throat with the neck far down, belly fold with the thigh 55 degrees forward.

## To tell the lead at the end
- `mesh.Solid` takes the sign of the nearest place: beside a sharp edge it can be wrong. Worked around in body.Skin.
- `jaws.Mouth._parted` gives a corner like a wedge. Worked around in mouth.Rounded.
- Folds of the kit have no soft lips and look like cuts. Worked around in folds.Rolled.
- Evidence: fold_04 says "leaning back at the top", its coordinates lean the other way. fold_01 and fold_02 fall on the thigh of the finished skin,
  so they lie along its front edge; folds of armpit and chest lie behind the triceps for the same reason.
- The upright edge behind the thigh in pictures lit from the head side is the thigh's cast shadow.
