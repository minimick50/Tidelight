"""The Mangrove: a tree that got up and walked, and a crocodile with pan pipes in its back. Front = -Y."""
from kit import *
import kit
from critter import *
from skin import *
from towers import beam, bolt
from ice import rusty

RUST = [(0.44, 0.135, 0.045), (0.52, 0.190, 0.065), (0.36, 0.085, 0.040), (0.30, 0.060, 0.045), (0.50, 0.235, 0.085)]


def root_foot(p, a, d, r, seed):
	"""the end of a leg: it splits into prop roots that stand on their tips"""
	kit.R.seed(seed)
	a, d = V(a), V(d).normalized()
	s = V(-d.y, d.x, 0)
	for k in range(6):
		an = math.radians(-105 + 42 * k + rnd(-8, 8))
		o = d * math.cos(an) + s * math.sin(an)
		L = rnd(0.62, 0.92) * (1.0 if abs(an) < 1.4 else 0.75)
		m = a + o * L * 0.45 + V(0, 0, -a.z * 0.22)
		e = a + o * L
		sk = trunk(p, [(a.x, a.y, a.z + 0.10, r * 0.55), (a.x + o.x * L * 0.18, a.y + o.y * L * 0.18, a.z * 0.88, r * 0.46), (m.x, m.y, m.z, r * 0.36), (a.x + o.x * L * 0.86, a.y + o.y * L * 0.86, a.z * 0.32, r * 0.28), (e.x, e.y, 0.0, r * 0.26)], 1.0, 4, 0.10, nu=9, nv=8, moss=0.4)
		if k % 2:
			f = m.lerp(e, 0.25)
			o2 = (o + s * (0.9 if k > 2 else -0.9)).normalized()
			e2 = f + o2 * 0.34
			trunk(p, [(f.x, f.y, f.z + 0.02, r * 0.26), (f.x + o2.x * 0.2, f.y + o2.y * 0.2, f.z * 0.72, r * 0.22), (e2.x, e2.y, 0.0, r * 0.20)], 1.0, 4, 0.10, nu=6, nv=7, moss=0.3)
	for k in range(6):
		an = rnd(-1.2, 1.2)
		o = d * math.cos(an) + s * math.sin(an)
		barn(p, a + o * r * 0.55 + V(0, 0, -rnd(0.05, 0.3)), o + V(0, 0, 0.2), rnd(0.05, 0.085))


def walkingtree():
	reset(870)
	part("root")
	b = "body"
	part(b, "root", (0, 0, 2.2))
	# the trunk: a fat knot of roots, a face in the front of it, and the crown going up and over to one side
	tk = trunk(b, [(0.0, 0.05, 1.50, 0.42), (0.0, 0.05, 1.80, 0.70), (0.0, 0.04, 2.25, 0.80), (0.0, 0.04, 2.75, 0.74), (0.02, 0.06, 3.20, 0.62), (0.06, 0.10, 3.62, 0.46), (0.02, 0.14, 4.05, 0.32), (-0.06, 0.16, 4.50, 0.24)], 1.1, 7, 0.13, nu=34, nv=44, moss=0.55)
	for k in range(9):
		a0 = k * 0.70 + 0.35
		if abs(((a0 + math.pi) % math.tau) - math.pi + math.pi / 2) < 0.62:
			continue
		pts = [(tk.at(t, a0 + (t - 0.1) * 2.6, 0.02)[0], 0.115 * math.sin(math.pi * (0.15 + t * 0.8))) for t in (0.04, 0.18, 0.34, 0.50, 0.66, 0.80)]
		trunk(b, [(q.x, q.y, q.z, r) for q, r in pts], 1.5, 4, 0.10, nu=14, nv=9, moss=0.6)
	# the face
	h = V(0, -0.80, 2.62)
	fa = Skin([(0, -0.55, 3.02, 0.34, 0.16, 0.16), (0, -0.70, 2.86, 0.44, 0.17, 0.2), (0, -0.78, 2.62, 0.46, 0.18, 0.2), (0, -0.76, 2.38, 0.42, 0.17, 0.2), (0, -0.70, 2.10, 0.32, 0.17, 0.2), (0, -0.60, 1.90, 0.20, 0.12, 0.12)], up=(0, -1, 0), bump=lambda u, a, q: 0.022 * math.sin(q.z * 26 + 3 * noise.noise(q * 2)) * step(0.1, 0.35, abs(q.x)) + 0.03 * noise.noise(q * 4))
	fa.lay(b, "wood_skin", lambda q, u, a, n: mix(bark(q, u, a, None, 0.5, 5, 0), (0.44, 0.31, 0.25), 0.35), 26, 24, caps=True)
	F = lambda x, z, l=0.0: V(x, -0.94 + 0.75 * x * x - l, z)
	for sx in (-1, 1):
		e = F(sx * 0.205, 2.70)
		sphere(b, "black", 1.0, e + V(0, 0.05, 0), scale=(0.135, 0.07, 0.075), rot=(0, -sx * 16, 0), seg=12, rings=8)
		sphere(b, "eye", 0.034, e + V(0, -0.012, -0.004), seg=8, rings=6)
		trunk(b, [(sx * 0.03, -1.06, 2.665, 0.045), (sx * 0.14, -1.09, 2.735, 0.075), (sx * 0.30, -1.02, 2.845, 0.080), (sx * 0.46, -0.82, 2.93, 0.055), (sx * 0.58, -0.62, 3.05, 0.03)], 0.6, 4, 0.10, nu=9, nv=9, moss=0.35)
		trunk(b, [(sx * 0.10, -0.98, 2.60, 0.022), (sx * 0.22, -0.99, 2.60, 0.034), (sx * 0.36, -0.88, 2.645, 0.026)], 0.3, 3, 0.06, nu=6, nv=7, moss=0)
		trunk(b, [(sx * 0.11, -1.03, 2.50, 0.05), (sx * 0.27, -0.98, 2.44, 0.075), (sx * 0.40, -0.84, 2.36, 0.05)], 0.4, 4, 0.08, nu=7, nv=8, moss=0)
	trunk(b, [(0, -1.00, 2.76, 0.055), (0, -1.10, 2.62, 0.070), (0, -1.19, 2.48, 0.105), (0, -1.12, 2.41, 0.075)], 0.3, 4, 0.08, nu=8, nv=11, moss=0)
	for sx in (-1, 1):
		sphere(b, "wood_skin", 0.058, (sx * 0.085, -1.09, 2.46), seg=8, rings=6, tint=0.62)
	part("jaw", b, (0, -0.62, 2.30))
	sphere(b, "black", 1.0, (0, -0.86, 2.22), scale=(0.235, 0.14, 0.165), seg=14, rings=9)
	for k in range(7):
		x = -0.165 + 0.055 * k
		tusk(b, [F(x, 2.335, 0.02), F(x, 2.29, 0.035), F(x, 2.20 if k in (1, 5) else 2.245, 0.03)], 0.030, "ivory", "ivory", 0.5, 5)
	trunk("jaw", [(-0.27, -0.84, 2.20, 0.05), (-0.17, -0.98, 2.08, 0.075), (0, -1.03, 2.04, 0.085), (0.17, -0.98, 2.08, 0.075), (0.27, -0.84, 2.20, 0.05)], 0.4, 4, 0.07, nu=12, nv=9, moss=0)
	for k in range(6):
		x = -0.15 + 0.06 * k
		tusk("jaw", [F(x, 2.10, 0.015), F(x, 2.15, 0.03), F(x, 2.235 if k in (0, 5) else 2.195, 0.02)], 0.028, "ivory", "ivory", 0.5, 5)
	# a moustache and beard of grey moss
	kit.R.seed(31)
	for sx in (-1, 1):
		for k in range(8):
			t = k / 7
			q = V(sx * (0.05 + 0.50 * t), -1.10 + 0.32 * t * t, 2.42 - 0.03 * t)
			oldman(b, q, 0.52 + 0.42 * math.sin(math.pi * (0.25 + 0.7 * t)), 0.15, 1, out=(sx * 0.16 * (0.4 + t), -0.03, 0))
	for k in range(6):
		oldman("jaw", (-0.14 + 0.056 * k, -1.02, 2.02), 0.62 - 0.05 * abs(k - 2.5), 0.13, 1)
	# splits in the wood
	for u0, a0, w in ((0.30, 0.55, 0.12), (0.52, 2.1, 0.11), (0.62, -0.75, 0.10), (0.60, -2.45, 0.10), (0.24, 3.6, 0.12), (0.80, -1.3, 0.09)):
		gash(b, tk.at, [(u0, a0), (u0 + 0.05, a0 + 0.10), (u0 + 0.11, a0 + 0.12), (u0 + 0.16, a0 + 0.28)], w, 0.03, forks=0, seed=int(u0 * 100))
	# the crown
	part("crown", b, (0.1, 0.12, 3.5))
	cr = "crown"
	kit.R.seed(12)
	limbs_ = {
		"a": [(0.10, 0.10, 3.35, 0.27), (0.55, 0.05, 3.62, 0.24), (1.00, 0.0, 3.58, 0.20), (1.50, -0.02, 3.62, 0.165), (2.00, -0.06, 3.54, 0.12), (2.45, -0.10, 3.56, 0.08), (2.85, -0.12, 3.46, 0.05)],
		"b": [(0.10, 0.14, 3.75, 0.22), (0.55, 0.22, 4.10, 0.18), (1.00, 0.24, 4.18, 0.14), (1.50, 0.24, 4.38, 0.10), (2.00, 0.26, 4.36, 0.06)],
		"c": [(0.02, 0.16, 4.10, 0.17), (0.40, 0.20, 4.55, 0.13), (0.95, 0.24, 4.78, 0.09), (1.35, 0.24, 4.84, 0.05)],
		"d": [(-0.05, 0.12, 3.70, 0.19), (-0.45, 0.10, 3.98, 0.13), (-0.75, 0.06, 4.22, 0.08), (-0.95, 0.05, 4.36, 0.05)],
		"e": [(-0.20, 0.0, 3.35, 0.15), (-0.62, -0.10, 3.45, 0.11), (-1.00, -0.16, 3.36, 0.07), (-1.22, -0.18, 3.42, 0.04)],
		"f": [(1.55, -0.02, 3.62, 0.09), (1.90, -0.40, 3.70, 0.07), (2.20, -0.62, 3.66, 0.04)],
		"g": [(0.10, 0.30, 3.60, 0.17), (0.42, 0.78, 3.90, 0.12), (0.80, 1.05, 4.05, 0.06)],
		"h": [(1.05, 0.0, 3.58, 0.09), (1.35, 0.52, 3.74, 0.07), (1.75, 0.80, 3.80, 0.04)],
	}
	for k, rows in limbs_.items():
		trunk(cr, rows, 1.6, 4, 0.10, nv=12 if rows[0][3] > 0.14 else 8, moss=0.6)
	for c, rx, ry, rz, n in (((1.35, 0.24, 4.98), 0.62, 0.52, 0.24, 44), ((0.88, 0.22, 4.86), 0.44, 0.40, 0.20, 30), ((2.02, 0.26, 4.52), 0.64, 0.52, 0.22, 42), ((1.40, -0.12, 4.42), 0.50, 0.40, 0.18, 32), ((2.50, 0.05, 4.02), 0.55, 0.46, 0.18, 34), ((2.86, -0.12, 3.62), 0.44, 0.38, 0.15, 26), ((2.22, -0.64, 3.80), 0.42, 0.36, 0.15, 24), ((0.95, 1.05, 4.18), 0.52, 0.44, 0.20, 30), ((1.80, 0.85, 3.95), 0.50, 0.42, 0.18, 28), ((-0.72, 0.06, 4.42), 0.46, 0.38, 0.18, 30), ((-1.02, 0.02, 4.30), 0.32, 0.30, 0.14, 18), ((-1.18, -0.18, 3.52), 0.36, 0.32, 0.13, 20), ((-0.62, -0.34, 3.62), 0.34, 0.28, 0.13, 20)):
		leaves(cr, c, rx, ry, rz, n, 0.20, RUST, core=(0.17, 0.045, 0.028))
	for q, n in (((0.42, -0.42, 3.30), 12), ((-0.52, -0.52, 3.12), 12), ((0.62, -0.40, 2.80), 14), ((-0.60, -0.30, 2.02), 10)):
		leaves(b, q, 0.22, 0.20, 0.10, n, 0.16, RUST)
	for q, L, n in (((0.98, -0.12, 3.46), 0.62, 3), ((0.62, -0.10, 3.44), 0.50, 2), ((1.60, -0.10, 3.50), 0.85, 4), ((1.95, -0.10, 3.44), 0.62, 3), ((0.30, 0.10, 4.40), 0.55, 2), ((2.40, -0.15, 3.44), 0.42, 2), ((-0.42, 0.02, 3.86), 0.42, 2), ((1.30, 0.20, 4.20), 0.46, 2)):
		oldman(cr, q, L, 0.20, n)
	# dead lanterns hung in its branches
	lamps = []
	for k, (q, s_, par) in enumerate((((-0.72, -0.42, 3.36), 1.9, cr), ((1.18, -0.30, 3.42), 2.4, cr), ((2.42, -0.30, 3.38), 1.7, cr), ((0.86, -0.72, 2.55), 1.8, b), ((-1.06, -0.66, 1.98), 2.1, b))):
		nm = "lamp%d" % k
		part(nm, par, q)
		rope(nm, [V(*q), V(*q) - V(0, 0, 0.18)], 0.022)
		rusty(nm, V(*q) - V(0, 0, 0.16), s_)
		lamps.append(nm)
	rope(b, [V(*w) for w in curve([(-0.62, -0.42, 2.35), (-0.95, -0.62, 2.45), (-1.06, -0.68, 2.20), (-0.86, -0.72, 2.06), (-0.72, -0.62, 2.30), (-1.00, -0.60, 2.40), (-1.06, -0.66, 1.98)], 20)], 0.030)
	# the nest, and the heron who has decided not to notice any of this
	kit.R.seed(6)
	nc = V(-0.08, 0.16, 4.58)
	for k in range(34):
		a = rnd(0, 6.28)
		o = V(math.cos(a), math.sin(a), 0)
		t_ = V(-o.y, o.x, 0)
		q = nc + o * rnd(0.20, 0.32) + V(0, 0, rnd(-0.08, 0.10))
		tube(cr, "twig_dark" if k % 3 else "wood", [q - t_ * 0.22 + V(0, 0, rnd(-0.05, 0.05)), q, q + t_ * 0.22 + V(0, 0, rnd(-0.05, 0.05))], 0.016, n=4)
	cyl(cr, "twig_dark", 0.26, 0.08, nc - V(0, 0, 0.05), n=12)
	hn = "heron"
	part(hn, cr, nc + V(0, 0, 0.08))
	for sx in (-1, 1):
		tube(hn, "wood_dark", [nc + V(sx * 0.03, 0, 0.0), nc + V(sx * 0.03, 0.02, 0.20)], 0.011, n=4)
	hb = Skin([(0.20, 0.0, 4.70, 0.02, 0.02, 0.02), (0.12, 0.0, 4.78, 0.075, 0.07, 0.07), (0.0, 0.0, 4.86, 0.105, 0.10, 0.10), (-0.13, 0.0, 4.96, 0.070, 0.07, 0.07), (-0.19, 0.0, 5.08, 0.036, 0.036, 0.036), (-0.13, 0.0, 5.18, 0.030, 0.030, 0.030), (-0.17, 0.0, 5.27, 0.045, 0.042, 0.040), (-0.25, 0.0, 5.27, 0.025, 0.022, 0.02)], fine=60)
	hb.lay(hn, "flesh_skin", lambda q, u, a, n: mix((0.34, 0.38, 0.46), (0.72, 0.69, 0.64), step(0.42, 0.62, u)) if not (u > 0.86 and q.z > 5.275) else (0.06, 0.07, 0.10), 22, 10, caps=True)
	cone(hn, "yellow", 0.022, 0.24, (-0.26, 0, 5.265), n=6, rot=(0, -92, 0))
	for sx in (-1, 1):
		slab(hn, "coat_navy", [V(-0.08, sx * 0.09, 4.94), V(0.06, sx * 0.115, 4.86), V(0.26, sx * 0.05, 4.70)], (0, sx, 0.4), [0.10, 0.15, 0.03], 0.02, 0.0, 1.6)
		sphere(hn, "eye_dark", 0.010, (-0.205, sx * 0.036, 5.285), seg=6, rings=5)
	# six legs
	legs = []
	spec = [(-128, 1.55, 1.0, 0.27), (-55, 1.55, 1.0, 0.28), (-172, 1.80, 0.98, 0.25), (-10, 1.80, 1.02, 0.25), (128, 1.65, 0.9, 0.22), (52, 1.65, 0.9, 0.22)]
	for k, (deg, R_, hh, r) in enumerate(spec):
		a = math.radians(deg)
		o = V(math.cos(a), math.sin(a), 0)
		sd = V(-o.y, o.x, 0)
		hip = o * 0.42 + V(0, 0, 1.92)
		up = "leg%d" % k
		lo = "shin%d" % k
		part(up, b, hip)
		knee = o * (R_ * 0.66) + V(0, 0, 1.78 * hh)
		sk = trunk(up, [(*(o * 0.25 + V(0, 0, 1.85)), r * 1.05), (*(o * 0.60 + sd * 0.08 + V(0, 0, 2.02)), r * 1.05), (*(o * (R_ * 0.55) - sd * 0.05 + V(0, 0, 1.98 * hh)), r * 0.95), (*knee, r * 0.90), (*(o * R_ * 0.76 + V(0, 0, 1.52 * hh)), r * 0.85)], 1.8, 5, 0.15, nu=17, nv=18, moss=0.7)
		part(lo, up, knee)
		ank = o * R_ + V(0, 0, 0.62)
		s2 = trunk(lo, [(*(knee + V(0, 0, 0.05)), r * 0.86), (*(o * R_ * 0.78 + sd * 0.05 + V(0, 0, 1.42 * hh)), r * 0.88), (*(o * R_ * 0.90 - sd * 0.05 + V(0, 0, 1.02)), r * 0.80), (*ank, r * 0.86), (*(ank - V(0, 0, 0.16)), r * 0.66)], 1.6, 5, 0.15, nu=15, nv=17, moss=0.55)
		root_foot(lo, ank, o, r * 1.15, 300 + k)
		if k < 4:
			sg = 1 if o.x > 0 else -1
			gash(up, sk.at, [(0.30, 1.1), (0.42, 1.35), (0.55, 1.2), (0.68, 1.45)], 0.10, 0.03, forks=0, seed=k)
			gash(lo, s2.at, [(0.22, -2.0), (0.36, -1.75), (0.52, -1.9), (0.66, -1.6)], 0.085, 0.03, forks=0, seed=k + 9)
		leaves(up, tuple(knee + V(0, 0, r * 0.85) - o * 0.10), 0.30, 0.26, 0.10, 18, 0.17, RUST)
		oldman(up, knee - o * 0.12 - V(0, 0, r * 0.4), 0.55, 0.18, 2)
		oldman(lo, o * R_ * 0.80 + V(0, 0, 1.15), 0.42, 0.14, 1)
		legs.append((up, lo, o))
	# the arm, and the rowing boat in its fist
	part("arm", b, (-0.62, -0.05, 2.75))
	part("fore", "arm", (-1.72, -0.30, 2.46))
	part("boat", "fore", (-2.02, -0.42, 3.12))
	s3 = trunk("arm", [(-0.42, 0.0, 2.72, 0.32), (-0.85, -0.08, 2.92, 0.30), (-1.25, -0.18, 2.78, 0.26), (-1.60, -0.28, 2.52, 0.25), (-1.80, -0.32, 2.40, 0.25)], 1.9, 5, 0.15, nu=17, nv=18, moss=0.7)
	s4 = trunk("fore", [(-1.70, -0.30, 2.36, 0.24), (-1.90, -0.36, 2.50, 0.265), (-2.02, -0.42, 2.78, 0.23), (-2.04, -0.44, 3.00, 0.20)], 1.6, 5, 0.15, nu=13, nv=18, moss=0.6)
	gash("arm", s3.at, [(0.30, 1.3), (0.42, 1.55), (0.56, 1.4), (0.70, 1.7)], 0.13, 0.03, forks=0, seed=71)
	gash("fore", s4.at, [(0.3, 2.4), (0.5, 2.7), (0.75, 2.5)], 0.09, 0.03, forks=0, seed=72)
	oldman("arm", (-1.20, -0.30, 2.62), 0.62, 0.20, 3)
	oldman("fore", (-1.92, -0.42, 2.36), 0.50, 0.18, 2)
	leaves("arm", (-1.22, -0.18, 3.02), 0.26, 0.24, 0.10, 14, 0.16, RUST)
	fc = V(-2.05, -0.44, 3.14)
	ax = V(-0.55, -0.02, 0.80).normalized()          # the way the boat points
	side = ax.cross(V(0, -1, 0)).normalized()
	for k in range(4):
		q = fc + ax * (-0.21 + 0.14 * k)
		trunk("fore", [(*(q + side * 0.17 + V(0, 0.10, 0)), 0.080), (*(q + side * 0.12 + V(0, -0.14, 0)), 0.085), (*(q - side * 0.10 + V(0, -0.17, 0)), 0.080), (*(q - side * 0.18 + V(0, -0.02, 0)), 0.065)], 0.4, 4, 0.06, nu=9, nv=9, moss=0.15, up=tuple(ax))
	trunk("fore", [(*(fc - ax * 0.32 + side * 0.10 + V(0, -0.05, 0)), 0.09), (*(fc - ax * 0.10 - side * 0.16 + V(0, -0.20, 0)), 0.08), (*(fc + ax * 0.14 - side * 0.16 + V(0, -0.22, 0)), 0.06)], 0.4, 4, 0.06, nu=8, nv=9, moss=0.1)
	sphere("fore", "wood_skin", 1.0, fc, scale=(0.20, 0.20, 0.26), seg=10, rings=8)
	bm_ = P("fore").chunks[-1][0]
	for q, w in ((-0.09, 0.075), (0.05, 0.06), (0.0, 0.05)):
		tube("boat", "wood", [fc + side * q + V(0, q * 0.5, 0) - ax * 0.62, fc + side * q + ax * 0.55], w, n=6, smooth=False, tint=0.8)
	bc = fc + ax * 1.28
	yaw = math.degrees(math.atan2(ax.y, ax.x)) + 90
	n0 = len(P("boat").chunks)
	wreck("boat", (0, 0, 0), 0, 0, 0, 2.0, 0, False, 21, ("wood_teal", "wood_blue"), False, 1.75)
	# stand it on end: its keel along ax, its open side to the front
	z_ = (V(0, -1, 0) - ax * V(0, -1, 0).dot(ax)).normalized()
	y_ = -ax
	x_ = y_.cross(z_)
	M = Matrix.Translation(bc) @ Matrix((( x_.x, y_.x, z_.x, 0), (x_.y, y_.y, z_.y, 0), (x_.z, y_.z, z_.z, 0), (0, 0, 0, 1)))
	for bm, _, _ in P("boat").chunks[n0:]:
		bmesh.ops.transform(bm, matrix=M, verts=bm.verts)
	kit.R.seed(3)
	for k in range(7):
		o = side * rnd(-0.30, 0.30)
		q = fc + ax * rnd(0.52, 0.75) + o
		shard_ = [q, q + ax * -0.18 + o * 0.5]
		slab("boat", "wood", [q + ax * 0.2, q - ax * 0.12 + o * 0.25], z_, [0.10, 0.02], 0.03, 0.05, rnd(0.8, 1.1))
	for t in (0.9, 1.5):
		c = fc + ax * t
		rope("boat", [c + side * math.cos(w) * 0.36 + z_ * (math.sin(w) * 0.22) for w in [k * math.tau / 12 for k in range(13)]], 0.026)
	rope("boat", sag(fc + ax * 1.0 + side * -0.36, fc + ax * 1.75 + side * -0.34, 0.30, 8), 0.024)
	oldman("boat", fc + ax * 1.5 - side * 0.34, 0.5, 0.16, 2)
	oldman("boat", fc - ax * 0.55, 0.6, 0.14, 2)
	build_objects()
	def go(k, st):
		d = {b: lambda ph: ((0, 0, S(ph * 2, 0.06 * k)), (S(ph * 2, 1.6 * k), S(ph, 2.6 * k), S(ph, 2.5 * k)), None), cr: lambda ph: (None, (S(ph * 2, 2.0 * k, 0.1), S(ph, 2.6 * k, 0.12), 0), None), "jaw": lambda ph: (None, (4 + S(ph * 2, 6 * k), 0, 0), None),
			"arm": lambda ph: (None, (S(ph, 5 * k), S(ph, 5 * k, 0.2), 0), None), "fore": lambda ph: (None, (S(ph, 6 * k, 0.15), S(ph, 6 * k, 0.3), 0), None), "heron": lambda ph: (None, (0, S(ph * 2, 3 * k), 14 * math.sin(math.tau * ph) ** 3), None)}
		for i, nm in enumerate(lamps):
			d[nm] = lambda ph, i=i: (None, (S(ph * 2, 9 * k, i * 0.2), S(ph * 2, 7 * k, i * 0.3), 0), None)
		for i, (u, l, o) in enumerate(legs):
			ph0 = (0.0, 0.5, 0.5, 0.0, 0.17, 0.67)[i]
			axis = V(-o.y, o.x, 0)
			d[u] = lambda ph, ph0=ph0, ax_=axis: (None, (-ax_.x * max(0, S(ph, 1, ph0)) * 15 * st, -ax_.y * max(0, S(ph, 1, ph0)) * 15 * st, C(ph, 10 * st, ph0)), None)
			d[l] = lambda ph, ph0=ph0, ax_=axis: (None, (ax_.x * max(0, S(ph, 1, ph0)) * 10 * st, ax_.y * max(0, S(ph, 1, ph0)) * 10 * st, 0), None)
		return d
	ss = lambda x: max(0.0, min(1.0, x)) ** 2 * (3 - 2 * max(0.0, min(1.0, x)))
	up = lambda ph: ss(ph / 0.42) * (1 - ss((ph - 0.48) / 0.12))
	hit = lambda ph: ss((ph - 0.48) / 0.12) * (1 - ss((ph - 0.68) / 0.30))
	slam = go(0.4, 0.0)
	slam["arm"] = lambda ph: (None, (-30 * up(ph) + 62 * hit(ph), 24 * up(ph) - 10 * hit(ph), 0), None)
	slam["fore"] = lambda ph: (None, (-22 * up(ph) + 70 * hit(ph), 0, 0), None)
	slam[b] = lambda ph: ((0, 0, 0.18 * up(ph) - 0.22 * hit(ph)), (-7 * up(ph) + 13 * hit(ph), 0, 10 * up(ph) - 10 * hit(ph)), None)
	slam["jaw"] = lambda ph: (None, (22 * max(up(ph), hit(ph)), 0, 0), None)
	anims({"walk": (56, go(1.0, 1.0)), "idle": (84, go(0.7, 0.0)), "slam": (46, slam)}, n=16)
	export("walkingtree", ao_dist=0.5)


# ------------------------------------------------------------------ the pan-pipe crocodile
def pipecroc():
	reset(880)
	part("root")
	z = 0.52
	names = ["body", "tail1", "tail2", "tail3"]
	ys = [-0.75, 0.95, 1.75, 2.45, 3.25]
	part("body", "root", (0, 0, z))
	part("head", "body", (0, -0.90, z + 0.04))
	part("jaw", "head", (0, -1.02, z - 0.08))
	part("tail1", "body", (0, 0.95, z))
	part("tail2", "tail1", (0, 1.75, z))
	part("tail3", "tail2", (0, 2.45, z))
	back = lambda q, u, a, n: mix((0.145, 0.165, 0.085), (0.255, 0.255, 0.095), 0.5 + fbm(q, 2.6) * 1.3)
	def paint(q, u, a, n):
		c = back(q, u, a, n)
		c = mix(c, (0.40, 0.335, 0.30), step(0.05, -0.45, math.sin(a) + 0.3 * fbm(q, 3.0)))
		return mix(c, (0.205, 0.130, 0.215), step(0.1, 0.4, fbm(q, 1.4, 4.0)) * 0.6)
	sk = Skin([(0, -1.25, z, 0.30, 0.22, 0.24), (0, -0.90, z + 0.02, 0.40, 0.30, 0.32), (0, -0.45, z + 0.02, 0.52, 0.36, 0.38), (0, 0.15, z, 0.58, 0.38, 0.40), (0, 0.70, z, 0.50, 0.35, 0.36), (0, 1.10, z, 0.40, 0.32, 0.31), (0, 1.75, z, 0.30, 0.28, 0.25), (0, 2.45, z, 0.20, 0.215, 0.18), (0, 3.10, z, 0.10, 0.13, 0.10), (0, 3.35, z, 0.04, 0.05, 0.04)], boxy=0.85, fine=200)
	U = lambda y: next(i / 200 for i in range(201) if sk.r[i][1] >= y)
	for nm, a, b in (("body", -1.25, 1.02), ("tail1", 0.86, 1.82), ("tail2", 1.66, 2.52), ("tail3", 2.36, 3.35)):
		sk.lay(nm, "shell_skin", paint, 26 if nm == "body" else 12, 30, U(a) if a > -1.25 else 0.0, U(b) if b < 3.3 else 1.0, caps=True)
	ang = [math.radians(a) for a in (18, 42, 66, 90, 114, 138, 162)]
	kit.R.seed(5)
	scales("body", sk, U(-1.0), U(0.95), 9, ang, 0.33, 0.255, back, lift=0.050, stagger=False, tip=0.55)
	scales("body", sk, U(-0.9), U(0.90), 9, [math.radians(a) for a in (-28, -6, 186, 208)], 0.27, 0.22, lambda q, u, a, n: mix(back(q, u, a, n), (0.42, 0.36, 0.31), 0.65), lift=0.032, stagger=False, tip=0.4)
	for nm, a, b, k in (("tail1", 1.02, 1.74, 4), ("tail2", 1.80, 2.44, 4), ("tail3", 2.50, 3.12, 4)):
		scales(nm, sk, U(a), U(b), k, [math.radians(x) for x in (20, 55, 90, 125, 160)], 0.27, 0.20 * (1.0 if nm == "tail1" else 0.78 if nm == "tail2" else 0.52), back, lift=0.045, stagger=False, tip=0.6)
	def crest(nm, y, h, w=0.20):
		q = sk.at(U(y), math.pi / 2)[0]
		for sg in (-1, 1):
			lay(nm, "shell_skin", [[q + V(0, -w * 0.7, -0.03), q + V(0, w * 0.55, -0.03)], [q + V(sg * 0.045, -w * 0.05, h * 0.42), q + V(0, w * 0.70, h * 0.45)], [q + V(0, w * 0.85, h), q + V(0, w * 0.95, h * 0.98)]], [[(0.17, 0.18, 0.08)] * 2, [(0.27, 0.27, 0.11)] * 2, [(0.46, 0.41, 0.24)] * 2], smooth=False, out=lambda c, sg=sg: V(sg, 0, 0.2))
	for y, h in ((-0.95, 0.30), (-0.72, 0.36), (0.98, 0.30), (1.22, 0.30), (1.46, 0.28), (1.68, 0.26)):
		crest("body" if y < 0.95 else "tail1", y, h)
	for y, h in ((1.92, 0.25), (2.14, 0.24), (2.36, 0.22)):
		crest("tail2", y, h)
	for y, h in ((2.58, 0.21), (2.80, 0.20)):
		crest("tail3", y, h, 0.16)
	# the head: a long narrow snout under a plated brow
	hs = Skin([(0, -2.42, z - 0.02, 0.05, 0.06, 0.03), (0, -2.34, z - 0.02, 0.105, 0.085, 0.04), (0, -2.10, z + 0.0, 0.085, 0.080, 0.04), (0, -1.80, z + 0.03, 0.105, 0.095, 0.05), (0, -1.50, z + 0.06, 0.175, 0.135, 0.07), (0, -1.28, z + 0.08, 0.285, 0.190, 0.11), (0, -1.05, z + 0.08, 0.36, 0.235, 0.20), (0, -0.82, z + 0.05, 0.36, 0.27, 0.27)], boxy=1.25, boxy_low=0.8, fine=120)
	HU = lambda y: next(i / 120 for i in range(121) if hs.r[i][1] >= y)
	hs.lay("head", "shell_skin", lambda q, u, a, n: mix(back(q, u, a, n), (0.40, 0.375, 0.155), step(0.5, 0.95, math.sin(a)) * 0.55), 34, 22, caps=True)
	js = Skin([(0, -2.36, z - 0.40, 0.045, 0.03, 0.05), (0, -2.28, z - 0.395, 0.085, 0.03, 0.055), (0, -1.95, z - 0.31, 0.085, 0.03, 0.055), (0, -1.60, z - 0.22, 0.125, 0.035, 0.065), (0, -1.25, z - 0.13, 0.230, 0.05, 0.10), (0, -0.95, z - 0.07, 0.31, 0.09, 0.17), (0, -0.78, z - 0.05, 0.30, 0.12, 0.20)], boxy=0.8, fine=80)
	js.lay("jaw", "shell_skin", lambda q, u, a, n: mix((0.42, 0.36, 0.28), (0.205, 0.06, 0.22), step(0.5, 0.8, math.sin(a))), 26, 18, caps=True)
	for sx in (-1, 1):
		for k in range(9):
			t = k / 8
			y = -2.36 + 0.98 * t
			q = hs.at(HU(y), math.radians(-12 if sx < 0 else 192))[0]
			tusk("head", [q + V(0, 0, 0.02), q + V(sx * 0.008, -0.01, -0.06), q + V(-sx * 0.004, 0.0, -0.15 if k % 2 == 0 else -0.10)], 0.023, "ivory", "ivory", 0.5, 5)
			y2 = -2.30 + 0.98 * t
			j_ = next(i / 80 for i in range(81) if js.r[i][1] >= y2)
			q = js.at(j_, math.radians(20 if sx < 0 else 160))[0]
			tusk("jaw", [q - V(0, 0, 0.02), q + V(sx * 0.006, 0, 0.06), q + V(-sx * 0.004, 0.0, 0.14 if k % 2 else 0.095)], 0.022, "ivory", "ivory", 0.5, 5)
		e = V(sx * 0.235, -1.255, z + 0.165)
		sphere("head", "black", 1.0, e, scale=(0.06, 0.085, 0.05), seg=10, rings=7)
		sphere("head", "eye", 0.024, e + V(sx * 0.045, -0.03, 0.012), seg=7, rings=5)
		dye(slab("head", "shell_skin", [e + V(-sx * 0.13, -0.20, 0.015), e + V(-sx * 0.02, -0.07, 0.075), e + V(sx * 0.03, 0.06, 0.085), e + V(sx * 0.12, 0.26, 0.055)], V(sx * 0.5, -0.2, 1), [0.05, 0.10, 0.12, 0.03], 0.05, 0.0, 1.0), (0.27, 0.27, 0.10))
		for y, h_ in ((-1.05, 0.24), (-0.86, 0.30)):
			q = hs.at(HU(y), math.radians(45 if sx < 0 else 135))[0]
			tusk("head", [q - V(0, 0.02, 0.03), q + V(sx * 0.05, 0.08, h_ * 0.5), q + V(sx * 0.07, 0.24, h_)], 0.07, "shell_croc", "ivory", 0.7, 5)
		gash("head", hs.at, [(HU(-1.18), math.radians(12 if sx < 0 else 168)), (HU(-1.06), math.radians(-6 if sx < 0 else 186)), (HU(-0.94), math.radians(8 if sx < 0 else 172))], 0.085, 0.006, forks=1, seed=3 + sx)
	gash("head", hs.at, [(HU(-1.72), 1.65), (HU(-1.60), 1.50), (HU(-1.48), 1.62)], 0.05, 0.006, forks=0, seed=9)
	# legs, short and thick, on webbed hands
	legs = []
	for k, (sx, y, r, fw) in enumerate(((-1, -0.52, 0.19, 0.1), (1, -0.52, 0.19, 0.1), (-1, 0.62, 0.20, 0.35), (1, 0.62, 0.20, 0.35))):
		nm = "leg%d" % k
		hip = V(sx * 0.42, y, z)
		part(nm, "body", hip)
		el = hip + V(sx * 0.42, -0.06 + fw * 0.3, 0.03)
		wr = hip + V(sx * 0.62, -0.26 + fw * 0.5, -0.36)
		ls = Skin([(hip.x - sx * 0.08, hip.y, hip.z, r * 1.05, r * 1.05, r * 1.05), (hip.x + sx * 0.18, hip.y - 0.02, hip.z + 0.05, r * 1.1, r, r), (el.x, el.y, el.z, r * 0.92, r * 0.85, r * 0.85), (el.x + sx * 0.10, el.y - 0.12, el.z - 0.18, r * 0.68, r * 0.68, r * 0.68), (wr.x, wr.y, wr.z, r * 0.46, r * 0.46, r * 0.46)], up=(0, 0.3, 1), fine=60)
		ls.lay(nm, "shell_skin", paint, 16, 16, caps=True)
		scales(nm, ls, 0.12, 0.80, 5, [math.radians(x) for x in (40, 90, 140)], 0.17, 0.17, back, lift=0.028, stagger=False, tip=0.5)
		gash(nm, ls.at, [(0.35, 0.3 if sx > 0 else 2.8), (0.50, 0.1 if sx > 0 else 3.0), (0.68, 0.35 if sx > 0 else 2.75)], 0.07, 0.006, forks=1, seed=20 + k)
		w0 = V(wr.x, wr.y, 0.10)
		dirs = [V(sx * (0.95 - 0.10 * m), -0.95 + 0.42 * m + fw, 0).normalized() for m in range(5)]
		tips = [w0 + d * L_ + V(0, 0, -0.075) for d, L_ in zip(dirs, (0.42, 0.52, 0.55, 0.50, 0.40))]
		for m in range(4):
			a_, b_ = tips[m], tips[m + 1]
			mid = (a_ + b_) * 0.5 + (w0 - (a_ + b_) * 0.5) * 0.22
			g = [[w0 + V(0, 0, 0.02)] * 3, [w0.lerp(a_, 0.55) + V(0, 0, 0.02), w0.lerp(mid, 0.6) - V(0, 0, 0.0), w0.lerp(b_, 0.55) + V(0, 0, 0.02)], [a_, mid, b_]]
			lay(nm, "flesh_skin", g, [[(0.20, 0.20, 0.09)] * 3, [(0.30, 0.29, 0.115), (0.24, 0.235, 0.10), (0.30, 0.29, 0.115)], [(0.46, 0.41, 0.19)] * 3], out=lambda c: V(0, 0, 1))
		for d, tp in zip(dirs, tips):
			tube(nm, "shell_croc", [w0 + V(0, 0, 0.03), w0.lerp(tp, 0.5) + V(0, 0, 0.035), tp + d * 0.05], [0.042, 0.030, 0.006], n=6)
		crest_ = [wr + V(0, 0.05, 0.12), wr + V(sx * 0.05, 0.22, 0.16), wr + V(sx * 0.02, 0.10, -0.12)]
		legs.append(nm)
	# the tail ends in a fin
	f = Fin([(0, 3.05, z + 0.08), (0, 3.35, z + 0.34), (0, 3.72, z + 0.62)], [(0, 3.10, z - 0.08), (0, 3.55, z - 0.16), (0, 4.02, z + 0.02)], 0.05, up=(1, 0, 0), ragged=0.30, seed=4.0)
	f.lay("tail3", "flesh_skin", lambda q, u, v, s: mix((0.20, 0.20, 0.085), (0.42, 0.375, 0.15), 0.5 + 0.5 * math.sin(v * 22)) if u < 0.92 else (0.48, 0.42, 0.20), 14, 14)
	for v in (0.0, 0.33, 0.66):
		tube("tail3", "shell_croc", [f.at(i / 7, v, 0.0)[0] for i in range(8)], [0.034 - 0.0036 * i for i in range(8)], n=5)
	# the pipes: cut bamboo, tallest in the middle, growing right out of its back
	bam = lambda q, h, a: mix(mix((0.52, 0.345, 0.125), (0.66, 0.475, 0.205), 0.5 + 0.5 * math.sin(a * 7 + q.x * 9)), (0.215, 0.235, 0.060), step(0.55, 0.05, h + 0.4 * fbm(q, 3.0)) * 0.8)
	kit.R.seed(14)
	pipes = [(-0.98, 0.42, 0.055, -0.02), (-0.80, 0.62, 0.075, 0.04), (-0.58, 0.86, 0.105, -0.03), (-0.33, 1.16, 0.120, 0.03), (-0.05, 1.42, 0.130, -0.02), (0.25, 1.80, 0.145, 0.03), (0.52, 0.86, 0.115, -0.10), (0.60, 1.06, 0.090, 0.13), (0.80, 0.52, 0.080, -0.06), (0.92, 0.70, 0.068, 0.07), (1.02, 0.46, 0.060, -0.03)]
	for k, (y, L_, r, x) in enumerate(pipes):
		nm = "body"
		q = sk.at(U(y), math.pi / 2)[0] + V(x, 0, -0.10)
		pipe(nm, q, (x * 0.4, 0.05 * y, 1), L_, r, bam, n=13, rag=0.10 if k in (5, 4, 2) else 0.05, rim=(0.68, 0.50, 0.27), wall=0.20)
		for h in ((0.42, 0.78) if L_ > 0.8 else (0.55,)):
			torus(nm, "bamboo_ring", r * 1.03, 0.011, q + V(x * 0.4, 0.05 * y, 1).normalized() * L_ * h, seg=13, segr=4)
	for q, L_ in (((0.10, 0.34, z + 1.66), 0.42), ((-0.10, -0.30, z + 1.10), 0.36), ((0.18, 0.64, z + 1.15), 0.36), ((-0.05, -0.92, z + 0.62), 0.40), ((0.12, 0.95, z + 0.72), 0.34), ((0.10, -0.60, z + 0.42), 0.36), ((-0.22, 0.45, z + 0.50), 0.36), ((0.30, 0.55, z + 0.40), 0.36)):
		for m in range(4):
			a0 = V(*q) + V(rnd(-0.08, 0.08), rnd(-0.08, 0.08), 0)
			o = V(rnd(-1, 1), rnd(-0.6, 0.6), 0).normalized()
			tube("body", "kelp_black", [a0, a0 + o * 0.10 + V(0, 0, 0.03), a0 + o * 0.17 - V(0, 0, L_ * 0.45), a0 + o * 0.16 + V(0.02, 0, -L_ * rnd(0.8, 1.1))], [0.022, 0.030, 0.024, 0.004], n=5)
	for y in (-2.22, -1.92):
		for sx in (-1, 1):
			for m in range(2):
				a0 = hs.at(HU(y + 0.04 * m), math.pi / 2)[0]
				tube("head", "kelp_black", [a0, a0 + V(sx * 0.10, 0, 0.0), a0 + V(sx * 0.13, 0.02, -0.14), a0 + V(sx * 0.12, 0.03, -0.30 + 0.08 * m)], [0.022, 0.026, 0.020, 0.004], n=5)
	for q, par in (((0.05, -1.02, z + 0.30), "head"), ((-0.14, 0.86, z + 0.40), "body"), ((0.10, 1.40, z + 0.30), "tail1")):
		for m in range(14):
			sphere(par, "moss_bead", rnd(0.026, 0.050), V(*q) + V(rnd(-0.16, 0.16), rnd(-0.16, 0.16), rnd(-0.05, 0.05)), seg=6, rings=4, tint=rnd(0.8, 1.3))
	for (a, b), w, nm in ((((-0.72, 0.62), (-0.45, 0.30)), 0.12, "body"), (((0.10, 2.55), (0.42, 2.85)), 0.11, "body"), (((-0.30, 2.62), (-0.05, 2.95)), 0.11, "body"), (((0.42, 0.55), (0.70, 0.22)), 0.11, "body"), (((1.12, 0.5), (1.42, 0.15)), 0.08, "tail1"), (((1.90, 2.6), (2.20, 2.95)), 0.07, "tail2"), (((1.95, 0.5), (2.25, 0.15)), 0.07, "tail2")):
		u0, u1 = U(a[0] if isinstance(a, tuple) else a), 0
	for nm, y0, a0, y1, a1, w in (("body", -0.72, 0.62, -0.38, 0.25, 0.12), ("body", 0.05, 2.55, 0.42, 2.90, 0.12), ("body", -0.62, 2.50, -0.28, 2.90, 0.11), ("body", 0.38, 0.55, 0.72, 0.20, 0.11), ("tail1", 1.10, 0.55, 1.45, 0.15, 0.09), ("tail2", 1.90, 2.6, 2.22, 2.95, 0.08), ("tail2", 1.95, 0.55, 2.25, 0.15, 0.08)):
		gash(nm, sk.at, [(U(y0), a0), (U(y0 + (y1 - y0) * 0.35), a0 + (a1 - a0) * 0.5), (U(y0 + (y1 - y0) * 0.65), a0 + (a1 - a0) * 0.45), (U(y1), a1)], w, 0.055, forks=1, seed=int(abs(y0) * 100))
	build_objects()
	def go(k, st, jaw):
		d = {"body": lambda ph: ((0, 0, abs(S(ph * 2, 0.03 * k))), (0, S(ph, 3 * k), S(ph, 6 * k)), None), "head": lambda ph: (None, (S(ph * 2, 2 * k) - 4, 0, -S(ph, 9 * k, -0.05)), None), "jaw": lambda ph: (None, (jaw * (0.45 + 0.55 * S(ph * 2)), 0, 0), None),
			"tail1": lambda ph: (None, (4, 0, S(ph, 13 * k, -0.10)), None), "tail2": lambda ph: (None, (9, 0, S(ph, 16 * k, -0.22)), None), "tail3": lambda ph: (None, (12, 0, S(ph, 19 * k, -0.34)), None)}
		for i, nm in enumerate(legs):
			ph0 = (0.0, 0.5, 0.5, 0.0)[i]
			sx = -1 if i % 2 == 0 else 1
			d[nm] = lambda ph, ph0=ph0, sx=sx: (None, (0, -sx * max(0, S(ph, 16 * st, ph0)), sx * C(ph, 17 * st, ph0)), None)
		return d
	pl_ = go(0.5, 0.0, 6)
	pl_["head"] = lambda ph: (None, (-14 + S(ph * 2, 4), 0, S(ph, 8)), None)
	pl_["body"] = lambda ph: ((0, 0, 0.03), (S(ph * 4, 2), S(ph * 2, 3), 0), (1, 1, 1 + 0.03 * S(ph * 4)))
	anims({"walk": (28, go(1.0, 1.0, 10)), "swim": (26, go(1.2, 0.3, 8)), "idle": (60, go(0.5, 0.0, 6)), "play": (36, pl_), "bite": (14, go(0.8, 0.2, 26))}, n=14)
	export("pipecroc", ao_dist=0.35)


from pieces5 import *
kit.PAL.update({"shell_croc": ((0.36, 0.33, 0.14), 0.60, 0.0, None, 0, 0.0), "kelp_black": ((0.055, 0.070, 0.040), 0.45, 0.0, None, 0, 0.0), "moss_bead": ((0.34, 0.36, 0.045), 0.45, 0.0, None, 0, 0.0), "wood_blue": ((0.095, 0.205, 0.270), 0.88, 0.0, None, 0, 0.0), "bamboo_ring": ((0.56, 0.36, 0.13), 0.7, 0.0, None, 0, 0.0)})
ALL = {"walkingtree": walkingtree, "pipecroc": pipecroc}
if __name__ == "__main__":
	which = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["all"]
	for k, fn in ALL.items():
		if "all" in which or k in which:
			fn()
