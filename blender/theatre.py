"""The Theatre: the puppeteer in the red curtains, and the crab that got off its strings. Front = -Y."""
from kit import *
import kit
from critter import *
from skin import *
from towers import beam, bolt

RED, RED2, WINE = (0.360, 0.028, 0.050), (0.215, 0.012, 0.035), (0.110, 0.008, 0.022)
GOLD, GOLD2 = (0.62, 0.42, 0.13), (0.40, 0.25, 0.07)
SKINP, SKINP2, PALEP = (0.215, 0.080, 0.190), (0.330, 0.130, 0.255), (0.560, 0.400, 0.510)


def octo(q, u, a, n):
	k = 0.5 + fbm(q, 2.6) * 1.2
	c = mix(SKINP, SKINP2, k)
	c = mix(c, (0.36, 0.09, 0.10), step(0.15, 0.5, fbm(q, 1.7, 6.0) + 0.1) * 0.5)
	return c


def velvet(u, v, q, folds, edge=0.90, hot=1.0):
	k = 0.5 + 0.5 * math.sin(u * folds * math.tau)
	c = mix(RED2, RED, k * hot)
	c = mix(c, (0.46, 0.055, 0.060), step(0.75, 1.0, k) * 0.5)
	if v > edge:
		c = mix(GOLD2, GOLD, 0.35 + 0.65 * k)
	return c


def puppet(name, parent, c, s, pivot):
	"""a little wooden crab on five strings"""
	part(name, parent, pivot)
	c = V(c)
	d = Dome(c, (0.30 * s, 0.24 * s, 0.13 * s))
	cream = lambda q: mix((0.47, 0.35, 0.23), (0.62, 0.49, 0.34), rnd(0, 1))
	g = [[d.u(V(math.cos(j * math.tau / 10) * math.cos(i * 0.52 - 0.52), math.sin(j * math.tau / 10) * math.cos(i * 0.52 - 0.52), math.sin(i * 0.52 - 0.52))) for j in range(10)] for i in range(5)]
	lay(name, "wood_skin", g, wrap=True, smooth=False, out=lambda q: q - c, crisp=lambda i, j: (0.40, 0.045, 0.05) if i >= 3 and j in (6, 7, 8) else cream(None))
	lay(name, "wood_skin", [g[4], [d.u((0, 0, 1))] * 10], wrap=True, smooth=False, out=lambda q: q - c, crisp=lambda i, j: (0.42, 0.05, 0.055))
	for sx in (-1, 1):
		for k in range(3):
			a = math.radians(-20 + 34 * k)
			o = V(sx * math.cos(a), math.sin(a), 0)
			h = c + V(o.x * 0.26 * s, o.y * 0.20 * s, -0.02 * s)
			kn, ft = h + o * 0.24 * s + V(0, 0, 0.03 * s), h + o * 0.36 * s - V(0, 0, 0.26 * s)
			beam(name, h, kn, 0.075 * s, 0.075 * s, "wood_pale")
			sphere(name, "brass_old", 0.045 * s, kn, seg=7, rings=5)
			tube(name, "wood_pale", [kn, kn.lerp(ft, 0.5), ft], [0.048 * s, 0.038 * s, 0.006 * s], n=4, smooth=False)
		w = c + V(sx * 0.17 * s, -0.28 * s, -0.08 * s)
		beam(name, c + V(sx * 0.16 * s, -0.16 * s, -0.02 * s), w, 0.07 * s, 0.07 * s, "wood_pale")
		for dz, dx in ((0.05, 0.055), (-0.03, -0.055)):
			tube(name, "wood_pale", [w, w + V(sx * dx * s * 1.6, -0.12 * s, dz * s), w + V(sx * dx * s * 0.6, -0.26 * s, dz * s * 0.3)], [0.065 * s, 0.062 * s, 0.008 * s], n=5, smooth=False)
	return c


def puppeteer():
	reset(850)
	part("root")
	b = "body"
	part(b, "root", (0, 0, 1.0))
	part("head", b, (0, 0.05, 2.35))
	part("hood", "head", (0, 0.10, 3.10))
	h = "head"
	outw = lambda q: V(q.x, q.y * 1.3, 0.25)
	# the robe: a long skirt, and two shorter layers over it, all from the same old curtain
	def skirt(r0, z0, r1, z1, folds, deep, sy=0.82, a0=-90.0, a1=270.0, ph=0.0, belly=0.12):
		def f(u, v):
			a = math.radians(a0 + (a1 - a0) * u)
			w = math.sin(u * folds * math.tau + ph)
			r = r0 + (r1 - r0) * v ** 0.80 + belly * math.sin(math.pi * v) + w * deep * v ** 0.8
			z = z0 + (z1 - z0) * v + 0.10 * abs(w) * v ** 2 * (1 if folds else 0) + 0.05 * noise.noise(V(math.cos(a) * 2, math.sin(a) * 2, z0)) * v
			return V(math.cos(a) * r, math.sin(a) * r * sy, z)
		return f
	for r0, z0, r1, z1, folds, deep, ph, hl in ((0.75, 2.30, 1.72, 0.16, 12, 0.11, 0.0, ((0.13, 0.70, 0.013, 0.09), (0.62, 0.62, 0.012, 0.10), (0.86, 0.74, 0.012, 0.08))), (0.62, 2.45, 1.62, 1.12, 10, 0.10, 1.1, ((0.09, 0.62, 0.012, 0.11), (0.70, 0.6, 0.014, 0.12))), (0.45, 2.62, 1.24, 1.78, 8, 0.08, 2.2, ())):
		hanging(b, "cloth_skin", skirt(r0, z0, r1, z1, folds, deep, ph=ph), 120, 12, lambda u, v, q, fo=folds, ph=ph: velvet(u + ph / fo / math.tau, v, q, fo), WINE, 0.13, out=outw, holes=hl)
	# a front panel, hanging loose, with gold curls worked on it
	def panel(u, v):
		x = (u - 0.5) * (0.86 + 0.16 * v)
		return V(x + 0.03 * math.sin(v * 5), -1.02 - 0.42 * v ** 0.75 + 0.05 * math.cos(u * 4 * math.tau), 1.72 - 1.58 * v + 0.10 * abs(u - 0.5) ** 1.5)
	hanging(b, "cloth_skin", panel, 28, 12, lambda u, v, q: GOLD if min(u, 1 - u) < 0.045 else velvet(u, v, q, 4), WINE, 0.14, out=lambda q: V(0, -1, 0.2))
	def curl(p, c, sx, s, n=V(0, -1, 0.15)):
		pts = [V(c) + V(sx * s * (0.02 * k + 0.16 * math.sin(k * 0.52) * (1 - k / 16)), 0, s * (0.05 * k * 0.5 + 0.16 * math.cos(k * 0.52) * (1 - k / 16))) for k in range(13)]
		tube(p, "cloth_gold", pts, [0.020 * s ** 0.5] * 12 + [0.004], n=4)
	for sx in (-1, 1):
		curl(b, (sx * 0.16, -1.47, 0.40), sx, 1.1)
	# the clasp: a shell on a gold plate, cords, and tassels
	cyl(b, "brass", 0.27, 0.07, (0, -1.12, 1.68), n=20, rot=(82, 0, 0), bevel=0.012)
	torus(b, "brass", 0.27, 0.035, (0, -1.15, 1.68), rot=(82, 0, 0), seg=24, segr=6)
	for k in range(7):
		a = math.radians(-66 + 22 * k)
		tube(b, "brass_old", [V(0, -1.19, 1.56), V(math.sin(a) * 0.20, -1.21, 1.58 + math.cos(a) * 0.23)], [0.018, 0.045], n=6)
	for sx in (-1, 1):
		pts = [V(sx * 0.10, -1.16, 1.60), V(sx * 0.32, -1.10, 1.52), V(sx * 0.46, -1.06, 1.62), V(sx * 0.40, -1.10, 1.74), V(sx * 0.30, -1.12, 1.68)]
		tube(b, "brass", [V(*q) for q in curve(pts, 14)], [0.035] * 12 + [0.028, 0.02, 0.012], n=6)
		rope(b, sag((sx * 0.20, -1.16, 1.84), (sx * 0.95, -0.72, 2.30), 0.16, 9), 0.034, "cloth_gold")
		rope(b, sag((sx * 0.14, -1.16, 1.90), (sx * 0.62, -0.72, 2.42), 0.10, 9), 0.030, "cloth_gold")
		for x, z in ((0.94, 1.62), (1.18, 1.72)):
			y = -math.sqrt(max(0.05, 1.5 - x * x)) * 0.82 - 0.10
			rope(b, [V(sx * x * 0.82, y * 0.8, 2.28), V(sx * x, y, z + 0.1)], 0.020, "cloth_gold")
			tassel(b, (sx * x, y, z + 0.1), 1.0)
	rope(b, [V(0, -1.20, 1.44), V(0, -1.28, 1.10)], 0.030, "cloth_gold")
	tassel(b, (0, -1.28, 1.12), 1.5)
	# its head, behind half a mask
	sk = Skin([(0, 0.50, 2.70, 0.30, 0.30, 0.30), (0, 0.30, 2.80, 0.52, 0.50, 0.46), (0, 0.0, 2.82, 0.60, 0.56, 0.52), (0, -0.42, 2.72, 0.54, 0.48, 0.44), (0, -0.74, 2.64, 0.40, 0.34, 0.30), (0, -0.86, 2.60, 0.18, 0.16, 0.14)], bump=lambda u, a, q: 0.020 * abs(noise.noise(q * 9)))
	sk.lay(h, "shell_skin", octo, 26, 28, caps=True)
	e = V(0.255, -0.735, 2.83)
	sphere(h, "ink", 1.0, e + V(0, 0.03, 0), scale=(0.155, 0.10, 0.105), seg=12, rings=8)
	sphere(h, "eye", 0.080, e + V(0.0, -0.035, -0.012), seg=12, rings=8)
	for z0, w, tl in ((0.085, 0.13, 1.0), (-0.075, 0.07, 0.8)):
		dye(slab(h, "shell_skin", [e + V(-0.20, -0.055, z0 - 0.075), e + V(-0.06, -0.085, z0 - 0.02), e + V(0.09, -0.065, z0 + 0.035), e + V(0.20, 0.03, z0 + 0.03)], (0.1, -1, 0.45 if z0 > 0 else -0.4), [0.05, w, w, 0.04], 0.055, 0.0, tl), (0.26, 0.10, 0.215))
	# the mask: sorrow, broken down the middle
	nu, nv = 26, 38
	def msk(i, j, back=0.0):
		x, z = -0.47 + 0.60 * i / nu, 2.34 + 0.98 * j / nv
		t = (z - 2.34) / 0.98
		w = 0.27 + 0.25 * math.sin(math.pi * min(1, 0.18 + t * 0.62)) ** 0.8
		x = max(x, -w)
		face = -0.66 + 0.95 * max(0, abs(x) - 0.02) ** 2 * 1.15 + 0.10 * (t - 0.5) ** 2
		nose = 0.115 * math.exp(-(x / 0.055) ** 2) * step(0.40, 0.50, t) * step(0.80, 0.55, t) * (1.35 - t)
		ex, ez = (x + 0.215) / 0.12, (t - 0.64 + 0.30 * (x + 0.215)) / 0.060
		socket = 0.05 * math.exp(-(ex * ex + ez * ez) * 0.5)
		brow = 0.045 * math.exp(-((t - 0.735 + 0.42 * (x + 0.20)) / 0.035) ** 2) * step(-0.44, -0.30, x)
		mo = 0.045 * math.exp(-((math.sqrt((x / 0.17) ** 2 + ((t - 0.205) / 0.115) ** 2) - 1) / 0.22) ** 2)
		return V(x, face - nose + socket - brow - mo + back - 0.42 + 0.46 * (t - 0.2), z + 0.0)
	def hole(i, j):
		q = msk(i, j)
		x, t = q.x + 0.011, (q.z - 2.34) / 0.98 + 0.013
		if x > 0.055 + 0.055 * noise.noise(V(j * 0.42, 3, 1)) + 0.05 * ((j * 7) % 3 - 1) * 0.5:
			return True
		if ((x + 0.215) / 0.095) ** 2 + ((t - 0.635 + 0.32 * (x + 0.215)) / 0.032) ** 2 < 1:
			return True
		if t > 0.115 + 2.4 * x * x and t < 0.285 - 6.0 * x * x:
			return True
		if t < 0.02 + 0.6 * x * x or t > 0.97 - 0.5 * (x + 0.1) ** 2:
			return True
		return False
	ivory = lambda i, j: tuple(x * (0.95 + 0.09 * noise.noise(V(i * 0.5, j * 0.5, 2))) for x in (0.80, 0.72, 0.60))
	lay(h, "wood_skin", [[msk(i, j) for i in range(nu + 1)] for j in range(nv + 1)], out=lambda c: V(0, -1, 0), crisp=lambda j, i: False if hole(i, j) else ivory(i, j))
	lay(h, "wood_skin", [[msk(i, j, 0.045) for i in range(nu + 1)] for j in range(nv + 1)], out=lambda c: V(0, 1, 0), crisp=lambda j, i: False if hole(i, j) else (0.34, 0.27, 0.20))
	sphere(h, "ink", 1.0, V(-0.10, -0.80, 2.66), scale=(0.36, 0.07, 0.40), rot=(-25, 0, 0), seg=14, rings=8, tint=0.35)
	M = lambda x, t, l=0.014: V(x, msk(int((x + 0.47) / 0.60 * nu), int(t * nv)).y - l, 2.34 + 0.98 * t)
	for pts in (((-0.40, 0.80), (-0.33, 0.87), (-0.25, 0.86), (-0.24, 0.80), (-0.29, 0.79)), ((-0.24, 0.86), (-0.14, 0.92), (-0.05, 0.89), (-0.05, 0.82), (-0.11, 0.81), (-0.12, 0.85)), ((-0.40, 0.72), (-0.44, 0.66), (-0.41, 0.60)), ((-0.38, 0.52), (-0.32, 0.47), (-0.27, 0.50), (-0.30, 0.54)), ((-0.02, 0.86), (0.03, 0.90))):
		cc = curve(pts, 12)
		tube(h, "brass", [M(*q) for q in cc], [0.011] * 12 + [0.004], n=4)
	# ear-like fins either side, edged with gold
	for sx in (-1, 1):
		f = Fin([(sx * 0.44, -0.36, 2.96), (sx * 0.78, -0.50, 2.86), (sx * 1.02, -0.52, 2.60)], [(sx * 0.42, -0.42, 2.44), (sx * 0.62, -0.60, 2.32), (sx * 0.86, -0.62, 2.28)], 0.09, up=(sx * 0.2, -1, 0.2), ragged=0.05, seed=sx + 4)
		f.lay(h, "shell_skin", lambda q, u, v, s: mix(octo(q, 0, 0, None), PALEP, step(0.35, 0.85, v) * 0.65), 16, 10)
		tube(h, "cloth_gold", [f.at(i / 14, 1.0)[0] for i in range(15)] + [f.at(1.0, 1 - i / 6)[0] for i in range(7)], 0.022, n=5)
	# what it eats with
	kit.R.seed(3)
	mouth = []
	for k in range(7):
		x = -0.36 + 0.12 * k
		L = (0.78, 1.0, 0.72, 1.12, 0.80, 1.05, 0.80)[k]
		cu = (-1, -1, -1, 0.4, 1, 1, 1)[k]
		pts = [V(x * 0.8, -0.66, 2.44), V(x * 1.2, -0.94, 2.34 - 0.16 * L), V(x * 1.35 + cu * 0.06, -1.08, 2.36 - 0.55 * L), V(x * 1.4 + cu * 0.02, -1.16, 2.34 - 0.90 * L), V(x * 1.4 + cu * 0.16, -1.22, 2.30 - 1.02 * L), V(x * 1.4 + cu * 0.26, -1.20, 2.36 - 0.94 * L), V(x * 1.4 + cu * 0.20, -1.18, 2.42 - 0.90 * L)]
		nm, on = tentacle("mouth%d" % k, h, pts, 0.105 if k % 2 else 0.085, octo, 2, suck=lambda t, cu=cu: (cu * 0.8, -0.6, -0.2), tip=0.10, nv=10, up=(0, 1, 0.1), two=False)
		mouth.append(nm)
		if k in (1, 3, 5):
			gash(nm[0], lambda u, a, l=0.0, on=on: on(u, a, l), [(0.14, -2.0), (0.24, -1.7), (0.34, -1.9), (0.44, -1.6)], 0.040, forks=1, seed=k)
	# the canopy over its head
	N = 96
	def hood(i, j, dz=0.0):
		a = i * math.tau / N - math.pi / 2
		t = j / 12
		c, s_ = math.cos(a), math.sin(a)
		w = math.sin(a * 9 + 0.6)
		rx, ry = 1.62 + 0.10 * w, (1.02 + 0.09 * w) * (1.0 - 0.52 * step(-0.10, -0.95, s_))
		front = step(0.75, 1.0, -s_)
		z = 3.86 - 0.62 * t ** 1.4 - 0.10 * t * math.cos(a * 2 + math.pi) + (0.22 * abs(c) ** 3 - 0.10) * math.sin(math.pi * t * 0.9) + 0.075 * w * t ** 2 + front * 0.17 * t ** 2 * step(0.35, 0.0, abs(c))
		return V(c * rx * t ** 0.86, s_ * ry * t ** 0.86 + 0.08, z + dz + 0.16 * step(-0.2, -0.9, s_) * t)
	def hc(i, j):
		w = 0.5 + 0.5 * math.sin((i * math.tau / N - math.pi / 2) * 9 + 0.6)
		if j >= 11:
			return mix(GOLD2, GOLD, 0.4 + 0.6 * w)
		return mix(mix(RED2, RED, 0.35 + 0.65 * w), SKINP2, step(0.55, 0.15, j / 12) * 0.55)
	G_ = [[hood(i, j) for i in range(N)] for j in range(13)]
	rips = {(44, 8), (45, 8), (44, 9), (45, 9), (44, 7), (70, 8), (70, 9), (71, 9), (71, 8), (70, 7), (26, 9), (27, 9), (26, 8)}
	lay("hood", "cloth_skin", G_, [[hc(i, j) for i in range(N)] for j in range(13)], wrap=True, out=lambda c: V(c.x * 0.2, c.y * 0.2, 1), crisp=lambda j, i: False if (i, j) in rips else None)
	lay("hood", "cloth_skin", [[q - V(0, 0, 0.03) for q in r_] for r_ in G_], wrap=True, out=lambda c: V(0, 0, -1), crisp=lambda j, i: False if (i, j) in rips else WINE)
	hem = G_[-1]
	M3 = 3
	top = [hem[i].lerp(hem[(i + 1) % N], k / M3) for i in range(N) for k in range(M3)]
	low = [q + V(q.x, q.y, 0).normalized() * 0.02 * (k % 2) - V(0, 0, 0.15 * (1 if k % 2 else 0.84)) for k, q in enumerate(top)]
	lay("hood", "cloth_skin", [top, low], wrap=True, smooth=False, out=lambda c: V(c.x, c.y, 0), crisp=lambda i, j: GOLD if j % 2 else GOLD2)
	lay("hood", "cloth_skin", [[q * 0.992 + V(0, 0, 0.03) for q in r_] for r_ in (top, low)], wrap=True, smooth=False, out=lambda c: -V(c.x, c.y, 0), crisp=lambda i, j: GOLD2)
	tube("hood", "cloth_gold", hem + hem[:1], 0.030, n=5)
	kit.R.seed(8)
	hat = lambda u, a, l=0.0: (lambda q, q1, q2: (q + (q1 - q).cross(q2 - q).normalized() * (l if (q1 - q).cross(q2 - q).z > 0 else -l), ((q1 - q).cross(q2 - q).normalized() * (1 if (q1 - q).cross(q2 - q).z > 0 else -1))))(hood(a / math.tau * N, u * 12), hood(a / math.tau * N, u * 12 + 0.1), hood(a / math.tau * N + 0.3, u * 12))
	dapple("hood", "shell_skin", hat, scatter(hat, 58, 0.030, 0.082, 0.10, 0.72), PALEP, 0.008, 8, 0, 1.2)
	# two great arms, each with a cross of wood in its grip and a crab dancing under it
	arms = []
	for sx in (-1, 1):
		nm = "arm_L" if sx < 0 else "arm_R"
		H = V(sx * 2.42, -0.46, 2.18)
		pts = [V(sx * 0.62, -0.16, 2.26), V(sx * 1.08, -0.24, 2.42), V(sx * 1.52, -0.32, 2.94), V(sx * 1.98, -0.38, 3.22), V(sx * 2.42, -0.42, 3.06), V(sx * 2.60, -0.46, 2.66), H + V(sx * 0.12, -0.10, 0.22), H + V(-sx * 0.18, -0.16, 0.12), H + V(-sx * 0.30, 0.08, 0.20), H + V(-sx * 0.10, 0.20, 0.32), H + V(sx * 0.14, 0.12, 0.38)]
		ns, on = tentacle(nm, b, pts, 0.300, octo, 3, suck=lambda t, sx=sx: (-sx * 0.55, -0.60, -0.55) if t < 0.45 else (-sx, -0.35, -0.1), tip=0.14, nv=16, every=0.62, power=0.75)
		arms.append(ns)
		dapple(ns[0], "shell_skin", on, [(rnd(0.04, 0.30), rnd(0.3, 2.8), rnd(0.03, 0.07)) for _ in range(12)], PALEP, 0.006, 7)
		dapple(ns[1], "shell_skin", on, [(rnd(0.36, 0.63), rnd(0.3, 2.8), rnd(0.03, 0.06)) for _ in range(12)], PALEP, 0.006, 7)
		gash(ns[0], on, [(0.07, 2.2 if sx > 0 else 0.9), (0.14, 2.5 if sx > 0 else 0.6), (0.21, 2.2 if sx > 0 else 0.9), (0.29, 2.6 if sx > 0 else 0.5)], 0.075, forks=2, seed=5 + sx)
		cr = "cross_L" if sx < 0 else "cross_R"
		part(cr, ns[2], H + V(0, 0, 0.12))
		ends = []
		for dx, dy in ((0.52, -0.30), (0.46, 0.36)):
			a, c_ = H - V(dx, dy, 0), H + V(dx, dy, 0)
			beam(cr, a, c_, 0.115, 0.115, "wood_pale", straps=())
			for q in (a.lerp(c_, 0.10), a.lerp(c_, 0.90)):
				ends.append(q)
				for m in range(3):
					torus(cr, "rope", 0.085, 0.017, q + (c_ - a).normalized() * (m - 1) * 0.032, rot=tuple(math.degrees(x) for x in (c_ - a).to_track_quat("Z", "Y").to_euler()), seg=8, segr=4)
		sphere(cr, "brass", 0.055, H + V(0, 0, 0.075), scale=(1, 1, 0.6), seg=10, rings=6)
		pn = "puppet_L" if sx < 0 else "puppet_R"
		c = puppet(pn, cr, H + V(0, 0, -1.42), 1.25, H + V(0, 0, 0.0))
		for q, o in zip(ends + [H], (V(-0.36, 0.05, 0.05), V(0.34, -0.26, -0.04), V(-0.34, -0.26, -0.04), V(0.36, 0.12, 0.05), V(0, 0, 0.16))):
			tube(pn, "rope", [q - V(0, 0, 0.06), c + o], 0.011, n=4)
	# feet, such as they are
	feet = []
	for k, (a_, L) in enumerate(((-128, 1.0), (-52, 1.0), (-168, 0.9), (-12, 0.9), (150, 0.8), (30, 0.8))):
		a = math.radians(a_)
		o = V(math.cos(a), math.sin(a) * 0.9, 0)
		sd = V(-o.y, o.x, 0) * (1 if o.x > 0 else -1)
		pts = [o * 0.85 + V(0, 0, 0.36), o * 1.25 + V(0, 0, 0.20), o * (1.30 + 0.38 * L) + V(0, 0, 0.13), o * (1.40 + 0.66 * L) + sd * 0.10 + V(0, 0, 0.16), o * (1.36 + 0.72 * L) + sd * 0.30 + V(0, 0, 0.26), o * (1.22 + 0.62 * L) + sd * 0.36 + V(0, 0, 0.30), o * (1.18 + 0.56 * L) + sd * 0.24 + V(0, 0, 0.25)]
		ns, on = tentacle("foot%d" % k, b, pts, 0.21, octo, 2, suck=lambda t, o=o: (o.x * 0.5, o.y * 0.5, 0.3 if t > 0.5 else -0.8), tip=0.14, nv=12, up=(0, 0, 1))
		feet.append(ns)
	build_objects()
	def act(k, show=0.0):
		d = {b: lambda ph: ((0, 0, 0.05 + S(ph * 2, 0.05 * k)), (S(ph, 1.5 * k), S(ph, 2.2 * k, 0.2), S(ph, 3 * k)), None), "head": lambda ph: (None, (S(ph * 2, 2.0 * k) - 3, S(ph, 5 * k, 0.4), S(ph, 6 * k, 0.1)), None), "hood": lambda ph: (None, (S(ph * 2, 2.4 * k, 0.2), S(ph, 2 * k, 0.6), 0), None)}
		for i, ns in enumerate(mouth):
			d[ns[0]] = lambda ph, i=i: (None, (S(ph, 9 * k, i * 0.21), 0, S(ph, 7 * k, i * 0.33)), None)
			d[ns[1]] = lambda ph, i=i: (None, (S(ph, 15 * k, i * 0.21 - 0.18), 0, S(ph, 11 * k, i * 0.33 - 0.2)), None)
		for i, ns in enumerate(arms):
			sg = -1 if i == 0 else 1
			of = 0.5 * i
			for s in range(3):
				d[ns[s]] = lambda ph, s=s, sg=sg, of=of: (None, (S(ph * 2, (3 + 2 * s) * k, of - s * 0.1), sg * S(ph * 2, (4 + 3 * s) * k + show * 7, of - s * 0.12), S(ph, 3 * k, of)), None)
			side = "LR"[i]
			d["cross_" + side] = lambda ph, sg=sg, of=of: (None, (S(ph * 2, 11 * k, of + 0.1), S(ph * 2, 13 * k, of), 0), None)
			d["puppet_" + side] = lambda ph, sg=sg, of=of: ((0, 0, 0.12 * abs(S(ph * 2, k, of))), (S(ph * 2, 12 * k, of + 0.3), S(ph * 2, 12 * k, of + 0.5), S(ph, 22 * k, of)), None)
		for i, ns in enumerate(feet):
			d[ns[0]] = lambda ph, i=i: (None, (0, 0, S(ph, 12 * k, i * 0.19)), None)
			d[ns[1]] = lambda ph, i=i: (None, (S(ph, 8 * k, i * 0.19), 0, S(ph, 20 * k, i * 0.19 - 0.15)), None)
		return d
	bow = act(0.6)
	bw = lambda ph: math.sin(math.pi * ph) ** 0.8
	bow[b] = lambda ph: ((0, 0, -0.10 * bw(ph)), (26 * bw(ph), 0, 0), None)
	bow["head"] = lambda ph: (None, (16 * bw(ph), 0, 0), None)
	call = act(1.6, 1.0)
	anims({"walk": (52, act(1.0)), "idle": (76, act(0.7)), "call": (44, call), "bow": (72, bow)}, n=16)
	export("puppeteer", ao_dist=0.45)


# ------------------------------------------------------------------ the jester crab
def harle(u, v, a=(0.46, 0.055, 0.050), b=(0.66, 0.56, 0.40)):
	"""harlequin diamonds: u across, v along, one diamond per whole number"""
	k = (math.floor(u + v) + math.floor(u - v)) % 2
	return tuple(x * rnd(0.86, 1.12) for x in (a if k else b))


def jestercrab():
	reset(860)
	part("root")
	part("body", "root", (0, 0, 0.62))
	b = "body"
	c = V(0, 0.12, 0.66)
	d = Dome(c, (0.66, 0.60, 0.50))
	el = lambda i: math.radians(-28 + 116 * (i / 11) ** 0.92)
	kit.R.seed(2)
	paint2 = lambda i, k=0: tuple(x * rnd(0.84, 1.12) for x in ((0.46, 0.055, 0.050) if i % 2 else (0.66, 0.56, 0.40)))
	diamonds(b, "wood_skin", lambda i, k: d.u((math.cos(k * math.tau / 24 + 0.13) * math.cos(el(i)), math.sin(k * math.tau / 24 + 0.13) * math.cos(el(i)), math.sin(el(i)))), 11, 24, paint2, out=lambda q: q - c)
	cyl(b, "brass_old", 0.135, 0.09, (0, 0.12, 1.12), n=14, bevel=0.012)
	cyl(b, "brass", 0.105, 0.03, (0, 0.12, 1.20), n=12)
	at = lambda u, a, l=0.0: (lambda v: (d.u(v, 1.0 + 0.012) + V(v[0], v[1], v[2]).normalized() * l, d.n(d.u(v))))((math.cos(a) * math.cos(u), math.sin(a) * math.cos(u), math.sin(u)))
	gash(b, at, [(1.30, -1.35), (1.05, -1.20), (0.80, -1.36), (0.55, -1.12), (0.36, -1.20)], 0.12, 0.004, forks=2, seed=4)
	# a wavy brass brow, the face under it, and a ruff like a folded paper
	brow = [V(math.sin(math.radians(k)) * 0.66, 0.12 - math.cos(math.radians(k)) * 0.62 - 0.02, 0.76 + 0.055 * math.cos(math.radians(k) * 7.2)) for k in range(-84, 85, 7)]
	slab(b, "brass_old", brow, [V(q.x, q.y - 0.12, 0.35) for q in brow], 0.12, 0.055, 0.0, 1.05)
	def fc(x, t):
		return V(x, -0.68 + 0.80 * x * x - 0.10 * math.exp(-(x / 0.09) ** 2) * (1 - abs(t - 0.4)) + 0.12 * t, 0.30 + 0.46 * t + 0.10 * (abs(x) / 0.48) ** 1.5 * (1 - t))
	A, B = (0.46, 0.055, 0.050), (0.68, 0.58, 0.42)
	for sx in (-1, 1):
		for col, poly in ((A, ((0, 0.50), (0.13, 1.0), (0, 1.0))), (B, ((0, 0.50), (0.13, 1.0), (0.33, 1.0), (0.36, 0.82), (0.10, 0.50))), (A, ((0.33, 1.0), (0.50, 1.0), (0.52, 0.64), (0.36, 0.82))), (B, ((0.36, 0.82), (0.52, 0.64), (0.48, 0.34), (0.34, 0.50))),
				(A, ((0.34, 0.50), (0.48, 0.34), (0.31, 0.08), (0.22, 0.32))), (B, ((0, 0.50), (0.10, 0.50), (0.22, 0.32), (0.13, 0.04), (0, -0.06))), (A, ((0.22, 0.32), (0.31, 0.08), (0.13, 0.04)))):
			mid = V(sum(q[0] for q in poly) / len(poly), sum(q[1] for q in poly) / len(poly), 0)
			bm = bmesh.new()
			pl = bm.loops.layers.float_vector.new("paint")
			top = [fc(sx * (q[0] + (mid.x - q[0]) * 0.035 * (q[0] > 0)), q[1] + (mid.y - q[1]) * 0.035) for q in poly]
			low = [q + V(0, 0.045, 0) for q in top]
			vt, vl = [bm.verts.new(q) for q in top], [bm.verts.new(q) for q in low]
			fs = [bm.faces.new(vt)] + [bm.faces.new((vt[k], vt[(k + 1) % len(vt)], vl[(k + 1) % len(vt)], vl[k])) for k in range(len(vt))]
			bmesh.ops.recalc_face_normals(bm, faces=fs)
			fs[0].normal_update()
			if fs[0].normal.y > 0:
				bmesh.ops.reverse_faces(bm, faces=fs)
			g_ = rnd(0.9, 1.1)
			for f in fs:
				for l in f.loops:
					l[pl] = tuple(x * g_ * (1.0 if f is fs[0] else 1.25) for x in col)
			kit._put(b, bm, "wood_skin", (0, 0, 0), (0, 0, 0), 1.0, False)
	gash(b, lambda u, a, l=0.0: (fc(a, u) + V(0, -l - 0.004, 0), V(0, -1, 0.2)), [(0.98, -0.20), (0.86, -0.16), (0.76, -0.21), (0.66, -0.17)], 0.05, 0.004, forks=0, seed=6)
	sphere(b, "ink", 1.0, (0, -0.34, 0.54), scale=(0.46, 0.24, 0.22), seg=14, rings=8, tint=0.3)
	for sx in (-1, 1):
		e = V(sx * 0.235, -0.545, 0.525)
		sphere(b, "eye", 0.036, e, seg=8, rings=6)
	N = 22
	ruff = [[], [], []]
	for k in range(N + 1):
		a = math.radians(-172 + 164 * k / N)
		z = 0.055 if k % 2 else -0.055
		for m, (r, dz) in enumerate(((0.44, 0.0), (0.66, -0.03), (0.86, -0.12))):
			ruff[m].append(V(math.cos(a) * r, 0.02 + math.sin(a) * r * 0.92, 0.34 + dz + z * (0.4 + 0.6 * m)))
	for off, sg in ((0.0, 1), (-0.03, -1)):
		lay(b, "wood_skin", [[q + V(0, 0, off) for q in r_] for r_ in ruff], smooth=False, out=lambda q, sg=sg: V(0, 0, sg), crisp=lambda i, j: tuple(x * rnd(0.88, 1.1) * (1 if off == 0 else 0.6) for x in ((0.46, 0.055, 0.050) if j % 4 < 2 else (0.66, 0.56, 0.40))))
	# the bells the strings were tied to, and the strings, snapped
	for sx in (-1, 1):
		q = V(sx * 0.56, -0.26, 0.92)
		M = V(sx * 0.35, -0.25, 1).normalized()
		lathe(b, "brass_old", [(0.0, -0.03), (0.17, -0.03), (0.19, 0.0), (0.17, 0.05), (0.10, 0.07), (0.06, 0.13), (0.045, 0.16)], q, n=14, rot=M.to_track_quat("Z", "Y").to_matrix(), smooth=False)
		torus(b, "brass", 0.060, 0.022, q + M * 0.22, rot=(90, 0, sx * 30), seg=14, segr=6)
		for k in range(5):
			a = k * 1.35 + (0 if sx > 0 else 0.6)
			o = V(math.cos(a), math.sin(a), 0)
			L = rnd(0.26, 0.50)
			s0 = q + o * 0.14 + M * 0.03
			pts = [s0, s0 + o * 0.09 - V(0, 0, 0.04), s0 + o * 0.13 - V(0, 0, L * 0.55), s0 + o * 0.17 - V(0, 0, L)]
			rope(b, [V(*w) for w in curve(pts, 7)], 0.017)
			for m in range(3):
				tube(b, "rope", [pts[-1], pts[-1] + V(rnd(-0.03, 0.03), rnd(-0.03, 0.03), -0.06)], [0.008, 0.002], n=3)
	# jointed legs: painted wood between brass pins
	def limb(p, a, c_, r0, r1, k0=0.0):
		a, c_ = V(a), V(c_)
		dd = (c_ - a).normalized()
		s = dd.cross(V(0, 0, 1)).normalized() if abs(dd.z) < 0.95 else V(1, 0, 0)
		w = s.cross(dd)
		L = (c_ - a).length
		m = 4
		def g(i, k):
			t = i / m
			r = (r0 + (r1 - r0) * t) * (1 + 0.22 * math.sin(math.pi * t))
			return a + dd * L * t + (s * math.cos(k * math.tau / 8 + 0.39) + w * math.sin(k * math.tau / 8 + 0.39) * 1.15) * r
		diamonds(p, "wood_skin", g, m, 8, lambda i, k: paint2(i + int(k0 * 2)), out=lambda q: q - (a + dd * (q - a).dot(dd)))
	legs = []
	for sx in (-1, 1):
		for k, (ang, reach) in enumerate(((-14, 0.98), (22, 1.08), (56, 0.98))):
			nm = "leg%d%s" % (k, "L" if sx < 0 else "R")
			a = math.radians(ang)
			o = V(sx * math.cos(a), math.sin(a), 0)
			hip = V(o.x * 0.50, 0.12 + o.y * 0.42, 0.50)
			part(nm, b, hip)
			k1, k2, tp = hip + o * reach * 0.34 + V(0, 0, 0.14), hip + o * reach * 0.74 + V(0, 0, 0.08), hip + o * reach * 0.98
			tp.z = 0.0
			tube(nm, "wood_dark", [hip - o * 0.1, hip.lerp(k1, 0.5), k1], [0.085, 0.080, 0.075], n=7, smooth=False)
			limb(nm, k1, k2, 0.080, 0.095, k)
			limb(nm, k2, k2.lerp(tp, 0.62), 0.085, 0.060, k + 0.5)
			tube(nm, "wood_dark", [k2.lerp(tp, 0.55), k2.lerp(tp, 0.80), tp], [0.058, 0.042, 0.006], n=6, smooth=False)
			for q in (k1, k2):
				cyl(nm, "brass_old", 0.088, 0.20, q - V(-o.y, o.x, 0) * 0.10, n=10, rot=rot_to(V(-o.y, o.x, 0)))
				sphere(nm, "brass", 0.040, q - V(-o.y, o.x, 0) * 0.10 * (1 if sx > 0 else -1), seg=7, rings=5)
			legs.append((nm, sx, o))
	claws = []
	for sx in (-1, 1):
		nm = "claw" + ("L" if sx < 0 else "R")
		sh = V(sx * 0.40, -0.30, 0.46)
		part(nm, b, sh)
		el, wr = V(sx * 0.66, -0.56, 0.60), V(sx * 0.60, -0.80, 0.42)
		tube(nm, "wood_dark", [sh, sh.lerp(el, 0.5), el], [0.10, 0.10, 0.09], n=8, smooth=False)
		tube(nm, "wood_dark", [el, el.lerp(wr, 0.6), wr], [0.09, 0.10, 0.12], n=8, smooth=False)
		for q in (el,):
			cyl(nm, "brass_old", 0.105, 0.24, q - V(0.6 * sx, 0.6, 0) * 0.14, n=10, rot=rot_to(V(0.6 * sx, 0.6, 0)))
		# the hand is two cups, painted; the thumb moves
		big = Skin([(wr.x, wr.y + 0.10, wr.z, 0.10, 0.12, 0.12), (wr.x + sx * 0.06, wr.y - 0.06, wr.z - 0.02, 0.22, 0.20, 0.18), (wr.x + sx * 0.10, wr.y - 0.28, wr.z - 0.05, 0.23, 0.21, 0.18), (wr.x + sx * 0.07, wr.y - 0.48, wr.z - 0.08, 0.16, 0.16, 0.13), (wr.x - sx * 0.05, wr.y - 0.70, wr.z - 0.10, 0.09, 0.09, 0.08), (wr.x - sx * 0.20, wr.y - 0.84, wr.z - 0.10, 0.012, 0.012, 0.012)], fine=60)
		mid_ = lambda q: min((V(big.row(w / 20)[:3]) for w in range(21)), key=lambda r: (r - q).length_squared)
		diamonds(nm, "wood_skin", lambda i, k: big.at(i / 11, k * math.tau / 12)[0], 11, 12, paint2, out=lambda q: q - mid_(q))
		gash(nm, big.at, [(0.16, 1.9), (0.30, 1.4), (0.42, 1.7), (0.52, 1.2)], 0.085, 0.004, forks=1, seed=7 + sx)
		hinge = V(wr.x - sx * 0.10, wr.y - 0.20, wr.z - 0.04)
		cyl(nm, "brass_old", 0.10, 0.30, hinge + V(sx * 0.02, 0.05, -0.12), n=12, bevel=0.01)
		sphere(nm, "brass", 0.075, hinge + V(sx * 0.02, 0.05, 0.19), scale=(1, 1, 0.7), seg=10, rings=6)
		part(nm + "_f", nm, hinge)
		tb = [hinge, hinge + V(-sx * 0.15, -0.20, 0), hinge + V(-sx * 0.17, -0.40, 0), hinge + V(-sx * 0.06, -0.58, 0)]
		limb(nm + "_f", tb[0], tb[1], 0.085, 0.100, 0.2)
		limb(nm + "_f", tb[1], tb[2], 0.095, 0.075, 0.7)
		tube(nm + "_f", "wood_pale", [tb[2], tb[2].lerp(tb[3], 0.5), tb[3]], [0.072, 0.050, 0.006], n=6, smooth=False)
		for k in range(4):
			q = V(wr.x + sx * 0.02 - sx * 0.05 * k, wr.y - 0.36 - 0.10 * k, wr.z - 0.07)
			cone(nm, "wood_dark", 0.045, 0.09, q, n=4, rot=rot_to(V(-sx, 0.1, 0)), smooth=False)
			q2 = tb[1].lerp(tb[3], 0.1 + 0.24 * k)
			cone(nm + "_f", "wood_dark", 0.038, 0.075, q2 + V(sx * 0.055, 0, 0), n=4, rot=rot_to(V(sx, 0.1, 0)), smooth=False)
		claws.append((nm, sx))
	build_objects()
	hop = {b: lambda ph: ((0, 0, 0.55 * math.sin(math.pi * ph)), (0, 0, 360 * ph), None)}
	anims(crab_walk_spec(legs, claws, bob=0.06, step=18, lift=22, extra={"hop": (18, hop)}))
	export("jestercrab", ao_dist=0.25)


from creatures import crab_walk_spec
kit.PAL.update({"ink": ((0.035, 0.022, 0.045), 0.60, 0.0, None, 0, 0.0), "cloth_skin": ((0.40, 0.40, 0.42), 0.90, 0.0, None, 0, 0.0)})
ALL = {"puppeteer": puppeteer, "jestercrab": jestercrab}
if __name__ == "__main__":
	which = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["all"]
	for k, fn in ALL.items():
		if "all" in which or k in which:
			fn()
