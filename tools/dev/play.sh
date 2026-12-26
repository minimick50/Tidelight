#!/bin/bash
# play.sh <name> <save, the path of one, or new> <last day> <seed> [dark lanterns a night] : a long play with mouse and keys, about half a minute a day. $S/logs/<name>.log
#   new is New Game as anybody gets it. TL_READ=1 writes down every page, TL_HOME=1 never leaves the island. Saves are in tools/dev/saves: real games of day 21, 41, 50, 56 (mid), 61, 82, 87, 101 and 112 (late).
#   Every morning of it is kept in $S/forts/<name>/dawn_<day>.json: the fort of night d is in the one of d + 1 (for lab.sh). In the background, four at once at most
. "$(dirname "$0")/env.sh"; $DEV/copy.sh $1; X=$S/ck/$1; rm -rf "${X:?}"; d=$X/godot/app_userdata/Tidelight/saves; mkdir -p $d; F=; W=$DEV/saves/$2.json; [ -f "$2" ] && W=$2; [ $2 = new ] || { cp $W $d/dawn_100.json; F=,load; }
K=$S/forts/$1; rm -rf "${K:?}"; mkdir -p $K; (while sleep 4; do cp -n $d/dawn_*.json $K/ 2>/dev/null; done) & keep=$!
cd $S/copy_$1; XDG_DATA_HOME=$X TL_DARE=${5:-0} TL_EXACT=1 timeout ${T:-5400} godot --path . --headless --fixed-fps 60 -- --test-play=$3,$4,normal$F > $S/logs/$1.log 2>&1; cp -n $d/dawn_*.json $K/ 2>/dev/null; kill $keep; cd $P; rm -rf "${S:?}/copy_$1"
