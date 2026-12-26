# Task: the defences (your copy: work/towers)

You own `blender/towers.py` and the models harpoon_1 to 3, bell_1 to 3, lamp_1 to 3, watch_1 to 4. These are what the player builds and looks at most, so they must be
the best models in the game.

Designs: `design_towers.png` (every one of them; single pictures in art/sprites/). Paintings: `day_base.jpg` (brass harpoon guns on round stone platforms, seen from the game's angle), `night_one.jpg` (harpoon and
watchtower at night), `tides.jpg` (parchment drawings of lamp, harpoon and bell with their plans from above), `defence_dusk.jpg`, `fort_day.jpg`.

Read first how the game uses them: `scripts/units/tower.gd`, `scripts/units/puppet.gd` (the part named `turret` is turned towards the target; the harpoon's turret has its own zero direction: see `_load_model`),
`scripts/units/fx.gd`, `scripts/world3d/world.gd` pad(), and the old towers.py for part, marker and animation names (`turret`, `ring`, muzzle or lamp markers). Keep all of them, the overall heights
and the footprint: a tower stands on a round pad whose floor has a radius of 0.95 m, so its base must fit inside radius 0.95 (after the game scales it by 1.1).

- harpoon: a tapering mossy stone plinth, a ring mount, thick riveted timber and brass cradle arms, a heavy brass-bound barrel wound with rope like a winch drum, a long barbed steel harpoon, a hanging
  amber lantern on a bracket, brass mooring ring, starfish and barnacles. Level 2 adds the big gear wheel, a teal wave banner plate and a second lantern; level 3 a great brass wheel over the drum, two pennants, a wider plinth.
- bell: two stout teal-painted timbers on a mossy stone step, a heavy beam lashed on with rope crosses, a big green-gold bell with a raised cream-gold wave band and a clapper, a hanging lantern.
  Level 2: heavier frame with brass corner boxes, braces and a pulley wheel with a rope; level 3: carved posts with domed brass caps, a round wave medallion, two long banners, small lit windows in the stone feet, steps.
  The bell swings in the `ring` animation.
- lamp: round stone base with an arched glowing window and moss, a timber gallery on brackets with brass rails, a round lamp room with a huge glowing ringed lens facing the enemy, a red tiled roof in segments and a golden
  whale weather vane. Level 2 wider with rope swags; level 3 with four ball-topped posts, teal wave panels and three windows. The lens must look like a real light source at night.
- watch: a square tapering timber tower on a stone step with corner posts, braces and lit slots, a ladder, a jutting platform with rails, a small lantern room on top with a copper dome, a teal wave flag, a bell on an arm. Level 2 adds
  a triple cannon, more banners and crates; level 3 taller with two triple cannons and lanterns at the foot; level 4 with a great brass ring cage round the lamp.
Every level must look clearly better than the one before at 24 pixels per metre, and the four kinds must be easy to tell apart from above at a glance: long gun, big bell, red roof with a bright lens, tall tower with a flag.

Up to 17 towers stand on the map: budget 16,000 vertices each (watch up to 20,000).
Check: each kind on the look bench at ppm 140, 45 and 24, by day and night, turned (yaw=0, 45, 180), and all of them in the real game in one picture (`shoot.sh` with build steps if the shooter has them; otherwise place them by editing nothing but a
test scene of your own that you delete afterwards).
Files you own: blender/towers.py, models/harpoon_*, bell_*, lamp_1..3, watch_*.
