# Save point: Stegosaurus stenops and Keuppia levante (unfinished)

These are working notes, saved because the work machine is temporary. They are not a finished part of this repository. Remove this folder before the next pull request.
In the notes, `S/` means the scratch folder of the session. `S/next` and `S/labs` are `briefs/` here, `S/evidence` is `evidence/`, `S/maps` is `maps/`.

## State on 26 December 2026, 20:15 UTC
- **Evidence:** complete for both animals and checked by a second reader. Start with `BRIEF.md`; `evidence.json` holds every number with its source and its label; `MODEL_COMPARISON.md` compares it with the training models in mesozoic-labs. For the Stegosaurus these three files replace `skeleton.json`, `surface.json` and `movement.json`, which stay as a record.
- **Shared code:** both parts are in `tools/sculptkit` on this branch. Triceratops and giant octopus came back identical with the first version. The second reader of the sea part is done and the corrections are in; the second reader of the land part is still at work. After that both animals are to be rebuilt and compared once more.
- **Sculptures:** both forms are being modeled (`keuppia_levante/`, `stegosaurus_stenops/`; not committed yet). Paint, joints, movement and guides follow.
- **Training models in mesozoic-labs:** the correction of both is under way in local copies, following `briefs/training_models/`. The website follows after that.

## Next steps
1. Finish both forms, let independent critics look at them, then paint, rig and document both animals.
2. Finish the corrections in mesozoic-labs and the website pages.
3. Open new pull requests, without this folder.

## Sources
The bone data of the Stegosaurus (`evidence/stegosaurus/standing_bones_checked.npz`) come from the surface scan of NHMUK PV R36730 by Maidment, Brassey and Barrett 2015, PLOS ONE 10(10): e0138352, CC BY 4.0. The bones were taken apart, posed anew and thinned; `BRIEF.md` lists every change. All other sources are listed in the evidence files. Pictures from papers are left out on purpose.
