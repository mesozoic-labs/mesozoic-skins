#!/bin/bash
# All checks of a finished folder at once: final.sh ANIMAL FOLDER WORK [export_web options]
# They work on a copy of FOLDER that has the animal's name.
S=/tmp/claude-0/s/175075497205/scratchpad PY=$S/venv/bin/python NAME=$1 FROM=$(realpath "$2"); mkdir -p "$3"; W=$(realpath "$3"); shift 3
export PYTHONDONTWRITEBYTECODE=1
mkdir -p "$W/real"; F=$W/real/$NAME; [ -e "$F" ] || { cp -r "$FROM" "$F"; rm -f "$F"/*.glb; }
diff -rq -x "*.glb" "$FROM" "$F" || { echo "the copy is not the same"; exit 1; }
ln -sfn /home/user/mesozoic-skins/tools "$W/real/tools"  # view.py and the export need it beside the animal.
say() { echo "$(date -u +%H:%M:%S) $*"; }
( $S/labs-venv/bin/python $S/scripts/put_in.py $NAME $F > $W/put_in.txt 2>&1; say "files ended $?: $(tail -1 $W/put_in.txt)" ) &
( export MUJOCO_GL=egl NEED_MB=2000; $S/scripts/roomy.sh nice -n 5 $PY $S/verify/check_mujoco.py $F $W/mujoco > $W/mujoco.txt 2>&1; say "mujoco ended $?: $(tail -1 $W/mujoco.txt)" ) &
( export NEED_MB=2500; $S/scripts/roomy.sh nice -n 5 $PY $S/verify/check_blend.py $F $W/blend > $W/blend.txt 2>&1; say "blend ended $?: $(tail -1 $W/blend.txt)" ) &
( [ -e $F/walk.npz ] && { MUJOCO_GL=egl nice -n 5 $PY $S/verify/check_gait.py $F --strip $W/gait.png > $W/gait.txt 2>&1; say "gait ended $?"; } ) &
( mkdir -p $W/web $W/still $W/film; NEED_MB=3000 $S/scripts/roomy.sh bash $S/verify/check_tools.sh web $F $W/web "$@" > $W/web.txt 2>&1; say "web ended $?: $(tail -1 $W/web.txt)"
  bash $S/verify/check_tools.sh still $F $W/still > $W/still.txt 2>&1; say "still ended $?: $(tail -1 $W/still.txt)"
  bash $S/verify/check_tools.sh film $F $W/film > $W/film.txt 2>&1; say "film ended $?: $(tail -1 $W/film.txt)" ) &
wait
grep -n "BAD" $W/*.txt | cut -c1-300
say "all ended"
