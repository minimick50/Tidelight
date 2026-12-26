# Working on Tidelight

Godot 4.5.1, models made in Blender (as a Python module) by the scripts in `blender/`.

## On a fresh machine
Clone the repository to /home/user/tidelight-repo and run `tools/setup.sh`. It copies the project to /home/user/tidelight (the working copy),
installs Godot, the export templates for Windows and Linux, Blender and the tools slim.py needs, and takes the models out of the two model files in PLAY.
Work in /home/user/tidelight. `TL_S` is the folder for logs and pictures. Pictures need a software Vulkan driver at /opt/lavapipe.

## Working in stretches
`docs/WORKLOG.md` says what is being worked on, what is next and what every session does first. The tools for it are in `tools/dev/` (each says at the top what it does): `session.sh`, `chk.sh` (compiles
what was changed), `shot.sh` (pictures), `play.sh`, `lab.sh`, `suite.sh`, `win.sh`, `live.sh`, `ci.sh`, `nk.py`, `dead.py`, `warnings.sh`. `tools/dev/saves/` holds real games of nine different days.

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
  On Low that is soon, so look at them: `tools/look.sh "keeper,crab;ppm=160;lod=6;out=x"` shows them six times sooner. blender/slim.py `simpler`: paint counts as much as shape (a green flag stays green),
  heads (parts called "head") stay twice as close as the rest, so that nobody loses their eyes.

Run `res://scripts/test/levelcheck.tscn` before building an island whose layout has changed; it must end ALL REACHABLE. Beaches and ramps between about 0.3 and 0.6 m
high lie exactly at high water: keep them under 0.2 or over 0.62. (The sea shader now fades its foam where the map says land but water lies over it,
and the swell never rises above the tide line, so a mistake shows as wet sand and not as a white sheet.)

### The maps: what must agree with what
- The dock steps are FLIGHTS in blender/world.py (`step_top()` gives the height). The East Sea lane in map.gd and the people's own way in
  game.gd `_build_road_graph` are written to fit them: change all three together, run dumpworld, and watch somebody walk it
  (shooter: `home=12;cam=8.5,2,15;stroll=girl,12.0,1.12,1.4;wait=1;snap=x`).
- `strip(..., up=True)` for anything seen from above. A road bed that faces down is invisible and the sea shows through the paving.
- Roads that end in the open have a `road_tail()` of broken slabs, and `tail_ground()` under it. The northern falls follow FALL_E, FALL_F and STREAM.
- `blender/wild.py -- reef ...` (or `all`, two seconds an island; tools/mki.sh does it after a build) puts the green trees, the drifts of flowers and the landmarks (`lm_*`, blender/landmarks.py) on the islands: data/flora/lvl_<isle>_wild.bin.
  Trees and landmarks only stand where nobody can walk and where they hide nothing she can walk on; it reads that from shots/pl_<isle>_walk.png, which `levelcheck.tscn -- --places` draws: run that first when a layout has changed. WILD, DRIFTS and THINGS at the top say what grows where. On the home island (`island`) they keep clear of every way creatures come, the pads and what stands behind them, and what is tall is not drawn until its part of the map is open (Flora.uncover). Trees are plants (blender/plants.py `tree`, `palm`, `bare`); only palms on the reef, golden and bare ones are still part of an island's own model.
- On the exploration islands the leaves of trees are left out of the shore map (`_all_mesh(names, leaves=False)`), or there is a white disc under every tree.
  Nothing in levels.gd that blocks the way may stand on a path: levelcheck finds what cannot be reached, only a picture shows what is merely in the way.
- Clouds: `World._hang()` keeps them off Lantern Rock. A cloud over a pad is a pad nobody can click, so look at days 12, 41 and 42 after changing them.

- Nothing in levels.gd or places.gd may stand in a rock, in the air or off the edge of a cliff. Moving an island's ground means looking at everything on it again.
- The girl walks 0.845 high on the landing stages (`Expedition._decks`): a new kind of dock needs a line there, or her boots sink into the planks.

### How things move
- Animations start at frame 0 (`cycle()` in blender/kit.py): one that starts at 1 stands still for its first picture every time round.
- **The drawing is what a model has to come up to.** `tools/dev/art.sh "<picture>=<model>,<pixels a metre>,<turn>"` lays the two side by side. The pictures in art/sprites called gull_side, wild_hermit, wild_heron, wild_spearcrab, wild_kelpeel, wild_puffer, wavecrab, seal_34, keeper_*, crab_main, urchin_main, bellcrab_main, moth_main, boss_main and those of the first defences are drawings by hand:
  they stay on their pages, never put a picture of the model over them (`quality.sh check` says so when it happens).
- Feet: use `feet(legs, body, step, lift, way, stand)` in blender/creatures.py, which keeps a foot still on the ground while it bears weight. What walks
  sideways has two walks, `walk` and `walk_b`, one for each way round.
- `godot --headless --path . res://scripts/test/strides.tscn` measures how fast the feet of every model go and writes data/strides.json. Run it after
  changing a walk: Puppet plays the walk at the speed that keeps the feet from sliding, and it warns of feet pushed the wrong way.
- Creatures are moved 60 times a second and drawn as often as the screen can. Puppet smooths between the two (`_slip`, `seen()`): anything that must stay
  with a creature (health bar, net, ice, a sack it carries) goes into `pup.ride` and not into the creature itself. Something carried by hand or sitting in a boat: `pup.carried(true)`.
- `pup.act(pose, seconds)` holds a pose that has a beginning and an end for just so long; `pup.play_once()` plays one over the walk; `pup.kick` is a defence's recoil;
  `Fx.fall()` topples what has been beaten.

## Pictures and other files
`tools/art.gd` puts new pictures into the form the game keeps: PNG becomes WebP with the same pixels, JPG stays as it is, the painted surfaces
(blender/paint_tex.py writes them to design/tex) become art/tex/*.res. `Art.tex("scenes/tides")` finds any of them, and warns "missing art" when there is none.

## Pictures from the real game
`SHOT_DIR=<folder>/ tools/shoot.sh "home=9;cam=home;snap=day;night=9;wait=6;snap=night" 1280x720 <log>`
(steps are listed at the top of scripts/test/shooter.gd; `GFX=0..3` picks the graphics level).

## Tests
- `suite.sh`: only "bad=0" is good, and the last line says how many are. On 26 December fifteen errors in every test were taken for a pass, and the faulty build was up for a quarter of an hour. release.sh now
  refuses a build that prints an error, and suite.sh says FAILED.
- The small animals (blender/life.py) keep the numbers that move their wings and legs where other models keep grain and moss. After anything that changes what `colorize` in kit.py writes: build them, and run the test `day_1`.
`godot --headless --path . -- <test>`, each with its own XDG_DATA_HOME so saves never mix:
- `--test-flows` trip, fishing, saving, losing and retrying
- `--test-clicks` real mouse from New Game to the first night, then every page checked for buttons off the screen; `--test-clicks=2`, `=3` and `=4` the pages of chapters 2 to 4 (`=5` those of chapters 5 and 6) and the panels at the pads
- `--test-monkey=<seed>,<day>,<seconds>` random input; look for STUCK, DEAD BUTTON, SCRIPT ERROR
- `--test-play=<days>[,<seed>[,gentle|normal|fierce[,<first day>[,<brass>]]]]` plays from New Game with only mouse and keys and reports whatever does not answer (about 1 minute a day)
- `--test-tide=<1|11|21|...|111>` ten days of the morning's washed-up things and letters; `--test-book` turning the Journal's pages with real clicks
- `--test-trader=<first visit>,<last visit>` (0 to 41; nothing = all) the trader's shop, every offer and effect, with the real mouse too
- `--test-chapter=<1 to 6>` the end of a chapter: what is shown, what is saved, where it goes next
- `--test-daybreak[=1|3|4|5|6|rows]` the mornings on which something new opens, reached from the night before, and the new things used at once (rows = the panels of every day)
- `--test-named=<from day>,<to day>` the creatures with names
- `--test-explore=<reef|wreck|gulls|garden|drowned|heron|cove|kites|stormhead|town|stair|winter|theatre|mangrove|bones|pear|moonwell|abbey|yard>` a bot walks the island
- `--test-sim2=<first day>[,<nights>[,<brass>[,<glass>[,<level>]]]]` chapters 2 to 6 played by a simple player from any day on; run four side by side
- `--test-sim` all 20 nights of chapter 1, about 8 minutes; `--test-last=<health>` night 20 from the newest save
- `--test-sound=<steps>` how loud everything together gets; nothing may be cut off "as it leaves the game" (scripts/audio.gd has the channels and the limiter)
- `--test-arms[=<kinds>|book|mends]` the later defences one by one, the Journal's pages about them, and `mends`: a check for each bug that has been put right once. Add to it
- `--test-helps[=advice|pages|keys]` what is there to help somebody along: the Keeper's advice on many mornings; calling a wave early, Esc on every kind of page, the size of the writing; changing keys, a controller, the first two days
- `TEXT_SIZE=larger` in front of any of them runs it with the biggest writing. `--test-clicks` also finds writing that runs into other writing or out of its panel: run it at both sizes
- `--test-hitch` stutter; `--test-perf` (with a window) what a frame costs, `--test-perf="isle=reef,20|isle=abbey,105"` for places of your own choice
Button presses made in code do not prove a page works: always run `--test-clicks` too.

- `--test-census=<steps>` what the scene is made of; `--test-cpu=<steps>` which scripts take the time; `--test-cost=<steps>` (with a window) which part of the picture does

Drawn separately at home (`--test-census`): 376 things on day 1 (802 before the clouds and the plants were put together). All clouds are one MultiMesh, sorted once from far to near because the camera never turns (scripts/world3d/clouds.gd);
plants are one for each kind, and only split into 24 m squares when there are more than Flora.FEW triangles of a kind. Triangles: 1.15M on day 1, 1.45M on day 20, before anything is left out for being off the screen or far away.
The most crowded night (118, with 32 defences): 2.55M triangles, 1,000 things, 2.8 ms a frame in scripts (measured beside other work). The download is about 300 MB, the game on disk 350 MB, a fifth of it Godot itself.
A sphere, a ring or a cylinder made in code has thousands of triangles unless it is told how many: always give it `radial_segments`, `rings` or `ring_segments`, and let things of a kind share one mesh.

### Seen from far off
- At night there is a pool of light under every creature, and its outline glows, the more the further off the camera is (`scripts/units/marks.gd`, `g_far` in model3d): violet for what is corrupted, fire for people. What cannot be seen (`Enemy.can_be_made_out`) has none, so a new way of hiding has to be put in there.

### On old graphics cards
- With neither Vulkan nor DirectX 12 Godot draws with OpenGL. `tools/old_card.sh "home=5;wait=0.5;snap=a"` takes a picture that way (the steps are the shooter's). It says how many times the engine ran out of room ("too many": it must be 0) and shows the errors.
- `scripts/old_cards.gd` puts every shader right there, before anything is drawn: Godot's OpenGL wants colours as they are on the screen, the shaders here reckon with light. A shader written in a script has to go through `OldCards.put_right(code)`. A new shader needs nothing, unless it reads the depth or the screen: that must stand inside `#if CURRENT_RENDERER != RENDERER_COMPATIBILITY`, with something else for OpenGL (see `sea3d`).
- Give a piece its own settings only through `ModelLib.set_one` or `set_all`, never `set_instance_shader_parameter`: OpenGL has room for 256 pieces that have any.

### On real Windows, and on Linux
PLAY holds two programs, Tidelight.exe and Tidelight.x86_64 (Godot's own one for Linux, which runs from glibc 2.28 on), and one set of .pck files for both. The tests run on Ubuntu 22.04, the window on 24.04: 22.04 draws
without a graphics card through an old LLVM that takes minutes over the shaders (looked into on 26 December: slow, not stuck, and no graphics card goes that way).
Every new build on GitHub is tried out on Windows and Linux computers that GitHub lends out (.github/workflows/windows.yml): all of tools/windows/tests.txt in eight parts
(tools/windows/run.sh), and the game in a real window (window.sh), which says whether a picture is drawn. What failed stands beside the commit and under Actions.
A new test goes into tests.txt: name|test|seconds (it gets twice as long there). Those computers have no graphics card and no sound: nothing they say is about speed.
The tests need testpack/Tidelight_tests.pck, which release.sh puts beside the build. Nothing in scripts/test may name a folder of the machine it was written on.

## Releasing
`tools/release.sh "<what changed>"` exports the game, packs the models, plays the packed game for 45 seconds, copies everything to the clone and calls `tools/push.sh`.
`tools/push.sh "<what changed>"` alone commits and pushes what is in the clone.

Tidelight.exe is not the official Godot: `tools/godot_small.sh` builds it from the official source without the parts the game never uses (72 MB instead of 97). Anything new that
needs physics, navigation, video or the network needs those parts switched on there first. It was compared with the official one under Wine: the same tests pass and the same scenes
look the same on Vulkan and OpenGL. If a computer has trouble with it, the official template from setup.sh can take its place with nothing else changed.

What is on GitHub: the history holds only what people write (code, shaders, scripts, words, settings). Everything heavy (PLAY/, art, design, audio, fonts, data)
is in one commit at the very end, "The newest build of the game", and every push replaces it, so there is one copy of each and the repository does not grow.
Never commit a heavy file in an ordinary commit. GitHub refuses files over 100 MB. No e-mail address but the GitHub no-reply ones may appear anywhere.
Players download https://github.com/minimick50/Tidelight/archive/refs/heads/main.zip (.gitattributes keeps everything but PLAY/ out of it).

## The trader
scripts/game/trader.gd (class Trader) holds her days, goods, prices, page and the things she leaves on the island. One-night helps are asked
for with Trader.on("heads") and so on, in director.gd and tower.gd. State: G.state.wen. Models: blender/trader.py. Shop pictures are taken from
the models by scripts/test/wares.tscn. `--test-trader` buys every offer on every visit and checks what it does.

## What the tide brings
scripts/game/flotsam.gd (class Flotsam): the spots, the things, the girl fetching them, and LETTERS (shown in the Journal under Notes).
Models: blender/flotsam.py. `--test-tide` checks every spot on every day and fetches everything with the real mouse.

## Creatures with names
Nights.NAMED: one comes last in the last wave of six nights, in place of ordinary creatures worth the same. `--test-named` plays each one.

## Happenings
scripts/explore/happening.gd (class Happening): one thing going on ashore on each visit after the first (KINDS: eight of them, five on the sea bed), and Osk on Gull Rocks from day 17 once his
last letter is read. Where there is no room for one, `_instead` starts another. `--test-happen[=island[:kind]]` plays them all; the shooter shows one with `happen=choir`. New sounds are made by tools/sounds.py.

## Help for the player
- `Advice` (scripts/game/advice.gd): click the Keeper, his face on the card, or press H. A new kind of night or a new thing to do by day wants a line in it.
- `FirstSteps` (scripts/game/first_steps.gd) leads a new player through the first two days with an arrow and one line at a time.
- `Keys` (scripts/keys.gd) knows which key does what, and players can change them. Never write KEY_X in the game: ask `Keys.hit(event, "flare")` or `Keys.held(...)`,
  and in a text write `{flare}` and pass it through `Keys.say`. A new key goes into ACTIONS and GROUPS there, `HowTo` (scripts/ui/howto.gd) and PLAY/README.txt.
- `Pad` (scripts/pad.gd) is the controller, and the Steam Deck. It has a pointer of its own (`Pad.spot`), draws it (`Mark`), and sends what a mouse and keys would send, so a new button on a page needs nothing done for it.
  It never moves the system's mouse: the Deck hides that after three seconds and does not let a game move it. So nothing may ask Godot where the mouse is: `Pad.pointer(self)`.
- The D-pad goes from one thing that can be clicked to the next (`_things`: buttons, bars, whatever has the pointing hand, and on the map `Game.spots`; while a flare is aimed `Game.spots_to_aim`). Something new to click
  on the map has to be put in `Game.spots`; `--test-deck` checks that the D-pad gets to all of it. Where the pointer goes when a page, a panel or a flare opens: `_arrive`. The button meant is the gold one.
- Texts name keys as `{flare}` and speak of clicking. With a controller `Keys.say` and `Keys.word` turn both into its buttons (UI.label does it by itself), by kind: Deck, Xbox, PlayStation, Nintendo (Pad.NAMES).
- `Pad.deck()`: SteamDeck=1 in the environment, or the machine's own name (Jupiter, Galileo), or `--deck`. The first start there sets full screen and Larger (Main._meet_the_deck). `DECK=1 tools/dev/shot.sh "...;joy=a,down;stick=x,y,s"` takes pictures as on one.
- tools/windows/pad.sh plays the Linux build on GitHub with a controller that Linux takes for a real one (/dev/uinput, pad.py): the only place where that can be tried. Nobody has held a real Deck yet.
  `--test-monkey=<seed>,<day>,<seconds>,pad` plays with nothing else.
- Writing that stands over an island goes on the screen with something dark behind it (`Hud.plate()`, the plate in ExpUI), not on the ground: sand and snow are as pale as the letters. Anything put into the dictionary of a thing on an island (`e["…"]` in Expedition._spawn) must not have a name that places.gd or levels.gd use for it.
- Esc presses the first button on the page whose words are in `WAYS_OUT` (main.gd). A new page needs one of those words on the button that does nothing but close it.
- `Director.call_wave()`: a wave called early pays 3 brass in chapter 1 and one more with each chapter.
- "Size of the writing" makes the whole interface bigger. The row at the bottom (`Hud.fit_row`) and the panels on the left (`Requests._process`) give up words when there is no room.

## Dares, flares, feats and paint
- **Dares** (`scripts/game/dares.gd`): the dark lanterns on the page before the night. `LIST` has what each is called, says and pays for (`weight`); `offers(d)` gives the same two for a day however often it is tried. What they do is in the Director: `dared("quick")`, in `start_night`, `speed_k` and so on; the ones whose name is also a night rule (`fog`, `ironshell`, `blackout`) simply join `mods`. The weights come from `TL_DARE=thick TL_SAVE=… --test-lab=47,50,54,57,x1,HERE`: how much more Light a real fort loses with it than without. `--test-dares` checks each one. `TL_DARE=2 --test-play=…` plays whole days with them.
- **The glass box** (`scripts/game/glass_box.gd`): helps for one night, for sea glass alone, from the page before the night. By day 80 a careful player has 250 sea glass and nothing to buy that does not take brass as well, so this is where it goes; `price` goes up with the days as the pile does. What they do is in the Director: `boxed("hot")`. `TL_BOX=hot+slow` in the lab.
- **Flares**: `Director.FLARES`. A new kind needs a line there (day, reach, how long it burns, colour, a sentence), what it does in `_flare_land`, `speed_k` or `Enemy.hurt`, and a card in `Game.FLARE_CARDS`. The night bot in `--test-play` tries them all.
  `TL_FLARE=star TL_FLARES=8` in the lab fires eight of a kind in a night: with only the two or three there are the difference is lost among the luck.
- **Feats** (`scripts/game/feats.gd`): counted from what is in the save anyway (`have`), so that old saves have theirs; only `G.state.did` is new. `check()` pays, once for each step. It is asked every second and a half by day.
- **Paint** (`scripts/game/paint.gd`): nothing is modelled twice. `shaders/model3d.gdshader` knows the number of the material at every point (data/palette.json), and `paint_on` says which numbers take the paint, and whether only the teal or only the amber parts of them. For a new thing to paint, find its numbers and how bright they are, and give it a `Vector4` like the others. No red and white for the lighthouse: that is the False Light.

## How hard the nights are
G.NIGHT_LEVELS (Settings: Nights). Measured with --test-play: on Normal a half-upgraded island stops the boss about 2 m from the door; on Fierce a fully
upgraded one stops it about 7 m away and a half-upgraded one loses. Fierce takes roughly a third of the Light on the late nights.

The nights go by how well somebody is doing (`G.word`, "Word gets about"), from day 4 on. The nights themselves are for a beginner; every night that costs next to nothing makes the next ones 5% to 15% tougher (less the further it has gone already), up to twice as
tough (three quarters of that for a boss; for the first boss 7% a step), and it goes back when one costs more than a quarter of the Light, or is lost. How far it can go grows with the days (`word_most`: 12 steps by day 10, all 20 by day 36). In chapter 1 each step also brings 6% more
of them (`word_many`), and there it goes by how near to the door they got as well: no further once they reach it. Without it whoever can hold day 70 holds everything after it with a full lamp, and (until 25 December 2026, when it began on day 12) whoever looked round every island
saw nothing get past the middle of the road for nine nights. Not on Gentle, and it does not grow in the Long Watch. So a play has to be long (ten days or more) before it says anything about the nights.
What it should look like (`play.sh <name> new 22 <seed>`, "cost" and "near" in the log): nothing lost until day 9 but something within 5 to 15 m of the door from day 5 or 6, a few Light on most nights after that, the first boss 5 to 10 m from the door when it falls or a blow or two at it.
`TL_HOME=1` (never leaves the island, buys nothing) should be pressed every night from day 9 and lose a night once or twice in the chapter, to the boss.
**The great ones go by themselves** (`G.great_k`, `state.great`): what holds a crowd and what brings down one very big thing are not the same. Two real forts of day 88, both holding every night, did 24,000 and 68,000 to the Puppeteer. So each of them that goes down without costing anything makes the
next one up to 15% tougher, and one that has won makes it 10% weaker for every time. And one that has won comes back hurt (`G.wound`, `Director.great_left`): with what it had left and a quarter of what it had lost. Until 26 December 2026 a fort out of a play from New Game was stuck for good at day 88, 92 or 96.
What it should look like: nobody loses to one more than twice, most games not at all or once, and it falls within 15 m of the door. To see it, play over them (`play.sh <name> $S/forts/<play>/dawn_<day>.json <last day> <seed>`: "the boss" in the log says how much of it was left).
Every play keeps the fort of every morning in $S/forts/<name>: to measure one night, `lab.sh` with the one of the morning after it. One fort says little: a night that costs one of them nothing takes half the lamp from another. Change a night only when two or three quite different ones say the same.
By day 14 somebody who looks round has everything on every pad as high as it goes. That is why masterworks begin on day 18 and not in chapter 2: two days to get ready for the first of the great ones, and something to do with the brass.

G.KIT is how much tougher every night has been made since the later defences came: `--test-lab=<day>,<tougher>,OLD+NEW` compares a fort of the first nine kinds with one of some of everything.
Things that stop or throw back creatures must not add up for ever: Enemy.STEADY (stuns), BRACE (Tide Engines), scare_rest (Foghorns) and rewind_rest (Slow Clocks) see to that. Six of one kind in the lab shows at once when one does.

The pads stand 6 to 10 m apart: something that helps other defences needs a reach of more than 8 m to find any (Singing Stone, Fixing Post). BuildPanel.warning says so at a pad where one would be no use; `--test-arms=book` lists those pads.
A lost night comes back weaker (G.mercy, G.note_loss, kept in that morning's save point). Balance so that a mixed fort nobody has thought about loses to a boss once or twice, not four times.
A night cannot go on for ever: Director.patience falls from 1 to 0 a good while after the last creature has come (GRACE, TIRED), and with it everything that stuns, holds, pushes or slows.

**Never measure anything at a high Engine.time_scale.** Godot stretches the steps, it does not take more of them: at sixteen times the speed every step is a quarter of a second, quick defences miss half their shots and a fort looks
far weaker than it is. Until 25 December 2026 the lab and the long plays did that: a middling fort that seemed to lose two lamps on day 80 really loses a twentieth of one. `--fixed-fps 60` (lab.sh and play.sh have it) lets the game run as fast as the computer
can, in steps of a sixtieth of a second, exactly as when somebody plays it. The speed button (x3) is fine: the same nights cost the same.
How it stands over the whole game is measured with real forts out of saved games: `TL_SAVE=<file> --test-lab=<day,day…>,x1+x1.2,HERE` (TL_TUNE=<n> to tune them all alike).
It prints how much Light each night costs when nobody lifts a finger: no flares, no fires put out. 50 to 110 of 100 is right; somebody who plays loses far less.
That is for a middling fort: `TL_FITS=3 TL_TUNE=2` makes one out of any save. (Until the end of 2026 the lab left out Old Wen's fittings, which are worth up to 60%, and the nights after day 80 were far too easy for it.) `TL_HOLD=1` holds the beam by hand. A start in the
middle of the game (`--test-play=68,72,normal,58,2500`) says nothing about balance: nobody gets to day 58 with a new fort and 44 Light.
**The great ones at the door**: one that walks or flies there (every one in Enemy.BOSSES but those in AFLOAT) does not end the night at a touch. It stands in front of the door (Enemy.DOOR_ROOM: how far off) and beats on it,
one blow every DOOR_BEAT seconds, each a quarter of a full lamp (Director.BLOWS), and everything that reaches the door goes on shooting. So a boss night can cost nothing, a quarter, half or all of it.
The lab says when the lamp would have gone out, how much of the great one was left then and what took the light (it stops counting at three lamps: "lost 280" only means lost).
In the lab x1.25 also makes the great one itself 1.25 times as tough; more than the whole lamp means lost. A middling fort should pay 30 to 110 of 100, a very good one about 10 to 40 at x1.25 (that is what "word" does to it).
A new one needs a line in DOOR_ROOM and, if it has a movement to hit with, a name for it in `_beats`. Test: `--test-arms=door`.
Between day 18 and day 45 glass is what holds a player back, not brass (a masterwork is 6 glass), and up to 15,000 brass used to lie there with nothing to buy. Wen sells crates of glass from day 26, as many as somebody can pay for, each dearer
than the last (Trader.CRATE_UP).
Brass has to be worth something to the end: by day 97 every defence of a careful player has been tuned three times, so there is a fourth in chapter 5 and a fifth in chapter 6 (`G.tune_price`).

## Still to do
1. Nobody has listened to the sounds or the music of chapters 5 and 6 (night3, boss3, serpent): only loudness, clipping, ends cut off and the seams of the loops are measured.
2. It has never been run on a real Windows computer with a graphics card by whoever builds it: only under Wine, on a software driver.
3. The balance of the nights rests on players made of code. How hard it feels to a person is not known.

## Chapter 2 (days 21 to 40)
- Nights: scripts/game/nights.gd. From day 21 each night names its own mixture (`mix`) and what must be in it (`must`). Four waves (Director.waves_of).
- Lanes: `landing` (boats and swimmers, joins the South Road) and `channel` (ships, never land) in map.gd; zone 8 is the Skerries, pads 17 to 21.
- Ships, fire, nets and buoys: the "chapter 2" part of director.gd, `_sail`, `_torch` and `net` in enemy.gd, `ignite` and `douse` in tower.gd. The Keeper puts
  fires out as a job in Game._run_jobs, and rows to the Skerries for anything there.
- Masterworks: G.MASTER, G.MASTER_COST; `master` on Tower and in the saved towers.
- Models: blender/deep.py (creatures), raiders.py (people, fire), fleet.py (the landing boat, the brig and the Cinder Queen: built bow at -Y like the later ships and turned at the end, because the game has them along X; everybody of the crew is a part `man_N` that moves; `fire` is the kick when the guns go off), towers2.py (Anchor Mortar, Net Caster, what they throw), crew.py (the Navigator, her hut,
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

## Chapter 4, The Drowned North (days 61 to 80)
- Story: the last of the cloud lifts off the north (day 62). What stands there, the arch, the stair and the crystals, is what is left above the water of the town of
  the First Keepers. Pell, the Diver (day 61, husband of Rook's Aunt Pell), has been down to the rest of it. The town drowned because its people rowed towards a second
  lamp, out at sea, just like their own (chapter 6's False Light: it burns quite still, a true lamp flickers; the cook of letter 29 and the last cutscene have seen it,
  nobody names it). The First Keeper went down with the town, still looking for the lamp he thinks was stolen. On day 76 his plinth is empty, on day 80 he comes for ours.
  He is not evil: when he stops, the girl lights the lamp he carries.
- Ground: zone 9 in map.gd, pads 27 to 31, World._north_isle. Lanes `north` (joins `sea`) and `wade` (the Deep Way, day 75, joins `west`; Arch Striders and the boss only).
  Nothing of zones 9 and 10 is drawn before they open, but the old bridge going into the cloud always is (road_north).
- Night rules: `toll` (Director.toll, `hurry`), `shards` (Director.shards, break_shard, the Keeper's `smash` jobs in game.gd), `keeper` (the last night).
- Creatures: the "chapter 4" part of enemy.gd: `_ram`, `_mend`, `_keeper_acts`, `shove` (waves), `fallen` (Empty Suits), `crusts`, `shielded`. Shard Terns come five at a time
  (Director.FLOCK). `turned_back` is the Bell Guard at the door. Director._kneels stands the kneeling statue there; Game._on_knelt lights his lamp and his eyes
  (parts `flame` and `eyelight` of the model, hidden until then).
- Defences: Tide Engine `wave` (`_throw_wave`, Director.wave_goes), Singing Stone `sing` (Director._sings sets `sung` on what is near). `aims` on every defence that aims
  (G.AIMS, from day 6, saved with the defence). The beam by hand: Director.hold_beam, World.beam_to.
- Under water: a level with `under` has no sea: air in place of daylight, scripts/explore/deep.gd (fish, light shafts, bubbles) and the shader global `g_under` (ripples of light
  on the ground). Props in a level take from, until, hide, act, still, dim. The crystals of the Keepers' Stair: scripts/explore/beams.gd; `sources` in the level, `turn` items,
  `receiver` lanterns. `--test-explore=stair` works out for itself which way they have to point, and says so when it cannot be done.
- Models: blender/north.py (creatures), north2.py (defences, Pell, pets, arch, crystals), pieces4.py (the town, the stair, the diving bell, the girl's helmet), isle_town.py,
  isle_stair.py. Portraits: wares.tscn `-- --chapter4`. The pictures north_arch, north_night, drowned_town, keepers_stair, first_keeper and first_keeper_lit were taken in
  the game with the shooter's `eye`, `who` and `kneel` steps.

## The later defences (17 of them, days 2 to 111)
- G.TOWERS has the numbers, the words and the Keeper's `note`; G.JOB says which row of the build page each is in; G.MASTER the masterworks.
- scripts/units/arms.gd (class Arms): what each does when it goes off. A Tower whose kind is in Arms.KINDS has one and hands over to it.
- scripts/game/field.gd (class Field, `dir.field`): what they leave on the roads: slicks, lobster pots, barrels, tin crabs, lines of light, fireflies flying on.
- What happens to a creature is in enemy.gd ("the later defences"): scald, lift_up, scare, cool, settle (fireflies), go_back, fight (stopped by a tin crab), steady (stuns one after another do less).
- Which can hit what: Tower.SEES_MIST, Enemy.THROUGH_WATER, Enemy.LIGHT, the armour part of Enemy.hurt, and Ways.takes for the late creatures.
- Models: blender/towers3.py. Parts: `turret` turns to the enemy, `muzzle` is where things leave it, the animation `fire` is played when it goes off. Pictures: wares.tscn `-- --towers`.
- scripts/ui/build_panel.gd (the page at an empty pad), scripts/game/armoury.gd (the Journal's Defences pages, and `verdict`: what is good against what).
- `tools/dev/walk.sh <name> <day,day…>[,FORT]` (`--test-walk`) watches how every creature moves through whole nights: jumps, spinning, walking backwards, standing still, floating, standing inside one another
- `--test-lab=<day>,<how much tougher>,<kind[:master]+kind…|all>[,<seeds>]` measures what each is worth in a real fort: how much of the creatures' health reaches the door when six pads are
  given over to it. "sing~prism" is one Singing Stone among five Prism Towers, for the ones that only help. Six of anything is an extreme: compare, do not aim for nothing getting through.
- A lambda handed to Fx.lob must not use the Tower itself (it may be sold while the thing is in the air): copy what it needs into locals first.

## Chapters 5 and 6, Four Tides and The False Light (days 81 to 120)
- Story: the light out at sea that does not flicker is the False Light, a very old crab that learned to hold up a lamp because then they come to you. Everything that ever
  loved a lamp is on its way west to it, and passes us. Most of what comes is under its spell and not wicked; it says back to people whatever they miss most. Day 100:
  the sea serpent, who used to bring ships home and once brought the Keeper home, is freed from its net and stays. Day 120: it comes itself, and there is nobody in it.
  A true lamp flickers, because somebody is looking after it. Told in the notes of the eight islands, letters 33 to 48, says.gd and the cutscenes chapter5 to chapter_end6.
- The designs are the 47 pictures the owner sent for these chapters (not kept in the repository; the models are made from them, never from cut-outs of them).
- Nights: nights.gd, days 81 to 120. A boss every fourth night (Nights.BOSS: button, title, line; G.is_boss). Night rules `snow` (81 to 84) and `twin` (two tides).
- Creatures: scripts/units/ways.gd (class Ways) has the tricks of all 29, called from enemy.gd through `of, begin, act, takes, hurt_now, netted, staggered, dies, leaks, hover, sail`.
  COATS are the pieces a boss loses, POSTS where the ones that stay in the water lie. What needs the whole field is at the end of director.gd (seals, scrap, gusts, false calls,
  the balloon that becomes a ship, the farewells). Tower has `ink`, `seal` and `break_seal`; the Keeper's hammer is a job in game.gd.
- The harbour: scripts/game/harbour.gd (YARDS, FLOWERS, GRINDS). State: harbour, flower, dived, lenses. One Harbour button for all four; Hud.fit_row keeps the bottom row inside the screen.
- The people of the islands: scripts/explore/folk.gd. From a day in chapters 5 and 6 seven of the letter writers stand by the path on their own island (PEOPLE: when, where, everything they say,
  two favours each, a chat and something small on other visits); Pim is on the plaza from day 121 (game.gd `_refresh_pim`). A favour costs brass or sea glass and does one thing for good
  (`light`, `reach_k`, `clean_k`, `stun`, `beam_k`, `price_k`, `post`). State: G.state.folk. Creatures whose path comes within 5.5 m of somebody at home stay away. The chart shows who is home
  (`word`), the Journal has them under People (`WHO`, together with Wen, Osk, the Navigator, Rook and Pell). Models: blender/folk.py; portraits: `wares.tscn -- --folk`. Test: `--test-folk[=ids]`.
  What each of them sends after the first favour stands on Lantern Rock from the next morning: scripts/game/thanks.gd (PLACES), blender/gifts.py; the shooter's `tops=` finds how high a rock is.
  With every favour done they come to supper on the next morning of the Long Watch (scene "table", `supper` in the state). The pictures: pieces7.py `long_table` with everybody stood round it by `who` (`story.sh take long_table long_table_near` builds the table for the picture and clears it away again).
- Every island has colours, light, something in the air and music of its own: scripts/explore/looks.gd (LOOK, DRIFT, TUNE). Everything green takes the island's `tone` through the global shader value
  g_tone (land3d and plant3d), at run time: no island has to be built again for a new colour. Home has none (g_tone 0). The pictures on the Chart are taken in the game: `tools/dev/chart.sh take <isle>`, look, `chart.sh keep <isle>`, after anything that changes how an island looks.
- What there is on the islands besides the ground: scripts/explore/places.gd (class Places). WHAT has, for each island, a hidden room (its door, lamps, what is solid), a puzzle, the chest in it, a few
  things lying about, and five sights to draw; TREASURE has what the map in each chest leads to (one cross on every island); NOTES the notes in the rooms; PRIZES what so many drawings bring.
  `Places.def(lid)` is Levels.DEFS with all of that put in, and is what a trip is played on. The island models are built from Levels alone: nothing in places.gd needs an island building again.
  Rooms are models of their own (`room_<isle>`, blender/rooms.py), stand at ROOM off the edge of the map and are only drawn while she is in one; the clock runs at a third of its speed in there.
- The puzzles: scripts/explore/puzzle.gd, eight kinds (tune, face, pump, post, bring, lever, weigh; the head of the file says what each needs). Their pieces: blender/pieces8.py; named parts (arm, drum,
  flame, top, beam, pan_l, pan_r) are moved by the game. `next()` says what has to be used next: the seal hints with it after three mistakes, and `--test-explore=<isle>` solves every puzzle with it.
- The seal: `_sunk` and `_send_seal` in expedition.gd (things on the bottom, close in), `seal_post` (told to stay on a plate). `carrying` is what she has in her arms; E with nothing near puts it down.
- What treasure is good for: `Places.kit("boots")` and so on, asked where it matters in expedition.gd. Nothing new is kept in the state: all of it follows from the `done` lists of the islands.
- The sketchbook: Journal, Sketches. The drawings are art/sketch/<id>.webp. After changing a sight: `python3 tools/sketches.py steps <isle>` gives the shooter steps, then `tools/sketches.py draw <pictures>`.
- `levelcheck.tscn -- --places` checks that everything in places.gd can be reached (nothing is written for Blender then). The shooter: `door` goes in, `do=<id>` draws, opens or digs at once,
  `drawn=reef,wreck` and `dug=reef` fill the book, `bare` takes everybody and every mark out of the picture.
- Fishing: scripts/game/catch.gd. FISH has the two dozen kinds (from which day, at which tide, how big, what they pay, and a few numbers their drawing is made of); PRIZES comes with 6, 12, 18
  and 24 kinds; G.state.catch keeps how many and the biggest. The Journal shows them under Pets & Fish. Test: `--test-catch` (SHOT_DIR set: a sheet of all the drawings).
- "The story so far" (Menu, by day) tells any scene again that has been told: Cutscene.TOLD and told_by(day). chaptertest.gd checks that every scene can really be SEEN (size, picture, Skip on
  the screen): for four releases they ran at zero size, because the test only asked whether they had run.
- The Long Watch: from day 121 there is no end. scripts/game/long_watch.gd makes every night from its number (THEMES, SHAPES), Nights.info, named and boss hand over to it. Bosses are pale
  "shapes" of the old ones (Enemy._only_a_shape). After each boss one of three presents (GIFTS, `gifts` in the state); they add up. `--test-watch=60` lists the nights to come.
- The serpent as a friend: `ally` in the state, Director.call_ally, key C.
- Islands with rooms (`door` items; the moon library, the whale house, the pear cave): the shooter goes in with `door=1`.
- What lies about ashore (it_*: lanterns, chests, carved stones, bottles, charts, keys, doors): blender/finds.py. `tablet` is a dressed stone with a real carving in it (`cut` with lines, `wave_lines`, `writing`),
  `ship_lamp` the old lantern, `mound`, `coins`, `paper_roll`, `big_key`. A lid is looked at from below too when slim.py takes away what nobody sees: name the part "lid".
- A material gets its grain by the start of its name (SURFACES in scripts/units/modellib.gd). One that is not on the list is as smooth as plastic: sandstone was, on every island, until 26 December.
  A new name on that list only counts for models that go through finish.sh again. data/palette.json has room for 200 kinds. Never delete it or put it in another order: scripts/game/paint.gd knows the roofs and the sails by their numbers.
- The sea (shaders/sea3d.gdshader) fades into the ground over its last few centimetres on beaches and marsh, by ALPHA. What floats on the wind over an island: DRIFT and SHAPES in scripts/explore/looks.gd.
- Cloth (`hanging` in skin.py): stripes and borders are sharp where they fall on the edge of two of its squares, and smeared where they do not.
- What models are made of. Better to improve one of these than one model: all of them get it with `tools/rebuild.sh` (12 minutes). blender/kit.py: rope, barnacles, lathe (`smooth=False` = turned brass, round
  with crisp shoulders); critter.py: barn, weed, coral_fan, cuff, tusk; people.py: boots, fist, lock, pouch, buckle; towers.py: beam (`hewn`), lashing, wave, hang and foot_lantern (`caged_lamp`), pennant,
  big_flag, big_gear, rail, star. heroes.py: `visage` (any face: age, nose, jaw, mood, stern, grin, lash, specs), `eye`, `hand`, `boot`, `satchel`, `limb` and `creased` (a sleeve), `upper_arm` (one over a round shoulder), `trunk` (the body of a coat), `hanging_end` (of a scarf or a sash), `Drape` (a coat or cape),
  `ribbed` (knitting), `laid` (rope), `strip` and `swirl` (paint in one piece: loose scraps vanish when a model is drawn simpler from afar), `Blob` (one skin over several eggs). wreckage.py: plank, barnacle, plate,
  talon, scuttler (a leg), nipper (a claw), orb (an eye), slate, hoop.
  Everything is laid out by one stream of random numbers (`rnd`). A shared part must take exactly as many from it as it did before, or every stone after it moves: do the work inside `with aside(n)`, n = how many the old one took.
  Paint in broad tones and give the piece a finish whose name brings flecks of its own (modellib.gd, WEAR: shell_red is rust with verdigris on it, shell_teal the other way round): patches painted point by point are blurred.
  `skin.lay(…, caps=True)` closed its ends inside out until 26 December: a blunt end was a hole.
- Models: heroes (the Keeper, Osk, the girl, the seal, the pup), firsts (the creatures of the first nights), ice, theatre, mangrove, bones, moonside, gale, raiders2, strays, last (creatures), pieces5 and pieces6 (set pieces), harbour (the four buildings, the diving bell), skin.py
  (what they share). data/palette.json holds 200 materials at most, which is all the shader's table has room for; near the end slim.py uses the nearest one it has.
- The islands of chapters 1 to 3 were dressed again with blender/pieces7.py (camp, clam, jars, signpost, sleeping stone face) and the docks and flowers of the later ones.
  `python pieces7.py -- stone_face` makes models/try_stone_face to look at by itself; delete it afterwards.
- Portraits: wares.tscn `-- --chapter5`. Story pictures: `tools/dev/story.sh take [picture…]`, look, `story.sh keep picture…` (the steps for all 30 are in it; those of the islands are in chart.sh). `sky=night|dusk|day,right,up` hangs a sky behind them (scripts/test/sky.gdshader: the game itself looks down and has none). The two of the long table want its model first: `pieces7.py -- long_table`, `tools/finish.sh try_long_table`, and away with it afterwards.
- Music: night3 (nights 81 on), boss3, serpent (day 100): tools/music.py; which plays when is Game.night_music. Mornings at home take turns between day and day2 to day5 (Game.home_music); night4 is chapter 2. The islands have fair, orchard, moon, north, chapel and marsh besides isle, dark and under: Looks.tune.
- Effects: scripts/units/fx.gd. Smoke, steam and dust are pieces of art/tex/smoke.webp (tools/smoke.py) that grow as they rise; light is shaders/light3d.gdshader laid from one place to another with `Fx.stretch`, lightning one ribbon (bolt3d), the great beam of the lighthouse beam3d.
  Whatever turns to the camera and is not always one size needs `billboard_keep_scale`: without it Godot draws every piece at full size, those not born yet as black spots. `Fx.great_fall` and `Fx.light_home` are how the great ones end.
- In a shader `pow(x, y)` of anything that can be below nothing, even by a hair, is not a number and shows as black specks, on some graphics cards and not on others: write `pow(max(x, 0.0), y)`, and a square as `x * x`.
- The weather by day: scripts/game/weather.gd. `Weather.of(day)` makes it out of the number of the day and of what the night brings (a storm: rain all day; sea fog: mist in the morning; days 1, 2 and the snow days are left alone), so nothing is saved.
  `World.grey` shuts the sky in World.sky_light, `g_wet` darkens and polishes land3d, model3d and plant3d (what a creature or a person wears hardly at all), `g_rain` draws the rings on sea3d. Tell the shaders through `Weather.tell`, which remembers it, so that a test can look. NightSky has the one of home
  (`dir.sky.day`, and `over` at dusk: the stones stay wet for a while), an Expedition one of its own unless it is under water or it snows there. A wet day is one more cast, a misty one thing more on the shore. Pictures are always of a fair day unless the shooter is told `weather=…`. Test: `--test-weather`.
- Clouds: tools/clouds.py makes four heaps (art/tex/clouds.webp: which way the surface faces, how deep in a crease, how much there is), shaders/cloudbank3d.gdshader lights them. Thin mist (Mist Buoys) is still shaders/cloud3d.gdshader.
- What everybody at home does by day: scripts/game/day_life.gd. `Walker.stroll` is a walk in their own time; any `walk` or `halt` ends it, and whoever began it sees that `strolls` has changed. `tools/dev/walk.sh <name> 12,70,DAY late` watches three minutes of each of those days, calls the Keeper away every so often and lights the lamps while everybody is out.
- Where a sound comes from: `Audio.at(place).sfx(name)` leans it to that side of the screen; `Audio.sfx(name)` alone is in the middle, for pages, buttons and whatever has no place.
- Voices: scripts/units/voices.gd. Each kind of creature has one line in SAY (sound, loudness, pitch); one of them that is on the screen speaks every two or three seconds, a kind new to the night at once.
  A new creature needs a line there: `--test-voices` fails without it (`--test-voices=9,37` picks the nights it listens to).
- Lantern Rock's own look: Looks.SEASONS, one per chapter, and the four seasons, ten days each, in the Long Watch. Looks.dress_home puts it back after a trip.
