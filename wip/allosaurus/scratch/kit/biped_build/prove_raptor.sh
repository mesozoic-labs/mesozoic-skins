#!/bin/bash
# The whole Velociraptor with the final scripts, two threads and an empty cache, against the unchanged scripts of today
# and against the kept build.
. /tmp/claude-0/s/175075497205/scratchpad/kit/biped_build/env.sh
rm -rf $B/full_raptor $B/full_cache_raptor
$B/rebuild.sh $B/check_tree_3 velociraptor_mongoliensis $B/full_raptor $B/full_cache_raptor form rig skin blend || exit 1
echo "== against the unchanged scripts of today"; $PY $B/compare.py $B/base_raptor $B/full_raptor
$PY $S/steps/same_blend.py $B/base_raptor/animal.blend $B/full_raptor/animal.blend 2>/dev/null | tail -5
K=$S/verify/rebuilds/raptor_2/tree/build/velociraptor_mongoliensis
echo "== against the kept build"; $PY $B/compare.py $K $B/full_raptor
$PY $S/steps/same_blend.py $K/animal.blend $B/full_raptor/animal.blend 2>/dev/null | tail -5
echo FINISHED
