#!/bin/bash
# Run memory-hungry jobs on this shared machine, two at a time: heavy.sh COMMAND [ARGS...]
# It waits for one of two lanes and then until enough memory is free (see roomy.sh; set NEED_MB for less or more than 3500).
# Jobs above 3.5 GB need the machine alone: ALONE=1 heavy.sh COMMAND takes both lanes.
S=/tmp/claude-0/s/175075497205/scratchpad
if [ -n "$ALONE" ]; then exec flock $S/heavy.lane1 flock $S/heavy.lane2 $S/scripts/roomy.sh "$@"; fi
exec 8>>$S/heavy.lane1 9>>$S/heavy.lane2
while true; do
  flock -n 8 && { exec 9>&-; break; }
  flock -n 9 && { exec 8>&-; break; }
  sleep 2
done
exec $S/scripts/roomy.sh "$@"
