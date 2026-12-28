#!/bin/bash
# variants.sh TREE "OPTIONS" ["OPTIONS" ...]: build body_from_evidence.py variants one after the other in TREE (a clean clone
# of your own; its changes under environments/ are thrown away each time) and test the statue on Hold and Recover, 40 episodes each.
# EVIDENCE=folder picks a frozen copy of the evidence.
cd /tmp/claude-0/s/175075497205/scratchpad/labs/allo_map && . ./env.sh
TREE=$1; shift
for options in "$@"; do
  (cd "$TREE" && git checkout -q -- environments)
  echo "== $options"
  nice -n 10 env PYTHONPATH=$TREE $PY body_from_evidence.py $TREE $options 2>&1 | grep -E "turned|mass  |com  "
  for stage in hold recover; do
    (cd run && nice -n 10 env PYTHONPATH=$TREE $PY ../statue_panel.py $stage 40 2>&1 | grep -E "stays up|support_radius|Error" | sed -E "s/.*'support_radius_m': ([0-9.]+).*'force_n': ([0-9.]+).*/  support radius \1 m, push \2 N/" | cut -c1-150)
  done
done
