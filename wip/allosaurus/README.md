# Save point: Allosaurus fragilis (unfinished)

State of 2 January 2027, 16:30 UTC. Work goes on since 15:20 that day. These are working notes, not a part of the finished repository. Remove this folder before the next pull request.

`scratch/` keeps the paths of the scratch folder that all notes call `S`: `S/next/allosaurus.md` is `scratch/next/allosaurus.md`.

## Where each part stands
| Part | State | Read first |
| --- | --- | --- |
| Evidence | **Finished**, checked by a second reader | `scratch/evidence/allosaurus/BRIEF.md`, numbers in `evidence.json`, block `recommendation` |
| Shared kit (`tools/sculptkit/`) | **Finished** and committed (1cd1140): soft landing of a foot, half the memory for large hides, stricter check of rig boxes. The finished animals come out bit for bit the same | |
| Sculpture, form (`allosaurus_fragilis/sculpt/`) | **Finished** and committed (1f6dd50): 440,476 triangles, all sizes measured. Critics are reading a frozen copy (`scratch/next/review_form.js`, `allosaurus_points.md`); their points will be `S/review/allosaurus/form_A_review/judge/FINDINGS.md` | `scratch/build/allosaurus/HANDOFF.md`, tools in `work/` |
| Sculpture, surface | Begun: skin pattern, relief, color | `scratch/next/SCULPTOR.md`, stage B |
| Joints, weights, walk, poses | Begun, build folder `S/rig/allosaurus/` | `scratch/next/allosaurus_rigger_prompt.md` |
| Stage in Blender (dry river bed) | Begun, `S/build/allosaurus_stage/` | `scratch/next/allosaurus_stage_prompt.md` |
| Guide | Not started | `allosaurus_guide_args.py` |
| Training model in mesozoic-labs | Branch `claude/dazzling-bohr-lf7zf8`, local commits on top of the merge of main 54afeb64, not pushed yet: settings, records and tests for the corrected body are being made by `scratch/labs/allo/correct_body_2.js`, then two reviews, corrections, last check | `scratch/labs/COMMON_3.md`, `scratch/labs/allo/HANDOFF.md` |
| Playground | It lives in the website repository now (`apps/playground`), and the landscape made for this animal is live there with the Stegosaurus. Still to do: the folder `walkers/allosaurus_fragilis` and one entry in `src/data/scenes.json` | `scratch/next/allosaurus.md`, section "The playground" |
| Website | Nothing changed. The plan is part W, with a note on the rebuilt site at its head | `scratch/labs/pass2/allosaurus.md` |
| Pull requests, releases | None for this animal yet | |

## The animal in short
USNM 4734 from Felch Quarry 1, Garden Park, Colorado, the reference specimen of the species since 2023, nearly grown. 7.8 m long (6.9 to 8.0), hips 1.70 m high, about 1,230 kg (1,000 to 1,700). It walks at about 1.33 m/s. 62 of 134 compared proportions of the training model are clearly wrong, above all the legs: whole bone lengths stand there as distances between joints.
The lump on the outside of its left shin is a healed injury of this very animal. Still uncertain: how much the tail weighs, most of the tail's length, the width of the trunk, the slope of the shoulder blade. No skin of the species is known; lips and colors are chosen. 24 of 115 sources could not be opened in full.

## Next steps, in this order
1. **Training model:** finish `correct_body_2.js`. Then look at the body, push, `bash S/labs/allo/make_texts.sh BODY_COMMIT` and run the second script: pictures and records, texts, website.
2. **Sculpture:** the critics' points, paint, joints and walk, stage. Painted pictures to the owner, then a film.
3. Combine paint, joints and stage: `make.py rig`, `skin`, `blend`, `model`.
4. Playground: the walker's folder, in a trial copy first.
5. Review of joints and movement (`scratch/scripts/review-motion.js`), stage, guide (`guide.js` with `allosaurus_guide_args.py`), readers of the code and the words (`review_scripts.js`, `review_code.js`, `words.js`).
6. Release 0.3.0: rows on the front page and in `CHANGELOG.md`, last `python tools/release.py 0.3.0`. The steps are those of `scratch/notes/versioning_next_pr.md`, which was written for 0.2.0.
7. Remove this folder, then `review_pr.js`, then three pull requests in this order: mesozoic-labs, mesozoic-skins, website (with the playground). Each merge needs the owner's yes. Before the website part, look at its `main` again: it changes often, and the plan names files that may have moved.

The owner wants to see pictures as soon as they exist: clay, painted, walking.

## Setting the tools up again
If the session and its scratch folder still exist, nothing has to be set up. Otherwise:

```bash
S=/path/to/a/scratch/folder
cp -r wip/allosaurus/scratch/. "$S"/
grep -rlF /tmp/claude-0/s/175075497205/scratchpad "$S" | xargs sed -i "s|/tmp/claude-0/s/175075497205/scratchpad|$S|g"
git diff e77b5cd HEAD -- tools stegosaurus_stenops velociraptor_mongoliensis > "$S"/kit/biped.patch   # some notes name the kit's change as a patch
```
The notes also expect checkouts at `/home/user/mesozoic-skins`, `/home/user/website` and `/home/user/mesozoic-labs/proportions`, and for the skin a worktree `/home/user/mesozoic-labs/allo-skin` on the local branch `work-allosaurus-skin` (from daf4bb43). For scripts that ask for `S/kit/biped/tools`, set `KIT` to the `tools` folder of this repository.

| Environment | Holds |
| --- | --- |
| `S/venv` | Python 3.13 with bpy 5.2.6, mujoco 3.10.0, numpy 2.5.5, scipy 1.18.1, numba 0.68.1, scikit-image 0.26.0, pillow 13.0.0, zstandard 0.26.0, imageio-ffmpeg 0.8.2. Import `bpy` before `mathutils` |
| `S/labs-venv` | Python 3.12 with the packages of mesozoic-labs, mujoco 3.10.0, gymnasium 1.3.0, stable-baselines3 2.9.0, torch 2.13.0 (CPU), matplotlib 3.11.2, pytest 9.2.0, mypy 2.4.1, ruff 0.17.7 |
| `S/venvs/stego` | A Python 3.12 environment that only points to the packages of `S/labs-venv`, so that `PYTHONPATH` decides which checkout is tested |
| `S/npm` | gltfpack 1.3.0, called as `S/npm/node_modules/.bin/gltfpack` |
| `S/maps/nanaimoteuthis/pytools` | trimesh 4.10.0 in a folder of its own, for the website's 3D file |

Tried on 28 December from a copy of this folder alone, with the kit of this branch: the rough animal (`kit/biped_build/trial/form.py`, one minute, 1.33 cubic meters), its walk (`walks.py`), `adult.json` from the evidence, the trial of the training model (1,228.8 kg, hips at 1.703 m), and the drawings of feet, hands, face and the animal in three views (`evidence/allosaurus/scripts/check/pack/draw_feet.py`, `draw_head.py` and `draw_animal.py`; make the folder `evidence/allosaurus/figures` first).

## What is not here
- **Papers and figures of papers.** They were private references and must not be published. All sources with their links are in `evidence.json`. The drawings `checked_*.png` can be made again, only without the skeleton of a paper behind the side view.
- The state of the evidence before the check, builds, logs and pictures of trials.
- Pictures of the finished animals that the briefs name under `S/show` and `S/ref`. `scratch/lead/allo/finished_animals.jpg` shows all six on one sheet; for more, render the finished `.blend` files again.
- The scripts under `evidence/allosaurus/scripts` show how the numbers came about. Those that need the papers or the state before the check do not run from here.
- `verify/check_blend.py` looks for private words in a finished file; name them in the variable `PRIVATE_WORDS`.
