#!/bin/bash
# old_card.sh "steps" [name] : a picture (scripts/test/shooter.gd) drawn with OpenGL, as on a computer without Vulkan or DirectX 12
cd "$(dirname "$0")/.."
log=$(mktemp)
timeout ${T:-110} xvfb-run -a -s "-screen 0 1920x1080x24" godot --path . --rendering-method gl_compatibility --rendering-driver opengl3 --audio-driver Dummy --resolution 1280x720 -- "--test-shoot=$1" --gfx=${GFX:-1} > "$log" 2>&1
echo "$(grep -c 'Too many instances' "$log") too many"
grep "ERROR\|SHADER\|SCRIPT\|picture" "$log" | grep -v "Too many\|in use\|leaked\|Screen space AA" | sort | uniq -c | head -8
rm -f "$log"
