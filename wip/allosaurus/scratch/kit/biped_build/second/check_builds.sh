S=/tmp/claude-0/s/175075497205/scratchpad; B=$S/kit/biped_build; PY=$S/venv/bin/python; export PYTHONDONTWRITEBYTECODE=1
echo "== Stegosaurus kept against the engineer's"; $PY $B/second/same.py $S/verify/rebuilds/last-stegosaurus_stenops/tree/build/stegosaurus_stenops $B/full_stego
echo "== Triceratops kept against the engineer's"; $PY $B/second/same.py $S/verify/rebuilds/trike_2/tree/build/triceratops_horridus $B/full_trike
echo "== Triceratops, rig step, unchanged against the engineer's"; $PY $B/second/same.py $B/base_trike $B/full_trike walk.npz rig.npz bones.xml form.npz
echo "== Keuppia unchanged against the engineer's"; $PY $B/second/same.py $B/base_keuppia $B/full_keuppia
for a in "$B/base_raptor $B/full_raptor" "$S/verify/rebuilds/last-stegosaurus_stenops/tree/build/stegosaurus_stenops $B/full_stego" "$S/verify/rebuilds/trike_2/tree/build/triceratops_horridus $B/full_trike"; do set -- $a
  echo "== blend $1 $2"; $PY $S/steps/same_blend.py $1/animal.blend $2/animal.blend 2>/dev/null | tail -4; done
echo FINISHED
