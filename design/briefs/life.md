# Task: living things around the islands (your copy: work/life)

The islands look still and empty between the player's own actions. Bring them to life by day, at dusk and at night with small creatures that go
about their business, react to people, and never get in the way of play. Build the models in `blender/life.py` (exported as `models/life_*.glb`)
and one script `scripts/world3d/life.gd` (`class_name Life extends Node3D`) that both the home island and the trip islands use.

Creatures (all in the game's chunky painted style, readable at 45 pixels per metre)
- Gulls: circle over the cliffs on wide lazy loops, land on perches (posts, rocks, roofs), preen, look about, take off when somebody comes close.
  `models/gull.glb` exists; look at how gulls are used today (`grep -rn gull scripts`) so there are no doubles, and take over what is
  there if yours is better. Give them a shadow on the ground or water.
- Butterflies (two or three colourings, yellow, white and pale blue) dancing around flowers by day, settling, lifting off.
- Shoals of small silver fish as dark darting shapes just under the surface of shallow water, turning together, scattering when
  somebody walks by, plus now and then a bigger fish that jumps with a splash and rings.
- Tiny shore crabs (hand-sized, cream and orange, clearly friendly, nothing like the dark enemy crabs) that scuttle sideways on sand and
  rock and hide when somebody comes near.
- Far out: two or three dolphins or a whale's back and spout, rarely, by day.
- Dusk and night: fireflies (soft amber points that breathe) over plants, and in clean shallows a few small jellyfish with a gentle
  blue-white glow. During night battles nothing may distract from the enemies: only fireflies away from the roads and jellyfish, both faint.
- On trips `kind` changes the mix: "reef" more fish and crabs, "gulls" many gulls, "garden" butterflies, dragonflies and jellyfish, "wreck" crabs
  and gulls, "drowned" few and shy, with pale fish.

The script's interface (keep to it exactly, I will connect it)
    var life := Life.new(); parent.add_child(life)
    life.setup({"kind": "home", "rect": Rect2(...), "height": Callable(x: float, z: float) -> float, "tide": Callable() -> float,
        "perches": Array[Vector3], "flowers": Array[Vector3], "avoid": Array[Vector3], "cam": Camera3D, "seed": int})
    life.set_light(night: float, dusk: float)      # called every frame or when it changes
    life.set_walkers(points: Array)                 # Vector3 positions of people and pets, called a few times a second
    life.set_calm(on: bool)                         # false during a night battle: hide what would distract
    life.clear()
`height` gives the ground height at x, z (below about -1.5 is open sea floor); the water surface is at y = tide(), between -0.35 and 0.45.
`perches` and `flowers` may be empty: then find sensible places from `height` yourself.

Rules
- Cheap: MultiMesh for shoals, butterflies and fireflies; at most about 40 nodes in all; no per-frame searching of the scene; nothing
  outside the camera's area needs updating every frame. Print nothing.
- Motion must look alive: easing, pauses, small random differences, wings that flap in a believable way, never sliding or popping.
- No gameplay effect, no clicks taken, no saved state, and no sound calls except the ones that already exist (`grep -n "func " scripts/audio.gd`).
- Try it in your copy on the home island and on the reef (`scripts/world3d/world.gd`, `scripts/explore/expedition.gd`: add the few lines
  that create and update it, and list exactly those lines in your report). Take pictures of several moments, close enough to judge.
  The light rule applies: natural light is soft amber or blue-white, never violet, never orange fire.
Files you own: blender/life.py, models/life_*, scripts/world3d/life.gd (plus the connecting lines in world.gd, game.gd and expedition.gd).
