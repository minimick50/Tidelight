# Working on Tidelight

Godot 4.5.1, models made in Blender (as a Python module) by the scripts in `blender/`.

## On a fresh machine
Clone the repository to /home/user/tidelight-repo and run `tools/setup.sh`. It copies the project to /home/user/tidelight (the working copy),
installs Godot, the Windows export template, Blender and the tools slim.py needs, and takes the models out of PLAY/Tidelight_models.pck.
Work in /home/user/tidelight. `TL_S` is the folder for logs and pictures. Pictures need a software Vulkan driver at /opt/lavapipe.

## Designs
- `design/boards/`: the design sheets for enemies, friends, pets and islands. `design/design_*.png`: towers, buildings, creatures, people.
- `art/scenes/`: the paintings the finished game should look like. `design/briefs/`: what each group of models needs.
- Artwork is what the models aim for. It is never cut up or pasted into the world.
- Clean light is warm; violet is only for corrupted creatures. Every pad takes every defence. The camera angle is locked.

## Models
From Blender to the game: `blender/<script>.py` leaves a rough model in build/glb, `blender/slim.py` trims it, Godot reads it in a project of its own
with `tools/bake.gd`, `tools/squeeze.py` packs it, and the result is models/<name>.scn, the only form the game knows. One command does it all:
- `tools/mk.sh towers.py harpoon_3 bell_1`   `tools/mki.sh cove,reef [fast]` (home = the home island)   `tools/rebuild.sh creatures` (also `things`, `people`, `nights`, `isles`, `home`)
- `tools/finish.sh <model ...>` does the part after Blender again.

What slim.py does, so that nothing it relies on is broken by accident:
- Faces that neither the camera nor the sun and moon can reach are left out. The camera angle, the sun's path (World.sky_light) and how far things that
  never turn are turned (FIXED in slim.py) are written into it: change one of those and the models must be finished again.
- All ordinary materials become one (`all`); a point's material number is in UV2.y, and data/palette.json with ModelLib.SURFACES and WEAR says how each looks.
  A new kind of material needs a new shader only if it moves or is see-through.
- Islands are cut into 12 m squares. Every piece has simpler versions for far away; `lod` in Gfx.LEVELS is how many pixels they may be off by.

Run `res://scripts/test/levelcheck.tscn` before building an island whose layout has changed; it must end ALL REACHABLE. Beaches and ramps between about 0.3 and 0.6 m
high lie exactly at high water and turn into a sheet of white foam: keep them under 0.2 or over 0.62.

## Pictures and other files
`tools/art.gd` puts new pictures into the form the game keeps: PNG becomes WebP with the same pixels, JPG stays as it is, the painted surfaces
(blender/paint_tex.py writes them to design/tex) become art/tex/*.res. `Art.tex("scenes/tides")` finds any of them, and warns "missing art" when there is none.

## Pictures from the real game
`SHOT_DIR=<folder>/ tools/shoot.sh "home=9;cam=home;snap=day;night=9;wait=6;snap=night" 1280x720 <log>`
(steps are listed at the top of scripts/test/shooter.gd; `GFX=0..3` picks the graphics level).

## Tests
`godot --headless --path . -- <test>`, each with its own XDG_DATA_HOME so saves never mix:
- `--test-flows` trip, fishing, saving, losing and retrying
- `--test-clicks` real mouse from New Game to the first night, then every page checked for buttons off the screen; `--test-clicks=2` and `=3` the pages of chapters 2 and 3 and the panels at the pads
- `--test-monkey=<seed>,<day>,<seconds>` random input; look for STUCK, DEAD BUTTON, SCRIPT ERROR
- `--test-play=<days>[,<seed>[,gentle|normal|fierce[,<first day>[,<brass>]]]]` plays from New Game with only mouse and keys and reports whatever does not answer (about 1 minute a day)
- `--test-tide=<1|11|21|31|41|51>` ten days of the morning's washed-up things and letters; `--test-book` turning the Journal's pages with real clicks
- `--test-trader=<first visit>,<last visit>` (0 to 22; nothing = all) the trader's shop, every offer and effect, with the real mouse too
- `--test-chapter=<1|2|3>` the end of a chapter: what is shown, what is saved, where it goes next
- `--test-daybreak` the mornings on which something new opens, reached from the night before, and the new things used at once
- `--test-named=<from day>,<to day>` the creatures with names
- `--test-explore=<reef|wreck|gulls|garden|drowned|heron|cove|kites|stormhead>` a bot walks the island
- `--test-sim2=<first day>[,<nights>[,<brass>[,<glass>[,<level>]]]]` chapters 2 and 3 played by a simple player from any day on; run four side by side (23,5  28,5  33,4  37,4; then 41 to 60)
- `--test-sim` all 20 nights of chapter 1, about 8 minutes; `--test-last=<health>` night 20 from the newest save
- `--test-hitch` stutter; `--test-perf` (with a window) what a frame costs
Button presses made in code do not prove a page works: always run `--test-clicks` too.

- `--test-census=<steps>` what the scene is made of; `--test-cpu=<steps>` which scripts take the time; `--test-cost=<steps>` (with a window) which part of the picture does

Frame cost to stay near, at 1600x900 on Balanced: day 1 0.63M triangles and 650 draws, night 18 0.78M and 650, night 40 with the whole fleet 0.92M and 750.
On the software driver a warmed-up night 18 at 1280x720 takes 640 ms (it took 1,060 before slim.py). Scripts: about 1.5 ms a frame on night 39. The download: under 140 MB; the game on disk: under 195 MB, half of it Godot itself.

## Releasing
`tools/release.sh "<what changed>"` exports the game, packs the models, plays the packed game for 45 seconds, copies everything to the clone and calls `tools/push.sh`.
`tools/push.sh "<what changed>"` alone commits and pushes what is in the clone.

What is on GitHub: the history holds only what people write (code, shaders, scripts, words, settings). Everything heavy (PLAY/, art, design, audio, fonts, data)
is in one commit at the very end, "The newest build of the game", and every push replaces it, so there is one copy of each and the repository does not grow.
Never commit a heavy file in an ordinary commit. GitHub refuses files over 100 MB. No e-mail address but the GitHub no-reply ones may appear anywhere.
Players download https://github.com/minimick50/Tidelight/archive/refs/heads/main.zip (.gitattributes keeps everything but PLAY/ out of it).

## The trader
scripts/game/trader.gd (class Trader) holds her days, goods, prices, page and the things she leaves on the island. One-night helps are asked
for with Trader.on("heads") and so on, in director.gd and tower.gd. State: G.state.wen. Models: blender/trader.py. Shop pictures are taken from
the models by scripts/test/wares.tscn. `--test-trader` buys every offer on every visit and checks what it does.

## What the tide brings
scripts/game/flotsam.gd (class Flotsam): the spots, the things, the girl fetching them, and LETTERS (18, shown in the Journal under Notes).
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
2. Chapter 4 (days 61 on) is only designed, in DESIGN_120_DAYS.md. The Anchor Squid and the Prism Tower planned for it came in chapter 3 already.
3. Half of the game's size is the Godot program itself. A build of Godot with only what the game uses would be about half as big, but it has to be tried on a real
   Windows computer before anyone is given it.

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

## Chapter 3, West Winds (days 41 to 60)
- Story: since the Cinder Queen sank the wind has not stopped blowing from the west. It uncovers an island with a golden tree and a ring of stones, and it brings the
  Engineer (Rook, day 41). What is coming is the Hollow Light: Stormhead, the lighthouse where the Keeper (K.) learned the work with the man who became the Cinder Captain (C.).
  K. was away for oil, the wind held him back, the lamp ran dry and a ship was lost. Day 60: it is brought down and lit again. Told in the notes on Stormhead and letters 24 and 25.
- Ground: zone 10 in map.gd (day 42), the lanes `gale` (always open, joins the West Causeway) and `swell` (deep water from the west, joins the South Road, from day 46), pads 22 to 26.
  World._golden_isle stands the tree and the stones there; the bench and Rook are Game._refresh_engineer.
- Creatures: the "chapter 3" part of enemy.gd. `_stoop` (Stormwing), `heavy` (Saltback), `mist` and `misted` (Mist Buoy, worked out in Director._mists), `over_lane` and `_soar`
  (Ragwing Manta and the boss follow a road from above), the stalker branch (Gravesail Eel), `_squid`, `_hollow`. Director: `shade`, `squid_picks`, `hollow_dark`, `hollow_calls`, `_gust`.
- Tower.stun is the only way to knock a defence out (inventions and the Helmet Crab shorten it); `grabbed` is the squid that has hold of it.
- Prism Tower: `_split` in tower.gd; G.TOWERS.prism.beams. Rook's inventions: G.INVENT, G.built(id). Relics woken at the stones: G.woken(id), the text is `woken` in Levels.RELICS.
  Both pages are scripts/game/bench.gd.
- Tuning: G.TUNE, G.TUNE_COST; `tune` on Tower and in the saved towers. It is there to give brass somewhere to go once every defence is a masterwork.
- Toughness: G.hp_scale goes up by HP_LATE a day from day 41. Five waves.
- Islands: Kite Cliffs (`gusts` in its definition: the height above which the wind pushes; `kite` on a lantern sends its lamp up) and Stormhead. Pieces: blender/pieces3.py,
  isle_kites.py, isle_stormhead.py.
- Models: blender/storm.py (creatures), west.py (Prism Tower, Rook, pets, tree, stones, bench). Portraits: wares.tscn `-- --chapter3`. The pictures golden_tree, west_winds,
  hollow_light, kite_cliffs, stormhead and stormhead_lit were taken in the game with the shooter's `eye` step.
- Balance is only honest over an unbroken run (`--test-play=60,<seed>,normal,41,3000`, about 40 minutes): dropped cold into day 53 a player has none of the inventions and loses.
- tools/finish.sh, mk.sh and mki.sh share one oven: never run two of them at once.


## Chapter 4, The Drowned North (days 61 to 80): the plan
Tick things off here as they are done; when it is all in, turn this into a description like the ones above.
- Story: the last of the cloud lifts off the north (day 62). There is a broken arch, a stair, and crystal growing out of the rock: what is left above the water of the
  town of the First Keepers. Pell, the Diver (day 61), has been down to the rest of it: streets, a bell tower, and a statue of the First Keeper holding a lamp.
  The town drowned because its people followed a light that was not theirs (that is chapter 6's False Light, never named yet). The First Keeper went down with it, still
  looking for the lamp that was stolen. Glass from his crystals lit every lighthouse on the coast. On day 76 the statue's plinth is empty. On day 80 he comes for the lamp.
  He is not evil: when he falls to his knees the girl puts a flame in his lamp, and he stays there, kneeling, a light in the north.
- Night rules: `toll` (the drowned bell rings and everything hurries for a few seconds), `shards` (dark crystals grow beside the roads and shield what is near them: click
  one to send the Keeper with a hammer).
- Ground: zone 9 (day 62). Lane `north` (through the arch, down the stair, over a bridge past the hut, joins the sea lane at the dock steps). Lane `wade` (day 75: long-legged
  things and the boss wade round from the north by the west and step over the causeway). Pads 27 to 31. Crystals to pick sea glass from every day.
- Creatures: ramhead 61 (charges and knocks defences out; a bell trips it), glassback 64 (light runs off it; breaks into three splinters), suit 66 (an empty diving suit: gets up
  again unless light finishes it), tern 69 (small flyers in flocks), kelpwife 72 (mends what is near her), strider 75 (as tall as a house, wades straight in, carries crabs).
  Boss: the First Keeper (day 80), a stone statue nine metres tall under a crust of dark crystal.
- Defences: Tide Engine (day 62: a wave that pushes things back, slows them and puts out fires), Singing Stone (day 68: defences near it work faster and wake sooner).
- Lighthouse stage 4 (day 66): take the beam in your own hands for a few seconds. Every defence gets a choice of what to aim at (all chapters).
- Islands: the Drowned Town (day 63, under water, in a diving helmet) and the Keepers' Stair (day 71, mirrors that turn a beam of light).
- Pets: the Bell Guard (Drowned Town: throws the first thing at the door back each wave), Sea Ray (fishing, day 74), Little Angler (Keepers' Stair).
- Rook's inventions go on (days 63, 67, 71, 75), Wen comes six more times, letters 26 to 32, two more relics, six requests, nine named creatures.
