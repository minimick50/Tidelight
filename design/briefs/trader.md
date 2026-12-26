# Task: Old Wen the trader, and what the tide brings (your copy: work/trader)

Two pieces that give the home day more to do and give sea glass and brass more uses. Read first: DESIGN_120_DAYS.md, scripts/game/game.gd (how a
day runs, _spawn_wild and _gather, the girl's walks, dialogs, saving, begin_night), scripts/ui/hud.gd and ui.gd (the look of panels), scripts/g.gd
(state, saves, costs), scripts/game/nights.gd and director.gd (flares, fog, moths that snuff lanterns, how damage and leaks work),
scripts/world3d/world.gd and map.gd (the dock, the sea), blender/nights.py (trader_boat) and blender/characters.py (trader).

## Old Wen: `scripts/game/trader.gd`, `class_name Trader`
A lamp-oil trader, a friend of the light. On days 4, 8, 12, 16 and 19 her barge (`models/trader_boat.glb`) sails in from the east soon after dawn with a small
wake, ties up on the free side of the dock and bobs there; Wen (`models/trader.glb`) stands on the deck or the dock and looks round at people.
Clicking her or the boat, or a "Trader" button on the action bar, opens her shop. When the lamps are lit in the evening she casts off and sails away
before the first wave. She must never stand in the way of the girl's boat, the build pads or the sea lane's creatures.
The shop is a warm, good-looking panel: a live 3D portrait of Wen on her barge (SubViewport with lamplight), a greeting that changes with the day
and how the last night went, and five offers with picture, price, plain description and a Buy button that shows clearly when you cannot
afford it or already bought it. Offers come from a stock of at least twelve, chosen from the day number, always including something useful for the
coming night, for example: lamp oil (+4 Light now, never above the most the lamp holds), a bigger oil tank (+2 to the most Light, for good, at most three
in the chapter), flare shells (+1 flare tonight), a flare rack (+1 flare every night, once), harpoon heads (harpoons +15% damage tonight), hammered
bell rope (bells reload faster tonight), moth-proof glass (no lantern can be snuffed tonight, only offered when moths that snuff are coming), storm
shutters (the first three creatures to reach the lighthouse do no harm), a sea chart, bait (+2 casts today), brass for glass and glass for brass
at a fair rate, a rumour (she tells you exactly where something you have not found is, true in the data). Every effect must really work in the night
code and end when it should. Price them against what a player really has: a trip gives roughly 6 to 10 sea glass and 60 to 150 brass, and until now all the
buildings together only cost 7 sea glass. It must be impossible to earn endless goods by trading back and forth.
Show the active one-night helps on the night bar or in the "Tonight" panel so the player knows they are on.

## What the tide brings: `scripts/game/flotsam.gd`, `class_name Flotsam`
Every morning one to three things have washed up or drift near the shore: a crate, a barrel, a net with green glass floats, a bottle with a letter, a broken
oar with a name on it, a lost lantern. More after storms, spring tides and big nights. Build the models in `blender/flotsam.py` (`models/flot_*.glb`), in the painted
style, clearly visible at 24 pixels per metre with a gentle glint, bobbing if they float. They lie where the girl can really get to them by the
island's paths (test every spot on both tides), never on a build pad or a road creatures use at night. Clicking one sends the girl to fetch it the way
wild creatures are gathered today, with a small moment when she picks it up, and gives something small: brass, sea glass, a cast of bait, a chart now and then, or a
letter. Letters: at least twelve short ones (40 to 80 words each) by different hands: other keepers along the coast, a child, a ship's cook, the raiders'
deserter, a rhyme. They hint at the story in DESIGN_120_DAYS.md without giving away what the player finds out later. Keep them in a constant
`Flotsam.LETTERS` = {id: {"title", "from", "text"}} and found ones in `G.state.letters` (an array of ids), so a journal can show them.
Uncollected things are gone by the next morning.

## Rules
- Keep almost everything in your own files. In game.gd, hud.gd, g.gd, director.gd, tower.gd and world.gd add only the few lines that call them, because
  other people are changing those files too. List these lines in your report.
- New state keys get defaults in G's new-game state AND are filled in when an older save is loaded. "Back to dawn" after a lost night must not lose or double anything.
- Old behaviour must not change otherwise. Run `XDG_DATA_HOME=<your own folder> godot --headless --path . -- --test-flows > log 2>&1` (it must end the way it does
  before your change; run it once before you start) and write your own headless check `scripts/test/daycheck_trader.gd` that drives both features through
  real game calls: each offer bought and its effect measured in a real night, prices refused when too poor, save and load on a trader day, every flotsam
  spot reached at low and at high tide, every letter found.
- Take real pictures: the barge arriving, moored, leaving; the shop with little and with plenty of money; each flotsam model on the shore at the
  normal camera distance and close; a letter being read. 1600x900 and 1280x720. Nothing may overlap, be cut off, float in the air or sink into rock.
  scripts/test/shooter.gd can set the day, press buttons and call methods. Improve trader_boat and trader (blender/nights.py, trader() in
  blender/characters.py) if they do not hold up next to the paintings.
Files you own: scripts/game/trader.gd, scripts/game/flotsam.gd, blender/flotsam.py, models/flot_*, models/trader*.glb, scripts/test/daycheck_trader.gd
(plus the connecting lines).
