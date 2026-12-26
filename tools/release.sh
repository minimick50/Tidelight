#!/bin/bash
# release.sh "<commit message>"   export the split build, prove it starts, copy everything to the clone, then tools/push.sh puts it on main in place of the last build
S=${TL_S:-/tmp/claude-0/s/398655380597/scratchpad}; T=/home/user/tidelight; R=/home/user/tidelight-repo; set -e
cd $T; mkdir -p build/split; exec 9> $S/build.lock; flock 9      # waits for tools/dev/views.sh, which reads the same files
tools/dev/quality.sh check || { echo "NOT RELEASED: something would look or sound worse than before. Put it right (tools/dev/quality.sh says how)"; exit 1; }
godot --headless --path . -s res://tools/art.gd > /dev/null 2>&1; godot --headless --path . --import > /dev/null 2>&1      # new pictures into the form the game keeps
godot --headless --path . --export-release "Windows Split" build/split/Tidelight.exe 2>&1 | grep -iE "^error|script error" | head -5 || true
SMALL=${GODOT_SRC:-/opt/godot-src}/godot-4.5.1-stable/bin/godot.windows.template_release.x86_64.exe      # the game's own Godot (tools/godot_small.sh); on a fresh machine it is the one in PLAY/
[ -f $SMALL ] || SMALL=$R/PLAY/Tidelight.exe
cp $SMALL build/split/Tidelight.exe
install -m 755 ~/.local/share/godot/export_templates/4.5.1.stable/linux_release.x86_64 build/split/Tidelight.x86_64      # for Linux: Godot's own program, and the very same .pck files
godot --headless --path . -s res://scripts/test/packmodels.gd 2>&1 | grep packed
mkdir -p $S/splittest; rm -f $S/splittest/*; cp -p build/split/*.pck build/split/Tidelight.x86_64 build/Tidelight_tests.pck $S/splittest/
rm -rf $S/ck/rel; mkdir -p $S/ck/rel
(cd $S/splittest; XDG_DATA_HOME=$S/ck/rel timeout 150 ./Tidelight.x86_64 --headless -- --test-monkey=7,36,45 > $S/logs/rel.log 2>&1 || true)
grep -q "END seed" $S/logs/rel.log || { echo "THE BUILD DID NOT RUN"; tail -5 $S/logs/rel.log; exit 1; }
! grep -m3 "SCRIPT ERROR\|STUCK\|missing model\|missing art" $S/logs/rel.log || exit 1
! grep "ERROR:" $S/logs/rel.log | grep -v "RID alloc\|resources still\|ObjectDB\|leaked\|Pages in use\|nonexistent connection from 'root:<Window" | sort | uniq -c | grep . || { echo "NOT RELEASED: the build prints errors ($S/logs/rel.log)"; exit 1; }
[ -z "$(find build/split -size +99000000c)" ] || { echo "A FILE IS OVER 100 MB"; exit 1; }
cd $T; for d in .github scripts shaders models blender art audio data design fonts tools docs; do rm -rf $R/$d; done
tar c --exclude=__pycache__ --exclude=design/tex .github scripts shaders blender art audio data design fonts tools docs project.godot export_presets.cfg main.tscn | tar x -C $R
rm -f $R/PLAY/*.pck; cp build/split/Tidelight.exe build/split/*.pck $R/PLAY/; install -m 755 build/split/Tidelight.x86_64 $R/PLAY/; cp $R/README.txt $R/PLAY/
mkdir -p $R/testpack; cp build/Tidelight_tests.pck $R/testpack/      # for the test on real Windows (.github/workflows/windows.yml)
[ -n "$NOPUSH" ] || tools/push.sh "$1"
