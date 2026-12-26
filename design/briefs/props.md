# Task: the harbour and everything that dresses the island (your copy: work/props)

You own in `blender/buildings.py` only: `lamppost(stone)`, `bollard()`, `barrel()`, `crate()`, `flagpole()`, `pool()` (model tidepool), `boat()`, and in a NEW file `blender/harbour.py` everything
new listed below. Another builder owns the lighthouse, cottage, workshop and station functions in buildings.py: do not touch those.

Designs: `design_buildings.png` (every prop_ picture, sailboat, boat_sail, boat_packed, boathouse), paintings `day_base.jpg` (lantern posts on stone pillars, rope posts, the pier with
its crane and boat: the main target), `island_sunset.jpg`, `fort_day.jpg`, `four_islands.jpg` (tents, cranes, awnings).

Rebuild (keep names, sizes and marker names; the game places them already):
- lamppost: a chunky square stone pillar (0.55 m wide, 0.62 m tall, two courses with a cap stone, moss at the foot) carrying a big brass lantern (0.55 m tall: caged amber glass, domed cap, ring). Keep the marker `light` in
  the glass. lamppost_wood: a stout timber post with an iron foot and a hanging lantern on a bracket. There are about 30 on screen: at most 2,500 vertices each.
- bollard: thick timber post with a domed brass cap, rivets and rope wound round it (height 0.55 m; ropes hang between these along the roads, so keep the top where it is). About 50 on screen: at most 900 vertices.
- barrel (staves, riveted brass bands, a few barnacles and a scrap of weed), crate (planks, brass corners, a teal stencil), flagpole (brass-capped pole on a stone foot with a long waving swallow-tail flag, teal with a cream wave).
- tidepool: natural pool ringed by mossy boulders with barnacles, clear bright water, sand floor, anemones, starfish, small coral, as in prop_tidepool. Footprint radius 1.35 as now. Look at how the game uses it
  (`scripts/world3d/world.gd`, `scripts/game/game.gd`: search tidepool and pool) and keep the water level.
- boat: the player's boat as in boat_sail: rounded clinker hull with teal strakes, cream wave on the bow, brass rails, a curved brass lamp arm at the bow with a lit lantern, mast with an amber sail with the teal
  lighthouse emblem, crates, a net, a float. Keep its length, name and the parts the game looks for.
New models (each its own glb, name in brackets, front to -Y, on the ground at the origin):
- [hb_crane] the pier crane of day_base: timber post and braced jib with brass fittings, rope and hook, a net holding a crate (part `load` with a gentle swinging `idle` animation).
- [hb_gauge] the tide gauge of prop_gauge, 1.3 m tall, with a separate part `float` that the game slides up and down between markers `low` and `high`.
- [hb_buoy] the red and cream caged buoy with a lantern and teal pennant, 1.4 m tall above the water, with a slow rocking `idle` animation and a marker `light`.
- [hb_stall] a canvas awning on poles over a work table with fish boxes, nets and a lamp, as in four_islands (2.4 x 1.8 m).
- [hb_nets] a drying rack with fishing nets, floats and a string of fish. [hb_anchor] a big rusted anchor leaning on stones with a coil of rope.
- [hb_rope] a rope coil. [hb_cratepile] a pile of crates, barrel and sack under a tarpaulin. [hb_bench] a driftwood bench. [hb_pots] flower pots and a small vegetable box.
- [hb_sign] the teal wooden sign with the wave triangle of prop_sign. [hb_board] a notice board with a little shingle roof, pinned papers and a lamp, 1.7 m tall, clear to read as a notice board from above.
- [hb_telescope] a brass telescope on a tripod. [hb_piles_a, hb_piles_b] groups of three to five old roped timber piles standing in the sea (2 to 3 m tall, weed and barnacles at the waterline which is at height 0 +- 0.45).
- [hb_pillars] a broken row of old stone pillars standing in the sea, as in the far water of day_base. [hb_arch] a natural rock arch with moss on top standing in the sea, about 6 m wide and 4.5 m tall (see boss_night.jpg and four_islands.jpg).
- [hb_dinghy] a small rowing boat pulled up or moored.
Budgets for new ones: up to 8,000 vertices each, the arch and pillars up to 12,000.
Do not place them in the world yourself: give sensible places in your report as a list (name, x, z, turn) after studying the map: `scripts/world3d/map.gd` for coordinates (plaza, dock at z 1.4 from x 7.8 to 16, roads, pads), and
pictures from land.sh. Things in the sea must stay out of the lanes in map.gd.
Files you own: the functions above in blender/buildings.py, blender/harbour.py, their glb files in models/.
