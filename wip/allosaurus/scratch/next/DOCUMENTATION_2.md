# Brief for the guide of a new animal (Keuppia, Stegosaurus)

Every animal of the public repository /home/user/mesozoic-skins has a guide, `ANIMAL/sculpt/README.md`. You write the draft for a new animal, or you check or edit it. The owner asked for "Blender models of high quality that are evidence-based".
**Who reads it:** someone who opens the folder on GitHub and wants to know what they see, how sure it is, how to rebuild it and where to change something. That can be a teacher, a Blender artist, a paleontologist, somebody who wants to join the project, or the maintainer in a
year. It is the place where the claim "evidence-based" is kept or broken, so every sentence must be true.

## Where things are (S = /tmp/claude-0/s/175075497205/scratchpad)
- Pattern: the finished guides in the repository. Read two of them completely before you write: `stegosaurus_stenops/sculpt/README.md` (a large land animal) and `tyrannosaurus_rex/sculpt/README.md` (the nearest relative in build, and the pattern for the sections on evidence, assumptions and references). Same order of parts, same headings, same table heads, same tone.
- The animal: `/home/user/mesozoic-skins/ANIMAL/sculpt/`. `adult.json` holds every number with basis, confidence, range and source; the scripts are beside it, `../view.py` shows it in MuJoCo. Others are still working in this folder: only read there.
- The checked evidence: `S/evidence/<key>/BRIEF.md` and `evidence.json`. **evidence.json wins over adult.json and over everything else.** Its source list says how far each source was opened, and its statements carry `check` notes. The figures there are private working copies: never copy or publish them.
- The front page: `/home/user/mesozoic-skins/README.md` explains setup, the build steps, viewing and exporting, and has a section on versions. Do not repeat what stands there, link to `../../README.md#...` (look the headings up). The kit's guide: `tools/sculptkit/README.md`.
- What this animal's paths are (shape, pictures, movement, logs) stands in your task.

## Shape of the guide
1. `# How this <animal> was made`: who it is, how old, how big, how heavy, built on which specimens. In a few sentences what is known well and what is not. The most important uncertainty comes first and in bold, like in the finished guides.
2. `## Build it`: the commands from the root of the repository, what each step writes, how long it takes and how much memory, how many triangles. Then what one needs to know to change something: where the measurements stand, which entries are only compared with the result, how to look at a step
   (`clay.py`, `check.py`, `painted.py` with their real options: take them from the code, run `--help` where it exists), and that rebuilding overwrites hand edits.
3. A table `File | What it holds`. One line for a file or a group of files. Read the files, do not guess from names.
4. If the finished `.blend` or `view.py` offers something to play with (rings that open a web, a jaw control, named poses, cameras, a part that can be left out), a short section with the exact steps, tried by you or marked with a placeholder.
   Before the first `##` two or three lines send the reader to Evidence, Assumptions and References (see the pattern, `tyrannosaurus_rex/sculpt/README.md`).
5. `## Evidence`: first one short paragraph with the words. **Measured**: a source was opened and gives the number, or it was read off a published picture or scan with its own scale. **Estimated**: scaled, computed, taken from relatives, or known only second-hand. One sentence says that
   what no fossil decides stands further down. Then the table `Feature | This animal | Basis`, from the most important to the least. 20 to 30 rows, none of which is only a choice. Each basis names the specimen or the living animal and the study. Movement of an extinct animal is at best estimated.
6. `### Where the sources disagree`: a table `Question | What the sources say | This model`. Only the two to five that change the look or the size.
7. `### What could not be opened or checked`: what was not opened, and what rests on an abstract, a press report or somebody else's quotation.
8. `## Assumptions, and why`: two or three sentences, then a table `Assumed | Why | What would also fit`, 14 to 20 rows, what changes the look or the size most comes first. Each row starts with the thing in bold. The reason is the recorded one, never one made up afterwards. The owner asked for exactly this:
   "please cite references that you used and what are assumptions and why". The full rules stand in S/refs/BRIEF.md.
9. `## Data from others`: which numbers or files of the folder come from a scan or from published figures, by whom, under what license, and what was changed.
10. `## References`: a table `Cited as | Work`: every work that the guide, `adult.json` or a script names, with all authors, year, title, journal, volume, pages and DOI, in alphabetical order, and a note where a work was not read in full. Check it with `python3 S/refs/audit.py ANIMAL` and `python3 S/refs/shape.py GUIDE.md`.
120 to 190 lines, tables included. Lines up to 120 characters outside of tables. One sentence is never repeated in another part.

## Rules
- **Plain English**, short sentences, American spelling, "about" instead of a tilde. Explain a technical word at its first use or take a plain one. No bone names in Latin where an English one exists (thigh bone, shin bone); the Latin name may follow in brackets once.
- Units: meters and centimeters in the text, millimeters for small things, grams, kilograms and tonnes, degrees. Not more digits than the evidence carries.
- **Never turn a choice into a fact.** "Published" only for what the named work gives, never for ranges that were made here. What was measured on a living relative is an estimate for this animal. Do not write "accurate", "realistic", "exact", "scientifically correct".
- Do not write about how the work was organized: no agents, no reviews, no rounds, no earlier versions of this sculpture, no dates, no names of people other than authors, no private paths, no names of AI models.
- What is not final yet is a placeholder in double braces that says what belongs there, for example `{{BUILD_TIME}}`, `{{TRIANGLES}}`, `{{POSE_RESTING}}`. Your task says what is final. Do not invent a number to fill a gap.
- If adult.json or a comment in the code says something that evidence.json does not support, do not copy it. Put it into your list.
- Change nothing in the repository. Write only below `S/docs/<key>/`. No git commands that change anything.
- The machine is shared by many jobs: `nice -n 15`, one thread, nothing that takes more than a minute, no full builds, no pictures by Blender.
