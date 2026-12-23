"""The Salvage Yard: a paved yard between the two halves of two different ships."""
X = None
STYLE = dict(lush=1.05, turf=0.88, vines=0.35, coral=0.8, weed=1.1, big=1.05, flowers=("pl_flower_w", "pl_flower_w", "pl_flower_y"),
	stacks=((-28.0, 10.0, 1.8, 2.8), (28.0, 9.0, 1.9, 3.0), (13.0, 19.2, 1.3, 1.0), (-14.0, 19.0, 1.4, 1.2), (-28.4, -13.0, 2.0, 5.0), (28.4, -13.0, 2.0, 4.6)))


def dress(isle):
	import kit
	import nature as N
	g, L = isle.rng, isle.land
	def inside(x, z):
		return (x / 9.0) ** 2 + ((z - 0.6) / 6.2) ** 2 < 1.0 + 0.3 * (N.n2(x, z, 0.5, 5.0) - 0.5) and L.at(x, z) > 1.7
	N.crazy(kit, "paths", inside, (-10.0, -6.4, 10.0, 7.6), lambda x, z: L.at(x, z), g, cell=0.80, thick=0.12, lift=0.03)
	isle.keep = isle.keep + [[0.0, 0.6, 6.4], [-5.4, 0.6, 4.0], [5.4, 0.6, 4.0]]
