"""The Storm: a bird that was a weather vane, and what flies with it. Front = -Y; they hang at the height they fly."""
from kit import *
import kit
from critter import *
from skin import *
from towers import beam, bolt, lashing, wave
from deep import dead_lantern
from storm import band, shard

WHITE, WHITE2, SOOT, SOOT2 = (0.66, 0.62, 0.61), (0.80, 0.76, 0.72), (0.115, 0.105, 0.135), (0.185, 0.170, 0.205)
TEAL, TEAL2 = (0.020, 0.170, 0.150), (0.045, 0.300, 0.255)


def fan(p, c, n, r, name):
	"""a ring with six curved blades that turns in the wind"""
	c, n = V(c), V(n).normalized()
	cyl(p, "black", r * 0.90, 0.03, c - n * 0.05, n=22, rot=rot_to(n))
	torus(p, "brass_dull", r, r * 0.13, c, rot=rot_to(n), seg=26, segr=7, tint=1.1)
	for k in range(10):
		a = k * math.tau / 10
		s = n.orthogonal().normalized()
		u = n.cross(s)
		sphere(p, "brass", r * 0.045, c + (s * math.cos(a) + u * math.sin(a)) * r + n * r * 0.12, seg=6, rings=4)
	part(name, p, c)
	s = n.orthogonal().normalized()
	u = n.cross(s)
	for k in range(6):
		g, cc = [], []
		for i in range(6):
			t = i / 5
			a = k * math.tau / 6 + 0.75 * t ** 1.3
			w = 0.10 + 0.36 * math.sin(math.pi * min(1, 0.12 + t * 0.85))
			rr = r * (0.14 + 0.76 * t)
			g.append([c + (s * math.cos(a) + u * math.sin(a)) * rr + n * 0.005, c + (s * math.cos(a + w) + u * math.sin(a + w)) * rr + n * 0.045])
			cc.append([mix(TEAL2, (0.42, 0.24, 0.08), step(0.1, 0.5, noise.noise(V(i * 1.3, k * 2.0, 1)))), TEAL2])
		lay(name, "hull_teal", g, cc, smooth=False, out=lambda q: n)
	sphere(name, "brass", r * 0.17, c + n * 0.04, seg=11, rings=7)


def galebird():
	reset(940)
	part("root")
	z = 2.0
	b = "body"
	part(b, "root", (0, 0, z))
	part("head", b, (0, -0.95, z + 0.12))
	part("jaw", "head", (0, -1.42, z + 0.10))
	part("vane", b, (0, 1.05, z + 0.10))
	bk = Skin([(0, 1.30, z + 0.10, 0.16, 0.15, 0.15), (0, 0.95, z + 0.08, 0.30, 0.27, 0.26), (0, 0.45, z + 0.02, 0.42, 0.36, 0.38), (0, -0.15, z, 0.46, 0.40, 0.44), (0, -0.65, z + 0.05, 0.36, 0.33, 0.36), (0, -1.00, z + 0.13, 0.27, 0.27, 0.27)], fine=100)
	bk.lay(b, "flesh_skin", lambda q, u, a, n: mix(SOOT, SOOT2, 0.5 + fbm(q, 3)), 24, 24, caps=True)
	kit.R.seed(5)
	U = lambda y: 1 - bk.where(-1e9) if False else next((i / 100 for i in range(101) if bk.r[i][1] <= y), 1.0)
	def coat(p, at, nu, na, u0, u1, a0, a1, L, w, col, back, tilt=0.22):
		for i in range(nu):
			u = u0 + (u1 - u0) * i / max(1, nu - 1)
			for j in range(na):
				a = a0 + (a1 - a0) * (j + 0.5 + 0.5 * (i % 2 - 0.5)) / na
				q, n = at(u, a, 0.0)
				d = (V(back) - n * V(back).dot(n)).normalized()
				blade(p, q + n * 0.012, d + n * tilt + V(rnd(-0.1, 0.1), 0, 0), L * rnd(0.85, 1.15), w * rnd(0.9, 1.1), n, col(q, n), rows=4, both=False, bow=0.12)
	coat(b, bk.at, 5, 9, 0.10, 0.42, -0.2, math.pi + 0.2, 0.36, 0.19, lambda q, n: SOOT2 if rnd(0, 1) < 0.7 else SOOT, (0, 1, 0))
	coat(b, bk.at, 8, 10, 0.42, 0.98, -0.25, math.pi + 0.25, 0.36, 0.19, lambda q, n: mix(WHITE, WHITE2, rnd(0, 1)), (0, 1, 0))
	coat(b, bk.at, 5, 6, 0.30, 0.95, math.pi + 0.4, math.tau - 0.4, 0.30, 0.20, lambda q, n: SOOT2, (0, 1, 0), 0.12)
	# head and hooked beak
	hk = Skin([(0, -0.92, z + 0.14, 0.27, 0.26, 0.26), (0, -1.12, z + 0.20, 0.26, 0.25, 0.24), (0, -1.34, z + 0.22, 0.205, 0.19, 0.17), (0, -1.48, z + 0.20, 0.13, 0.13, 0.09)], fine=60)
	hk.lay("head", "flesh_skin", lambda q, u, a, n: WHITE, 12, 18, caps=True)
	coat("head", hk.at, 5, 8, 0.10, 0.80, -0.35, math.pi + 0.35, 0.24, 0.13, lambda q, n: mix(WHITE, WHITE2, rnd(0, 1)), (0, 1, 0), 0.3)
	up = Skin([(0, -1.36, z + 0.22, 0.155, 0.13, 0.045), (0, -1.56, z + 0.21, 0.125, 0.125, 0.04), (0, -1.78, z + 0.15, 0.085, 0.105, 0.05), (0, -1.93, z + 0.02, 0.052, 0.07, 0.05), (0, -1.96, z - 0.14, 0.022, 0.03, 0.03), (0, -1.93, z - 0.25, 0.005, 0.005, 0.005)], boxy=1.2, fine=60)
	gold = lambda q, u, a, n: mix((0.52, 0.345, 0.095), (0.12, 0.30, 0.235), step(0.10, 0.36, fbm(q, 4.0)) * 0.7)
	up.lay("head", "hull_gold", gold, 20, 14, caps=True)
	lo = Skin([(0, -1.34, z - 0.02, 0.12, 0.03, 0.07), (0, -1.55, z - 0.10, 0.09, 0.03, 0.06), (0, -1.74, z - 0.20, 0.045, 0.02, 0.04), (0, -1.84, z - 0.28, 0.006, 0.006, 0.006)], fine=40)
	lo.lay("jaw", "hull_gold", gold, 12, 12, caps=True)
	sphere("head", "gash", 1.0, (0, -1.45, z + 0.06), scale=(0.10, 0.18, 0.08), seg=10, rings=7)
	tube("jaw", "flesh_red", [V(0, -1.36, z + 0.02), V(0, -1.55, z - 0.04), V(0, -1.70, z - 0.10)], [0.05, 0.045, 0.012], n=7, tint=1.2)
	for sx in (-1, 1):
		for k in range(5):
			q = V(sx * (0.115 - 0.016 * k), -1.46 - 0.085 * k, z + 0.155 - 0.02 * k)
			tusk("head", [q, q + V(0, 0, -0.045), q + V(0, 0.01, -0.085)], 0.014, "ivory", "ivory", 0.5, 4)
		e = V(sx * 0.165, -1.36, z + 0.285)
		sphere("head", "ink", 0.062, e, seg=10, rings=7)
		sphere("head", "eye", 0.040, e + V(sx * 0.030, -0.018, 0.008), seg=9, rings=7)
		dye(slab("head", "hull_gold", [e + V(-sx * 0.05, -0.12, 0.00), e + V(sx * 0.01, -0.02, 0.055), e + V(sx * 0.05, 0.12, 0.075)], V(sx * 0.4, -0.2, 1), [0.03, 0.085, 0.05], 0.03, 0.0), (0.52, 0.35, 0.10))
		for k, (y, L_, h_) in enumerate(((-1.42, 0.34, 0.20), (-1.30, 0.50, 0.30), (-1.16, 0.40, 0.24))):
			q = V(sx * (0.10 + 0.045 * k), y, z + 0.34 + 0.05 * k)
			tusk("head", bez(q, q + V(sx * 0.05, 0.06, h_), q + V(sx * 0.10, L_, h_ * 1.02), 6), 0.050, "brass_dull", "brass", 0.6, 6)
		gash(b, bk.at, [(U(-0.55), 0.55 if sx > 0 else math.pi - 0.55), (U(-0.30), 0.30 if sx > 0 else math.pi - 0.30), (U(0.0), 0.50 if sx > 0 else math.pi - 0.50), (U(0.35), 0.30 if sx > 0 else math.pi - 0.30)], 0.10, 0.10, forks=2, seed=4 + sx)
		# legs
		nm = "leg_L" if sx < 0 else "leg_R"
		h = V(sx * 0.20, 0.10, z - 0.36)
		part(nm, b, h)
		coat(nm, Skin([(h.x, h.y, h.z + 0.10, 0.18, 0.18, 0.18), (h.x + sx * 0.03, h.y - 0.05, h.z - 0.20, 0.10, 0.10, 0.10)], up=(0, 1, 0), fine=20).at, 3, 7, 0.0, 0.9, 0, math.tau, 0.22, 0.14, lambda q, n: WHITE, (0, -0.1, -1), 0.2)
		an = h + V(sx * 0.06, -0.16, -0.46)
		tube(nm, "kelp_black", [h + V(0, 0, -0.10), an], [0.062, 0.045], n=7, smooth=False)
		for a in (-0.55, 0.0, 0.55, math.pi):
			o = V(math.sin(a), -math.cos(a), 0)
			kn = an + o * 0.13 + V(0, 0, 0.02)
			tube(nm, "kelp_black", [an, kn], [0.045, 0.036], n=6, smooth=False)
			band(nm, kn, o, 0.038, "brass_dull", 0.045)
			tusk(nm, bez(kn, kn + o * 0.12 + V(0, 0, 0.0), kn + o * 0.15 - V(0, 0, 0.18), 5), 0.036, "kelp_black", "kelp_black", 0.5, 6)
	# the wings, each in two pieces
	fans = []
	for sx in (-1, 1):
		side = "L" if sx < 0 else "R"
		wi, wo = "wing_" + side, "tipw_" + side
		r0 = V(sx * 0.34, -0.42, z + 0.16)
		el = V(sx * 1.62, -0.72, z + 0.34)
		part(wi, b, r0)
		part(wo, wi, el)
		bone_ = curve([tuple(r0), (sx * 0.95, -0.70, z + 0.32), tuple(el), (sx * 2.35, -0.42, z + 0.34), (sx * 3.05, 0.10, z + 0.24)], 40)
		at = lambda t: V(*bone_[min(40, max(0, int(round(t * 40))))])
		tube(wi, "flesh_skin", [at(i / 20) for i in range(11)], [0.17 - 0.004 * i for i in range(11)], n=8, tint=1.9)
		tube(wo, "flesh_skin", [at(0.5 + i / 20) for i in range(11)], [0.125 - 0.011 * i for i in range(11)], n=8, tint=1.9)
		def heading(t):
			a = 0.16 + 1.28 * step(0.40, 1.0, t)          # from straight back to straight out
			return V(sx * math.sin(a), math.cos(a), -0.05)
		# dark flight feathers below, white ones over them, then rows of coverts
		for lay_, (n_, L0, L1, w_, col, dz, off) in enumerate(((19, 1.05, 1.15, 0.21, SOOT2, -0.05, 0.10), (21, 0.86, 1.32, 0.20, WHITE, 0.02, 0.0), (20, 0.58, 0.72, 0.18, WHITE2, 0.07, -0.02), (18, 0.36, 0.42, 0.17, WHITE, 0.115, -0.05), (15, 0.22, 0.24, 0.15, WHITE2, 0.145, -0.08))):
			for k in range(n_):
				t = 0.03 + 0.95 * k / (n_ - 1)
				if lay_ in (2, 3) and 0.36 < t < 0.56 and lay_ == 3:
					continue
				q = at(t) + V(0, off, dz)
				d = heading(t) + V(0, 0, rnd(-0.03, 0.03))
				L_ = (L0 + (L1 - L0) * step(0.5, 1.0, t)) * (0.78 + 0.30 * math.sin(math.pi * min(1, t * 1.05 + 0.1))) * rnd(0.92, 1.08)
				c = tuple(x * rnd(0.88, 1.10) for x in [1, 1, 1])
				c = tuple(col[i] * c[0] for i in range(3))
				blade(wi if t < 0.5 else wo, q, d, L_, w_ * (1.15 if t > 0.75 else 1.0), (0, 0, 1), c, rows=6 if lay_ < 3 else 4, bow=0.10 if t < 0.6 else 0.03, both=lay_ < 2, tipcol=(0.52, 0.40, 0.26) if lay_ == 1 and k % 3 == 0 else None)
		# the fan let into the wing, on straps
		fc = at(0.46) + V(sx * 0.02, 0.36, 0.26)
		nn = V(sx * 0.10, 0.05, 1)
		fan(wi, fc, nn, 0.42, "fan_" + side)
		fans.append("fan_" + side)
		for a, L_ in ((math.radians(200), 0.62), (math.radians(20), 0.42), (math.radians(100), 0.30), (math.radians(270), 0.26)):
			o = V(math.cos(a) * sx * -1, math.sin(a), 0)
			q = fc + o * 0.42
			slab(wi, "brass_dull", [q - V(0, 0, 0.0), q + o * L_ * 0.5 - V(0, 0, 0.04), q + o * L_ - V(0, 0, 0.10)], (0, 0, 1), [0.13, 0.11, 0.05], 0.04, 0.0, 1.05)
			band(wi, q + o * L_ * 0.35, o, 0.075, "brass", 0.05)
		gash(wi, lambda u, v, l=0.0: (at(u) + V(0, v, 0.17 + l), V(0, 0, 1)), [(0.10, 0.05), (0.14, 0.18), (0.17, 0.30), (0.22, 0.46)], 0.075, 0.02, forks=1, seed=7 + sx)
		# banners on chains
		for q, d, L_, par in ((fc + V(sx * 0.10, 0.50, 0.0), (sx * 0.35, 1.0, -0.10), 1.25, wi), (fc + V(-sx * 0.34, 0.42, 0.0), (-sx * 0.05, 1.0, -0.12), 0.95, wi), (at(0.52) + V(0, -0.20, -0.02), (sx * 0.55, 0.65, -0.85), 1.15, wo)):
			chain(par, [q - V(*d).normalized() * 0.12, q], 0.045, 0.014, "brass_dull")
			streamer(par, q, d, L_, 0.30, (TEAL, TEAL2), 13, 0.09, 0.8 + sx + L_, "cloth_skin", None, True, 0.12)
			wv = q + V(*d).normalized() * L_ * 0.40 + V(0, 0, 0.055)
			wave(par, wv, (sx, 0, 0), (0, 1, 0), 0.13, "paint_cream", 0.017)
	# the vane it was, still bolted to it
	vn = "vane"
	c0 = V(0, 1.12, z + 0.10)
	d = V(0, 1, 0.16).normalized()
	P_ = lambda t: c0 + d * t
	for t0, t1, r in ((0.0, 0.28, 0.17), (0.28, 0.42, 0.21), (0.42, 1.25, 0.095), (1.25, 1.36, 0.135), (1.36, 1.95, 0.075), (1.95, 2.08, 0.125), (2.08, 2.55, 0.055)):
		tube(vn, "bell_green", [P_(t0), P_(t1)], r, n=12, smooth=False, tint=1.25)
		torus(vn, "brass", r * 1.08, 0.022, P_(t1), rot=rot_to(d), seg=16, segr=5)
	gl = P_(1.0)
	for ax in ((1, 0, 0), (0.4, 0.2, 1.0), (0.2, 1.0, 0.3)):
		hoop(vn, gl, ax, 0.29, 0.055, 0.03, "brass_dull", 26)
	for k in range(4):
		a = k * 1.571 + 0.6
		o = V(math.cos(a), 0, math.sin(a))
		tube(vn, "brass_dull", [P_(0.62) + o * 0.09, P_(0.66) + o * 0.19, P_(0.74) + o * 0.20, P_(0.76) + o * 0.14], [0.022, 0.020, 0.016, 0.006], n=5)
	x0 = P_(2.02)
	tube(vn, "brass_dull", [x0 + V(-0.36, 0, 0), x0 + V(0.36, 0, 0)], 0.032, n=7)
	tube(vn, "brass_dull", [x0, x0 + V(0, 0, 0.42)], 0.028, n=7)
	for sx in (-1, 1):
		dye(slab(vn, "hull_gold", [x0 + V(0, 0, 0.36), x0 + V(sx * 0.10, 0.02, 0.50), x0 + V(sx * 0.06, 0.04, 0.68)], (0, -1, 0), [0.03, 0.09, 0.01], 0.02, 0.0), (0.50, 0.34, 0.10))
	hd = [P_(2.45) + V(x, 0, 0) + d * y for x, y in ((0.0, 0.0), (0.24, -0.16), (0.0, 0.62), (-0.24, -0.16))]
	bm = bmesh.new()
	for off in (0.05, -0.05):
		mid = bm.verts.new(P_(2.55) + V(0, 0, off))
		vs = [bm.verts.new(q) for q in hd]
		for i in range(4):
			f = bm.faces.new((vs[i], vs[(i + 1) % 4], mid))
			f.normal_update()
			if f.normal.z * off < 0:
				f.normal_flip()
	kit._put(vn, bm, "brass", (0, 0, 0), (0, 0, 0), 1.05, False)
	fl = x0 + V(0.36, 0, 0)
	tube(vn, "brass_dull", [x0 + V(0.05, 0, 0.02), x0 + V(0.62, -0.30, 0.12)], 0.022, n=5)
	streamer(vn, x0 + V(0.30, -0.10, 0.06), (0.85, 0.15, -0.05), 1.05, 0.34, (TEAL, TEAL2), 13, 0.08, 2.2, "cloth_skin", None, True, 0.10)
	lamps = []
	for k, q in enumerate((x0 + V(-0.34, 0, 0), P_(1.62) + V(-0.09, 0, -0.04))):
		nm = "lamp%d" % k
		part(nm, vn, q)
		chain(nm, [q, q - V(0, 0, 0.16)], 0.045, 0.013, "brass_dull")
		dead_lantern(nm, q - V(0, 0, 0.14), 1.45, "glass_dead")
		lamps.append(nm)
	build_objects()
	def fly(k, glide=0.0):
		w = lambda ph: S(ph, 22 * k)
		d_ = {b: lambda ph: ((0, 0, S(ph, -0.16 * k, 0.04)), (S(ph, 2.5 * k), S(ph, 2, 0.3), 0), None), "head": lambda ph: (None, (S(ph, 4 * k, 0.2) + 4, 0, S(ph, 6, 0.4)), None), "jaw": lambda ph: (None, (7 + 5 * S(ph * 2), 0, 0), None), "vane": lambda ph: (None, (S(ph, 5 * k, 0.3), 0, S(ph, 5, 0.1)), None),
			"wing_L": lambda ph: (None, (0, w(ph) + 4 + glide, 0), None), "wing_R": lambda ph: (None, (0, -w(ph) - 4 - glide, 0), None), "tipw_L": lambda ph: (None, (0, w(ph - 0.13) * 1.2 - 3, 0), None), "tipw_R": lambda ph: (None, (0, -w(ph - 0.13) * 1.2 + 3, 0), None),
			"fan_L": lambda ph: (None, (0, 0, 720 * ph), None), "fan_R": lambda ph: (None, (0, 0, -720 * ph), None), "leg_L": lambda ph: (None, (30 + S(ph, 8), 0, 0), None), "leg_R": lambda ph: (None, (30 + S(ph, 8, 0.2), 0, 0), None)}
		for i, nm in enumerate(lamps):
			d_[nm] = lambda ph, i=i: (None, (S(ph, 16, i * 0.3), S(ph, 10, i * 0.2), 0), None)
		return d_
	gust = fly(1.5)
	gust["jaw"] = lambda ph: (None, (26, 0, 0), None)
	gust[b] = lambda ph: ((0, 0.25 * S(ph), S(ph, -0.2)), (-20 + S(ph, 6), 0, 0), None)
	anims({"fly": (34, fly(1.0)), "walk": (34, fly(1.0)), "idle": (46, fly(0.7)), "gust": (22, gust)}, n=16)
	export("galebird", ao_dist=0.4)


# ------------------------------------------------------------------ the umbrella bat
def brollybat():
	reset(950)
	part("root")
	z = 1.3
	b = "body"
	part(b, "root", (0, 0, z))
	part("handle", b, (0, 0.34, z - 0.16))
	F1, F2, FG = (0.105, 0.075, 0.120), (0.175, 0.125, 0.180), (0.46, 0.29, 0.10)
	bk = Skin([(0, 0.42, z - 0.05, 0.10, 0.10, 0.10), (0, 0.28, z - 0.02, 0.25, 0.23, 0.24), (0, 0.02, z, 0.33, 0.30, 0.32), (0, -0.22, z + 0.02, 0.31, 0.28, 0.29), (0, -0.42, z + 0.02, 0.24, 0.23, 0.22), (0, -0.54, z, 0.13, 0.13, 0.13)], fine=60)
	bk.lay(b, "flesh_skin", lambda q, u, a, n: F1, 18, 20, caps=True)
	kit.R.seed(4)
	def tuft(q, n):
		g = step(-0.22, -0.46, q.y) * step(0.36, 0.05, abs(q.x))
		return mix(mix(F1, F2, rnd(0, 1)), FG, g * (0.9 if q.z < z + 0.24 else 0.4))
	fur(b, bk.at, [((i + rnd(0, 1)) / 13 * 0.92 + 0.04, (j + 0.5 * (i % 2)) / 21 * math.tau + rnd(-0.1, 0.1), 1.0) for i in range(13) for j in range(21)], 0.15, 0.085, tuft, (0, 1, -0.1), 0.40)
	for sx in (-1, 1):
		# ears as big as its head
		e0 = V(sx * 0.13, -0.36, z + 0.20)
		f = Fin([e0 + V(-sx * 0.03, -0.03, 0), e0 + V(sx * 0.02, -0.02, 0.26), e0 + V(sx * 0.20, 0.06, 0.56)], [e0 + V(sx * 0.13, 0.02, -0.03), e0 + V(sx * 0.27, 0.06, 0.16), e0 + V(sx * 0.225, 0.075, 0.55)], 0.05, up=(-sx * 0.25, -1, 0.1), cup=-0.10)
		f.lay(b, "flesh_skin", lambda q, u, v, s: mix((0.40, 0.20, 0.19), (0.52, 0.30, 0.27), v) if s > 0 and 0.10 < v < 0.90 else F2, 14, 10)
		e = V(sx * 0.105, -0.545, z + 0.085)
		sphere(b, "ink", 0.052, e, seg=10, rings=7)
		sphere(b, "eye", 0.032, e + V(0, -0.028, 0.0), seg=8, rings=6)
		dye(slab(b, "flesh_skin", [e + V(-sx * 0.075, -0.045, -0.010), e + V(0, -0.050, 0.040), e + V(sx * 0.085, 0.0, 0.070)], (0, -1, 0.6), [0.02, 0.055, 0.03], 0.03, 0.0), F1)
		tusk(b, [V(sx * 0.045, -0.640, z - 0.055), V(sx * 0.047, -0.655, z - 0.10), V(sx * 0.044, -0.645, z - 0.145)], 0.013, "ivory", "ivory", 0.5, 5)
		tusk(b, [V(sx * 0.035, -0.635, z - 0.165), V(sx * 0.037, -0.65, z - 0.135), V(sx * 0.036, -0.645, z - 0.110)], 0.010, "ivory", "ivory", 0.5, 5)
		# arms
		s0 = V(sx * 0.26, -0.28, z - 0.10)
		el, wr = s0 + V(sx * 0.12, -0.10, -0.14), s0 + V(sx * 0.12, -0.24, -0.22)
		dye(tube(b, "flesh_skin", [s0, el, wr], [0.085, 0.065, 0.045], n=8), F2)
		for a in (-0.7, -0.2, 0.3, 0.8):
			o = V(math.sin(a), -math.cos(a), -0.2).normalized()
			dye(tube(b, "flesh_skin", [wr, wr + o * 0.09 + V(0, 0, 0.015), wr + o * 0.13], [0.028, 0.022, 0.016], n=5), F1)
			tusk(b, [wr + o * 0.12, wr + o * 0.18, wr + o * 0.20 - V(0, 0, 0.06)], 0.016, "kelp_black", "kelp_black", 0.5, 5)
	sphere(b, "flesh_pink", 1.0, (0, -0.605, z + 0.02), scale=(0.062, 0.040, 0.050), seg=10, rings=7)
	for sx in (-1, 1):
		sphere(b, "ink", 0.014, (sx * 0.022, -0.640, z + 0.025), seg=6, rings=5)
	sphere(b, "mouth", 1.0, (0, -0.575, z - 0.095), scale=(0.075, 0.060, 0.065), seg=11, rings=7)
	gash(b, bk.at, [(0.70, 1.75), (0.62, 1.55), (0.52, 1.70), (0.44, 1.50)], 0.060, 0.075, forks=2, seed=3)
	gash(b, bk.at, [(0.48, 0.55), (0.38, 0.40), (0.28, 0.55)], 0.050, 0.075, forks=1, seed=5)
	CR, CR2 = (0.265, 0.028, 0.055), (0.400, 0.065, 0.085)
	def panel(p, hub, tips, N, seed, holes=(), sag=0.06, up_=1):
		"""umbrella cloth between ribs that fan out from a hub: hollow hems with two gilt lines"""
		hub = V(hub)
		for k in range(len(tips) - 1):
			a, c_ = V(tips[k]), V(tips[k + 1])
			nu, nv = 13, 8
			g, col = [], []
			for i in range(nu + 1):
				u = i / nu
				row, cr = [], []
				for j in range(nv + 1):
					v = j / nv
					bow = math.sin(math.pi * v)
					uu = u * (1 - 0.20 * bow) + (0.03 * noise.noise(V(k * 3 + v * 9, seed, 1)) if i == nu else 0)
					q = hub.lerp(a, uu).lerp(hub.lerp(c_, uu), v) - V(0, 0, sag * bow * u * up_)
					row.append(q)
					cr.append(mix(CR, CR2, 0.5 + 0.5 * math.cos(v * math.tau)))
				g.append(row)
				col.append(cr)
			def cp(i, j, k=k):
				u, v = (i + 0.5) / nu, (j + 0.5) / nv
				if any(((u - hu) / wu) ** 2 + ((v - hv) / wv) ** 2 < 1 + 0.7 * noise.noise(V(i, j, seed)) for kk, hu, hv, wu, wv in holes if kk == k):
					return False
				if i in (nu - 1, nu - 3):
					return (0.50, 0.32, 0.10)
				if i in (nu - 5, nu - 6) and (j + k) % 3 == 1:
					return (0.44, 0.27, 0.09)
				return None
			lay(p, "cloth_skin", g, col, smooth=False, out=lambda q: V(0, 0, 1), crisp=cp)
			lay(p, "cloth_skin", [[q - V(0, 0, 0.012) for q in r_] for r_ in g], [[tuple(x * 0.55 for x in c) for c in r_] for r_ in col], smooth=False, out=lambda q: V(0, 0, -1), crisp=lambda i, j: False if cp(i, j) is False else None)
		for t_ in tips:
			t_ = V(t_)
			m = hub.lerp(t_, 0.55) + V(0, 0, 0.045)
			tube(p, "iron_dark", [hub, m, t_], [0.022, 0.018, 0.012], n=5)
			sphere(p, "brass_dull", 0.026, m, seg=8, rings=6, tint=1.1)
			tusk(p, [t_, t_ + (t_ - hub).normalized() * 0.07, t_ + (t_ - hub).normalized() * 0.13 - V(0, 0, 0.03)], 0.018, "brass_dull", "iron_dark", 0.5, 5)
	# the parasol on its back
	pc = V(0, 0.10, z + 0.56)
	tips = [pc + V(math.sin(a) * 0.50, math.cos(a) * 0.46, -0.22 - 0.03 * (k % 2)) for k, a in enumerate([i * math.tau / 9 for i in range(10)])]
	panel(b, pc, tips, 9, 3.0, holes=((3, 0.62, 0.5, 0.10, 0.22),), sag=-0.05)
	lathe(b, "brass_dull", [(0.10, -0.02), (0.11, 0.02), (0.05, 0.05), (0.03, 0.09), (0.055, 0.12), (0.03, 0.15), (0.02, 0.17), (0.0, 0.27)], pc, n=12, smooth=False, tint=1.15)
	for a, r in ((3.6, 1), (2.5, 1)):
		gash(b, lambda u, v, l=0.0: (pc + V(math.sin(v) * 0.50 * u, math.cos(v) * 0.46 * u, -0.22 * u + 0.03 + l), V(0, 0, 1)), [(0.35, a), (0.50, a + 0.12), (0.66, a), (0.84, a + 0.14)], 0.045, 0.01, forks=1, seed=int(a * 10))
	# wings: half an umbrella each, turned on an elbow
	for sx in (-1, 1):
		nm = "wing_L" if sx < 0 else "wing_R"
		r0 = V(sx * 0.20, 0.02, z + 0.16)
		part(nm, b, r0)
		hb = r0 + V(sx * 0.62, -0.16, 0.22)
		tube(nm, "iron_dark", [r0, r0.lerp(hb, 0.5) + V(0, 0, 0.02), hb], [0.050, 0.042, 0.036], n=7)
		sphere(nm, "brass_dull", 0.062, hb, seg=11, rings=7, tint=1.15)
		tp = [hb + V(sx * x, y, h) for x, y, h in ((0.18, -0.36, 0.10), (0.92, -0.32, 0.10), (0.98, 0.18, -0.04), (0.62, 0.66, -0.12), (0.12, 0.80, -0.14), (-0.42, 0.56, -0.14))]
		tube(nm, "iron_dark", [hb, tp[0], tp[0] + V(sx * 0.14, -0.06, 0.02), tp[0] + V(sx * 0.22, 0.02, -0.04)], [0.030, 0.024, 0.018, 0.004], n=6)
		panel(nm, hb, tp[1:], 5, 5.0 + sx, holes=((1, 0.55, 0.45, 0.13, 0.22), (2, 0.66, 0.55, 0.12, 0.16), (3, 0.60, 0.40, 0.09, 0.2)) if sx > 0 else ((1, 0.62, 0.55, 0.12, 0.2), (3, 0.6, 0.5, 0.12, 0.2)), sag=0.07)
		gash(nm, lambda u, v, l=0.0: (hb + (tp[1] - hb).lerp(tp[2] - hb, v) * u + V(0, 0, l), V(0, 0, 1)), [(0.35, 0.3), (0.48, 0.45), (0.60, 0.32), (0.74, 0.5)], 0.045, 0.012, forks=1, seed=8)
	# the crook of the handle for a tail
	h0 = V(0, 0.36, z - 0.16)
	tube("handle", "iron_dark", [h0, h0 + V(0, 0.16, -0.13)], 0.045, n=8)
	band("handle", h0 + V(0, 0.05, -0.04), V(0, 0.8, -0.6), 0.058, "brass_dull", 0.05)
	band("handle", h0 + V(0, 0.16, -0.13), V(0, 0.8, -0.6), 0.060, "brass_dull", 0.05)
	pts = [h0 + V(0, 0.16, -0.13)] + [h0 + V(0, 0.42 - math.cos(math.radians(a)) * -0.13 - 0.10, -0.42 - math.sin(math.radians(a)) * 0.13) for a in range(0, 215, 24)]
	hs = Skin([(q.x, q.y, q.z, 0.050, 0.050, 0.050) for q in pts], up=(1, 0, 0), fine=60)
	hs.lay("handle", "wood_skin", lambda q, u, a, n: mix((0.300, 0.050, 0.045), (0.42, 0.10, 0.07), 0.5 + fbm(q, 6)), 24, 10, caps=True)
	gash("handle", hs.at, [(0.18, 1.0), (0.32, 1.3), (0.48, 1.0), (0.62, 1.3)], 0.034, 0.006, forks=1, seed=9)
	build_objects()
	def fly(k):
		w = lambda ph: S(ph, 34 * k)
		return {b: lambda ph: ((0, 0, S(ph, -0.10 * k, 0.04)), (S(ph, 5 * k), S(ph, 3, 0.2), 0), None), "handle": lambda ph: (None, (S(ph, 14 * k, 0.2), 0, S(ph, 8, 0.4)), None),
			"wing_L": lambda ph: (None, (S(ph, 8, 0.25), w(ph) + 4, 0), (1 - 0.10 * max(0, S(ph, 1, 0.5)), 1, 1)), "wing_R": lambda ph: (None, (S(ph, 8, 0.25), -w(ph) - 4, 0), (1 - 0.10 * max(0, S(ph, 1, 0.5)), 1, 1))}
	anims({"fly": (13, fly(1.0)), "walk": (13, fly(1.0)), "idle": (18, fly(0.8))}, n=12)
	export("brollybat", ao_dist=0.2)


# ------------------------------------------------------------------ the whistle bird
def whistlebird():
	reset(960)
	part("root")
	z = 1.3
	b = "body"
	part(b, "root", (0, 0, z))
	part("tail", b, (0, 0.42, z + 0.02))
	core = Skin([(0, 0.62, z + 0.02, 0.08, 0.06, 0.06), (0, 0.30, z, 0.19, 0.16, 0.17), (0, -0.05, z, 0.25, 0.21, 0.23), (0, -0.35, z + 0.03, 0.21, 0.19, 0.19), (0, -0.56, z + 0.05, 0.15, 0.14, 0.14)], fine=50)
	core.lay(b, "gloom_skin", lambda q, u, a, n: mix((0.085, 0.020, 0.150), (0.260, 0.060, 0.460), step(0.0, 0.3, fbm(q, 5))), 16, 16, caps=True)
	grey = lambda: rnd(0.78, 1.15)
	kit.R.seed(7)
	def plank(p, a, c, w, up_, mat="wood_ashen", th=0.045, point=0.30):
		shard(p, a, c, w, th, mat, up_, 0.045, point)
	for i in range(6):
		u = 0.10 + 0.145 * i
		for j in range(9):
			a = -0.55 + (math.pi + 1.1) * (j + 0.5 * (i % 2)) / 8.5
			q, n = core.at(u, a, 0.012)
			d = (V(0, 1, 0) - n * n.y).normalized() + n * 0.10
			plank(b, q - d * 0.08, q + d * rnd(0.24, 0.34), rnd(0.10, 0.145), tuple(n), "wood_ashen" if rnd(0, 1) < 0.8 else "driftwood")
	for j in range(5):
		a = math.pi + 0.5 + 0.55 * j
		q, n = core.at(0.45, a, 0.012)
		plank(b, q - V(0, 0.22, 0), q + V(0, 0.32, 0), 0.13, tuple(n))
	hd = Skin([(0, -0.48, z + 0.06, 0.16, 0.15, 0.15), (0, -0.64, z + 0.08, 0.165, 0.15, 0.14), (0, -0.80, z + 0.06, 0.12, 0.11, 0.11)], fine=30)
	hd.lay(b, "wood_skin", lambda q, u, a, n: (0.26, 0.24, 0.25), 8, 14, caps=True)
	for i in range(3):
		for j in range(7):
			a = -0.3 + (math.pi + 0.6) * (j + 0.5 * (i % 2)) / 6.5
			q, n = hd.at(0.18 + 0.26 * i, a, 0.010)
			d = (V(0, 1, 0) - n * n.y).normalized() + n * 0.18
			plank(b, q - d * 0.05, q + d * rnd(0.18, 0.26), rnd(0.075, 0.11), tuple(n))
	for sx in (-1, 1):
		e = V(sx * 0.125, -0.735, z + 0.115)
		sphere(b, "eye_dark", 0.050, e, seg=11, rings=8)
		sphere(b, "eye", 0.030, e + V(sx * 0.022, -0.014, 0.004), seg=8, rings=6)
		plank(b, e + V(-sx * 0.055, -0.115, 0.015), e + V(sx * 0.055, 0.14, 0.085), 0.095, (sx * 0.35, -0.2, 1), "wood_ashen", 0.035, 0.4)
		# legs of stick and cord
		h = V(sx * 0.13, 0.02, z - 0.20)
		k_ = h + V(sx * 0.05, -0.12, -0.16)
		ft = k_ + V(0, -0.06, -0.16)
		tube(b, "driftwood", [h, k_, ft], [0.042, 0.034, 0.030], n=6, smooth=False)
		lashing(b, k_, (0, 0.3, 1), 0.045, 4, 0.014)
		for a in (-0.6, 0.0, 0.6, math.pi):
			o = V(math.sin(a), -math.cos(a), 0)
			tube(b, "driftwood", [ft, ft + o * 0.08], [0.028, 0.026], n=5, smooth=False)
			tusk(b, bez(ft + o * 0.07, ft + o * 0.15, ft + o * 0.16 - V(0, 0, 0.11), 4), 0.022, "kelp_black", "kelp_black", 0.5, 5)
	# the whistle it breathes through
	w0 = V(0, -0.76, z + 0.05)
	d = V(0, -1, -0.10).normalized()
	cop = lambda q, h, a: mix(mix((0.40, 0.185, 0.080), (0.54, 0.280, 0.130), 0.5 + fbm(q, 5) * 1.3), (0.100, 0.300, 0.255), step(0.08, 0.34, fbm(q, 4, 5)) * 0.85)
	pipe(b, w0, d, 0.44, 0.105, cop, inside=(0.05, 0.03, 0.02), mat="hull_copper", n=16, rag=0.0, flare=0.45, wall=0.14, rings=6, up=(0, 0, 1))
	band(b, w0 + d * 0.05, d, 0.120, "copper_old", 0.10)
	for k in range(9):
		a = k * math.tau / 9
		sphere(b, "copper_old", 0.013, w0 + d * 0.05 + V(math.cos(a), 0, math.sin(a)) * 0.132, seg=6, rings=4)
	box(b, "black", (0.115, 0.052, 0.030), w0 + d * 0.20 + V(0, 0, 0.103), (-6, 0, 0), bevel=0.0)
	box(b, "copper_old", (0.135, 0.040, 0.028), w0 + d * 0.165 + V(0, 0, 0.118), (-26, 0, 0), bevel=0.005)
	# wings and tail of ship's plank, tied on
	def wrap(p, c, d_, r, n_=4):
		lashing(p, c, d_, r, n_, 0.018)
	for sx in (-1, 1):
		nm, tp = ("wing_L", "tipw_L") if sx < 0 else ("wing_R", "tipw_R")
		r0 = V(sx * 0.18, -0.12, z + 0.08)
		el = V(sx * 0.80, -0.20, z + 0.16)
		part(nm, b, r0)
		part(tp, nm, el)
		tube(nm, "gloom_skin2", [r0, r0.lerp(el, 0.5) + V(0, 0.03, 0), el], [0.09, 0.085, 0.07], n=7)
		tube(tp, "gloom_skin2", [el, el + V(sx * 0.35, 0.08, 0.02)], [0.07, 0.04], n=7)
		for k in range(4):
			plank(nm, r0 + V(sx * 0.02, 0.09 * k - 0.13, 0.055 - 0.012 * k), el + V(sx * rnd(0.02, 0.10), 0.085 * k - 0.12, 0.05 - 0.010 * k), 0.115, (0, 0.05, 1), "wood_ashen" if k != 2 else "driftwood", 0.045, 0.75)
		for k in range(5):
			t = 0.10 + 0.19 * k
			q = r0.lerp(el, t) + V(0, 0.16, 0.0)
			plank(nm, q - V(0, 0.10, 0), q + V(sx * (0.05 + 0.10 * k), 0.34 + 0.05 * k, -0.03), 0.125, (0, 0, 1), "wood_blue" if k == 3 else "wood_ashen")
		for k in range(8):
			a = 0.25 + 1.32 * k / 7
			dd = V(sx * math.sin(a), math.cos(a), 0.02)
			q = el + V(sx * 0.10, 0.02, 0.035 - 0.006 * k)
			plank(tp, q, q + dd * (0.56 + 0.42 * k / 7), 0.135, (0, 0, 1), "wood_blue" if k in (5, 3) else ("driftwood" if k == 1 else "wood_ashen"), 0.045, 0.38)
		for k in range(4):
			a = 0.85 + 0.62 * k / 3
			q = el + V(sx * 0.06, -0.03, 0.075)
			plank(tp, q, q + V(sx * math.sin(a), math.cos(a), 0.04) * (0.40 + 0.08 * k), 0.12, (0, 0, 1), "wood_ashen", 0.04, 0.5)
		for t in (0.22, 0.52):
			wrap(nm, r0.lerp(el, t), el - r0, 0.125, 3)
		wrap(nm, r0.lerp(el, 0.80), el - r0, 0.115, 4)
		c = el + V(sx * 0.12, 0.05, 0.02)
		slab(tp, "copper_old", [c + V(0, -0.17, 0.06), c + V(sx * 0.03, 0.0, 0.10), c + V(sx * 0.02, 0.20, 0.07)], (0, 0, 1), 0.13, 0.03, 0.0, 1.0)
		for y in (-0.10, 0.12):
			sphere(tp, "copper_old", 0.020, c + V(sx * 0.02, y, 0.135), seg=7, rings=5, tint=1.4)
	t0 = V(0, 0.42, z + 0.03)
	for k in range(7):
		a = -0.62 + 1.24 * k / 6
		plank("tail", t0 + V(0.03 * (k - 3), 0, 0.02 + 0.012 * (3 - abs(k - 3))), t0 + V(math.sin(a), math.cos(a), 0.03) * rnd(0.56, 0.74), 0.13, (0, 0, 1), "wood_blue" if k == 4 else "wood_ashen", 0.045, 0.45)
	wrap("tail", t0 + V(0, 0.12, 0), V(0, 1, 0), 0.115, 4)
	slab("tail", "copper_old", [t0 + V(-0.17, 0.30, 0.055), t0 + V(0, 0.33, 0.075), t0 + V(0.17, 0.30, 0.055)], (0, 0, 1), 0.075, 0.02, 0.0, 1.0)
	build_objects()
	def fly(k):
		w = lambda ph: S(ph, 28 * k)
		return {b: lambda ph: ((0, 0, S(ph, -0.09 * k, 0.04)), (S(ph, 3 * k), S(ph, 3, 0.3), 0), None), "tail": lambda ph: (None, (S(ph, 10 * k, 0.3), 0, S(ph, 6, 0.1)), None),
			"wing_L": lambda ph: (None, (0, w(ph) + 3, 0), None), "wing_R": lambda ph: (None, (0, -w(ph) - 3, 0), None), "tipw_L": lambda ph: (None, (0, w(ph - 0.14) * 0.9, 0), None), "tipw_R": lambda ph: (None, (0, -w(ph - 0.14) * 0.9, 0), None)}
	blow = fly(0.6)
	blow[b] = lambda ph: ((0, 0.08 * S(ph * 6), 0), (14 + S(ph * 6, 2), 0, 0), None)
	anims({"fly": (16, fly(1.0)), "walk": (16, fly(1.0)), "idle": (24, fly(0.7)), "blow": (20, blow)}, n=12)
	export("whistlebird", ao_dist=0.2)


# ------------------------------------------------------------------ the storm-cloud ram
def cloudram():
	reset(970)
	part("root")
	z = 1.45
	b = "body"
	part(b, "root", (0, 0, z))
	part("head", b, (0, -0.55, z - 0.10))
	part("bolt", b, (0.10, 0.72, z - 0.05))
	LOW, HIGH = (0.120, 0.115, 0.165), (0.500, 0.475, 0.480)
	kit.R.seed(3)
	Z = dict(z0=z - 0.70, z1=z + 0.85)
	puff(b, (0, 0.10, z), 0.66, LOW, HIGH, lumpy=0.12, seg=18, rings=11, **Z)
	g = math.pi * (3 - math.sqrt(5))
	for i in range(34):
		zz = 1 - (i + 0.5) / 34 * 2
		r = math.sqrt(1 - zz * zz)
		a = g * i + 0.4
		d = V(math.cos(a) * r, math.sin(a) * r, zz)
		if d.y < -0.60 and zz < 0.35:
			continue
		puff(b, V(0, 0.10, z) + V(d.x * 0.64, d.y * 0.62, d.z * 0.58), rnd(0.25, 0.37), LOW, HIGH, lumpy=0.14, seg=11, rings=7, **Z)
	for c, n, r, h, st in (((0.02, -0.42, z + 0.62), (0, -1, 0.7), 0.24, 1, 0.4), ((-0.42, -0.10, z + 0.62), (-0.6, -0.5, 1), 0.20, -1, 1.0), ((0.44, -0.02, z + 0.60), (0.6, -0.4, 1), 0.20, 1, 2.0), ((0.05, 0.25, z + 0.86), (0, -0.4, 1), 0.23, -1, 0.0), ((-0.70, 0.25, z + 0.18), (-1, -0.3, 0.4), 0.19, 1, 0.7), ((0.72, 0.28, z + 0.15), (1, -0.3, 0.4), 0.19, -1, 0.7)):
		swirl(b, c, n, r, 0.085, tuple(x * 1.08 for x in HIGH), hand=h, start=st)
	# the face, in a very bad mood
	hd = "head"
	FD, FD2 = (0.105, 0.090, 0.115), (0.185, 0.155, 0.180)
	fk = Skin([(0, -0.38, z - 0.10, 0.34, 0.28, 0.26), (0, -0.58, z - 0.12, 0.33, 0.26, 0.25), (0, -0.72, z - 0.18, 0.24, 0.17, 0.17), (0, -0.86, z - 0.24, 0.185, 0.125, 0.135), (0, -0.95, z - 0.26, 0.12, 0.085, 0.10)], fine=60, bump=lambda u, a, q: 0.010 * noise.noise(q * 7))
	fk.lay(hd, "flesh_skin", lambda q, u, a, n: mix(FD, FD2, 0.5 + fbm(q, 3) + 0.3 * step(0.5, 1.0, u)), 20, 20, caps=True)
	for sx in (-1, 1):
		sphere(hd, "ink", 1.0, (sx * 0.060, -0.945, z - 0.215), scale=(0.030, 0.022, 0.020), seg=8, rings=6)
		tube(hd, "ink", [V(0, -0.965, z - 0.335), V(sx * 0.055, -0.95, z - 0.315), V(sx * 0.105, -0.90, z - 0.345)], [0.010, 0.012, 0.004], n=5)
		e = V(sx * 0.185, -0.715, z - 0.035)
		sphere(hd, "ink", 1.0, e, scale=(0.085, 0.040, 0.045), rot=(0, sx * 16, sx * 25), seg=11, rings=7)
		sphere(hd, "eye", 0.028, e + V(0, -0.030, -0.004), seg=8, rings=6)
		for k in range(4):
			t = k / 3
			puff(hd, V(sx * (0.07 + 0.27 * t), -0.80 + 0.17 * t, z + 0.035 + 0.075 * t), 0.075 + 0.022 * math.sin(math.pi * t), LOW, HIGH, lumpy=0.1, seg=9, rings=6, z0=z - 0.10, z1=z + 0.22)
		gash(hd, fk.at, [(0.18, 0.15 if sx > 0 else 3.0), (0.34, 0.0 if sx > 0 else 3.14), (0.50, 0.25 if sx > 0 else 2.9), (0.62, 0.0 if sx > 0 else 3.14)], 0.045, 0.008, forks=1, seed=5 + sx)
		# horns of beaten copper
		hn = "horn_L" if sx < 0 else "horn_R"
		part(hn, hd, (sx * 0.40, -0.45, z + 0.18))
		cop = lambda q, u, a, n: mix(mix((0.36, 0.150, 0.060), (0.56, 0.270, 0.115), 0.5 + fbm(q, 4) * 1.3), (0.125, 0.320, 0.260), step(0.10, 0.34, fbm(q, 3.2, 6)) * 0.85)
		sk = whorl(hn, (sx * 0.60, -0.62, z + 0.08), (sx * 0.42, -1.0, 0.20), 0.335, 0.215, 1.18, cop, "hull_copper", hand=-sx, start=math.radians(108 if sx > 0 else 72), shrink=0.72, rise=0.16, nu=64, nv=11, ribs=13, deep=0.18, boxy=0.75)
		pts = [sk.at(0.17, k * math.tau / 14, 0.018) for k in range(15)]
		slab(hn, "bell_green", [q for q, _ in pts], [n for _, n in pts], 0.085, 0.03, 0.0, 1.3)
		for k in range(0, 14, 3):
			sphere(hn, "copper_old", 0.024, pts[k][0] + pts[k][1] * 0.035, seg=7, rings=5, tint=1.4)
		# hooves
		lg = "foot_L" if sx < 0 else "foot_R"
		q = V(sx * 0.24, -0.46, z - 0.58)
		part(lg, b, q + V(0, 0, 0.10))
		for k in range(4):
			puff(lg, q + V(math.cos(k * 1.571) * 0.07, math.sin(k * 1.571) * 0.07, 0.02), 0.115, LOW, HIGH, seg=9, rings=6, z0=z - 0.8, z1=z + 0.2)
		dye(tube(lg, "flesh_skin", [q, q - V(0, 0.02, 0.16)], [0.070, 0.062], n=8), FD2)
		for s_ in (-1, 1):
			tube(lg, "hoof", [q + V(s_ * 0.030, -0.03, -0.13), q + V(s_ * 0.036, -0.055, -0.20), q + V(s_ * 0.030, -0.075, -0.255)], [0.036, 0.042, 0.020], n=7)
		# two silly little wings
		wn = "wing_L" if sx < 0 else "wing_R"
		r0 = V(sx * 0.42, 0.10, z + 0.62)
		part(wn, b, r0)
		for lay_, (n_, L_, w_, dz) in enumerate(((5, 0.52, 0.135, 0.0), (4, 0.34, 0.12, -0.04), (3, 0.20, 0.10, -0.07))):
			for k in range(n_):
				a = math.radians(74 - 25 * k)
				blade(wn, r0 + V(sx * 0.03 * k, dz, -0.02 * k), V(sx * math.cos(a), 0.18, math.sin(a)), L_ * (1 - 0.13 * k), w_, (-sx * 0.25, -1, 0.35), (0.70, 0.66, 0.60) if lay_ % 2 == 0 else (0.80, 0.76, 0.69), rows=5, bow=-0.05, back=0.8)
	for q0, q1, w in (((-0.30, -0.42, z + 0.42), (-0.12, -0.52, z + 0.20), 0.07), ((0.22, -0.40, z + 0.55), (0.30, -0.20, z + 0.78), 0.07), ((0.52, -0.22, z - 0.25), (0.38, -0.42, z - 0.42), 0.06), ((-0.62, -0.05, z + 0.32), (-0.52, -0.30, z + 0.10), 0.07)):
		pts = [V(*q0).lerp(V(*q1), t) for t in (0, 0.33, 0.66, 1)]
		o = lambda u, v, l=0.0: (lambda q: (q + (q - V(0, 0.10, z)).normalized() * (0.075 + l), (q - V(0, 0.10, z)).normalized()))(V(*q0).lerp(V(*q1), max(0.0, min(1.0, u))) + V(max(-0.12, min(0.12, v)), 0, max(-0.12, min(0.12, v)) * 0.5))
		gash(b, o, [(0.0, 0.0), (0.3, 0.05), (0.65, -0.03), (1.0, 0.03)], w, 0.02, forks=1, seed=int(w * 100 + q0[0] * 10))
	# a bolt of lightning, gone dark, for a tail
	c = V(0.10, 0.66, z - 0.05)
	zig = [c, c + V(0.10, 0.22, 0.10), c + V(0.16, 0.36, -0.02), c + V(0.30, 0.56, 0.20), c + V(0.30, 0.72, 0.30)]
	for a, d_ in zip(zig, zig[1:]):
		beam("bolt", a, d_, 0.10, 0.085, "crystal_blackish", up=(1, 0, 0.2))
	for tp in (V(0.16, 0.36, 0.20), V(0.40, 0.18, 0.30)):
		dye(slab("bolt", "ice_dark", [zig[-1] - V(0, 0.05, 0.02), zig[-1] + tp * 0.5, zig[-1] + tp], (1, 0, 0.3), [0.10, 0.14, 0.01], 0.06, 0.0), (0.095, 0.080, 0.125))
	tube("bolt", "vein_hot", [q + V(0.055, 0, 0.01) for q in zig], [0.010, 0.016, 0.016, 0.014, 0.004], n=4)
	build_objects()
	def go(k):
		return {b: lambda ph: ((0, 0, S(ph, 0.10 * k)), (S(ph, 3 * k, 0.2), S(ph, 4 * k), 0), (1 + 0.02 * S(ph * 2), 1 + 0.02 * S(ph * 2), 1 - 0.025 * S(ph * 2))), "head": lambda ph: (None, (S(ph, 5 * k, 0.3), S(ph, 3 * k), S(ph, 5 * k, 0.1)), None), "bolt": lambda ph: (None, (S(ph * 2, 9 * k), 0, S(ph, 16 * k, 0.2)), None),
			"wing_L": lambda ph: (None, (0, S(ph * 4, 26), 0), None), "wing_R": lambda ph: (None, (0, -S(ph * 4, 26), 0), None), "foot_L": lambda ph: (None, (S(ph, 14 * k), 0, 0), None), "foot_R": lambda ph: (None, (S(ph, 14 * k, 0.5), 0, 0), None)}
	butt = go(0.6)
	e_ = lambda ph: math.sin(math.pi * 2 * ph)
	butt[b] = lambda ph: ((0, 0.45 * max(0, e_(ph)) - 0.8 * max(0, -e_(ph)), 0.1 * max(0, e_(ph))), (-14 * max(0, e_(ph)) + 24 * max(0, -e_(ph)), 0, 0), None)
	anims({"fly": (40, go(1.0)), "walk": (40, go(1.0)), "idle": (56, go(0.7)), "butt": (26, butt)}, n=16)
	export("cloudram", ao_dist=0.3)


# ------------------------------------------------------------------ the circus fish
def tentfish():
	"""a flying fish, red over silver, with the big top for wings"""
	reset(980)
	part("root")
	z = 0.55
	part("body", "root", (0, 0, z))
	part("tail1", "body", (0, 0.36, z))
	part("tail2", "tail1", (0, 0.74, z + 0.02))
	sk = Skin([(0, -0.74, z - 0.02, 0.025, 0.03, 0.03), (0, -0.70, z - 0.01, 0.070, 0.060, 0.055), (0, -0.56, z + 0.01, 0.115, 0.115, 0.100), (0, -0.32, z + 0.01, 0.135, 0.145, 0.135), (0, 0.02, z, 0.125, 0.130, 0.130), (0, 0.40, z, 0.090, 0.095, 0.095), (0, 0.72, z + 0.01, 0.052, 0.055, 0.055), (0, 0.98, z + 0.03, 0.026, 0.030, 0.030)], fine=140)
	U = sk.where
	def paint(q, u, a, n):
		t = math.sin(a)
		red = mix((0.40, 0.035, 0.030), (0.62, 0.105, 0.045), step(-0.2, -0.6, q.y) * 0.8 + 0.2 * noise.noise(q * 9))
		sil = mix((0.38, 0.42, 0.50), (0.62, 0.63, 0.64), step(0.1, -0.6, t))
		return mix(sil, red, step(0.18, 0.55, t))
	sk.lay("body", "shell_fish", paint, 34, 26, 0.0, U(0.40))
	sk.lay("tail1", "shell_fish", paint, 12, 20, U(0.30), U(0.78))
	sk.lay("tail2", "shell_fish", paint, 8, 14, U(0.68), 1.0, caps=True)
	kit.R.seed(3)
	for nm, a, b_, nu, w in (("body", -0.40, 0.32, 13, 0.060), ("tail1", 0.36, 0.72, 7, 0.046)):
		scales(nm, sk, U(a), U(b_), nu, [k * math.tau / 15 for k in range(15)], (b_ - a) / nu * 1.25, w, lambda q, u, a_, n: tuple(min(1, x * 1.12) for x in paint(q, u, a_, n)), "shell_fish", 0.006, True, 0.45)
	for sx in (-1, 1):
		A = (lambda d: math.radians(d)) if sx < 0 else (lambda d: math.radians(180 - d))
		tube("body", "silver", [sk.at(U(-0.42 + 0.03 * (1 - (d / 60) ** 2)), A(d - 4), 0.003)[0] for d in range(-60, 61, 15)], [0.012 * (0.4 + 0.6 * math.cos(math.radians(d))) for d in range(-60, 61, 15)], n=5)
		tube("body", "mouth", [sk.at(U(y), A(d), 0.001)[0] for y, d in ((-0.735, -4), (-0.70, -12), (-0.655, -16), (-0.62, -14))], [0.012, 0.014, 0.011, 0.004], n=5)
		e, n = sk.at(U(-0.575), A(24), -0.004)
		sphere("body", "eye_dark", 1.0, e, scale=(0.024, 0.044, 0.044), seg=12, rings=8)
		torus("body", "eye_gold", 0.033, 0.012, e + n * 0.010, rot=rot_to(n), seg=14, segr=6)
		sphere("body", "white", 0.008, e + n * 0.023 + V(0, -0.012, 0.014), seg=6, rings=5)
	RD, CM, NV = (0.44, 0.040, 0.035), (0.74, 0.66, 0.50), (0.035, 0.060, 0.170)
	def top_(u, v, n_=9, tip=0.80):
		if u > tip + 0.10 * (v - 0.2):
			return NV
		return RD if int(v * n_) % 2 == 0 else CM
	def big(p, lead, trail, nu, nv, n_, tip, up=(0, 0, 1), th=0.022, rag=0.07, seed=1.0):
		f = Fin(lead, trail, th, up=up, ragged=rag, seed=seed, cup=0.05)
		f.lay(p, "flesh_skin", None, nu, nv, crisp=lambda u, v, s: tuple(x * (0.90 + 0.16 * math.sin(v * nv * math.pi)) for x in top_(u + 0.5 / nu, min(0.999, v + 0.5 / nv), n_, tip)))
		tube(p, "shell_fishred", [f.at(i / 12, 0.0)[0] for i in range(13)], [0.016 * (1 - 0.8 * i / 12) for i in range(13)], n=5)
		for k in range(1, n_, 2):
			tube(p, "shell_fishred", [f.at(i / 7, k / n_, 0.0)[0] for i in range(1, 7)], [0.007, 0.007, 0.006, 0.005, 0.004, 0.002], n=4)
		return f
	for sx in (-1, 1):
		nm = "wing_L" if sx < 0 else "wing_R"
		r0 = V(sx * 0.10, -0.32, z + 0.03)
		part(nm, "body", r0)
		big(nm, [r0 + V(0, -0.03, 0), r0 + V(sx * 0.42, -0.20, 0.10), r0 + V(sx * 0.88, -0.10, 0.16), r0 + V(sx * 1.24, 0.26, 0.13)], [r0 + V(0, 0.09, 0), r0 + V(sx * 0.16, 0.42, 0.02), r0 + V(sx * 0.62, 0.55, 0.08), r0 + V(sx * 1.20, 0.34, 0.12)], 22, 27, 9, 0.78, seed=2.0 + sx)
		q = V(sx * 0.07, -0.30, z - 0.10)
		big("body", [q, q + V(sx * 0.10, 0.02, -0.12), q + V(sx * 0.20, 0.12, -0.25)], [q + V(0, 0.07, 0), q + V(sx * 0.05, 0.16, -0.10), q + V(sx * 0.13, 0.25, -0.24)], 8, 9, 3, 1.2, seed=4.0)
	big("body", [(0, 0.06, z + 0.12), (0, 0.14, z + 0.26), (0, 0.30, z + 0.40)], [(0, 0.34, z + 0.09), (0, 0.35, z + 0.17), (0, 0.36, z + 0.30)], 10, 10, 3, 1.2, (1, 0, 0), 0.018, 0.12, 5.0)
	big("tail1", [(0, 0.48, z - 0.08), (0, 0.55, z - 0.15), (0, 0.66, z - 0.20)], [(0, 0.62, z - 0.06), (0, 0.66, z - 0.10), (0, 0.72, z - 0.16)], 6, 6, 3, 1.2, (1, 0, 0), 0.014, 0.1, 6.0)
	for sg in (-1, 1):
		big("tail2", [(0, 0.94, z + 0.03 + sg * 0.028), (0, 1.08, z + sg * 0.17), (0, 1.32, z + sg * 0.40), (0, 1.62, z + sg * 0.52)], [(0, 1.00, z + 0.03), (0, 1.14, z + sg * 0.09), (0, 1.32, z + sg * 0.24), (0, 1.60, z + sg * 0.49)], 16, 6, 2, 0.70, (1, 0, 0), 0.020, 0.06, 7.0 + sg)
	build_objects()
	def sway(k, fl):
		return {"body": lambda ph: ((0, 0, S(ph, -0.05 * fl / 20)), (S(ph, 4), 0, S(ph, -k * 0.4)), None), "tail1": lambda ph: (None, (0, 0, S(ph, k * 0.9, -0.12)), None), "tail2": lambda ph: (None, (0, 0, S(ph, k * 1.5, -0.25)), None),
			"wing_L": lambda ph: (None, (0, S(ph, fl) + 6, 0), None), "wing_R": lambda ph: (None, (0, -S(ph, fl) - 6, 0), None)}
	anims({"fly": (18, sway(9, 24)), "swim": (24, sway(13, 9)), "walk": (20, sway(12, 14)), "idle": (40, sway(7, 7)), "happy": (14, sway(16, 30))}, n=14)
	export("tentfish", ao_dist=0.2)


kit.PAL.update({
	"hull_teal": ((0.05, 0.28, 0.24), 0.62, 0.25, None, 0, 0.0), "hull_gold": ((0.52, 0.35, 0.10), 0.62, 0.25, None, 0, 0.0), "hull_copper": ((0.46, 0.22, 0.10), 0.62, 0.25, None, 0, 0.0),
	"wood_ashen": ((0.375, 0.350, 0.350), 0.90, 0.0, None, 0, 0.0),
	"copper_old": ((0.42, 0.20, 0.095), 0.62, 0.25, None, 0, 0.0),
	"iron_dark": ((0.085, 0.085, 0.105), 0.50, 0.30, None, 0, 0.0),
	"flesh_pink": ((0.56, 0.30, 0.30), 0.70, 0.0, None, 0, 0.0),
	"smoke_skin": ((0.30, 0.28, 0.33), 0.95, 0.0, None, 0, 0.0),
	"hoof":      ((0.30, 0.175, 0.095), 0.60, 0.0, None, 0, 0.0),
	"gloom_skin": ((0.10, 0.04, 0.20), 0.45, 0.0, (0.26, 0.08, 0.62), 0.55, 0.0), "gloom_skin2": ((0.18, 0.045, 0.32), 0.45, 0.0, (0.26, 0.08, 0.62), 0.55, 0.0),
	"vein_hot":  ((0.56, 0.24, 0.92), 0.30, 0.0, (0.56, 0.20, 1.0), 1.5, 0.0),
	"ice_dark": ((0.095, 0.080, 0.125), 0.22, 0.20, None, 0, 0.0), "crystal_blackish": ((0.085, 0.072, 0.110), 0.30, 0.15, None, 0, 0.0),
	"kelp_black": ((0.055, 0.050, 0.060), 0.45, 0.0, None, 0, 0.0),
	"ink": ((0.035, 0.022, 0.045), 0.60, 0.0, None, 0, 0.0), "cloth_skin": ((0.40, 0.40, 0.42), 0.90, 0.0, None, 0, 0.0),
	"wood_blue": ((0.125, 0.235, 0.290), 0.88, 0.0, None, 0, 0.0), "paint_cream": ((0.820, 0.740, 0.560), 0.80, 0.0, None, 0, 0.0),
	"shell_fish": ((0.5, 0.4, 0.4), 0.30, 0.10, None, 0, 0.0), "shell_fishred": ((0.50, 0.060, 0.040), 0.45, 0.0, None, 0, 0.0), "eye_gold": ((0.62, 0.42, 0.08), 0.15, 0.0, None, 0, 0.0),
})
ALL = {"galebird": galebird, "brollybat": brollybat, "whistlebird": whistlebird, "cloudram": cloudram, "tentfish": tentfish}
if __name__ == "__main__":
	which = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["all"]
	for k, fn in ALL.items():
		if "all" in which or k in which:
			fn()
