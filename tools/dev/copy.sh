#!/bin/bash
# copy.sh <name> : a copy of the scripts in $S/copy_<name>, for long runs while the project is being worked on (the heavy folders are links)
. "$(dirname "$0")/env.sh"; D=$S/copy_$1; mkdir -p $D; cd $P
for q in scripts shaders data .godot; do rm -rf "${D:?}/$q"; cp -r $q $D/; done; cp project.godot main.tscn export_presets.cfg $D/
for q in art audio fonts models; do [ -e $D/$q ] || ln -s $P/$q $D/$q; done
