"""The Pear Tree: one enormous old tree on a round hill, poppies, and a cave underneath."""
X = None
STYLE = dict(lush=1.3, turf=1.0, vines=0.5, coral=0.4, weed=1.0, big=1.0, flowers=("pl_flower_w", "pl_flower_w", "pl_flower_y"),
	stacks=((-28.0, 10.0, 1.8, 2.8), (28.0, 9.0, 1.9, 3.0), (13.0, 19.2, 1.3, 1.0), (-14.0, 19.0, 1.4, 1.2), (-28.0, -12.0, 2.0, 4.6), (28.4, -11.0, 2.0, 4.2)))


def dress(isle):
	import kit
	import nature as N
	g, L = isle.rng, isle.land
	def inside(x, z):
		w = 0.4 * (N.n2(x, z, 0.5, 5.0) - 0.5)
		return ((x - 2.4) / 4.6) ** 2 + ((z + 1.2) / 2.5) ** 2 < 1.0 + w and L.at(x, z) > 3.3
	N.crazy(kit, "paths", inside, (-3.0, -4.2, 7.6, 2.0), lambda x, z: L.at(x, z), g, cell=0.78, thick=0.12, lift=0.03)
	isle.keep = isle.keep + [[2.4, -1.2, 3.4], [0.0, -4.0, 2.4]]
