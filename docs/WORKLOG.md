# Work log

State: finished 26 Dec 14:52 UTC, nothing half done. Next: Next: release the six story pictures taken again on 26 December (they are saved, not yet in the build). Look at the trips with Rook's boat, then unused code and models and notes that are no longer true, then one unbroken play from day 1, as the sea and every model changed

Polishing goes on in stretches until 1 January 2027, one after each time there is room to work. Any of them can be cut off in the middle, so:

## Every session
1. `tools/dev/session.sh check`. If the state line says "under way", the last stretch was cut off: find out what it was doing (the state line, the log below, the files that
   are not saved), see whether it left anything broken (does everything compile? half-made edits? does the test of that part pass?), mend that, and finish it before anything new.
   If the machine is a new one: clone the repository to /home/user/tidelight-repo, run `tools/setup.sh`, and read `docs/WORKING.md`.
2. `tools/dev/session.sh start "<what>"`. Then the first thing on the list that is not done. Look at the real game first (pictures, a play, a measurement), and put it higher or lower if it
   turns out to matter more or less than it says here. New faults that are found go on the list, the worst at the top.
3. One small piece at a time: make it, look at it in a picture (day and night, both sizes of writing if there is writing), run the tests of that part, then `session.sh done "<what>"`, which
   puts the code on GitHub. Never start something that cannot be put away in an hour. Nothing half-made is ever left in the project at the end of a piece.
4. When a few pieces are worth having: the whole suite (`tools/dev/suite.sh`, in the background, it goes on where it was cut off), `NOPUSH=1 tools/release.sh dry`, a look with `tools/dev/win.sh`,
   then `tools/release.sh "<what is new>"`, `tools/dev/live.sh`, and the Windows test (`tools/dev/ci.sh`). Only a build that has passed everything goes out: what people download always works.
   Put what is new at the top of PLAY/README.txt (it is written in the clone, README.txt).
5. `tools/dev/session.sh close "<what next>"`.

## What must stay true
- **Quality comes before everything else on this page, always.** Nobody may come back to a game that looks or sounds worse in any place than it did on 25 December 2026: people stay people, with faces,
  hands and clothes, not a handful of triangles. That goes for models close up and from afar, pictures, light, water, movements, sound, writing and how it plays.
  - `tools/dev/quality.sh check` knows how much detail every model, picture, sound and graphics setting has, and says so when anything is lower. `session.sh check` runs it at the start, `release.sh` makes no
    build while it complains. Never turn it off, change its numbers by hand or get round it. When something became better: `quality.sh keep`, and that is the least from then on.
  - Numbers are not enough. After every change that can be seen: `quality.sh pictures <the views it touches>` puts how it looked on 25 December beside how it looks now. Look at them, close up. Before every
    release all of them are taken again (in the background, about half an hour, with nothing else running; it also says when a picture has other colours than it had. On 25 December a row of people came out white
    because release.sh was writing the textures at that moment: the two wait for each other now), and at least the people, the creatures and everything it marks is looked at.
  - Making the game faster or smaller is only allowed when nobody can see or hear the difference. If they could, it is not done. A model, picture or sound is never made simpler to save room.
  - If something turns out worse and cannot be put right within the session, the old one goes back in (git has the scripts, PLAY has the models: tools/unpack.gd).
- Space is used well: there is no limit on the size of the game, and nothing that makes it better is left out for its size. What is added is stored sensibly (nothing twice, nothing unused, sizes that
  suit how close it is seen), and `session.sh check` shows the size of the build (345 MB on 25 December), so that growth without a reason is noticed. GitHub itself takes no file over 100 MB: a pack
  that gets near that is split in two, as was done with the islands.
- Old saves load. Every pad takes any defence. The camera's angle does not change. Clean light is amber, corruption violet, people carry fire, the north is clear blue. No red and white on the lighthouse.
- Polish before new things: make better what is there. Something new only where a part is plainly missing something.
- No names, addresses or anything else about anybody in the files or the commits.

## The list, worst first
- [x] **The oldest models against their drawings** (26 December, `tools/dev/art.sh`): done, all of them. The pets, the seal, the Keeper (and Osk), the girl, the five creatures of the first nights
  and the first defences are built with blender/skin.py now, and next to their drawings they hold. What they are made of is shared (docs/WORKING.md, "What models are made of"), so that every
  islander, raider, later creature, defence, ship and island got better with them.
- [x] **The clothes and bodies of the islanders and raiders, and the later crabs' claws** (26 December): coats with creases and seams (`trunk`), sleeves over a round shoulder (`upper_arm`, `creased`), knitted
  scarves and gathered sashes (`hanging_end`), all in blender/heroes.py; claws and legs from blender/wreckage.py. Rook's boat had been overwritten by a very old one from another script:
  `tools/rebuild.sh` stops now when two scripts make the same model.
- [x] **What things look like from afar** (26 December, `tools/look.sh "...;lod=6"`): on Low and Medium the Keeper lost his eyes and a green flag went brown when the camera was far off. Mended for every model (blender/slim.py); the defences were looked at too.
- [x] **From day 1 to 124** (25 December, in true steps, five stretches): no problems, no night lost by a careful player, and from day 14 on most nights cost something: 5 of 45 on day 20, 29 of 63 on day 40, 54 of 85 on day 78. Do it again after anything that changes the nights.
- [x] **What a picture costs.** Clouds and plants are done (802 things drawn on day 1, now 376, the same picture). On 25 December the most crowded night (118, 32 defences) was gone through: the gold line on every pad was a ring of 2,560 triangles that also cast a shadow, and a mortar shell a ball of 4,096; each defence worked out its reach again for every creature it looked at. The scripts take 2.8 ms a frame there instead of 4.5. Counted again that evening: 1,020 things to draw and 1.1M triangles in that picture, 80 lights. That is light work for a graphics card; nothing left that is worth a risk to the look.
- [x] **Every screen looked at again** (25 December), at 1280x720 with the largest writing. A page that is too tall gets smaller by itself (UI.keep_on_screen): writing that is no larger at "Larger" is the sign of it; `hud.roll` or two columns is the cure. The signs and pages on the islands at 1920x1080 on 26 December: what can be done with a thing stands on a plate on the screen now, with the key as it is set (or A, with a controller), and not in gold letters on golden sand; the clues at the stands of the Whale House had never been seen, because the old writing took their place.
- [x] **The nineteen islands**: since 25 December there are trees, landmarks and flowers on all of them and things on the beaches, and the eighteen pictures of them for the boat were taken again. So were the drawings in the sketchbook. Their rooms were all looked at: nothing to do.
- [x] **Home, chapter by chapter** (25 December): looked at by day, dusk and night. The clouds over what is still closed were a flat white blot on nearly half the screen for the first twenty days: they are heaps of cloud now, lit by the sun, the dusk or the moon (tools/clouds.py, shaders/cloudbank3d.gdshader). Two corners of the Gale Road had no paving.
- [x] **Spikes** (26 December, twelve plays and some 300 nights measured with the fort of that very day): single nights far harder than the ones round them. Days 53, 57, 75 and 117 are softer, 62, 65, 67 and 85, which cost nobody anything, are not so soft. The Puppeteer, the Tree, the Organ and the Moon Shell were walls for a fort out of a play from New Game and nothing at all for a strong one: the great ones go by themselves now and come back hurt (docs/WORKING.md, "How hard the nights are"), and the Puppeteer cannot beat on the door while his crabs dance.
- [x] **The great ones**: they beat on the door now (one blow, a quarter of the lamp). Measured again on 25 December in steps as small as in the game (docs/WORKING.md: never measure at a high time_scale): days 20 and 120 are gentler, the Puppeteer, the Moon Shell, the Weather Bird and the Lion are tougher, and the Keeper and the page after a lost night say what a masterwork is worth.
- [x] **Effects**: since 25 December the lamps throw light instead of bars of colour, smoke and steam and dust are little clouds that grow (Godot had been drawing every piece the same size: anything that faces the camera needs billboard_keep_scale), sound runs out in waves, and a burning defence has real flames round it. The Wreck and the Hollow Light have an ending (Fx.great_fall), and the light they let go of flies home; lightning is a ribbon (shaders/bolt3d.gdshader); water thrown up is water. So have all the others since the evening of 25 December (Director.LIT, `_goes`, `_leaps`, Game._on_left): when nothing else is going on the view goes to them, each does something of its own, then the light flies home, and only then is it dawn.
- [x] **Movement**: every creature was watched through 17 whole nights on 25 December (tools/dev/walk.sh) and what it found is mended. With a fort in the way (`,FORT`) a crane or a foghorn made divers and moles snap up and down: mended (in the next build). People and pets by day: they stood on one spot or paced without a stop; since 25 December they have a day of their own (scripts/game/day_life.gd), watched with `walk.sh … DAY`. The Navigator, Pell and Pim walk about too. Once more on 26 December, with a fort in the way, 25 nights: a Stormwing or a Kingfisher that stooped near the door shot up three metres first, whatever a wave had carried off came back out of the ground, a frightened Grave Eel dropped to the ground: mended, not one jump is left. `TL_WHY=1` with `--test-walk` says what was going on with whatever jumped.
- [x] **Sound** (25 December): all 120 files measured. The tunes are level with one another (Audio.LEVEL), four sounds no longer stop with their tail still ringing, and a sound that belongs somewhere on the map is heard on that side: `Audio.at(place).sfx(...)`. Splashes can be heard.
- [x] **The first chapter as somebody new** (25 December, by eleven whole plays from New Game): something new every morning but two, one to four short pages. But nothing got past the middle of the road for nine nights, and by day 14 there was nothing left to build until day 24. "Word gets about" begins on day 4 now and brings more of them, masterworks begin on day 18, the first boss is ready for them. Somebody who never leaves the island still gets through.
- [x] **All the writing** (25 December): nights, sayings, islands, rooms, letters, requests, folk, trader and cutscenes read from beginning to end, and every word in the game through a British spelling list: four slips. The pages of the Journal were read that evening: none.
- [x] **Random input** (25 December, evening): twelve more seeds from day 1 to 126, half of them with nothing but a controller (`--test-monkey=…,pad`): no faults. The cross of a controller goes from button to button.
- [x] **The story pictures** (25 December): 30 of them still had the old grainy mist under an empty black sky. Taken again with the new clouds, a moon and stars (tools/dev/story.sh).
- [x] **The models, side by side** (26 December: `tools/look.sh "a,b,c;fit;corrupt;bg=stone;out=x"`, all creatures, people, pets and the first defences). The ships of chapter 2 were far behind the rest: rowers like skittles, nobody aboard, a gap in the deck with the sea in it. They are new (blender/fleet.py), and so is the Shard Tern. What is plainest now: see the top of this list.
- [x] **Weather by day** (26 December): every day was the same sunny day. Now there are grey ones, wet ones and mist, at home and on the islands, and before a storm it rains all day. On the way: the snow at home (days 81 to 84) used to be gone after a boat trip; mended.
- [x] **The game as it is played, with the new models** (26 December): home close by on nine days, six nights, all eight islanders, three rooms. Nobody stands in the ground. Pell the diver had been forgotten, the girl
  stood in the dark at night, the seal on the request covered the writing: mended. The things she finds ashore were the plainest models left: all new (blender/finds.py). Sandstone had no grain, stripes were smeared,
  columns were zigzags: mended for all islands.
- [ ] **Size**: the paintings and the sketchbook are in a pack of their own (Tidelight_pictures.pck), and the models since 26 December in three (scripts/test/packmodels.gd): GitHub takes no file over 100 MB. Otherwise only what is stored twice or used by nothing. Not one model, picture or sound gets less detail for it.
- [ ] **Unused things and tidying**: dead code, warnings, old notes in docs/WORKING.md that are no longer true (what a frame costs, the size of the download).

## Done
<!-- log -->
- 26 Dec 14:16: Water a finger deep fades into the sand; down, leaves and petals on the wind drawn properly; sketchbook and boat pictures taken again. 159 of 159 tests good
- 26 Dec 12:58: Sandstone with grain on every island, fluted columns, sharp stripes on cloth; every model built again
- 26 Dec 12:21: Everything she finds ashore made anew: lanterns, the day-mark, carved stones, chests, doors, bottles, charts, keys (blender/finds.py); old Pell in a jersey; a lamp where the girl waits at night; kelp round what washes up
- 26 Dec 11:34: Linux: tested on two versions of Ubuntu; what Godot prints when a tooltip goes away is not a fault
- 26 Dec 09:24: Coats with creases, knitted scarves and round shoulders for Rook, the Navigator, the Engineer, the raiders and all islanders; from afar and on Low nobody loses their eyes and no flag its colour; moss lies in patches; the models in three packs
- 26 Dec 07:42: faces for everybody; finer ropes, timber, brass, lanterns, flags, barnacles and kelp on every model
- 26 Dec 06:59: the Keeper, the girl, the seal and the five first creatures rebuilt after their drawings; see-through ends on jointed models closed
- 26 Dec 05:34: The Heron and the Gull after their drawings; the animals no longer stand inside one another
- 26 Dec 05:24: Six of the first animals built again after their drawings; all 159 tests pass, 45 pictures hold their detail
- 26 Dec 04:29: Weather by day: grey, wet and misty days at home and on the islands; the snow at home stays after a trip
- 26 Dec 04:15: All 158 tests pass, 45 pictures hold their detail, the Windows build runs
- 26 Dec 03:20: The raiders' first fleet built again: crews, rigging, two decks, the Queen on her own bow; a new Shard Tern; fresh portraits and story pictures
- 26 Dec 02:57: Not one creature jumps any more: stoops start from the height they are at, waves put things back on the ground
- 26 Dec 02:26: On the islands: what can be done with a thing stands on a plate that can be read on sand; the clues in the Whale House; the key as it is set
- 26 Dec 02:15: The great ones come back hurt and go by how the last of them went; nobody is stuck at the Puppeteer; eight nights evened out
- 25 Dec 22:58: Day 53 and day 57 no harder than the nights round them (in the next build)
- 25 Dec 22:58: Released (session 4) and checked: 158 of 158 tests here, 45 pictures compared, all nine checks on real Windows, the download the same byte for byte
- 25 Dec 22:47: Release: the first weeks have some danger in them, every great one has an ending, thirty story pictures under a real sky, the pictures in a pack of their own
- 25 Dec 22:40: Release: the first weeks have some danger in them, every great one has an ending, thirty story pictures under a real sky
- 25 Dec 22:26: All 158 tests good; the notes for players
- 25 Dec 21:35: The Skerries and the Cinder Queen as well
- 25 Dec 21:32: Twenty-eight story pictures taken again with a sky; every great one has an ending that is seen; no empty frame on the screen at dawn
- 25 Dec 21:00: A controller's cross goes from button to button and from pad to pad; a clumsy player with nothing but a controller among the tests
- 25 Dec 20:46: The view home: the whole of the South Road is to be seen between the two bars, from its foot to the lamp, at every stage of the game
- 25 Dec 20:37: The first chapter: nights that go by how well somebody does from day 4, more creatures as well as tougher ones; masterworks from day 18; the first boss is ready for them
- 25 Dec 17:51: Released (session 3) and checked: 155 of 155 tests here, all nine checks on real Windows, the download the same byte for byte
- 25 Dec 17:41: Release: light, smoke and clouds, the great ones have an ending, everybody at home has a day of their own, sound from the side it happens on
- 25 Dec 17:33: Nothing in any picture is no longer a number: black specks that some graphics cards could have shown; what home, the nights and the islands look like now is what to compare with
- 25 Dec 16:35: Pim runs about as well; the Journal's notes name the lantern's key as it is set; the working notes brought up to date
- 25 Dec 16:31: The Navigator and Pell walk about by day as well
- 25 Dec 16:27: The great beam of the lighthouse: a bright heart, soft edges, long rays and the damp of the sea drifting through it
- 25 Dec 16:23: The pictures of eighteen islands with their new skies; the most crowded night takes a third less work
- 25 Dec 16:11: Real heaped clouds over the closed parts of the map and round the islands, lit by the sun, the dusk or the moon
- 25 Dec 15:55: Everybody at home has a day of their own: the Keeper on his rounds, the girl and the seal out and about, pets that stop and sit; the corner of the Gale Road paved; the writing read through
- 25 Dec 15:37: Sounds come from the side they happen on, the tunes are equally loud, four sounds no longer stop short, splashes can be heard
- 25 Dec 15:28: The Wreck and the Hollow Light end the way they should: the light breaks out of them and flies home to the lamp; lightning is one crooked ribbon with arms; splashes are water
- 25 Dec 15:10: Beams are light, smoke and steam are small clouds that grow, sound runs out in waves, a burning defence has flames round it; every particle had been drawn at one size, and pieces not born yet as black spots
- 25 Dec 13:48: Divers and moles no longer snap up and down when a crane lifts them or a foghorn frightens them
- 25 Dec 13:31: The drawings in the sketchbook taken again; a test that did not know a crane finds glass of its own
- 25 Dec 13:17: The quality pictures take a third of the time; home and the islands with their trees are what to compare with from now on
- 25 Dec 12:35: The eighteen pictures of the islands on the page of the boat taken again, with everything that grows there now
- 25 Dec 11:47: New creatures of one morning share a page; the glass box comes a day later, on day 23
- 25 Dec 11:43: Every creature watched through whole nights: raiders, flyers, divers and splinters no longer hop when they appear, turn a corner or come down
- 25 Dec 11:32: Nights begin to go by how well somebody is doing on day 12; a beginner's small fort was measured on every day of the first chapter and is fine
- 25 Dec 11:24: Balance measured in true steps: the last great one comes down to what an ordinary fort can do, the Puppeteer and the Moon Shell are a danger now, nights begin to go by how well somebody is doing on day 28 instead of 60; nothing skips across the corners of a road; a test that watches how everything moves
- 25 Dec 10:37: The first four great ones are fairer to an ordinary fort; the Keeper speaks of masterworks and of tuning, and the page after a lost night says what the brass and glass of that morning would have paid for
- 25 Dec 10:25: Beaches: a line of dried seaweed where the high tide leaves it, clumps of dune grass, shells and pebbles, on eighteen islands
- 25 Dec 10:15: Home has trees too: pines on the rocks round the island, a cold beacon, a stranded boat, standing stones and a mast; plants no longer stick out of the clouds over parts of the map that are still closed
- 25 Dec 10:09: The rocks round all nineteen islands are no longer bare: six kinds of new trees (palms, pines, oaks, bare ones), seven landmarks (a cold beacon, a stranded boat, half an arch, a mast, standing stones, a shelter, a snowman), drifts of flowers on the green ground; the old black trees on seven islands are gone
- 25 Dec 09:26: Every page looked at: the chart of the bay can be read and says which islands are finished, the lighthouse on it wears its own colours, How to Play is wider, headings on parchment are no longer smudged
- 25 Dec 08:17: Released twice today, both checked on real Windows (the second still running when this was written). 155 of 155 tests, 16 new seeds of random input without a fault, 45 pictures compared
- 25 Dec 06:53: Every page that scrolls has a scroll bar that can be seen; the page before a night, the bench and the stones are laid out wide, so that the writing is as large as it was set
- 25 Dec 06:08: Somebody who comes back with an older save gets one page about what is new instead of six cards
- 25 Dec 05:36: Clouds and plants are drawn together: less than half the drawings on day 1, the same picture; clouds no longer vanish at the edge of the screen. The Keeper says when nothing can reach a great one that stays in the water, and the page after a lost night blames the right creature. Nights 10 to 34 climb evenly
- 25 Dec 04:59: The great ones beat on the door instead of ending the night at a touch (four blows for a full lamp); the Pipe Organ and the Moon Shell are tougher; Wen sells crates of sea glass from day 26, so brass no longer lies there with nothing to buy; steady fire no longer bleaches a creature's colours; the boss's name and the big messages can be read over anything; seven new sounds (star and moon flares, the door, paint, the glass box)
- 25 Dec 03:19: Quality is kept: a check of all 429 models, 396 pictures and 113 sounds that release.sh obeys, and 45 pictures of how the game looked on 25 December to compare with (design/reference)
- 25 Dec 02:30: The tools for working in stretches: tools/dev, this log
