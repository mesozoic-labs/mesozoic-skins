#!/bin/bash
# The repository's own commands on a finished animal, in parts that may run at the same time:
#   check_tools.sh web FOLDER WORK [export_web options]    export_web.py, size, and a look in the browser
#   check_tools.sh still FOLDER WORK                       a picture from view.py
#   check_tools.sh film FOLDER WORK                        the whole film from view.py (minutes)
set -u
S=/tmp/claude-0/s/175075497205/scratchpad; part=$1; folder=$(realpath "$2"); mkdir -p "$3"; work=$(realpath "$3"); shift 3; name=$(basename "$folder"); bad=0
cd "$(dirname "$folder")" || exit 1
tools=/home/user/mesozoic-skins/tools; py="$S/venv/bin/python"
big() { size=$(stat -c %s "$1" 2>/dev/null || echo 0); [ "$size" -gt 20000 ] && echo "ok   $(basename "$1") $size bytes" || { echo "BAD  $(basename "$1") has $size bytes"; bad=1; }; }
case $part in
web)
  nice -n 5 "$py" -c "
import sys; sys.argv = ['export_web.py', '--', '$folder/$name.blend', '$work/$name.glb', '--gltfpack', '$S/npm/node_modules/.bin/gltfpack', *sys.argv[1:]]
import runpy; sys.path.insert(0, '$tools'); runpy.run_path('$tools/export_web.py', run_name='__main__')" "$@" > "$work/export.log" 2>&1 || { echo "BAD  export_web.py failed"; bad=1; }
  grep -v "^$\|INFO\|Info" "$work/export.log" | tail -12; big "$work/$name.glb"
  [ "$size" -lt 5000000 ] || { echo "BAD  more than 5 MB"; bad=1; }
  node "$S/verify/check_web.cjs" "$work/$name.glb" "$work/web" || bad=1 ;;
still)
  ( cd "$folder" && MUJOCO_GL=egl nice -n 5 "$py" view.py --still --film "$work/still.png" --size 960 540 ) || bad=1; big "$work/still.png" ;;
film)
  ( cd "$folder" && MUJOCO_GL=egl nice -n 5 "$py" view.py --film "$work/film.mp4" --size 640 360 ) || bad=1; big "$work/film.mp4"
  "$py" - "$work/film.mp4" "$work/film.png" <<'P' || bad=1
import sys, imageio.v3 as iio, numpy as np
film = iio.imread(sys.argv[1], plugin="FFMPEG"); meta = iio.immeta(sys.argv[1], plugin="FFMPEG")
print(f"ok   film: {len(film)} pictures, {meta['fps']} a second, {film.shape[2]} x {film.shape[1]}")
pick = film[np.linspace(0, len(film) - 1, 12).astype(int)]
iio.imwrite(sys.argv[2], np.concatenate([np.concatenate(list(pick[i:i + 3]), 1) for i in range(0, 12, 3)]))
P
  ;;
esac
exit $bad
