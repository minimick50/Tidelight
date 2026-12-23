"""The bone music: a fish that is also an organ, and the thing with the tuning fork in its head. Front = -Y; both hang in the air."""
from kit import *
import kit
from critter import *
from skin import *
from towers import beam, bolt
from deep import dead_lantern
from storm import band

STONE, STONE2 = (0.130, 0.122, 0.165), (0.200, 0.175, 0.205)
IVORY, IVORY2 = (0.66, 0.56, 0.42), (0.80, 0.71, 0.56)


def slate(q, u, a, n):
	c = mix(STONE, STONE2, 0.5 + fbm(q, 1.8) * 1.3)
	return mix(c, (0.29, 0.195, 0.125), step(0.18, 0.42, fbm(q, 3.0, 8.0)) * 0.6)


def bonec(q, *_):
	c = mix(IVORY, IVORY2, 0.5 + fbm(q, 2.4) * 1.3)
	return mix(c, (0.40, 0.29, 0.17), step(0.20, 0.40, fbm(q, 4.5, 3.0)) * 0.5)


def fang(p, a, d, L, r, n=5):
	"""a faceted tooth of bone"""
	a, d = V(a), V(d).normalized()
	s = d.cross(V(0, 1, 0.2)).normalized()
	t = s.cross(d)
	k0 = rnd(0, 6)
	rows = [[a + d * L * h + (s * math.cos(k0 + j * math.tau / n) + t * math.sin(k0 + j * math.tau / n)) * r * w for j in range(n)] for h, w in ((-0.12, 0.9), (0.25, 1.0), (0.65, 0.58), (1.0, 0.03))]
	g = [rnd(0.85, 1.15) for _ in range(n)]
	lay(p, "bone_skin", rows, wrap=True, smooth=False, out=lambda c: c - (a + d * (c - a).dot(d)), crisp=lambda i, j: tuple(x * g[j] * (0.86 + 0.10 * i) for x in IVORY2))


def organfish():
	reset(890)
	part("root")
	z = 1.55
	b = "body"
	part(b, "root", (0, -0.2, z))
	part("jaw", b, (0, -1.35, z - 0.28))
	part("tail1", b, (0, 1.15, z))
	part("tail2", "tail1", (0, 1.95, z + 0.06))
	rows = [(0, -2.02, z - 0.02, 0.26, 0.20, 0.06), (0, -1.85, z + 0.0, 0.46, 0.34, 0.10), (0, -1.45, z + 0.02, 0.66, 0.55, 0.30), (0, -0.90, z + 0.02, 0.80, 0.72, 0.68), (0, -0.25, z, 0.82, 0.76, 0.80), (0, 0.45, z, 0.70, 0.66, 0.70), (0, 1.10, z + 0.02, 0.48, 0.47, 0.48), (0, 1.65, z + 0.05, 0.28, 0.28, 0.28), (0, 2.15, z + 0.10, 0.15, 0.16, 0.16)]
	sk = Skin(rows, fine=160)
	U = sk.where
	dark = lambda q, u, a, n: mix((0.050, 0.020, 0.090), (0.150, 0.050, 0.270), step(0.05, 0.35, fbm(q, 2.0)))
	sk.lay(b, "gash_deep", dark, 34, 28, 0.0, U(1.22), caps=True, lift=-0.05)
	sk.lay("tail1", "gash_deep", dark, 10, 18, U(1.05), U(2.02), caps=True, lift=-0.04)
	sk.lay("tail2", "gash_deep", dark, 5, 14, U(1.88), 1.0, caps=True, lift=-0.03)
	# where the keyboard runs along its side, the plates leave room for it
	ka = lambda y: (math.radians(50 - 4 * step(0.2, 1.1, y)), math.radians(4 + 3 * step(0.2, 1.1, y)))
	KY = (-0.52, 1.16)
	def keyed(y, a):
		a = (a + math.pi) % math.tau - math.pi
		side = a if abs(a) < math.pi / 2 else (math.pi - a if a > 0 else -math.pi - a)
		hi, lo = ka(y)
		return KY[0] - 0.06 < y < KY[1] and lo - 0.10 < side < hi + 0.10
	kit.R.seed(4)
	for nm, y0, y1, nu, na in ((b, -1.98, -0.55, 6, 11), (b, -0.55, 1.18, 8, 14), ("tail1", 1.18, 1.92, 5, 9), ("tail2", 1.92, 2.14, 2, 7)):
		plates(nm, sk.at, U(y0), U(y1), nu, na, slate, th=0.085 if nm == b else 0.055, gap=0.11, jit=0.20,
			skip=lambda fu, fa, y0=y0, y1=y1, na=na, nu=nu: keyed(y0 + (y1 - y0) * fu, (fa + (0.5 / na if int(fu * nu) % 2 else 0)) * math.tau))
	for sx in (-1, 1):
		S_ = (lambda a: math.pi - a) if sx < 0 else (lambda a: a)
		S_ = (lambda a: a) if sx < 0 else (lambda a: math.pi - a)
		n = 26
		for k in range(n):
			ya, yb = KY[0] + (KY[1] - KY[0]) * k / n, KY[0] + (KY[1] - KY[0]) * (k + 0.90) / n
			hi, lo = ka((ya + yb) / 2)
			drop = 0.03 * noise.noise(V(k * 1.7, sx, 0))
			g = (lambda k_: tuple(x * k_ for x in (0.74, 0.65, 0.50)))(rnd(0.88, 1.10))
			pts = []
			for y, a_, l_ in ((ya, lo, 0.075), (yb, lo, 0.075), (yb, hi, 0.055), (ya, hi, 0.055)):
				pts.append(sk.at(U(y), S_(a_), l_ - drop)[0])
			lowp = [sk.at(U(y), S_(a_), -0.03)[0] for y, a_ in ((ya, lo - 0.02), (yb, lo - 0.02))]
			mid = (pts[0] + pts[2]) * 0.5
			nn = sk.at(U((ya + yb) / 2), S_((lo + hi) / 2))[1]
			lay(b, "bone_skin", [[pts[3], pts[2]], [(pts[3] + pts[0]) * 0.5 + nn * 0.03, (pts[2] + pts[1]) * 0.5 + nn * 0.03], [pts[0], pts[1]]], smooth=False, out=lambda c, nn=nn: nn, crisp=lambda i, j, g=g: g)
			lay(b, "bone_skin", [[pts[0], pts[1]], lowp], smooth=False, out=lambda c, nn=nn: nn - V(0, 0, 1.5), crisp=lambda i, j, g=g: tuple(x * 0.62 for x in g))
			if k % 7 not in (2, 6):
				yc = yb + 0.004
				w_ = (yb - ya) * 0.29
				q = [sk.at(U(yc + dy), S_(a_), 0.14)[0] for dy, a_ in ((-w_, hi - (hi - lo) * 0.58), (w_, hi - (hi - lo) * 0.58), (w_, hi - 0.02), (-w_, hi - 0.02))]
				r_ = [sk.at(U(yc + dy * 1.25), S_(a_), 0.05)[0] for dy, a_ in ((-w_, hi - (hi - lo) * 0.62), (w_, hi - (hi - lo) * 0.62), (w_, hi - 0.01), (-w_, hi - 0.01))]
				c0 = sum(r_, V(0, 0, 0)) / 4
				lay(b, "shell_skin", [r_, q], wrap=True, smooth=False, out=lambda c, c0=c0: c - c0, crisp=lambda i, j: (0.055, 0.050, 0.062))
				lay(b, "shell_skin", [[q[0], q[1]], [q[3], q[2]]], smooth=False, out=lambda c, nn=nn: nn, crisp=lambda i, j: (0.085, 0.078, 0.095))
		# brass rails above and below the keys, and straps over the body
		for ed_, l_ in ((0, 0.05), (1, 0.05)):
			pts = [sk.at(U(KY[0] + (KY[1] - KY[0]) * i / 12), S_(ka(KY[0] + (KY[1] - KY[0]) * i / 12)[ed_] + (0.05 if ed_ == 0 else -0.05)), l_) for i in range(13)]
			slab(b, "brass_dull", [q for q, _ in pts], [n_ for _, n_ in pts], 0.065, 0.05, 0.0, 1.1)
		# side fins with a brass cuff
		nm = "fin_L" if sx < 0 else "fin_R"
		r0 = V(sx * 0.70, -0.62, z - 0.36)
		part(nm, b, r0)
		f = Fin([r0 + V(-sx * 0.08, -0.26, 0.06), r0 + V(sx * 0.50, -0.30, -0.10), r0 + V(sx * 1.05, -0.02, -0.36), r0 + V(sx * 1.62, 0.55, -0.66)], [r0 + V(-sx * 0.08, 0.26, 0.02), r0 + V(sx * 0.40, 0.42, -0.10), r0 + V(sx * 0.86, 0.66, -0.34), r0 + V(sx * 1.52, 0.74, -0.68)], 0.20)
		f.lay(nm, "gash_deep", lambda q, u, v, s: dark(q, 0, 0, None), 16, 8)
		for s_ in (1.0, -1.0):
			plates(nm, lambda u, v, l=0.0, s_=s_: f.at(u, min(0.995, max(0.005, v)), l, s_), 0.02, 0.99, 6, 3, slate, 0.0, 1.0, 0.035, 0.09, 0.22, stagger=False)
		ring = [r0 + V(sx * 0.16 + sx * 0.05 * math.sin(k * math.tau / 14), 0.02 + 0.40 * math.cos(k * math.tau / 14), -0.02 + 0.20 * math.sin(k * math.tau / 14)) for k in range(15)]
		slab(nm, "brass_dull", ring, [q - (r0 + V(sx * 0.16, 0.02, -0.02)) for q in ring], 0.20, 0.05, 0.0, 1.15)
		for k in range(0, 14, 2):
			sphere(nm, "brass", 0.036, ring[k] + (ring[k] - (r0 + V(sx * 0.16, 0.02, -0.02))).normalized() * 0.06, seg=7, rings=5)
		r1 = V(sx * 0.36, 1.12, z - 0.30)
		f2 = Fin([r1, r1 + V(sx * 0.32, 0.10, -0.10), r1 + V(sx * 0.62, 0.42, -0.22)], [r1 + V(0, 0.30, 0), r1 + V(sx * 0.24, 0.48, -0.10), r1 + V(sx * 0.56, 0.62, -0.23)], 0.10)
		f2.lay("tail1", "shell_skin", lambda q, u, v, s: slate(q, 0, 0, None), 9, 6)
		# the skull round its mouth
		pts = [(sx * 0.02, -2.10, z - 0.03), (sx * 0.24, -2.00, z - 0.02), (sx * 0.47, -1.76, z - 0.02), (sx * 0.64, -1.42, z - 0.08)]
		slab(b, "bone_skin", pts, [V(sx * 0.1, -1, 0.3), V(sx * 0.5, -1, 0.3), V(sx * 0.9, -0.6, 0.2), V(sx, -0.2, 0.1)], [0.30, 0.34, 0.32, 0.20], 0.11, 0.03, 1.72)
		kit.R.seed(9 + sx)
		for x, y, L_, r_ in ((0.09, -2.08, 0.40, 0.085), (0.25, -1.99, 0.26, 0.070), (0.38, -1.88, 0.34, 0.075), (0.50, -1.72, 0.24, 0.065), (0.58, -1.56, 0.20, 0.055)):
			fang(b, (sx * x, y, z - 0.12), (sx * 0.05, -0.12, -1), L_, r_)
		jp = [(sx * 0.02, -2.14, z - 0.80), (sx * 0.22, -2.04, z - 0.76), (sx * 0.43, -1.80, z - 0.62), (sx * 0.62, -1.40, z - 0.36)]
		slab("jaw", "bone_skin", jp, [V(sx * 0.1, -1, 0.0), V(sx * 0.5, -1, -0.1), V(sx * 0.9, -0.6, -0.1), V(sx, -0.2, -0.1)], [0.26, 0.34, 0.36, 0.22], 0.12, 0.03, 1.66)
		for x, y, L_, r_ in ((0.16, -2.04, 0.38, 0.080), (0.32, -1.92, 0.24, 0.065), (0.44, -1.76, 0.32, 0.070), (0.54, -1.56, 0.20, 0.055)):
			fang("jaw", (sx * x, y, z - 0.62 + 0.35 * (x - 0.16)), (sx * 0.05, -0.08, 1), L_, r_)
		gash(b, sk.at, [(U(-1.70), S_(1.05)), (U(-1.45), S_(0.80)), (U(-1.10), S_(0.95)), (U(-0.80), S_(0.62))], 0.10, 0.12, forks=1, seed=5 + sx)
		gash(b, sk.at, [(U(-1.35), S_(0.25)), (U(-1.05), S_(0.05)), (U(-0.78), S_(-0.18))], 0.10, 0.12, forks=1, seed=15 + sx)
		sphere(b, "eye", 0.045, sk.at(U(-1.42), S_(0.52), 0.05)[0], seg=9, rings=7)
	low = Skin([(0, -2.02, z - 0.82, 0.12, 0.05, 0.10), (0, -1.80, z - 0.76, 0.36, 0.06, 0.16), (0, -1.45, z - 0.62, 0.54, 0.10, 0.24), (0, -1.10, z - 0.48, 0.60, 0.16, 0.26)], fine=50)
	low.lay("jaw", "gash_deep", dark, 12, 18, caps=True)
	plates("jaw", low.at, 0.05, 0.95, 3, 6, slate, math.pi, math.tau, 0.05, 0.10, 0.2)
	sphere(b, "gash_deep", 1.0, (0, -1.55, z - 0.20), scale=(0.44, 0.40, 0.20), seg=12, rings=7)
	# the pipes: bones, bound to a perforated brass bed along its back
	bed = [sk.at(U(-1.05 + 2.55 * i / 14), math.pi / 2, 0.06) for i in range(15)]
	slab(b, "brass_dull", [q for q, _ in bed[:13]], [n for _, n in bed[:13]], 0.34, 0.09, 0.0, 1.05)
	for i in range(1, 12):
		q = (bed[i][0] + bed[i + 1][0]) * 0.5
		for sx in (-1, 1):
			cyl(b, "black", 0.036, 0.02, q + V(sx * 0.10, 0, 0.085), n=8, rot=rot_to(bed[i][1]))
	pp = [(-1.16, 0.66, 0.135), (-0.92, 0.80, 0.120), (-0.62, 1.32, 0.175), (-0.28, 1.46, 0.180), (0.04, 1.40, 0.155), (0.30, 1.02, 0.118), (0.52, 0.86, 0.112), (0.72, 0.74, 0.100), (0.90, 0.62, 0.090), (1.06, 0.52, 0.078), (1.20, 0.43, 0.068), (1.33, 0.35, 0.058), (1.45, 0.28, 0.050)]
	for k, (y, L_, r) in enumerate(pp):
		q, n = sk.at(U(y), math.pi / 2, 0.02)
		par = b if y < 1.15 else "tail1"
		d = V(0, -0.10 + 0.20 * k / 12, 1)
		pipe(par, q, d, L_, r, lambda w, h, a: tuple(x * (0.80 + 0.24 * h) for x in bonec(w)), n=14, rag=0.03, flare=0.10, bend=(0, 0.16 + 0.06 * (k % 3), 0.0), rim=(0.74, 0.64, 0.48), inside=(0.20, 0.13, 0.08), mat="bone_skin")
		band(par, q + d.normalized() * 0.10, d, r * 1.16, "brass_dull", 0.09)
		if k in (4, 5):
			band(par, q + d.normalized() * L_ * 0.55 + V(0, 0.05, 0), d, r * 1.08, "brass_dull", 0.07)
	for y, w in ((-1.18, 0.16), (-0.44, 0.15), (0.28, 0.13), (0.86, 0.12), (1.30, 0.12), (1.72, 0.13), (1.98, 0.15)):
		par = b if y < 1.15 else ("tail1" if y < 1.9 else "tail2")
		a_ = (30, 150) if y < 1.15 else (-80, 260)
		n_ = 15
		a_ = (58, 122) if KY[0] - 0.05 < y < KY[1] else a_
		pts = [sk.at(U(y), math.radians(a_[0] + (a_[1] - a_[0]) * i / n_), 0.10 if y < 1.15 else 0.07) for i in range(n_ + 1)]
		slab(par, "brass_dull", [q for q, _ in pts], [n for _, n in pts], w, 0.045, 0.0, 1.1)
		for i in range(1, n_, 3):
			sphere(par, "brass", 0.030, pts[i][0] + pts[i][1] * 0.05, seg=6, rings=4)
	# the tail, two broken blades
	for sg in (-1, 1):
		r2 = V(0, 2.02, z + 0.10)
		f = Fin([r2 + V(0, -0.02, sg * 0.10), r2 + V(0.02, 0.22, sg * 0.42), r2 + V(0.04, 0.55, sg * 0.86), r2 + V(0.06, 1.05, sg * 1.18)], [r2 + V(0, 0.22, sg * 0.0), r2 + V(0, 0.52, sg * 0.18), r2 + V(0, 0.80, sg * 0.46), r2 + V(0.04, 1.12, sg * 1.12)], 0.15, up=(1, 0, 0))
		f.lay("tail2", "gash_deep", lambda q, u, v, s: dark(q, 0, 0, None), 14, 7)
		for s_ in (1.0, -1.0):
			plates("tail2", lambda u, v, l=0.0, s_=s_: f.at(u, min(0.995, max(0.005, v)), l, s_), 0.02, 0.99, 5, 2, slate, 0.0, 1.0, 0.030, 0.09, 0.2, stagger=False)
	fd = Fin([(0, 1.58, z + 0.30), (0, 1.66, z + 0.50), (0, 1.90, z + 0.66)], [(0, 1.90, z + 0.24), (0, 1.94, z + 0.36), (0, 2.02, z + 0.56)], 0.07, up=(1, 0, 0))
	fd.lay("tail1", "shell_skin", lambda q, u, v, s: slate(q, 0, 0, None), 8, 5)
	# dead lamps, and red weed streaming off everything
	lamps = []
	for k, (q, s_, par) in enumerate((((-0.86, -0.95, z - 0.62), 1.75, b), ((0.86, -0.95, z - 0.62), 1.75, b), ((-0.72, 0.35, z - 0.50), 1.45, b), ((0.72, 0.35, z - 0.50), 1.45, b), ((-0.10, 1.86, z - 0.10), 1.2, "tail1"))):
		nm = "lamp%d" % k
		part(nm, par, q)
		chain(nm, [V(*q) + V(0, 0, 0.10), V(*q) - V(0, 0, 0.14)], 0.05, 0.015, "brass_dull")
		dead_lantern(nm, V(*q) - V(0, 0, 0.12), s_, "glass_dead")
		lamps.append(nm)
	weeds = []
	kit.R.seed(21)
	for k, (q, d, L_, par) in enumerate((((-0.62, -1.62, z - 0.55), (-0.5, 0.7, -0.7), 0.85, b), ((0.62, -1.62, z - 0.55), (0.5, 0.7, -0.7), 0.85, b), ((-0.74, 0.0, z - 0.45), (-0.5, 0.9, -0.5), 1.05, b), ((0.74, 0.0, z - 0.45), (0.5, 0.9, -0.5), 1.05, b), ((-0.62, 0.72, z - 0.35), (-0.5, 1.0, -0.4), 1.0, b), ((0.62, 0.72, z - 0.35), (0.5, 1.0, -0.4), 1.0, b),
			((0.05, 0.50, z + 1.62), (0.2, 1.0, 0.1), 0.85, b), ((-0.05, 0.98, z + 1.05), (-0.2, 1.0, 0.1), 0.80, b), ((0.1, -1.18, z + 0.62), (0.7, 0.5, -0.4), 0.55, b), ((0.0, 2.05, z - 0.05), (0.2, 1.0, -0.3), 0.75, "tail2"), ((0.03, 2.62, z + 0.85), (0.2, 1.0, -0.2), 0.60, "tail2"), ((-0.35, 0.30, z + 0.62), (-0.8, 0.6, -0.5), 0.50, b), ((0.35, 0.30, z + 0.62), (0.8, 0.6, -0.5), 0.50, b))):
		streamer(par, q, d, L_, 0.19, seed=k * 1.1)
	build_objects()
	def go(k):
		d = {b: lambda ph: ((0, 0, S(ph, 0.10 * k)), (S(ph, 2.4 * k, 0.1), S(ph, 2.2 * k, 0.4), S(ph, -3 * k)), None), "jaw": lambda ph: (None, (5 + S(ph * 2, 4 * k), 0, 0), None), "tail1": lambda ph: (None, (0, 0, S(ph, 11 * k, -0.12)), None), "tail2": lambda ph: (None, (0, 0, S(ph, 19 * k, -0.25)), None),
			"fin_L": lambda ph: (None, (S(ph, 5 * k), S(ph, 14 * k, 0.15), 0), None), "fin_R": lambda ph: (None, (S(ph, 5 * k), -S(ph, 14 * k, 0.15), 0), None)}
		for i, nm in enumerate(lamps):
			d[nm] = lambda ph, i=i: (None, (S(ph, 12 * k, i * 0.2), S(ph, 8 * k, i * 0.3), 0), None)
		return d
	pl_ = go(0.6)
	pl_[b] = lambda ph: ((0, 0, 0.12 * abs(S(ph * 2))), (S(ph * 4, 3), S(ph * 2, 5), 0), (1 + 0.025 * S(ph * 8), 1, 1 + 0.035 * S(ph * 8, 1, 0.25)))
	pl_["jaw"] = lambda ph: (None, (16 + 9 * S(ph * 4), 0, 0), None)
	anims({"walk": (52, go(1.0)), "idle": (76, go(0.7)), "play": (48, pl_)}, n=16)
	export("organfish", ao_dist=0.45)


# ------------------------------------------------------------------ the bellows fish
def bellowfish():
	reset(900)
	part("root")
	z = 1.35
	b = "body"
	part(b, "root", (0, 0, z))
	part("jaw", b, (0, -0.42, z - 0.12))
	part("tail", b, (0, 0.92, z + 0.10))
	inner = Skin([(0, -0.62, z, 0.24, 0.20, 0.20), (0, -0.30, z, 0.36, 0.33, 0.35), (0, 0.10, z, 0.36, 0.35, 0.36), (0, 0.50, z + 0.03, 0.28, 0.28, 0.28), (0, 0.90, z + 0.09, 0.13, 0.13, 0.13)], fine=70)
	glow = lambda q, u, a, n: mix((0.055, 0.015, 0.100), (0.170, 0.040, 0.330), step(0.0, 0.35, fbm(q, 3.2)))
	inner.lay(b, "gloom_skin", glow, 20, 20, caps=True)
	kit.R.seed(3)
	for k in range(9):
		u0, a0 = rnd(0.25, 0.75), k * 0.75
		pts = [inner.at(min(0.95, u0 + 0.07 * i), a0 + rnd(-0.22, 0.22) + 0.06 * i, 0.012)[0] for i in range(5)]
		tube(b, "vein_hot", pts, [0.006, 0.013, 0.015, 0.011, 0.003], n=4)
	# ribs and spine
	for k in range(6):
		u = 0.30 + 0.125 * k
		w = 0.085 - 0.008 * k
		pts, nn = [], []
		for i in range(23):
			a = math.radians(-64 + 308 * i / 22)
			q, n = inner.at(u + 0.035 * math.cos(a - math.pi / 2), a, 0.035)
			pts.append(q)
			nn.append(n)
		n0 = len(P(b).chunks)
		slab(b, "bone_skin", pts, nn, [w * (0.45 + 0.75 * math.sin(math.pi * i / 22)) for i in range(23)], 0.055, 0.0, 1.62 * rnd(0.92, 1.06))
	for k in range(9):
		q, n = inner.at(0.22 + 0.092 * k, math.pi / 2, 0.055)
		box(b, "bone_skin", (0.10, 0.085, 0.085), q, bevel=0.022, tint=1.7)
	for k, h in enumerate((0.26, 0.36, 0.34, 0.26, 0.19, 0.14)):
		q, n = inner.at(0.32 + 0.115 * k, math.pi / 2, 0.08)
		tk = bez(q - V(0, 0.02, 0.03), q + V(0, 0.02, h * 0.6), q + V(0, h * 0.62, h), 5)
		tube(b, "bone_skin", tk, [0.075, 0.066, 0.052, 0.036, 0.020, 0.003], n=6, smooth=False, tint=1.7)
	# the skull
	hk = Skin([(0, -1.02, z + 0.02, 0.14, 0.09, 0.05), (0, -0.94, z + 0.05, 0.25, 0.15, 0.06), (0, -0.76, z + 0.10, 0.34, 0.24, 0.08), (0, -0.54, z + 0.12, 0.38, 0.29, 0.12), (0, -0.34, z + 0.10, 0.34, 0.27, 0.18), (0, -0.22, z + 0.08, 0.24, 0.20, 0.14)], fine=60)
	plates(b, hk.at, 0.02, 0.98, 5, 9, bonec, -0.35, math.pi + 0.35, 0.040, 0.05, 0.16, "bone_skin", stagger=False, rim=1.15, skip=lambda fu, fa: 0.22 < fu < 0.60 and (0.08 < fa < 0.24 or 0.76 < fa < 0.92))
	hk.lay(b, "gloom_skin", glow, 14, 18, caps=True, lift=-0.012)
	for sx in (-1, 1):
		e = V(sx * 0.315, -0.70, z + 0.135)
		ring = [e + V(sx * 0.05 * math.cos(k * math.tau / 10) * 0.5 + sx * 0.02, 0.15 * math.cos(k * math.tau / 10), 0.105 * math.sin(k * math.tau / 10)) for k in range(11)]
		slab(b, "bone_skin", ring, [V(sx, -0.25, 0.25)] * 11, 0.062, 0.055, 0.0, 1.75)
		sphere(b, "eye", 0.036, e + V(-sx * 0.015, -0.02, 0), seg=8, rings=6)
		tusk(b, [e + V(0, 0.13, 0.08), e + V(sx * 0.06, 0.22, 0.13), e + V(sx * 0.08, 0.36, 0.14)], 0.055, "shell_bonec", "shell_bonec", 0.5, 5)
		for x, y, L_, r_ in ((0.055, -1.05, 0.15, 0.038), (0.15, -1.00, 0.21, 0.045), (0.235, -0.90, 0.13, 0.036), (0.295, -0.78, 0.17, 0.040), (0.325, -0.65, 0.11, 0.032)):
			fang(b, (sx * x, y, z + 0.02), (sx * 0.08, -0.12, -1), L_, r_)
		jp = [(sx * 0.02, -1.06, z - 0.40), (sx * 0.15, -1.00, z - 0.375), (sx * 0.28, -0.82, z - 0.30), (sx * 0.34, -0.55, z - 0.18), (sx * 0.31, -0.36, z - 0.06)]
		slab("jaw", "bone_skin", jp, [V(sx * 0.1, -1, 0), V(sx * 0.6, -1, 0), V(sx, -0.5, 0), V(sx, -0.1, 0), V(sx, 0.2, 0)], [0.12, 0.16, 0.16, 0.15, 0.10], 0.06, 0.015, 1.68)
		for x, y, L_, r_ in ((0.045, -1.04, 0.22, 0.050), (0.15, -0.98, 0.15, 0.040), (0.235, -0.87, 0.19, 0.042), (0.29, -0.74, 0.12, 0.034)):
			fang("jaw", (sx * x, y, z - 0.33 + 0.30 * (x - 0.05)), (sx * 0.08, -0.10, 1), L_, r_)
	gash(b, hk.at, [(0.42, 1.50), (0.32, 1.32), (0.22, 1.45), (0.12, 1.28)], 0.055, 0.055, forks=2, seed=2)
	jb = Skin([(0, -0.98, z - 0.40, 0.08, 0.02, 0.05), (0, -0.78, z - 0.34, 0.25, 0.03, 0.09), (0, -0.50, z - 0.22, 0.30, 0.05, 0.12), (0, -0.34, z - 0.12, 0.26, 0.06, 0.12)], fine=40)
	jb.lay("jaw", "gloom_skin", glow, 10, 14, caps=True)
	# the tuning fork
	part("fork", b, (0, -0.52, z + 0.42))
	c = V(0, -0.52, z + 0.42)
	lathe("fork", "brass_dull", [(0.155, -0.02), (0.165, 0.02), (0.155, 0.07), (0.10, 0.09), (0.085, 0.14)], c, n=14, smooth=False)
	for k in range(7):
		a = k * math.tau / 7
		sphere("fork", "brass", 0.022, c + around_(0.13, a, 0.075), seg=6, rings=4)
	beam("fork", c + V(0, 0, 0.10), c + V(0, 0, 0.30), 0.065, 0.065, "brass_dull", up=(0, 1, 0))
	arc = [c + V(math.sin(math.radians(t)) * 0.15, 0, 0.43 - math.cos(math.radians(t)) * 0.13) for t in range(-90, 91, 18)]
	arc = [c + V(-0.15, 0, 1.02)] + arc + [c + V(0.15, 0, 1.02)]
	slab("fork", "brass_dull", arc, (0, -1, 0), 0.085, 0.075, 0.0, 1.15)
	slab("fork", "brass_dull", arc, (0, 1, 0), 0.085, 0.010, 0.0, 1.0)
	# the wings: two squeeze-boxes, folded leather between brass frames
	VEL = ((0.155, 0.035, 0.060), (0.270, 0.080, 0.105))
	for sx in (-1, 1):
		nm = "wing_L" if sx < 0 else "wing_R"
		tp = "tipw_L" if sx < 0 else "tipw_R"
		r0 = V(sx * 0.40, -0.02, z + 0.08)
		part(nm, b, r0)
		tube(nm, "bone_skin", [r0 - V(sx * 0.10, 0, 0), r0 + V(sx * 0.12, 0, 0.02), r0 + V(sx * 0.24, 0, 0.02)], [0.055, 0.040, 0.060], n=7, smooth=False, tint=1.7)
		ax = V(sx, 0, 0.10).normalized()
		cuffc = r0 + ax * 0.30
		cyl(nm, "brass_dull", 0.17, 0.13, cuffc - ax * 0.065, n=16, rot=rot_to(ax), bevel=0.012)
		torus(nm, "brass", 0.17, 0.022, cuffc + ax * 0.065, rot=rot_to(ax), seg=18, segr=5)
		for k in range(8):
			a = k * math.tau / 8
			sphere(nm, "brass", 0.020, cuffc + V(0, math.cos(a), math.sin(a)) * 0.17, seg=5, rings=4)
		N = 10
		def edge(t, w):
			# w: -1 front, 0 middle, 1 back
			x = 0.36 + 1.22 * t
			lift_ = 0.16 * t + 0.10 * math.sin(t * 2.4)
			f_, k_ = -0.10 - 0.50 * t ** 0.8, 0.10 + 0.52 * t ** 0.9 + 0.10 * math.sin(math.pi * t)
			y = {-1: f_, 0: (f_ + k_) * 0.5 + 0.03, 1: k_}[w]
			return r0 + V(sx * x, y, lift_)
		for w0, w1 in ((-1, 0), (0, 1)):
			grid, col = [], []
			for i in range(N + 1):
				t = i / N
				zg = 0.075 * (1 if i % 2 else -1) * (0.35 + 0.65 * t)
				row, cr = [], []
				for j in range(6):
					v = j / 5
					q = edge(t, w0).lerp(edge(t, w1), v)
					hem = 0.0 if j not in (0, 5) else (0.045 if i % 2 else -0.02) * (1 if j else -1) * (0 if (w0 == -1 and j == 5) or (w0 == 0 and j == 0) else 1)
					row.append(q + V(0, hem, zg))
					cr.append(mix(VEL[0], VEL[1], 0.9 if i % 2 else 0.12))
				grid.append(row)
				col.append(cr)
			tear = {(7, 2), (7, 3), (8, 2), (4, 4)} if w0 == 0 else {(8, 3), (6, 1)}
			tear = tear if sx > 0 else {(8, 1), (8, 2), (5, 3)}
			lay(nm, "cloth_skin", grid, col, smooth=False, out=lambda c: V(0, 0, 1), crisp=lambda i, j: False if (i, j) in tear else None)
			lay(nm, "cloth_skin", [[q - V(0, 0, 0.02) for q in r_] for r_ in grid], [[tuple(x * 0.6 for x in c) for c in r_] for r_ in col], smooth=False, out=lambda c: V(0, 0, -1), crisp=lambda i, j: False if (i, j) in tear else None)
			for j_ in ((0, 5) if w0 == -1 else (5,)):
				tube(nm, "brass_dull", [r_[j_] for r_ in grid], 0.022, n=5, smooth=False, tint=1.15)
			if w1 == 1 or w0 == -1:
				pass
		endp = [edge(1, -1), edge(1, 0), edge(1, 1)]
		tube(nm, "brass_dull", [q + V(0, 0, 0.0) for q in endp], 0.030, n=6, tint=1.15)
		for q, r_ in ((endp[0], 0.070), (endp[1], 0.055), (endp[2], 0.070), (edge(0.5, 1), 0.045), (edge(0.5, -1), 0.040)):
			sphere(nm, "brass", r_, q, seg=10, rings=7)
		# little fins under the jaw
		q0 = V(sx * 0.34, -0.30, z - 0.22)
		tubes = []
		for k in range(4):
			d = V(sx * (0.80 - 0.12 * k), -0.30 + 0.34 * k, -0.42 + 0.05 * k).normalized()
			tubes.append((q0, q0 + d * (0.46 - 0.04 * k)))
			tube(b, "bone_skin", [q0, q0 + d * 0.25 + V(0, 0, 0.03), q0 + d * (0.48 - 0.04 * k)], [0.030, 0.022, 0.004], n=5, tint=1.6)
		for (a_, c_), (a2, c2) in zip(tubes, tubes[1:]):
			m = (c_ + c2) * 0.5 + (q0 - (c_ + c2) * 0.5) * 0.25
			for sg in (1, -1):
				lay(b, "cloth_skin", [[q0, q0], [q0.lerp(c_, 0.6), q0.lerp(c2, 0.6)], [c_, c2]], [[VEL[0]] * 2, [VEL[1]] * 2, [(0.36, 0.20, 0.19)] * 2], out=lambda c, sg=sg: V(0, 0, sg))
	# the tail
	t0 = V(0, 1.02, z + 0.13)
	cyl("tail", "bone_skin", 0.075, 0.16, t0 - V(0, 0.10, 0.02), n=9, rot=(-82, 0, 0), tint=1.6)
	for sg in (1, -1):
		for k in range(4):
			d = V(0, 0.55 + 0.20 * k, sg * (1.0 - 0.24 * k)).normalized()
			L_ = 0.62 - 0.07 * k if sg > 0 else 0.50 - 0.06 * k
			tube("tail", "bone_skin", [t0, t0 + d * L_ * 0.5 + V(0, 0.03, 0), t0 + d * L_ + V(0, 0.08, 0)], [0.036, 0.028, 0.004], n=5, tint=1.6)
			if k:
				for s_ in (1, -1):
					lay("tail", "cloth_skin", [[t0, t0], [t0.lerp(last, 0.6), t0 + d * L_ * 0.6 + V(0, 0.04, 0)], [last, t0 + d * L_ + V(0, 0.08, 0)]], [[VEL[0]] * 2, [VEL[1]] * 2, [(0.36, 0.20, 0.19)] * 2], out=lambda c, s_=s_: V(s_, 0, 0))
			last = t0 + d * L_ + V(0, 0.08, 0)
	build_objects()
	def fly(k, jaw):
		sq = lambda ph: 0.80 + 0.20 * S(ph, 1, 0.25)
		return {b: lambda ph: ((0, 0, S(ph, 0.10 * k, 0.45)), (S(ph, 3 * k), S(ph, 2, 0.2), 0), None), "jaw": lambda ph: (None, (jaw * (0.5 + 0.5 * S(ph * 2)), 0, 0), None), "tail": lambda ph: (None, (0, 0, S(ph, 16 * k, 0.1)), None), "fork": lambda ph: (None, (0, S(ph * 6, 2.5), 0), None),
			"wing_L": lambda ph: (None, (0, S(ph, 26 * k) , 0), (sq(ph), 1, 1)), "wing_R": lambda ph: (None, (0, -S(ph, 26 * k), 0), (sq(ph), 1, 1))}
	anims({"fly": (20, fly(1.0, 8)), "walk": (20, fly(1.0, 8)), "idle": (30, fly(0.7, 6)), "hum": (18, {**fly(0.5, 24), "fork": lambda ph: (None, (0, S(ph * 8, 7), 0), None)})}, n=14)
	export("bellowfish", ao_dist=0.25)


def around_(r, a, z):
	return V(math.cos(a) * r, math.sin(a) * r, z)


kit.PAL.update({
	"bone_skin": ((0.40, 0.345, 0.255), 0.80, 0.0, None, 0, 0.0),
	"shell_bonec": ((0.70, 0.60, 0.45), 0.80, 0.0, None, 0, 0.0),
	"gash_deep": ((0.09, 0.03, 0.16), 0.55, 0.0, (0.20, 0.06, 0.42), 0.35, 0.0),
	"gloom_skin": ((0.10, 0.04, 0.20), 0.45, 0.0, (0.26, 0.08, 0.62), 0.55, 0.0),
	"vein_hot":  ((0.56, 0.24, 0.92), 0.30, 0.0, (0.56, 0.20, 1.0), 1.5, 0.0),
	"cloth_skin": ((0.40, 0.40, 0.42), 0.90, 0.0, None, 0, 0.0),
})
ALL = {"organfish": organfish, "bellowfish": bellowfish}
if __name__ == "__main__":
	which = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["all"]
	for k, fn in ALL.items():
		if "all" in which or k in which:
			fn()
