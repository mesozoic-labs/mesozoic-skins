#!/bin/bash
# rt.sh TREE LOGDIR FILE...  one pytest process per test file, one line per file in LOGDIR/summary.txt
cd /tmp/claude-0/s/175075497205/scratchpad/labs/allo_map && . ./env.sh
TREE=$1; OUT=$W/logs/$2; shift 2
mkdir -p $OUT; export PYTHONPATH=$TREE; cd $TREE
for f in "$@"; do
  n=$(basename $f .py); s=$(date +%s.%N)
  timeout ${LIMIT:-170} nice -n 10 $PY -m pytest $f -p no:cacheprovider --basetemp=$W/tmp/pt --tb=short -q -rfE ${ARGS:-} > $OUT/$n.txt 2>&1
  c=$?; e=$(date +%s.%N)
  printf '%-62s exit %s  %5.1f s  %s\n' $n $c $(echo "$e - $s" | bc) "$(tail -1 $OUT/$n.txt | tr -d '=' | cut -c1-90)" | tee -a $OUT/summary.txt
done
