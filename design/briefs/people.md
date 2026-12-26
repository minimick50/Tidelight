# Task: the Keeper, the girl, the seal (your copy: work/people)

You own in `blender/characters.py` the functions `keeper()`, `girl()`, `seal()` and the shared helpers `face`, `boot`, `limb_walk` (other functions in the file use those helpers, so only add options to them; do not break them). Another builder owns the pets and
small creatures in that file, and a third owns `trader()`: do not touch those.

Designs: `design_people.png` (keeper_front/back/fix/cheer/point, girl_front/34/side/back/seal/scope, seal_34/front/side/float; enlarge the single pictures in art/sprites/). Paintings: `boat_fog.jpg`, `stranger_panels.jpg`, `island_sunset.jpg`.

- Keeper: big broad old lighthouse keeper: flat navy cap with brass goggles on it, bushy white hair, eyebrows and a full white beard, thick cream roll-neck jumper with turned cuffs, long navy coat with a short cape over the shoulders, worn
  ochre edges, cream wave marks and big brass buttons, wide brown belt with buckle, pouches, a small lantern and keys, a coil of rope over one shoulder, brown gloves, baggy trousers and heavy boots, a brass lantern in the left hand (lit glass).
- Girl: small and lively: big curly brown hair in a high bun with loose curls, brass goggles pushed up, freckled round face with big eyes and a smile, teal knitted scarf with cream ends, mustard yellow hooded
  raincoat with teal wave marks and a worn hem, brown belt with pouch, compass and spyglass, shorts, cream socks, brown laced boots.
- Seal: round spotted grey seal pup with a pale belly, big dark shiny eyes, whiskers, a red-brown knitted scarf with a brass anchor medal; flippers with toes.

They are read from above at 45 pixels per metre: head, hair, hat, cape, hood and shoulders carry the likeness. Heads about a quarter of the height, chunky hands and boots. Build hair, beard and cloth from many overlapping bevelled locks, folds and panels, not smooth balls.
Read `scripts/units/puppet.gd`, `scripts/units/walker.gd` and `scripts/explore/expedition.gd` (search for girl and seal) and keep every part and animation name (keeper: walk, idle, fix, cheer, point; girl: walk, idle, point, scope, cheer; seal: walk, idle, cheer, sleep,
swim). Improve the animations: a proper walk with knees, arms and coat swinging, head leading; the seal's bounce with a ripple down its body; idle with breathing and looking about.
New animations to add for the girl (the game will use them): `dig` (kneeling, digging with a small trowel, loop), `pick` (bend and pick something up, once, 0.7 s), `cast` (casting a fishing line and holding the rod, loop; the rod only exists in this animation: scale its part to
almost nothing in the others). For the keeper: `carry` is not needed.
Budgets: 14,000 vertices each for the people, 7,000 for the seal.
Check on the look bench with `unit` by day, dusk and night at ppm 140, 80 and 45, at yaw 0, 45, 90, 180, at several moments of every animation, next to each other (are the sizes right: G.SPRITE_H in scripts/g.gd gives the heights the game scales them to), and once in the real game (`shoot.sh "home=3;cam=2,2,16;snap=a"`).
Files you own: the functions above in blender/characters.py, models keeper, girl, seal.
