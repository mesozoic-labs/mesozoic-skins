#!/bin/bash
# The whole Stegosaurus with the changed scripts, two threads and an empty cache, against its kept build.
B=/tmp/claude-0/s/175075497205/scratchpad/kit/biped_build; . $B/env.sh
rm -rf $B/full_stego $B/full_cache_stego
$B/rebuild.sh $S/kit/biped stegosaurus_stenops $B/full_stego $B/full_cache_stego form rig skin blend
K=$S/verify/rebuilds/last-stegosaurus_stenops/tree/build/stegosaurus_stenops
echo "== against the kept build"; $PY $B/compare.py $K $B/full_stego
$PY $S/steps/same_blend.py $K/animal.blend $B/full_stego/animal.blend
