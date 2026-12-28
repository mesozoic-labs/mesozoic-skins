# Allosaurus, stage A (form): where it stands

Files: `allosaurus_fragilis/sculpt/` (A). Working scripts, pictures and kept meshes: `S/build/allosaurus/work/` (W). `source W/env.sh`, then `py`.
`adult.json` is made by `W/adult_make.py` (with `tables.py` = numbers out of evidence.json, `forms.py` = muscles, `face_forms.py` = head,
`fold_forms.py` = webs, lump on the shin, folds, joints of hand and foot, `rig_forms.py` = joints, `docs.py` = basis, confidence, sources). Never edit it by hand.

## Done
- The whole animal stands: body, muscles, limbs, hands, feet, claws, head with crests, eyes, mouth with teeth and tongue, folds, lump on the left shin.
- The four spots of the lead (rings of the neck, front end of the tail muscle, web flank-knee, armpit) are mended and seen from 8 m (pics/w7.png).
- Gullet slopes down to the seam: 0 tunnels, 6 crossings left at ROUGH 0.3 (kept/head6.npz), now ROUGH 0.25.
- Claws of the fingers 17, 14, 10 mm wide halfway (lead's correction of the kit's formula).
- check.py runs on a finished mesh; make.py and clay.py (`sheet`) are written, not run yet.

## How to look
`W/r.sh REGION OUT.png view ... --size 760x500` (adult.json + clay). Regions and views: animal.REGIONS, clay.VIEWS.
`W/big.sh OUT.npz` finished meshes of the whole animal (heavy.sh, 5 to 10 minutes); `W/final.py OUT.npz head` only the head (2 minutes).
`py $A/check.py FORM.npz --cuts`; `W/where.py`, `W/genus.py`, `W/gullet.py` crossings, tunnels, cuts of the lining; `W/rake.py MESH.npz OUT.png 34,12` from 8 m.
`W/rigged.py FORM RIG`, `W/bends.py FORM RIG OUT jaw neck tail arm leg`, `W/strides.py FORM RIG OUT` (walk): trial weights and pictures.

## Next
1. kept/whole3.npz: count.py (450,000 at most), check.py, pictures of all regions, mend what is weak.
2. Move it: bends, eight moments of the walk, knee against the keel (knee may go 20 mm out).
3. make.py end to end, clay_sheet.png, picture with bones, bends sheet; ruff format, CODE_LESSONS, 18 common mistakes. Report.

## To tell the lead at the end
- `mesh.Solid` takes the sign of the nearest place: beside a sharp edge it can be wrong. Worked around in body.Skin.
- `jaws.Mouth._parted` gives a corner like a wedge. Worked around in mouth.Rounded.
- Folds of the kit have no soft lips and look like cuts. Worked around in folds.Rolled.
- Evidence: fold_04 says "leaning back at the top", its coordinates lean the other way. fold_01 and fold_02 fall on the thigh of the finished skin,
  so they lie along its front edge; folds of armpit and chest lie behind the triceps for the same reason.
- The upright edge behind the thigh in pictures lit from the head side is the thigh's cast shadow.
