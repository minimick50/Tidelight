#!/bin/bash
# check.sh : the regular checks side by side, about two minutes. Prints only what matters.
S=/tmp/claude-0/s/398655380597/scratchpad; cd ${1:-/home/user/tidelight}; shift; B=${BIN:-godot --path .}
r() { rm -rf $S/ck/$1; mkdir -p $S/ck/$1; XDG_DATA_HOME=$S/ck/$1 timeout ${3:-200} $B --headless -- $2 > $S/logs/k_$1.log 2>&1; }
r flows --test-flows 240 & r clicks --test-clicks 200 & r mon --test-monkey=$((RANDOM%900)),$((RANDOM%38+2)),70 110 & r ex --test-explore=${EX:-reef} 240 & wait
grep -hE "lost flow|after retry|load ok" $S/logs/k_flows.log; grep -hE "night:|PROBLEM" $S/logs/k_clicks.log | cut -c1-150; echo "pages ok: $(grep -c '^page.*ok' $S/logs/k_clicks.log)"
grep -hE "STUCK|DEAD|OFF SCREEN|END" $S/logs/k_mon.log | cut -c1-230; grep -h "^bot: ${EX:-reef}" $S/logs/k_ex.log | cut -c1-120; grep -h -A4 "SCRIPT ERROR" $S/logs/k_*.log | sort | uniq -c | sort -rn | head -8; true
