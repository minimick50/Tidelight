#!/bin/bash
# lab.sh <copy> <seeds> <name> <save, or the path of one> <days> <x1+x1.4> [VAR=value ...] : how much Light nights cost a real fort (scripts/test/lab.gd, HERE). Make the copy first (copy.sh)
. "$(dirname "$0")/env.sh"; cd $S/copy_$1; n=$3; export TL_SEEDS=$2 TL_SAVE=$DEV/saves/$4.json; [ -f "$4" ] && TL_SAVE=$4; a="--test-lab=$5,$6,HERE"; shift 6; for v in "$@"; do export "$v"; done
XDG_DATA_HOME=$S/ck/lab_$n timeout ${T:-1500} godot --headless --fixed-fps 60 --path . -- "$a" > $S/logs/lab_$n.log 2>&1; grep "FORT\|SCRIPT" $S/logs/lab_$n.log
