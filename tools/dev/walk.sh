#!/bin/bash
# walk.sh <name> <day[,day...][,FORT or ,DAY]> [save] : how every creature moves through whole nights (scripts/test/walktest.gd), about 40 seconds a night. "ALL GOOD" is good
. "$(dirname "$0")/env.sh"; cd $P; export XDG_DATA_HOME=$S/ck/walk_$1 TL_SAVE=$DEV/saves/${3:-mid}.json; mkdir -p $XDG_DATA_HOME
timeout ${T:-600} godot --headless --fixed-fps 60 --path . -- "--test-walk=$2" > $S/logs/walk_$1.log 2>&1; grep "WALK\|^DAY\|SCRIPT ERROR" $S/logs/walk_$1.log | sort | uniq -c | sort -rn | cut -c9-900 | head -40; rm -rf "${XDG_DATA_HOME:?}"
