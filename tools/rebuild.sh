#!/bin/bash
# rebuild.sh [group ...]   rebuild the game's Blender models three at a time, then report what failed. Groups: home things creatures people nights isles
S=${TL_S:-/tmp/claude-0/s/398655380597/scratchpad}; D=${TL_DIR:-/home/user/tidelight}; P=$S/bvenv/bin/python
cd $D/blender; mkdir -p $S/logs
G="${*:-home things creatures people nights isles}"
job() { # script args...
  n=$(echo "$*" | tr ' /' '__'); a=("${@:2}"); [ ${#a[@]} = 0 ] && a=(all); $P "$1" -- "${a[@]}" > $S/logs/rb_$n.log 2>&1; r=$?
  bad=$(grep -E "Error|Traceback" $S/logs/rb_$n.log | grep -v "MeshOpt\|Draco" | head -2)
  [ -n "$bad" -o $r != 0 ] && { echo "FAILED $* ($r)"; tail -5 $S/logs/rb_$n.log; }
  true; }
export -f job; export S P
L=$S/logs/rb_jobs.txt; : > $L
for g in $G; do case $g in
  home) printf 'world.py road west gale north\nworld.py plaza\nworld.py pads\nworld.py dock\nworld.py island %s\n' "$FAST" >> $L;;
  things) printf 'buildings.py\ntowers.py\ntowers2.py\ntowers3.py\npieces3.py\npieces8.py\nrooms.py\nlandmarks.py\nplants.py\nlife.py\ntrader.py\nflotsam.py\nwest.py\nnorth2.py\npieces4.py\npieces5.py\npieces6.py\nharbour.py\n' >> $L;;
  creatures) printf 'firsts.py\ndeep.py\nraiders.py\nfleet.py\nstorm.py\nnorth.py\nice.py\ntheatre.py\nmangrove.py\nbones.py\nmoonside.py\ngale.py\nraiders2.py\nstrays.py\nlast.py\n' >> $L;;
  people) printf "heroes.py\npets.py\ncrew.py\nfolk.py\ngifts.py\n" >> $L;;
  nights) printf 'nights.py\n' >> $L;;
  isles) for l in reef wreck gulls garden drowned heron cove kites stormhead town stair winter theatre mangrove bones pear moonwell abbey yard; do echo "explore.py $l $FAST" >> $L; done; echo "explore.py items" >> $L;;
  *) echo "$g" >> $L;;
esac; done
touch $S/logs/rb_start
xargs -P ${JOBS:-3} -I{} bash -c 'job {}' < $L
twice=$(tr '/' '_' < $L | sed 's/^ *//;s/ *$//;s/ /_/g' | sed "s#^#$S/logs/rb_#;s#\$#.log#" | xargs grep -h "^EXPORTED" 2>/dev/null | awk '{print $2}' | sort | uniq -d)
[ -n "$twice" ] && { echo "MADE BY TWO SCRIPTS (the later one wins, take one out):" $twice; exit 1; }
cd ..; tools/finish.sh $(find build/glb -name '*.glb' -newer $S/logs/rb_start | xargs -rn1 basename | sed 's/\.glb$//')
