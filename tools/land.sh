#!/bin/bash
# land.sh "<island>;<steps>" [WxH] [outdir]   an island's ground, sea and plants only (scripts/test/landbench.gd)
# TL_DIR picks the working copy. BUILD=1 rebuilds the island in Blender first, BUILD=fast with quick shading.
S=${TL_S:-/tmp/claude-0/s/398655380597/scratchpad}
D=${TL_DIR:-/home/user/tidelight}
export VK_ICD_FILENAMES=/opt/lavapipe/lvp_icd.json
export SHOT_DIR=${3:-$S/shots}
export XDG_DATA_HOME=$S/userdata/land_$$
mkdir -p "$XDG_DATA_HOME" "$SHOT_DIR"
id=${1%%;*}
if [ -n "$BUILD" ]; then
	f=explore.py; [ "$id" = home ] && f=world.py
	(cd $D/blender && $S/bvenv/bin/python $f -- $id $BUILD > $S/logs/build_$id.log 2>&1)
	grep -E "^BUILT|^WATER|^FLORA|^EXPORTED|Error" $S/logs/build_$id.log | grep -v "MeshOpt\|Draco" | cut -c1-200
	grep -A12 Traceback $S/logs/build_$id.log | tail -12
	(cd $D && godot --headless --path . --import 2>&1 | grep -iE "error|invalid" | head)
fi
cd $D
bad=$(timeout 30 godot --headless --path . --check-only -s res://scripts/test/landbench.gd 2>&1 | grep -i "parse error" -A2 | head -6)
[ -n "$bad" ] && { echo "$bad"; exit 1; }
[ -n "$1" ] && flock $S/land.lock timeout ${TL_TIMEOUT:-100} xvfb-run -a -s "-screen 0 1600x900x24" godot --path . --audio-driver Dummy --resolution ${2:-1280x720} res://scripts/test/landbench.tscn -- "--land=$1" 2>&1 | grep -v "leaked\|^   at\|orphan" | grep -i "error\|missing\|snap" | head -20
rm -rf "$XDG_DATA_HOME"
