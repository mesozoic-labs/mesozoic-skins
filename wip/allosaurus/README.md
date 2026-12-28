# Save point: Allosaurus fragilis (unfinished)

Work was paused on 28 December 2026, about 06:00 UTC, at the owner's request. These are working notes, not a part of the finished repository. Remove this folder before the next pull request. The next session starts here.

`scratch/` keeps the paths of the scratch folder that all notes call `S`: `S/next/allosaurus.md` is `scratch/next/allosaurus.md`.

## Where each part stands
| Part | State | Read first |
| --- | --- | --- |
| Evidence | **Finished**, checked by a second reader, frozen on 28 December, 04:38 UTC | `scratch/evidence/allosaurus/BRIEF.md`, numbers in `evidence.json`, block `recommendation` |
| Shared kit for animals on two legs (`tools/sculptkit/`) | In this branch, commit "Give the shared kit what an animal on two legs needs". Its author's proofs passed. **The second reader's check is not finished** | `scratch/kit/biped_build/second/HANDOFF.md`, use of the kit in `scratch/next/allosaurus_kit.md` |
| Sculpture (`allosaurus_fragilis/sculpt/`) | **Only begun**: the bare core of tail, trunk, neck and head runs. Drafts of teeth and mouth have never run. No legs, arms, eyes, muscles, skin or paint | `scratch/build/allosaurus/HANDOFF.md` |
| Joints, walk, poses, stage, guide | Not started. Their briefs are ready | `scratch/next/allosaurus_rigger_prompt.md`, `allosaurus_guide_args.py` |
| Training model in mesozoic-labs | **Only begun**: the joint places stand in one new file, which nothing reads yet (branch `claude/dazzling-bohr-lf7zf8` there, commit 2d63eae5). The model itself is unchanged | `scratch/labs/allo/HANDOFF.md`, decisions in `scratch/labs/allosaurus.md` |
| Website | Nothing changed. The plan is part W | `scratch/labs/pass2/allosaurus.md` |
| Pull requests, releases | None for this animal. `main` of all three repositories is unchanged | |

## The animal in short
USNM 4734 from Felch Quarry 1, Garden Park, Colorado, the reference specimen of the species since 2023, nearly grown. 7.8 m long (6.9 to 8.0), hips 1.70 m high, about 1,230 kg (1,000 to 1,700). It walks at about 1.33 m/s. 62 of 134 compared proportions of the training model are clearly wrong, above all the legs: whole bone lengths stand there as distances between joints.
The lump on the outside of its left shin is a healed injury of this very animal. Still uncertain: how much the tail weighs, most of the tail's length, the width of the trunk, the slope of the shoulder blade. No skin of the species is known; lips and colors are chosen. 24 of 115 sources could not be opened in full.

## Next steps, in this order
1. **Kit:** finish the second reader's check (`second/HANDOFF.md`). Decide how softly a foot lands before the walk of this animal is built. Take `trial/large_quick.py` into `scales.py`.
2. **Training model**, at the same time as the sculpture: `scratch/labs/allo/correct_body.js` runs the body (skeleton, skin, joining and settings, reviews, corrections, final check). Then look at the body, push, make the second script with `bash S/labs/allo/make_texts.sh BODY_COMMIT` and run it: pictures and records, texts, website.
3. **Sculpture, stage A:** go on with the plan in the sculptor's hand-off. Two things to settle first:
   - The tip of the upper tooth pm2 lies only 1 to 2 mm above the underside of the lower jaw's skin (head x 626). That can be a fault of the evidence: the chin has to be deeper or the tooth shorter.
   - Some rows of the head are the sculptor's own and not the evidence's (lower jaw at x 656 to 625, roof at x 280 to 180). Give the reason in `adult.json` or go back to the evidence.
4. Clay pictures, then the critics: `scratch/next/review_form.js` with `allosaurus_points.md`. Freeze the form as `S/review/allosaurus/form_A/` and start the rigger on it, while the sculptor paints.
5. Review of joints and movement (`scratch/scripts/review-motion.js`), stage, guide (`guide.js` with `allosaurus_guide_args.py`), readers of the code and the words (`review_scripts.js`, `review_code.js`, `words.js`).
6. Release 0.3.0: rows on the front page and in `CHANGELOG.md`, last `python tools/release.py 0.3.0`. The steps are those of `scratch/notes/versioning_next_pr.md`, which was written for 0.2.0.
7. Remove this folder, then `review_pr.js`, then three pull requests in this order: mesozoic-labs, website, mesozoic-skins. Each merge needs the owner's yes. Before the website part, look at its `main` again: it changes often, and the plan names files that may have moved.

The owner wants to see pictures as soon as they exist: clay, painted, walking.

## Setting the tools up again
If the session of 28 December and its scratch folder still exist, nothing has to be set up: its helpers can go on where they stopped (sculptor aedb8e9f49a07477c; runs wf_4fbabe14-042 for the training model and wf_bd51fcd1-c29 for the kit). Otherwise:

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
