#!/bin/bash
S=/tmp/claude-0/s/175075497205/scratchpad; M=$S/maps/keuppia; T=$S/labs/rehearsal/keuppia; P=$S/labs-venv/bin/python
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 MUJOCO_GL=egl
W=$T/tree; cd $W; export PYTHONPATH=$W
echo "--- speed"; nice -n 10 $P $M/topspeed.py $W
echo "--- dry trial"; nice -n 10 $P -m examples.keuppia_levante.validate | grep -v version
echo "--- trim"; nice -n 10 $P $M/trim.py $W | head -12
