#!/bin/bash
# mk.sh script model... : build models side by side, then import
S=/tmp/claude-0/s/398655380597/scratchpad; cd /home/user/tidelight/blender; f=$1; shift
printf '%s\n' "$@" | xargs -P4 -I{} bash -c "$S/bvenv/bin/python $f -- {} > $S/logs/c_{}.log 2>&1; grep -h EXPORTED $S/logs/c_{}.log || grep -A14 Traceback $S/logs/c_{}.log | tail -6"
cd ..; godot --headless --path . --import 2>&1 | grep -iE "error|invalid" -A2 | head
