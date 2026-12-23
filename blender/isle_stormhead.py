"""Stormhead: black rock and thin grass, and nothing growing where the lighthouse stood."""
import kit
X = None
# the same stone as everywhere, after forty-four winters with nobody to scrub it
kit.PAL.update({
	"flag":  ((0.430, 0.420, 0.415), 0.9, 0.0, None, 0, 0.30),
	"kerb":  ((0.480, 0.465, 0.450), 0.92, 0.0, None, 0, 0.45),
	"wall":  ((0.360, 0.350, 0.345), 0.94, 0.0, None, 0, 0.5),
	"stone_pale": ((0.560, 0.550, 0.530), 0.92, 0.0, None, 0, 0.35),
	"stone": ((0.400, 0.395, 0.395), 0.92, 0.0, None, 0, 0.45),
})
STYLE = dict(lush=0.55, turf=0.62, beach_turf=0.74, dry=0.35, vines=0.12, weed=1.6, big=1.12, skirt=1.3, flowers=("pl_flower_w",),
	stacks=((-28.6, 6.0, 2.0, 3.4), (-20.0, -15.6, 1.8, 4.2), (16.4, -19.6, 2.0, 4.6), (30.0, -4.0, 1.7, 2.6), (2.0, 20.6, 1.4, 1.2), (24.0, 19.6, 1.2, 1.0)))


def dress(isle):
	"""what is left of the yard round the tower, the kitchen garden path and the bell green: broken flags, more moss than stone"""
	import math
	import nature as N
	g, L = isle.rng, isle.land
	def court(cx, cz, rx, rz, low, bare=0.52):
		def inside(x, z):
			w = 0.5 * (N.n2(x, z, 0.5, 5.0) - 0.5)
			# half of it has gone back to grass
			return ((x - cx) / rx) ** 2 + ((z - cz) / rz) ** 2 < 1.0 + w and L.at(x, z) > low and N.n2(x, z, 0.55, 9.0) < bare + 0.24 * (1.0 - math.hypot((x - cx) / rx, (z - cz) / rz))
		N.crazy(kit, "paths", inside, (cx - rx * 1.2, cz - rz * 1.2, cx + rx * 1.2, cz + rz * 1.2), lambda x, z: L.at(x, z), g, cell=0.80, thick=0.12, lift=0.03)
	court(3.0, -9.6, 7.4, 5.4, 4.7)
	court(-6.4, 4.6, 5.2, 3.2, 2.0)
	court(19.4, 1.4, 4.2, 3.4, 2.8)
	isle.keep = isle.keep + [[3.0, -7.2, 2.6], [-6.4, 4.8, 2.4], [19.4, 1.8, 2.4]]
