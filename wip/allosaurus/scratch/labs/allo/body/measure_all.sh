#!/bin/bash
# measure_all.sh TREE NAME [noise episodes]   the same measurements on any tree; results in logs/NAME_*.txt|json
. /tmp/claude-0/s/175075497205/scratchpad/labs/allo/body/env.sh
TREE=$1; NAME=$2; N=${3:-20}
export PYTHONPATH=$TREE
L=$B/logs; mkdir -p $L/run_$NAME; cd $L/run_$NAME
X=$TREE/environments/allosaurus_fragilis/anatomical/assets/allosaurus_fragilis_anatomical.xml
nice -n 10 $PY $W/measure_model.py --xml $X --out $L/${NAME}_measured.json > $L/${NAME}_measured.txt 2>&1
nice -n 10 $PY $W/statue_panel.py hold 40 > $L/${NAME}_hold.txt 2>&1
nice -n 10 $PY $W/statue_panel.py recover 40 > $L/${NAME}_recover.txt 2>&1
(cd $TREE && nice -n 10 $PY -m environments.allosaurus_fragilis.scripts.audit_motion --mode stand --seconds 20 > $L/${NAME}_stand.json 2> $L/${NAME}_stand.err)
(cd $TREE && nice -n 10 $PY -m environments.allosaurus_fragilis.scripts.audit_motion --mode walk --seconds 30 --warmup 3 --skin-clearance > $L/${NAME}_walk30.json 2> $L/${NAME}_walk30.err)
nice -n 10 $PY $W/noise_panel.py $N 0.10 0.15 0.20 > $L/${NAME}_noise.txt 2>&1
nice -n 10 $PY $W/statue_panel.py hold 20 reset_noise_scale=0.02 > $L/${NAME}_basin.txt 2>&1
echo done > $L/${NAME}_done.txt
