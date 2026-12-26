# Task: the plant kit (your copy: work/plants)

Build every plant the islands need as small, lush, painterly models, in `blender/plants.py`, exported to `models/pl_*.glb`, and finish
`shaders/plant3d.gdshader` (a working first version is there). I will scatter thousands of them over the islands with MultiMesh, so each
plant is ONE mesh with as few materials as possible (one or two), origin at its root, and a sensible triangle count.

Look very closely at the crops rim_plants_a, rim_plants_b, plants_front, plants_right, shrubs_left, cliff_day_b, coral_day, garden_isle,
vines_wisteria, gold_tree. What makes them read: chunky leaves (8 to 16 cm long), strong light-to-dark painted colour inside each clump
(near-black green at the root, golden tips catching the sun), clear silhouettes, clusters of different sizes.

Names, sizes (height x width in metres) and rough triangle limits:
- pl_grass_a, pl_grass_b, pl_grass_c: tufts of curved, tapering blades (blades 3 to 5 cm wide at the root). a short and thick 0.28x0.5,
  b tall and arching 0.6x0.7, c dry golden 0.4x0.5. up to 160 triangles each
- pl_fern_a, pl_fern_b: arching fronds, 0.45x0.9 and 0.3x0.6. up to 420
- pl_bush_a (golden olive), pl_bush_b (fresh mid green), pl_bush_c (dark green): leafy rounded clumps 0.5 to 0.7 high, 0.8 to 1.0 wide,
  real overlapping leaves with gaps that show the dark inside, never a smooth ball. up to 700
- pl_broad_a, pl_broad_b: broad-leaf rosettes like the ones beside the road in plants_front and plants_right. 0.35x0.7. up to 300
- pl_flower_w (white daisies with yellow middles in a leafy clump: the flower the paintings use everywhere), pl_flower_y (yellow),
  pl_flower_b (pale blue and white), pl_flower_p (pink). 0.3x0.5, flower heads 9 to 13 cm across so they read from far away. up to 450
- pl_moss_a, pl_moss_b, pl_moss_c: low golden-olive moss cushions made of many small tufts, 0.12x0.7, 0.16x1.1, 0.1x0.45. up to 420
- pl_drape_a, pl_drape_b, pl_drape_c: moss and leaves spilling over a rim. The root is at the rim (y = 0), a little cushion sits on top behind
  it (+Y in Blender, up to 0.35 m back) and tongues of moss hang down the FRONT (-Y in Blender) at different lengths, 0.7 to 1.5 m down,
  1.0 to 1.5 m wide, lying close to a face that slopes 10 degrees outwards at the bottom. This is the signature of the paintings. up to 650
- pl_vine_a, pl_vine_b: one to three hanging strands with leaf pairs, 1.4 m and 2.4 m long. up to 350
- pl_wisteria_a, pl_wisteria_b: hanging violet and lilac flower clusters with some leaves, 1.0 to 1.5 m. up to 700
- pl_reed_a: rushes for the water's edge, 0.9x0.5. up to 160
- pl_shrub_a, pl_shrub_b: the little umbrella shrubs in shrubs_left: bent woody stems with flat layered clumps of leaves on top, 1.1 and 1.7 m. up to 1300
- pl_tree_a: a windswept coast tree about 3.6 m tall, layered clumps of leaves, twisted trunk. up to 4500
- pl_tree_gold: the great golden tree of gold_tree.png, 6.5 m tall, 8 m wide, gnarled trunk with roots, layered golden crowns. up to 9000
- pl_coral_a, pl_coral_b (pink-red branching coral as in coral_day, 0.7x0.9 and 0.45x0.6), pl_coral_fan (purple-pink fan 0.6x0.7),
  pl_coral_tube (yellow tube sponges 0.5x0.5), pl_coral_plate (stacked teal and cream plates 0.4x0.9). up to 700
- pl_kelp_a (tall brown-gold ribbons 1.6 m), pl_weed_a (low dark green sea weed 0.35x0.7). up to 250

Rules
- Leaves are real geometry: folded or curved leaf shapes (a leaf of 2 to 6 triangles), not flat squares and not textures.
- Leaf normals: set custom normals that point outwards from the middle of the clump and a little up, so a clump shades softly as one
  body instead of flickering. Check that the glb keeps them.
- Colour each leaf by where it sits: dark and cool inside and below, warm and bright outside and on top, tips lightest; vary leaf to leaf.
  Leaf material names start with `leaf` or `petal`; trunks and corals use ordinary names.
- plant3d.gdshader: gentle wind that grows with distance from the root (it works for hanging plants too), soft light through leaves, no
  sparkle, no pitch-black undersides, and readable at night (g_night) as deep blue-green rather than black. It must work with
  MultiMesh (per-instance transform and per-instance colour, which multiplies COLOR). Add `instance uniform` only if MultiMesh still works.
  Things under water (kelp, weed, corals that are soft) may use it as well.
- Write `blender/plants.json`: for every plant {"h": height, "r": radius on the ground, "tris": n, "hang": true/false}.
- Add a small scene `scripts/test/plantbed.tscn` + `.gd` that plants a few hundred of them with MultiMesh on a mossy mound next to simple
  dark rock blocks with drapes over their edges, under the game's sky, so you can judge them together at 45 and 80 pixels per metre, by day,
  dusk and night, next to the crops. That picture is the real test: it must look like the top of the rock in cliff_day_b.png.
Files you own: blender/plants.py, blender/plants.json, models/pl_*, shaders/plant3d.gdshader, scripts/test/plantbed.*.
