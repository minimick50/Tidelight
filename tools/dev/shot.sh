#!/bin/bash
# shot.sh "steps" ["steps" "steps"] : pictures of the game (the steps are in scripts/test/shooter.gd), up to three at once, into $S/ab.
#   RES=1600x900  GFX=0..3  TEXT_SIZE=larger  T=seconds        OpenGL, as on old computers: tools/old_card.sh
. "$(dirname "$0")/env.sh"; cd $P; i=0
for a in "$@"; do i=$((i+1)); (export XDG_DATA_HOME=$S/ck/shot$i; mkdir -p $XDG_DATA_HOME; SHOT_DIR=$S/ab/ timeout ${T:-170} xvfb-run -a -s "-screen 0 1920x1080x24" godot --path . --audio-driver Dummy --resolution ${RES:-1280x720} -- "--test-shoot=$a" --gfx=${GFX:-1} > $S/logs/shot$i.log 2>&1
grep -E "SCRIPT|SHADER|ERROR|missing|Parse" $S/logs/shot$i.log | grep -v "leaked\|in use" | sort | uniq -c | head -5) & done; wait
