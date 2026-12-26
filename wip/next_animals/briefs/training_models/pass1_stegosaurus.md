# Stegosaurus stenops, first pass: who does what

S = /tmp/claude-0/s/175075497205/scratchpad. Read S/labs/COMMON_2.md and S/labs/stegosaurus.md completely first, then what they name. This file only divides the work.

## Stage 1: skeleton, outlines, masses, walk (decisions 1 to 8, 12, 14)

1. Before you change anything, run the map's measuring scripts and the 21 checks (20 s, 60 s, rolled by +-2 degrees, friction 0.65 and 0.85) on the unchanged tree and keep the numbers in `<scratch>/baseline.json`. After your change run the same scripts again: old and new stand beside each other in one table.
2. First commit, alone: the constants for the height of the root and the place of the hips (decision 1), with both XML files byte for byte the same.
3. Then, with the ready tables of `recommendation.training_model_tables` (evidence.json; the same in MODEL_COMPARISON.md, with the lines of the code), the legs, stops, trunk, neck, head and tail outlines, joints of neck and tail, hidden bodies, masses, springs, and the constants of the walk. The coordinator's rehearsal in S/labs/rehearsal/stego (`variants.py`, `v.sh`, `out/`) shows that the legs, stops and masses work together with the walk. It is a quick patch, not the code to commit:
   one rule in one place, tables that can be compared with the evidence line by line.
4. Plates, spikes, leg skins and feet may keep their old shapes in this stage where they do not hang on your tables, but they stand on the new back and legs. Say in the report which tests fail until the second stage, if any, and leave them failing rather than touching them.
5. Look at the walk in pictures (eight moments from the side, two from the front), not only at the checks: no foot slides, no knee snaps, the trunk is level, the tail does not whip.
6. Every pinned number that moves gets its reason in the test or beside it, in one plain sentence. Physics part of `environments/shared/tests/test_stegosaurus_proportions.py`. Commit when the checks and the physics tests pass.

## Stage 2: plates, spikes, head, leg skins, feet, look (decisions 4, 9, 10, 11, 15)

1. This is what visitors of the project's website see first. Look at `S/evidence/stegosaurus/figures/checked_animal_three_views.png`, `chk_model_against_evidence.png` (blue = evidence, orange = the present model) and `chk_control_side.png`, `chk_control_top.png`, `chk_control_front.png` before you start, and again beside your own pictures.
2. The plates from the evidence's outlines and thicknesses (`training_model_tables.plates`, outlines `plate_NN_side`), each at its own place; the data file with authors, title, license and what was changed. Thin blades with rounded edges, closed, normals outward, no two alike. Spikes. Head with beak, eye and nostril where the evidence puts them. Rings of the legs, soles, hooves.
3. Colors and style of the drawing stay as they are unless the evidence contradicts them.
4. `examples/stegosaurus_stenops/render_review.py` with fixed views of old and new side by side. Render left, right, front, back, top, three-quarter, head, one plate from the front, feet from below. Look at every picture (Read tool) and write down what is wrong before you go on: holes, seams, corners in the outline of the hips, legs that look plugged in, plates that float or sink,
   plates that cut into each other or into the next body at the limits of neck and tail. Repeat until nothing is left that a visitor would notice.
5. The rest of the proportions test (outlines against the evidence, plates, spikes, feet, mirror symmetry, hidden bodies inside the hide). All tests that import the model or read its files, and `test_locomotion_courses.py` with a foot that really steps on the mound. Run the 21 checks again: masses of plates count. Commit.

## Reviews

- **proportions:** with a measuring script of your own that reads only the compiled model (MuJoCo) and the drawn skins, measure joint distances, heights, places of all joints, trunk, neck, tail and head at twenty stations, every plate (outline, length, height, thickness, place, lean), spikes, feet, mirror symmetry, volumes, masses, center of mass, load on the feet. Compare each with evidence.json and its range and with
  the decisions of the brief. Lay side, top and front outlines of the model over the bones of the scan (`S/evidence/stegosaurus/standing_bones_checked.npz`) at the same scale and look: does a bone stick out, is flesh missing or too thick? Do the texts in the code say measured, estimated and chosen as the evidence does? Run the new proportions test on the OLD body (`git show e9f6c797` into your scratch folder): it has to fail
  there for the right reasons, or it proves nothing.
- **physics:** take the acceptance points of the brief one by one, run the old model and the new one with the same commands and put the results side by side: all 21 checks over 20 and 60 s, rolled, both frictions, motors at the start and steady, feet in the air and on the ground, slides, clearance, stops of knee and elbow, sag of neck and tail, energy drift, the mound. Then disturb it: 5 percent more or less mass, the center of mass 3 cm
  forward and back, another seed or starting phase if there is one. Do springs, dampers and masses follow from the rule that the code states? Has any test, limit or threshold been made weaker, is every pinned number that moved explained and right? Is there anything in the repository that reads this model and was forgotten?
- **code and look:** read the whole change as the maintainer who has to keep it: one table in one place, no dead code, no second copy of a number, comments that are true, generator and files in step (byte for byte), lint, format, types. Then judge the look: render the model yourself from at least eight directions and close to head, plates, hips, feet and tail, standing and at eight moments of the walk, beside the old model and beside the evidence's figures.
  Would a visitor take it for a real Stegosaurus? Compare with the Triceratops of `examples/triceratops_horridus`. Is the file size and the time to load it bearable?

## Final check

ruff check, ruff format --check and mypy with the lists in the rules; every test file that the map names for this animal, every test that imports the model, `test_locomotion_courses.py`; the generator twice (byte for byte); the 21 checks over 20 s and 60 s, rolled, both frictions; the new proportions test on the old body, where it must fail. Take five proportions at random and measure them yourself. Look at the pictures from the
left, front, top, three-quarter, and at the walk at eight moments.
