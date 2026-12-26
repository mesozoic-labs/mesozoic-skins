# Stegosaurus stenops, second pass: records, pictures, texts, website

S = /tmp/claude-0/s/175075497205/scratchpad. The body, its plates and skins and its walk are finished, reviewed and committed (first pass, `git log e9f6c797..HEAD` in the main-repository tree). Physics and drawing do not change any more. If you find a real error in them, stop that part and report it;
do not repair it on your own. Read S/labs/COMMON_2.md and S/labs/stegosaurus.md first, then S/maps/stegosaurus/MAP.md, sections 3, 4, 6 and 7.8, and `S/labs/stego/HANDOFF.md`. Your part is named in your task.

## Part M: main repository (records, pictures, texts)

Work through the rows of the map's sections 3.1 and 3.2 "Main repository" one by one. In this order:

1. **Records:** `validation.json` by its command (60 s walk).
2. **Pictures by script:** `examples/stegosaurus_stenops/render_review.py` gets the parts that are still missing (old and new side by side, front, top, plates and spikes, the figure of the gait that replaces `gait.png`, film and poster with the ffmpeg settings of map 4), after the pattern of `examples/triceratops_horridus/render_review.py`, and its row in
   `environments/shared/tests/test_media_tools.py`. `anatomy.jpg` by its command, with camera places that fit the new body. Figures for the review go to `docs/reviews/stegosaurus_stenops_2026_12/`. The old body comes from `git archive e9f6c797`. The surface scan behind the evidence is CC BY 4.0 (Maidment, Brassey and Barrett 2015): outlines from it may be shown with authors, title,
   license and what was changed. Never put a photograph or a figure out of a paper into the repository.
3. **Review:** `docs/reviews/STEGOSAURUS_PROPORTIONS_2026_12.md`, after `NANAIMOTEUTHIS_PROPORTIONS_2026_12.md` and `TRICERATOPS_ADULT_PROPORTIONS_2026_12.md`: which individual, what is bone, what is replica, what is estimated, what was wrong (above all: whole bones used as distances between joints), the evidence table with ranges, labels and sources, what changed, what was decided and why (weight,
   feet straight ahead, walk kept, side of the plates, plate 14), both bodies measured with one script, limits, what this breaks, how to reproduce it, sources with links. Say which numbers were read in the papers and which are second-hand, as `evidence.json` does. The weight on the hind feet (old text: four fifths) came from an older model of a mount that was put together from casts of several animals, with the plates of this one (Mallison 2014: 82 percent with, 79 without plates; its author calls the trunk undersized);
   for this skeleton 61 to 70 percent follow from Dempsey et al. 2025. Eighteen plates were found: the count of 19 and number 14 are chosen. The tail limits, the lean and the side of the plates are chosen too.
   `S/evidence/stegosaurus/MODEL_COMPARISON.md`, section "Texts and tests that repeat the old numbers", lists places with file and line; section "Open points, not proportions" says what the review has to name honestly. Count once more yourself: there may be others.
4. **Example's own texts:** `README.md` (every table: "Humerus / radius" and "Femur / tibia" become joint distances with the bones beside them), comments in `axial.py` and `limbs.py`. `docs/README.md` gets a row.
5. **Changelog in three places** (breaking changes, migration, changed; correct "all five" at the sentence about earlier pictures on the site), **decision D-D89** in `docs/BEHAVIOR_RECIPES_PLAN.md`.
6. Every test that reads documents (`test_species_names.py`, `test_species_catalog.py`, `test_documentation_links.py`, `test_landing_records.py`, `test_media_tools.py`), every test of the model and `test_locomotion_courses.py`. The complete list of the map's section 5 at the end, in parts.

Every number in a text comes from a run that you did on the committed model, or from evidence.json. Keep a list `S/labs/stego/numbers.md` (number, file and line, command that prints it): the reviewer uses it.

## Part W: website

Work in the website tree after part M is committed. Map 3.1 and 3.2 "Website", commands 14 to 20.

1. GLB and `modelDimensions.generated.json` together, card (`render_wide_card`, or the tool with the name added), turntables, film of the walk and its poster.
2. Texts: animal page, fossil page (keep the heading "Reconstructing the model" and linked references), `SOURCES.md`. The pages speak to visitors who know nothing about the project: plain, short, true. What the skeleton shows and what is chosen has to be clear. The website never tells the history of our mistakes at length: one sentence at most where a visitor may have seen the old number.
3. Tests with the new numbers and the reason; a row for the animal in the table of rebuilt animals in `specimen_models.test.mjs`. Run `pull-labs-data.mjs`.
4. `npx tsc --noEmit`, `npm test`, build and accessibility tests behind heavy.sh, then look at the built pages (home, animals, this animal's page, fossil page) in pictures at 1280 and 390 px width, light and dark. The consent banner is new on this site: dismiss it before you take pictures.

## Reviews

- **numbers and texts:** take every number, unit, side, date, file name, command and claim in the changed texts (main repository and website) and compare each with a run of your own, with evidence.json, or with the source. Go through the nine points in COMMON_2.md, "What reviewers found in the texts of the last round". Follow every link. Read all texts once as a stranger: what is unclear, too
  long, boastful, or true only for somebody who followed the work?
- **website and pictures:** build the site yourself, look at every changed page at 1280 and 390 px, light and dark, play the film and the turntables frame by frame (contact sheets), compare pictures with the model, compare the GLB with the dimensions, check alt texts, file sizes, SOURCES.md, and that nothing else on the site changed.
- **whole change:** read `git diff e9f6c797..HEAD` completely as the maintainer: leftovers, files that nobody uses, tests that prove nothing, rows of the map that nobody touched, texts that contradict each other, generated files out of step. Run the complete test list of the map's section 5 and the lint and type checks. Would an unrelated reader find out from the changelog what breaks for them?
