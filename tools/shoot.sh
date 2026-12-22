#!/bin/bash
# usage: shoot.sh "<steps>" [WIDTHxHEIGHT] [logname]
# One picture run at a time (they are heavy). Saves are kept apart from every other run.
export VK_ICD_FILENAMES=/opt/lavapipe/lvp_icd.json
S=${TL_S:-/tmp/claude-0/s/398655380597/scratchpad}
RES=${2:-1600x900}
LOG=${3:-shoot_$$}
export XDG_DATA_HOME=$S/userdata/shoot_$$
mkdir -p "$XDG_DATA_HOME" "$S/logs"
cd ${TL_DIR:-/home/user/tidelight}
flock $S/render.lock timeout ${TL_TIMEOUT:-1500} xvfb-run -a -s "-screen 0 1600x900x24" godot --path . --audio-driver Dummy --resolution $RES -- "--test-shoot=$1" ${GFX:+--gfx=$GFX} > $S/logs/$LOG.log 2>&1
echo "exit $?"
grep "^step\|SCRIPT ERROR\|unknown step\|no button\|GDScript::\|Parse Error" $S/logs/$LOG.log | head -${TL_LINES:-60}
rm -rf "$XDG_DATA_HOME"
