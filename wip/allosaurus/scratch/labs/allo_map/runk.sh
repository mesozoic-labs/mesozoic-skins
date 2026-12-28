#!/bin/bash
# runk.sh TREE LOGNAME PYTEST-ARGS...  one light pytest process on one tree
cd /tmp/claude-0/s/175075497205/scratchpad/labs/allo_map && . ./env.sh
TREE=$1; LOG=$W/logs/$2.txt; shift 2
export PYTHONPATH=$TREE; cd $TREE
s=$(date +%s.%N)
timeout ${LIMIT:-170} nice -n 10 $PY -m pytest "$@" -p no:cacheprovider --basetemp=$W/tmp/pt --tb=short -q -rfE --durations=6 > $LOG 2>&1
c=$?; e=$(date +%s.%N)
echo "exit $c  $(echo "$e - $s" | bc) s  $(tail -1 $LOG)"
