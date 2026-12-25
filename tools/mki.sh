#!/bin/bash
# mki.sh island[,island] [fast]   build islands side by side (home = the home island), then finish them for the game
S=${TL_S:-/tmp/claude-0/s/398655380597/scratchpad}; cd ${TL_DIR:-/home/user/tidelight}/blender; L=${1//,/ }
for l in $L; do (f="explore.py"; a=$l; [ $l = home ] && { f=world.py; a=island; }; $S/bvenv/bin/python $f -- $a $2 > $S/logs/i_$l.log 2>&1; grep -h "^EXPORTED\|^BUILT" $S/logs/i_$l.log; grep -A14 Traceback $S/logs/i_$l.log | tail -7) & done; wait
for l in $L; do [ $l = home ] || [ -s ../shots/pl_${l}_walk.png ] || { godot --headless --path .. res://scripts/test/levelcheck.tscn -- --places > $S/logs/levelcheck.log 2>&1; break; }; done
W=$(for l in $L; do [ $l = home ] || echo $l; done); [ -z "$W" ] || $S/bvenv/bin/python wild.py -- $W 2>&1 | grep "^WILD\|Error"
cd ..; tools/finish.sh $(for l in $L; do [ $l = home ] && echo island || echo lvl_$l; done)
