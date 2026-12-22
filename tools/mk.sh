#!/bin/bash
# mk.sh script model ...   build models side by side (blender/<script>), then finish them for the game
S=${TL_S:-/tmp/claude-0/s/398655380597/scratchpad}; cd ${TL_DIR:-/home/user/tidelight}/blender; f=$1; shift
printf '%s\n' "$@" | xargs -P4 -I{} bash -c "$S/bvenv/bin/python $f -- {} > $S/logs/c_{}.log 2>&1; grep -h EXPORTED $S/logs/c_{}.log || grep -A14 Traceback $S/logs/c_{}.log | tail -6"
cd ..; tools/finish.sh "$@"
