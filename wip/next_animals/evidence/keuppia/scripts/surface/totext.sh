#!/bin/bash
# totext.sh <short-name> : paper.pdf -> paper.txt (layout) and flow.txt (one line), quietly, only if it is a PDF
cd /tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/papers/$1 || exit 1
f=${2:-paper.pdf}
if ! head -c 5 "$f" | grep -q '%PDF'; then echo "$1/$f is not a PDF"; head -c 200 "$f" | tr '\n' ' '; echo; exit 1; fi
pdftotext -layout "$f" paper.txt 2>/dev/null; pdftotext "$f" - 2>/dev/null | tr '\n' ' ' | sed 's/  */ /g' > flow.txt
echo "$1: pages $(pdfinfo "$f" 2>/dev/null | awk '/Pages/{print $2}') chars $(wc -c < flow.txt)"
