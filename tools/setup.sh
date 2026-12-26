#!/bin/bash
# setup.sh   put the tools back on a fresh machine: Godot, its export templates for Windows and Linux, Blender as a Python module, what slim.py needs,
# and the models, which are taken out of the build in PLAY/.
set -e
export TL_S=${TL_S:-/tmp/claude-0/s/398655380597/scratchpad}
HERE=$(cd "$(dirname "$0")/.." && pwd)
V=4.5.1-stable; U=https://github.com/godotengine/godot/releases/download/$V
mkdir -p $TL_S/logs $TL_S/shots $TL_S/userdata $TL_S/dl
[ -d /home/user/tidelight ] || { cp -r "$HERE" /home/user/tidelight; rm -rf /home/user/tidelight/.git; }
{ command -v xvfb-run && command -v wine; } > /dev/null || { apt-get update -q; apt-get install -y -q --no-install-recommends wine wine64 xvfb imagemagick; } && true
cp $HERE/tools/*.sh $TL_S/
if ! command -v godot > /dev/null; then
	mkdir -p /opt/godot; cd $TL_S/dl
	curl -fsSLO $U/Godot_v${V}_linux.x86_64.zip; unzip -qo Godot_v${V}_linux.x86_64.zip -d /opt/godot
	ln -sf /opt/godot/Godot_v${V}_linux.x86_64 /usr/local/bin/godot
fi
T=~/.local/share/godot/export_templates/4.5.1.stable
if [ ! -f $T/windows_release_x86_64.exe -o ! -f $T/linux_release.x86_64 ]; then
	mkdir -p $T; cd $TL_S/dl; curl -fsSLO $U/Godot_v${V}_export_templates.tpz
	unzip -qojd $T Godot_v${V}_export_templates.tpz templates/windows_release_x86_64.exe templates/linux_release.x86_64 templates/version.txt; rm -f *.tpz
fi
[ -x $TL_S/bvenv/bin/python ] || { python3.13 -m venv $TL_S/bvenv; $TL_S/bvenv/bin/pip -q install bpy numpy pillow; }
[ -x $TL_S/mv/bin/python ] || { python3 -m venv $TL_S/mv; $TL_S/mv/bin/pip -q install numpy embreex zstandard pillow; }
if [ ! -f $TL_S/mopt/libmeshopt.so ]; then
	mkdir -p $TL_S/mopt; cd $TL_S/mopt; curl -fsSL https://codeload.github.com/zeux/meshoptimizer/tar.gz/refs/tags/v0.25 | tar xz
	g++ -O2 -shared -fPIC -o libmeshopt.so meshoptimizer-0.25/src/*.cpp
fi
cd /home/user/tidelight; mkdir -p build models; touch build/.gdignore
[ -n "$(ls models)" ] || for f in Tidelight_models Tidelight_islands Tidelight_shores; do godot --headless --path . -s res://tools/unpack.gd -- $HERE/PLAY/$f.pck; done
godot --headless --path . --import 2>&1 | grep -iE "error|invalid" || true
echo ready
