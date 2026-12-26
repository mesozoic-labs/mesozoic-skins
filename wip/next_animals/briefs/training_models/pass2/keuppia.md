# Keuppia levante, second pass: records, pictures, texts, website

S = /tmp/claude-0/s/175075497205/scratchpad. The body and its drawn skins are finished, reviewed and committed (first pass, `git log e9f6c797..HEAD` in the main-repository tree). Physics and drawing do not change any more. If you find a real error in them, stop that part and report it;
do not repair it on your own. Read S/labs/COMMON_2.md and S/labs/keuppia.md first, then S/maps/keuppia/MAP.md, sections 3.1 to 3.5, 4 and 6, and `S/labs/keuppia/HANDOFF.md`. Your part is named in your task.

## Part M: main repository (records, pictures, texts)

Work through the rows "must change", "nothing checks" and "merely out of date" of the map (3.1, 3.2, 3.3 "Main project") one by one. In this order:

1. **Records:** `validation.json` by its command, `arm.gif` by its command (keep 832 x 365).
2. **Pictures by script:** `render_review.py` gets the parts that are still missing (comparison old and new, anatomy, detail for the website with `--site`), after the pattern of `examples/nanaimoteuthis_haggarti/render_review.py`, and its row in `environments/shared/tests/test_media_tools.py`. `docs/media/keuppia_levante-comparison.webp`
   is replaced by what the script draws (same size, 1464 x 1274). Figures for the review go to `docs/reviews/keuppia_levante_2026_12/`. Every figure is drawn from the committed model and, for the old body, from `git archive e9f6c797`. Never put a published photograph, a drawing out of a paper, or an outline laid over one into the repository.
3. **Review:** `docs/reviews/KEUPPIA_PROPORTIONS_2026_12.md`, after `NANAIMOTEUTHIS_PROPORTIONS_2026_12.md`: what is known and what is not, what was wrong, the evidence table with ranges, labels and sources, what changed, what was decided and why (mouth in the middle of the ring, no web, no fins, flat arms), both bodies measured with one script, limits, what this breaks, what
   has not been trained, how to reproduce it, sources with links. Say which numbers were read in the papers and which are second-hand, as `evidence.json` does.
4. **Example's own texts:** `README.md`, `OPEN_WATER.md`, comments in code. **Shared texts:** `examples/shared/SWIMMING.md` (sweep by its command), `docs/KNOWN_ISSUES.md` (numbers and the open points of decision 8), `docs/MARINE_TRAINING_PLAN_2026_12.md`, `docs/reviews/CEPHALOPOD_PHYSICS_REVIEW_2026_12.md` and the hold pilots (dated notes; the old text stays),
   `docs/hardware/README.md`, `docs/README.md`.
5. **Changelog in three places** (breaking changes, migration, changed), **decision D-D90** in `docs/BEHAVIOR_RECIPES_PLAN.md`. Read what is at the end of the table: if D-D89 is not there yet because the Stegosaurus correction comes in the same pull request, write D-D90 all the same; the coordinator joins both.
6. Every test that reads documents (`test_species_names.py`, `test_species_catalog.py`, `test_documentation_links.py`, `test_landing_records.py`, `test_media_tools.py`) and every test of the model. The complete list of the map's section 5 at the end, in parts.

7. Say in the review, the README and KNOWN_ISSUES what the builder of the body found:
   - Only ONE fossil, the holotype MSNM i26320a, shows the outline of body and arms. The second, LI2011, shows arms with suckers.
   - The dry trial depends more on the friction of the deck than before: with the model's 0.5 the tip comes back within 1.7 mm, from 0.45 to 0.55 it passes, at 0.4 and 0.6 it misses the 10 mm (12.7 and 12.1 mm). The old body stayed within 10 mm from 0.3 to 0.7. Repeat these runs yourself. Nothing is hidden by the choice of the pulls: they follow from the rule for the joints.
   - At the same 0.16 N the swimmer's arm bends 17 to 20 percent less.
   - Nobody has trained on the new body. Its fingerprint refuses the old checkpoints.

Every number in a text comes from a run that you did on the committed model, or from evidence.json. Keep a list `S/labs/keuppia/numbers.md` (number, file and line, command that prints it): the reviewer uses it.

## Part W: website

Work in the website tree after part M is committed. Map 3.1 and 3.3 "Website", commands 16 to 21.

1. GLB and `modelDimensions.generated.json` together, card, turntables, `keuppia_levante-detail.webp` (by the new script), then `pull-labs-data.mjs` (GIF and JSON).
2. Texts: animal page, fossil page, aquatic models guide, summary in `animals.ts` (must still match its test), `SOURCES.md`. The pages speak to visitors who know nothing about the project: plain, short, true. What a fossil shows and what is chosen has to be clear. The website never says "now corrected" or tells the history of our mistakes at length: one sentence at most where a visitor may
   have seen the old number.
3. Tests with the new numbers and the reason; a row for the animal in the table of rebuilt animals in `specimen_models.test.mjs`.
4. `npx tsc --noEmit`, `npm test`, build and accessibility tests behind heavy.sh, then look at the built pages (home, animals, this animal's page, fossil page, aquatic guide) in pictures at 1280 and 390 px width, light and dark. The consent banner is new on this site: dismiss it before you take pictures.

## Reviews

- **numbers and texts:** take every number, unit, side, date, file name, command and claim in the changed texts (main repository and website) and compare each with a run of your own, with evidence.json, or with the source. Go through the nine points in COMMON_2.md, "What reviewers found in the texts of the last round". Follow every link. Read all texts once as a stranger: what is unclear, too
  long, boastful, or true only for somebody who followed the work?
- **website and pictures:** build the site yourself, look at every changed page at 1280 and 390 px, light and dark, play the turntables and the GIF frame by frame (contact sheets), compare pictures with the model, compare the GLB with the dimensions, check alt texts, file sizes, SOURCES.md, and that nothing else on the site changed.
- **whole change:** read `git diff e9f6c797..HEAD` completely as the maintainer: leftovers, files that nobody uses, tests that prove nothing, rows of the map that nobody touched, texts that contradict each other, generated files out of step. Run the complete test list of the map's section 5 and the lint and type checks. Would an unrelated reader find out from the changelog what breaks for them?
