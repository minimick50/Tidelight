#!/bin/bash
# look.sh "<models;options>" [outdir]   models under the game's light at game scale (see scripts/test/look.gd)
# TL_DIR picks the working copy. The picture is <outdir>/<out>.png. Only one of these runs at a time.
S=${TL_S:-/tmp/claude-0/s/398655380597/scratchpad}
export VK_ICD_FILENAMES=/opt/lavapipe/lvp_icd.json
export SHOT_DIR=${2:-$S/shots}
export XDG_DATA_HOME=$S/userdata/look_$$
mkdir -p "$XDG_DATA_HOME" "$SHOT_DIR"
cd ${TL_DIR:-/home/user/tidelight}
flock $S/look.lock timeout 300 xvfb-run -a -s "-screen 0 1600x900x24" godot --path . --audio-driver Dummy --resolution 1600x900 res://scripts/test/look.tscn -- "--look=$1" 2>&1 | grep -v "^Vulkan\|^Godot Engine\|leaked\|^   at\|^$\|orphan" | grep -i "error\|warn\|missing" | head -20
rm -rf "$XDG_DATA_HOME"
