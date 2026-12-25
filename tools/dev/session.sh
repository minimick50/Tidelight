#!/bin/bash
# session.sh : for working on the game in stretches that can be cut off at any moment. The state is the "State:" line in docs/WORKLOG.md
#   check                 how was it left? what is not saved, does everything compile, does anything look or sound worse than before, how big is the build, is the newest one good on Windows and live?
#   start "<what>"        a stretch begins (or: now this is being worked on)
#   done "<what>"         a piece is finished: a line in the log, and the code goes to GitHub (PLAY stays the last release)
#   close "<what next>"   the stretch is over and nothing is half done
. "$(dirname "$0")/env.sh"; L=$P/docs/WORKLOG.md; now=$(date -u '+%d %b %H:%M')
state() { python3 - "$L" "$1" <<'PY'
import re,sys
p,t=sys.argv[1:]; s=open(p).read(); s,n=re.subn(r'(?m)^State: .*$',lambda m:'State: '+t,s,count=1); assert n==1; open(p,'w').write(s)
PY
}
line() { python3 - "$L" "$1" <<'PY'
import sys
p,t=sys.argv[1:]; s=open(p).read(); m='<!-- log -->\n'; assert s.count(m)==1; open(p,'w').write(s.replace(m,m+'- '+t+'\n'))
PY
}
case $1 in
check)
	grep -m1 '^State: ' $L; sed -n '/<!-- log -->/,$p' $L | sed -n '2,5p'
	echo "--- running still: $(pgrep -fc 'godot.*--test-')"
	git -C $R fetch -q origin main; git -C $R status -sb | head -1; git -C $R log -3 --format='%h %cd %s' --date=format:'%d %b %H:%M' | cut -c1-120
	[ "$(git -C $R rev-parse HEAD)" = "$(git -C $R rev-parse origin/main)" ] || echo "--- A PUSH WAS CUT OFF. If nothing on GitHub is newer than what is here: git -C $R reset --soft origin/main, then save again"
	n=0; for d in scripts shaders blender art audio data fonts tools docs project.godot; do for f in $(diff -rq -x __pycache__ $P/$d $R/$d 2>/dev/null | grep -v '\.import differ' | sed 's/ /_/g'); do n=$((n+1)); [ $n -le 12 ] && echo "not saved: $f"; done; done; echo "--- $n files here differ from the clone"
	$DEV/chk.sh; $DEV/quality.sh check
	echo "--- the build: $(($(cat $R/PLAY/* | wc -c)/1000000)) MB"; ls -l $R/PLAY | awk '$5>1000000{printf "%s %.1f MB%s\n",$9,$5/1000000,($5>97000000?"  (GitHub takes no file over 100 MB: split it)":"")}'
	$DEV/ci.sh | cut -f2- ;;
start) state "session under way since $now UTC: $2"; grep -m1 '^State: ' $L ;;
done) line "$now: $2"; $P/tools/save.sh "$2" | tail -3 ;;
close) state "finished $now UTC, nothing half done. Next: $2"; $P/tools/save.sh "Work log" | tail -1; grep -m1 '^State: ' $L ;;
*) sed -n '2,7p' $0 ;;
esac
