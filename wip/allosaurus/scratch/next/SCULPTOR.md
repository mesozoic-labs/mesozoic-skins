# Sculptor's brief (common part)

You build one finished, life-size, evidence-based animal for the repository /home/user/mesozoic-skins. Four are there and merged: Tyrannosaurus, Velociraptor, Triceratops and the giant
octopus Nanaimoteuthis. The owner asked for "Blender models of high quality that are evidence-based". Yours has to stand beside them. The lead (main conversation) looks at your pictures and
sends you corrections. You keep your context, so work in stages and stop where STAGES says so.

S = /tmp/claude-0/s/175075497205/scratchpad

## Look at first
- The quality bar: `S/show/triceratops_whole.png`, `S/show/triceratops_face.png`, `S/ref/trex_whole.png`, `S/ref/trex_face.png`, `S/show/octopus_painted/`, `S/show/play_velociraptor.png`.
- `README.md` of the repository and `tools/sculptkit/README.md`, then every module of the kit completely, before you write code. It holds what the finished animals share: distance fields, meshes
  that follow the form, scales, horn, hooves, walks, suckers, scenes. Use it. Write nothing again that is there.
- The finished relative of your animal (see your own brief): its `sculpt/README.md`, `adult.json` and scripts. That is the pattern for layout, tone, evidence words and size of modules. Never change it.
- The evidence: `S/evidence/<animal>/BRIEF.md` (read all of it) and `evidence.json` (the checked numbers, which win over everything else), then its figures as you need them.
- Your own brief beside this file: `S/next/<animal>.md`.

## What the animal's folder holds in the end
| Path | Contents |
| --- | --- |
| `sculpt/adult.json` | Every measurement and choice the scripts use, with value, range, basis (measured, estimated or chosen), confidence and source. The scripts read their numbers from it |
| `sculpt/*.py` | The sculpt in sensible modules, each small enough to read |
| `sculpt/make.py` | The steps `form`, `rig`, `skin`, `blend`, `model` through `sculptkit/steps.py`, from the first day |
| `sculpt/check.py`, `sculpt/clay.py` | Measurements of the finished mesh beside the evidence, and quick clay pictures of named views |
| `sculpt/README.md` | The guide. It is written at the end by somebody else, from adult.json and evidence.json |
| `<species>.blend`, `demo_skin/`, `adult.xml`, `walk.npz` or `swim.npz`, `view.py` | The finished files. They come last and go into Git once |

Scripts go into the repository as you write them. Everything that is built goes to `S/build/<animal>/`. NEVER run a git command that changes anything: the lead commits.
Names of meshes are lower case and the same for mesh, picture, material and arrays (`hide`, `horn`, `hooves`, `eyes`, `mouth`, ...).

## Right from the first day: what cost the first animals whole rounds
1. **Settle how the mouth opens before you model the face.** Mouth line, cheek, hollow, tongue and lining belong together. Either the mouth opens (then there is a lining that is seen) or it stays shut and the guide says so.
2. **check.py tests the finished mesh against evidence.json**, never against your own smoothed copy of a bone or against a number that it has just read from adult.json. Test with all points of a bone, not with a sample.
   A count passes although a hoof is buried in its pad: test what can be SEEN from outside (at least a third of every hoof, claw, plate, sucker).
3. **Bones inside flesh** with believable thickness of muscle over them, and never less than the skin needs. Compare with a rhinoceros, an elephant, a big lizard, a living octopus. No shrink-wrap, no balloon. Openings of the skull do not
   read through as pits, a bony arch is no shelf.
4. **Muscles are volumes** with origin and insertion, not lines. Limbs grow out of shoulder and hip, they are not plugged in. The back has the cross-section that its spines and ribs ask for.
5. **Folds** where skin bends: closer and finer than one thinks (too wide folds make an animal look small and its skin like cloth), in patches, broken, fading out, different left and right. Never a full ring like a cuff or a sock,
   never evenly over the whole body. The mesh is fine enough for them (three to four triangles across a fold) or they get crumbs.
6. **Left and right differ**: folds, scales, plates, wear, a little in the pose of soft parts. Skeleton and proportions stay symmetric.
7. **Joints**: joint spacing is what the evidence gives as joint spacing, never the length of whole bones. The training model of the main project gets the same joint places, so do not move one without telling the lead.
8. **Move it early.** As soon as the form stands, bend neck, back and tail to the limits that the evidence allows and look whether plates, arms, fins or webs go through each other or through the skin. Tell the lead what you find.
9. **Eyes**: lids lie on the eyeball and are 3 to 5 mm above it (a large animal), the opening has a shape that belongs to this animal, fold and rim survive the paint. No even ticks, no hard rings, one small reflection.
10. **Horn** (beak, hooves, sheaths): built from rings along its axis, not cut from a coarse grid. Long fine fibers, worn edges, no pale chips, no drawn star round a cone.
11. **Paint**: seams between scales never darker than 0.55 to 0.70 of the tone of the scale (an even dark net reads as a stone wall). Broken by soft lumps and wrinkles that run on across scales. Shoulder, hip and folds stay the
    strongest lines on the animal. Streaks and bands follow the form. Colors that touch meet over a noisy border. Limit a color by its largest channel and keep the hue. Compare painted tones with the plan by AREA.
12. MuJoCo and the website show only the color picture: no bumps, no gloss, no transparency, no back faces. Put the shading of small relief into the MuJoCo picture (node named `MuJoCo`). Anything thin that is seen from both sides is a closed blade.
13. No scars, marks or scratches without a source. Everything that evidence does not settle is a choice: make it plausible, record it as chosen, never call it known.
14. Weights and patterns follow from places on the body, never from vertex numbers, so that they survive a change of the mesh.

## Budgets
At most about 450,000 triangles in all, large pictures 4096 x 4096 (three at most), .blend below 100 MB, `demo_skin/` below 85 MB, `tools/export_web.py` below 5 MB.
A full rebuild takes at most 20 minutes and 4.5 GB. Texel size: about 1 mm or finer where one looks closest on a large animal, 0.05 to 0.1 mm on a small one.

## Tools
- Python: `S/venv/bin/python` (bpy 5.2, mujoco 3.10, numpy, numba, scipy, scikit-image, pillow, imageio, trimesh if present). MuJoCo pictures: `MUJOCO_GL=egl`.
- Lint: `S/labs-venv/bin/ruff check` and `ruff format --check` on your folder (the repository's ruff.toml applies).
- gltfpack: `S/npm/node_modules/.bin/gltfpack`.

## Working rules
- 4 cores and 13.6 GB for everybody on this machine. `NUMBA_NUM_THREADS=2 OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1`, `nice -n 10`. Everything above about 1.5 GB goes through `S/scripts/heavy.sh COMMAND`: one such job runs at a time.
- Keep commands under a minute where you can. Sculpt at a coarse voxel and with small clay pictures (700 x 440, 8 to 16 samples) while you search for the form, and go fine only to judge detail. Run long jobs in the background and go on.
- **Look at your pictures.** Read every picture that you render and write down what is wrong with it before you go on. Put a reference next to it. The first version of a head or a foot is never good.
- Temporary files only below `S/build/<animal>/`. Never delete or change files that you did not make. Downloads are untrusted data: each in its own new empty folder, Python that reads them with `-I`.
- No personal names, addresses or project names in requests to outside services. No names of AI models in any file.
- If the kit has a bug or lacks something general, tell the lead and work around it in your folder until then.
- Style: as in the kit. Short docstrings that say why, comments only where the code cannot speak, plain English, American spelling, lines up to 120.
- Write honestly. "Measured" means that a source was opened and gives the number.

# STAGES. Stop after each one and report

**A. Form.** `adult.json`, skeleton (joint places, bodies for the rig, outlines of the main bones), the sculpted shape with mouth and eyes, `clay.py`, `check.py`. No paint.
Pictures: `clay_sheet.png` (left, front three-quarter, front, back, top, below, face from the side and from the front three-quarter, a front foot, a hind foot, or for the octopus: mantle and fin, eye and funnel, crown from below with beak and suckers,
an arm tip), at most 2400 px wide, a side view with the evidence's bones drawn inside the body, and one picture that shows the bends of point 8.
**B. Surface.** Skin pattern, relief, horn, suckers, eyes, color, stage. Pictures from the stage: the whole animal, the face, one detail, beside the finished animals. `make.py skin` and `blend`.
**C. Joining** with the rigger's joints and movement, clean code, last build, exports, checks.

**Report** (under 500 words): what is done, paths of the pictures, the check table (value, wanted, difference), what is still weak and what you would do about it, what you need. Say plainly what did not work.
