#!/bin/bash
# suite.sh <name> [test ...] : every test in tools/windows/tests.txt (or only those named), J=4 at a time, from a copy. All of them take about an hour: in the background.
# One line for each in $S/logs/suite_<name>.txt; bad=0 is good, anything else is FAILED. It ends with how many are good, and SUITE END. Tests that are in there already are not run again (so every run wants a name of its own), so one that was cut off can go on
. "$(dirname "$0")/env.sh"; N=$1; shift; $DEV/copy.sh suite_$N; cd $S/copy_suite_$N; OUT=$S/logs/suite_$N.txt; [ ! -s $OUT ] || [ -n "$(find $OUT -mmin -400)" ] || { echo "suite_$N.txt is an old one: take another name"; exit 1; }; touch $OUT; sed -i '/SUITE END/d' $OUT
one() { local k=$1 a=$2 t=$3; rm -rf "${S:?}/ck/u_$k"; mkdir -p $S/ck/u_$k; local L=$S/logs/u_$k.log; XDG_DATA_HOME=$S/ck/u_$k timeout $t godot --path . --headless -- "$a" > $L 2>&1; local rc=$?
	local bad=$(grep -cE "FAIL|PROBLEM|SCRIPT ERROR|Lambda capture|Parse Error" $L); local err=$(grep "ERROR:" $L | grep -vc "RID alloc\|resources still\|ObjectDB\|leaked\|Pages in use\|SCRIPT ERROR"); local end=ok; [ $((bad+err)) -gt 0 -o $rc -ne 0 ] && end=FAILED; [ $rc -eq 124 ] && end=TIMEOUT
	echo "$k bad=$((bad+err)) $end rc=$rc" >> $OUT; rm -rf "${S:?}/ck/u_$k"; }
while IFS='|' read -r k a t; do [ -z "$k" ] && continue; [ $# -gt 0 ] && [[ " $* " != *" $k "* ]] && continue; grep -q "^$k " $OUT && continue
	while [ $(jobs -rp | wc -l) -ge ${J:-4} ]; do sleep 0.5; done; one "$k" "$a" "$t" & done < $P/tools/windows/tests.txt; wait; echo "$(grep -c " bad=0 ok rc=0" $OUT) good, $(grep -c "FAILED\|TIMEOUT" $OUT) not: $(grep "FAILED\|TIMEOUT" $OUT | cut -d" " -f1 | head -12 | tr "\n" " ")" >> $OUT; echo "SUITE END" >> $OUT; cd $P; rm -rf "${S:?}/copy_suite_$N"
