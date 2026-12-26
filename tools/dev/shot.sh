#!/bin/bash
# shot.sh "steps" ["steps" "steps"] : pictures of the game (the steps are in scripts/test/shooter.gd), three at once and the rest after them, into $S/ab.
#   RES=1600x900  GFX=0..3  TEXT_SIZE=larger  T=seconds  J=how many at once  DECK=1 as on a Steam Deck        OpenGL, as on old computers: tools/old_card.sh
. "$(dirname "$0")/env.sh"; cd $P; i=0; SCREEN=1920x1080; [ -n "$DECK" ] && RES=1280x800 && SCREEN=$RES && MORE=--deck
for a in "$@"; do i=$((i+1)); while [ $(jobs -rp | wc -l) -ge ${J:-3} ]; do sleep 0.3; done
(export XDG_DATA_HOME=$S/ck/shot$i; mkdir -p $XDG_DATA_HOME; rm -f $XDG_DATA_HOME/godot/app_userdata/Tidelight/settings.json; SHOT_DIR=$S/ab/ timeout ${T:-170} xvfb-run -a -s "-screen 0 ${SCREEN}x24" godot --path . --audio-driver Dummy --resolution ${RES:-1280x720} -- "--test-shoot=$a" --gfx=${GFX:-1} $MORE > $S/logs/shot$i.log 2>&1
grep -E "SCRIPT|SHADER|ERROR|missing|Parse" $S/logs/shot$i.log | grep -v "leaked\|in use" | sort | uniq -c | head -5) & done; wait
