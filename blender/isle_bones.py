"""The Whale House: a hall of books on a green rock, and the ribs of something very large to walk in under."""
X = None
STYLE = dict(lush=1.2, turf=0.95, vines=0.45, coral=0.5, weed=1.0, big=1.1, flowers=("pl_flower_p", "pl_flower_w", "pl_flower_p"),
	stacks=((-28.0, 11.0, 1.8, 2.6), (28.6, 9.0, 1.9, 3.4), (12.0, 19.4, 1.3, 1.0), (-15.0, 19.0, 1.4, 1.2), (-28.0, -14.0, 2.0, 5.0), (28.4, -12.0, 2.0, 4.6)))


def dress(isle):
	"""flagstones in front of the house and down the length of the ribs"""
	import kit
	import nature as N
	g, L = isle.rng, isle.land
	def inside(x, z):
		w = 0.5 * (N.n2(x, z, 0.5, 5.0) - 0.5)
		a = (x - 5.0) ** 2 / 30.0 + (z - 0.6) ** 2 / 15.0 < 1.0 + w
		b = abs(x + 6.6) < 3.1 + w and -7.2 < z < 6.6
		c = -5.0 < x < 3.0 and -1.6 < z < 3.6
		return (a or b or c) and L.at(x, z) > 1.8
	N.crazy(kit, "paths", inside, (-10.4, -8.0, 11.4, 7.6), lambda x, z: L.at(x, z), g, cell=0.80, thick=0.12, lift=0.03)
	isle.keep = isle.keep + [[5.0, 0.6, 4.4], [-6.6, -4.4, 3.2], [-6.6, 0.0, 3.2], [-6.6, 4.4, 3.2], [-1.0, 1.0, 2.6]]
