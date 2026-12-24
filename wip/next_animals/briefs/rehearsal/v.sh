#!/bin/bash
S=/tmp/claude-0/s/175075497205/scratchpad; T=$S/labs/rehearsal/stego
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MUJOCO_GL=egl TMPDIR=$T/tmp PYTHONPATH=$T/tree
cd $T/tree && nice -n 12 $S/labs-venv/bin/python $T/variants.py "$@"
