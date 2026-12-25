#!/bin/bash
# views.sh <folder> [name ...] : (J=2 at a time, more is too much beside anything else; MORE=1 leaves the pictures that are there already) the standing views, at the best setting: people, creatures, pets and defences close up, home by day and night in every chapter, all nineteen islands
. "$(dirname "$0")/env.sh"; O=$1; shift; mkdir -p $O; exec 9> $S/build.lock; flock -s 9      # not while release.sh makes the pictures and models anew (9>&- further down: a screen left behind must not keep the lock)
 export DEV S P O
VIEWS=(
"people_1|look|keeper,girl,trader;unit;fit;gap=0.2;pitch=-15;anim=idle"
"people_2|look|engineer,navigator,osk,captain;unit;fit;gap=0.2;pitch=-15;anim=idle"
"people_3|look|folk_astronomer,folk_bertram,folk_finch,cook;unit;fit;gap=0.2;pitch=-15;anim=idle"
"people_4|look|folk_harald,folk_ilse,folk_pim,folk_pym,folk_quill;unit;fit;gap=0.2;pitch=-15;anim=idle"
"raiders_1|look|raider,raiddiver,firepot,skipper;unit;fit;gap=0.2;pitch=-20;anim=walk"
"raiders_2|look|firstkeeper,falselight,diver,suit;unit;fit;gap=0.2;pitch=-20;anim=walk"
"creatures_1|look|crab,bellcrab,urchin,squid,stalker;unit;fit;gap=0.2;pitch=-25;anim=walk"
"creatures_2|look|saltback,strider,wavecrab,ramhead;unit;fit;gap=0.2;pitch=-25;anim=walk"
"creatures_3|look|jestercrab,pipecroc,lacemoth,inkwell;unit;fit;gap=0.2;pitch=-25;anim=walk"
"creatures_4|look|moonammonite,treelobster,wickrat,waxseal,drillmole;unit;fit;gap=0.2;pitch=-25;anim=walk"
"creatures_5|look|organfish,bellowfish,pearpuffer,kingfisher;unit;fit;gap=0.2;pitch=-25;anim=walk"
"great_ones|look|boss,serpent,walkingtree,puppeteer;unit;fit;gap=0.3;pitch=-25;anim=walk"
"animals|look|seal,pup,pet_pebble_puffin,wild_otter,wild_heron;unit;fit;gap=0.15;pitch=-20;anim=idle"
"towers_1|look|harpoon_3,bell_3,lamp_3,watch_4;fit;gap=0.3;pitch=-25"
"towers_2|look|mortar_3,net_3,prism_3,sling_3,kelp_3;fit;gap=0.3;pitch=-25"
"towers_3|look|kettle_3,crane_3,pots_3,fixer_3,rod_3;fit;gap=0.3;pitch=-25"
"towers_4|look|kites_3,horn_3,ice_3,lance_3,tin_3;fit;gap=0.3;pitch=-25"
"towers_5|look|firefly_3,burnglass_3,clock_3,thunder_3;fit;gap=0.3;pitch=-25"
"home_day_1|shot|home=1,none;hud=off;cam=home;wait=1"
"home_day_20|shot|home=20;hud=off;cam=home;wait=1"
"home_day_60|shot|home=60;hud=off;cam=home;wait=1"
"home_day_119|shot|home=119;hud=off;cam=home;wait=1"
"home_close|shot|home=60;hud=off;cam=1.9,3,16;wait=1"
"night_12|shot|night=12;hud=off;cam=home;wait=6"
"night_50|shot|night=50;hud=off;cam=home;wait=6"
"night_110|shot|night=110;hud=off;cam=home;wait=6"
)
for i in reef wreck gulls garden drowned heron cove kites stormhead town stair winter theatre mangrove bones pear moonwell abbey yard; do VIEWS+=("isle_$i|shot|isle=$i,113;hud=off;wait=1"); done
one() { IFS='|' read -r n how st <<< "$1"; X=$S/ck/view_$n; rm -rf "${X:?}"; mkdir -p $X; rm -f "$O/$n.png"; a=(-- "--test-shoot=$st;snap=$n" --gfx=3); [ $how = look ] && a=(res://scripts/test/look.tscn -- "--look=$st;out=$n")
	cd $P; XDG_DATA_HOME=$X SHOT_DIR=$O/ timeout 200 xvfb-run -a -s "-screen 0 1600x900x24" godot --path . --audio-driver Dummy --resolution 1600x900 "${a[@]}" > $S/logs/view_$n.log 2>&1 9>&-; rm -rf "${X:?}"; [ -s $O/$n.png ] || echo "no picture: $n"; ! grep -m2 "Failed loading\|SCRIPT ERROR\|SHADER ERROR" $S/logs/view_$n.log || echo "^^ something was missing while this picture was taken: $n"; }
export -f one
for v in "${VIEWS[@]}"; do n=${v%%|*}; [ $# -eq 0 ] || [[ " $* " == *" $n "* ]] || continue; [ -n "$MORE" ] && [ -s "$O/$n.png" ] && continue; printf '%s\0' "$v"; done | xargs -0 -P${J:-2} -I{} bash -c 'one "$1"' _ {}
