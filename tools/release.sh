#!/bin/bash
# release.sh "<commit message>"   export the split build, prove it starts, copy everything to the clone, commit and push to main
S=${TL_S:-/tmp/claude-0/s/398655380597/scratchpad}; T=/home/user/tidelight; R=/home/user/tidelight-repo; set -e
cd $T; mkdir -p build/split
godot --headless --path . --export-release "Windows Split" build/split/Tidelight.exe 2>&1 | grep -iE "^error|script error" | head -5 || true
godot --headless --path . -s res://scripts/test/packmodels.gd 2>&1 | grep packed
mkdir -p $S/splittest; cp build/split/*.pck $S/splittest/; [ -f $S/splittest/Tidelight ] || cp "$(readlink -f "$(which godot)")" $S/splittest/Tidelight
rm -rf $S/ck/rel; mkdir -p $S/ck/rel
(cd $S/splittest; XDG_DATA_HOME=$S/ck/rel timeout 150 ./Tidelight --headless -- --test-monkey=7,36,45 > $S/logs/rel.log 2>&1 || true)
grep -q "END seed" $S/logs/rel.log || { echo "THE BUILD DID NOT RUN"; tail -5 $S/logs/rel.log; exit 1; }
! grep -m3 "SCRIPT ERROR\|STUCK\|missing model\|missing sprite" $S/logs/rel.log || exit 1
[ -z "$(find build/split -size +99M)" ] || { echo "A FILE IS OVER 100 MB"; exit 1; }
cd $R; git fetch -q; [ "$(git rev-list HEAD..origin/main --count)" = 0 ] || { echo "main has moved on: merge first"; exit 1; }
cd $T; for d in scripts shaders models blender art audio data fonts tools docs; do rm -rf $R/$d; done
tar c --exclude=__pycache__ scripts shaders models blender art audio data fonts tools docs project.godot export_presets.cfg main.tscn | tar x -C $R
cp build/split/Tidelight.exe build/split/*.pck $R/PLAY/; cp $R/README.txt $R/PLAY/
cd $R; git add -A; git status -s | awk '{print $1}' | sort | uniq -c | tr '\n' ' '
printf '%s\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01E9KUeD5Xu1QYwTg9dhr69X\n' "$1" | git commit -q -F -
git push origin main 2>&1 | tail -1; git fetch -q; git status -sb | head -1
