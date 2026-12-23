"""The Mangrove Lookout: mud, water and boardwalks, trees on stilts, and a thatched hut in the middle of it."""
X = None
STYLE = dict(lush=1.25, turf=0.9, beach_turf=0.60, vines=0.6, coral=0.2, weed=1.6, big=0.95, skirt=0.5, paths="none", flowers=("pl_flower_p", "pl_flower_p", "pl_flower_w"),
	stacks=((-29.0, -4.0, 1.6, 1.6), (29.0, -5.0, 1.7, 2.0)))


def dress(isle):
	import pieces5
	for (p, w) in isle.paths:
		pieces5.boardwalk(isle, p, w)


def plant(isle, G):
	g, L = isle.rng, isle.land
	x1, z1 = L.ox + (L.nx - 1) * L.st, L.oz + (L.nz - 1) * L.st
	for _ in range(620):
		x, z = g.uniform(L.ox + 3, x1 - 3), g.uniform(L.oz + 3, z1 - 3)
		h = L.at(x, z)
		if -0.5 < h < 0.75:
			G.plant(("pl_reed_a", "pl_grass_b", "pl_weed_a") if h > 0.05 else ("pl_weed_a", "pl_kelp_a"), x, z, (0.8, 1.5), room=0.35, level=0.4, lo=-0.6, hi=0.9)
