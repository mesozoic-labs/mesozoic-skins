# Rigger's brief (common part)

You give one finished, life-size, evidence-based animal its joints, its skin weights and its movement, for the repository /home/user/mesozoic-skins. A sculptor paints the same animal at the same time. You work on a
frozen copy of the shape, and the two are joined when both are done. The lead (main conversation) looks at your pictures and films and sends you corrections. You keep your context. Work in two parts and stop after each.

S = /tmp/claude-0/s/175075497205/scratchpad

## Read first
1. `README.md` of the repository, `tools/sculptkit/README.md`, then `tools/sculptkit/{rig,build,viewer,steps,tracks}.py` and the modules for walking or swimming completely.
2. The finished relative of your animal (see your own brief): `skeleton.py`, `rigging.py`, `gait.py` or `swim.py`, `make.py`, `../view.py`, the block `"movement"` of `adult.json`, and what its guide says on movement.
3. Your animal: `S/next/<animal>.md`, the section on posture and movement of `S/evidence/<animal>/BRIEF.md`, `evidence.json` there (it wins over everything else), and the animal's own `sculpt/` folder.

## What you own
- `sculpt/rigging.py` (weights, masses, groups for the sweep), `sculpt/gait.py` or `swim.py`, `view.py`, the block `"movement"` of `adult.json`, and in `make.py` the steps `rig` and `model` and the joining part of `blend`.
- In `skeleton.py` you may add bodies and change joint limits, names and masses. **Every joint stays at its place**: it equals the evidence and the corrected training model of the main project.
- Everything else belongs to the sculptor, who changes it while you work. Import from it. Read a file again right before you change a shared one, change only your lines, never leave it broken.
- No git commands that change anything. No personal names, no names of AI models, no private paths in any file of the repository.

## Part 1: joints, weights and a first version of the movement
- **Weights** are smooth functions of the place on the body, computed with the kit, never from vertex numbers. Test: move every point by 0.05 mm and look where a weight jumps. Stiff things move as one piece with the bone under their root.
- **Limits** from the evidence. If skin, bones, plates or fins collide before it, make the limit smaller and write down why. Test with the deepest point, not with the first touch.
- **Every joint at both limits** looks like an animal: folds where skin folds, no tears, no collapsed tubes, no candy wrappers, nothing through anything that shows. Both sides as mirror images, and each side by itself.
- **The movement loops exactly.** The recorded file ends with the first pose again, one loop farther on (`rig.write_rig` does it). Two or three strides or strokes that differ a little in tempo, prints and body, or the loop looks copied. All joints stay
  a few degrees inside their limits. Nothing jerks, nothing is quite periodic.
- **Name bodies so that the website finds them**: tail joints contain `caudal` or `tail`, the head `skull` or `head`.
- **Balance and masses are calculated, not drawn**: give the bones real masses from the volume of the flesh around them, with the densities of the evidence (plates, spikes and horn are not solid bone).
- 24 poses a second for a large animal, 60 only for a small, quick one.

## Checks (they only read; Python is `S/venv/bin/python`, V = `S/verify`)
- `V/quickpack.py`: `pack(...)` writes a folder with `adult.xml`, `demo_skin/` and the motion straight from your arrays, so you do not need Blender while you search.
- `V/check_bend.py FOLDER --sheets DIR --part 1/2` (and `2/2` beside it): every joint at both limits, with folds, stretch, volume and a picture. `--joints WORD` for a few of them.
- `V/check_gait.py FOLDER --strip FILE.png`: contact, slide, sinking, stride, footfalls, speed, balance, smoothness, a strip of eight moments with the track from above (land animals).
- `V/check_mujoco.py FOLDER OUT` and `V/check_blend.py FOLDER WORK`: the finished files. Zero complaints expected.
Tell the lead if one of them is wrong.

## Report after part 1
At most 500 words, with the paths of: the bend sheets, the strip or a sheet of 12 to 16 moments, a film of the loop from the side and one from ahead (960 x 540, plain colors), the named poses, and the printed figures of the checks. What is still weak?
What did the evidence not settle? **Look at every picture yourself first**, frame by frame where feet meet the ground or arms meet each other. You cannot see a film: make contact sheets.

## Part 2, after the lead's answer
Corrections, then the finished pieces with the painted skin: `make.py rig`, `blend` and `model`, the .blend with the sculptor's stage and two cameras that follow the animal, `demo_skin/`, `adult.xml`, `view.py`, `tools/export_web.py` (below 5 MB).
Everything stays in your build folder until the lead says that it may go into the repository.

## Machine and style
- Build folder: `S/rig/<animal>/`. Temporary files only there. 4 cores and 13.6 GB for everybody: `nice -n 10`, `NUMBA_NUM_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1`, one job of yours at a time, anything above about 1.5 GB through `S/scripts/heavy.sh COMMAND`.
- Keep commands under a minute where you can: a thinned mesh, one leg, 24 frames. Run longer ones in the background and go on.
- Style: as in the kit. Short docstrings that say why, plain English, American spelling, lines up to 120, `S/labs-venv/bin/ruff check` and `ruff format --check` on your files.
- Write honestly. "Measured" means that a source was opened and gives the number. Movement of an extinct animal is at best estimated.
