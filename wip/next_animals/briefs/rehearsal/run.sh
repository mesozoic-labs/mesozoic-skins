#!/bin/bash
# usage: run.sh ARM_LENGTH
S=/tmp/claude-0/s/175075497205/scratchpad; M=$S/maps/keuppia; T=$S/labs/rehearsal/keuppia; P=$S/labs-venv/bin/python
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 MUJOCO_GL=egl
W=$T/tree_$1; mkdir -p $W; tar -C $T/tree -cf - . | tar -C $W -xf -
cd $W; export PYTHONPATH=$W
$P $T/apply.py $W $1
nice -n 10 $P -m examples.keuppia_levante.build | tail -2
echo "--- jet lines"; nice -n 10 $P $M/setjets.py $W --write
echo "--- edges"; nice -n 10 $P $M/edge.py $W | tail -4
echo "--- speed"; nice -n 10 $P $M/topspeed.py $W
echo "--- lifts"; nice -n 10 $P $M/tow.py $W
echo "--- dry trial"; nice -n 10 $P -m examples.keuppia_levante.validate | grep -v version
echo "--- trim"; nice -n 10 $P $M/trim.py $W | tail -14
