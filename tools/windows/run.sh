#!/bin/bash
# run.sh <part> <of how many> <folder of the game>   the tests of tests.txt (name|test|seconds), four at a time, with the very files players download.
# Made for the Windows computers GitHub lends out (.github/workflows/windows.yml), where bash comes with Git, and for the Linux ones: GAME=./Tidelight.x86_64.
# Each test has a Windows user folder of its own, so that their saved games never meet. What fails is written where GitHub shows it.
HERE=$(cd "$(dirname "$0")" && pwd); PART=$1; OF=$2; cd "$3" || exit 1
export MSYS_NO_PATHCONV=1 MSYS2_ARG_CONV_EXCL='*'
W=${WORK:-$PWD/../test_work}; mkdir -p "$W"; W=$(cd "$W" && pwd); : > "$W/table.txt"
GAME=${GAME:-./Tidelight.exe}
path() { if command -v cygpath > /dev/null; then cygpath -w "$1"; else echo "$1"; fi; }
# errors the engine always prints as it closes, whatever was run; and, for Linux, one that Godot 4.5.1 prints each time a tooltip goes away (it lets go of the window twice)
NOISE="RID alloc|resources still|ObjectDB|leaked|Pages in use|SCRIPT ERROR|nonexistent connection from 'root:<Window"
one() {
	local k=$1 a=$2 t=$3 d="$W/$1"; mkdir -p "$d"; local L="$d/log.txt" t0=$SECONDS
	APPDATA=$(path "$d") LOCALAPPDATA=$(path "$d") XDG_DATA_HOME=$d timeout -k 10 $((t * 2)) $GAME --headless -- "$a" > "$L" 2>&1; local rc=$?
	# (a program with a window of its own does not always write to the one it was started from; the game keeps a log as well)
	[ "$(wc -c < "$L")" -gt 200 ] || cat "$d"/Godot/app_userdata/Tidelight/logs/godot.log >> "$L" 2> /dev/null
	local bad=$(grep -cE "FAIL|PROBLEM|SCRIPT ERROR|Lambda capture|Parse Error|STUCK|DEAD BUTTON" "$L"); bad=$((bad + $(grep "ERROR:" "$L" | grep -vcE "$NOISE")))
	local why=""; [ $rc -eq 124 ] && why="did not finish in $((t * 2)) seconds"; [ "$(wc -l < "$L")" -gt 3 ] || why="said nothing"
	# (it fell over: was that in the middle, or only when it was closing?)
	[ -n "$why" ] || [ $rc -eq 0 ] || why="CRASHED ($rc) $(grep -qE "ALL GOOD|DONE|FINISHED|finished|END seed|leaked|PLAYED" "$L" && echo "while closing" || echo "in the middle"). Last words: $(tr -d '\r|' < "$L" | grep -v '^ *$' | tail -4 | cut -c1-170 | tr '\n' ';')"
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
SYS=$(powershell -NoProfile -Command "(Get-CimInstance Win32_OperatingSystem).Caption" 2> /dev/null | tr -d '\r'); SYS=${SYS:-$(. /etc/os-release 2> /dev/null; echo "${PRETTY_NAME:-$(uname -s)}")}
sort "$W/table.txt" | tr '|' '\t'
{ echo "### Part $PART of $OF: $((ALL - BAD)) of $ALL good, on $SYS"; echo; echo "| test | | seconds | |"; echo "|---|---|---|---|"; sort "$W/table.txt" | sed 's/^/| /; s/|/ | /g; s/$/ |/'; } >> "${GITHUB_STEP_SUMMARY:-/dev/null}"
echo "::notice title=Part $PART of $OF::$((ALL - BAD)) of $ALL tests good, on $SYS"
# what Windows wrote down about programs that fell over
if grep -q CRASHED "$W/table.txt" && command -v powershell > /dev/null; then
	powershell -NoProfile -Command "Get-WinEvent -FilterHashtable @{LogName='Application'; ProviderName='Application Error'} -ErrorAction SilentlyContinue | ForEach-Object { \$p = \$_.Properties; '{0} {1} code {2} at {3}' -f \$p[0].Value, \$p[3].Value, \$p[6].Value, \$p[7].Value } | Group-Object | ForEach-Object { '{0}x {1}' -f \$_.Count, \$_.Name }" 2> /dev/null | tr -d '\r' | head -8 | while read -r l; do echo "::warning title=Windows says::$l"; done
fi
[ "$BAD" -eq 0 ] && [ "$ALL" -gt 0 ]
