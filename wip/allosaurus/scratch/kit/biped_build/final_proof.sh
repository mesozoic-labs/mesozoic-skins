#!/bin/bash
# The last proof: a fresh clone with the patch builds the animals once more, and all of it is compared with the builds of
# the unchanged scripts.
. /tmp/claude-0/s/175075497205/scratchpad/kit/biped_build/env.sh
TREE=$B/check_tree
rm -rf $B/last_*; mkdir -p $B/last_raptor $B/last_one
$B/rebuild.sh $TREE velociraptor_mongoliensis $B/last_raptor $B/last_cache_raptor form rig skin blend || exit 1
echo "== Velociraptor, two threads: unchanged scripts today against the patch"; $PY $B/compare.py $B/base_raptor $B/last_raptor
KEPT=$S/verify/rebuilds/raptor_2/tree/build/velociraptor_mongoliensis
echo "== Velociraptor, two threads: the kept build against the patch"; $PY $B/compare.py $KEPT $B/last_raptor
echo "== the files of Blender"; $PY $S/steps/same_blend.py $B/base_raptor/animal.blend $B/last_raptor/animal.blend; $PY $S/steps/same_blend.py $KEPT/animal.blend $B/last_raptor/animal.blend
for f in form.npz rig.npz walk.npz stills.npz bones.xml; do cp $B/last_raptor/$f $B/last_one/; done
( export NUMBA_NUM_THREADS=1 OMP_NUM_THREADS=1; mkdir -p $B/last_cache_one; cd $TREE/velociraptor_mongoliensis/sculpt
  NUMBA_CACHE_DIR=$B/last_cache_one nice -n 10 $S/scripts/heavy.sh python3 $B/timed.py last_one/skin $PY make.py skin $B/last_one > $B/last_one/skin.log 2>&1 || tail -5 $B/last_one/skin.log )
echo "== Velociraptor, one thread: unchanged scripts against the patch"; $PY $B/compare.py $B/one_old $B/last_one
for a in trike:triceratops_horridus stego:stegosaurus_stenops; do
  s=${a%%:*}; n=${a##*:}; mkdir -p $B/last_$s; cp $B/base_$s/form.npz $B/last_$s/
  $B/rebuild.sh $TREE $n $B/last_$s $B/last_cache_$s rig
  echo "== $n, rig step: unchanged scripts against the patch"; $PY $B/compare.py $B/base_$s $B/last_$s rig.npz walk.npz bones.xml
  diff <(sed 's/^ *[0-9]* s  //' $B/base_$s/rig.log) <(sed 's/^ *[0-9]* s  //' $B/last_$s/rig.log) && echo "the same words"
done
tail -12 $B/times.log
echo FINISHED
