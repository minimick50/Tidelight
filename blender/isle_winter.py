"""The Winter Station: rock and snow, a red cabin, and ice where the sea has thrown itself at the shore."""
X = None
STYLE = dict(lush=0.16, turf=0.30, beach_turf=9.0, vines=0.0, coral=0.0, weed=0.5, big=1.15, skirt=1.2, flowers=("pl_flower_w",), paths="flag",
	stacks=((-26.0, 9.0, 2.0, 4.2), (27.0, 6.0, 1.9, 3.0), (-21.0, 17.0, 1.4, 1.2), (24.0, -15.0, 2.2, 5.6), (-28.0, -9.0, 1.9, 5.0), (13.4, 19.4, 1.3, 1.0)))


def dress(isle):
	"""a swept yard in front of the cabin, and a pond with ice on it"""
	import math, kit
	import nature as N
	from skin import icicle
	from critter import V
	g, L = isle.rng, isle.land
	def inside(x, z):
		a, b = (x - 2.2) / 7.4, (z - 4.2) / 4.4
		return a * a + b * b < 1.0 + 0.22 * (N.n2(x, z, 0.5, 5.0) - 0.5) and L.at(x, z) > 2.0
	N.crazy(kit, "paths", inside, (-6.0, -1.0, 10.6, 9.6), lambda x, z: L.at(x, z), g, cell=0.80, thick=0.12, lift=0.035)
	isle.keep = isle.keep + [[2.2, 4.2, 5.4]]
	cx, cz, y = 20.6, 6.0, 1.34
	pts = [(cx + math.cos(k * math.tau / 26) * 2.05, cz + math.sin(k * math.tau / 26) * 1.5) for k in range(26)]
	N.still_water("still_pond", pts, y)
	kit.part("floes")
	kit.R.seed(12)
	for k in range(15):
		a = k * math.tau / 15
		r = kit.rnd(0.98, 1.12)
		q = V(cx + math.cos(a) * 1.95 * r, -(cz + math.sin(a) * 1.42 * r), y - 0.10)
		icicle("floes", q, V(math.cos(a) * 0.35, -math.sin(a) * 0.35, 1), kit.rnd(0.30, 0.75), kit.rnd(0.18, 0.32), 5)
	for k in range(5):
		a, r = kit.rnd(0, 6.28), kit.rnd(0.3, 0.8)
		s_ = kit.rnd(0.22, 0.42)
		kit.poly_prism("floes", "snow_pack", [(math.cos(i * 1.05) * s_ * kit.rnd(0.8, 1.15), math.sin(i * 1.05) * s_ * 0.8) for i in range(6)], 0.09, (cx + math.cos(a) * r * 1.5, -(cz + math.sin(a) * r), y - 0.02))
