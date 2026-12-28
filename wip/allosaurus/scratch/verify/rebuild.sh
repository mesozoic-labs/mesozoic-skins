#!/bin/bash
# Rebuild one animal the way its guide says, from a fresh copy that holds no finished file, and compare the result with the
# committed one, or with the one in FINISHED. rebuild.sh ANIMAL COMMIT OUT [FINISHED]        OUT must not exist yet.
# Heavy steps wait for their turn on this machine. With RUN=.../roomy.sh they only wait for enough free memory.
set -euo pipefail
S=/tmp/claude-0/s/175075497205/scratchpad; REPO=${REPO:-/home/user/mesozoic-skins}; PY=$S/venv/bin/python
A=$1 COMMIT=$2 OUT=$3 RUN=${RUN:-$S/scripts/heavy.sh}
FINISHED=${4:-$REPO/$A}
mkdir "$OUT" "$OUT/tree"
GIT_LFS_SKIP_SMUDGE=1 git -C "$REPO" archive "$COMMIT" | tar -x -C "$OUT/tree"
cd "$OUT/tree"
# The finished files go first, so that nothing can read them.
rm -rf "$A/demo_skin" "$A/adult.xml" "$A/$A.blend" "$A"/*.npz
export NUMBA_CACHE_DIR="$OUT/numba" PYTHONDONTWRITEBYTECODE=1
B=build/$A T=$OUT/times.txt
step() { echo "== $1"; "$RUN" "$PY" "$S/verify/timed.py" "$1" "$T" "${@:2}" > "$OUT/$1.log" 2>&1 || { tail -20 "$OUT/$1.log"; exit 1; }; tail -1 "$OUT/$1.log"; }
for part in form rig skin blend; do step $part "$PY" "$A/sculpt/make.py" $part "$B"; done
cp "$B/animal.blend" "$A/$A.blend"
step export "$PY" "$S/verify/export.py" "$A/$A.blend"
step model "$PY" "$A/sculpt/make.py" model "$B" "$A/demo_skin"
ls -la "$A" "$A/demo_skin"
echo "== compare"
"$RUN" "$PY" "$S/verify/compare.py" "$OUT/tree/$A" "$FINISHED" | tee "$OUT/compare.txt" || true
# A rebuild may split a few triangles in another way. What counts is how far apart the surfaces are and how their colors differ.
"$PY" "$S/verify/surfaces.py" "$OUT/tree/$A" "$FINISHED" | tee "$OUT/surfaces.txt"
cat "$T"
