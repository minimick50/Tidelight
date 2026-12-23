"""The Abbey of the Round Window: no roof, no doors, and a window with every pane still in it."""
X = None
STYLE = dict(lush=1.25, turf=0.95, vines=0.9, coral=0.4, weed=1.0, big=1.1, flowers=("pl_flower_p", "pl_flower_w", "pl_flower_w"),
	stacks=((-28.0, 10.0, 1.8, 2.8), (28.0, 9.0, 1.9, 3.0), (13.0, 19.2, 1.3, 1.0), (-14.0, 19.0, 1.4, 1.2), (-28.4, -13.0, 2.0, 5.4), (28.4, -13.0, 2.0, 5.0)))


def dress(isle):
	import kit
	import nature as N
	g, L = isle.rng, isle.land
	def inside(x, z):
		w = 0.5 * (N.n2(x, z, 0.4, 5.0) - 0.5)
		return abs(x) < 7.4 + w and -8.4 < z < 5.4 + w and L.at(x, z) > 2.1 and N.n2(x, z, 0.25, 9.0) < 0.72
	N.crazy(kit, "paths", inside, (-8.0, -8.6, 8.0, 6.0), lambda x, z: L.at(x, z), g, cell=0.86, thick=0.12, lift=0.03)
	isle.keep = isle.keep + [[-3.6, -2.0, 4.6], [3.6, -2.0, 4.6], [0.0, 3.0, 4.0], [0.0, -6.0, 3.6]]
