"""The Drowned Town: a street and a square on the sea bed. No grass, no sky: coral on every sill, weed as tall as the houses."""
import math
import kit
import nature as N
X = None
kit.PAL.update({
	"flag":  ((0.430, 0.455, 0.430), 0.9, 0.0, None, 0, 0.35),
	"kerb":  ((0.520, 0.530, 0.480), 0.92, 0.0, None, 0, 0.45),
	"wall":  ((0.380, 0.400, 0.385), 0.94, 0.0, None, 0, 0.5),
})
STYLE = dict(lush=0.0, turf=0.0, beach_turf=9.0, vines=0.0, coral=0.0, weed=0.0, pools=0, big=1.1, skirt=0.6, stacks=((-26.0, 16.0, 1.8, 3.6), (26.6, 15.0, 1.7, 3.0), (-24.6, -12.6, 1.8, 5.2), (25.0, -13.6, 1.9, 5.6), (-9.0, 20.6, 1.4, 2.2), (11.0, 20.4, 1.3, 1.9)))


def dress(isle):
	"""the square is paved, in rings round the statue"""
	g = isle.rng
	N.rings(kit, "paths", 0.0, -2.6, 5.4, isle.land.at(3.0, -2.6) + 0.03, g, r0=1.9, tile=0.74, thick=0.12)
	isle.keep = isle.keep + [[0.0, -2.6, 5.2]]


def plant(isle, G):
	g, L = isle.rng, isle.land
	small = ("pl_coral_a", "pl_coral_b", "pl_coral_fan", "pl_coral_tube", "pl_coral_plate")
	x1, z1 = L.ox + (L.nx - 1) * L.st, L.oz + (L.nz - 1) * L.st
	area = (x1 - L.ox) * (z1 - L.oz)
	# gardens of coral in drifts, thickest at the feet of the rocks and the walls
	for _ in range(int(area * 0.20)):
		x, z = g.uniform(L.ox + 2, x1 - 2), g.uniform(L.oz + 3, z1 - 1)
		h = L.at(x, z)
		if h < -0.4 or L.slope_at(x, z) > 0.9:
			continue
		lo, hi = L.around(x, z, 2.2)
		if g.random() > (0.62 if hi - lo > 1.0 else 0.13 + 0.30 * N.sstep(0.5, 0.72, N.n2(x, z, 0.22, 31.0))):
			continue
		for k in range(g.randint(2, 5)):
			G.plant(small, x + g.gauss(0, 0.6), z + g.gauss(0, 0.6), (0.9, 2.1), room=0.30, level=0.35, lo=-0.6, hi=9.0, sink=0.05)
	# weed and kelp: short in the open, tall along the edges
	for _ in range(int(area * 0.55)):
		x, z = g.uniform(L.ox + 2, x1 - 2), g.uniform(L.oz + 2, z1 - 1)
		h = L.at(x, z)
		if h < -0.6:
			continue
		n = N.n2(x, z, 0.26, 7.0)
		if n < 0.44:
			continue
		edge = min(x - L.ox, x1 - x, z - L.oz) < 11.0
		G.plant(("pl_kelp_a", "pl_weed_a") if edge or n > 0.66 else ("pl_weed_a",), x, z, (1.1, 2.2) if edge else (0.7, 1.3), room=0.34, level=0.4, lo=-0.8, hi=9.0)
