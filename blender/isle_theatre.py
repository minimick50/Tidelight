"""The Pearl Theatre: a green island with one very large shell on it, and seats for everybody."""
X = None
STYLE = dict(lush=1.15, turf=0.95, vines=0.35, coral=0.5, weed=0.9, big=1.0, flowers=("pl_flower_p", "pl_flower_w", "pl_flower_p"),
	stacks=((-28.0, 9.0, 1.8, 3.0), (28.0, 8.0, 1.9, 3.6), (-13.0, 19.0, 1.3, 1.0), (15.0, 18.6, 1.4, 1.3), (-27.0, -13.0, 2.0, 5.0), (27.4, -14.0, 2.0, 4.6)))


def dress(isle):
	"""the floor of the theatre, paved in curves round the stage"""
	import kit
	import nature as N
	g, L = isle.rng, isle.land
	N.rings(kit, "paths", 0.0, -5.0, 7.0, L.at(0.0, 3.0) + 0.03, g, r0=3.2, tile=0.74, thick=0.12)
	isle.keep = isle.keep + [[0.0, -5.0, 7.0]]
