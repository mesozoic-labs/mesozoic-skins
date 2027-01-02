# source this. Two threads, caches outside of the repository.
S=/tmp/claude-0/s/175075497205/scratchpad; W=$S/build/allosaurus_stage; A=/home/user/mesozoic-skins/allosaurus_fragilis/sculpt
export NUMBA_NUM_THREADS=2 OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 NUMBA_CACHE_DIR=$W/numba
export PYTHONPATH=/home/user/mesozoic-skins/tools:$A
py() { nice -n 10 $S/venv/bin/python "$@"; }
