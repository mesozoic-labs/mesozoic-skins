#!/bin/bash
# light.sh SCRIPT ARGS...: the same without the lanes, for small jobs under 1.5 GB (it is stopped above 3 GB of address space beyond what Blender maps).
cd /tmp/claude-0/s/175075497205/scratchpad/build/allosaurus_stage; source env.sh
export PYTHONPATH=$W/clean:$W:$PYTHONPATH
nice -n 10 $S/venv/bin/python "$@" 2>&1 | grep --line-buffered -v "^Fra\|Saved\|^$\|render  \|Info\|Read blend"
