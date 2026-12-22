# Working on Tidelight

Godot 4.5.1, models made in Blender (as a Python module) by the scripts in `blender/`.

## On a fresh machine
Clone the repository to /home/user/tidelight-repo and run `tools/setup.sh`. It copies the project to
/home/user/tidelight (the working copy) and installs Godot, the Windows export template and Blender.
Work in /home/user/tidelight, then copy changed files into the clone, commit and push to main.
`TL_S` is the folder for logs and pictures. Pictures need a software Vulkan driver at /opt/lavapipe.

## Designs
- `design/boards/`: the design sheets for enemies, friends, pets and islands. `design/design_*.png`: towers, buildings, creatures, people.
- `art/scenes/`: the paintings the finished game should look like. `design/briefs/`: what each group of models needs.
- Artwork is what the models aim for. It is never cut up or pasted into the world.
- Clean light is warm; violet is only for corrupted creatures. Every pad takes every defence. The camera angle is locked.

## Models
`tools/rebuild.sh creatures` (also `things`, `people`, `nights`, `isles`, `home`), then import:
`godot --headless --path . --import`. One island: `blender/explore.py -- reef`. Add `fast` for quick shading while trying things out.
Run `res://scripts/test/levelcheck.tscn` after changing an island's layout; it must end ALL REACHABLE.

## Pictures from the real game
`SHOT_DIR=<folder>/ tools/shoot.sh "home=9;cam=home;snap=day;night=9;wait=6;snap=night" 1280x720 <log>`
(steps are listed at the top of scripts/test/shooter.gd; `GFX=0..3` picks the graphics level).

## Tests
`godot --headless --path . -- <test>`, each with its own XDG_DATA_HOME so saves never mix:
- `--test-flows` trip, fishing, saving, losing and retrying
- `--test-clicks` real mouse from New Game to the first night, then every page checked for buttons off the screen; `--test-clicks=2` the pages of chapter 2 and the panels at the pads
- `--test-monkey=<seed>,<day>,<seconds>` random input; look for STUCK, DEAD BUTTON, SCRIPT ERROR
- `--test-play=<days>[,<seed>[,gentle|normal|fierce[,<first day>[,<brass>]]]]` plays from New Game with only mouse and keys and reports whatever does not answer (about 1 minute a day)
- `--test-tide=<1|11|21|31>` ten days of the morning's washed-up things and letters; `--test-book` turning the Journal's pages with real clicks
- `--test-trader=<first visit>,<last visit>` (0 to 12; nothing = all) the trader's shop, every offer and effect, with the real mouse too
- `--test-chapter=<1|2>` the end of a chapter: what is shown, what is saved, where it goes next
- `--test-named=<from day>,<to day>` the creatures with names
- `--test-explore=<reef|wreck|gulls|garden|drowned|heron|cove>` a bot walks the island
- `--test-sim2=<first day>[,<nights>[,<brass>[,<glass>[,<level>]]]]` chapter 2 played by a simple player from any day on; run four side by side (23,5  28,5  33,4  37,4)
- `--test-sim` all 20 nights of chapter 1, about 8 minutes; `--test-last=<health>` night 20 from the newest save
- `--test-hitch` stutter; `--test-perf` (with a window) what a frame costs
Button presses made in code do not prove a page works: always run `--test-clicks` too.

Frame cost to stay near (day 11): 1.0M triangles and 900 draws seen, 0.85M and 760 for shadows, 135 MB of textures.

## Releasing
1. `godot --headless --path . --export-release "Windows Split" build/split/Tidelight.exe`
2. After any model change: `godot --headless --path . -s res://scripts/test/packmodels.gd`
3. Test the packs: put a copy of the Linux Godot program, named Tidelight, beside the two .pck files and run the tests with it.
4. Copy the exe and all three .pck files (what goes in the second model pack is listed in packmodels.gd) to `PLAY/` in the clone, commit, push. GitHub refuses files over 100 MB.
Players download https://github.com/minimick50/Tidelight/archive/refs/heads/main.zip

## The trader
scripts/game/trader.gd (class Trader) holds her days, goods, prices, page and the things she leaves on the island. One-night helps are asked
for with Trader.on("heads") and so on, in director.gd and tower.gd. State: G.state.wen. Models: blender/trader.py. Shop pictures are taken from
the models by scripts/test/wares.tscn. `--test-trader` buys every offer on every visit and checks what it does.

## What the tide brings
scripts/game/flotsam.gd (class Flotsam): the spots, the things, the girl fetching them, and LETTERS (12, shown in the Journal under Notes).
Models: blender/flotsam.py. `--test-tide` checks every spot on every day and fetches everything with the real mouse.

## Creatures with names
Nights.NAMED: one comes last in the last wave of six nights, in place of ordinary creatures worth the same. `--test-named` plays each one.

## Happenings
scripts/explore/happening.gd (class Happening): one thing going on ashore on each visit after the first, and Osk on Gull Rocks from day 17 once his
last letter is read. `--test-happen[=island]` plays them all. New sounds are made by tools/sounds.py.

## How hard the nights are
G.NIGHT_LEVELS (Settings: Nights). Measured with --test-play: on Normal a half-upgraded island stops the boss about 2 m from the door; on Fierce a fully
upgraded one stops it about 7 m away and a half-upgraded one loses. Fierce takes roughly a third of the Light on the late nights.

## Still to do
1. Nobody has listened to the new sounds yet.
2. Chapter 2 (days 21 on) is only designed, in DESIGN_120_DAYS.md.

## Chapter 2 (days 21 to 40)
- Nights: scripts/game/nights.gd. From day 21 each night names its own mixture (`mix`) and what must be in it (`must`). Four waves (Director.waves_of).
- Lanes: `landing` (boats and swimmers, joins the South Road) and `channel` (ships, never land) in map.gd; zone 8 is the Skerries, pads 17 to 21.
- Ships, fire, nets and buoys: the "chapter 2" part of director.gd, `_sail`, `_torch` and `net` in enemy.gd, `ignite` and `douse` in tower.gd. The Keeper puts
  fires out as a job in Game._run_jobs, and rows to the Skerries for anything there.
- Masterworks: G.MASTER, G.MASTER_COST; `master` on Tower and in the saved towers.
- Models: blender/deep.py (creatures), raiders.py (people and ships), towers2.py (Anchor Mortar, Net Caster, what they throw), crew.py (the Navigator, her hut,
  the otter, the eel), pieces2.py and isle_heron.py, isle_cove.py (the islands). Materials called fire and fire_core use shaders/fire3d.gdshader.
- Portraits: `res://scripts/test/wares.tscn -- --chapter2`. Pictures for cards and cutscenes (skerries, cinder_queen, heron_point, raiders_cove) were taken in the game.
- Lights: clean amber = good. Fire = the raiders. No light or violet = corruption.
