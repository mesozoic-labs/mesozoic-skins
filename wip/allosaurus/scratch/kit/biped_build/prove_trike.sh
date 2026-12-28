#!/bin/bash
# The whole Triceratops with the changed scripts, two threads and an empty cache, against its kept build.
B=/tmp/claude-0/s/175075497205/scratchpad/kit/biped_build; . $B/env.sh
rm -rf $B/full_trike $B/full_cache_trike
$B/rebuild.sh $S/kit/biped triceratops_horridus $B/full_trike $B/full_cache_trike form rig skin blend
K=$S/verify/rebuilds/trike_2/tree/build/triceratops_horridus
echo "== against the kept build"; $PY $B/compare.py $K $B/full_trike
$PY $S/steps/same_blend.py $K/animal.blend $B/full_trike/animal.blend
