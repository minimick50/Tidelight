# Task: the lighthouse, the cottage, the workshop, the pet station (your copy: work/buildings)

You own these functions in `blender/buildings.py`: `lighthouse(lvl)` (models lighthouse_1 to lighthouse_4), `cottage()`, `workshop()`, `station()`, and any helpers for them.
Another builder owns the rest of that file (lamp posts, bollard, barrel, crate, flagpole, pool, boat): do not touch those functions.
Run: `buildings.py -- lighthouse|cottage|workshop|station`.

Designs: `design_buildings.png` (lighthouse_1 to 4, workshop_lh, hut_front, hut_side, boathouse, shed_1); paintings `art/scenes/lighthouse_stages.jpg` (the four stages with
close-ups of the lamp room), `day_base.jpg` (lighthouse, cottage and workshop with its forge, seen exactly from the game's angle: this is the main target),
`fort_day.jpg`, `fort_night.jpg`, `night_one.jpg`, `island_sunset.jpg`.

- **Lighthouse** (the heart of the game: spend the most care here). Tapering round tower of pale cream dressed stone, big blocks of slightly different cream, pink and grey, a few
  chipped, a heavier darker base course and three steps up to an arched plank door with a stone surround and a lamp beside it; small arched windows with warm light; a corbelled stone
  collar; a brass gallery with a thick rail, posts with ball caps and riveted plates; a big lamp room with tall amber glass panes between stout brass bars, a glowing lens inside; a
  dark brown-copper dome in ribbed segments with a brass rim, a ball finial and spike. Keep the footprint (radius up to 1.85), about 7.6 m tall, the marker `lamp` in the middle of the glass, and the door on the front.
  Level 1 plain; level 2 adds a rope swag round the gallery, a bell on a bracket, rope coils and mooring posts; level 3 adds riveted brass patches and bands, a teal flag with the wave
  emblem, crates; level 4 adds a tall mast with a big flag, a hanging lantern on an arm, a winch with rope and a net. Each level must look clearly grander than the last from the game's angle.
- **Cottage**: joined-on keeper's cottage: pale stone walls with a timber frame at the eaves and gable, steep dark brown-grey slate roof in thick uneven overlapping slates with a sagging
  ridge, stone chimney with a pot, arched plank door with lamp, warm lattice windows with sills and shutters, flower box, a bench, a barrel, firewood. Footprint about 3.0 x 2.6 m, front to -Y. Put an empty marker `smoke` at the chimney top.
- **Workshop**: open-fronted timber smithy as in day_base: thick posts and braces, slate and plank roof, big brass gear on the gable, stone forge with glowing coals and a chimney (markers `forge` at the
  coals and `smoke` at the chimney top), a cream and teal canvas awning with the wave emblem, workbench with tools, anvil, vice, hanging tools, crates, a crane arm with chain and a hanging crate.
  Footprint about 3.8 x 2.6 m plus the awning (1 m to the front), front to -Y.
- **Pet station**: the round stone hut of hut_front and hut_side made small: low round stone wall, shaggy overlapping shingle roof with a brass finial and a teal flag, round-topped teal door with a paw or shell shape on
  it, two lanterns, a teal awning, basket of scrolls, barrels, a food bowl and a little ramp and cat-flap door for the animals. Footprint radius about 1.3 m, front to -Y.

Budgets: lighthouse up to 45,000 vertices, the others up to 35,000 each. There is only one of each on screen.
Check them standing on the island with land.sh by day, dusk and night (`home;cam=0,-1,18`), as well as on the look bench.
Files you own: the functions above in blender/buildings.py and their glb files in models/.
