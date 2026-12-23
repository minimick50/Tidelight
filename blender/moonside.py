"""The Moon: the hooded ammonite in its broken star rings, the inkwell, and the moth in lace. Front = -Y."""
from kit import *
import kit
from critter import *
from skin import *
from towers import beam, bolt
from deep import dead_lantern
from storm import band


def pearl(q, u, a, n):
	k = fbm(q, 1.5)
	c = mix((0.105, 0.098, 0.155), (0.205, 0.130, 0.260), 0.5 + k * 1.4)
	c = mix(c, (0.100, 0.330, 0.360), step(0.10, 0.36, fbm(q, 2.1, 5.0)) * 0.80)
	c = mix(c, (0.420, 0.200, 0.480), step(0.12, 0.40, fbm(q, 2.6, 12.0)) * 0.75)
	return mix(c, (0.540, 0.540, 0.420), step(0.22, 0.44, fbm(q, 3.4, 20.0)) * 0.55)


def pale(q, u, a, n):
	c = mix((0.53, 0.42, 0.44), (0.68, 0.58, 0.58), 0.5 + fbm(q, 2.4) * 1.3)
	return mix(c, (0.40, 0.30, 0.44), step(0.18, 0.45, fbm(q, 3.0, 6.0)) * 0.5)


def curlarm(o, sd, L, r0=0.55, z0=0.55, lift=0.0, curl=1.0):
	"""points for an arm that comes down, runs out along the ground and curls up at the end"""
	pts = [o * r0 + V(0, 0, z0), o * (r0 + 0.28 * L) + sd * 0.05 + V(0, 0, z0 * 0.92 + lift), o * (r0 + 0.62 * L) + sd * 0.12 + V(0, 0, 0.30 + lift * 0.8), o * (r0 + 0.98 * L) + sd * 0.20 + V(0, 0, 0.17)]
	c = o * (r0 + 1.12 * L) + sd * (0.20 + 0.30 * curl) + V(0, 0, 0.30)
	for k in range(7):
		t = k / 6
		a = -1.35 + t * 5.0
		w = 0.30 * (1 - 0.72 * t) * curl
		pts.append(c + (o * math.cos(a) + sd * math.sin(a)) * w + V(0, 0, -0.13 + 0.12 * t))
	return pts


def moonammonite():
	reset(910)
	part("root")
	b = "body"
	part(b, "root", (0, 0, 0.9))
	sh = "shell"
	part(sh, b, (0, 0.15, 1.5))
	# the shell: a spiral, its open end down behind the hood, its face turned to the front
	C = V(0.34, 0.30, 2.42)
	F = V(-0.30, -1.0, 0.10).normalized()          # which way the flat of the spiral looks
	X_ = V(0, 0, 1).cross(F).normalized()
	Z_ = F.cross(X_).normalized()
	rows = []
	N = 90
	for i in range(N + 1):
		t = i / N
		th = t * math.tau * 2.35
		k = math.exp(-0.205 * th)
		a = math.radians(238) - th
		R_, rho = 1.38 * k, 0.680 * k
		q = C + (X_ * math.cos(a) + Z_ * math.sin(a)) * R_ + F * (0.10 + 0.34 * (1 - k)) * 1.0
		rows.append((q.x, q.y, q.z, rho * 0.98, rho, rho))
	rows[0] = (*rows[0][:3], rows[0][3] * 0.9, rows[0][4] * 0.9, rows[0][5] * 0.9)
	ribs = 40
	def rb(u, a, q):
		w = (u * ribs) % 1.0
		r = 0.68 * math.exp(-0.205 * u * math.tau * 2.35)
		return r * (0.085 * (w ** 1.6) - 0.03) + 0.010 * noise.noise(q * 5)
	sk = Skin(rows, up=tuple(F), bump=rb, fine=300)
	def sp(q, u, a, n):
		c = pearl(q, u, a, n)
		w = (u * ribs) % 1.0
		return mix(c, (0.46, 0.33, 0.15), 0.75 if w > 0.90 else 0) if w > 0.5 else mix(c, (0.03, 0.03, 0.05), step(0.18, 0.0, w) * 0.7)
	sk.lay(sh, "shell_pearl", sp, 240, 26, caps=True)
	for u0, a0 in ((0.05, 1.9), (0.13, 1.1), (0.20, 2.0), (0.30, 1.2), (0.40, 1.8), (0.10, 0.2), (0.25, 0.4)):
		gash(sh, sk.at, [(u0, a0), (u0 + 0.012, a0 - 0.35), (u0 + 0.020, a0 - 0.62), (u0 + 0.034, a0 - 0.95)], 0.10, 0.015, forks=1, seed=int(u0 * 100))
	for u, ph, r in ((0.035, 0.0, 0.200), (0.088, 0.25, 0.205), (0.142, 0.5, 0.215), (0.202, 1.0, 0.225)):
		q, n = sk.at(u, 1.28, 0.075)
		n = (n + F * 0.8 + V(0, -0.1, 0.35)).normalized()
		moon(sh, q + n * 0.05, n, r, ph, up=(0, 0, 1))
	# the hood
	hd = "hood"
	part(hd, b, (0, -0.10, 1.55))
	NN = 72
	def hood(u, v):
		a = math.radians(-90 + 360 * u)
		fr = max(0.0, math.cos(a + math.pi / 2)) ** 4          # 1 right in front
		w = math.sin(u * 13 * math.tau)
		r = 0.18 + (1.02 + 0.07 * w) * v ** 0.86
		z = 1.98 - 1.36 * v ** 1.12 + fr * 0.86 * v ** 1.6 + 0.05 * w * v
		tatter = (0.16 * noise.noise(V(math.cos(a) * 5, math.sin(a) * 5, 1)) - 0.10 * (int(u * NN * 1.01) % 3 == 0)) * (v > 0.99) * (1 - fr)
		return V(math.cos(a) * r * 1.02, math.sin(a) * r * 1.0 - 0.08 - fr * 0.10 * v, z + tatter)
	def hpaint(u, v, q):
		a = math.radians(-90 + 360 * u)
		fr = max(0.0, math.cos(a + math.pi / 2)) ** 3
		c = mix((0.105, 0.068, 0.145), (0.235, 0.150, 0.275), 0.5 + 0.5 * math.sin(u * 13 * math.tau))
		c = mix(c, (0.20, 0.11, 0.10), step(0.1, 0.4, fbm(q, 2.0)) * 0.5)
		return (0.52, 0.35, 0.13) if v > 0.93 and fr > 0.18 else c
	hanging(hd, "cloth_skin", hood, NN, 13, hpaint, (0.05, 0.03, 0.07), out=lambda q: V(q.x, q.y + 0.08, 0.5), holes=((0.17, 0.80, 0.018, 0.10), (0.80, 0.78, 0.018, 0.10), (0.30, 0.86, 0.015, 0.08), (0.68, 0.84, 0.016, 0.09)))
	at = lambda u, a, l=0.0: (lambda q, q1, q2: (q + (V(q.x, q.y + 0.08, 0.5)).normalized() * l, V(q.x, q.y + 0.08, 0.5).normalized()))(hood((a / math.tau) % 1.0, u), None, None)
	for u0, a0 in ((0.30, 0.75), (0.45, 5.75), (0.40, 1.5), (0.35, 4.9)):
		gash(hd, at, [(u0, a0), (u0 + 0.14, a0 + 0.10), (u0 + 0.28, a0 - 0.02), (u0 + 0.42, a0 + 0.10)], 0.055, 0.012, forks=1, seed=int(a0 * 10))
	for sx in (-1, 1):
		for pts in (((0.0, 0.70), (0.10, 0.76), (0.18, 0.86), (0.30, 0.90)), ((0.0, 0.58), (0.07, 0.66), (0.05, 0.74), (0.0, 0.76)), ((0.20, 0.80), (0.28, 0.76), (0.32, 0.82), (0.27, 0.86))):
			cc = curve(pts, 10)
			tube(hd, "brass_dull", [at(v, sx * x, 0.02)[0] for x, v in cc], [0.026] * 10 + [0.008], n=5, tint=1.1)
	tube(hd, "brass_dull", [at(0.42, 0, 0.02)[0], at(0.55, 0, 0.03)[0], at(0.70, 0, 0.02)[0]], [0.006, 0.040, 0.020], n=5, tint=1.1)
	# one eye
	e = V(0, -1.02, 1.05)
	sphere(hd, "ink", 1.0, e + V(0, 0.16, -0.06), scale=(0.44, 0.22, 0.32), seg=14, rings=9, tint=0.6)
	sphere(hd, "flesh_pale", 1.0, e + V(0, 0.07, -0.05), scale=(0.29, 0.16, 0.22), seg=16, rings=10)
	sphere(hd, "eye_dark", 0.165, e + V(0, 0.0, 0.0), seg=18, rings=12)
	sphere(hd, "eye", 0.055, e + V(0.0, -0.135, 0.01), seg=10, rings=7)
	for sg, w in ((1, 0.09), (-1, 0.075)):
		pts = [e + V(math.cos(math.radians(k)) * 0.225, -0.02 - 0.07 * math.sin(math.radians(k)), sg * math.sin(math.radians(k)) * 0.165) for k in range(-8, 189, 14)]
		tube(hd, "flesh_pale", pts, [0.02 + w * 0.45 * math.sin(math.pi * i / (len(pts) - 1)) for i in range(len(pts))], n=6, tint=0.85)
	kit.R.seed(4)
	for k in range(9):
		x = -0.34 + 0.085 * k
		tube(hd, "flesh_pale", [V(x * 0.7, -0.94, 0.92), V(x, -1.12, 0.72), V(x * 1.15 + rnd(-0.03, 0.03), -1.16, 0.46), V(x * 1.2 + rnd(-0.05, 0.05), -1.18, 0.30 + rnd(-0.06, 0.06))], [0.05, 0.055, 0.035, 0.006], n=6, tint=rnd(0.7, 1.0))
	# eight pale arms
	arms = []
	for k, (deg, L) in enumerate(((-126, 1.05), (-54, 1.05), (-160, 1.15), (-20, 1.15), (166, 1.15), (14, 1.15), (130, 0.95), (50, 0.95))):
		a = math.radians(deg)
		o = V(math.cos(a), math.sin(a), 0)
		sg = 1 if k % 2 else -1
		sd = V(-o.y, o.x, 0) * sg
		pts = curlarm(o, sd, L, 0.50, 0.62, 0.10 * (k % 3), 1.0)
		ns, on = tentacle("arm%d" % k, b, pts, 0.285 if k < 6 else 0.24, pale, 3, suck=lambda t, o=o, sd=sd: (o.x * 0.35 - sd.x * (0.9 if t > 0.55 else 0.0), o.y * 0.35 - sd.y * (0.9 if t > 0.55 else 0.0), -1.0 if t < 0.55 else -0.15) if t < 0.55 else (sd.x * -0.8, sd.y * -0.8, 0.45), tip=0.13, nv=15, every=0.60)
		arms.append(ns)
		if k < 6:
			gash(ns[0], on, [(0.08, 1.2), (0.15, 1.5), (0.22, 1.25), (0.31, 1.6)], 0.060, 0.008, forks=1, seed=k)
			gash(ns[1], on, [(0.36, 1.5), (0.45, 1.2), (0.56, 1.5)], 0.050, 0.008, forks=1, seed=k + 9)
	# the broken star rings
	rc = V(0.10, 0.10, 1.98)
	part("ring_a", b, rc)
	part("ring_b", b, rc)
	part("ring_c", b, rc)
	hoop("ring_a", rc - V(0, 0, 0.18), (0.10, -0.24, 1.0), 1.72, 0.20, 0.075, gaps=((0.115, 0.122), (0.61, 0.618)), marks=26)
	hoop("ring_b", rc, (0.92, 0.42, 0.18), 1.84, 0.19, 0.075, gaps=((0.05, 0.24), (0.70, 0.708)), marks=20)
	hoop("ring_c", rc + V(0, 0, 0.02), (-0.35, 0.55, 0.80), 1.60, 0.15, 0.06, gaps=((0.30, 0.42),), marks=16)
	q = rc + V(-0.95, -1.42, -0.55)
	cyl("ring_a", "brass_dull", 0.24, 0.10, q, n=18, rot=(78, 0, -32), bevel=0.015)
	n = V(-0.52, -0.83, 0.20).normalized()
	for k in range(8):
		a = k * math.pi / 4
		s = V(0, 0, 1).cross(n).normalized()
		u = n.cross(s)
		tube("ring_a", "brass", [q + n * 0.09, q + n * 0.085 + (s * math.cos(a) + u * math.sin(a)) * (0.20 if k % 2 == 0 else 0.12)], [0.035, 0.004], n=4, smooth=False)
	torus("ring_a", "brass", 0.235, 0.026, q + n * 0.06, rot=rot_to(n), seg=20, segr=6)
	cl = rc + V(1.30, -1.08, -0.42)
	box("ring_a", "brass_dull", (0.26, 0.24, 0.38), cl, (0, 0, 50), bevel=0.03, tint=1.1)
	tube("ring_a", "brass", [cl + V(0, 0, 0.18), cl + V(0, 0, 0.36)], [0.055, 0.006], n=4, smooth=False)
	# the pointer
	d = V(0.86, -0.12, 0.46).normalized()
	p0 = rc + d * 1.0 + V(0.15, 0, 0.25)
	tube("ring_c", "brass_dull", [p0, p0 + d * 0.75], 0.055, n=8, tint=1.1)
	torus("ring_c", "brass", 0.115, 0.036, p0 + d * 0.88, rot=(90, 0, 10), seg=16, segr=6)
	u = V(-d.z, 0, d.x)
	tp = p0 + d * 1.0
	for y in (-0.03, 0.03):
		sheet("ring_c", "brass", [(0, 0), (0.05, 0.10), (-0.10, 0.20), (0.52, 0.0), (-0.10, -0.20), (0.05, -0.10)], (0, 0, 0), thick=0.05) if False else None
	hd_ = [tp + d * x + u * y for x, y in ((0.0, 0.05), (-0.10, 0.20), (0.55, 0.0), (-0.10, -0.20), (0.0, -0.05))]
	bm = bmesh.new()
	for off in (0.035, -0.035):
		vs = [bm.verts.new(w + V(0, off, 0)) for w in hd_]
		mid = bm.verts.new(tp + d * 0.12 + V(0, off * 2.2, 0))
		for i in range(5):
			bm.faces.new((vs[i], vs[(i + 1) % 5], mid) if off < 0 else (vs[(i + 1) % 5], vs[i], mid))
	bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0001)
	kit._put("ring_c", bm, "brass", (0, 0, 0), (0, 0, 0), 1.1, False)
	lamps = []
	for k, (q, L, s_, par) in enumerate(((rc + V(-1.55, -0.62, -0.02), 0.32, 1.9, "ring_a"), (rc + V(1.70, -0.52, -0.05), 0.30, 1.9, "ring_a"), (rc + V(-1.12, -0.12, 1.22), 0.16, 1.7, "ring_b"))):
		nm = "lamp%d" % k
		part(nm, par, q)
		chain(nm, [q, q - V(0, 0, L)], 0.055, 0.016, "brass_dull")
		dead_lantern(nm, q - V(0, 0, L - 0.03), s_, "glass_dead")
		lamps.append(nm)
	build_objects()
	def go(k, turn):
		d = {b: lambda ph: ((0, 0, S(ph * 2, 0.035 * k)), (S(ph, 1.6 * k), S(ph, 1.6 * k, 0.25), 0), None), sh: lambda ph: (None, (S(ph, 1.4 * k, 0.1), S(ph, 1.8 * k, 0.35), 0), None), hd: lambda ph: (None, (S(ph, 2.6 * k, 0.2), 0, S(ph, 4 * k)), None),
			"ring_a": lambda ph: ((0, 0, S(ph, 0.05)), (S(ph, 3 * k), S(ph, 3 * k, 0.25), S(ph, turn)), None), "ring_b": lambda ph: (None, (S(ph, 4 * k, 0.3), S(ph, turn * 0.7, 0.1), S(ph, 5 * k, 0.2)), None), "ring_c": lambda ph: (None, (S(ph, 5 * k, 0.5), S(ph, 4 * k), S(ph, turn * 0.8, 0.4)), None)}
		for i, nm in enumerate(lamps):
			d[nm] = lambda ph, i=i: (None, (S(ph * 2, 9 * k, i * 0.3), S(ph * 2, 8 * k, i * 0.2), 0), None)
		for i, ns in enumerate(arms):
			d[ns[0]] = lambda ph, i=i: (None, (S(ph, 3 * k, i * 0.17), 0, S(ph, 11 * k, i * 0.23)), None)
			d[ns[1]] = lambda ph, i=i: (None, (0, 0, S(ph, 15 * k, i * 0.23 - 0.14)), None)
			d[ns[2]] = lambda ph, i=i: (None, (S(ph, 5 * k, i * 0.2), 0, S(ph, 20 * k, i * 0.23 - 0.28)), None)
		return d
	pull = go(0.5, 10)
	e_ = lambda ph: math.sin(math.pi * ph) ** 0.8
	pull[b] = lambda ph: ((0, 0, 0.45 * e_(ph)), (-6 * e_(ph), 0, 0), None)
	pull["ring_a"] = lambda ph: ((0, 0, 0.15 * e_(ph)), (0, 0, 180 * ph * 2), None)
	pull["ring_b"] = lambda ph: (None, (0, 360 * ph, 0), None)
	pull["ring_c"] = lambda ph: (None, (360 * ph, 0, 0), None)
	anims({"walk": (52, go(1.0, 14)), "idle": (80, go(0.7, 9)), "pull": (60, pull)}, n=16)
	export("moonammonite", ao_dist=0.5)


# ------------------------------------------------------------------ the inkwell
def inkwell():
	reset(920)
	part("root")
	b = "body"
	part(b, "root", (0, 0, 0.42))
	part("quill", b, (0, 0.05, 1.12))
	deep_ = lambda q, u, a, n: mix(mix((0.075, 0.080, 0.185), (0.150, 0.150, 0.330), 0.5 + fbm(q, 3.0) * 1.3), (0.105, 0.195, 0.270), step(0.15, 0.45, fbm(q, 2.4, 7.0)) * 0.6)
	dk = Skin([(0, 0.62, 0.50, 0.14, 0.12, 0.10), (0, 0.45, 0.58, 0.46, 0.30, 0.22), (0, 0.10, 0.62, 0.60, 0.42, 0.26), (0, -0.22, 0.58, 0.54, 0.38, 0.24), (0, -0.46, 0.46, 0.40, 0.26, 0.22), (0, -0.60, 0.36, 0.20, 0.14, 0.14)], bump=lambda u, a, q: 0.016 * noise.noise(q * 5))
	dk.lay(b, "shell_skin", deep_, 26, 30, caps=True)
	kit.R.seed(6)
	plates(b, dk.at, 0.10, 0.62, 4, 7, lambda q, u, a, n: mix((0.060, 0.050, 0.110), (0.115, 0.085, 0.165), 0.5 + fbm(q, 3.0)), 0.25, math.pi - 0.25, 0.028, 0.06, 0.25)
	for sx in (-1, 1):
		A = lambda d: math.radians(d if sx > 0 else 180 - d)
		gash(b, dk.at, [(0.30, A(68)), (0.40, A(56)), (0.50, A(62)), (0.60, A(46))], 0.050, 0.040, forks=2, seed=3 + sx)
		# the frill of the mantle
		def fr(u, v, sx=sx):
			a = math.radians(-46 + 150 * u)
			w = math.sin(u * 3.6 * math.tau)
			r = 0.52 + 0.42 * v + 0.05 * w * v
			return V(sx * math.cos(a) * r * 1.05, 0.08 + math.sin(a) * r * 0.92, 0.60 - 0.30 * v ** 0.8 + 0.085 * w * v)
		hanging(b, "flesh_skin", fr, 34, 6, lambda u, v, q: mix(deep_(q, 0, 0, None), (0.42, 0.33, 0.36), step(0.72, 1.0, v) * 0.85), (0.30, 0.20, 0.27), out=lambda q: V(0, 0, 1))
		# heavy-lidded pale eyes
		e = V(sx * 0.225, -0.575, 0.60)
		sphere(b, "ink", 1.0, e + V(0, 0.03, 0), scale=(0.125, 0.07, 0.075), rot=(0, sx * 18, 0), seg=12, rings=8)
		sphere(b, "eye", 1.0, e + V(0, -0.025, -0.012), scale=(0.075, 0.040, 0.034), rot=(0, sx * 18, 0), seg=12, rings=7)
		dye(slab(b, "shell_skin", [e + V(-sx * 0.16, -0.035, 0.0), e + V(-sx * 0.05, -0.075, 0.045), e + V(sx * 0.08, -0.055, 0.085), e + V(sx * 0.17, 0.03, 0.085)], (0, -1, 0.55), [0.05, 0.10, 0.11, 0.04], 0.05, 0.0, 1.0), (0.175, 0.170, 0.360))
		dye(slab(b, "shell_skin", [e + V(-sx * 0.13, -0.03, -0.045), e + V(0, -0.055, -0.060), e + V(sx * 0.13, 0.0, -0.030)], (0, -1, -0.2), [0.03, 0.05, 0.03], 0.03, 0.0, 1.0), (0.14, 0.12, 0.26))
		# brass scrollwork
		for pts in (((0.60, 90), (0.62, 74), (0.70, 58), (0.72, 40), (0.66, 30), (0.60, 36), (0.62, 44)), ((0.60, 86), (0.52, 80), (0.44, 88)), ((0.22, 34), (0.34, 24), (0.48, 22), (0.58, 12), (0.52, 2), (0.44, 8)), ((0.30, 40), (0.38, 48), (0.46, 42), (0.42, 33))):
			cc = curve(pts, 16)
			tube(b, "brass_dull", [dk.at(u, A(a), 0.040)[0] for u, a in cc], [0.022 + 0.014 * math.sin(math.pi * i / 16) for i in range(17)], n=5, tint=1.12)
		# a bracket with a dead lamp
		q = V(sx * 0.26, 0.05, 1.05)
		arm_ = curve([tuple(q), (sx * 0.38, 0.03, 1.02), (sx * 0.52, 0.0, 1.16), (sx * 0.66, -0.02, 1.22), (sx * 0.72, -0.03, 1.12), (sx * 0.66, -0.03, 1.07)], 18)
		tube(b, "brass_dull", [V(*w) for w in arm_], [0.040] * 14 + [0.034, 0.030, 0.024, 0.016, 0.010], n=6, tint=1.1)
		nm = "lamp_L" if sx < 0 else "lamp_R"
		h = V(sx * 0.72, -0.03, 1.14)
		part(nm, b, h)
		chain(nm, [h, h - V(0, 0, 0.12)], 0.034, 0.010, "brass_dull")
		dead_lantern(nm, h - V(0, 0, 0.11), 1.15, "glass_dead")
	tube(b, "brass_dull", [dk.at(0.42, math.pi / 2, 0.04)[0], dk.at(0.55, math.pi / 2, 0.05)[0], dk.at(0.70, math.pi / 2, 0.04)[0], dk.at(0.84, math.pi / 2, 0.02)[0]], [0.030, 0.055, 0.045, 0.006], n=5, tint=1.12)
	# the neck of the bottle
	c = V(0, 0.05, 0.96)
	lathe(b, "brass_dull", [(0.33, 0.0), (0.34, 0.05), (0.29, 0.08), (0.27, 0.10), (0.25, 0.20), (0.28, 0.23), (0.28, 0.28), (0.21, 0.29), (0.20, 0.18), (0.0, 0.18)], c, n=22, smooth=False, tint=1.1)
	for k in range(11):
		a = k * math.tau / 11
		box(b, "black", (0.055, 0.02, 0.075), c + V(math.cos(a) * 0.265, math.sin(a) * 0.265, 0.15), (0, 0, math.degrees(a) + 90), bevel=0.006)
	lathe("quill", "brass_dull", [(0.12, 0.10), (0.12, 0.22), (0.16, 0.25), (0.16, 0.30), (0.10, 0.31), (0.09, 0.24), (0.0, 0.24)], c, n=16, smooth=False, tint=1.12)
	sphere(b, "ink", 1.0, c + V(0, 0, 0.20), scale=(0.20, 0.20, 0.02), seg=14, rings=5)
	kit.R.seed(11)
	fcol = lambda t, k: mix((0.045, 0.040, 0.065), (0.130, 0.115, 0.165), rnd(0, 1))
	shaft = [(0.0, 0.05, 1.16), (0.03, 0.10, 1.48), (0.16, 0.18, 1.84), (0.46, 0.24, 2.14), (0.86, 0.26, 2.28), (1.24, 0.22, 2.22)]
	plume("quill", shaft, lambda t: 0.30 * math.sin(math.pi * min(1, 0.10 + 0.86 * t)) ** 0.7, fcol, "brass_dull", 34, up=(0.1, -1, 0.35), gaps=((0.42, 0.47, 1), (0.70, 0.74, -1), (0.84, 0.88, 1)), root=0.12, r=0.030, sweep=0.95)
	# eight arms curling out from under
	arms = []
	for k, (deg, L) in enumerate(((-105, 0.62), (-75, 0.62), (-142, 0.72), (-38, 0.72), (178, 0.72), (2, 0.72), (130, 0.60), (50, 0.60))):
		a = math.radians(deg)
		o = V(math.cos(a), math.sin(a), 0)
		sd = V(-o.y, o.x, 0) * (1 if k % 2 else -1)
		pts = [V(q.x, q.y, q.z * 0.62) for q in curlarm(o, sd, L, 0.32, 0.62, 0.05, 0.72)]
		ns, on = tentacle("arm%d" % k, b, pts, 0.135, deep_, 2, suck=lambda t, o=o, sd=sd: (o.x * 0.4, o.y * 0.4, -1.0) if t < 0.5 else (sd.x * -0.8, sd.y * -0.8, 0.5), tip=0.15, nv=11, every=0.85, two=False)
		arms.append(ns)
	build_objects()
	def go(k):
		d = {b: lambda ph: ((0, 0, abs(S(ph, 0.06 * k))), (S(ph * 2, 2.5 * k), S(ph, 3 * k), 0), (1 + 0.02 * S(ph * 2), 1 + 0.02 * S(ph * 2), 1 - 0.03 * S(ph * 2))), "quill": lambda ph: (None, (S(ph, 5 * k, 0.1), S(ph, 6 * k, 0.3), 0), None),
			"lamp_L": lambda ph: (None, (S(ph * 2, 12 * k), S(ph, 10 * k), 0), None), "lamp_R": lambda ph: (None, (S(ph * 2, 12 * k, 0.3), S(ph, 10 * k, 0.4), 0), None)}
		for i, ns in enumerate(arms):
			d[ns[0]] = lambda ph, i=i: (None, (S(ph, 8 * k, i * 0.27), S(ph, 6 * k, i * 0.2), S(ph, 14 * k, i * 0.23)), None)
			d[ns[1]] = lambda ph, i=i: (None, (S(ph, 5 * k, i * 0.2), 0, S(ph, 22 * k, i * 0.23 - 0.2)), None)
		return d
	sp_ = go(0.7)
	e_ = lambda ph: math.sin(math.pi * ph) ** 0.7
	sp_[b] = lambda ph: ((0, 0, 0.16 * e_(ph)), (-14 * e_(ph), 0, 0), (1 - 0.10 * e_(ph), 1 - 0.10 * e_(ph), 1 + 0.16 * e_(ph)))
	sp_["quill"] = lambda ph: (None, (-26 * e_(ph), 18 * S(ph * 3), 0), None)
	anims({"walk": (24, go(1.0)), "idle": (44, go(0.6)), "spit": (24, sp_)}, n=14)
	export("inkwell", ao_dist=0.25)


# ------------------------------------------------------------------ the lace moth
def lacemoth():
	reset(930)
	part("root")
	b = "body"
	z = 1.2
	part(b, "root", (0, 0, z))
	part("abdomen", b, (0, 0.22, z))
	gem = lambda q, u, a, n: mix((0.050, 0.042, 0.070), (0.135, 0.105, 0.170), 0.5 + fbm(q, 3.0) * 1.2)
	def facets(p, c, rx, ry, rz, n, rows_, tw=0.0):
		c = V(c)
		g = [[c + V(0, y * ry, 0) + V(math.cos(j * math.tau / n + tw) * rx * r, 0, math.sin(j * math.tau / n + tw) * rz * r) for j in range(n)] for y, r in rows_]
		sh = [[rnd(0.65, 1.55) for _ in range(n)] for _ in g]
		lay(p, "ice_dark", g, wrap=True, smooth=False, out=lambda q: q - V(c.x, q.y, c.z), crisp=lambda i, j: tuple(x * sh[i][j] for x in (0.095, 0.080, 0.125)))
	kit.R.seed(8)
	facets(b, (0, -0.44, z + 0.0), 0.175, 0.20, 0.165, 6, ((-1.0, 0.18), (-0.55, 0.82), (0.05, 1.0), (0.7, 0.75), (1.0, 0.45)), 0.52)
	facets(b, (0, -0.10, z + 0.03), 0.215, 0.24, 0.205, 7, ((-1.0, 0.55), (-0.5, 1.0), (0.15, 1.05), (0.75, 0.85), (1.0, 0.6)), 0.2)
	band(b, V(0, -0.27, z + 0.01), V(0, 1, 0), 0.155, "bronze", 0.05)
	band(b, V(0, 0.14, z + 0.02), V(0, 1, 0), 0.18, "bronze", 0.05)
	for k in range(6):
		r = 0.200 * (1 - 0.145 * k)
		y = 0.20 + 0.155 * k
		facets("abdomen", (0, y + 0.09, z - 0.02 - 0.030 * k), r, 0.13, r * 0.92, 6, ((-1.0, 0.72), (0.1, 1.0), (1.0, 1.10), (1.25, 0.70)), 0.52)
	tube("abdomen", "crystal_blackish", [V(0, 1.10, z - 0.20), V(0, 1.26, z - 0.24), V(0, 1.44, z - 0.30)], [0.07, 0.045, 0.004], n=6, smooth=False)
	hk = Skin([(0, -0.62, z, 0.04, 0.04, 0.04), (0, -0.52, z, 0.15, 0.14, 0.14), (0, -0.40, z, 0.178, 0.168, 0.168), (0, -0.28, z, 0.13, 0.12, 0.12)], fine=30)
	gash(b, hk.at, [(0.30, 1.0), (0.45, 1.25), (0.62, 1.05), (0.80, 1.3)], 0.034, 0.012, forks=1, seed=2)
	ak = Skin([(0, 0.16, z, 0.20, 0.19, 0.19), (0, 0.60, z - 0.08, 0.155, 0.145, 0.145), (0, 1.12, z - 0.20, 0.07, 0.06, 0.06)], fine=40)
	gash("abdomen", ak.at, [(0.05, 1.45), (0.22, 1.70), (0.40, 1.42), (0.58, 1.70), (0.78, 1.5)], 0.044, 0.022, forks=2, seed=5)
	for sx in (-1, 1):
		sphere(b, "eye", 0.050, (sx * 0.135, -0.53, z + 0.05), seg=9, rings=7)
		an = [V(sx * 0.07, -0.52, z + 0.13), V(sx * 0.13, -0.68, z + 0.34), V(sx * 0.20, -0.86, z + 0.50), V(sx * 0.30, -1.02, z + 0.56)]
		tube(b, "bronze", an, [0.022, 0.018, 0.015, 0.010], n=5)
		for k in range(1, 6):
			q = V(*curve([tuple(w) for w in an], 6)[k])
			sphere(b, "crystal_blackish", 0.026, q, seg=6, rings=4)
		plume(b, [an[2], an[3], V(sx * 0.42, -1.14, z + 0.56), V(sx * 0.53, -1.22, z + 0.50)], 0.10, lambda t, k: (0.115, 0.095, 0.135), "bronze", 8, sweep=0.6, r=0.010)
		for k, (y, dy) in enumerate(((-0.30, -0.42), (-0.10, -0.10), (0.10, 0.28))):
			h = V(sx * 0.13, y, z - 0.12)
			kn = h + V(sx * 0.30, dy * 0.6, 0.02)
			ft = kn + V(sx * 0.10, dy * 0.4, -0.36)
			tube(b, "crystal_blackish", [h, kn], [0.034, 0.030], n=6, smooth=False)
			sphere(b, "bronze", 0.040, kn, seg=7, rings=5)
			tusk(b, bez(kn, kn + V(sx * 0.10, dy * 0.2, -0.10), ft, 5), 0.032, "crystal_blackish", "crystal_blackish", 0.5, 5)
		# lamps on hooks at the shoulder
		s0 = V(sx * 0.17, -0.18, z + 0.10)
		tube(b, "bronze", [s0, s0 + V(sx * 0.10, -0.08, 0.06), s0 + V(sx * 0.20, -0.14, 0.02)], [0.026, 0.022, 0.014], n=5)
		nm = "lamp_L" if sx < 0 else "lamp_R"
		h = s0 + V(sx * 0.20, -0.14, 0.01)
		part(nm, b, h)
		chain(nm, [h, h - V(0, 0, 0.10)], 0.028, 0.008, "bronze")
		dead_lantern(nm, h - V(0, 0, 0.09), 1.0, "glass_dead")
		# ribbons
		streamer(b, (sx * 0.12, 0.10, z - 0.10), (sx * 0.42, 0.85, -0.30), 1.05, 0.17, ((0.115, 0.030, 0.085), (0.250, 0.075, 0.165)), 13, 0.09, 1.0 + sx, "cloth_skin", None, True, 0.18)
	# four wings of old curtain: whole at the front edge, worn through in the middle, lace at the hem
	def wing(nm, sx, y0, span, sweep_, chord, drop, sc, seed):
		r0 = V(sx * 0.15, y0, z + 0.12)
		part(nm, b, r0)
		nu, nv = 34, 17
		def f(u, v):
			lead = r0 + V(sx * span * u, sweep_ * u ** 1.4 - 0.10 * math.sin(math.pi * u), 0.16 * math.sin(u * 2.6) - drop * u)
			ch = chord * (0.28 + 0.95 * math.sin(math.pi * min(1, 0.10 + 0.78 * u)) ** 0.8)
			scal = 1.0 - 0.20 * abs(math.sin(u * sc * math.pi)) ** 0.7 * step(0.55, 1.0, v)
			return lead + V(sx * 0.10 * v * u, ch * v * scal, 0.05 * math.sin(v * 5 + u * 9) * (0.4 + v) - 0.10 * v * v)
		G_ = [[f(i / nu, j / nv) for j in range(nv + 1)] for i in range(nu + 1)]
		def cr(i, j):
			u, v = (i + 0.5) / nu, (j + 0.5) / nv
			q = V(u * 6.0, v * 3.4, seed)
			if v < 0.24:
				return mix((0.055, 0.050, 0.070), (0.110, 0.100, 0.125), 0.5 + 0.5 * math.sin(u * 60 + v * 20))
			wn = noise.noise(q * 1.3)
			if 0.24 <= v < 0.55:
				if wn > 0.22 and u > 0.12:
					return False
				return mix((0.125, 0.030, 0.085), (0.215, 0.060, 0.140), 0.5 + 0.5 * noise.noise(q * 3))
			if v > 0.90 or u > 0.975:
				return (0.060, 0.050, 0.070)
			fl = math.sin(u * sc * math.pi * 2) * math.cos(v * 13) + 0.7 * math.sin(u * 47 + math.sin(v * 9) * 2.0) * math.sin(v * 17)
			if fl > 0.30:
				return (0.065, 0.055, 0.075)
			if wn > 0.30:
				return False
			return (0.36, 0.27, 0.29) if (i + j) % 2 else (0.27, 0.20, 0.225)
		pat = [[cr(i, j) for j in range(nv)] for i in range(nu)]
		lay(nm, "cloth_skin", G_, smooth=False, out=lambda c: V(0, 0, 1), crisp=lambda i, j: pat[i][j])
		lay(nm, "cloth_skin", [[q - V(0, 0, 0.012) for q in r_] for r_ in G_], smooth=False, out=lambda c: V(0, 0, -1), crisp=lambda i, j: False if pat[i][j] is False else tuple(x * 0.7 for x in pat[i][j]))
		tube(nm, "cloth_dark", [f(i / 14, 0.0) + V(0, 0, 0.01) for i in range(15)], [0.050 * (1 - 0.72 * i / 14) for i in range(15)], n=6)
		for k in range(1, int(sc) + 1):
			q = f(min(1.0, k / sc), 1.0)
			torus(nm, "bronze", 0.046, 0.012, q + V(0, 0.040, -0.01), rot=(20, 0, 0), seg=12, segr=5, tint=1.2)
		q = f(1.0, 0.0)
		torus(nm, "bronze", 0.046, 0.012, q + V(sx * 0.03, 0, 0), rot=(20, 0, 0), seg=12, segr=5, tint=1.2)
	for sx in (-1, 1):
		wing("wing_L" if sx < 0 else "wing_R", sx, -0.16, 1.62, -0.34, 0.66, 0.05, 6, 1.0 + sx)
		wing("hind_L" if sx < 0 else "hind_R", sx, 0.12, 1.30, 0.34, 0.52, 0.16, 5, 4.0 + sx)
	build_objects()
	def fly(k):
		w = lambda ph: S(ph, 30 * k)
		return {b: lambda ph: ((0, 0, S(ph, -0.09 * k, 0.05)), (S(ph, 3 * k) - 6, S(ph, 2), 0), None), "abdomen": lambda ph: (None, (S(ph, 8 * k, 0.2) - 4, 0, S(ph, 5, 0.3)), None),
			"wing_L": lambda ph: (None, (S(ph, 6 * k, 0.25), w(ph) + 6, 0), None), "wing_R": lambda ph: (None, (S(ph, 6 * k, 0.25), -w(ph) - 6, 0), None), "hind_L": lambda ph: (None, (0, w(ph - 0.08) * 0.85, 0), None), "hind_R": lambda ph: (None, (0, -w(ph - 0.08) * 0.85, 0), None),
			"lamp_L": lambda ph: (None, (S(ph, 14, 0.2), 0, 0), None), "lamp_R": lambda ph: (None, (S(ph, 14, 0.5), 0, 0), None)}
	anims({"fly": (18, fly(1.0)), "walk": (18, fly(1.0)), "idle": (26, fly(0.7))}, n=12)
	export("lacemoth", ao_dist=0.2)


kit.PAL.update({
	"shell_pearl": ((0.40, 0.40, 0.42), 0.30, 0.10, None, 0, 0.0),
	"ice_dark": ((0.095, 0.080, 0.125), 0.22, 0.20, None, 0, 0.0),
	"crystal_blackish": ((0.085, 0.072, 0.110), 0.30, 0.15, None, 0, 0.0),
	"flesh_pale": ((0.60, 0.48, 0.50), 0.70, 0.0, None, 0, 0.0),
	"ink": ((0.035, 0.022, 0.045), 0.60, 0.0, None, 0, 0.0), "cloth_dark": ((0.075, 0.068, 0.090), 0.92, 0.0, None, 0, 0.0),
	"cloth_skin": ((0.40, 0.40, 0.42), 0.90, 0.0, None, 0, 0.0),
})
ALL = {"moonammonite": moonammonite, "inkwell": inkwell, "lacemoth": lacemoth}
if __name__ == "__main__":
	which = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["all"]
	for k, fn in ALL.items():
		if "all" in which or k in which:
			fn()
