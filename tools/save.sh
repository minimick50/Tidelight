#!/bin/bash
# save.sh "<message>"   put the work so far on GitHub without a new build: PLAY stays the last release. For long jobs, so that nothing is lost.
# (Models are not kept in the repository: tools/rebuild.sh makes them again from blender/.)
T=/home/user/tidelight; R=/home/user/tidelight-repo; set -e
cd $T; for d in scripts shaders blender art audio data design fonts tools docs; do rm -rf $R/$d; done
tar c --exclude=__pycache__ --exclude=design/tex scripts shaders blender art audio data design fonts tools docs project.godot export_presets.cfg main.tscn | tar x -C $R
tools/push.sh "$1"
