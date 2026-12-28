#!/bin/bash
# wait_checks.sh REPO SHA: end when every check of this commit is over, or as soon as one has failed. Looks once a minute.
r=$1; sha=$2
while true; do
  out=$(gh api "repos/mesozoic-labs/$r/commits/$sha/check-runs?per_page=100" --jq '.check_runs[] | "\(.status) \(.conclusion) \(.name) \(.id)"' 2>/dev/null) || { sleep 60; continue; }
  bad=$(grep -E "^completed (failure|cancelled|timed_out|action_required|startup_failure|stale)" <<<"$out")
  open=$(grep -vc "^completed" <<<"$out")
  if [ -n "$bad" ]; then echo "FAILED in $r:"; echo "$bad"; exit 1; fi
  if [ -n "$out" ] && [ "$open" = 0 ]; then echo "all $(wc -l <<<"$out") checks of $r are over"; sort <<<"$out" | uniq -c | head -40; exit 0; fi
  sleep 60
done
