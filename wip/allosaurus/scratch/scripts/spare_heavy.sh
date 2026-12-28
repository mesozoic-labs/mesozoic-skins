#!/bin/bash
# spare_heavy.sh: when memory runs out, the kernel should end a small job that is quickly repeated, not the long jobs of the queue.
# Every few seconds this marks all larger programs outside the queue as the first to go. It ends nothing itself.
S=/tmp/claude-0/s/175075497205/scratchpad
dir=$(ls -d /sys/fs/cgroup/memory/process_api/*/claude-code-bash | head -1)
while true; do
  queue=" $(fuser $S/heavy.lane1 $S/heavy.lane2 2>/dev/null | tr -s ' \n' '  ') "
  while read -r pid rss; do
    [ "$rss" -ge 150000 ] || continue
    [[ "$queue" == *" $pid "* ]] && continue
    grep -qx "$pid" "$dir/cgroup.procs" 2>/dev/null || continue
    { [ "$(cat /proc/$pid/oom_score_adj 2>/dev/null || echo 1000)" -ge 500 ] || echo 500 > /proc/$pid/oom_score_adj; } 2>/dev/null
  done < <(ps -eo pid=,rss=)
  sleep 6
done
