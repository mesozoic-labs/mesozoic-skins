#!/bin/bash
# freeze_form.sh ANIMAL_FOLDER BUILD_FOLDER TARGET: a copy of the scripts and the built form that critics and the rigger work on
set -e
src=/home/user/mesozoic-skins/$1/sculpt; [ -d "$src" ] && [ -d "$2" ]
[ -e "$3" ] && { echo "$3 exists already"; exit 2; }
mkdir -p "$3/build"; cp -r "$src" "$3/sculpt"; find "$3/sculpt" -name __pycache__ -type d -prune -exec rm -r {} +
for f in form.npz clay_sheet.png check.txt form.log; do [ -e "$2/$f" ] && cp "$2/$f" "$3/build/"; done
find "$2" -maxdepth 1 -name '*.png' -exec cp -n {} "$3/build/" \;
ls -la "$3/sculpt" "$3/build"
