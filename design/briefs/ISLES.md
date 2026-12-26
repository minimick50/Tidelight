# Building Tidelight's exploration islands: read this first

Tidelight is a Godot 4.5 tower defence game for Windows, seen from one locked camera angle (looking down 46 degrees, fov 34). By day the girl in the yellow raincoat sails
to small islands with her seal and explores them on foot. There are five; each is a real 3D place built by Python in Blender. The ground (broken slate crags, moss, turf, sand, paved
paths, steps), the sea (it knows the shoreline) and the plants come from a new shared kit made to match the owner's paintings. Your job is to turn ONE island into a place worth exploring: its own character, beautiful set
pieces rebuilt from the paintings, and rich detail everywhere the player walks or looks.

## The look
The paintings in `art/scenes/*.jpg` are the target. Study the ones your task names with the Read tool, enlarging parts with Pillow. Enlarged crops: `/tmp/claude-0/s/398655380597/scratchpad/ref/*.png`. The owner's
prop designs: `ref/design_buildings.png`, `ref/design_creatures.png`, `ref/design_people.png`. They are for looking at only: NEVER cut up, trace onto a texture, or paste any part of a picture into the game.
What they share: dark slate rock in tall leaning columns with pale sunlit edges and golden moss spilling over; warm paved paths with thin dark joints; ancient block-built arches, columns and walls, mossy and broken, with teal and gold
medallions; white flowers, ferns, vines, wisteria, a golden tree; brass lanterns with amber light; emerald water over pale sand with pink coral, thin white lines curling round the rocks; waterfalls with white feet. Rich contrast,
small crisp detail everywhere, never flat, empty or tidy.
Light rule: clean amber light = good. Orange-red fire = bad humans. No light, broken light or violet-black = corruption.
The picture `/tmp/claude-0/s/398655380597/scratchpad/shots/r_sheet.png` shows the home island as the kit builds it today, beside a painting.

## How an island is made
- `scripts/explore/levels.gd` (class Levels, read all of it): DEFS["<your island>"] holds the ground shapes, the set pieces ("pieces": kind, position, turn, scale), the items to find, the creatures and the palette. Metres: x east, z south
  (towards the camera), y up.
- `scripts/test/levelcheck.tscn` turns DEFS into heights and checks that every item can be walked to. Run it after every change to levels.gd: `godot --headless --path . res://scripts/test/levelcheck.tscn` prints
  each island's result (must end "ALL REACHABLE") and writes `blender/levels.json` (heights, pieces, `keep` spots) and `shots/lvl_<id>_walk.png` (the walkable map).
- `blender/explore.py -- <id> fast` builds `models/lvl_<id>.glb`, `data/water/lvl_<id>.bin` and `data/flora/lvl_<id>.bin` in about 15 seconds; without `fast` it bakes finer shade (slower: use it once at the end).
  Read `class Isle`, `STYLE`, `turf_at`, `land_masks`, `lay_paths`, `place_pieces`, `level` and the `pc_*` functions in explore.py, and all of `blender/nature.py` (the ground kit: Land, clad, crag, boulder, stack, rubble, Path, slab, pave, kerb,
  rings, crazy, waterfall, Garden with drop/plant/add, green, sea_garden) and `blender/kit.py` (box, cyl, tube, rope, lathe, sheet, poly_prism, stone_ring, stone_wall, lantern, banner, starfish, barnacles, marker, bevel_edges ...).
- **Everything you add goes in your own file `blender/isle_<id>.py`**, which explore.py picks up by itself. It may define:
  - `STYLE = {...}` overrides (paths "flag"/"earth"/"sand", lush, turf, beach_turf, mud, big, skirt, stacks [(x, z, r, h)], coral, weed, wisteria, vines, dry, flowers, shrubs);
  - `pc_<kind>(pc, ...)` functions that replace the shared set piece of that kind on your island;
  - `bare(isle, x, z)` -> True where nothing should grow; `dress(isle)` to build extra things (paving, walls, steps, rocks, props) once the ground is known; `plant(isle, garden)` to place plants by hand.
  It is given `own.X` = the explore module. Do not edit explore.py, nature.py, kit.py, the shaders, or another island's part of levels.gd; if something there stops you, work round it and say so in your report.
- What the model shader gives you for free: bevelled edges show as pale worn edges (so bevel stones, planks and plates 1 to 4 cm with `kit.bevel_edges` or the `bevel` argument); each piece gets a painted surface by the start of its
  material name (stone, slate, roof, tile, flag, kerb, wall / wood, driftwood, bark, rope / brass, bronze, iron, steel, gold, copper, verdigris / teal, cream, cloth, sail, canvas / shell); moss grows on tops where the PAL entry has a moss amount; corners are
  shaded by the bake. Build blocks, planks and plates as separate bevelled pieces, each a little different. Avoid smooth balls and tubes. Glowing things: kit "glass", "window", "flame".
- Plants: names pl_grass_a/b/c, pl_fern_a/b, pl_bush_a/b/c, pl_broad_a/b, pl_flower_w/y/b/p, pl_moss_a/b/c, pl_drape_a/b/c, pl_vine_a/b, pl_wisteria_a/b, pl_reed_a, pl_shrub_a/b, pl_tree_a, pl_tree_gold, pl_coral_a/b/fan/tube/plate, pl_kelp_a, pl_weed_a.
  They are drawn as copies, so use plenty, but in groups with clear ground between, as in the paintings.
- Tides: on a trip the sea falls from +0.45 to -0.35 m and the girl can wade 0.3 m deep. Ground above 0.15 is walkable at high tide, above -0.65 at low tide. The seabed is at -1.9.

## You may also improve the level itself
Within your island's entry in levels.gd you may move or add ground shapes, set pieces, paths, items, dig spots, creatures and notes to make exploring better: a clear landing place, two or three places you can see from afar and want to
reach, a path that loops, something hidden behind or below something else, the low-tide surprise, one small secret. Rules: keep every existing item id (saves use them) and what each gives; add at most three small finds (salvage, glass, dig) and up to three new
notes; keep the size (`rect`) and the day length; every item reachable (levelcheck) and nothing important hidden behind tall rock or a wall from the camera's side (the camera looks north, so things on the north side of tall rock are hidden).
Text the player reads: plain, warm British English, short sentences.

## Your working copy
Work ONLY in your own copy: `/tmp/claude-0/s/398655380597/scratchpad/work/<your name>` (your task gives the name), a git branch of its own; commit as you go:
`git add -A && git -c user.name=build -c user.email=build@localhost commit -m "..."`. Do not change /home/user/tidelight (the live project) or anyone else's copy. Do not push, publish or upload anything. No network is needed.

## Tools
- Fast pictures of the island (ground, sea, plants, set pieces; about 30 to 60 seconds with the rebuild):
  `BUILD=fast TL_DIR=<your copy> /tmp/claude-0/s/398655380597/scratchpad/land.sh "<id>;cam=0,0,62;snap=a;cam=4,8,26;tide=low;snap=b" 1280x720 <folder for pictures>`
  (cam = x, z, distance from the camera to that spot; 62 shows the whole island, 26 is what the player sees while walking; tide=low|high; day, dusk, night; leave BUILD out if nothing changed).
- The real trip in the real game (60 to 120 seconds): `TL_DIR=<your copy> SHOT_DIR=<folder> /tmp/claude-0/s/398655380597/scratchpad/shoot.sh "isle=<id>;wait=2;snap=a" 1280x720 <logname>`; steps are listed at the top of `scripts/test/shooter.gd`.
- The robot explorer walks the whole island and collects everything (a few minutes, run it in the background with a log): set `XDG_DATA_HOME` to a folder of your own, then
  `godot --headless --path . -- --test-explore=<id>`; its last lines say what it could not reach.
- After changing models or scripts: `godot --headless --path . --import 2>&1 | grep -i error` (nothing printed = good).
- `python3 /tmp/claude-0/s/398655380597/scratchpad/palette.py a.png art/scenes/<painting>.jpg` compares brightness, contrast, saturation and fine detail. `python3 /tmp/claude-0/s/398655380597/scratchpad/sheet.py out.png 2 900 a.png b.png` puts pictures side by side.
- 4 cores shared by several builders; the picture tools queue. Put several pictures in one run, keep them at 1280x720 or smaller, and run anything over a minute in the background with a log.

## Working well
First write yourself a short plan of the island as a place: what you see on landing, what draws you on, what each corner holds, which painting each part comes from. Then build the biggest set piece and get it truly right, look at it at distance 26 and 62 next to the painting,
and work outwards. Go round many times. Leave no dead, empty corner and no plain box, tube or ball. A level that only looks fine from far away is not done: the player walks through it at 26 metres.
Budget: at most 160,000 vertices in set pieces and 6,000 plants per island.

## House style
Tabs, short plain comments that say why, never comments that mark a change. No placeholders, no TODOs, no half-finished parts. Put no names of real people, no email addresses, no names of AI models or tools in files or commit messages.

## Your report
What you built, files, level changes, what you checked and how (levelcheck, robot explorer, pictures by day, dusk, low and high tide), and anything not finished or not checked. Do not claim a check you did not make.
