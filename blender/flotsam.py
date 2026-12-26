"""What the tide brings to Lantern Rock in the night: small things lying on the shore, each worth a walk. Built to be seen from high up."""
from kit import *
import kit
from critter import V, slab, bez, barn, frond, weed
from towers import beam, star, around
from buildings import barrel_on, crate_on
from people import lantern_big
import explore as X
from critter import tilt
import trader as T


def wrack(p, r, n=7):
	"""the ring of weed and foam a thing lies in when the sea has let go of it"""
	olive = kit.PAL["kelp"][0]
	for k in range(n * 2):
		a, r0, L, way = k * math.pi / n + rnd(-0.25, 0.25), r * rnd(0.80, 1.05), rnd(0.75, 1.25), 1 if rnd(0, 1) < 0.7 else -1
		pts = [around(r0 + 0.24 * r * (j / 4) ** 2 * (1 if k % 3 else -0.4) + 0.03 * math.sin(j * 1.9 + k), a + way * L * j / 4, 0.022 + 0.030 * math.sin(math.pi * j / 4) * (k % 2) + 0.010 * (k % 4)) for j in range(5)]
		dark = rnd(0.55, 1.10)
		frond(p, pts, rnd(0.065, 0.120), (0, 0, 1), k * 1.7, tuple(x * dark for x in olive))
		if k % 3 == 0:
			for j in (1, 2):
				sphere(p, "kelp", rnd(0.014, 0.021), pts[j] + V(0.02, 0.02, 0.022), scale=(1.2, 1, 0.9), seg=8, rings=6, tint=1.7)
	for k in range(3):
		sphere(p, "stone_pale", rnd(0.03, 0.055), around(r * rnd(1.0, 1.3), rnd(0, 6.28), 0.02), scale=(1.2, 1, 0.6), seg=7, rings=5)


def flot_crate():
	reset(930); p = "f"; part(p)
	n0 = len(P(p).chunks)
	crate_on(p, V(0, 0, 0), 0.62, 0)
	beam(p, (-0.24, -0.33, 0.10), (0.24, -0.33, 0.54), 0.05, 0.08, "timber", up=(0, -1, 0))
	tilt(p, n0, (0, 0, -0.08), (9, -14, 24))
	n0 = len(P(p).chunks)
	slab(p, "wood", [(0, 0, 0), (0.6, 0.05, 0.02)], (0, 0, 1), 0.13, 0.035, 0.1)
	tilt(p, n0, (0.28, -0.52, 0.04), (0, -4, -18))
	for k in range(5):
		cyl(p, "brass", 0.055, 0.02, (0.42 + 0.08 * math.cos(k * 1.9), -0.22 - 0.11 * k * 0.6, 0.03 + 0.012 * (k % 2)), rot=(rnd(-14, 14), rnd(-14, 14), 0), n=14)
	wrack(p, 0.62)
	build_objects(); export("flot_crate", ao_dist=0.25)


def flot_barrel():
	reset(931); p = "f"; part(p)
	n0 = len(P(p).chunks)
	barrel_on(p, (0, 0, -0.36), 1.0)
	tilt(p, n0, (0, 0, 0.21), (0, 84, 28))
	for k in range(7):
		barn(p, V(0.10 * math.cos(k * 2.3) - 0.05, -0.02 * k, 0.47 - 0.01 * k), (0, -0.2, 1), rnd(0.04, 0.07), n=6)
	weed(p, (0.12, 0.05, 0.46), 0.5, 4, (0.05, -0.25, 0), 0.12)
	wrack(p, 0.55)
	build_objects(); export("flot_barrel", ao_dist=0.25)


def flot_net():
	"""a scrap of net with sea-glass floats caught in it"""
	reset(932); p = "f"; part(p)
	def S_(u, v):
		return V((u - 0.5) * 1.5 + 0.10 * math.sin(v * 5), (v - 0.5) * 1.1 + 0.08 * math.sin(u * 6), 0.05 + 0.10 * abs(math.sin(u * 4 + v * 3)))
	for k in range(8):
		tube(p, "rope", [S_(k / 7, j / 8) for j in range(9)], 0.013, n=4)
		tube(p, "rope", [S_(j / 8, k / 7) for j in range(9)], 0.013, n=4)
	for x, y, r, m in ((-0.30, 0.10, 0.20, "glass_green"), (0.20, 0.16, 0.16, "glass_blue"), (0.05, -0.24, 0.13, "glass_rose")):
		c = V(x, y, r * 0.9)
		sphere(p, m, r, c, seg=16, rings=11)
		for k in range(3):
			tube(p, "rope", [c + around((r + 0.008) * math.cos(q), k * math.pi / 3, (r + 0.008) * math.sin(q)) for q in [i / 12 * 2 * math.pi for i in range(13)]], 0.010, n=4)
	for k in range(4):
		sphere(p, "float_red" if "float_red" in kit.PAL else "flare_red", 0.06, S_(0.1 + 0.27 * k, 0.03) + V(0, -0.02, 0.03), scale=(1.3, 1, 1), seg=8, rings=6)
	wrack(p, 0.78, 5)
	build_objects(); export("flot_net", ao_dist=0.2)


def flot_bottle():
	reset(933); p = "f"; part(p)
	n0 = len(P(p).chunks)
	lathe(p, "glass_green", [(0.0, 0.0), (0.12, 0.0), (0.145, 0.04), (0.145, 0.34), (0.06, 0.46), (0.050, 0.58), (0.062, 0.60), (0.0, 0.60)], n=18)
	cyl(p, "wood", 0.045, 0.10, (0, 0, 0.58), n=10)
	lathe(p, "paper", [(0.0, 0.05), (0.095, 0.05), (0.095, 0.37), (0.0, 0.37)], n=12)
	torus(p, "flare_red", 0.150, 0.020, (0, 0, 0.21), seg=18, segr=5)
	tilt(p, n0, (-0.24, 0.08, 0.13), (0, 72, -20))
	wrack(p, 0.42, 8)
	star(p, V(0.36, -0.30, 0.05), (0, 0, 1), 0.10, 0.3)
	build_objects(); export("flot_bottle", ao_dist=0.2)


def flot_lantern():
	reset(934); p = "f"; part(p)
	n0 = len(P(p).chunks)
	lantern_big(p, (0, 0, 0.36 * 1.9), 1.9)
	tilt(p, n0, (-0.10, 0, 0.16), (0, 62, 32))
	tube(p, "rope", bez(V(0.35, 0.30, 0.12), V(0.62, 0.10, 0.10), V(0.40, -0.36, 0.03), 7), 0.016, n=5)
	wrack(p, 0.50)
	build_objects(); export("flot_lantern", ao_dist=0.2)


def flot_tin():
	"""a brass map tin with a chart rolled up in it"""
	reset(935); p = "f"; part(p)
	n0 = len(P(p).chunks)
	lathe(p, "brass", [(0.0, 0.0), (0.12, 0.0), (0.13, 0.02), (0.13, 0.50), (0.115, 0.52), (0.0, 0.50)], n=18)
	for z in (0.05, 0.26, 0.47):
		torus(p, "brass_old", 0.133, 0.014, (0, 0, z), seg=20, segr=5)
	lathe(p, "paper", [(0.0, 0.40), (0.085, 0.40), (0.085, 0.72), (0.070, 0.72), (0.0, 0.70)], n=14)
	tilt(p, n0, (-0.26, 0.05, 0.14), (0, 78, -24))
	n0 = len(P(p).chunks)
	lathe(p, "brass", [(0.0, 0.09), (0.12, 0.09), (0.14, 0.07), (0.14, 0.0), (0.13, 0.0)], n=18)
	tilt(p, n0, (0.42, -0.30, 0.02), (14, 8, 0))
	wrack(p, 0.55, 6)
	build_objects(); export("flot_tin", ao_dist=0.2)


ALL = {f.__name__: f for f in (flot_crate, flot_barrel, flot_net, flot_bottle, flot_lantern, flot_tin)}
if __name__ == "__main__":
	which = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["all"]
	for k, fn in ALL.items():
		if "all" in which or k in which:
			fn()
