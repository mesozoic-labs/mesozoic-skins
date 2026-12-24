# What each rigger still has to be told (own notes)

## Velociraptor (ad5151533fe441bf9), with the answer to part 1
- Work on the newer form: review/velociraptor/surface_A/build/form.npz once it is frozen (17,031 feathers instead of 17,202, joints and eyes unchanged, skin typically 0.4 to 0.8 mm away from form_B). Run weights() again, look at the wing.
- Kit: write_model() has a new argument shadow (default 3). Pass shadow=6 for this small animal, or dark dots appear on the ground.
- check_bend.py now lifts the animal when a part goes below the floor, so curled toes show.
- Question about _give() for small feathers: answer after the critics.
- track (30 mm) is between the third toes, the middles of the prints lie 56 mm apart: wording for adult.json and the guide.

## Triceratops (aa89e7a97b84452ef)
- Lean, stride, sway, order of the feet: after the critics (wf_3aa4514c-b0b).
- Work on the sculptor's build C once it is frozen as review/triceratops/form_B.

## Nanaimoteuthis (ab88776a26e8ec6d8)
- Decisions after wf_fc54c0f0-746, then sculpt/nanaimoteuthis_texts_rigger.md, then part 2 with the second official build (surface_B2).

## Octopus: rig critic's findings (wf_fc54c0f0-746, third critic), my leaning before the verifier
- Names of arms and joints from the corrected training model (already in nanaimoteuthis_texts_rigger.md). Turning sense round the ring stays; guide says that sideways turns of right arms have the opposite sign in the training model, fins 55/40 here and 60/65 there.
- Web tie sets in only from 2.2 to 3.0 m: tied[here] = 3 * (1 - step(thick, *SHEET)) * step(hide.far[here], 2200, 3000) -> cures star-shaped tents inside the umbrella. YES.
- Cirri stay stiff, one row of weights each. YES. Guide: they stand too flat in the umbrella. 35 cirri through the skin at joint limits: sculptor changes the hanging rule (sent 10:21).
- One arm alone: helper function (own 1, neighbors 1/2, next 1/4) for view.py; control bones in the .blend; guide: up to 20 degrees with followers. YES.
- Marine snow: fixed boxes 8-20 mm, repeated every loop way. YES, with way of the new speed.
- _rim lift +3 degrees; flap limits -11..+20. YES.
- Larger curls: left_3 8/24/38/45 at 4/4b/4c/4d, right_3 -8/-24/-32/-37. YES (animator wants a longer curl too).
- Pitch of the fins is measured from the body axis (film: 24.6 to the body halfway down; from the path the fins would brake): contradicts the two other critics -> verifier decides.
- Constants OWN, CURLS, HEAD, factors of _rim move to adult.json movement, marked chosen.
- "A test." comment in adult.xml goes.
- Umbrella hooks: left_2 and left_4 optional 15 to 25 degrees more at 4c, 4d.
