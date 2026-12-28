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
