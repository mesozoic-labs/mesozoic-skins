#!/bin/bash
# save_notes.sh: bring the saved notes in the repository (wip/allosaurus/scratch) up to the state of the scratch folder.
# Only files that are already there, and those listed in S/notes/save_also.txt. Never papers, figures or builds.
set -e
S=/tmp/claude-0/s/175075497205/scratchpad; W=/home/user/mesozoic-skins/wip/allosaurus/scratch; n=0
while IFS= read -r f; do
  if [ -f "$S/$f" ] && ! cmp -s "$S/$f" "$W/$f" 2>/dev/null; then mkdir -p "$W/$(dirname "$f")"; cp "$S/$f" "$W/$f"; echo "  $f"; n=$((n+1)); fi
done < <( (cd "$W" && find . -type f | sed 's|^\./||'; cat "$S/notes/save_also.txt" 2>/dev/null) | sort -u)
echo "$n files brought up to date; largest:"; find "$W" -type f -size +400k -printf '%k KB %p\n' | sort -rn | head -5
