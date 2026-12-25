#!/bin/bash
# chk.sh : compiles every script changed since the last time it was run (and imports what is new). Before anything else is run: "scripts ok"
. "$(dirname "$0")/env.sh"; cd $P; T=$S/chk_stamp; [ -f $T ] || touch -d '30 days ago' $T
F=$(find scripts -name '*.gd' -newer $T); [ -n "$(find scripts shaders art audio models project.godot -newer $T -print -quit)" ] && timeout 100 godot --headless --path . --import > $S/logs/chk_i.log 2>&1
printf '%s\n' $F | xargs -P4 -I{} bash -c 'timeout 40 godot --headless --path . --check-only --script {} 2>&1 | grep -A1 "Parse Error" | grep -v "Identifier not found\|Identifier \"\(G\|Audio\|Gfx\|Art\)\" not\|^--" | sed "s#^#{}: #"' | head -20 > $S/logs/chk.log
if [ -s $S/logs/chk.log ]; then cat $S/logs/chk.log; exit 1; fi; touch $T; echo "scripts ok ($(echo $F | wc -w))"
