#!/bin/bash
# go.sh SCRIPT ARGS...: runs one of my scripts through the lanes for heavy jobs, two threads, and keeps only what it says.
cd /tmp/claude-0/s/175075497205/scratchpad/build/allosaurus_stage; source env.sh
export PYTHONPATH=$W:$PYTHONPATH  # the stage of the repository
$S/scripts/heavy.sh nice -n 10 $S/venv/bin/python "$@" 2>&1 | grep --line-buffered -v "^Fra\|Saved\|^$\|render  \|Info\|Read blend"
