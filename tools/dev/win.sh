#!/bin/bash
# win.sh test <secs> name "args" [name "args" ...]   the game's tests with the Windows program itself, under Wine      -> $S/logs/w_<name>.log
# win.sh shot <name> "<steps>" [--rendering-method gl_compatibility --rendering-driver opengl3]   pictures taken by it   -> $S/win/pics_<name>
# It takes the build in PLAY and the tests beside it: run NOPUSH=1 tools/release.sh dry first
. "$(dirname "$0")/env.sh"; W=$S/win/try; rm -rf "${W:?}"; mkdir -p $W $S/win/pre; cp $R/PLAY/Tidelight* $P/build/Tidelight_tests.pck $W/; B="HOME=/root PATH=/usr/bin:/bin:/usr/lib/wine WINEARCH=win64 WINEDEBUG=-all XDG_RUNTIME_DIR=/tmp"
[ -d $S/win/prefix ] || env -i $B WINEPREFIX=$S/win/prefix xvfb-run -a /usr/lib/wine/wine64 wineboot -i > /dev/null 2>&1
what=$1; shift; cd $W
if [ $what = test ]; then T=$1; shift; while [ $# -gt 0 ]; do n=$1; a=$2; shift 2; (Q=$S/win/pre/$n; cp -r $S/win/prefix $Q; env -i $B WINEPREFIX=$Q timeout $T xvfb-run -a -s "-screen 0 1280x720x24" /usr/lib/wine/wine64 ./Tidelight.exe --headless -- "$a" > $S/logs/w_$n.log 2>&1; echo "$n exit $? $(grep -c 'FAIL\|SCRIPT ERROR' $S/logs/w_$n.log) bad"; rm -rf "${Q:?}") & done; wait
else n=$1; st=$2; shift 2; Q=$S/win/pre/s_$n; cp -r $S/win/prefix $Q; mkdir -p $S/win/pics_$n; env -i $B WINEPREFIX=$Q VK_ICD_FILENAMES=$VK_ICD_FILENAMES SHOT_DIR="Z:$S/win/pics_$n/" timeout 240 xvfb-run -a -s "-screen 0 1920x1080x24" /usr/lib/wine/wine64 ./Tidelight.exe --resolution 1280x720 "$@" -- "--test-shoot=$st" --gfx=1 > $S/logs/w_$n.log 2>&1; grep "picture\|SCRIPT" $S/logs/w_$n.log; rm -rf "${Q:?}"; fi
