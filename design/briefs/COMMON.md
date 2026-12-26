# Working on Tidelight: read this first

Tidelight is a Godot 4.5 tower defence game for Windows, seen from one locked camera angle (looking down 46 degrees, fov 34).
You protect a tiny lighthouse from the sea. Day is for exploring and building, night is tower defence against sea creatures.
Everything in the world is a real 3D model built by Python scripts in Blender.

## The look (this matters most)
The paintings in `art/scenes/*.jpg` are the target for what the finished game must look like. Study them with the Read tool before
you start: `day_base.jpg`, `four_islands.jpg`, `fort_night.jpg`, `quiet_reef.jpg`, `sunken_garden.jpg`. Enlarged study crops are in
`/tmp/claude-0/s/398655380597/scratchpad/ref/` (cliff_day_a/b/c, rim_plants_a/b, plants_front, plants_right, shrubs_left, road_day,
platform_day, water_shallow, water_open, coral_day, waterfall_day, cliff_night_a/b, path_night, garden_isle, gold_tree, vines_wisteria,
north_isle). They are for looking at only. NEVER cut up, trace onto a texture, or paste any part of a painting into the game:
build your own work that looks like it.

What the paintings have in common:
- Dark slate rock in tall, leaning, sharp-edged columns; pale warm light on the top edges, deep blue-black cracks between them.
- Golden-olive moss over every rim, spilling down the faces; bushes, ferns, white flowers with yellow middles, hanging vines, wisteria.
- Warm tan-pink flagstones with dark thin joints; chunky pale kerb blocks; rope posts; brass lanterns with amber glass.
- Emerald and teal water with thin white current lines curling round the rocks, lacy foam at their feet, pink branching coral.
- Rich contrast: bright warm light, cool dark shadow, lots of small crisp detail everywhere. Never flat, hazy or empty.
Measured colours (sRGB 0..1): rock lit 0.37,0.42,0.45 / mid 0.25,0.31,0.33 / dark 0.09,0.14,0.15; moss lit 0.67,0.55,0.18 / mid 0.40,0.33,0.11 /
dark 0.21,0.19,0.10; leaves lit 0.55,0.62,0.18 / mid 0.28,0.36,0.14; flagstones 0.76,0.61,0.52 to 0.87,0.68,0.55; joints 0.27,0.19,0.10;
kerb tops 0.92,0.78,0.60; deep water 0.02,0.25,0.31; mid water 0.03,0.37,0.40; shallows 0.06,0.52,0.50 to 0.10,0.61,0.58.
Light rule: clean amber light = good. Orange-red fire = bad humans. No light, broken light, or violet-black smoke = corrupted creatures.
Characters: the Keeper (old lighthouse keeper, blue coat, white beard) and the girl (yellow raincoat, brass goggles) with her seal.

The game shows 24 pixels per metre zoomed out, about 45 on trips, 80 up close. Detail smaller than 3 cm is wasted; shapes must read
clearly at 45 pixels per metre. The people are 1.5 to 1.9 m tall and chunky.

## Your working copy
Work ONLY in your own copy: `/tmp/claude-0/s/398655380597/scratchpad/work/<your name>` (your task gives the name). It is a git branch
of its own (`work/<your name>`); commit there as you go:
`git add -A && git -c user.name=build -c user.email=build@localhost commit -m "..."`.
Do not change /home/user/tidelight (the live project) or anyone else's copy. Do not push, publish or upload anything. No network is needed.
Only create or change the files your task gives you. If you think another file must change, say so in your report instead.

## Tools
- Godot: `godot` is on PATH. After adding or changing models, textures, audio or `class_name` scripts, run in your copy:
  `godot --headless --path . --import 2>&1 | grep -i error` (nothing printed = good; it also reports script errors).
- Blender is a Python module: `/tmp/claude-0/s/398655380597/scratchpad/bvenv/bin/python <script>.py -- <names>` run from `blender/`.
  "Draco" or "MeshOptimizer" ERROR lines are harmless. Read `blender/kit.py` first: it has the shared parts (box, cyl, tube, lathe, sheet,
  rope, lantern, ...), the material list PAL, vertex colouring with baked shade (colorize) and export. Look at `blender/creatures.py` and
  `blender/nights.py` for how models and animations are put together. Blender is Z up, Godot is Y up: Godot (x, y, z) = Blender (x, -z, y).
  Fronts face -Y in Blender. Origin on the ground under the model. Do not edit kit.py; put new materials into PAL from your own script
  (`kit.PAL["name"] = (...)`) and new helpers in your own file.
- Models carry their colours in vertex colours (attribute "Col"); there are no UV textures on them. In Godot `ModelLib.make("name")` loads
  `res://models/name.glb` and gives it the game's shaders. Materials whose name starts with `leaf` or `petal` get `shaders/plant3d.gdshader`
  (wind and light through the leaf); all others get `shaders/model3d.gdshader`.
- Pictures of models under the game's own light, at game scale, in about 10 seconds:
  `TL_DIR=<your copy> /tmp/claude-0/s/398655380597/scratchpad/look.sh "a,b,c;ppm=45;bg=moss;out=name" <folder for pictures>`
  Options are listed at the top of `scripts/test/look.gd` (ppm, n, cluster, bg=moss|rock|sand|water|stone, night, dusk, anim, t, pitch, yaw).
- Pictures of the real game (30 to 90 seconds, one at a time, everyone shares the queue, so take several pictures per run):
  `TL_DIR=<your copy> SHOT_DIR=<folder> /tmp/claude-0/s/398655380597/scratchpad/shoot.sh "home=3;cam=home;snap=a;cam=0,8,30;snap=b" 1600x900 <logname>`
  The step list is at the top of `scripts/test/shooter.gd`.
- Look at every picture you make with the Read tool and be hard on it. Compare it with the painting crops side by side. Go round again until
  you would be proud to put it next to the painting. A model that only looks fine up close at an angle the game never uses is not done.
- The machine has 4 cores shared by several builders. Long commands: run in the background with output to a log. Keep saves apart by setting
  `XDG_DATA_HOME` to a folder of your own for any run of the game you start yourself.
- Python with numpy, scipy and Pillow: `python3`. Blender's Python has numpy but not scipy or Pillow.

## House style
GDScript: tabs, typed where it helps, short plain comments that say why; never comments that mark a change. No placeholder art, no TODOs, no
half-finished features. Text the player reads is plain, warm British English, short sentences, no jargon.
Put no names of real people, no email addresses, no names of AI models or tools in files or commit messages.

## Your report
Say what you built, the files, what you checked and how, and anything that is not finished or that you could not check. Do not claim a check
you did not make.
