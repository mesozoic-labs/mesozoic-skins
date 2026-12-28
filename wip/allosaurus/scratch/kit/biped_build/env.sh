# The conditions under which the kept builds were made: two threads, one for the linear algebra.
S=/tmp/claude-0/s/175075497205/scratchpad; B=$S/kit/biped_build
export NUMBA_NUM_THREADS=2 OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
export NUMBA_CACHE_DIR=${NUMBA_CACHE_DIR:-$B/numba}
PY=$S/venv/bin/python
