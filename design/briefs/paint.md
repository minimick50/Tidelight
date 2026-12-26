# Task: painted surface textures (your copy: work/paint)

Paint the seamless textures that give every surface its small detail. They are made by code (numpy, scipy, Pillow) in `blender/paint_tex.py`
and written to `art/tex/`. Everything is generated from scratch: no pixels from the paintings.

Measured against the paintings the game has less than half their fine detail, so this is what closes the gap. They must look HAND PAINTED:
built from many layered brush strokes, leaf dabs, chips and scratches with clear light and dark, not like computer noise, clouds or marble.
Work like a painter: a dark under-layer first, then hundreds to thousands of shaped strokes in several passes from dark to light, each with its
own small colour change, light coming from the top left, then a few bright accents. Draw at double size and scale down. Wrap everything around
the edges so the tile repeats with no seam (check by tiling 3 x 3). Keep the average brightness even across the tile so no pattern shows when
it repeats 10 times. A texture tile covers 4 metres and the game shows about 45 pixels per metre, so the player sees each tile at roughly
180 pixels across: judge every texture tiled 6 x 6 at 180 pixels per tile next to the painting crops. Shapes need to be chunky enough
to read at that size, with finer strokes for close views on top.

Files (1024 x 1024 PNG unless noted, sRGB):
- l_rock.png: dark slate for tall broken columns (cliff_day_a/b/c, cliff_night_a). Broad planes of slightly different tone, chipped pale edges,
  thin dark cracks that mostly run steeply up and down with a lean, scratches, tiny pale specks, a little ochre lichen. The columns are
  real geometry, so this is only the surface of a face: no big blocks or joints. Alpha = height (0 in cracks, 1 on raised chips).
- l_rock_n.png: normal map made from that height (OpenGL style, green up), strong enough to catch the light.
- l_moss.png: golden-olive moss as on the rock tops (rim_plants_a/b, cliff_day_b): soft clumps 10 to 25 cm across made of small leaf dabs,
  dark olive gaps, sunny yellow-gold tips. Alpha = height (gaps 0, tips 1).
- l_moss_n.png: its normal map.
- l_grass.png: short island turf in tufts, mid olive green with golden tips, some clover and tiny dry stems. Alpha = height.
- l_sand.png: warm pale sand with soft wind ripples, shell bits, small pebbles. Alpha = height.
- l_earth.png: trodden warm-brown path earth with small stones pressed in. Alpha = height.
- l_mud.png: tidal mud, brown-grey, ripples, worm casts, little hollows where water stays. Alpha = height (hollows 0).
- l_bed.png: the sea floor seen through clear water: sand, stones and patches of dark weed. Alpha = height.
- l_stone.png (512, 2 m): dressed masonry surface as a MULTIPLIER over a base colour: 0.5 grey means no change; tool marks, pits, chipped pale
  corners, stains, a touch of warm and cool variation. Average exactly 0.5.
- l_wood.png (512, 2 m): wood grain multiplier, grain running along U, knots and splits. Average 0.5.
- l_metal.png (512, 2 m): old brass multiplier: hammered dents, scratches, darker tarnish. Average 0.5.
- l_cloth.png (512, 2 m): canvas multiplier: weave, soft folds, wear. Average 0.5.
- l_water.png: four pictures in one, for a painted sea (water_shallow, water_open). R = small painted wavelets: short crescent brush strokes, mostly
  lying left to right, light on dark, 0.5 = calm. G = lacy foam: a net of thin broken white threads with round holes, as at the foot of the
  rocks. B = caustics: the bright web of light on the floor of clear water. A = fine ripple height. All four seamless.
- l_fleck.png (512): soft irregular paint dabs in four different sizes in R, G, B, A, as masks for breaking up edges (each evenly spread 0..1).

Import: the project's default import settings are right for these (lossless, mipmaps). Normal maps and mask textures (l_rock_n, l_moss_n, l_stone,
l_wood, l_metal, l_cloth, l_water, l_fleck) are read as plain numbers, not as colour, so note in your report how they should be sampled.
Make one overview picture `preview/textures.png` that shows each tiled at the size the game shows it, and one of a simple test scene in Godot:
write `scripts/test/texbench.tscn` + `.gd` with a few big angular slate columns, a mossy top, a patch of sand, turf, earth and mud with a simple
triplanar shader of your own (`shaders/texbench.gdshader`), lit by the game's sky (see scripts/test/look.gd for how), at 45 and 80 pixels
per metre. Compare that picture with cliff_day_b.png and go round again until the rock and moss truly look like the painting's.
Files you own: blender/paint_tex.py, art/tex/l_*, preview/textures.png, scripts/test/texbench.*, shaders/texbench.gdshader.
