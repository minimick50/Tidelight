#!/bin/bash
# quality.sh : nothing in the game may ever get worse to look at or listen to. quality.json holds how much detail everything has: the triangles of every model
# (close up and from afar), its bones and movements, the size of every picture, the quality of every sound, the graphics settings.
#   check                  is anything lower than it was? release.sh will not make a build while there is
#   keep                   something became better or is new: from now on that is the least it may be
#   accept <name[,name...]> "<why>"  only for something that was taken out because nothing uses it, or replaced by something that LOOKS BETTER in pictures side by side
#   pictures [name ...]    the views in design/reference (how the game looked on 25 December 2026) taken again, side by side with the old ones: $S/quality/*.png. Look at them
. "$(dirname "$0")/env.sh"; Q=$S/quality; mkdir -p $Q; cd $P
measure() { rm -f $Q/models.json; timeout 120 godot --headless --path . -s res://tools/dev/quality.gd -- $Q/models.json > $S/logs/quality.log 2>&1; [ -s $Q/models.json ] || { echo "THE MODELS COULD NOT BE MEASURED: $S/logs/quality.log"; return 1; }; python3 $DEV/quality.py measure $Q/models.json $Q/now.json; }
case $1 in
check) measure && python3 $DEV/quality.py check $Q/now.json ;;
keep) measure && python3 $DEV/quality.py keep $Q/now.json ;;
accept) measure && python3 $DEV/quality.py accept $Q/now.json "$2" "$3" ;;
pictures) shift; $DEV/views.sh $Q/new "$@"; python3 $DEV/quality.py pictures $P/design/reference $Q/new $Q "$@" ;;
*) sed -n '2,8p' $0 ;;
esac
