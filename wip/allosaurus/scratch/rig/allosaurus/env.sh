# source env.sh: two threads, own caches, no compiled files left in the repository.
S=/tmp/claude-0/s/175075497205/scratchpad; R=$S/rig/allosaurus; D=$R/dev/allosaurus_fragilis/sculpt; V=$S/verify
export NUMBA_NUM_THREADS=2 OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MUJOCO_GL=egl PYTHONDONTWRITEBYTECODE=1 NUMBA_CACHE_DIR=$R/numba
py() { nice -n 10 $S/venv/bin/python "$@"; }
