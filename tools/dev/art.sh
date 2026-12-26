#!/bin/bash
# art.sh "<picture>=<model>,<pixels a metre>,<turn>[,corrupt]" ... : the drawing in art/sprites above, the model as the game has it below, side by side in $S/ab/art.jpg. The drawing is what the model has to come up to
#   tools/dev/art.sh crab_main=crab,330,-30,corrupt seal_34=seal,330,30 wild_kelpeel=wild_kelpeel,420,60
. "$(dirname "$0")/env.sh"; cd $P; i=0; L=()
for a in "$@"; do i=$((i+1)); pic=${a%%=*}; IFS=, read -r m ppm yaw how <<< "${a#*=}"
  tools/look.sh "$m;ppm=$ppm;${how:-unit};bg=sand;pitch=-20;yaw=${yaw:-20};out=art_$i" $S/ab; L+=("$pic"); done
python3 - $S/ab "${L[@]}" <<'PY'
import sys
from PIL import Image
o, names = sys.argv[1] + "/", sys.argv[2:]
cols = min(3, len(names)); rows = -(-len(names) // cols)
s = Image.new("RGB", (520 * cols, 640 * rows), (222, 205, 170))
for i, n in enumerate(names):
    x, y = (i % cols) * 520, (i // cols) * 640
    im = Image.open("art/sprites/%s.webp" % n).convert("RGBA"); k = min(500 / im.size[0], 310 / im.size[1]); im = im.resize((int(im.size[0] * k), int(im.size[1] * k)))
    s.paste(im, (x + 10, y + 5), im)
    m = Image.open(o + "art_%d.png" % (i + 1)).convert("RGB"); w, h = m.size; m = m.crop((w // 2 - 480, h // 2 - 300, w // 2 + 480, h // 2 + 300)); m.thumbnail((500, 312)); s.paste(m, (x + 10, y + 322))
s.save(o + "art.jpg", quality=92); print(o + "art.jpg")
PY
