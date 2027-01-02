# Allosaurus fragilis, second pass: records, pictures, texts, website

S = /tmp/claude-0/s/175075497205/scratchpad. A = environments/allosaurus_fragilis, D = docs, T = environments/shared/tests, W = S/labs/allo_map. Read `S/labs/COMMON_3.md` and `S/labs/allosaurus.md` first (its decisions hold here too), then the map `S/next/allosaurus_main_map.md`, parts 2.7, 2.8, 2.9, 3.3, 3.4, 4.1 and 5,
and `S/labs/allo/HANDOFF.md` completely. Your part is named in your task.

The body, its skin, its settings and its recordings are finished, reviewed and committed (first pass, `git log daf4bb43..HEAD` in the main-repository tree). **They do not change any more.** Do not touch a file whose content is hashed: the XML, `textures/hide.png`, the environment, `configs/**`, the generators, `proportions.py`, `solve_preloads.py`.
An edit of a comment there makes every generated file and every recording stale. If you find a real error in one of them, stop that part, describe it with its proof in your report, and go on with the rest.

## How the work is divided
| Part | Tree | Writes |
| --- | --- | --- |
| **P: pictures and records** | main repository, and the media in the website tree | `A/scripts/render_review.py`, `A/data/*`, `D/reviews/allosaurus_fragilis_2026_11/` and `…_2026_12/`, the picture links in the old review, rows in `T/test_media_tools.py` and `T/test_stage_manifest.py`, `tools/render_turntables.py`; website: film, poster, card, turntables (no 3D file: the 3D viewer has left the site) |
| **T: texts of the main repository** | main repository | the new review, `A/README.md`, notes in older documents, changelog, decision, index, plans |
| **W: website texts and tests** | website, after P and T | pages, `animals.ts`, `interpretation.ts`, `SOURCES.md`, `CHANGELOG.md`, tests, data copied from the main repository |

P and T run at the same time in the same tree: stage and commit only your own files, by name, never `git add -A`, never `git commit -a`. If a commit fails because the other one holds the lock, wait some seconds and try again.

## Part P: pictures and records

1. **`A/scripts/render_review.py`**, after `environments/velociraptor_mongoliensis/scripts/render_review.py` (parts `film`, `anatomy`, `details`, `footfalls`; `--site`). Read also the one of the Triceratops: it draws the comparison of old and new. The old body comes from `git archive daf4bb43` (or as the pattern does it). If the string `"walk"` stands in it, `T/test_stage_manifest.py` (L1111-1117) needs its entry; `T/test_media_tools.py` lists it.
2. **Figures.** Every picture under 500 kB. The names are fixed, because the texts are written at the same time:
   | File | What it shows |
   | --- | --- |
   | `D/reviews/allosaurus_fragilis_2026_12/anatomy.webp` | the previous and the revised model in profile at one scale, on one ground line, with the height of the hips and the length written beside them; the revised one from the front and above at the same scale; a scale bar |
   | `D/reviews/allosaurus_fragilis_2026_12/joints.webp` | the leg of the previous and of the revised model from the side at one scale, with the joint centers, the lines between them and the distances, beside the bones' whole lengths. It explains the error: whole bones used as distances between joints |
   | `D/reviews/allosaurus_fragilis_2026_12/footfalls.webp` | the figure of the walk's footfalls and forces, from the recorded walk |
   | `A/data/anatomical_review.jpg` | the revised model: side, front, above, head, hand, foot, in the manner of the Velociraptor's |
   | `A/data/footfalls.png` | the same walk in the form that the website copies (`scripts/pull-labs-data.mjs` names it). Below 500 kB |
   The two earlier pictures move with `git mv` to `D/reviews/allosaurus_fragilis_2026_11/`; the two links in `ALLOSAURUS_ANATOMICAL_REFERENCE.md` (L5, L33) follow. Search the repository for other links to them.
   **Look at every picture at full size (Read tool).** Text readable, nothing cut off, no picture that shows something else than its name says, light that does not swallow the dark bars of the back, no field of small dark dots of the shadow map.
3. **`A/data/reference_validation.json`**: standing 20 s, walking 30 s with `--skin-clearance`, walking 90 s, the panel of the environment (40 standing trials, course trials with seeds 0, 1, 7), all on the committed model, by the commands of the map (2.9 and 4.3). The checksum of the XML in it has to be the committed one.
4. **Website media** (tree /home/user/website; commit there): film and poster of the walk (`render_review.py film --site /home/user/website`; the address of the film stays), card and turntables (`python -m tools.render_turntables allosaurus_fragilis-anatomical --site /home/user/website`; the animal's name belongs into the tuple `wide` of that tool),
   Everything that encodes video goes behind `S/scripts/heavy.sh`.
   The website has no 3D models of the animals any more since 28 December (its pull request 14: the 3D parts moved to a site of their own, which another session looks after). So export no 3D file and no dimensions. Film, poster, card and turntables are still there.
   Play film and turntables frame by frame in contact sheets: colors as in the still pictures (the turntables once came out wrong, see `keep_ramps`), animal whole in the frame, no jump at the end of the loop.
5. Put into `S/labs/allo/pictures/numbers.md` every number that a caption or a text may need: size of the model from tip to tip, width, height; speed, stride, period, step length, share of double support, peak forces, landings, clearance of the swinging foot, slip; each with the command that prints it.

## Part T: the texts of the main repository

1. **Measure first.** Every number in a text comes from a run on the committed model or from `evidence.json`. Keep `S/labs/allo/texts/numbers.md` (number, file and line, command that prints it, or the key in evidence.json) and a script `list_numbers.py` like `S/labs/keuppia/partm/list_numbers.py`, which finds each number in its text and in its log. The reviewers use both.
   Old and new values of a pair come from one script (`W/measure_model.py`, `W/statue_panel.py`, `W/recover_panel.py`, `W/noise_panel.py`, `audit_motion`), the old ones from a clean copy of daf4bb43.
2. **The review `D/reviews/ALLOSAURUS_ADULT_PROPORTIONS_2026_12.md`**, after `VELOCIRAPTOR_ADULT_PROPORTIONS_2026_12.md` and `TRICERATOPS_ADULT_PROPORTIONS_2026_12.md`: heading and line of revisions; two paragraphs with the picture `anatomy.webp`; what was wrong (picture `joints.webp`); evidence table (value with range, basis, confidence); what could not be opened; scale and pose; what departs from the evidence on purpose;
   what changed (table old | new from one script); servos and stance; standing on the zero action; Recover and why its push was changed; the reference walk (picture `footfalls.webp`) and how it differs from tracks of living animals of this size; what has not been trained; how to reproduce it; sources with links.
   What has to be said honestly, because the evidence says so:
   - One animal sets the sizes: USNM 4734 (Gilmore 1920), nearly grown, the reference specimen of the species since 2023. Its own bones are the skull without the front of the lower jaw, most of the neck and back, the hips, both legs, the shoulder blades and the right hand. The front of the lower jaw, the ribs, most of the tail and the claws of toes II to IV are scaled from other animals.
     The outline of the flesh follows a drawing of the sister species *A. jimmadseni*. Never write "the proportions of USNM 4734" without this.
   - The earlier model used the leg of UUVP 6000 and put whole bones between the joints. Its femur of 880 mm was measured along the outer curve. A test of this repository demanded that error.
   - Uncertain: the weight of the tail, the length of the tail (3.7 to 4.85 m), the length of the femur, the width of the trunk (0.54 to 0.76 m), the slope of the shoulder blade. No skin of the species is known: skin, lips and colors are chosen. 24 of 115 sources could not be read in full (list the important ones, "among them").
   - The model stands with its legs turned back by 1.76 degrees against the pose of the evidence, and why.
   - The walk is far slower than a living animal of this size walked (tracks: about 1.33 m/s with strides of 2.0 m). Say what the figure rests on. That is a matter of motion and stays open.
   - Joint ranges: what the bones allow, what the model allows, and why the two differ.
   - Not modeled: neck, head, arms, the vertical bend of the tail, the turn of the thigh about its own axis, toes that move one by one.
   - Nobody has trained on this body. No policy was published for the old one either; saved checkpoints are refused all the same.
3. **Living texts, rewritten where they tell of the old body:** `A/README.md` (map 2.8, first row), `D/README.md` (index line for the new review; the landing rows only if the document still asks for them: decision 15), `D/NEXT_STEPS.md`, `D/BEHAVIOR_RECIPES_PLAN.md` (row of the table, window list, sentence, decision **D-D91**), `CHANGELOG.md` (one bullet under *Unreleased*, "Breaking changes to training and reporting", in the form of its neighbors), `D/KNOWN_ISSUES.md`, `D/ROADMAP.md` where it holds.
   **Dated notes** on the older reviews and investigations that name the old body (map 2.8). They are records: a note on top, their text stays. The two comments in shared code that quote this animal's numbers (map 2.7) get the new measurement, unless the file is one of those with a pinned checksum.
4. Work through the rows of 2.8 one by one and tick them off in your handoff. Then search the whole repository for the old numbers in every spelling (1.90 m, 1.9 m, 7.27, 1,482, 1482, 888, 743, 378, 0.345, 0.175, 0.35 m/s, 1.31 s, 8 cm, 9500/12500/11000/8500/4000, …). A text that still tells of the old body as if it were the present one is an error.
5. **Tests that read documents:** `test_documentation_links.py`, `test_landing_records.py`, `test_retired_species_identifiers.py`, `test_media_tools.py`, `test_species_catalog.py`, `test_schedule_budget_coherence.py`, `test_package_data.py`, and `species_catalog --check`.
6. **Pictures:** when your texts are done, look at the finished figures (part P commits them under the names above) and write alternative texts that say what they show. If one is still missing, describe it from the table above and say so in your report.
7. **DOIs:** `python3 -I S/scripts/doi_exist.py FILE...` says which do not exist. Take links from `evidence.json`, `sources`.

## Part W: the website

**READ THIS FIRST (state of 2 January 2027, website main 9b4efde, brought into /home/user/website):** the site was rebuilt again after this part was written. What is different:
- Website and 3D playground live in one repository (`README.md`, `DEPLOYMENT.md`). The playground (`apps/playground`) is another helper's part: do not touch it, nor `src/data/scenes.json`.
- Every animal now has three pages: **Animal profile**, **Fossil record** (`src/pages/animals/allosaurus_fragilis/fossils.mdx` in place of `docs/fossil-record/...`) and **Simulations** (`src/components/AnimalPage/trialReadings.ts` holds four measurements with their source and the commit that they come from, `interpretation.ts` the sentences and the walk video, `metadata.ts` the descriptions, `CatalogClip.tsx` the clip times, `ScriptedReplay`).
  All of them quote the old body of the *Allosaurus* (commit 3ee59cc, "motors in the recording"): go through every one.
- The label "physics r2, torque-motor legs" of the old film is gone once our new film is there: the new one shows the same servos that the training uses.
- `docs/models/allosaurus_fragilis/anatomical.mdx` was rewritten too. Keep its new form and change what the body changes.
- The data is pulled daily by a workflow. Our own pull must name a commit that stays reachable on main of mesozoic-labs: see how the *Velociraptor* and *Stegosaurus* pull requests did it.
- The points below still say WHAT has to change and how it should read. Where a file name below no longer exists, find its successor.


Read the website's `README.md`, "Where the data comes from" and "Versions", and look at `git log -8` first: the site got a new look on 28 December, and its 3D models and the playground have left it since (state: 299d104). The pages of the *Velociraptor*, the *Stegosaurus* and the *Triceratops* are the pattern.

1. Data: `node scripts/pull-labs-data.mjs --from /home/user/mesozoic-labs/proportions` (it copies from the committed state; `--check` compares). Look at what it changes: only this animal, or things that other people changed on main since. The commit it writes into `labs-data.json` is the last commit of our branch in the main repository. Merges there keep the commits, so it will exist on main later. If a copied file (catalog, `footfalls.png`) changes in a later round, pull again.
2. `docs/models/allosaurus_fragilis/anatomical.mdx`: the present text tells of a walk on "torque-motor legs (physics r2)", of 0.35 m/s, 17.5 cm, 6.2 cm, 54 landings, a 42 cm track. All of that is new now. Write for a visitor who does not know the project: what the model is, which animal it follows, how big it is, what the film shows, what it does not show (it walks far slower than the living animal did).
   The commands under *Usage* have to work as printed. Command ranges, window and course in the text come from the generated data or the configs.
3. `docs/fossil-record/allosaurus_fragilis.md`: keep the headings and the linked references. "Reconstructing the model" tells of USNM 4734, of what is scaled from other animals, and of the difference between a bone's length and the distance between two joints, in plain words. Say what is unknown (skin, colors). The Cleveland-Lloyd paragraph stays true: check it.
4. `src/components/AnimalPage/interpretation.ts` and `src/data/animals.ts`: check each sentence against the new body, change what is no longer true and nothing else (tests compare the length of the text). `static/img/animals/SOURCES.md`: a paragraph in the form of the *Velociraptor*'s.
5. Numbers in shared pages: `docs/training/hyperparameters.md`, `recipes.md`, `docs/api/overview.md`, `docs/intro.md` (map part 5 and `grep -rn -i allosaurus docs src`).
6. `CHANGELOG.md`, *Unreleased*, "### Changed": one line in the form of its neighbors ("The *Keuppia* has a corrected body, with new pictures and new measurements."). No new version number.
7. Tests: `tests/animal_interpretation.test.mjs`, `tests/built/linked_from_labs.test.mjs`, `tests/data_scripts.test.mjs`.
8. `npx tsc --noEmit`, `npm test`; then behind heavy.sh the build and the browser tests, as COMMON_3.md says; then look at the built pages (animals, this animal's page, model page, fossil page) at 1280 and 390 pixels, light and dark, with the cookie question dismissed.
   The pages speak to visitors. No history of our mistakes beyond one sentence where a visitor may have seen the old number.

## What reviewers found in the texts of the last two animals. Look for it in yours first
1. Two lengths compared that do not share their end points.
2. "Fails below X" where nothing below was tried. Name the whole range that was tried.
3. A size said to be measured on a figure of a paper that does not show the thing. Averages told as top speeds. The year of a paper read off its DOI.
4. The two numbers of a pair (before, after) from two different measurements. A rounded setting beside a result that belongs to the exact one. Ratios that do not follow from the printed numbers.
5. An alternative text that names another view than the picture shows.
6. A block of commands that does not run as written on a Linux machine without a screen (`MUJOCO_GL=egl`) or needs an extra that it does not name (`viz`).
7. The changelog does not name skins or geoms that are new or gone. A sentence taken over from another animal that is not true here.
8. Comments in code and tests that tell the course of the change ("lower than before") instead of the thing itself.
9. A website sentence that hides what is scaled from another animal, inferred or chosen.
10. A claim that the old body failed a test that it passed. Run it before you write it.
