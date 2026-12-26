#!/bin/bash
# story.sh take [picture ...] : the pictures of the story and of the pages before the nights, taken in the game with a sky behind them, into $S/ab/st_<picture>.png. Look at them
# story.sh keep picture ...   : those become art/scenes/<picture>.jpg. After anything that changes how home or the great ones look. (The islands for the boat: chart.sh)
. "$(dirname "$0")/env.sh"; H="bars=off;hud=off;hide=Label3D;hide=Marks;pads=off"
FREE="parts=-net1,-net2,-net3,-muzzle,-night_n,-night_h,-night_k,-lampdark"; NETTED="parts=-amber_n,-amber_h,-amber_k,-lamplit"
SIT="who=folk_harald,-2.55,0.15,1.95,8;who=folk_quill,-1.5,0.10,1.85,4;who=folk_astronomer,-0.45,0.10,1.95,0;who=folk_ilse,0.6,0.10,1.85,0;who=folk_pym,1.65,0.05,2.1,-6;who=osk,2.75,0.15,1.95,-12;who=folk_finch,-3.75,1.1,1.7,80;who=folk_bertram,3.85,1.2,2.0,-80;who=folk_pim,3.05,2.6,1.4,-150,talk;who=girl,-2.3,2.75,1.6,150;who=seal,-1.2,2.9,0.9,170;who=engineer,1.2,2.75,1.75,190;who=navigator,0.0,2.75,1.8,175;who=diver,2.1,2.8,1.9,190;who=keeper,-3.3,2.7,1.95,130;who=trader,3.2,-0.5,1.95,-20"
TABLE="home=122,none;wait=1;$H;away=navigator,pim,keeper,engineer,diver,girl,seal;put=try_long_table,0,3.2,1.35,0.98,0;$SIT;dusk=0.74,1;glow=-1.8,4.7,1.4,5,ffbc78,1.5;glow=0.2,4.7,1.4,5,ffbc78,1.7;glow=2.2,4.7,1.4,5,ffbc78,1.5"
declare -A Q=(
[golden_tree]="home=42;$H;dusk=0,0.75;eye=-26,5.6,-3,-34,5.2,-19,46;sky=dusk,-14,5"
[stormhead_lit]="home=60;$H;put=lighthouse_2,-24.6,0.7,17.4,0.95,20;dusk=0.25,0.8;eye=-37,4.6,29,-12,5.6,4,46;sky=dusk,10,4"
[west_winds]="night=50;$H;spawn=ragwing,west,4;spawn=stormwing,gale,0;spawn=ragwing,gale,12;wait=2.2;dusk=0.8,0.3;eye=-15,4.2,13,-27,6.4,0,50;sky=night,17,21,0.7"
[hollow_light]="night=60;$H;spawn=hollow,gale,13;wait=2.0;dusk=0.78,0.3;eye=-27.4,2.8,6.2,-30.4,10.6,-10,54;sky=night,19,30,0.6"
[north_arch]="home=62;$H;dusk=0.0,0.5;eye=7.5,7.4,-10.5,0.6,5.6,-27,46;sky=dusk,-16,6"
[north_night]="night=66;$H;wait=1;eye=20,7.5,-10,3,2.5,-26,46;sky=night,-16,13"
[first_keeper]="night=80;$H;spawn=firstkeeper,wade,41;wait=0.6;eye=-26.0,3.4,8.0,-20.4,5.6,-4,46;sky=night,-15,21"
[first_keeper_lit]="night=80;$H;spawn=firstkeeper,wade,49;wait=0.3;kneel=1,60;who=girl,-16.6,4.7,1.0,250;who=seal,-16.0,5.5,0.7,250;wait=7;eye=-11.6,3.4,8.8,-19.0,5.1,4.4,60;sky=night,24,24"
[late_whale]="night=84,none;$H;spawn=whale,swell,27;wait=3.4;eye=-13.5,2.4,20.0,-20.6,1.0,11.6,46;sky=night,17,11.6,0.5,0.034"
[late_puppeteer]="night=88,none;$H;spawn=puppeteer,west,17;wait=4.6;eye=-9.4,4.4,11.4,-15.6,3.2,4.0,46;sky=night,-17,12.6,0.5,0.034"
[late_tree]="night=92,none;$H;spawn=walkingtree,north,23;wait=2.4;eye=11.4,4.6,-6.4,5.4,4.2,-17.6,48;sky=night,18,18"
[late_organ]="night=96,none;$H;spawn=organfish,landing,47.8;wait=0.35;eye=3.4,4.4,26.6,5.8,2.9,17.8,54;sky=night,16,13,0.5,0.034"
[late_moon]="night=104,none;$H;spawn=moonammonite,gale,19;wait=2.4;eye=-22.4,5.0,0.4,-28.0,4.6,-8.4,50;sky=night,19,17,0.5,0.034"
[late_bird]="night=108,none;$H;spawn=galebird,gale,24;wait=2.4;eye=-20.6,4.4,8.0,-27.2,6.4,-3.0,54;sky=night,-20,26"
[late_lion]="night=112,none;$H;spawn=lionship,channel,22;wait=3.6;glow=21.5,6.0,26.0,16,#ffc090,7;eye=17.6,5.4,29.0,23.2,8.4,20.0,46;sky=night,-17,20"
[late_steamer]="night=116,none;$H;spawn=steamer,landing,31;wait=3.4;eye=9.6,3.6,24.0,17.6,3.0,16.0,50;sky=night,-15,16"
[serpent_netted]="night=100,none;$H;put=serpent,-19.0,-0.1,11.6,1.06,110;$NETTED;glow=-14.0,6.4,17.0,14,#8fdcff,6;glow=-22,4,15,12,#8050ff,3;eye=-12.0,3.4,20.4,-19.0,2.7,11.6,50;sky=night,-17,15"
[serpent_free]="night=100,none;$H;put=serpent,-19.0,-0.1,11.6,1.06,110;$FREE;glow=-14.8,6.6,15.0,16,#ffc070,8;glow=-21,4.4,12.6,10,#ffb050,4;eye=-11.4,3.0,19.4,-18.4,2.7,11.4,50;sky=night,-17,16"
[false_far]="night=118,none;$H;put=falselight,-41,-1.2,21,1.25,55;glow=-40,7.4,23,24,#ffc887,12;eye=-18.0,4.6,7.6,-41,3.0,20.6,36;sky=night,12,10.4,0.5,0.028"
[false_light]="night=120,none;$H;put=falselight,2.6,1.1,34.6,0.92,8;glow=2.6,6.6,38.0,15,#ffc887,7;glow=-2.4,3.4,41.0,13,#9fb8ff,4;eye=-3.2,3.4,48.4,0.6,4.6,30,46;sky=night,-14,17"
[false_broken]="night=120,none;$H;put=falselight,2.6,1.1,34.6,0.92,8;parts=-coat1,-coat2,-coat3;glow=2.6,5.0,38.0,13,#ffc887,5;glow=-2.4,3.4,41.0,13,#9fb8ff,4;eye=-3.2,3.4,48.4,0.6,4.6,30,46;sky=night,14,17"
[home_lights]="night=117;$H;enemies=1;put=serpent,16.6,-0.1,17.4,1.0,-50;$FREE;glow=14.6,6.4,20.4,15,#ffc070,7;glow=-12.6,2.6,21.6,8,#ffb060,4;glow=12.0,2.4,13.6,7,#ffb060,4;glow=25,3.0,-10.6,8,#ffb060,4;eye=6.0,11.0,45.0,1.6,3.4,0,46;sky=night,-17,8.6,0.5,0.034"
[long_table]="$TABLE;eye=-1.3,6.7,8.2,0.15,4.1,0.4,42;sky=dusk,10,4"
[long_table_near]="$TABLE;eye=-3.2,5.5,4.9,1.4,4.3,0.2,40;sky=dusk,10,8"
[glasshouse]="home=94;$H;harbour=all;eye=-9.2,3.1,25.2,-12.9,2.6,18.0,58;sky=day,-20,30,0.7"
[tackle_shop]="home=94;$H;harbour=all;wait=3;eye=14.6,3.6,19.0,12.4,2.6,11.0,46;sky=day,-20,30,0.7"
[diving_platform]="home=94;$H;harbour=all;eye=22.4,3.6,4.4,20.2,2.5,-4.6,46;sky=day,-20,30,0.7"
[lens_works]="home=94;$H;harbour=all;eye=27.6,4.0,-3.0,25.2,3.0,-12.6,46;sky=day,-20,30,0.7"
[skerries]="night=30;$H;spawn=brig,channel,25;spawn=brig,channel,10;spawn=rowboat,landing,20;spawn=rowboat,landing,25;spawn=rowboat,landing,15;wait=1.2;cam=24.0,20.0,38"
[cinder_queen]="night=40;$H;spawn=flagship,channel,30;wait=3.0;great=26;wait=0.4;great=26"
)
w=$1; shift; [ $# = 0 ] && set -- "${!Q[@]}"
case $w in
take) t=$P/models/try_long_table.scn; g=$P/build/glb/try_long_table.glb
  # the table of the supper is not in the game: it is made for the picture and cleared away again
  case "$*" in *long_table*) (cd $P/blender && $S/bvenv/bin/python pieces7.py -- long_table) > $S/logs/table.log 2>&1; (cd $P && tools/finish.sh try_long_table) >> $S/logs/table.log 2>&1; [ -f $t ] || { echo "no table: see $S/logs/table.log"; exit 1; } ;; esac
  a=(); for n in "$@"; do a+=("size=1;${Q[$n]};wait=0.5;bars=off;hide=Label3D;snap=st_$n"); done; RES=${RES:-1600x900} GFX=${GFX:-2} $DEV/shot.sh "${a[@]}"; rm -f "${t:?}" "${g:?}" ;;
keep) for n in "$@"; do convert $S/ab/st_$n.png -quality 90 -sampling-factor 4:4:4 $P/art/scenes/$n.jpg && echo "$n.jpg"; done ;;
esac
