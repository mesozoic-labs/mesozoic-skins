# Handoff: the training model of Allosaurus fragilis (paused 28 December 2026, 06:01 UTC)

S = /tmp/claude-0/s/175075497205/scratchpad. Rules: `S/labs/COMMON_3.md`. Decisions: `S/labs/allosaurus.md`. This note only says how far two parts of stage 1 had come when they were stopped. Neither had reported; the state is read from their files and records.

## Part "body" (tree /home/user/mesozoic-labs/proportions)
- Done: commit 2d63eae5, `environments/allosaurus_fragilis/scripts/proportions.py` with the joint places, the same as in `evidence.json`. Nobody reads the file yet. `build_anatomy.py`, settings and tests are unchanged.
- The old body was measured again with the tools of the map (`body/measure_all.sh TREE NAME`, results `body/logs/base_*`), and the numbers equal those of the map: doing nothing stands in 40 of 40 trials on Hold (reward 2995.27 +- 1.47) and in 15 of 40 on Recover at 0.75 of the capture velocity;
  noise 0.10 / 0.15 / 0.20: 20, 19 and 4 of 20 reach the end; reset noise 0.02: 17 of 20. Compare the new body with these.
- **Contact shapes** are the first piece of design work. Mass over volume of the shapes today, kg/m3: pelvis 639 (830 where two overlap), head 2,010, tail 3,038 and 10,696, thigh 3,326, shank 3,934, metatarsus 4,870. The trial of the evidence is no better (head 2,134, tail 3,800 and 11,080, thigh 2,526, shank 3,119, metatarsus 2,390); the neck has no shape in either.
  Wanted: 700 to 1,150 for every part, inside or at the skin. So the shapes have to follow the flesh much more closely, or be more than one per part.
- The names of today's contact shapes appear nowhere but in the animal's own generator, so shapes may be added. Contact shapes made of meshes are already in use (Triceratops 18, Compsognathus 8); contract and mirror map handle them (the mirror map compares the points of both meshes).
- `body/shapes/flesh.py` holds the flesh of the evidence as functions: 0.710 m3 for the trunk from x = -0.29 to 1.497 m, 0.331 for the tail (0.240 in front of the second tail joint, 0.091 behind it), 0.089 for the neck up to x = 2.21.
- `body/shapes/partition.py` finds the fewest convex pieces, with ends only at stations of the evidence and rings of 16 points. Within 10 mm of the flesh (`body/logs/partition.txt`):

  | part | ends of the pieces, x in m | kg/m3 |
  |---|---|---|
  | trunk | -0.29, 0.64, 1.12, 1.33, 1.497 | 747 |
  | tail, first segment | -1.787, -1.25, -0.95, -0.64, -0.29 | 1,124 |
  | tail, second segment | -4.929, -2.95, -1.787 | 1,101 |
  | neck | 1.497, 1.60, 2.07, 2.21 | 1,002 |

  Head, thighs, shanks, metatarsus and feet were not tried. Meshes or more capsules and ellipsoids: not decided.
- Next: decide the shapes, then `build_anatomy.py`, `solve_preloads.py`, `healthy_z_range`, camera, constants of the walk, `test_adult_proportions.py`, the animal's other tests.

## Part "skin" (tree /home/user/mesozoic-labs/allo-skin, branch work-allosaurus-skin at daf4bb43, nothing committed)
- The tree holds two files that are not to be committed: the trial's `build_anatomy.py` as a stand-in for the skeleton, and a copy of `proportions.py`. `surface.py` there is still the old one.
- `skin/render.py` draws fixed views of any model file; the pictures of the old model and of the trial are in `skin/pics`. `skin/head_table.py` lays the head cuts of the evidence out along lines that keep their meaning from cut to cut (edge of the roof, sides, lip or cheek edge, lower jaw, throat).
- `skin/draft_surface.py` is the beginning of the new `surface.py`, 178 lines, never run: the tables BODY (43 stations), SKULL_CUTS (33 cuts of the head) and LEG_CUTS (27). Its plan: one hide from the tail tip to the snout; legs and arms are lofts of their own that rise out of the flank through a smooth maximum, so that their rims lie in the skin of the body;
  only the left half is written down and mirrored; standard library only. Missing: every function, arms, hands, toes, claws, crests, eyes, nostrils, mouth line, texture, the test.
  In BODY the height of the widest place jumps from 1.653 to 1.495 m between x = 0.14 and 0.28 (so it stands in the evidence). The sculptor saw a ledge on the lower flank there: smooth it.

## Part "body", second builder (28 December 2026, from 14:50 UTC)
- **proportions.py, two additions, no number changed** (15:40 UTC): `LEG_SQUARENESS = 2.1` with the form of a leg cut (each quarter |a|^2.1 + |b|^2.1 = 1, as `limb_slices.section_shape` of the evidence says), and `station(x)`, the cut of the body at any x between two rows of `STATIONS`.
- **proportions.py, two numbers changed** (18:45 UTC, after the finished skin of commit 9e942cc9 was laid over the contact shapes in a scratch copy): both concern only contact shapes, `surface.py` does not read them.
  `TOES[3]` radius 0.035 -> **0.030**: toe III is 60 mm wide and 62 mm high at its claw joint in the evidence (`toes_and_fingers_flesh`), so a capsule 70 mm thick stood 15.7 mm out of its tip.
  `HEEL_PAD` half axes (0.064, 0.071, 0.040) -> **(0.060, 0.0625, 0.040)**: the flesh of the heel is 125 mm wide in the evidence; the 142 mm of the table for the model are the width of the loaded print, and that pad stood 13.3 mm out of the outer rear of the heel. Places, lengths of the toes, sole and points of support are the same.

## Part "skin", second builder (28 December 2026, finished 17:25 UTC; tree /home/user/mesozoic-labs/allo-skin, branch work-allosaurus-skin)
This part replaces the older part "skin" above.
- **Committed:** 13 commits on daf4bb43, from e5a00590 to 9e942cc9. They change two files only: `environments/allosaurus_fragilis/scripts/surface.py` (written anew) and `environments/allosaurus_fragilis/tests/test_skin.py` (new, 21 tests). `proportions.py` needed no addition from me.
  The changed `build_anatomy.py` (old stand-in for the skeleton) and the copy of `proportions.py` in that tree are not committed on purpose. Leave them out.
- **How to join, in the main tree:** `git merge work-allosaurus-skin`. Only `surface.py` conflicts, because 7b24ae03 had fitted the old skin to the new joints. Take mine whole: `git checkout --theirs environments/allosaurus_fragilis/scripts/surface.py`. Then `python -m environments.allosaurus_fragilis.scripts.build_anatomy`.
  With the skeleton of a19e37e9 this gives 471,170 bytes of XML (sha256 905287513c07...) and 221,422 bytes of `hide.png` (61543c5af584...). Both lie ready for comparison in `skin/last`. After that come the generated files in the order of 4.4 of the map.
- **Tested in a scratch copy of that joined state** (`skin/merged`, main tree at a19e37e9): test_anatomy, test_adult_proportions, test_skin and the shared test_demo_skin: 136 of 136 pass. All tests of the animal: 148 pass, 6 fail. The same six fail with the same messages without my skin, so they are open work of the body:
  three because the plant manifest is stale (test_mirror 1, test_reward_accounting 2), and three about the walk: test_locomotion_walk `..._declares_the_stride_at_half_cruise...` (0.95 against 1.0) and `..._clears_the_tracking_bars...` (speed ratio 0.958, wanted 0.99), test_walk_review `test_late_acquisition...` (2.49 s, wanted 2.6 to 2.8).
  In the skin's own tree 20 of the 21 skin tests pass. The bending test fails there only because the stand-in skeleton still has the old hip range of +-1.04.
- **The skin changes no physics.** Joined model with and without it: every field of masses, joints, motors, sensors and contact is equal. Different are only skins, materials, texture and the twelve visible shapes without contact (eyelids, eyes, pupils, nostrils, ears, sole cushions).
- **Names:** 33 skins instead of 39. Gone: `brachium`, `antebrachium`, `manus`, `gape` (each left and right). New: `l_forelimb_hide`, `r_forelimb_hide`. The roots of toes and fingers belong to the hide of leg and arm; the skins of the digits begin at the first crease. Materials `fold` and `toe` are gone, `orbit` and `sole` have new colors.
  Outside `surface.py` and the XML only `data/reference_validation.json` holds names of old skins: record it anew with `audit_motion --skin-clearance`.
- **Measured, old packaged model against new:** snout to tail tip 7.274 / 7.812 m; greatest width 0.980 / 0.733 m; hips above the ground 1.899 / 1.703 m; neck joint to snout 0.854 / 0.638 m; cuts of tail, trunk and neck within 10 mm and 5 percent 0 / 34 of 34 (farthest 7.9 mm); cuts of the leg 0 / 13 of 13 (farthest 8.1 mm).
  Lowest point of the skin standing: 3.1 / 1.0 mm above the ground. Claw of the first toe: 110.4 / 42.4 mm above it. In the steady walk (20 s, first 3 s left out) the lowest point is 6.3 / 3.9 mm below the floor. In the first 4 s after the start it is 9.5 mm; there the contact shapes themselves sink 10.5 mm (old walk 6.3 mm).
- **Contact shapes against the skin:** most lie 2 to 5 mm inside. Farthest outside: head 5.5 mm (front of the jaw), thigh 5.3, neck 4.2, second tail part 3.9, metatarsus 2.7, shin 2.4 mm, the others at most 1.8. test_skin.py allows 8. If a contact shape changes, run test_skin.py again.
- **Size:** 8,830 bytes are left up to 480,000. The wish of 450 kB is not met: the contact meshes take 35.6 kB (planned 25), the hide 203 kB, both legs 102 kB, both arms 43 kB. If the skeleton needs more, rows of the hide in the tail are a first place to save (not tried); test_skin.py shows at once if a cut suffers.
- **How sure:** no cut of the flesh is measured on a fossil. Skull, flesh, pads and the places of eye, nostril and ear are estimated; lids, lips, pupil, the size of nostril and ear, horn of the crest and claws, and all pigment are chosen. test_skin.py names the sources. Two titles of my commits (0bdb119e, ba6fb078) say "measured" where "taken from the evidence" would be right; do not copy that word into texts.
- **Known small flaws:** a crease line where the skins of digits begin; slightly angular outlines at elbow and ankle; at the far end of the hip's range a small step below the lifted thigh and a visible color edge to the flank; folds under the sole with fully bent toes; inside the bent knee short edges open from 10 to 46 mm. The flaws of the bent joints do not show in the walk, which bends them far less.
  Small dark combs in close pictures (palm, corner of the mouth, rear of the thigh) are the renderer's shadow map: they are gone with shadows off.
- **Export:** the usual 70 percent of the triangles keep crest, mouth line and eyes (tried in scratch only: 162 kB, with all triangles 190 kB).
- **Pictures** in `skin/pics`: `v12_body, v12_front, v12_head, v12_face, v12_arm, v12_hand, v12_leg, v12_foot` (last version), `b11_*` (every joint at both ends), `walk_side, walk_rear, walk_front` (one stride), `old_*` (old model).
- **Tools** in `skin`: `all.sh` builds, looks for faults, joins with the main tree in scratch and tests; `render.py`, `bend.py`, `close.py` draw; `t/oldnew.py OLD.xml NEW.xml` compares two models; `t/both.sh` runs all tests of the animal with and without the skin; `t/clearance.py TREE walk` gives the height over the floor.
