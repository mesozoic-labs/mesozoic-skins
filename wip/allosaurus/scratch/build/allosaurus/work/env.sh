export S=/tmp/claude-0/s/175075497205/scratchpad
export B=$S/build/allosaurus W=$S/build/allosaurus/work A=/home/user/mesozoic-skins/allosaurus_fragilis/sculpt
export NUMBA_NUM_THREADS=2 OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 NUMBA_CACHE_DIR=$B/cache PYTHONDONTWRITEBYTECODE=1
py() { nice -n 10 $S/venv/bin/python "$@"; }
