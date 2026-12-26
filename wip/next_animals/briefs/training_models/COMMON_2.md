# Correcting the proportions of a main-repository model: rules for everyone (second round: Stegosaurus and Keuppia)

S = /tmp/claude-0/s/175075497205/scratchpad

## The request, in the maintainer's words
"If you find during your research that the baseline proportions are off for the Mesozoic labs anatomical models for the specified species, please update them so that they are proportionally correct based off of the
research that you find." (2026-12-23) and "Once you are done with everything, please then move on to the Stegosaurus and Keuppia" (2026-12-24).

Finished means: the model has the right proportions, it still does its job (stands, walks or swims under its scripted controllers), every file that depends on it is updated, every test and check passes, and the texts
say truthfully what changed, why, and what that breaks.

## Where you work
| animal | main-repository tree | website tree | branch in both | python | your scratch folder |
| --- | --- | --- | --- | --- | --- |
| Stegosaurus | /home/user/mesozoic-labs/stego | /home/user/website-stego | work-stegosaurus | S/venvs/stego/bin/python | S/labs/stego |
| Keuppia | /home/user/mesozoic-labs/keuppia | /home/user/website-keuppia | work-keuppia | S/venvs/keuppia/bin/python | S/labs/keuppia |

- Both main-repository trees start at **e9f6c797** (pull request 832, the correction of the first three animals, is merged), both website trees at **a821e9eb**. Edit only your own trees and scratch folder. Never touch the other
  trees, /home/user/mesozoic-labs/{mesozoic-labs,proportions}, /home/user/website, /home/user/mesozoic-skins, or S/evidence and S/maps.
- Always `cd` into your tree, `export MUJOCO_GL=egl PYTHONPATH=$PWD TMPDIR=<your scratch>/tmp`. Your python imports your tree. ruff, mypy and pytest: `S/venvs/<name>/bin/{ruff,mypy,pytest}`.
- Website tree: `PATH=/opt/node24/bin:$PATH`. `node_modules` is a link to an installed copy: run no npm command that installs or removes packages.
- COMMIT on your work branch when a stage is finished and its checks pass. Never push. Never amend, rebase or switch branches. Never commit files over 10 MB, scratch files or caches. Message: a short plain title in the
  imperative, then what changed and why in a few sentences, then exactly these two lines at the end:
      Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
      Claude-Session: https://claude.ai/code/session_01Y8Bg5AFQ4HD6yJmBD94CP8
  Put no other name of a model or tool anywhere in the repository. Do not name the maintainer.
- Do not start other agents. Change nothing outside this machine.

## Read in this order
1. Your animal's brief: `S/labs/<stegosaurus|keuppia>.md`. It holds the decisions. If one proves impossible or wrong, stop, keep the last working state committed, and say so in your report instead of improvising a different animal.
2. `S/maps/<animal>/MAP.md`: where every number lives, the commands with their times, the baselines, the traps. Made on the unchanged tree. Check a line number before you edit.
3. `S/evidence/<animal>/BRIEF.md`, `MODEL_COMPARISON.md` and `evidence.json`. "measured" = a source was opened and gives the number; "estimated" = scaled or computed; "chosen" = nothing settles it. Never raise a label. Take links to papers
   from its sources.
4. The pattern: pull request 832. `git log --stat 329b6bbd..e9f6c797 -- examples/ docs/reviews CHANGELOG.md`, above all docs/reviews/NANAIMOTEUTHIS_PROPORTIONS_2026_12.md and the change of `examples/nanaimoteuthis_haggarti/`, which is a
   free-standing example like yours. Also CONTRIBUTING.md.
5. `<your scratch>/HANDOFF.md`, if it exists. Add your own part at the end before you finish.

## Principles
- Joint centers lie inside the bones. Never use a whole bone's length as the distance between two joints.
- Change what the evidence contradicts and what must follow from it. Leave what is inside the range of the evidence and hangs on nothing.
- Measure the old and the new model with the same script. Each number in a text, comment or test comes from a run that you did or from evidence.json, never from memory.
- Never make a test weaker, skip it or delete it to get it to pass. Update a pinned number only when the new body moves it, and check that the new value makes sense. If a gate or a scripted walk or swim fails, improve the body, the stance
  or the gains, not the bar.
- Keep all names: bodies, joints, geoms, sites, actuators, sensors, order of observations.
- Dated records (docs/investigations, older reviews, older changelog entries, timeline) stay as they are.
- **Fingerprints:** `environments/shared/tests/test_assemble_recovery_profile.py` pins sha256 values of files in `EDITED_SINCE_MEASUREMENT` (environments/shared/{base_env,perturbation,episode_outcome,recovery_evaluation}.py,
  environments/shared/gait/events.py, curriculum/recovery_gate.py, scripts/calibrate_recovery.py and the Compsognathus files). Any edit of one of them, even of a comment, needs a dated explanation and the new hash there. Better not to touch them.
- Say what is not known. If nobody has trained on the new body, write that plainly. In this project a behavior is called solved only after three different seeds of the same setup have succeeded: call nothing solved here.
- Texts: plain, complete, short sentences for a reader who did not follow the work. American spelling. No slogans, no internal nicknames, no "not X but Y" constructions, no chains of dashes. Follow the look of the neighboring entries.
  Use they/them for people.

## What reviewers found in the texts of the last round. Look for these in yours
1. "Published" is only what the named paper gives. A range that only our evidence accepts is not published.
2. A value of a standing pose is not a walking pose.
3. If saved policies of the old body are refused, the model's own README has to say so, and no example may still offer to reuse one.
4. List in full what could not be opened, or say "several, among them ...".
5. "Held to the evidence" is not true of a value that a test holds to the model's own choice.
6. A start that was used to choose a constant is not a success of the test.
7. A range has to follow from its inputs. Two values that are compared use the same end points.
8. "Unchanged" is not true if a floor, a threshold or a default moved.
9. "The proportions of specimen X" is not true of a body put together from several specimens.

## Checks
- Lint, format, types: `ruff check environments/ examples/ tools/ notebook_support/ notebooks/ .github/scripts/ conftest.py`, the same list for `ruff format --check`, and
  `mypy environments/ examples/ tools/ notebook_support/ .github/scripts/ conftest.py --ignore-missing-imports`.
- Tests: the ones that your map names, before and after, and at the end every test that imports the model or reads one of its files.
- Tools that write into the site take `--site <your website tree>`: `python -m tools.render_turntables NAME --site DIR`, `python -m tools.export_specimens NAME --site DIR`. Then in the website tree
  `node scripts/pull-labs-data.mjs --from <your main-repository tree>` and commit what it changes (the coordinator runs it again from the pushed commit).
- Site: `npx tsc --noEmit`, `npm test`, then behind heavy.sh `GA_MEASUREMENT_ID=G-A11YTEST npm run build` and `CI=true CHROMIUM_PATH=/opt/pw-browsers/chromium npm run test:a11y -- --grep-invert @scan`. The browser tests always use port 4173:
  behind heavy.sh, so that only one runs at a time. Look at the built pages in pictures before you call them finished.

## Machine
- 4 cores and 13.6 GB memory, shared with several other jobs. At most two processes of yours at once, `nice -n 10`, `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1`. Split long test runs into independent parts. A command may take at most 10 minutes in the
  foreground: run longer ones in the background with a log file.
- Everything above about 1.5 GB (Blender, the website build, video encoding, the full test suite with several workers) goes behind the shared lock: `S/scripts/heavy.sh COMMAND ...`.
- Write a measuring script so that it finishes in about a minute, unless a reliable answer needs longer. Skip no check to save time; if you had to skip one, say so.
- Logs go to <your scratch>/logs, pictures to <your scratch>/look. LOOK at your pictures (Read tool) before you call a shape finished.
- Never send project details to an outside service.

## Reports
Your final message goes to the coordinator, not to the maintainer. Exact and brief: what you changed (files), what you measured, what passes and fails (with commands), what you left out or could not do and why, and what the next stage must know.
