#!/bin/bash
# godot_small.sh   builds the Windows program the game ships with: Godot 4.5.1 without the parts Tidelight never uses (physics, navigation, video, VR,
# networking, screen readers, importers). Vulkan, DirectX 12, OpenGL and OpenGL through ANGLE all stay in. About 15 minutes on four cores.
# Needs: scons, and mingw-w64 set to its posix threads. The result is bin/godot.windows.template_release.x86_64.exe; tools/release.sh picks it up.
# What was learned the hard way: leave "deprecated" on (Image.create needs it), and astcenc (ANGLE needs it).
# After a rebuild run the game's own tests with the new program before anybody gets it: a missing part shows only when a script asks for it.
W=${GODOT_SRC:-/opt/godot-src}; V=4.5.1-stable; G=$W/godot-$V; set -e
mkdir -p $W/deps/angle; cd $W
[ -d $G ] || { curl -sSL -o g.tar.gz https://github.com/godotengine/godot/archive/refs/tags/$V.tar.gz; tar xzf g.tar.gz; }
[ -f deps/angle/libANGLE.windows.x86_64.a ] || { curl -sSL -o deps/angle.zip "https://github.com/godotengine/godot-angle-static/releases/download/chromium%2F6601.2/godot-angle-static-x86_64-gcc-release.zip"; unzip -qo deps/angle.zip -d deps/angle; }
M=$G/bin/build_deps/mesa-x86_64-gcc
[ -d $M ] || { mkdir -p $M; curl -sSL -o deps/nir.zip https://github.com/godotengine/godot-nir-static/releases/download/23.1.9-1/godot-nir-static-x86_64-gcc-release.zip; unzip -qo deps/nir.zip -d $M; }
cd $G
OFF="basis_universal betsy bmp camera csg cvtt dds enet etcpak fbx gltf godot_physics_2d godot_physics_3d gridmap hdr interactive_music jolt_physics jsonrpc ktx lightmapper_rd mbedtls minimp3 mobile_vr mono msdfgen multiplayer navigation_2d navigation_3d openxr raycast tga theora tinyexr upnp vhacd webrtc websocket webxr xatlas_unwrap zip"
X=""; for m in $OFF; do X="$X module_${m}_enabled=no"; done
nice -n 19 scons -j${J:-4} platform=windows target=template_release arch=x86_64 use_mingw=yes production=yes lto=full optimize=speed deprecated=yes minizip=no \
  disable_physics_2d=yes disable_physics_3d=yes disable_navigation_2d=yes disable_navigation_3d=yes disable_xr=yes d3d12=yes angle_libs=$W/deps/angle accesskit=no $X "$@"
