#!/bin/bash
# setup.sh   put the tools back on a fresh machine: Godot, its Windows export template, Blender as a Python module.
set -e
export TL_S=${TL_S:-/tmp/claude-0/s/398655380597/scratchpad}
HERE=$(cd "$(dirname "$0")/.." && pwd)
V=4.5.1-stable; U=https://github.com/godotengine/godot/releases/download/$V
mkdir -p $TL_S/logs $TL_S/shots $TL_S/userdata $TL_S/dl
[ -d /home/user/tidelight ] || { cp -r "$HERE" /home/user/tidelight; rm -rf /home/user/tidelight/.git; }
cp $HERE/tools/*.sh $TL_S/
if ! command -v godot > /dev/null; then
	mkdir -p /opt/godot; cd $TL_S/dl
	curl -fsSLO $U/Godot_v${V}_linux.x86_64.zip; unzip -qo Godot_v${V}_linux.x86_64.zip -d /opt/godot
	ln -sf /opt/godot/Godot_v${V}_linux.x86_64 /usr/local/bin/godot
fi
T=~/.local/share/godot/export_templates/4.5.1.stable
if [ ! -f $T/windows_release_x86_64.exe ]; then
	mkdir -p $T; cd $TL_S/dl; curl -fsSLO $U/Godot_v${V}_export_templates.tpz
	unzip -qojd $T Godot_v${V}_export_templates.tpz templates/windows_release_x86_64.exe templates/version.txt; rm -f *.tpz
fi
[ -x $TL_S/bvenv/bin/python ] || { python3.13 -m venv $TL_S/bvenv; $TL_S/bvenv/bin/pip -q install bpy numpy pillow; }
cd /home/user/tidelight && godot --headless --path . --import 2>&1 | grep -iE "error|invalid" || true
echo ready
