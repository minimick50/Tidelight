"""The two that end the last chapters: the sea serpent with a lighthouse on her head, netted and sick and then herself again, and the False Light,
the reef crab that has built itself a lighthouse to be followed by. Front = -Y; the serpent swims with the water at z = 0."""
from kit import *
import kit
from critter import *
from creatures import crab_walk_spec
from skin import *
from towers import beam, lashing, around
from storm import band
from ice import rusty
from people import lantern_big

SEA, SEA2, SEA3 = (0.045, 0.250, 0.285), (0.090, 0.400, 0.410), (0.170, 0.540, 0.510)
CREAMY, CREAMY2 = (0.62, 0.56, 0.44), (0.42, 0.36, 0.29)


def coils(q, u, a, n, k=1.0):
	"""the serpent's hide: teal scales, darker along the top, plates of cream underneath, and a line of light that curls along her side"""
	low = math.sin(a)
	c = mix(SEA, SEA2, 0.5 + fbm(q, 1.6) * 1.4)
	c = mix(c, SEA3, step(0.25, -0.25, low) * 0.5)
	c = mix(c, (0.030, 0.150, 0.195), step(0.55, 0.95, low) * 0.65)
	sc = math.sin(u * 420 * k + 3 * math.sin(a * 9)) * math.sin(a * 13)
	c = tuple(x * (1 + 0.16 * sc) for x in c)
	if low < -0.42:
		seam = step(0.10, 0.0, abs((u * 46 * k) % 1.0 - 0.5) - 0.40)
		c = mix(CREAMY2, CREAMY, seam) if low < -0.50 else (0.30, 0.22, 0.10)
	w = math.sin(u * 34 * k + 1.2 * math.sin(u * 13 * k)) * 0.42 + 0.05
	if abs(low - w) < 0.115 and low > -0.35:
		c = (0.45, 0.98, 0.92)
	return c


def serpent():
	reset(1300)
	kit.R.seed(3)
	part("root")
	b = "body"
	part(b, "root", (0, 1.4, 0))
	neck = Skin([(0, 1.75, -1.0, 0.80, 0.78, 0.78), (0, 1.55, 0.2, 0.80, 0.78, 0.78), (0, 1.15, 1.35, 0.74, 0.72, 0.72), (0, 0.50, 2.45, 0.64, 0.62, 0.62), (0, -0.45, 3.35, 0.54, 0.52, 0.52), (0, -1.40, 3.75, 0.46, 0.42, 0.42), (0, -1.95, 3.78, 0.42, 0.38, 0.36)], up=(0, 1, 0.35), fine=130)
	neck.lay(b, "serp_skin", coils, 58, 30, caps=True)
	hump = Skin([(0, 2.9, -1.0, 0.70, 0.70, 0.70), (0.05, 3.35, 0.35, 0.72, 0.72, 0.72), (0.12, 4.25, 1.22, 0.74, 0.74, 0.74), (0.10, 5.25, 0.60, 0.68, 0.68, 0.68), (0.0, 5.75, -1.0, 0.62, 0.62, 0.62)], up=(0, 0.2, 1), fine=110)
	part("hump1", "root", (0, 4.3, -0.4))
	hump.lay("hump1", "serp_skin", lambda q, u, a, n: coils(q, u * 0.8 + 1.1, a, n), 42, 26, caps=True)
	hump2 = Skin([(0, 6.6, -1.0, 0.52, 0.52, 0.52), (0.0, 6.95, 0.10, 0.52, 0.52, 0.52), (-0.08, 7.70, 0.72, 0.50, 0.50, 0.50), (-0.05, 8.45, 0.15, 0.45, 0.45, 0.45), (0.0, 8.80, -1.0, 0.40, 0.40, 0.40)], up=(0, 0.2, 1), fine=90)
	part("hump2", "root", (0, 7.7, -0.4))
	hump2.lay("hump2", "serp_skin", lambda q, u, a, n: coils(q, u * 0.6 + 2.1, a, n), 32, 22, caps=True)
	part("tail", "root", (0, 9.7, -0.6))
	tl = Skin([(0, 9.6, -1.0, 0.32, 0.32, 0.32), (0, 9.75, 0.1, 0.26, 0.26, 0.26), (0, 9.75, 0.95, 0.17, 0.17, 0.17), (0, 9.60, 1.55, 0.09, 0.09, 0.09)], up=(0, 1, 0.1), fine=40)
	tl.lay("tail", "serp_skin", lambda q, u, a, n: coils(q, u * 0.3 + 3, a, n), 20, 14, caps=True)
	FC = lambda q, u, v, s: mix(mix((0.10, 0.30, 0.33), (0.30, 0.62, 0.64), step(0.1, 0.9, u)), (0.40, 0.34, 0.60), 0.45 * step(0.3, 1.0, u) + 0.25 * math.sin(v * 26))
	for sx in (-1, 1):
		Fin([(0, 9.62, 1.35), (sx * 0.75, 9.50, 1.90), (sx * 1.75, 9.35, 2.60)], [(0, 9.58, 1.75), (sx * 0.25, 9.45, 2.70), (sx * 1.15, 9.25, 3.55)], 0.07, up=(0, -1, 0.2), ragged=0.25, seed=sx).lay("tail", "fin_skin", FC, 16, 12)
	# head: long and narrow like an eel's, with a gilded brow
	h = "head"
	part(h, b, (0, -1.75, 3.78))
	hd = Skin([(0, -1.60, 3.80, 0.40, 0.36, 0.34), (0, -2.05, 3.86, 0.46, 0.38, 0.30), (0, -2.55, 3.78, 0.42, 0.30, 0.20), (0, -3.05, 3.58, 0.29, 0.19, 0.12), (0, -3.45, 3.40, 0.18, 0.12, 0.08), (0, -3.62, 3.33, 0.07, 0.05, 0.04)], up=(0, 0.2, 1), fine=70)
	hd.lay(h, "serp_skin", lambda q, u, a, n: mix(mix(SEA, SEA2, 0.5 + fbm(q, 3) * 1.2), SEA3, step(0.6, 0.0, math.sin(a)) * 0.4), 30, 24, caps=True)
	part("jaw", h, (0, -2.2, 3.60))
	Skin([(0, -2.10, 3.56, 0.32, 0.05, 0.16), (0, -2.60, 3.45, 0.29, 0.04, 0.15), (0, -3.05, 3.30, 0.19, 0.03, 0.10), (0, -3.42, 3.20, 0.10, 0.02, 0.05)], up=(0, 0.2, 1), fine=50).lay("jaw", "serp_skin", lambda q, u, a, n: (0.24, 0.10, 0.12) if math.sin(a) > 0.35 else mix(CREAMY2, CREAMY, 0.5 + 0.5 * math.sin(u * 60)), 16, 16, caps=True)
	for sx in (-1, 1):
		for k in range(6):
			y = -2.55 - 0.15 * k
			q = V(sx * (0.33 - 0.045 * k), y, 3.60 - 0.055 * k)
			tusk(h, [q, q + V(0, -0.01, -0.06), q + V(0, 0, -0.13 + 0.01 * k)], 0.030, "ivory", "ivory", 0.5, 5)
		e = V(sx * 0.37, -2.52, 3.86)
		sphere(h, "ink", 1.0, e, scale=(0.11, 0.17, 0.10), rot=(12, 0, sx * -14), seg=13, rings=9)
		part("eye_L" if sx < 0 else "eye_R", h, e)
		sphere("eye_L" if sx < 0 else "eye_R", "eye_sea", 1.0, e + V(sx * 0.035, -0.02, 0.005), scale=(0.075, 0.120, 0.062), rot=(12, 0, sx * -14), seg=12, rings=8)
		dye(slab(h, "shell_skin", [e + V(sx * 0.02, -0.26, 0.0), e + V(sx * 0.07, -0.06, 0.13), e + V(sx * 0.02, 0.24, 0.20)], (sx * 0.5, 0, 1), [0.05, 0.14, 0.06], 0.05, 0.0), (0.42, 0.29, 0.10))
		# crest horns, whiskers, gill fins
		for k, (y, L, lift) in enumerate(((-2.05, 1.15, 0.70), (-1.80, 0.85, 0.30), (-1.95, 0.70, 0.02))):
			q = V(sx * (0.28 + 0.07 * k), y, 4.10 - 0.16 * k)
			tusk(h, bez(q, q + V(sx * 0.18, L * 0.5, lift * 0.35), q + V(sx * 0.30, L, lift), 7), 0.085 - 0.015 * k, "shell_sea", "shell_goldtip", 0.6, 6)
		Fin([(sx * 0.40, -1.95, 3.85), (sx * 0.80, -1.55, 4.20), (sx * 1.15, -0.85, 4.30)], [(sx * 0.42, -1.65, 3.55), (sx * 0.72, -1.05, 3.50), (sx * 0.95, -0.55, 3.70)], 0.05, up=(-sx, 0, 0.3), ragged=0.18, seed=sx + 7).lay(h, "fin_skin", FC, 14, 12)
		for k in range(3):
			q = V(sx * (0.20 + 0.05 * k), -3.10 + 0.30 * k, 3.34 - 0.02 * k)
			streamer(h, q, (sx * 0.55, 0.45 + 0.1 * k, -0.75), 1.15 - 0.15 * k, 0.17, ((0.10, 0.36, 0.38), (0.34, 0.72, 0.72)), 10, 0.14, k * 1.7 + sx, "fin_skin", None, True, 0.35)
	for pts in ([V(0, -3.30, 3.52), V(0, -2.75, 3.93), V(0, -2.35, 4.16), V(0, -2.05, 4.25)],):
		slab(h, "brass_dull", pts, [V(0, -0.4, 1)] * 4, [0.05, 0.13, 0.20, 0.26], 0.045, 0.0, 1.15)
	# the lighthouse on her crown
	lc = V(0, -1.95, 4.20)
	def house(p):
		lathe(p, "brass_dull", [(0.0, 0.0), (0.42, 0.0), (0.46, 0.06), (0.36, 0.12), (0.33, 0.24), (0.48, 0.28), (0.50, 0.34), (0.30, 0.36)], lc, n=16, smooth=False, tint=1.05)
		for k in range(12):
			a = k * math.tau / 12
			tube(p, "brass_dull", [lc + around(0.47, a, 0.33), lc + around(0.47, a, 0.52)], 0.014, n=4)
		torus(p, "brass_dull", 0.47, 0.018, lc + V(0, 0, 0.52), seg=24, segr=5)
		for k in range(6):
			a = k * math.pi / 3 + 0.26
			tube(p, "brass_dull", [lc + around(0.27, a, 0.34), lc + around(0.29, a, 0.92)], 0.026, n=5)
		lathe(p, "brass_dull", [(0.36, 0.90), (0.38, 0.95), (0.27, 1.08), (0.13, 1.18), (0.06, 1.20), (0.06, 1.28), (0.10, 1.34), (0.05, 1.41), (0.0, 1.52)], lc, n=16, smooth=False, tint=1.05)
	house(h)
	part("lamplit", h, lc)
	lathe("lamplit", "glass", [(0.24, 0.35), (0.27, 0.45), (0.27, 0.82), (0.25, 0.92)], lc, n=12)
	part("lampdark", h, lc)
	lathe("lampdark", "glass_dead", [(0.24, 0.35), (0.27, 0.45), (0.27, 0.82), (0.25, 0.92)], lc, n=12, tint=0.8)
	for k in range(5):
		a = k * 1.26
		tusk("lampdark", [lc + around(0.05, a, 0.36), lc + around(0.09, a, 0.55), lc + around(0.13 + 0.02 * k, a, 0.72 + 0.05 * (k % 3))], 0.07, "crys_dark", "crys_violet", 0.6, 5)
	# crystals along her back: amber under the dark ones
	def spines(p, sk, us, s0, s1, mats, big=1.0):
		for i, u in enumerate(us):
			t = i / max(1, len(us) - 1)
			s = (s0 + (s1 - s0) * t) * big
			for k in range(3):
				q, n = sk.at(u + rnd(-0.008, 0.008), math.pi / 2 + (k - 1) * 0.42, -0.05)
				up, _ = sk.at(min(1, u + 0.03), math.pi / 2)
				d = (n + V(rnd(-0.18, 0.18), rnd(0.0, 0.35), rnd(-0.1, 0.2))).normalized()
				L = s * (1.0 if k == 1 else 0.62) * rnd(0.85, 1.15)
				r = L * 0.23
				s_ = d.orthogonal().normalized()
				t_ = d.cross(s_)
				ph = rnd(0, 6)
				rows = [[q + d * L * hh + (s_ * math.cos(ph + j * math.pi / 3) + t_ * math.sin(ph + j * math.pi / 3)) * r * w for j in range(6)] for hh, w in ((0.0, 0.8), (0.62, 1.0), (1.0, 0.04))]
				c0, c1 = mats[1]
				lay(p, mats[0], rows, wrap=True, smooth=False, out=lambda w, q=q, d=d: w - q - d * (w - q).dot(d), crisp=lambda a, b, c0=c0, c1=c1: shade((c0 if a == 0 else c1), 0.8, 1.2))
	AMB = ("crys_amber", ((0.72, 0.27, 0.030), (0.95, 0.55, 0.12)))
	DRK = ("crys_night", ((0.075, 0.030, 0.125), (0.23, 0.10, 0.36)))
	for nm, par, sk, us, s0, s1 in (("n", b, neck, [0.24 + 0.075 * i for i in range(9)], 0.85, 0.48), ("h", "hump1", hump, [0.24 + 0.075 * i for i in range(8)], 0.62, 0.55), ("k", "hump2", hump2, [0.27 + 0.09 * i for i in range(6)], 0.46, 0.40)):
		part("amber_" + nm, par, (0, 0, 0) if False else sk.at(0.5, 0)[0])
		part("night_" + nm, par, sk.at(0.5, 0)[0])
		kit.R.seed(12)
		spines("amber_" + nm, sk, us, s0, s1, AMB)
		kit.R.seed(12)
		spines("night_" + nm, sk, us, s0, s1, DRK, 1.12)
	# wrecks she has swum through: masts, yards and what is left of the sails
	def mast(p, a, d, L, sail, lamp=None, seed=1):
		a, d = V(a), V(d).normalized()
		tube(p, "timber_dark", [a - d * 0.35, a + d * L * 0.5, a + d * L], [0.095, 0.075, 0.045], n=7)
		for t in (0.12, 0.62):
			lashing(p, a + d * L * t, d, 0.085, 4, 0.020)
		yd = V(0, 1, 0.25).normalized()
		y0 = a + d * L * 0.92
		tube(p, "timber_dark", [y0 - yd * 0.35, y0 + yd * sail], [0.045, 0.030], n=6)
		def cloth(u, v):
			rag = 0.35 * noise.noise(V(u * 6, seed, 3)) + (0.18 if int(u * 11) % 2 else 0)
			return y0 + yd * (sail * 0.95 * u) - d * (v * L * 0.62 * (1 - 0.35 * u) - (rag * L * 0.5 if v > 0.999 else 0)) + V(0.10 * math.sin(u * 5 + v * 3), 0.10 * v, 0)
		hanging(p, "cloth_skin", cloth, 14, 8, lambda u, v, q: mix((0.42, 0.35, 0.26), (0.66, 0.57, 0.43), 0.5 + 0.5 * math.sin(u * 13 + v * 4)), out=lambda q: V(1 if d.x >= 0 else -1, 0, 0.1), holes=())
		rope(p, [y0 + yd * sail, a + yd * 0.9], 0.016)
		if lamp:
			q = y0 + yd * sail
			chain(p, [q, q - V(0, 0, 0.18)], 0.045, 0.013, "brass_dull")
			rusty(p, q - V(0, 0, 0.17), 1.5)
	mast(b, (0.42, 1.25, 1.75), (0.70, 0.35, 0.95), 1.75, 1.45, True, 1)
	mast(b, (-0.42, 0.70, 2.55), (-0.62, 0.45, 0.95), 1.55, 1.30, True, 4)
	mast(b, (0.36, -0.10, 3.25), (0.62, 0.50, 0.85), 1.15, 1.05, False, 6)
	mast("hump1", (0.50, 4.25, 1.55), (0.55, 0.45, 0.95), 1.25, 1.10, True, 9)
	mast("hump1", (-0.48, 3.70, 1.20), (-0.60, 0.40, 0.90), 1.05, 0.95, False, 11)
	mast("hump2", (0.32, 7.55, 1.05), (0.45, 0.50, 0.90), 0.95, 0.85, False, 13)
	for sk, p, us in ((neck, b, (0.30, 0.44, 0.58)), (hump, "hump1", (0.36, 0.62))):
		for u in us:
			for sx in (-1, 1):
				pts = [sk.at(u + 0.02 * k, math.pi / 2 + sx * (0.45 + 0.42 * k), 0.06)[0] for k in range(4)]
				ns = [sk.at(u + 0.02 * k, math.pi / 2 + sx * (0.45 + 0.42 * k))[1] for k in range(4)]
				slab(p, "timber_dark", pts, ns, [0.22, 0.20, 0.17, 0.08], 0.07, 0.05, rnd(0.8, 1.2))
	for sk, p, u, a in ((neck, b, 0.36, 2.6), (neck, b, 0.62, 0.7), (hump, "hump1", 0.45, 2.5), (hump2, "hump2", 0.4, 0.8)):
		q, n = sk.at(u, a)
		barn_patch(p, Dome(q - n * 0.30, (0.32, 0.32, 0.32)), n, 7, 0.085, 0.45)
	# what has hold of her: a net of violet light, in three pieces
	def net(p, sk, u0, u1, nu, na, r):
		for i in range(nu + 1):
			u = u0 + (u1 - u0) * i / nu
			tube(p, "net_dark", [sk.at(u + 0.012 * math.sin(k * 1.9 + i), k * math.tau / 22, 0.10)[0] for k in range(23)], r, n=5)
		for s in (-1, 1):
			for j in range(na):
				pts = [sk.at(u0 + (u1 - u0) * k / 14, j * math.tau / na + s * k / 14 * 2.2, 0.095)[0] for k in range(15)]
				tube(p, "net_dark", pts, r * 0.8, n=4)
		for j in range(6):
			q, n = sk.at(u0 + (u1 - u0) * rnd(0.1, 0.9), rnd(0, 6.28), 0.09)
			for k in range(3):
				d = (n + V(rnd(-0.5, 0.5), rnd(-0.5, 0.5), rnd(-0.3, 0.6))).normalized()
				tusk(p, [q, q + d * 0.18, q + d * rnd(0.28, 0.42)], 0.075, "crys_dark", "crys_violet", 0.55, 5)
	part("net3", b, neck.at(0.35, 0)[0])
	net("net3", neck, 0.22, 0.46, 3, 6, 0.032)
	part("net2", b, neck.at(0.7, 0)[0])
	net("net2", neck, 0.56, 0.84, 3, 5, 0.030)
	part("net1", "hump1", hump.at(0.5, 0)[0])
	net("net1", hump, 0.28, 0.70, 4, 6, 0.032)
	part("muzzle", h, (0, -2.9, 3.4))
	for y, r, z in ((-2.80, 0.42, 3.55), (-3.15, 0.30, 3.40)):
		tube("muzzle", "net_dark", [V(math.cos(k * math.tau / 18) * r, y - 0.10 * math.sin(k * math.tau / 18), z + math.sin(k * math.tau / 18) * r * 0.78) for k in range(19)], 0.032, n=5)
	for sx in (-1, 1):
		tube("muzzle", "net_dark", [V(sx * 0.41, -2.80, 3.58), V(sx * 0.46, -2.2, 3.70), V(sx * 0.38, -1.7, 3.95)], 0.030, n=5)
	marker("lamp", tuple(lc + V(0, 0, 0.62)), h)
	build_objects()
	def go(k, st=1.0):
		return {b: lambda ph: ((0, 0, S(ph, 0.14 * k)), (S(ph, 4.0 * k), S(ph, 3.0 * k, 0.2), S(ph, 6.0 * k, 0.1)), None), h: lambda ph: (None, (S(ph, 5 * k, 0.25), 0, S(ph, 12 * k, 0.3)), None), "jaw": lambda ph: (None, (3 + S(ph, 3), 0, 0), None),
			"hump1": lambda ph: ((S(ph, 0.10 * k, 0.3), 0, S(ph, 0.28 * k, -0.2)), (S(ph, 5 * k, -0.1), 0, 0), None), "hump2": lambda ph: ((S(ph, 0.14 * k, 0.1), 0, S(ph, 0.30 * k, -0.42)), (S(ph, 6 * k, -0.35), 0, 0), None), "tail": lambda ph: ((0, 0, S(ph, 0.2 * k, -0.6)), (S(ph, 10 * k, -0.5), 0, S(ph, 22 * k, -0.6)), None)}
	roar = go(0.5)
	e_ = lambda ph: math.sin(math.pi * min(1.0, ph * 1.05)) ** 0.7
	roar[b] = lambda ph: ((0, 0.35 * e_(ph), 0.45 * e_(ph)), (-14 * e_(ph), 0, 0), None)
	roar[h] = lambda ph: (None, (-24 * e_(ph) + 1.5 * S(ph * 9), 0, 16 * S(ph) * e_(ph)), None)
	roar["jaw"] = lambda ph: (None, (30 * e_(ph), 0, 0), None)
	lash = go(0.6)
	lash["tail"] = lambda ph: ((0, 0, 1.2 * e_(ph)), (-50 * S(ph) * e_(ph), 0, 0), None)
	lash[h] = lambda ph: (None, (26 * S(ph), 0, 20 * S(ph, 1, 0.2)), None)
	bow = go(0.4)
	bow[b] = lambda ph: ((0, -0.20 * e_(ph), -0.35 * e_(ph)), (12 * e_(ph), 0, 0), None)
	bow[h] = lambda ph: (None, (18 * e_(ph), 0, 0), None)
	anims({"walk": (72, go(1.0)), "swim": (72, go(1.0)), "idle": (96, go(0.7)), "roar": (50, roar), "lash": (34, lash), "bow": (80, bow)}, n=18)
	export("serpent", ao_dist=0.6)


# ------------------------------------------------------------------ the False Light
def shelf(p, c, n, r, col):
	"""a plate of shelf coral growing out of a surface"""
	c, n = V(c), V(n).normalized()
	s = V(0, 0, 1).cross(n)
	s = s.normalized() if s.length > 0.1 else V(1, 0, 0)
	o = V(n.x, n.y, 0.12).normalized()
	m = 9
	for k in range(2):
		rr = r * (1.0 - 0.28 * k)
		z = V(0, 0, 0.10 * r * 3 * k)
		rim = [c + z + (s * math.cos(math.pi * i / m) * rr * 1.1 + o * math.sin(math.pi * i / m) * rr) + V(0, 0, 0.05 * math.sin(i * 2.1)) for i in range(m + 1)]
		th = V(0, 0, r * 0.13)
		cc = c + z - o * 0.1
		lay(p, "coral_skin", [[cc] * (m + 1), rim], [[tuple(x * 0.55 for x in col)] * (m + 1), [tuple(min(1, x * 1.35) for x in col)] * (m + 1)], out=lambda q: V(0, 0, 1))
		lay(p, "coral_skin", [rim, [q - th for q in rim], [cc - th] * (m + 1)], [[tuple(min(1, x * 1.5) for x in col)] * (m + 1), [tuple(x * 0.8 for x in col)] * (m + 1), [tuple(x * 0.4 for x in col)] * (m + 1)], out=lambda q, cc=cc: (q - cc) * 0.6 + V(0, 0, -0.4))


def branch_coral(p, c, n, h, col, seed=0):
	"""a bush of branching coral"""
	R2 = random.Random(seed)
	def grow(a, d, L, r, k):
		e = a + d * L
		dye(tube(p, "coral_skin", [a, a.lerp(e, 0.5) + V(R2.uniform(-1, 1), R2.uniform(-1, 1), 0) * L * 0.08, e], [r, r * 0.85, r * 0.72], n=6), tuple(min(1, x * R2.uniform(0.85, 1.15) * (1 + 0.14 * (2 - k))) for x in col))
		if k == 0:
			dye(sphere(p, "coral_skin", r * 0.86, e, seg=7, rings=5), tuple(min(1, x * 1.6) for x in col))
			return
		for _ in range(2 + (k > 1)):
			nd = (d + V(R2.uniform(-0.75, 0.75), R2.uniform(-0.75, 0.75), R2.uniform(-0.1, 0.5))).normalized()
			grow(e, nd, L * R2.uniform(0.62, 0.85), r * 0.72, k - 1)
	for _ in range(3):
		d = (V(n).normalized() + V(R2.uniform(-0.5, 0.5), R2.uniform(-0.5, 0.5), 0.35)).normalized()
		grow(V(c), d, h * 0.36, h * 0.075, 2)


def falselight():
	reset(1310)
	kit.R.seed(7)
	part("root")
	b = "body"
	z = 1.55
	part(b, "root", (0, 0, z))
	BL, BL2 = (0.110, 0.095, 0.150), (0.215, 0.165, 0.245)
	bd = Skin([(0, -1.55, z - 0.10, 0.50, 0.22, 0.30), (0, -1.30, z, 1.20, 0.42, 0.42), (0, -0.60, z + 0.05, 1.70, 0.62, 0.52), (0, 0.30, z + 0.05, 1.75, 0.70, 0.52), (0, 1.10, z, 1.35, 0.55, 0.42), (0, 1.55, z - 0.05, 0.60, 0.26, 0.24)], fine=150, bump=lambda u, a, q: 0.05 * noise.noise(q * 2.4))
	bd.lay(b, "shell_skin", lambda q, u, a, n: mix(mix(BL, BL2, 0.5 + fbm(q, 1.4) * 1.3), (0.36, 0.30, 0.27), step(-0.3, -0.8, math.sin(a)) * 0.7), 34, 40, caps=True)
	# the heart of it: dark crystal, bare when everything else has gone
	part("heart", b, (0, 0.1, z + 0.6))
	kit.R.seed(9)
	for k in range(17):
		a, r = k * 2.4, 0.62 * math.sqrt(k / 17)
		c = V(math.cos(a) * r, 0.10 + math.sin(a) * r, z + 0.50)
		d = V(math.cos(a) * r * 0.85, math.sin(a) * r * 0.85, 1.0).normalized()
		L = (1.55 - 0.95 * r / 0.62) * rnd(0.8, 1.15)
		w = 0.22 * rnd(0.8, 1.2)
		s = d.orthogonal().normalized()
		t = d.cross(s)
		rows = [[c + d * L * hh + (s * math.cos(j * math.pi / 3 + k) + t * math.sin(j * math.pi / 3 + k)) * w * ww for j in range(6)] for hh, ww in ((0, 0.85), (0.68, 1.0), (1.0, 0.05))]
		lay("heart", "crys_night", rows, wrap=True, smooth=False, out=lambda q, c=c, d=d: q - c - d * (q - c).dot(d), crisp=lambda i, j: shade(((0.095, 0.035, 0.160) if i == 0 else (0.30, 0.13, 0.48)), 0.75, 1.3))
	for k in range(7):
		a = 0.4 + k * 0.9
		gash(b, bd.at, [(0.35 + 0.05 * (k % 3), a), (0.44 + 0.05 * (k % 3), a + 0.12), (0.53 + 0.05 * (k % 3), a - 0.04), (0.62 + 0.05 * (k % 3), a + 0.10)], 0.12, 0.012, forks=2, seed=k)
	# face: a row of small lights under a stone lip, and a mouth like a sea wall
	for k in range(6):
		x = (k - 2.5) * 0.30
		e = V(x, -1.66 + 0.05 * abs(k - 2.5) ** 1.5, z + 0.30 - 0.02 * abs(k - 2.5))
		sphere(b, "ink", 1.0, e + V(0, 0.03, 0), scale=(0.135, 0.12, 0.110), seg=10, rings=7)
		sphere(b, "eye", 1.0, e + V(0, -0.045, 0), scale=(0.090, 0.07, 0.065), seg=10, rings=6)
	for k in range(9):
		x = (k - 4) * 0.235
		for m, (zz, hh) in enumerate(((z - 0.02, 0.24), (z - 0.27, 0.22))):
			c = V(x + 0.10 * (m % 2), -1.62 + 0.045 * abs(k - 4) ** 1.4 + 0.05 * m, zz)
			dye(box(b, "shell_skin", (0.215, 0.20, hh), c, (rnd(-5, 5), rnd(-4, 4), -7 * (k - 4)), bevel=0.05), shade((0.34, 0.29, 0.25), 0.8, 1.2))
	for sx in (-1, 1):
		tusk(b, bez(V(sx * 0.62, -1.62, z - 0.10), V(sx * 0.75, -2.15, z - 0.15), V(sx * 0.35, -2.25, z - 0.45), 7), 0.13, "shell_rust", "shell_tip", 0.55, 7)
	# claws and legs
	pincer("clawL", b, (-1.15, -1.15, z), (-1.95, -2.05, z - 0.15), -1, 1.95, 8, -10, ("shell_reef", "shell_reef2"), None, 6, 12, 12, "vein_dim")
	pincer("clawR", b, (1.15, -1.15, z), (1.90, -2.00, z - 0.10), 1, 1.65, -8, -8, ("shell_reef", "shell_reef2"), None, 6, 11, 12, "vein_dim")
	barn_patch("clawL", Dome((-2.05, -2.55, z), (0.70, 0.80, 0.50)), (-0.6, 0.2, 1), 9, 0.12, 0.4)
	st = V(1.98, -2.72, z + 0.42)
	for k in range(5):
		a = k * math.tau / 5 + 0.3
		dye(tube("clawR", "coral_skin", [st, st + V(math.cos(a) * 0.18, math.sin(a) * 0.18, 0.0), st + V(math.cos(a) * 0.33, math.sin(a) * 0.33, -0.05)], [0.095, 0.070, 0.025], n=6), (0.62, 0.21, 0.07))
	legs = []
	for sx in (-1, 1):
		for k, (y, ang, R_) in enumerate(((-0.70, -34, 2.05), (-0.05, -8, 2.25), (0.60, 18, 2.20), (1.10, 44, 1.95))):
			nm = "leg%d%s" % (k, "L" if sx < 0 else "R")
			o = leg(nm, b, (sx * 1.35, y, z - 0.12), sx, ang, R_, 0.205, 0.80, ("shell_reef", "shell_reef2"))
			legs.append((nm, sx, o))
	# coat 3: the shell, with a reef growing on it
	part("coat3", b, (0, 0.1, z + 0.4))
	c3 = "coat3"
	sh = Skin([(0, -1.52, z + 0.44, 0.60, 0.14, 0.05), (0, -1.34, z + 0.50, 1.45, 0.28, 0.08), (0, -0.80, z + 0.50, 2.05, 0.62, 0.10), (0, 0.25, z + 0.50, 2.15, 0.80, 0.10), (0, 1.20, z + 0.42, 1.75, 0.58, 0.10), (0, 1.80, z + 0.30, 0.75, 0.20, 0.06)], fine=150)
	RF = lambda q, u, a, n: mix(mix((0.055, 0.150, 0.165), (0.120, 0.265, 0.265), 0.5 + fbm(q, 1.3) * 1.5), (0.42, 0.245, 0.095), step(0.16, 0.40, fbm(q, 1.9, 5)) * 0.8)
	sh.lay(c3, "shell_skin", lambda q, u, a, n: tuple(x * 0.35 for x in RF(q, u, a, n)), 26, 34, caps=True)
	plates(c3, sh.at, 0.02, 0.98, 7, 9, RF, 0.02, math.pi - 0.02, th=0.13, gap=0.06, jit=0.30, rim=1.7)
	kit.R.seed(15)
	CC = [(0.62, 0.150, 0.085), (0.68, 0.30, 0.080), (0.42, 0.16, 0.36), (0.66, 0.47, 0.20)]
	for k in range(24):
		a = 0.30 + 2.55 * ((k * 0.618) % 1.0)
		u = 0.16 + 0.70 * ((k * 0.381 + 0.13) % 1.0)
		q, n = sh.at(u, a, 0.02)
		if math.hypot(q.x, q.y - 0.1) < 0.80:
			continue
		if k % 3 == 0:
			branch_coral(c3, q, n, rnd(0.75, 1.1), CC[k % 4], k)
		elif k % 3 == 1:
			shelf(c3, q, n, rnd(0.38, 0.60), CC[(k + 1) % 4])
		else:
			barn_patch(c3, Dome(q - n * 0.4, (0.44, 0.44, 0.44)), n, 7, 0.13, 0.5)
	for sx in (-1, 1):
		for y in (-1.2, -0.3, 0.8):
			q, n = sh.at(sh.where(y), 0.12 if sx > 0 else math.pi - 0.12, 0.02)
			weed(c3, q, 0.95, 4, (sx * 0.10, -0.05, 0), 0.10)
			shelf(c3, q + V(0, 0.35, 0.05), V(sx, 0, 0.2), 0.40, CC[3])
	for k in range(4):
		q, n = sh.at(0.30 + 0.12 * k, 2.2 - 0.35 * k, 0.05)
		torus(c3, "brass_dull", 0.13, 0.035, q + n * 0.05, rot=rot_to(n.cross(V(1, 0.2, 0))), seg=16, segr=6)
	# coat 2: the tower, whitewashed once
	part("coat2", b, (0, 0.10, z + 1.2))
	t2 = "coat2"
	tc = V(0, 0.10, z + 1.02)
	N, rows = 14, 9
	for j in range(rows):
		r0, r1 = 0.86 - 0.036 * j, 0.86 - 0.036 * (j + 1)
		for i in range(N):
			a0 = (i + 0.5 * (j % 2)) * math.tau / N
			am = a0 + math.pi / N
			q = tc + V(math.cos(am) * (r0 + r1) / 2, math.sin(am) * (r0 + r1) / 2, 0.215 * (j + 0.5))
			if noise.noise(V(math.cos(am) * 2, math.sin(am) * 2, j * 0.5)) > 0.40:
				continue
			red = j in (2, 3, 6, 7)
			dye(box(t2, "tile_skin", (math.tau * r0 / N * 0.965, 0.24, 0.206), q, (0, 0, math.degrees(am) + 90), bevel=0.028), shade(((0.34, 0.060, 0.050) if red else (0.60, 0.55, 0.47)), 0.80, 1.12))
	cyl(t2, "coal", 0.66, 0.215 * rows, tc, r2=0.42, n=20)
	kit.R.seed(4)
	for a, z0 in ((-1.2, 0.3), (-2.1, 0.9), (0.3, 0.6), (-0.4, 1.2)):
		at = lambda u, v, l=0.0, a=a: (tc + V(math.cos(a + v) * (0.97 - 0.036 * u / 0.215 + l), math.sin(a + v) * (0.97 - 0.036 * u / 0.215 + l), u), V(math.cos(a + v), math.sin(a + v), 0))
		gash(t2, at, [(z0, 0.0), (z0 + 0.22, 0.12), (z0 + 0.44, -0.03), (z0 + 0.66, 0.10)], 0.075, 0.005, forks=2, seed=int(z0 * 10))
	dr = tc + V(0.10, -0.90, 0.36)
	box(t2, "timber_dark", (0.40, 0.10, 0.62), dr, (4, 0, 6), bevel=0.02)
	cyl(t2, "timber_dark", 0.20, 0.10, dr + V(0, 0.05, 0.31), n=14, rot=(90, 0, 0))
	for z_ in (-0.15, 0.18):
		box(t2, "rust", (0.42, 0.13, 0.05), dr + V(0, 0, z_), (4, 0, 6), bevel=0.01)
	for a, z_ in ((-1.05, 1.15), (-2.2, 0.75), (-0.2, 0.75)):
		q = tc + V(math.cos(a) * 0.86, math.sin(a) * 0.86, z_)
		box(t2, "black", (0.20, 0.12, 0.28), q, (0, 0, math.degrees(a) + 90), bevel=0.01)
	branch_coral(t2, tc + V(-0.75, -0.35, 0.05), (-0.6, -0.5, 0.6), 0.75, CC[0], 31)
	barn_patch(t2, Dome(tc + V(0.2, 0.0, 0.2), (0.85, 0.85, 0.5)), (0.8, -0.5, 0.2), 8, 0.11, 0.35)
	# coat 1: the lantern room, and a light in it that never flickers
	part("coat1", b, (0, 0.10, z + 3.0))
	t1 = "coat1"
	gc = tc + V(0, 0, 0.215 * rows)
	lathe(t1, "brass_dull", [(0.0, -0.03), (0.62, -0.03), (0.82, 0.10), (0.84, 0.18), (0.50, 0.20), (0.0, 0.20)], gc, n=16, smooth=False, tint=0.9)
	for k in range(14):
		a = k * math.tau / 14
		if k in (3, 9):
			continue
		tube(t1, "brass_dull", [gc + around(0.78, a, 0.17), gc + around(0.79, a, 0.48)], 0.022, n=5)
	tube(t1, "brass_dull", [gc + around(0.79, k * math.tau / 28, 0.48 - (0.10 if k in (6, 18) else 0)) for k in range(29)], 0.028, n=5)
	part("falselamp", t1, gc + V(0, 0, 0.6))
	lathe("falselamp", "glass_false", [(0.38, 0.20), (0.42, 0.32), (0.42, 0.90), (0.38, 1.02)], gc, n=12)
	for k in range(8):
		a = k * math.pi / 4 + 0.2
		tube(t1, "brass_dull", [gc + around(0.44, a, 0.18), gc + around(0.44, a, 1.04)], 0.032, n=5)
	torus(t1, "brass_dull", 0.44, 0.030, gc + V(0, 0, 0.60), seg=22, segr=5)
	lathe(t1, "roof_verdigris", [(0.60, 1.00), (0.62, 1.05), (0.46, 1.26), (0.22, 1.42), (0.10, 1.46), (0.09, 1.56), (0.15, 1.64), (0.07, 1.72), (0.0, 1.90)], gc, n=14, smooth=False)
	tube(t1, "iron", [gc + V(0.40, 0.2, 1.15), gc + V(0.46, 0.22, 1.95)], 0.022, n=5)
	streamer(t1, gc + V(0.46, 0.22, 1.88), (1, 0.2, -0.1), 0.75, 0.20, ((0.42, 0.13, 0.05), (0.62, 0.24, 0.08)), 9, 0.10, 1.0, "cloth_skin", (0, 0, 1), True, 0.2)
	marker("lamp", tuple(gc + V(0, 0, 0.6)), t1)
	build_objects()
	sp = crab_walk_spec(legs, [("clawL", -1), ("clawR", 1)], bob=0.09, step=13, lift=16)
	for nm_ in ("walk", "idle"):
		fr, d = sp[nm_]
		k = 1.0 if nm_ == "walk" else 0.5
		d["coat1"] = lambda ph, k=k: (None, (S(ph * 2, 0.8 * k), S(ph, 1.2 * k), 0), None)
		sp[nm_] = (int(fr * 1.7), d)
	e_ = lambda ph: math.sin(math.pi * min(1.0, ph * 1.02)) ** 0.8
	hold = dict(sp["idle"][1])
	slam = dict(hold)
	slam[b] = lambda ph: ((0, 0.25 * e_(min(1, ph * 1.6)), 0.35 * S(min(ph * 1.7, 1.0) * 0.5)), (-13 * S(min(ph * 1.7, 1.0) * 0.5), 0, 0), None)
	slam["clawL"] = lambda ph: (None, (-62 * S(min(ph * 1.7, 1.0) * 0.5), 0, 0), None)
	slam["clawR"] = lambda ph: (None, (-62 * S(min(ph * 1.7, 1.0) * 0.5), 0, 0), None)
	call = dict(hold)
	call[b] = lambda ph: ((0, 0, 0.30 * e_(ph)), (0, 0, 10 * S(ph) * e_(ph)), None)
	call["clawL"] = lambda ph: (None, (-20 * e_(ph), 0, 26 * e_(ph)), None)
	call["clawR"] = lambda ph: (None, (-20 * e_(ph), 0, -26 * e_(ph)), None)
	sp["slam"] = (46, slam)
	sp["call"] = (66, call)
	anims(sp, n=16)
	export("falselight", ao_dist=0.6)


kit.PAL.update({
	"serp_skin": ((0.05, 0.24, 0.25), 0.42, 0.0, None, 0, 0.0), "fin_skin": ((0.25, 0.55, 0.58), 0.45, 0.0, None, 0, 0.0),
	"shell_sea": ((0.045, 0.235, 0.250), 0.60, 0.0, None, 0, 0.0), "shell_goldtip": ((0.62, 0.42, 0.14), 0.55, 0.0, None, 0, 0.0), "eye_sea": ((0.35, 0.95, 0.90), 0.30, 0.0, (0.30, 0.95, 0.88), 1.3, 0.0),
	"crys_amber": ((0.92, 0.48, 0.09), 0.15, 0.0, (1.0, 0.42, 0.05), 0.55, 0.0), "crys_night": ((0.22, 0.10, 0.34), 0.15, 0.10, (0.20, 0.06, 0.42), 0.30, 0.0),
	"crys_dark": ((0.095, 0.040, 0.150), 0.20, 0.10, None, 0, 0.0), "crys_violet": ((0.42, 0.18, 0.70), 0.18, 0.0, (0.45, 0.15, 0.95), 0.8, 0.0),
	"net_dark": ((0.34, 0.13, 0.60), 0.40, 0.0, (0.48, 0.16, 0.98), 1.1, 0.0),
	"ink": ((0.035, 0.022, 0.045), 0.60, 0.0, None, 0, 0.0), "vein_dim": ((0.30, 0.11, 0.52), 0.40, 0.0, (0.48, 0.16, 0.98), 0.95, 0.0),
	"shell_reef": ((0.075, 0.185, 0.200), 0.65, 0.0, None, 0, 0.0), "shell_reef2": ((0.135, 0.285, 0.285), 0.65, 0.0, None, 0, 0.0),
	"coral_skin": ((0.6, 0.25, 0.1), 0.85, 0.0, None, 0, 0.0), "tile_skin": ((0.5, 0.4, 0.3), 0.92, 0.0, None, 0, 0.0), "glass_false": ((0.95, 0.62, 0.26), 0.20, 0.0, (1.0, 0.56, 0.18), 1.5, 0.0), "roof_verdigris": ((0.115, 0.285, 0.250), 0.62, 0.20, None, 0, 0.0),
	"cloth_skin": ((0.40, 0.40, 0.42), 0.90, 0.0, None, 0, 0.0),
})
ALL = {"serpent": serpent, "falselight": falselight}
if __name__ == "__main__":
	which = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["all"]
	for k, fn in ALL.items():
		if "all" in which or k in which:
			fn()
