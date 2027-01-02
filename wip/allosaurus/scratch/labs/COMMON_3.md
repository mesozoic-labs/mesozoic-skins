# Correcting the proportions of the Allosaurus model in the main repository: rules for everyone

S = /tmp/claude-0/s/175075497205/scratchpad

## READ FIRST: what has changed since these rules were written (2 January 2027)
- The work was paused from 28 December to 2 January. In that time main moved from daf4bb43 to **0fe7c0fd** (pull requests 835 to 862). The branch has main merged in (commit 54afeb64, no conflicts). **The base for every comparison is now 0fe7c0fd** ("main" below); the numbers of the
  old body that were measured on daf4bb43 stay valid where main did not touch the setting, and have to be measured again where it did.
- The body and its skin are already joined in the one tree /home/user/mesozoic-labs/proportions (commit 824c9565). The tree allo-skin is finished: nobody works there any more.
- What main brought that concerns this animal: Hold charges the work of the motors (`hold_work_weight = 40.0`, `hold_command_scale = 1.0`, note in `docs/TRAINING_ARTIFACT_PRESENTATION.md` "Hold effort and command authority"); the curriculum is now **Hold, Recover, Locomote, Follow Direction**
  for all staged models (`template = "standard"`); new probes and tests that name the animal or hold numbers of it (`test_quiet_hold.py`, `test_hold_stability.py`, `test_recovery_locations.py`, `test_handoff_choice.py`, `test_stage_manifest.py`, `none_stage_rollout_golden.py`, `deploy/batch/tests`);
  robustness panels (`configs/robustness_follow_v2.toml`); a probe of the places of pushes; `examples/` is gone (the swimmers live under `environments/`), so lint, format and types run over `environments/ tools/ notebook_support/ notebooks/ .github/scripts/ conftest.py`.
- The map `S/next/allosaurus_main_map.md` was made on daf4bb43. Its content is right, its line numbers may have moved, and it does not know the new files. Search the tree again for numbers of the old body.
- Still free on main: plant note 33, decision D-D91, physics 4, policy interface 5, visual 3. Look again before you write them.

## The request, in the maintainer's words
"If you find during your research that the baseline proportions are off for the Mesozoic labs anatomical models for the specified species, please update them so that they are proportionally correct based off of the
research that you find." (2026-12-23) and "Now work on Allosaurus fragilis" (2026-12-28).

Finished means: the model has the right proportions, it still does its job (stands on the zero action, walks under its scripted controller, can be trained), every file that depends on it is updated, every test and
check passes, and the texts say truthfully what changed, why, and what that breaks.

## Where you work
| part | tree | branch |
| --- | --- | --- |
| main repository: body, settings, tests, texts, pictures | /home/user/mesozoic-labs/proportions | claude/dazzling-bohr-lf7zf8 |
| main repository: the skin only (`surface.py`), until it is joined | /home/user/mesozoic-labs/allo-skin | work-allosaurus-skin |
| website | /home/user/website | claude/dazzling-bohr-lf7zf8 |

- The website (main 9b4efde of 2 January) has a new look and now holds the 3D playground too (`apps/playground`). Your task says which tree is yours. Edit only that one and your scratch folder `S/labs/allo/<your part>`. Never touch
  /home/user/mesozoic-labs/mesozoic-labs, /home/user/mesozoic-skins, S/evidence, S/kit or S/labs/allo_map (you may run the tools there: they write into their own folder or where you tell them).
- Always `cd` into your tree, `export MUJOCO_GL=egl PYTHONPATH=$PWD PYTHONDONTWRITEBYTECODE=1 TMPDIR=<your scratch>/tmp`. Python: `S/venvs/stego/bin/python` (MuJoCo 3.10.0; `python -m pytest`, `python -m mypy` there). Your python imports your tree.
  Ruff: `S/labs-venv/bin/ruff`. The ruff of S/venvs hangs.
- Website tree: `PATH=/opt/node24/bin:$PATH`. `node_modules` is a link to an installed copy: run no npm command that installs or removes packages.
- COMMIT on the branch of your tree when a part is finished and its checks pass, so that nothing is lost. Never push. Never amend, rebase or switch branches. Never commit files over 500 kB, scratch files, caches or `MUJOCO_LOG.TXT`.
  If another job works in the same tree at the same time, stage and commit only your own files by name. Message: a short plain title in the imperative, then what changed and why in a few sentences, then exactly these two lines at the end:
      Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
      Claude-Session: https://claude.ai/code/session_01Y8Bg5AFQ4HD6yJmBD94CP8
  Put no other name of a model or tool anywhere in the repository. Do not name the maintainer.
- Do not start other agents. Change nothing outside this machine.

## Read in this order
1. The brief: `S/labs/allosaurus.md`. It holds the decisions. If one proves impossible or wrong, stop, keep the last working state committed, and say so in your report instead of improvising a different animal.
2. The map: `S/next/allosaurus_main_map.md`. Where every number lives (411 checked line references), the commands with their times, the baselines, the traps, how the Velociraptor was changed. Made on the unchanged tree.
   Two warnings: its "evidence" is the state of 02:27 UTC, before the check. Where it differs from `evidence.json`, evidence.json wins. And its questions to the lead are answered in the brief.
3. The evidence: `S/evidence/allosaurus/MODEL_COMPARISON.md` completely, `BRIEF.md` for the parts you need, `evidence.json` for every table (block `recommendation.training_model_tables` holds the numbers for this model). Never use `skeleton.json`,
   `head.json`, `surface.json`, `movement.json` or `individual.json` there: they are the state before the check. "measured" = a source was opened and gives the number; "estimated" = scaled or computed; "chosen" = nothing settles it. Never raise a
   label. Take links to papers from its sources. Its figures are private references: never copy one into a repository.
4. The pattern: pull request 832, which rebuilt the Velociraptor (`git show e9f6c797 -m --first-parent --stat`; part 3 of the map sorts it), and 834. Also CONTRIBUTING.md and docs/PLANT_CONTRACT.md.
5. `S/labs/allo/HANDOFF.md`, if it exists. Add your own part at the end before you finish: what you did, measured, decided, and what the next one must know.

## Principles
- Joint centers lie inside the bones. Never use a whole bone's length as the distance between two joints.
- Change what the evidence contradicts and what must follow from it. Leave what is inside the range of the evidence and hangs on nothing.
- Measure the old and the new model with the same script. Each number in a text, comment or test comes from a run that you did or from evidence.json, never from memory.
- Never make a test weaker, skip it or delete it to get it to pass. Update a pinned number only when the new body moves it, and check that the new value makes sense. If a gate or the scripted walk fails, improve the body, the stance or the
  constants of the walk, not the bar. The one test that demands the error itself (whole bone lengths between the joints) is replaced by a better one.
- Keep all names: bodies, joints, geoms, sites, actuators, sensors, order of observations.
- Dated records (docs/investigations, older reviews, older changelog entries) stay as they are and get at most a dated note.
- **Fingerprints:** `environments/shared/tests/test_assemble_recovery_profile.py` pins sha256 values of shared files (`EDITED_SINCE_MEASUREMENT`; the map lists them in 4.1). Any edit of one of them, even of a comment, needs a dated explanation and the
  new hash there. Better not to touch them.
- Say what is not known. If nobody has trained on the new body, write that plainly. In this project a behavior is called solved only after three different seeds of the same setup have succeeded: call nothing solved here.
- Texts: plain, complete, short sentences for a reader who did not follow the work. American spelling (center, meter, gray). No slogans, no internal nicknames, no "not X but Y" constructions, no chains of dashes. Follow the look of the neighboring
  entries. Use they/them for people.

## What reviewers found in the texts of the earlier rounds. Look for these in yours
1. "Published" is only what the named paper gives. A range that only our evidence accepts is not published.
2. A value of a standing pose is not a walking pose.
3. If saved policies of the old body are refused, the model's own README has to say so, and no example may still offer to reuse one.
4. List in full what could not be opened, or say "several, among them ...".
5. "Held to the evidence" is not true of a value that a test holds to the model's own choice.
6. A start that was used to choose a constant is not a success of the test.
7. A range has to follow from its inputs. Two values that are compared use the same end points.
8. "Unchanged" is not true if a floor, a threshold or a default moved.
9. "The proportions of specimen X" is not true of a body put together from several specimens. Here: skull, spine, hips, arm and leg of USNM 4734; front of the lower jaw, ribs, most of the tail and the claws of toes II to IV scaled from other animals of the species;
   flesh drawn after the sister species A. jimmadseni.
10. Wrong numbers in commit messages cannot be corrected any more: check them before you commit.

## Checks
- Lint, format, types: `ruff check --no-cache environments/ tools/ notebook_support/ notebooks/ .github/scripts/ conftest.py`, the same list for `ruff format --check`, and
  `python -m mypy environments/ tools/ notebook_support/ .github/scripts/ conftest.py --ignore-missing-imports`.
- Tests: the ones that the map names in 2.4, 2.5 and 4.3, before and after, and at the end every test that imports the model or reads one of its files.
- Generated files in the order of 4.4 of the map (manifest with main's copy put back first, mirror map, catalog, digest snapshot), then commit, then the recordings on the clean tree in a commit of their own.
- Tools that write into the site take `--site /home/user/website`.
- The website: whoever changes something that a visitor would notice adds a line under **Unreleased** in its `CHANGELOG.md`, `### Changed`, in the tone of the entries there. No new version number, no change to `package.json`.
  Checks: `npx tsc --noEmit`, `npm test`, then behind heavy.sh `GA_MEASUREMENT_ID=G-A11YTEST npm run build` and `CI=true CHROMIUM_PATH=/opt/pw-browsers/chromium npm run test:a11y -- --grep-invert @scan`. Look at the built pages in pictures.

## Machine
- 4 cores and about 15 GB memory, shared with several other jobs. At most two processes of yours at once, `nice -n 10`, `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1`. Split long test runs into independent parts. A command may take at most 10 minutes in the
  foreground: run longer ones in the background with a log file.
- Everything above about 1.5 GB (the website build, video encoding, the full test suite with several workers) goes behind the shared lock: `S/scripts/heavy.sh COMMAND ...`.
- Write a measuring script so that it finishes in about a minute, unless a reliable answer needs longer. Skip no check to save time; if you had to skip one, say so.
- Logs, pictures and scripts of your own go to `S/labs/allo/<your part>/`. LOOK at your pictures (Read tool) before you call a shape finished.
- Never send project details to an outside service.

## Reports
Your final message goes to the coordinator, not to the maintainer. Exact and brief: what you changed (files), what you measured, what passes and fails (with commands), what you left out or could not do and why, and what the next stage must know.
