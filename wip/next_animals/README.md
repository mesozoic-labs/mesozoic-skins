# Save point: Stegosaurus stenops and Keuppia levante (unfinished)

Work on the next two animals was paused on 24 December 2026. These are working notes, not a finished part of this repository. Remove this folder before the next pull request.
In the notes, `S/` means the scratch folder of the session. `S/next` and `S/labs` are `briefs/` here, `S/evidence` is `evidence/`, `S/maps` is `maps/`, `S/kit` is `kit/`.

## State
- **Evidence, Keuppia:** collected and checked by a second reader. `BRIEF.md`, `evidence.json` and `MODEL_COMPARISON.md` are written; only the reader's last look over the files is missing.
- **Evidence, Stegosaurus:** collected (`skeleton.json`, `surface.json`, `movement.json`). The second reader had not finished: no `BRIEF.md`, `evidence.json` or `MODEL_COMPARISON.md` yet. Found so far: the tail bends less than `movement.json` says, and a paper of 1998 shows the throat ossicles in place.
- **Shared code:** `kit/sea.patch` is complete and gave the giant octopus back bit for bit; its second reader had not finished. `kit/land.patch` is the working state for the Triceratops; its last full build had not been compared. Both apply to b435fa0. Expect a conflict in `tools/sculptkit/README.md`.
- **Plans:** `briefs/keuppia.md` and `briefs/stegosaurus.md` (sculptures), `briefs/training_models/` (corrections in mesozoic-labs). Trials on scratch copies passed for both training models; the settings are in the plans.
- Nothing has been sculpted yet, and nothing in mesozoic-labs or the website has been changed for these two animals.

## Next steps
1. Finish the check of the Stegosaurus evidence, then bring its two plans in line with it.
2. Finish both patches and apply them. In `tools/sculptkit/swimming.py`, let `snow` accept a negative way: `low[0], high[0] = min(0, way), max(0, way)`. Rebuild both animals and compare.
3. Correct the two training models, then sculpt, paint, rig and document both animals. Open new pull requests.

## Sources
The bone data of the Stegosaurus (`evidence/stegosaurus/standing_bones_*.npz`) come from the surface scan of NHMUK PV R36730 by Maidment, Brassey and Barrett 2015, PLOS ONE 10(10): e0138352, CC BY 4.0. The bones were posed anew. All other sources are listed in the evidence files. Pictures from papers are left out on purpose.
