#!/bin/bash
# run.sh <part> <of how many> <folder of the game>   the tests of tests.txt (name|test|seconds), four at a time, with the very files players download.
# Made for the Windows computers GitHub lends out (.github/workflows/windows.yml), where bash comes with Git. GAME=<command> runs it with something else.
# Each test has a Windows user folder of its own, so that their saved games never meet. What fails is written where GitHub shows it.
HERE=$(cd "$(dirname "$0")" && pwd); PART=$1; OF=$2; cd "$3" || exit 1
export MSYS_NO_PATHCONV=1 MSYS2_ARG_CONV_EXCL='*'
W=${WORK:-$PWD/../test_work}; mkdir -p "$W"; W=$(cd "$W" && pwd); : > "$W/table.txt"
GAME=${GAME:-./Tidelight.exe}
path() { if command -v cygpath > /dev/null; then cygpath -w "$1"; else echo "$1"; fi; }
# errors the engine always prints as it closes, whatever was run
NOISE="RID alloc|resources still|ObjectDB|leaked|Pages in use|SCRIPT ERROR"
one() {
	local k=$1 a=$2 t=$3 d="$W/$1"; mkdir -p "$d"; local L="$d/log.txt" t0=$SECONDS
	APPDATA=$(path "$d") LOCALAPPDATA=$(path "$d") timeout -k 10 $((t * 2)) $GAME --headless -- "$a" > "$L" 2>&1; local rc=$?
	# (a program with a window of its own does not always write to the one it was started from; the game keeps a log as well)
	[ "$(wc -c < "$L")" -gt 200 ] || cat "$d"/Godot/app_userdata/Tidelight/logs/godot.log >> "$L" 2> /dev/null
	local bad=$(grep -cE "FAIL|PROBLEM|SCRIPT ERROR|Lambda capture|Parse Error|STUCK|DEAD BUTTON" "$L"); bad=$((bad + $(grep "ERROR:" "$L" | grep -vcE "$NOISE")))
	local why=""; [ $rc -eq 124 ] && why="did not finish in $((t * 2)) seconds"; [ "$(wc -l < "$L")" -gt 3 ] || why="said nothing"
	[ -n "$why" ] || [ $rc -eq 0 ] || why="ended with $rc"
	[ -n "$why" ] || [ $bad -eq 0 ] || why="$(grep -E "FAIL|PROBLEM|ERROR:|Lambda capture|Parse Error|STUCK|DEAD BUTTON" "$L" | grep -vE "$NOISE" | head -3 | cut -c1-220 | tr -d '\r|' | tr '\n' ';')"
	echo "$k|$([ -z "$why" ] && echo ok || echo FAILED)|$((SECONDS - t0))|$why" >> "$W/table.txt"
	[ -z "$why" ] || echo "::error title=$k::$why"
}
i=0
while IFS='|' read -r k a t; do
	t=${t%$'\r'}; [ -n "$k" ] || continue; i=$((i + 1)); [ $((i % OF)) -eq $((PART % OF)) ] || continue
	while [ "$(jobs -rp | wc -l)" -ge 4 ]; do sleep 0.5; done
	one "$k" "$a" "$t" < /dev/null &
done < "$HERE/tests.txt"
wait
ALL=$(wc -l < "$W/table.txt"); BAD=$(grep -c "|FAILED|" "$W/table.txt")
SYS=$(powershell -NoProfile -Command "(Get-CimInstance Win32_OperatingSystem).Caption" 2> /dev/null | tr -d '\r'); SYS=${SYS:-$(uname -s)}
sort "$W/table.txt" | tr '|' '\t'
{ echo "### Part $PART of $OF: $((ALL - BAD)) of $ALL good, on $SYS"; echo; echo "| test | | seconds | |"; echo "|---|---|---|---|"; sort "$W/table.txt" | sed 's/^/| /; s/|/ | /g; s/$/ |/'; } >> "${GITHUB_STEP_SUMMARY:-/dev/null}"
echo "::notice title=Part $PART of $OF::$((ALL - BAD)) of $ALL tests good, on $SYS"
[ "$BAD" -eq 0 ] && [ "$ALL" -gt 0 ]
