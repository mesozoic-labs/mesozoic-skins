# Keuppia levante, second pass: records, pictures, texts, website

S = /tmp/claude-0/s/175075497205/scratchpad. The body and its drawn skins are finished, reviewed and committed (first pass, `git log e9f6c797..HEAD` in the main-repository tree). Physics and drawing do not change any more. If you find a real error in them, stop that part and report it;
do not repair it on your own. Read S/labs/COMMON_2.md and S/labs/keuppia.md first, then S/maps/keuppia/MAP.md, sections 3.1 to 3.5, 4 and 6, and `S/labs/keuppia/HANDOFF.md`. Your part is named in your task.

## Part M: main repository (records, pictures, texts)

Work through the rows "must change", "nothing checks" and "merely out of date" of the map (3.1, 3.2, 3.3 "Main project") one by one. In this order:

1. **Records:** `validation.json` by its command, `arm.gif` by its command (keep 832 x 365).
2. **Pictures by script:** `examples/keuppia_levante/render_review.py` exists since the first pass, with the parts `detail`, `comparison`, `anatomy`, `views` and its row in `environments/shared/tests/test_media_tools.py`. It has been run into scratch only. Run it for real: it replaces the hand-made `docs/media/keuppia_levante-comparison.webp`
   (1464 x 1274) and writes the review's figures to `docs/reviews/keuppia_levante_2026_12/`; the website's detail picture (`--site`) belongs to part W. Look at every picture at full size and mend the views that do not show what their caption says. Every figure is drawn from the committed model and, for the old body, from
   `git archive e9f6c797`. Never put a published photograph, a drawing out of a paper, or an outline laid over one into the repository.
   Two settings of the shared tools belong to this animal and go into this commit: `"keuppia_levante-robot": 2` in `OVERSAMPLE` of `tools/render_turntables.py` (the suckers near the tips are finer than a pixel), and `tools/export_specimens.py`: take `keuppia_` out of the line that thins to 0.56, so that the usual 0.7 applies (542 KB instead of 437; the rims of the
   large suckers look angular at 0.56). Export once into scratch with each value and look at the suckers close up before you decide; say in the comment why.
3. **Review:** `docs/reviews/KEUPPIA_PROPORTIONS_2026_12.md`, after `NANAIMOTEUTHIS_PROPORTIONS_2026_12.md`: what is known and what is not, what was wrong, the evidence table with ranges, labels and sources, what changed, what was decided and why (mouth in the middle of the ring, no web, no fins, flat arms), both bodies measured with one script, limits, what this breaks, what
   has not been trained, how to reproduce it, sources with links. Say which numbers were read in the papers and which are second-hand, as `evidence.json` does.
4. **Example's own texts:** `README.md`, `OPEN_WATER.md`, comments in code. **Shared texts:** `examples/shared/SWIMMING.md` (sweep by its command), `docs/KNOWN_ISSUES.md` (numbers and the open points of decision 8), `docs/MARINE_TRAINING_PLAN_2026_12.md`, `docs/reviews/CEPHALOPOD_PHYSICS_REVIEW_2026_12.md` and the hold pilots (dated notes; the old text stays),
   `docs/hardware/README.md`, `docs/README.md`.
5. **Changelog in three places** (breaking changes, migration, changed), **decision D-D90** in `docs/BEHAVIOR_RECIPES_PLAN.md`. Read what is at the end of the table: if D-D89 is not there yet because the Stegosaurus correction comes in the same pull request, write D-D90 all the same; the coordinator joins both.
6. Every test that reads documents (`test_species_names.py`, `test_species_catalog.py`, `test_documentation_links.py`, `test_landing_records.py`, `test_media_tools.py`) and every test of the model. The complete list of the map's section 5 at the end, in parts.

7. Say in the review, the README and KNOWN_ISSUES what the builder of the body found:
   - Only ONE fossil, the holotype MSNM i26320a, shows the outline of body and arms. The second, LI2011, shows arms with suckers.
   - The dry trial depends more on the friction of the deck than before. With the model's 0.5 the tip comes back within 1.7 mm. The new body stays within the limit of 10 mm for frictions of about 0.43 to 0.58 (and again from about 0.8), the old one from 0.285 to 0.34 and from 0.40 to 1.0; it failed in between, at 0.345 to 0.395.
     (An earlier note said "old body from 0.3 to 0.7": wrong, the steps of that run were too coarse.) Reason: the arm is lighter and shorter and the pull is larger, so friction counts (172/202)^3 = 0.62 times as much. Repeat these runs yourself, in steps of 0.01. The pulls stay as they are: they follow from the rule for the joints and were not tuned for this trial. Say so.
   - The bases of the two belly arms (pair IV) lie inside the body's ellipsoid, 1.9 percent of its volume (0.6 before): that part is counted twice in mass and drag. Small, but name it.
   - The generator needs scipy now, which is only in the test extra (`pip install -e ".[test]"`; look up the exact form in the README): name it beside the command.
   - At the same 0.16 N the swimmer's arm bends 17 to 20 percent less.
   - Nobody has trained on the new body. Its fingerprint refuses the old checkpoints.
   - The old body curled through 81 degrees on the deck, the new one through 98 (less weight, less friction). In the water, and without the deck, the angles agree with the rule.
   - The scripted push of `swim_sensitivity` carries the lighter swimmer farther (204.6 mm in five seconds, 181.6 before): that run was never a trial of station keeping.
   - The suckers stand 0.5 diameters high (the evidence prefers 0.65 and allows 0.4 to 1.0), because an arm that lies on the deck rests on its capsule and higher suckers would sink deeper. The narrowest place of the body lies near the edge of the evidence's range. Arms and mantle do not collide with each other, as before.
   Fix rounds came after these notes: the committed model and `git log` win over every number in HANDOFF.md. Measure again before you write.

Every number in a text comes from a run that you did on the committed model, or from evidence.json. Keep a list `S/labs/keuppia/numbers.md` (number, file and line, command that prints it): the reviewer uses it.

## Part W: website

Work in the website tree after part M is committed. Map 3.1 and 3.3 "Website", commands 16 to 21.

1. GLB and `modelDimensions.generated.json` together, card, turntables, `keuppia_levante-detail.webp` (by the new script), then `pull-labs-data.mjs` (GIF and JSON).
   The caption and the alternative text of the detail picture must say what it shows now: a level bar-shaped pupil, the funnel on the animal's right, two rows of suckers. Suckers in all texts: 98 in each of two rows, 196 on an arm, 4.9 mm wide at 19 mm from the mouth and 2.0 mm at 90 mm (before: 51 pairs, 4.9 and 3.3 mm). Measure them again on the committed model.
2. Texts: animal page, fossil page, aquatic models guide, summary in `animals.ts` (must still match its test), `SOURCES.md`. The pages speak to visitors who know nothing about the project: plain, short, true. What a fossil shows and what is chosen has to be clear. The website never says "now corrected" or tells the history of our mistakes at length: one sentence at most where a visitor may
   have seen the old number.
3. Tests with the new numbers and the reason; a row for the animal in the table of rebuilt animals in `specimen_models.test.mjs`.
4. `npx tsc --noEmit`, `npm test`, build and accessibility tests behind heavy.sh, then look at the built pages (home, animals, this animal's page, fossil page, aquatic guide) in pictures at 1280 and 390 px width, light and dark. The consent banner is new on this site: dismiss it before you take pictures.

## Reviews

- **numbers and texts:** take every number, unit, side, date, file name, command and claim in the changed texts (main repository and website) and compare each with a run of your own, with evidence.json, or with the source. Go through the nine points in COMMON_2.md, "What reviewers found in the texts of the last round". Follow every link. Read all texts once as a stranger: what is unclear, too
  long, boastful, or true only for somebody who followed the work?
- **website and pictures:** build the site yourself, look at every changed page at 1280 and 390 px, light and dark, play the turntables and the GIF frame by frame (contact sheets), compare pictures with the model, compare the GLB with the dimensions, check alt texts, file sizes, SOURCES.md, and that nothing else on the site changed.
- **whole change:** read `git diff e9f6c797..HEAD` completely as the maintainer: leftovers, files that nobody uses, tests that prove nothing, rows of the map that nobody touched, texts that contradict each other, generated files out of step. Run the complete test list of the map's section 5 and the lint and type checks. Would an unrelated reader find out from the changelog what breaks for them?
