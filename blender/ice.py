"""The Ice: the chained whale, the tusked seal serpent and the fish with knitted fins. Front = -Y, feet or keel on the ground."""
from kit import *
import kit
import critter
from critter import *
from skin import *
from deep import dead_lantern
from storm import membrane, band
import storm


def rusty(p, top, s=1.0):
	"""a lantern that has been at the bottom for years: rusted through, its glass broken"""
	n0 = len(P(p).chunks)
	dead_lantern(p, top, s, "glass_dead")
	for i in range(n0, len(P(p).chunks)):
		bm, m, t = P(p).chunks[i]
		if m in ("brass", "brass_old", "brass_dull"):
			P(p).chunks[i] = (bm, "rust", t * 1.15)


# ------------------------------------------------------------------ the chained whale
WHALE = [(0, -4.10, 1.46, 0.16, 0.09, 0.10), (0, -3.92, 1.47, 0.52, 0.20, 0.13), (0, -3.45, 1.46, 0.84, 0.34, 0.16), (0, -2.80, 1.42, 1.02, 0.54, 0.22), (0, -2.05, 1.34, 1.15, 0.76, 0.60),
	(0, -1.20, 1.24, 1.26, 0.90, 0.98), (0, -0.20, 1.20, 1.30, 0.96, 1.05), (0, 0.90, 1.20, 1.18, 0.90, 0.95), (0, 1.90, 1.24, 0.96, 0.76, 0.76), (0, 2.75, 1.32, 0.68, 0.58, 0.56), (0, 3.45, 1.44, 0.44, 0.41, 0.40), (0, 4.15, 1.62, 0.26, 0.27, 0.27)]


def whale_paint(q, u, a, n):
	top = math.sin(a)
	base = mix((0.150, 0.195, 0.300), (0.210, 0.275, 0.400), 0.5 + fbm(q, 1.1) * 1.3)
	base = mix(base, (0.255, 0.225, 0.345), step(0.25, 0.65, fbm(q, 0.8, 7.0) + 0.35) * 0.45)
	base = mix(base, (0.30, 0.31, 0.38), step(-0.35, -0.9, top) * 0.7)
	st = fbm(V(q.x * 3.2, q.y * 0.55, q.z * 3.2), 1.7, 3.0)
	base = mix(base, (0.105, 0.135, 0.215), step(0.10, 0.34, st) * 0.6)
	# darkness round the eye and in the creases behind it
	e = math.sqrt(((q.y + 2.02) / 0.34) ** 2 + ((q.z - 1.40) / 0.17) ** 2)
	base = mix(base, (0.085, 0.085, 0.150), step(1.2, 0.3, e) * (1 if abs(q.x) > 0.7 else 0))
	return base


def fin_paint(q, u, v, side):
	b = mix((0.150, 0.190, 0.300), (0.215, 0.265, 0.390), 0.5 + fbm(q, 1.4) * 1.2)
	b = mix(b, (0.64, 0.61, 0.60), step(0.78, 0.97, v + 0.22 * noise.noise(q * 3)) * 0.85)
	b = mix(b, (0.62, 0.60, 0.58), step(0.80, 1.0, u + 0.1 * noise.noise(q * 4)) * 0.7)
	return b if side > 0 else mix(b, (0.55, 0.55, 0.60), 0.45)


def whale():
	reset(810)
	part("root")
	part("body", "root", (0, 0.0, 1.2))
	part("jaw", "body", (0, -1.75, 1.05))
	part("tail1", "body", (0, 1.55, 1.24))
	part("tail2", "tail1", (0, 2.95, 1.36))
	part("ice1", "body", (0, -1.0, 2.1))
	part("ice2", "body", (0, 0.5, 2.1))
	part("ice3", "tail1", (0, 2.1, 1.95))
	part("chains", "body", (0, -0.4, 1.0))
	def folds(u, a, q):
		# creases where the head meets the body, and pleats under the throat
		k = step(-2.7, -2.1, q.y) * step(-0.2, -1.0, q.y) * step(0.75, 0.2, math.sin(a))
		d = 0.030 * k * math.sin(q.y * 17 + 2.4 * math.sin(a * 2.0) + 2 * noise.noise(q * 1.3))
		if math.sin(a) < -0.30:
			d += 0.022 * math.sin(a * 26) * step(1.4, 0.2, q.y)
		# a heavy lid over the eye and a hollow under it, with folds round them
		if abs(q.x) > 0.75:
			y_, z_ = (q.y + 2.02) / 0.42, (q.z - 1.40 - 0.10 * (q.y + 2.02)) / 0.12
			r_ = math.sqrt(y_ * y_ + z_ * z_)
			d += 0.085 * math.exp(-((z_ - 0.95) / 0.55) ** 2 - y_ * y_ * 0.9) - 0.055 * math.exp(-(r_ / 0.45) ** 2) + 0.018 * math.sin(r_ * 6.5) * math.exp(-((r_ - 1.7) / 0.8) ** 2)
		return d + 0.016 * noise.noise(q * 2.6)
	sk = Skin(WHALE, bump=folds)
	U = lambda y: next(i / 160 for i in range(161) if sk.r[i][1] >= y)
	sk.lay("body", "shell_whale", whale_paint, 128, 64, 0.0, U(1.75))
	sk.lay("tail1", "shell_whale", whale_paint, 30, 40, U(1.45), U(3.12))
	sk.lay("tail2", "shell_whale", whale_paint, 22, 30, U(2.86), 1.0, caps=True)
	for sx in (-1, 1):
		s_ = 1 if sx < 0 else -1
		A = (lambda d: math.radians(d)) if sx < 0 else (lambda d: math.radians(180 - d))
		gash("body", sk.at, [(U(-3.0), A(40)), (U(-2.5), A(56)), (U(-1.85), A(62)), (U(-1.4), A(50))], 0.24, forks=2, lip=(0.46, 0.43, 0.50), seed=20 + s_)
		gash("body", sk.at, [(U(-1.55), A(2)), (U(-1.2), A(-14)), (U(-0.95), A(-18))], 0.16, forks=1, lip=(0.42, 0.38, 0.47), seed=24)
		gash("body", sk.at, [(U(0.45), A(34)), (U(0.95), A(26)), (U(1.5), A(10))], 0.21, forks=2, lip=(0.46, 0.43, 0.50), seed=27 + s_)
		gash("tail1", sk.at, [(U(2.1), A(28)), (U(2.5), A(18)), (U(2.8), A(4))], 0.15, forks=1, lip=(0.44, 0.41, 0.48), seed=30)
		# the eye, small and tired
		e, n = sk.at(U(-2.02), A(4), 0.0)
		sphere("body", "eye_dark", 1.0, e, scale=(0.05, 0.095, 0.062), seg=12, rings=8)
		sphere("body", "eye", 0.026, e + V(sx * 0.045, -0.025, 0.008), seg=8, rings=6)
		# the big flippers, with chain round them
		root = V(sx * 1.02, -0.75, 0.80)
		nm = "fin_L" if sx < 0 else "fin_R"
		part(nm, "body", root)
		f = Fin([root + V(-sx * 0.2, -0.36, 0.0), root + V(sx * 0.75, -0.46, -0.02), root + V(sx * 1.65, -0.10, -0.16), root + V(sx * 2.60, 0.95, -0.42)],
			[root + V(-sx * 0.2, 0.42, 0.0), root + V(sx * 0.62, 0.55, -0.04), root + V(sx * 1.45, 0.95, -0.18), root + V(sx * 2.55, 1.10, -0.44)], 0.36, ragged=0.12, seed=sx * 3.0)
		f.lay(nm, "shell_whale", fin_paint, 40, 14)
		gash(nm, lambda u, v, l=0.0: f.at(u, v, l), [(0.34, 0.34), (0.46, 0.40), (0.60, 0.42), (0.70, 0.52)], 0.15, forks=1, lip=(0.44, 0.40, 0.48), seed=40)
		kit.R.seed(44)
		dapple(nm, "shell_skin", lambda u, v, l=0.0: f.at(u, min(0.98, max(0.02, v)), l), [(rnd(0.15, 0.95), rnd(0.12, 0.88), rnd(0.03, 0.11)) for _ in range(26)], (0.62, 0.59, 0.58), 0.005, 9, 0.3, 2.2)
		for u in (0.42, 0.55, 0.66, 0.78, 0.90):
			q, n = f.at(u, 0.03, 0.0)
			for k in range(3):
				barn(nm, q + V(rnd(-0.06, 0.06), rnd(-0.03, 0.10), 0.02), n + V(rnd(-0.3, 0.3), rnd(-0.5, 0.1), 0), rnd(0.055, 0.085))
		ring = []
		for k in range(13):
			a = k / 12 * math.tau
			ring.append(root + V(sx * (0.42 + 0.10 * math.sin(a)), 0.05 + 0.60 * math.cos(a), 0.02 + 0.30 * math.sin(a)))
		chain(nm, ring, 0.105, 0.034, "rust")
		ring = [root + V(sx * (0.92 + 0.14 * math.sin(k / 12 * math.tau)), 0.12 + 0.62 * math.cos(k / 12 * math.tau), -0.04 + 0.25 * math.sin(k / 12 * math.tau)) for k in range(13)]
		chain(nm, ring, 0.095, 0.031, "rust")
		# and along its side to the jaw and back to the tail
		C = lambda y, d, l=0.05: sk.at(U(y), A(d), l)[0]
		chain("chains", [C(-1.75, -26), C(-1.45, -16), C(-1.15, 2), C(-0.80, 18), C(-0.35, 30), C(0.10, 28), C(0.45, 14), C(0.85, -4), C(1.25, -20), C(1.60, -28)], 0.105, 0.034, "rust")
		for y, d, s2 in ((-1.42, -18, 1.5), (0.55, 8, 1.25)):
			q = C(y, d, 0.16)
			nl = "lamp%d_%s" % (0 if y < 0 else 1, nm[-1])
			part(nl, "chains", q)
			rusty(nl, q - V(0, 0, 0.08), s2)
	barn_patch("body", Dome((0, -3.5, 1.5), (0.80, 0.55, 0.36)), (-0.55, -0.45, 0.75), 6, 0.085, 0.16)
	barn_patch("body", Dome((0, -3.1, 1.45), (0.98, 0.8, 0.48)), (0.80, -0.1, 0.62), 6, 0.085, 0.14)
	# old scars, star-shaped, thick on the snout and thin towards the tail
	kit.R.seed(17)
	pale = lambda q: mix((0.52, 0.49, 0.50), (0.76, 0.72, 0.68), rnd(0, 1))
	up = lambda q, u, a: math.sin(a) > -0.35 and (q.y < -1.9 or abs(math.sin(a)) < 0.55)
	dapple("body", "shell_skin", sk.at, scatter(sk.at, 30, 0.030, 0.105, 0.03, U(-1.2), keep=up), pale, 0.006, 11, 0.30, 2.2)
	dapple("body", "shell_skin", sk.at, scatter(sk.at, 26, 0.025, 0.080, U(-1.2), U(1.4), keep=up), pale, 0.006, 11, 0.30, 2.4)
	dapple("body", "shell_skin", sk.at, scatter(sk.at, 34, 0.020, 0.050, 0.05, U(1.4), keep=up), (0.42, 0.30, 0.22), 0.006, 7, 0.4, 1.8)
	dapple("tail1", "shell_skin", sk.at, scatter(sk.at, 18, 0.025, 0.080, U(1.7), U(2.8), keep=lambda q, u, a: abs(math.sin(a)) < 0.6), pale, 0.006, 9, 0.3, 2.4)
	# the baleen
	for sx in (-1, 1):
		pts = curve([(sx * 0.02, -3.98), (sx * 0.42, -3.84), (sx * 0.76, -3.45), (sx * 0.95, -2.85), (sx * 1.04, -2.15)], 66)
		grid, col = [], []
		for i, (x, y) in enumerate(pts):
			w = 1.0 - 0.035 * (i % 2)
			c = mix((0.54, 0.47, 0.36), (0.76, 0.69, 0.55), noise.noise(V(i * 0.9, 3, 1)) * 0.6 + 0.5)
			if i % 7 == 0:
				c = (0.26, 0.21, 0.17)
			grid.append([V(x * w, y * (0.985 if i % 2 else 1), 1.42), V(x * w * 1.00, y, 1.18), V(x * w * 0.94, y * 0.99, 0.92)])
			col.append([mix(c, (0.2, 0.16, 0.14), 0.45), c, mix(c, (0.2, 0.17, 0.14), 0.3)])
		lay("body", "flesh_skin", grid, col, smooth=False, out=lambda c: V(c.x, c.y + 2.2, 0))
	# the jaw somebody has bolted onto it: a ship's bow in iron
	jw = Skin([(0, -4.20, 0.90, 0.05, 0.12, 0.76), (0, -4.06, 0.90, 0.40, 0.11, 0.80), (0, -3.62, 0.90, 0.76, 0.10, 0.82), (0, -3.00, 0.88, 0.97, 0.12, 0.86), (0, -2.35, 0.86, 1.10, 0.26, 0.92), (0, -1.70, 0.86, 1.18, 0.42, 0.90), (0, -1.30, 0.88, 1.12, 0.40, 0.82)], boxy=0.62, boxy_low=1.25)
	def iron(q, u, a, n):
		b = mix((0.150, 0.230, 0.245), (0.300, 0.320, 0.330), 0.5 + fbm(q, 1.6) * 1.4)
		r_ = fbm(V(q.x * 1.6, q.y * 1.6, q.z * 0.7), 1.9, 9.0)
		b = mix(b, (0.50, 0.215, 0.075), step(0.06, 0.20, r_) * 0.9)
		b = mix(b, (0.26, 0.115, 0.055), step(0.28, 0.36, r_) * 0.8)
		return mix(b, (0.20, 0.23, 0.30), step(-2.1, -1.5, q.y) * 0.75)
	jw.lay("jaw", "hull_skin", iron, 60, 40, caps=True)
	JU = lambda y: next(i / 160 for i in range(161) if jw.r[i][1] >= y)
	for sx in (-1, 1):
		A = (lambda d: math.radians(d)) if sx < 0 else (lambda d: math.radians(180 - d))
		rim = [jw.at(JU(y), A(6), 0.0)[0] + V(0, 0, 0.10) for y in (-4.18, -4.06, -3.82, -3.5, -3.1, -2.75, -2.4, -2.05)]
		slab("jaw", "rust", rim, [V(sx * 1.0, -0.5, 0.25)] * 8, 0.34, 0.10, 0.0, 0.85)
		slab("jaw", "rust", [q + V(0, 0, 0.15) for q in rim], (0, 0, 1), 0.20, 0.06, 0.0, 0.60)
		for y in (-4.08, -3.62, -3.05, -2.45):
			q, n = jw.at(JU(y), A(8), 0.05)
			q = q + V(0, 0, 0.06)
			yaw = math.degrees(math.atan2(n.y, n.x))
			box("jaw", "rust", (0.24, 0.26, 0.40), q, (0, 0, yaw), bevel=0.035, tint=1.12)
			slab("jaw", "rust", [jw.at(JU(y), A(d), 0.0)[0] for d in (2, -14, -30, -46, -62)], [jw.at(JU(y), A(d))[1] for d in (2, -14, -30, -46, -62)], [0.20, 0.17, 0.14, 0.11, 0.05], 0.06, 0.0, 1.0)
			for d in (0, -20, -40):
				b, n2 = jw.at(JU(y), A(d), 0.055)
				sphere("jaw", "rust", 0.036, b, seg=7, rings=5)
		for d in (-24, -46):
			slab("jaw", "hull_skin", [jw.at(JU(y), A(d), 0.0)[0] for y in (-4.1, -3.8, -3.4, -2.9, -2.4, -2.0)], [jw.at(JU(y), A(d))[1] for y in (-4.1, -3.8, -3.4, -2.9, -2.4, -2.0)], 0.045, 0.022, 0.0, 0.5)
		gash("jaw", jw.at, [(JU(-3.45), A(-44)), (JU(-3.0), A(-28)), (JU(-2.6), A(-16)), (JU(-2.2), A(2))], 0.19, forks=1, lip=(0.50, 0.30, 0.18), seed=50)
	tube("jaw", "rust", [V(0, -4.24, 1.12), V(0, -4.28, 0.75), V(0, -4.22, 0.35), V(0, -4.04, 0.02)], [0.11, 0.10, 0.085, 0.05], n=6, smooth=False)
	kit.R.seed(61)
	barn_patch("jaw", Dome((0, -3.2, 0.80), (1.05, 1.1, 0.7)), (-0.9, -0.35, -0.25), 7, 0.085, 0.16)
	barn_patch("jaw", Dome((0, -2.5, 0.80), (1.18, 1.2, 0.8)), (0.95, -0.2, -0.3), 7, 0.085, 0.16)
	# the tail
	for sx in (-1, 1):
		r_ = V(0, 4.02, 1.62)
		f = Fin([r_ + V(-sx * 0.05, -0.18, 0.02), r_ + V(sx * 0.62, -0.02, 0.16), r_ + V(sx * 1.25, 0.40, 0.42), r_ + V(sx * 1.62, 1.05, 0.70)],
			[r_ + V(-sx * 0.05, 0.52, 0.06), r_ + V(sx * 0.42, 0.72, 0.22), r_ + V(sx * 1.05, 0.96, 0.46), r_ + V(sx * 1.60, 1.16, 0.71)], 0.20, ragged=0.20, seed=sx * 7.0 + 1)
		f.lay("tail2", "shell_whale", fin_paint, 30, 12)
		gash("tail2", lambda u, v, l=0.0: f.at(u, v, l), [(0.30, 0.28), (0.42, 0.40), (0.55, 0.48), (0.66, 0.66)], 0.13, forks=1, lip=(0.44, 0.40, 0.48), seed=70)
	# what the winter left on its back: a crust of frost, three ridges of ice, a wreck frozen into each
	for nm, u0, u1 in (("body", -1.75, 1.50), ("tail1", 1.35, 2.80), ("tail2", 2.75, 3.85)):
		m_ = lambda u: 0.30 + 0.42 * step(-1.9, -0.6, sk.row(u)[1]) * step(4.2, 2.2, sk.row(u)[1])
		frost(nm, sk.at, U(u0), U(u1), m_, 90 + int(u0 * 3), 24 if nm == "body" else 9)
	for nm, u0, u1, n, big, g, ship in (("ice1", -1.62, -0.30, 15, 0.74, (-0.95, 0.42, 0.45), (1.45, 16, -16, 12)), ("ice2", -0.35, 1.62, 26, 1.30, (0.50, 0.40, 0.42), (2.35, 26, -24, -16)), ("ice3", 1.60, 3.20, 17, 0.72, (2.2, 0.42, 0.45), (1.30, 28, -12, 14))):
		wd = (U(g[0] + g[1]) - U(g[0] - g[1])) * 0.5
		ice_field(nm, sk.at, U(u0), U(u1), n, big, 0.60, 80 + n, [(U(g[0]), wd, g[2])])
		q, _ = sk.at(U(g[0]), math.pi / 2, 0.02 + ship[0] * 0.055)
		wreck(nm, q, ship[1], ship[2], ship[3], ship[0], 1, True, n)
		if nm == "ice2":
			for q2, h in (((-0.40, 1.00), 1.75), ((0.42, 1.20), 1.45), ((0.46, -0.05), 1.05), ((-0.44, 0.0), 0.95), ((0.02, 1.48), 1.15), ((-0.55, 0.45), 0.85), ((0.56, 0.62), 0.90)):
				b_, nn = sk.at(U(q2[1]), math.pi / 2 - q2[0], -0.05)
				icicle(nm, b_, nn * 0.5 + V(0, 0, 1), h, h * 0.36, 5)
	build_objects()
	def go(k, sp=1.0):
		return {"body": lambda ph: ((0, 0, S(ph, 0.09 * k)), (S(ph, 3.2 * k, 0.1), S(ph, 1.8 * k, 0.4), 0), None), "tail1": lambda ph: (None, (S(ph, 10 * k, -0.12), 0, 0), None), "tail2": lambda ph: (None, (S(ph, 17 * k, -0.26), 0, 0), None),
			"jaw": lambda ph: (None, (3.0 + S(ph, 2.6 * k, 0.3), 0, 0), None), "fin_L": lambda ph: (None, (S(ph, 5 * k), S(ph, 12 * k, 0.15), 0), None), "fin_R": lambda ph: (None, (S(ph, 5 * k), -S(ph, 12 * k, 0.15), 0), None),
			**{"lamp%d_%s" % (i, s): (lambda ph, i=i: (None, (S(ph, 12 * k, 0.2 + i * 0.3), S(ph, 6 * k, i * 0.4), 0), None)) for i in (0, 1) for s in "LR"}}
	def roar(ph):
		return math.sin(math.pi * min(1, ph * 1.05)) ** 0.7
	call = {"body": lambda ph: ((0, 0, 0.45 * roar(ph)), (-13 * roar(ph), 0, S(ph * 2, 1.5)), None), "jaw": lambda ph: (None, (3 + 25 * roar(ph), 0, 0), None), "tail1": lambda ph: (None, (12 * roar(ph), 0, 0), None), "tail2": lambda ph: (None, (20 * roar(ph), 0, 0), None),
		"fin_L": lambda ph: (None, (0, 24 * roar(ph), 0), None), "fin_R": lambda ph: (None, (0, -24 * roar(ph), 0), None)}
	ram = {"body": lambda ph: ((0, 0.5 * math.sin(math.pi * min(1, ph * 2)) - 1.1 * math.sin(math.pi * max(0, ph * 2 - 1)), 0), (5 * math.sin(math.pi * 2 * ph), 0, 0), None), "tail1": lambda ph: (None, (S(ph * 2, 16), 0, 0), None), "tail2": lambda ph: (None, (S(ph * 2, 26, -0.15), 0, 0), None), "jaw": lambda ph: (None, (2, 0, 0), None)}
	anims({"walk": (58, go(1.0)), "idle": (84, go(0.55)), "call": (70, call), "ram": (40, ram)}, n=16)
	export("whale", ao_dist=0.6)


# ------------------------------------------------------------------ the tusked seal serpent
def sealserpent():
	"""a leopard seal that never stops: tusks, a back full of broken rock and dull blue ice, and splits all the way down it"""
	reset(820)
	part("root")
	n, L = 8, 0.62
	y0, z = -1.55, 0.54
	rad = [0.46, 0.56, 0.58, 0.55, 0.48, 0.40, 0.31, 0.21, 0.10]
	names = []
	par = "root"
	for i in range(n):
		nm = "seg%d" % i
		part(nm, par, (0, y0 + i * L, z))
		par = nm
		names.append(nm)
	def paint(q, u, a, nn):
		top = math.sin(a)
		back = mix((0.105, 0.110, 0.190), (0.165, 0.160, 0.255), 0.5 + fbm(q, 1.6) * 1.2)
		belly = mix((0.50, 0.47, 0.47), (0.62, 0.58, 0.55), 0.5 + fbm(q, 2.0, 5.0))
		k = step(0.12, 0.88, top + fbm(q, 2.4, 9.0) * 0.5)
		return mix(belly, back, k)
	def leopard(p, at, count, u0, u1, k):
		dark = lambda q: mix((0.055, 0.055, 0.105), (0.095, 0.095, 0.165), rnd(0, 1))
		dapple(p, "shell_skin", at, scatter(at, count, 0.045 * k, 0.105 * k, u0, u1, keep=lambda q, u, a: math.sin(a) > -0.75), dark, 0.004, 8, 0.0, 1.25)
		dapple(p, "shell_skin", at, scatter(at, count, 0.018 * k, 0.034 * k, u0, u1, keep=lambda q, u, a: math.sin(a) < 0.35), dark, 0.003, 6)
	skins = []
	for i in range(n):
		a, b = rad[i], rad[i + 1]
		p0 = rad[max(i - 1, 0)]
		rows = [(0, y0 + (i - 0.22) * L, z, a * 0.95, a * 0.92, a * 0.91), (0, y0 + (i - 0.02) * L, z, a, a * 0.965, a * 0.955), (0, y0 + (i + 0.5) * L, z, (a + b) / 2 * 1.02, (a + b) / 2 * 0.98, (a + b) / 2 * 0.97),
			(0, y0 + (i + 1.0) * L, z, b, b * 0.965, b * 0.955), (0, y0 + (i + 1.14) * L, z, b * 0.94, b * 0.91, b * 0.90)]
		wr = lambda u, a_, q, i=i: 0.016 * math.sin(q.y * 26 + math.sin(a_ * 2) * 1.2) * step(0.9, -0.2, math.sin(a_)) + 0.008 * noise.noise(q * 4)
		sk = Skin(rows, bump=wr, fine=60)
		skins.append(sk)
		if i:
			sk.lay(names[i], "shell_skin", paint, 12, 36 if i < 5 else 26, caps=i == n - 1)
			kit.R.seed(200 + i)
			leopard(names[i], sk.at, int(34 - 2.4 * i), 0.10, 0.92, 1 - 0.07 * i)
	# the neck and head are one piece
	hd = "seg0"
	h = V(0, y0, z)
	def brow(u, a_, q):
		x, y, w = abs(q.x), q.y - y0, q.z - z
		d = 0.007 * noise.noise(q * 5)
		# heavy brows running down to the nose, hollows under them, fat pads where the whiskers grow
		d += 0.075 * math.exp(-((y + 0.76 + 0.25 * (x - 0.16)) / 0.13) ** 2 - ((x - 0.17) / 0.10) ** 2) * (1 if w > 0.1 else 0)
		d -= 0.050 * math.exp(-((y + 0.86) / 0.075) ** 2 - ((x - 0.24) / 0.075) ** 2) * (1 if w > 0.05 else 0)
		d += 0.030 * math.exp(-((y + 1.20) / 0.10) ** 2 - ((x - 0.13) / 0.09) ** 2)
		return d
	hs = Skin([(0, y0 - 1.36, z + 0.10, 0.085, 0.07, 0.05), (0, y0 - 1.30, z + 0.11, 0.190, 0.120, 0.06), (0, y0 - 1.12, z + 0.13, 0.250, 0.155, 0.075), (0, y0 - 0.90, z + 0.15, 0.315, 0.225, 0.13), (0, y0 - 0.60, z + 0.12, 0.395, 0.315, 0.25),
		(0, y0 - 0.22, z + 0.04, 0.440, 0.400, 0.390), (0, y0 + 0.30, z, 0.520, 0.50, 0.49), (0, y0 + L * 1.0, z, 0.56, 0.54, 0.535), (0, y0 + L * 1.14, z, 0.53, 0.51, 0.505)], bump=brow, fine=120)
	def face(q, u, a, nn):
		c = paint(q, u, a, nn)
		snout = step(y0 - 0.80, y0 - 1.12, q.y)
		c = mix(c, (0.60, 0.57, 0.57), snout * step(0.95, 0.55, math.sin(a)) * 0.95)
		x, y = abs(q.x), q.y - y0
		c = mix(c, (0.045, 0.040, 0.075), math.exp(-((y + 0.88) / 0.085) ** 2 - ((x - 0.235) / 0.085) ** 2) if q.z > z + 0.05 else 0)
		return mix(c, (0.110, 0.100, 0.150), step(y0 - 1.245, y0 - 1.30, q.y) * step(0.1, 0.5, math.sin(a)))
	hs.lay(hd, "shell_skin", face, 54, 44, caps=True)
	kit.R.seed(77)
	leopard(hd, hs.at, 58, 0.36, 0.93, 0.85)
	dapple(hd, "shell_skin", hs.at, scatter(hs.at, 44, 0.008, 0.017, 0.03, 0.17, keep=lambda q, u, a: -0.4 < math.sin(a) < 0.85), (0.07, 0.065, 0.10), 0.003, 6)
	HU = lambda y: next(i / 120 for i in range(121) if hs.r[i][1] >= y0 + y)
	part("jaw", hd, h + V(0, -0.62, -0.06))
	js = Skin([(0, y0 - 1.24, z - 0.42, 0.05, 0.04, 0.05), (0, y0 - 1.16, z - 0.40, 0.125, 0.05, 0.075), (0, y0 - 0.95, z - 0.31, 0.190, 0.05, 0.10), (0, y0 - 0.70, z - 0.19, 0.255, 0.06, 0.13), (0, y0 - 0.42, z - 0.08, 0.315, 0.10, 0.20), (0, y0 - 0.15, z - 0.04, 0.33, 0.2, 0.26)], fine=80)
	js.lay("jaw", "shell_skin", lambda q, u, a, nn: mix((0.27, 0.065, 0.085), (0.60, 0.56, 0.54), step(0.35, 0.10, math.sin(a))), 26, 26, caps=True)
	sphere(hd, "mouth", 1.0, h + V(0, -0.78, -0.02), scale=(0.19, 0.40, 0.10), seg=12, rings=7)
	slab("jaw", "flesh_red", [h + V(0, -0.45, -0.04), h + V(0, -0.72, -0.15), h + V(0, -0.98, -0.27), h + V(0, -1.08, -0.30)], (0, -0.4, 1), [0.17, 0.19, 0.15, 0.05], 0.05, 0.0)
	for sx in (-1, 1):
		tusk(hd, bez(h + V(sx * 0.125, -1.12, 0.10), h + V(sx * 0.20, -1.26, -0.18), h + V(sx * 0.135, -1.10, -0.58), 7), 0.052, "ivory", "ivory", 0.5, 8)
		for k in range(4):
			q = h + V(sx * (0.045 + 0.030 * k), -1.23 + 0.045 * k * k * 0.5, 0.065)
			tusk(hd, [q, q + V(0, -0.012, -0.055), q + V(0, 0.0, -0.10)], 0.018, "ivory", "ivory", 0.5, 5)
		for k in range(5):
			t = k / 4
			q = h + V(sx * (0.055 + 0.15 * t), -1.17 + 0.42 * t, -0.375 + 0.20 * t)
			tusk("jaw", [q, q + V(-sx * 0.004, -0.02, 0.06), q + V(-sx * 0.012, -0.01, 0.12 if k in (1, 3) else 0.085)], 0.022, "ivory", "ivory", 0.5, 5)
		sphere(hd, "black", 1.0, h + V(sx * 0.052, -1.355, 0.115), scale=(0.028, 0.022, 0.020), seg=8, rings=6)
		for k in range(4):
			q = h + V(sx * 0.155, -1.20 + 0.035 * k, 0.085 + 0.012 * k)
			tube(hd, "white", [q, q + V(sx * 0.20, -0.02 + 0.05 * k, 0.03 - 0.03 * k), q + V(sx * 0.42, 0.05 + 0.10 * k, -0.02 - 0.05 * k)], [0.0055, 0.0045, 0.002], n=3)
		gash(hd, hs.at, [(HU(-0.35), math.radians(-6 if sx < 0 else 186)), (HU(-0.05), math.radians(-14 if sx < 0 else 194)), (HU(0.30), math.radians(-30 if sx < 0 else 210))], 0.10, forks=1, seed=8)
	gash(hd, hs.at, [(HU(-0.98), 1.52), (HU(-0.72), 1.60), (HU(-0.40), 1.50), (HU(-0.05), 1.63), (HU(0.35), 1.55)], 0.090, forks=2, seed=5)
	# front flippers, thick at the shoulder and fingered at the end
	fins = []
	for sx in (-1, 1):
		nm = "flip_L" if sx < 0 else "flip_R"
		root = V(sx * 0.36, y0 + 0.55, z - 0.02)
		part(nm, "seg0", root)
		sh = Skin([(root.x - sx * 0.08, root.y, root.z + 0.02, 0.27, 0.26, 0.24), (root.x + sx * 0.20, root.y - 0.06, root.z + 0.06, 0.29, 0.24, 0.22), (root.x + sx * 0.46, root.y - 0.16, root.z - 0.03, 0.25, 0.17, 0.15), (root.x + sx * 0.72, root.y - 0.30, root.z - 0.22, 0.20, 0.09, 0.08)], fine=60)
		sh.lay(nm, "shell_skin", paint, 18, 24, caps=True)
		kit.R.seed(140 + sx)
		leopard(nm, sh.at, 16, 0.12, 0.85, 0.8)
		a0 = root + V(sx * 0.60, -0.24, -0.17)
		digits(nm, "shell_skin", a0, [((sx * (0.45 + 0.13 * k), -0.92 + 0.26 * k, -0.40), 1.0 - 0.055 * k) for k in range(6)], 0.74, 0.092, 0.070, lambda q, u, a_, nn: mix(paint(q, u, a_, nn), (0.10, 0.10, 0.17), 0.45 if math.sin(a_) > 0 else 0))
		gash(nm, sh.at, [(0.20, math.radians(70)), (0.48, math.radians(95)), (0.75, math.radians(80))], 0.085, forks=2, seed=12)
	# rock and ice down its back
	kit.R.seed(33)
	spines = [(0, 0.30), (0, 0.85)] + [(i, k) for i in range(1, n) for k in (0.25, 0.75)]
	for m, (i, k) in enumerate(spines):
		y = y0 + (i + k) * L
		r_ = rad[i] + (rad[i + 1] - rad[i]) * k
		H = (0.42 + 0.46 * math.sin(math.pi * min(1, (m + 2) / 9))) * (1 - 0.050 * m)
		q = V(0, y, z + r_ * 0.90)
		cold = m % 2 == 0
		a, b, c = (0.095, 0.092, 0.115), (0.190, 0.175, 0.185), (0.40, 0.34, 0.30)
		if cold:
			a, b, c = (0.095, 0.400, 0.400), (0.240, 0.620, 0.600), (0.62, 0.86, 0.82)
		w = min(H * 0.66, 0.40)
		prof = [V(0, -w * 0.55, -0.05), V(0, -w * 0.10, H * 0.52), V(0, w * 0.62, H), V(0, w * 0.46, H * 0.50), V(0, w * 0.62, H * 0.30), V(0, w * 0.60, -0.05)]
		th = 0.125 - 0.004 * m
		bm = bmesh.new()
		pl = bm.loops.layers.float_vector.new("paint")
		mid = V(0, w * 0.10, H * 0.26)
		for sg in (-1, 1):
			for j in range(len(prof)):
				p0_, p1_ = prof[j], prof[(j + 1) % len(prof)]
				f = bm.faces.new([bm.verts.new(q + x) for x in ((p0_, p1_, mid + V(sg * th, 0, 0)) if sg > 0 else (p1_, p0_, mid + V(sg * th, 0, 0)))])
				g_ = rnd(0.8, 1.25)
				for l in f.loops:
					hh = (l.vert.co - q).z / H
					l[pl] = tuple(min(1, x * g_) for x in mix(mix(a, b, hh * 1.6), c, step(0.62, 1.0, hh)))
		kit._put(names[i], bm, "ice" if cold else "shell_skin", (0, 0, 0), (0, 0, 0), 1.0, False)
	for i in range(1, n - 1):
		s = -1 if i % 2 else 1
		A = lambda d: math.radians(d if s < 0 else 180 - d)
		gash(names[i], skins[i].at, [(0.20, A(58)), (0.45, A(34)), (0.62, A(20)), (0.86, A(-8))], 0.105 * (1 - i * 0.07), forks=2 if i < 5 else 1, seed=60 + i)
		gash(names[i], skins[i].at, [(0.35, A(140)), (0.60, A(158)), (0.80, A(176))], 0.080 * (1 - i * 0.07), forks=1, seed=80 + i)
	build_objects()
	def sway(k, lift=0.0, jaw=8, paddle=16):
		d = {}
		for i, nm in enumerate(names):
			d[nm] = lambda ph, i=i: ((0, 0, 0.05 * abs(S(ph))) if i == 0 else None, ((S(ph, lift, -i * 0.11) if i else S(ph, 3)) + (-13 if i == 0 else 13 if i == 1 else 0), 0, S(ph, k * (0.50 + 0.10 * i), -i * 0.12) * (1 if i else -0.55)), None)
		d["jaw"] = lambda ph: (None, (jaw * (0.4 + 0.6 * S(ph * 2)) + 7, 0, 0), None)
		d["flip_L"] = lambda ph: (None, (S(ph, paddle, 0.25), S(ph, paddle * 0.7), S(ph, paddle, 0.0)), None)
		d["flip_R"] = lambda ph: (None, (S(ph, paddle, 0.75), S(ph, paddle * 0.7), S(ph, paddle, 0.0)), None)
		return d
	anims({"walk": (26, sway(24, 5)), "swim": (24, sway(22, 4)), "idle": (44, sway(17, 3, 5, 5)), "bite": (12, sway(18, 6, 26, 22))}, n=14)
	export("sealserpent", ao_dist=0.35)


# ------------------------------------------------------------------ the fish in the winter jumper
def jumperfish():
	"""an arctic char, blue over orange, with snowflakes on its back and fins somebody has knitted"""
	reset(830)
	part("root")
	z = 0.50
	part("body", "root", (0, 0, z))
	part("tail1", "body", (0, 0.32, z))
	part("tail2", "tail1", (0, 0.62, z))
	part("tail3", "tail2", (0, 0.86, z))
	sk = Skin([(0, -0.80, z - 0.03, 0.020, 0.035, 0.030), (0, -0.755, z - 0.025, 0.070, 0.075, 0.050), (0, -0.62, z - 0.01, 0.125, 0.145, 0.105), (0, -0.40, z, 0.160, 0.205, 0.175), (0, -0.10, z, 0.170, 0.235, 0.210), (0, 0.25, z, 0.140, 0.195, 0.170),
		(0, 0.55, z + 0.01, 0.095, 0.130, 0.110), (0, 0.80, z + 0.02, 0.055, 0.088, 0.075), (0, 0.92, z + 0.02, 0.040, 0.085, 0.080)], fine=140)
	U = lambda y: next(i / 140 for i in range(141) if sk.r[i][1] >= y)
	def paint(q, u, a, n):
		t = math.sin(a)
		blue = mix((0.045, 0.115, 0.215), (0.080, 0.215, 0.320), 0.5 + fbm(q, 4.0) * 1.3)
		org = mix((0.80, 0.215, 0.060), (0.88, 0.330, 0.105), 0.5 + fbm(q, 5.0, 3.0) * 1.2)
		c = mix(org, mix((0.30, 0.32, 0.42), blue, step(0.0, 0.32, t)), step(-0.30, 0.02, t + 0.10 * noise.noise(q * 14)))
		face = step(-0.46, -0.56, q.y) * step(0.45, 0.10, t)
		c = mix(c, mix((0.80, 0.47, 0.27), (0.52, 0.48, 0.52), step(-0.6, 0.35, t)), face * 0.9)
		return mix(c, (0.86, 0.66, 0.47), step(-0.68, -0.78, q.y) * step(0.1, -0.3, t))
	sk.lay("body", "flesh_skin", paint, 34, 30, 0.0, U(0.36))
	sk.lay("tail1", "flesh_skin", paint, 12, 26, U(0.26), U(0.66))
	sk.lay("tail2", "flesh_skin", paint, 10, 22, U(0.56), 1.0, caps=True)
	# gill cover, mouth, eyes
	for sx in (-1, 1):
		A = (lambda d: math.radians(d)) if sx < 0 else (lambda d: math.radians(180 - d))
		for y, r in ((-0.44, 0.012), (-0.50, 0.008)):
			tube("body", "flesh_skin", [sk.at(U(y + 0.045 * (1 - (d / 60) ** 2)), A(d - 8), 0.004)[0] for d in range(-60, 61, 15)], [r * (0.4 + 0.6 * math.cos(math.radians(d))) for d in range(-60, 61, 15)], n=5, tint=1.5)
		tube("body", "mouth", [sk.at(U(y), A(d), 0.001)[0] for y, d in ((-0.795, -10), (-0.75, -14), (-0.70, -18), (-0.65, -17))], [0.012, 0.014, 0.012, 0.005], n=5)
		e, n = sk.at(U(-0.655), A(20), -0.004)
		sphere("body", "eye_dark", 1.0, e, scale=(0.026, 0.046, 0.046), seg=12, rings=8)
		torus("body", "eye_fish", 0.034, 0.012, e + n * 0.010, rot=tuple(math.degrees(x) for x in rot_to(n)) if not isinstance(rot_to(n), tuple) else rot_to(n), seg=14, segr=6)
		sphere("body", "white", 0.008, e + n * 0.024 + V(0, -0.012, 0.014), seg=6, rings=5)
		kit.R.seed(9 + sx)
		for y, d, r in ((-0.52, 52, 0.052), (-0.26, 46, 0.076), (-0.08, 70, 0.040), (0.10, 44, 0.058)):
			snowflake("body", sk.at, U(y), A(d), r)
		for y, d, r, nm in ((0.40, 48, 0.050, "tail1"), (0.70, 46, 0.036, "tail2")):
			snowflake(nm, sk.at, U(y), A(d), r)
		dots = scatter(sk.at, 26, 0.010, 0.020, U(-0.45), U(0.25), A(-40), A(80), 2.4) if sx < 0 else scatter(sk.at, 26, 0.010, 0.020, U(-0.45), U(0.25), A(80), A(-40), 2.4)
		dapple("body", "flesh_skin", sk.at, dots, (0.88, 0.84, 0.74), 0.0035, 7)
		dapple("tail1", "flesh_skin", sk.at, [(U(0.36 + 0.055 * k), A(-20 + 34 * (k % 3)), 0.013) for k in range(5)], (0.88, 0.84, 0.74), 0.0035, 7)
	# the knitted fins: every stitch is a square of its own
	def knitted(p, lead, trail, nu, nv, thick=0.030, up=(0, 0, 1), ragged=0.05, seed=1.0):
		f = Fin(lead, trail, thick, up=up, ragged=ragged, seed=seed)
		kit.R.seed(int(seed * 10))
		pat = [[knit((i + 0.5) / nu, (j + 0.5) / nv) for j in range(nv)] for i in range(nu)]
		f.lay(p, "knit_red", None, nu, nv, crisp=lambda u, v, s: pat[min(nu - 1, int(u * nu + 0.5))][min(nv - 1, int(v * nv + 0.5))])
	knitted("body", [(0, -0.24, z + 0.20), (0, -0.14, z + 0.42), (0, 0.06, z + 0.58)], [(0, 0.24, z + 0.16), (0, 0.33, z + 0.32), (0, 0.40, z + 0.44)], 16, 26, 0.035, (1, 0, 0), 0.10, 2.0)
	knitted("tail1", [(0, 0.38, z + 0.13), (0, 0.44, z + 0.21), (0, 0.52, z + 0.27)], [(0, 0.54, z + 0.11), (0, 0.59, z + 0.17), (0, 0.63, z + 0.23)], 9, 10, 0.022, (1, 0, 0), 0.08, 3.0)
	knitted("tail1", [(0, 0.30, z - 0.14), (0, 0.38, z - 0.26), (0, 0.48, z - 0.34)], [(0, 0.52, z - 0.10), (0, 0.60, z - 0.18), (0, 0.67, z - 0.25)], 11, 14, 0.024, (1, 0, 0), 0.08, 4.0)
	for sx in (-1, 1):
		nm = "fin_L" if sx < 0 else "fin_R"
		r_ = V(sx * 0.125, -0.36, z - 0.09)
		part(nm, "body", r_)
		knitted(nm, [r_ + V(0, -0.03, 0.01), r_ + V(sx * 0.17, -0.06, -0.05), r_ + V(sx * 0.36, 0.04, -0.13)], [r_ + V(0, 0.07, 0.0), r_ + V(sx * 0.11, 0.17, -0.07), r_ + V(sx * 0.24, 0.31, -0.15)], 14, 16, 0.026, (0, 0, 1), 0.08, 5.0 + sx)
		r2 = V(sx * 0.085, 0.06, z - 0.16)
		knitted("body", [r2, r2 + V(sx * 0.09, 0.05, -0.07), r2 + V(sx * 0.17, 0.14, -0.13)], [r2 + V(0, 0.08, 0), r2 + V(sx * 0.05, 0.16, -0.06), r2 + V(sx * 0.10, 0.25, -0.12)], 9, 10, 0.020, (0, 0, 1), 0.08, 7.0 + sx)
	for sg in (-1, 1):
		knitted("tail3", [(0, 0.86, z + 0.02 + sg * 0.075), (0.02 * sg, 1.02, z + sg * 0.20), (0.05 * sg, 1.28, z + sg * 0.42)], [(0, 0.88, z + 0.02 - sg * 0.005), (-0.02 * sg, 1.12, z + 0.02 + sg * 0.01), (-0.03 * sg, 1.40, z + sg * 0.05)], 20, 26, 0.030, (1, 0, 0), 0.10, 9.0 + sg)
	build_objects()
	def sway(k, fin=14):
		return {"body": lambda ph: ((S(ph, 0.02), 0, C(ph, 0.02)), (0, 0, S(ph, -k * 0.45)), None), "tail1": lambda ph: (None, (0, 0, S(ph, k * 0.9, -0.10)), None), "tail2": lambda ph: (None, (0, 0, S(ph, k * 1.2, -0.20)), None), "tail3": lambda ph: (None, (0, 0, S(ph, k * 1.7, -0.32)), None),
			"fin_L": lambda ph: (None, (0, 10 + S(ph, fin), S(ph, 6)), None), "fin_R": lambda ph: (None, (0, -10 - S(ph, fin), S(ph, 6)), None)}
	anims({"swim": (22, sway(15)), "walk": (20, sway(17)), "fly": (24, sway(13, 26)), "idle": (40, sway(8, 9)), "happy": (16, sway(22, 30))}, n=14)
	export("jumperfish", ao_dist=0.2)


# ------------------------------------------------------------------ the seal in the ice cave
def greyseal():
	"""a grey seal with dark spots, lying on its side of the ice with its head up"""
	reset(840)
	part("root")
	part("body", "root", (0, 0, 0.2))
	part("head", "body", (-0.42, -0.16, 0.34))
	part("tail", "body", (0.62, 0.10, 0.16))
	sk = Skin([(-0.56, -0.24, 0.50, 0.12, 0.13, 0.13), (-0.46, -0.18, 0.40, 0.155, 0.15, 0.17), (-0.30, -0.10, 0.27, 0.205, 0.17, 0.22), (-0.05, -0.02, 0.21, 0.235, 0.20, 0.19), (0.25, 0.04, 0.17, 0.205, 0.17, 0.15), (0.50, 0.08, 0.13, 0.135, 0.115, 0.11), (0.70, 0.11, 0.10, 0.070, 0.06, 0.07)])
	fur = lambda q, u, a, n: mix((0.55, 0.53, 0.51), mix((0.30, 0.30, 0.31), (0.40, 0.39, 0.39), 0.5 + fbm(q, 5.0) * 1.2), step(-0.5, 0.35, math.sin(a) + 0.4 * noise.noise(q * 6)))
	sk.lay("body", "flesh_skin", fur, 26, 22, caps=True)
	kit.R.seed(4)
	dapple("body", "flesh_skin", sk.at, scatter(sk.at, 60, 0.012, 0.036, 0.08, 0.95, keep=lambda q, u, a: math.sin(a) > -0.4), (0.13, 0.13, 0.145), 0.003, 7, 0, 1.4)
	hs = Skin([(-0.80, -0.50, 0.535, 0.035, 0.035, 0.030), (-0.765, -0.455, 0.54, 0.075, 0.062, 0.055), (-0.70, -0.385, 0.555, 0.115, 0.100, 0.085), (-0.62, -0.305, 0.555, 0.145, 0.140, 0.120), (-0.54, -0.235, 0.52, 0.145, 0.140, 0.135), (-0.47, -0.18, 0.43, 0.14, 0.13, 0.15)])
	hs.lay("head", "flesh_skin", lambda q, u, a, n: mix(fur(q, u, a, n), (0.62, 0.59, 0.56), step(0.34, 0.10, u) * step(0.7, 0.2, math.sin(a))), 18, 20, caps=True)
	dapple("head", "flesh_skin", hs.at, scatter(hs.at, 20, 0.008, 0.020, 0.40, 0.95, keep=lambda q, u, a: math.sin(a) > 0.0), (0.13, 0.13, 0.145), 0.003, 6)
	f = (V(-0.80, -0.50, 0) - V(-0.62, -0.305, 0)).normalized()
	s_ = V(-f.y, f.x, 0)
	for sx in (-1, 1):
		e = V(-0.685, -0.37, 0.608) + s_ * sx * 0.085
		sphere("head", "eye_dark", 0.026, e, seg=10, rings=8)
		sphere("head", "white", 0.0065, e + f * 0.018 + V(0, 0, 0.016) + s_ * sx * 0.012, seg=5, rings=4)
		for k in range(4):
			q = V(-0.775, -0.465, 0.535) + s_ * sx * 0.05 + V(0, 0, 0.008 * k - 0.01)
			tube("head", "white", [q, q + s_ * sx * 0.11 + f * 0.02 + V(0, 0, 0.012 * k - 0.02), q + s_ * sx * 0.20 - f * 0.01 + V(0, 0, 0.018 * k - 0.05)], [0.0032, 0.0026, 0.001], n=3)
	sphere("head", "black", 1.0, V(-0.803, -0.503, 0.552), scale=(0.026, 0.026, 0.018), seg=8, rings=6)
	digits("body", "flesh_skin", (-0.30, -0.28, 0.12), [((-0.45 + 0.20 * k, -1.0, -0.32), 1.0 - 0.06 * k) for k in range(4)], 0.26, 0.040, 0.030, lambda q, u, a, n: (0.27, 0.27, 0.285))
	digits("tail", "flesh_skin", (0.66, 0.11, 0.10), [((1.0, -0.55 + 0.36 * k, 0.12), 1.0) for k in range(4)], 0.30, 0.045, 0.030, lambda q, u, a, n: (0.27, 0.27, 0.285))
	build_objects()
	anims({"idle": (96, {"body": lambda ph: (None, None, (1, 1, 1 + S(ph * 2, 0.018))), "head": lambda ph: (None, (S(ph, 3), S(ph, 2, 0.3), 12 * math.sin(math.tau * ph) ** 3), None), "tail": lambda ph: (None, (0, S(ph * 2, 5), S(ph, 6)), None)})}, n=16)
	export("greyseal", ao_dist=0.2)


kit.PAL.update({"eye_fish": ((0.62, 0.36, 0.07), 0.15, 0.0, None, 0, 0.0)})
ALL = {"whale": whale, "sealserpent": sealserpent, "jumperfish": jumperfish, "greyseal": greyseal}
if __name__ == "__main__":
	which = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["all"]
	for k, fn in ALL.items():
		if "all" in which or k in which:
			fn()
