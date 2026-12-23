"""The Moon Well: purple flowers, marble, and brass. The library under it stands off to the east, where nobody can see it from outside."""
import math
X = None
STYLE = dict(lush=1.3, turf=0.98, vines=0.5, wisteria=0.55, coral=0.5, weed=1.0, big=1.05, flowers=("pl_flower_w", "pl_flower_b", "pl_flower_w"),
	stacks=((-29.0, 9.0, 1.8, 2.6), (29.0, 8.0, 1.9, 3.4), (12.0, 19.4, 1.3, 1.0), (-13.0, 19.2, 1.4, 1.2), (-28.6, -13.0, 2.0, 5.0), (28.0, -13.0, 2.0, 4.6)))


def bare(isle, x, z):
	"""no rocks round the room under the ground"""
	return x < 46.0


def dress(isle):
	"""rings of flagstones round the well, and a paved floor for the room"""
	import kit
	import nature as N
	g, L = isle.rng, isle.land
	N.rings(kit, "paths", 0.0, -8.6, 5.7, 4.25, g, r0=2.45, tile=0.78, thick=0.12)
	def inside(x, z):
		return (x / 6.0) ** 2 + ((z - 6.8) / 3.0) ** 2 < 1.0 + 0.3 * (N.n2(x, z, 0.5, 5.0) - 0.5)
	N.crazy(kit, "paths", inside, (-6.6, 3.4, 6.6, 10.2), lambda x, z: L.at(x, z), g, cell=0.80, thick=0.12, lift=0.03)
	isle.keep = isle.keep + [[0.0, -8.6, 5.8], [0.0, 6.8, 4.6], [62.0, -1.0, 9.8]]


def plant(isle, G):
	"""wisteria over the arches"""
	g = isle.rng
	for sx in (-1, 1):
		for y in (-1.55, 1.90):
			for k in range(7):
				t = k / 6
				x = sx * (3.0 + 1.75 * t)
				z = -8.6 - (y - 0.35 + 0.70 * t)
				G.add("pl_wisteria_a" if k % 2 else "pl_wisteria_b", x + g.uniform(-0.1, 0.1), 4.2 + 3.35 + 0.70 * math.sin(math.pi * t), z + g.choice((-0.32, 0.32)), None, g.uniform(0.85, 1.25))
