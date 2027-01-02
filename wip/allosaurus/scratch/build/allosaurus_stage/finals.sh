#!/bin/bash
cd /tmp/claude-0/s/175075497205/scratchpad/build/allosaurus_stage
for v in "$@"; do
NEED_MB=2800 ./final.sh try.py final/$v.png camera_$v --size 1920x1080 --samples 128 --noise 0.03
done
