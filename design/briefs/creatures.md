# Task: the enemies (your copy: work/creatures)

You own `blender/creatures.py` and the models crab, urchin, bellcrab, moth, boss. These come up the road every night, so the player watches them all the time.
Right now they are smooth balls and tubes. Rebuild every one of them as the owner's design sheets show.

Designs: `design_creatures.png` (crab_34/front/back, urchin_main/front/roll, bellcrab_34/front/hide, moth_34/front/back, boss_main/front/side/back; enlarge the single pictures in art/sprites/). Paintings: `night_one.jpg`, `boss_night.jpg`,
`defence_dusk.jpg`.

Read first: `scripts/units/puppet.gd` and `scripts/units/enemy.gd` (sizes come from G.SPRITE_H in scripts/g.gd: the game scales each model to that height, so keep the proportions of height to width near the old ones), and the
old creatures.py for part names and animations: keep crab "walk"/"idle", urchin "walk"/"idle"/"roll", bellcrab "walk"/"idle"/"hide", moth "fly"/"walk"/"idle", boss "walk"/"idle" and whatever else is there.

- crab (Driftwood Crab): low wide shell made of overlapping weathered planks and teal-painted scraps lashed on with rope, a splintered plank sticking up, a cluster of big barnacles on top, kelp hanging at the
  sides, one big glowing eye deep under the brow of the shell, thick curved orange-rust armoured legs in segments with pale sharp tips, stout front claws held low.
- urchin: round body of cracked rusty and teal plates with thick stepped horn spikes all round, one huge glassy glowing eye with armoured lids, a rope with a mooring ring, barnacles, weed.
- bellcrab: a great tilted ship's bell, green-teal and rust with a raised wave band, rivets, coral, barnacles, a broken chain on its ring and kelp; under its rim the brass clapper and a stout orange crab with two big claws and eyes on stalks.
  In "hide" the bell drops to the ground over it.
- moth (Lantern Moth): broad ragged sail-cloth wings on brass-jointed bone ribs with teal wave patterns and holes, small lanterns hanging from the wing tips, a glowing heart-shaped amber chest, silver mask
  face with two pale eyes, feathery antennae, long pale ghostly tail streamers. Seen from above in flight: the wings are what the player sees.
- boss (The One-Clawed Wreck): huge crab with layered teal and gold-edged plates like a wrecked hull on its back, broken mast and planks, rope, a red and white float, corals pink and orange, kelp, shells; ONE enormous armoured claw with
  a jagged pale inner edge, a small stump on the other side, one burning orange slit eye under a heavy brow, a mouth of plates, thick banded legs. It must look frightening and impressive at 45 pixels per metre.

Give them weight: legs that step in turn and reach the ground, bodies that rock, claws that open and shut a little, weed and chains that sway.
Eyes use kit materials whose names start with `eye` (the shader turns those violet at night to show corruption). Keep the light rule.
Budgets: crab 9,000 vertices (up to 40 at once), urchin 9,000, bellcrab 12,000, moth 9,000, boss 40,000.
Check on the look bench with `unit` by day and `corrupt;night` at ppm 140, 60 and 24, at yaw 0, 45, 90 and 180, at several moments of every animation, and once in the real game at night (`shoot.sh "night=9;wait=20;cam=...;snap=a"`).
Files you own: blender/creatures.py, models crab, urchin, bellcrab, moth, boss.
