# Task: the pets and small wild creatures (your copy: work/pets)

You own in `blender/characters.py` the functions `gull()`, `hermit()`, `small_crab()` (models wavecrab and wild_spearcrab), `heron()`, `kelpeel()`, `puffer()`, `puffin()`, `wild_urchin()`, and in a NEW file `blender/pets.py` one new pet. Another builder owns keeper(), girl(), seal() and the helpers
face, boot, limb_walk, and a third owns trader(): do not touch those.

Designs: `design_creatures.png` and `design_people.png` (gull_main/front/fly1/fly2, wild_hermit, wild_heron, wild_kelpeel, wild_puffer, wild_spearcrab, wild_urchin, wavecrab, pet_pebble_puffin, pet_scout_otter; enlarge the single pictures in art/sprites/).

- gull (Driftwood Gull): a bird made of slim painted driftwood boards for feathers, teal, cream and orange, lashed with rope, brass-ringed amber eyes, hooked beak, coral crest, starfish, teal ribbon.
- hermit (Lantern Hermit): a small red-orange speckled hermit crab living in a big tilted brass storm lantern with glowing cracked amber panes, riveted bands, ring, kelp and coral, bright teal eyes.
- wavecrab: teal and gold plated shell with a snail shell, weed and a tiny lit lantern hanging at its side, long curved golden legs, stalk eyes. spearcrab: low shield of rusty riveted plates with a long broken harpoon as a lance, coral, starfish.
- heron: tall wading bird of grey driftwood with layered wooden feathers, brass knee joints, glowing teal eye, weed. kelpeel: a long flowing eel with see-through-looking teal body, glowing head and ribbons of golden kelp for fins.
- puffer: round pale blue glassy pufferfish with a warm glow inside, soft spikes, big gold eyes, round mouth, fan fins and tail. wild_urchin: dark purple urchin with long amber-tipped spines, barnacles, starfish, three teal eyes.
- puffin (Pebble Puffin): stout young puffin with a big orange beak, white cheeks, teal wave scarf with a brass lighthouse pin, satchel, little brass lantern, orange feet.
- NEW pet_scout_otter (Scout Otter): brown otter with a cream muzzle, teal scarf with a pin and tassels, little packs on a belt, a brass lantern in one paw, long tail. Animations: walk, idle.
Read `scripts/units/puppet.gd` and the old functions first and keep every part, marker and animation name; sizes come from G.SPRITE_H in scripts/g.gd. They are small on screen (0.6 to 1.1 m tall), so push the silhouettes, the
colours and the one feature that makes each of them special, and give every one a lively idle.
Budgets: 6,000 vertices each.
Check on the look bench with `unit` at ppm 140 and 60, by day and night, at yaw 0, 45, 90, 180, at several moments of every animation.
Files you own: the functions above in blender/characters.py, blender/pets.py, and their glb files in models/.
