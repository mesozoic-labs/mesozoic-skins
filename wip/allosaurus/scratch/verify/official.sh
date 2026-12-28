#!/bin/bash
# The last build before the pull request. official.sh COMMIT TAG [new|old]
# new: the two new animals, one after the other, with all cores and nothing else on the machine, so that time and memory count.
# old: the three older animals that use the kit, with two threads like their kept builds, compared array by array.
S=/tmp/claude-0/s/175075497205/scratchpad; C=$1; TAG=$2; WHAT=${3:-new}
export PYTHONDONTWRITEBYTECODE=1 RUN=$S/scripts/roomy.sh NEED_MB=5000
unset NUMBA_NUM_THREADS OMP_NUM_THREADS
if [ "$WHAT" = new ]; then
  for pair in "keuppia_levante -" "stegosaurus_stenops $S/rig/stegosaurus/final/repository/stegosaurus_stenops"; do
    set -- $pair; O=$S/verify/rebuilds/$TAG-$1; [ "$2" = - ] && F= || F=$2
    bash $S/verify/rebuild.sh $1 $C $O $F > $O.log 2>&1; echo "$1 build ended with $?"; cat $O/times.txt
  done
else
  export NUMBA_NUM_THREADS=2 OMP_NUM_THREADS=2
  for pair in "velociraptor_mongoliensis raptor_2" "nanaimoteuthis_haggarti octopus_4" "triceratops_horridus trike_2"; do
    set -- $pair; O=$S/verify/rebuilds/$TAG-$1
    nice -n 12 bash $S/verify/rebuild.sh $1 $C $O > $O.log 2>&1; echo "$1 rebuild ended with $?"
    NEW=$O/tree/build/$1; OLD=$S/verify/rebuilds/$2/tree/build/$1
    nice -n 12 $S/venv/bin/python $S/kit/land_build/same.py $NEW $OLD 2>&1 | tail -12
    NEED_MB=3000 nice -n 12 $S/scripts/roomy.sh $S/venv/bin/python $S/steps/same_blend.py $OLD/animal.blend $NEW/animal.blend 2>&1 | tail -4
  done
fi
echo FINISHED
