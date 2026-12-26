# Rebuilding Tidelight's models: read this first

Tidelight is a Godot 4.5 tower defence game for Windows, seen from one locked camera angle (looking down 46 degrees, fov 34).
You protect a tiny lighthouse from the sea. Day is for exploring and building, night is tower defence against sea creatures.
Everything in the world is a real 3D model built by Python scripts in Blender. The ground, sea and plants have just been rebuilt to match the
paintings (`/tmp/claude-0/s/398655380597/scratchpad/shots/r_sheet.png` shows the new home island by day, dusk and night beside a painting).
The older models now look plain and smooth beside them. Your job is to rebuild one group of models so they are as rich as the designs.

## The designs are the target
- The owner's own design sheets are the authority on what each thing looks like. Enlarged sheets are in
  `/tmp/claude-0/s/398655380597/scratchpad/ref/`: `design_towers.png`, `design_buildings.png`, `design_creatures.png`, `design_people.png`
  (single pictures are in `art/sprites/<name>.png`). The paintings in `art/scenes/*.jpg` show the same things standing in the world.
  Study yours closely with the Read tool before you start, enlarging parts of them with Pillow, and list for yourself every feature of each one: silhouette,
  proportions, materials, small parts, wear. Then build ALL of it in 3D.
- They are for looking at only. NEVER cut up, trace onto a texture, or paste any part of a picture into the game.
- What the designs share: chunky, slightly exaggerated shapes with thick timbers and heavy stone; layered parts (straps over beams, rivets on
  straps, rope round posts, caps on corners); overlapping armour plates and planks, never one smooth ball or tube; barnacle clusters, kelp, starfish, moss and
  coral as dressing; warm golden brass, orange-brown timber, violet-grey stone, sea-teal cloth and paint with a cream wave emblem; amber light.
- The owner has been clear: flat, plain or toy-like shapes are not good enough. Rich silhouettes and many crisp small parts are what they want.
Light rule: clean amber light = good. Orange-red fire = bad humans. No light, broken light, or violet-black = corrupted creatures.

## Scale and budget
The game shows 24 pixels per metre zoomed out, about 45 in normal play, 80 up close. Everything is seen from above at 46 degrees, so tops, roofs, shells,
hats and shoulders matter most, then fronts; undersides and backs of buildings are never seen (but towers, creatures and people turn round).
Detail smaller than 2 cm is wasted; the main shapes must read clearly at 45 pixels per metre. Exaggerate small parts (rivets 4 to 5 cm across, ropes 6 to 8 cm
thick, planks with real gaps). Vertex budgets are in your task. The names, sizes, footprints, part names and animation names of existing models are used
by the game: keep them exactly.

## How models work here
- Blender is a Python module: `/tmp/claude-0/s/398655380597/scratchpad/bvenv/bin/python <script>.py -- <names>`, run from `blender/`. "Draco" or
  "MeshOptimizer" ERROR lines are harmless. Blender is Z up; Godot (x, y, z) = Blender (x, -z, y). Fronts face -Y in Blender. Origin on the ground, in the middle.
- Read `blender/kit.py` first, all of it: box, cyl, cone, sphere, torus, tube, rope, sag, lathe, sheet, poly_prism, stone_ring, stone_wall, stone_base,
  flagstones, lantern, banner, flag, starfish, barnacles, gear, marker, part (with parent and pivot, for things that move), anims, export. Raw bmeshes go in with
  `kit._parts[part].chunks.append((bm, material, tint))`; bevel them with `kit.bevel_edges(bm, edges, width)`.
- What the game's shader (`shaders/model3d.gdshader`) does with a kit model, so you get it for free:
  - every bevelled edge shows as a worn, paler edge (shinier on metal). So bevel stones, planks, beams and plates, 1 to 4 cm.
  - each piece gets a painted surface by the START of its material name (table SURFACES in `scripts/units/modellib.gd`): stone, slate, roof, tile: tooled stone;
    wood, driftwood, bark, rope: wood grain running along the piece's longest edge; brass, bronze, iron, steel, gold, copper, verdigris: hammered metal;
    teal, cream, cloth, navy, leather, yellow, sail, canvas, knit: woven cloth; shell, urchin: stony shell. Name new materials to suit. Build planks,
    blocks and plates as separate pieces so each one gets its own grain and its own small change of tint.
  - moss grows by itself on the tops and feet of materials whose PAL entry has a moss amount (last number, 0 to 1).
  - shade in corners is baked by `export(name, ao_dist=...)`; use about 0.3 for small things, 0.7 for buildings. Pieces that overlap and stand proud
    of each other catch this shade and look rich; flush flat pieces do not.
  - materials with an emission colour glow (kit "glass", "window", "flame"), brighter at night.
- PAL colours are the shared palette and are already tuned to the light. Add new materials from your own script (`kit.PAL["shell_moss"] = (...)`).
  Do not edit kit.py, the shaders, or any file your task does not give you. If something there blocks you, work round it and say so in your report.
- Smooth-shaded balls and tubes look like toys here. Prefer facets: low-sided lathes, plates, planks and wedges with bevels, bumpy or bent out of true a little by hand.

## Your working copy
Work ONLY in your own copy: `/tmp/claude-0/s/398655380597/scratchpad/work/<your name>` (your task gives the name). It is a git branch of its own
(`work/<your name>`); commit there as you go: `git add -A && git -c user.name=build -c user.email=build@localhost commit -m "..."`.
Do not change /home/user/tidelight (the live project) or anyone else's copy. Do not push, publish or upload anything. No network is needed.

## Tools
- Godot: `godot` is on PATH. After changing models run in your copy: `godot --headless --path . --import 2>&1 | grep -i error` (nothing printed = good).
- Pictures of models under the game's own light at game scale:
  `TL_DIR=<your copy> /tmp/claude-0/s/398655380597/scratchpad/look.sh "a,b,c;ppm=45;bg=stone;out=name" <folder for pictures>`
  Options are listed at the top of `scripts/test/look.gd`: ppm, n, bg=moss|rock|sand|water|stone, night, dusk, unit (for people and creatures), corrupt (an enemy
  at night), anim=walk;t=0.3, pitch, yaw (turn the models). Use ppm=140 to check your work close up, ppm=45 to judge it.
- Pictures of the real home island with everything standing on it (30 to 60 seconds):
  `TL_DIR=<your copy> /tmp/claude-0/s/398655380597/scratchpad/land.sh "home;cam=0,2,26;snap=a;night;snap=b" 1280x720 <folder for pictures>` (cam = x, z, distance;
  day, dusk, night). It shows no towers, people or creatures.
- Pictures of the real game (60 to 120 seconds): `TL_DIR=<your copy> SHOT_DIR=<folder> /tmp/claude-0/s/398655380597/scratchpad/shoot.sh "home=9;lit=all;cam=home;snap=a" 1600x900 <logname>`;
  the steps are listed at the top of `scripts/test/shooter.gd` (home=<day>, night=<n>, cam, enemies, spawn, fast, hud=off ...).
- The machine has 4 cores shared by several builders and the picture tools queue up: put several pictures in one run, keep them at 1280x720 or smaller, and run anything
  that could take over a minute in the background with its output in a log. Rebuild only the model you are working on.
- Python with numpy, scipy and Pillow: `python3` (for enlarging designs, or putting yours beside them: `python3 /tmp/claude-0/s/398655380597/scratchpad/sheet.py out.png 2 900 a.png b.png`).

## Working well
Build one model fully first, look at it beside its design at ppm 140 and 45, and go round until the likeness is strong; then do the rest at the same level.
Be hard on every picture: would the owner, looking at the design and at yours side by side, say it is the same thing? If parts read as plain
tubes, balls or boxes, or the colours are dull, it is not done. Check animations at a few moments (nothing detached or poking through).

## House style
Python and GDScript in the style of the files around them: tabs, short plain comments that say why, never comments that mark a change. No placeholders, no TODOs,
no half-finished parts. Put no names of real people, no email addresses, no names of AI models or tools in files or commit messages.

## Your report
Say what you built, the files, what you checked and how, and anything not finished or that you could not check. Do not claim a check you did not make.
