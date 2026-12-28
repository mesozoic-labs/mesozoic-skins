#!/bin/bash
# The form of the small octopus, the only step that calls a changed module (mesh): unchanged scripts against the final ones.
. /tmp/claude-0/s/175075497205/scratchpad/kit/biped_build/env.sh
rm -rf $B/base_keuppia $B/full_keuppia $B/base_cache_k $B/full_cache_k
$B/rebuild.sh $B/base_tree keuppia_levante $B/base_keuppia $B/base_cache_k form &
$B/rebuild.sh $B/check_tree_3 keuppia_levante $B/full_keuppia $B/full_cache_k form &
wait
echo "== unchanged scripts against the final ones"; $PY $B/compare.py $B/base_keuppia $B/full_keuppia
diff <(sed 's/^ *[0-9]* s  //' $B/base_keuppia/form.log) <(sed 's/^ *[0-9]* s  //' $B/full_keuppia/form.log) && echo "the same words"
echo FINISHED
