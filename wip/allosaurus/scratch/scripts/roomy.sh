#!/bin/bash
# roomy.sh COMMAND [ARGS...]: wait for free memory (NEED_MB, 3500 unless set; at most 20 minutes), then run the command.
# spare_heavy.sh sees to it that the kernel ends smaller jobs first when memory runs out.
S=/tmp/claude-0/s/175075497205/scratchpad
for i in $(seq 1 240); do [ "$("$S"/scripts/free_mb.sh)" -ge "${NEED_MB:-3500}" ] && break; sleep 5; done

exec "$@"
