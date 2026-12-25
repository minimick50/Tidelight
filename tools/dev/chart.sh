#!/bin/bash
# chart.sh take [isle ...] : the picture of each island for the page of the boat, taken in the game, into $S/ab/sc_<isle>.png. Look at them
# chart.sh keep isle ...   : those become art/scenes/<its picture>.jpg. After anything that changes how an island looks. (The town lies under water and has a picture of its own)
. "$(dirname "$0")/env.sh"; H="bars=off;hud=off;hide=ExpHazard"
declare -A Q=(
[reef]="isle=reef,12;$H;tday=0.5;eye=3.4,3.4,15.2,-1.2,4.2,-6,50"
[wreck]="isle=wreck,12;$H;tday=0.5;eye=-6.2,3.2,13.6,2.2,2.8,-6,50"
[gulls]="isle=gulls,14;$H;tday=0.45;eye=-1.0,8.6,21.0,0.2,3.6,-6,50"
[garden]="isle=garden,14;$H;tday=0.5;eye=6.6,6.4,10.6,-1.4,1.6,-3.6,50"
[drowned]="isle=drowned,19;$H;tday=0.4;eye=-4.6,3.2,12.4,0.8,6.4,-9,52"
[heron]="isle=heron,26;$H;tday=0.62;lit=all;wait=1.7;eye=-5.4,3.8,11.0,1.4,5.0,-6,50"
[cove]="isle=cove,33;$H;tday=0.6;eye=-2.6,3.4,10.4,1.0,2.6,-6,50"
[kites]="isle=kites,45;$H;lit=all;wait=3;tday=0.55;eye=9,5.0,14,0,5.4,-9,46"
[stormhead]="isle=stormhead,52;$H;tday=0.5;eye=-3.2,8.6,-1.6,3.6,6.4,-11.2,50"
[stair]="isle=stair,72;$H;wait=1;eye=-9.4,3.0,27.6,0.8,5.0,-6,46"
[winter]="isle=winter,82;$H;bare;tday=0.6;eye=-3.4,4.6,9.6,1.6,3.0,-2.0,48"
[theatre]="isle=theatre,85;$H;tday=0.5;eye=3.2,4.0,8.6,-0.2,4.0,-5.0,50"
[mangrove]="isle=mangrove,89;$H;tday=0.62;eye=-4.4,4.0,8.4,1.0,4.6,-5.0,50"
[bones]="isle=bones,93;$H;tday=0.5;eye=-3.0,4.2,9.8,2.4,3.8,-3.6,50"
[pear]="isle=pear,97;$H;tday=0.5;eye=3.8,6.0,9.5,0.4,6.2,-4.4,48"
[moonwell]="isle=moonwell,101;$H;tday=0.5;lit=all;eye=2.4,8.2,1.0,-0.2,6.4,-8.6,50"
[abbey]="isle=abbey,106;$H;bare;tday=0.3;wait=1.5;eye=-2.4,5.0,8.6,0.3,3.6,-9.6,52"
[yard]="isle=yard,113;$H;tday=0.5;eye=0.0,5.2,17.5,0.0,2.6,-3.0,54"
)
w=$1; shift; [ $# = 0 ] && set -- "${!Q[@]}"
case $w in
take) a=(); for n in "$@"; do a+=("size=1;${Q[$n]};wait=0.5;snap=sc_$n"); done; RES=1600x900 GFX=${GFX:-2} $DEV/shot.sh "${a[@]}" ;;
keep) for n in "$@"; do f=$(python3 -c "import re,sys; s=open('$P/scripts/explore/levels.gd').read(); print(re.search(r'\\n\\t\"$n\": \\{.*?\"scene\": \"(\\w+)\"', s, re.S).group(1))"); convert $S/ab/sc_$n.png -quality 90 -sampling-factor 4:4:4 $P/art/scenes/$f.jpg && echo "$n -> $f.jpg"; done ;;
esac
