#!/bin/bash
# finish.sh model ... (or: all)   from what Blender left in build/glb to models/<name>.scn, the form the game keeps and ships:
# blender/slim.py trims it, Godot reads it in a small project of its own (with tools/bake.gd), tools/squeeze.py packs it tight.
S=${TL_S:-/tmp/claude-0/s/398655380597/scratchpad}; D=${TL_DIR:-/home/user/tidelight}; P=$S/mv/bin/python; O=$S/oven; export TL_S=$S
cd $D; [ "$*" = all ] && set -- $(ls build/glb/*.glb | xargs -n1 basename | sed 's/\.glb$//'); [ $# = 0 ] && exit
mkdir -p $O/models $O/tools $O/out models; cp tools/bake.gd $O/tools/; [ -f $O/project.godot ] || cat > $O/project.godot <<'X'
config_version=5
[application]
config/name="oven"
[importer_defaults]
scene={
"import_script/path": "res://tools/bake.gd",
"meshes/create_shadow_meshes": false,
"meshes/ensure_tangents": false,
"meshes/generate_lods": false
}
X
printf '%s\n' "$@" | OMP_NUM_THREADS=1 xargs -P${JOBS:-4} -n${EACH:-1} $P blender/slim.py | tee $S/logs/slim.log | grep -v "already done"
rm -rf $O/models/* $O/.godot/imported $O/out/*; for m in "$@"; do ln build/glb/$m.glb $O/models/ 2>/dev/null || cp build/glb/$m.glb $O/models/; done
godot --headless --path $O --import 2>&1 | grep -iE "error|invalid" -A2 | head
for m in "$@"; do f=$(ls $O/.godot/imported/$m.glb-*.scn 2>/dev/null) && mv $f $O/out/$m.scn || echo "NOT MADE: $m"; done
$P tools/squeeze.py models $O/out/*.scn
