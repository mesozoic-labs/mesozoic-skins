#!/bin/bash
# own.sh TREE LOGDIR   the species' own twelve test files
cd /tmp/claude-0/s/175075497205/scratchpad/labs/allo_map
./rt.sh $1 $2 $(cd $1 && ls environments/allosaurus_fragilis/tests/test_*.py)
