#!/bin/bash
# Does the checker's proposed training model stand? Private copy, the project itself is not touched.
. /tmp/claude-0/s/175075497205/scratchpad/labs/allo_map/env.sh
B=$S/labs/allo_balance; T=$B/tree; A=$T/environments/allosaurus_fragilis
cp $S/evidence/allosaurus/work_check/model_try/{build_anatomy,surface}.py $A/scripts/
cd $T && nice -n 10 env PYTHONPATH=$T $PY $A/scripts/build_anatomy.py || exit 1
cd $B/run
nice -n 10 env PYTHONPATH=$T $PY $W/derive_numbers.py $A/anatomical/assets/allosaurus_fragilis_anatomical.xml > derive.txt 2>&1 &
for st in hold recover; do nice -n 10 env PYTHONPATH=$T $PY $W/statue_panel.py $st 40 > $st.txt 2>&1 & done; wait
echo "== derived numbers"; tail -25 derive.txt; echo "== hold"; tail -8 hold.txt; echo "== recover"; tail -8 recover.txt | cut -c1-900
