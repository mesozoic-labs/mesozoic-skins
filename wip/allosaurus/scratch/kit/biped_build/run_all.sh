#!/bin/bash
# Every script of the note once more, with the checked evidence. Logs in runs/.
S=/tmp/claude-0/s/175075497205/scratchpad; B=$S/kit/biped_build; T=$B/trial; C=$S/kit/biped; cd $T
export KIT=$C/tools PYTHONPATH=$C/tools:. OPENBLAS_NUM_THREADS=1 NUMBA_NUM_THREADS=2 OMP_NUM_THREADS=2 NUMBA_CACHE_DIR=$B/numba_free PYTHONDONTWRITEBYTECODE=1
P=$S/venv/bin/python; mkdir -p runs $B/free
run() { name=$1; shift; $P $B/measured.py $name runs/$name.txt nice -n 10 "$@"; }
run poses $P evidence_poses.py whole/form.npz recommended; cp runs/poses.txt recommended/poses.txt
run prints $P prints_trial.py recommended prints/print.png
run teeth $P teeth_trial.py teeth.png
run plates $P plates_trial.py whole/form.npz plates.png
run claws $P claw_evidence.py claws/claws.png
run paint $P claw_paint.py claws
run mouth $P mouth_trial.py mouth
run outward $P outward_trial.py whole/form.npz $B/free
run knees_with $P no_turns.py whole/form.npz $B/free
run knees_without $P no_turns.py whole/form.npz $B/free --without
HEAD='{"steady": [0, 0]}' run head_0 $P passing.py whole/form.npz $B/free
HEAD='{"steady": [1, 1]}' run head_1 $P passing.py whole/form.npz $B/free
FRAMES=43 run slower $P passing.py whole/form.npz $B/free
FRAMES=43 run slower_walk $P walks.py whole/form.npz $B/free
run form_look $P form_look.py whole
run whole_look $P whole_look.py recommended
run poses_look $P poses_look.py recommended
NEED_MB=2500 run whole_mouth $S/scripts/heavy.sh $P whole_mouth.py mouth_4 4
NEED_MB=4200 run skin $S/scripts/heavy.sh $P skin_trial.py whole/form.npz skin
echo done
