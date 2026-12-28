#!/bin/bash
# test_groups.sh TREE [NAME]: tests on a changed tree: the animal's own files, then every shared file with a case of it
# (without the two that train for a few steps), in light groups one after the other.
cd /tmp/claude-0/s/175075497205/scratchpad/labs/allo_map && . ./env.sh
TREE=${1:?folder of the changed clone}; NAME=${2:-groups}   # logs/NAME_*
rm -f logs/${NAME}_own/summary.txt logs/${NAME}_done.txt logs/${NAME}_groups.txt
./own.sh $TREE ${NAME}_own > logs/${NAME}_own.out 2>&1
files=$(cut -d: -f1 logs/collect_k_allo.txt | grep test_ | grep -v "species_training")
n=0; group=""
i=0
for f in $files; do
  group="$group $f"; i=$((i+1))
  if [ $i -ge 18 ]; then n=$((n+1)); ./runk.sh $TREE ${NAME}_$n $group -k "allosaurus or Allosaurus or ALLOSAURUS" >> logs/${NAME}_groups.txt 2>&1; group=""; i=0; fi
done
[ -n "$group" ] && { n=$((n+1)); ./runk.sh $TREE ${NAME}_$n $group -k "allosaurus or Allosaurus or ALLOSAURUS" >> logs/${NAME}_groups.txt 2>&1; }
./runk.sh $TREE ${NAME}_catalog environments/shared/tests/test_species_catalog.py environments/shared/tests/test_statue_constant_freshness.py environments/shared/tests/test_mjcf_assets.py environments/shared/tests/test_gait_morphology.py environments/shared/tests/test_task_fingerprint_stage.py >> logs/${NAME}_groups.txt 2>&1
echo done > logs/${NAME}_done.txt
