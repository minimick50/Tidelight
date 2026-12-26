"""Those who are always there, after their drawings in design/design_people.png: the Keeper, the girl and the seal (with the Keeper's
fellow Osk, and a stranded pup). Front = -Y, feet on the ground. Legs and arms bend: leg_L > shin_L, arm_L > fore_L, and the same on the right."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import kit
from critter import V, slab, bez, rot_to
from people import walk_spec, limbs
from mathutils import Matrix, noise
import skin
from skin import mix, step, fbm, curve, dye

# (the finishes are ones that data/palette.json has already)
kit.PAL.update({"fur_skin": ((0.40, 0.40, 0.42), 0.55, 0.0, None, 0, 0.0), "face_skin": ((0.80, 0.50, 0.35), 0.60, 0.0, None, 0, 0.0), "hair_skin": ((0.30, 0.12, 0.05), 0.50, 0.0, None, 0, 0.0),
	"cloth_skin": ((0.40, 0.40, 0.42), 0.90, 0.0, None, 0, 0.0), "wax_skin": ((0.70, 0.40, 0.05), 0.70, 0.0, None, 0, 0.0)})


# ------------------------------------------------------------------ how a figure is drawn
class Blob:
	"""one smooth skin drawn over a few eggs that all hold the point c: how far it is from c in a direction d. eggs = [(middle, (x, y, z radii))]"""

	def __init__(self, c, eggs, k=9.0):
		self.c, self.k = V(c), k
		self.eggs = [(V(e), V(r)) for e, r in eggs]
		self.bumps = []                                    # [(direction, how high, how wide)]

	def far(self, d):
		t_ = 0.0
		for e, r in self.eggs:
			o = V((self.c.x - e.x) / r.x, (self.c.y - e.y) / r.y, (self.c.z - e.z) / r.z)
			w = V(d.x / r.x, d.y / r.y, d.z / r.z)
			a, b, c_ = w.dot(w), o.dot(w), o.dot(o) - 1
			q = b * b - a * c_
			if q > 0:
				t_ += max(0.0, (-b + math.sqrt(q)) / a) ** self.k
		return t_ ** (1 / self.k) + sum(h * math.exp(-((d - o).length / w) ** 2) for o, h, w in self.bumps)

	def at(self, d, lift=0.0):
		d = V(d).normalized()
		q = self.c + d * self.far(d)
		return q + self.n(d) * lift if lift else q

	def n(self, d):
		d = V(d).normalized()
		s_ = d.cross(V(0, 0, 1) if abs(d.z) < 0.9 else V(1, 0, 0)).normalized()
		u_ = s_.cross(d)
		f = lambda w: self.c + w.normalized() * self.far(w.normalized())
		n = (f(d + s_ * 0.02) - f(d - s_ * 0.02)).cross(f(d + u_ * 0.02) - f(d - u_ * 0.02)).normalized()
		return n if n.dot(d) > 0 else -n

	def front(self, x, z):
		"""the point in front (towards -Y) that has this x and z"""
		a, b = self.c.y - 1.2, self.c.y
		for _ in range(26):
			m = (a + b) / 2
			q = V(x, m, z) - self.c
			if q.length > self.far(q.normalized()):
				a = m
			else:
				b = m
		return V(x, b, z)

	def lay(self, p, mat, paint, nu, nv):
		grid, cols = [], []
		for i in range(nv + 1):
			th = math.pi * max(0.006, min(0.994, i / nv))
			row, dy = [], []
			for j in range(nu):
				ph = j * math.tau / nu
				d = V(math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th))
				row.append(self.at(d))
				dy.append(paint(row[-1], self.n(d), d))
			grid.append(row)
			cols.append(dy)
		skin.lay(p, mat, grid, cols, wrap=True, caps=True, out=lambda q: q - self.c)

	def spot(self, p, mat, d, a, b, turn, col, lift=0.0022, n=10):
		"""a flat oval laid on it, a wide and b long"""
		d = V(d).normalized()
		q, nn = self.at(d), self.n(d)
		up = (V(0, 0, 1) - nn * nn.z).normalized() if abs(nn.z) < 0.95 else V(0, 1, 0)
		sd = up.cross(nn).normalized()
		cs, sn = math.cos(turn), math.sin(turn)
		def place(x, y):
			w = q + sd * (x * cs - y * sn) + up * (x * sn + y * cs) - self.c
			return self.at(w, lift)
		skin.decal(p, [([(math.cos(t * math.tau / n) * a, math.sin(t * math.tau / n) * b) for t in range(n)], col)], place, mat=mat, cuts=0)


def sleeve(p, mat, pts, rr, paint, n=12, up=(0, 0, 1)):
	"""a limb along pts with a width and a height at each of them, painted by paint(point, normal, how far along)"""
	pts = [V(q) for q in pts]
	grid, cols = [], []
	for k, q in enumerate(pts):
		t = (pts[min(len(pts) - 1, k + 1)] - pts[max(0, k - 1)]).normalized()
		s_ = t.cross(V(up)).normalized()
		u_ = s_.cross(t).normalized()
		w, h = rr[k] if isinstance(rr[k], tuple) else (rr[k], rr[k])
		row, dy = [], []
		for m in range(n):
			a = m * math.tau / n
			o = s_ * math.cos(a) * w + u_ * math.sin(a) * h
			row.append(q + o)
			dy.append(paint(q + o, o.normalized() if o.length > 1e-6 else t, k / (len(pts) - 1)))
		grid.append(row)
		cols.append(dy)
	near = lambda c: min(pts, key=lambda q: (q - c).length)
	skin.lay(p, mat, grid, cols, wrap=True, caps=True, out=lambda c: c - near(c))


def locks(p, pts, r, cols, n=7, m=14, flat=0.62):
	"""one strand of hair along pts, thick near the root and curling to a point, streaked lighter and darker along it"""
	line = [V(q) for q in curve([tuple(q) for q in pts], m)]
	a, b = cols
	k0 = rnd(0, 9)
	fat = lambda t: r * (0.35 + 0.75 * math.sin(math.pi * min(1.0, 0.18 + 0.66 * t))) * (1.0 - t ** 3.0) + 0.0008
	rows, cs = [], []
	s_ = None
	for i, q in enumerate(line):
		f = (line[min(m, i + 1)] - line[max(0, i - 1)]).normalized()
		if s_ is None:
			s_ = f.cross(V(0, 0, 1) if abs(f.z) < 0.9 else V(0, 1, 0))
		s_ = (s_ - f * s_.dot(f)).normalized()               # carried along, so that it never twists over
		u_ = s_.cross(f).normalized()
		w = fat(i / m)
		row, dy = [], []
		for j in range(n):
			g_ = j * math.tau / n
			rib = 1.0 + 0.16 * math.cos(g_ * 3 + k0)
			row.append(q + (s_ * math.cos(g_) + u_ * math.sin(g_) * flat) * w * rib)
			dy.append(mix(a, b, 0.42 + 0.55 * math.cos(g_ * 3 + k0) + 0.45 * noise.noise(V(g_ * 1.3 + k0, i / m * 3.5, 0)) + 0.30 * i / m))
		rows.append(row)
		cs.append(dy)
	near = lambda c: min(line, key=lambda q: (q - c).length)
	skin.lay(p, "hair_skin", rows, cs, wrap=True, caps=True, out=lambda c: c - near(c))


def strip(p, place, rows, col, mat):
	"""paint in one piece on a surface: rows of flat points (x, y), each put where place(x, y) says. In one piece, because loose scraps are the first thing to go when a model is drawn simpler from far away"""
	mid = rows[len(rows) // 2]
	x, y = mid[len(mid) // 2]
	n = (V(place(x + 0.004, y)) - V(place(x - 0.004, y))).cross(V(place(x, y + 0.004)) - V(place(x, y - 0.004)))
	skin.lay(p, mat, [[V(place(x, y)) for x, y in row] for row in rows], crisp=lambda i, j: tuple(c * (0.95 + 0.08 * math.sin(j * 1.7 + i)) for c in col), out=lambda q: n)


def swirl(p, place, s, col, mat="cloth_skin", turn=1, fat=1.0):
	"""the wave of the islands, painted flat by place(x, y): a swell that rises, breaks and curls in on itself, with a thinner line under it. About 2 s wide"""
	def ribbon(line, wide):
		n = len(line) - 1
		L_, R_ = [], []
		for i, q in enumerate(line):
			a, b = line[max(0, i - 1)], line[min(n, i + 1)]
			d = (b[0] - a[0], b[1] - a[1])
			l = math.hypot(*d) or 1.0
			h = wide(i / n) * 0.5 * fat
			L_.append(((q[0] - d[1] / l * h) * s * turn, (q[1] + d[0] / l * h) * s))
			R_.append(((q[0] + d[1] / l * h) * s * turn, (q[1] - d[0] / l * h) * s))
		strip(p, place, [L_, [((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) for a, b in zip(L_, R_)], R_], col, mat)
	curl_ = [(0.34 + (0.46 - 0.043 * k) * math.cos(math.radians(150 - 34 * k)), 0.06 + (0.44 - 0.042 * k) * math.sin(math.radians(150 - 34 * k))) for k in range(10)]
	ribbon(curve([(-1.05, -0.46), (-0.72, -0.44), (-0.36, -0.22)] + curl_, 40), lambda t: 0.03 + 0.21 * math.sin(math.pi * min(1.0, 0.06 + t * 1.05)) ** 0.9)
	ribbon(curve([(-0.80, -0.70), (-0.40, -0.62), (0.05, -0.56), (0.50, -0.60), (0.95, -0.46)], 16), lambda t: 0.015 + 0.12 * math.sin(math.pi * t))


def strap(p, pts, out, w, th=0.012, col="leather", tint=None):
	"""a leather strap with a lighter stitched edge"""
	slab(p, col, pts, out, w, th, 0.0, tint)


def frame(p, c, n, up, w, h, r=0.008):
	"""a buckle: a brass frame lying on n, with its tongue"""
	c, n, up = V(c), V(n).normalized(), V(up)
	up = (up - n * up.dot(n)).normalized()
	s = up.cross(n).normalized()
	q = [c + s * x * w / 2 + up * z * h / 2 for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1), (1, -1))]
	tube(p, "brass", q, r, n=6)
	tube(p, "brass_old", [c - s * w * 0.42 + n * r * 0.4, c + s * w * 0.42 + n * r * 0.9], r * 0.62, n=5)


def hand(p, c, s, side, glove, flesh, curl_=0.55):
	"""a hand hanging down in a glove without fingers: palm, four fingers a little bent, a thumb in front"""
	c = V(c)
	palm = lambda q, n, t: glove if t < 0.86 else mix(glove, flesh, 0.5)
	sleeve(p, "face_skin", [c + V(0, 0, 0.050 * s), c + V(0, 0, 0.012 * s), c - V(0, 0, 0.030 * s), c - V(0, 0, 0.052 * s)], [(0.030 * s, 0.040 * s), (0.034 * s, 0.050 * s), (0.032 * s, 0.052 * s), (0.026 * s, 0.046 * s)], palm, 12, up=(0, -1, 0))
	for k in range(4):
		y = (-0.034 + k * 0.0225) * s
		L = (0.052, 0.060, 0.056, 0.044)[k] * s
		q = c + V(0, y, -0.040 * s)
		pts = [q, q + V(-side * L * 0.12, 0, -L * 0.42), q + V(-side * L * curl_ * 0.75, 0, -L * 0.78), q + V(-side * L * curl_ * 1.35, 0, -L * 0.92)]
		sleeve(p, "face_skin", pts, [0.0140 * s, 0.0132 * s, 0.0120 * s, 0.0075 * s], lambda q_, n, t: glove if t < 0.34 else flesh, 8, up=(0, 1, 0))
	q = c + V(-side * 0.014 * s, -0.044 * s, 0.006 * s)
	sleeve(p, "face_skin", [q, q + V(-side * 0.012 * s, -0.020 * s, -0.026 * s), q + V(-side * 0.020 * s, -0.018 * s, -0.056 * s)], [0.0175 * s, 0.0155 * s, 0.0085 * s], lambda q_, n, t: glove if t < 0.45 else flesh, 8, up=(0, 1, 0))


def eye(p, head, x, z, s, iris, lash, side, look=0.0, happy=0.0, lid=None):
	"""an eye laid on the face: the white, a brown disc with a paler rim of light under it, a pupil, two glints, the upper lashes in one stroke and a thin lower lid"""
	e = head.front(x, z)
	nn = (head.n(e - head.c) + V(0, -0.35, 0)).normalized()
	R_ = rot_to(nn)
	up = (V(0, 0, 1) - nn * nn.z).normalized()
	sd = up.cross(nn).normalized()                    # to the right of whoever looks at her
	on = lambda a, b, l: e + sd * a * s + up * b * s + nn * l * s
	sphere(p, "white", 1.0, on(0, 0, -0.16), scale=(0.98 * s, 1.02 * s, 0.34 * s), rot=R_, seg=20, rings=12, tint=0.96)
	dye(sphere(p, "fur_skin", 1.0, on(look, 0.02, 0.03), scale=(0.74 * s, 0.84 * s, 0.20 * s), rot=R_, seg=18, rings=10), iris)
	dye(sphere(p, "fur_skin", 1.0, on(look, -0.20, 0.075), scale=(0.50 * s, 0.46 * s, 0.17 * s), rot=R_, seg=14, rings=8), mix(iris, (0.85, 0.42, 0.12), 0.45))
	sphere(p, "eye_dark", 1.0, on(look, 0.06, 0.105), scale=(0.44 * s, 0.50 * s, 0.16 * s), rot=R_, seg=14, rings=8)
	sphere(p, "white", 1.0, on(look + 0.20, 0.30, 0.245), scale=(0.165 * s, 0.185 * s, 0.05 * s), rot=R_, seg=9, rings=6)
	sphere(p, "white", 1.0, on(look - 0.22, -0.26, 0.225), scale=(0.08 * s, 0.085 * s, 0.04 * s), rot=R_, seg=7, rings=5)
	if lid:                                               # a heavy lid instead of long lashes
		dye(sphere(p, "face_skin", 1.0, on(0, 0.74, -0.02), scale=(1.14 * s, 0.56 * s, 0.42 * s), rot=R_, seg=18, rings=10), lid)
		dye(sphere(p, "face_skin", 1.0, on(0, -0.95, -0.10), scale=(1.02 * s, 0.34 * s, 0.34 * s), rot=R_, seg=16, rings=8), lid)
		return
	arch = [on(math.cos(math.radians(a)) * 1.08, math.sin(math.radians(a)) * 1.06 + 0.03, 0.10 + 0.13 * math.sin(math.radians(a))) for a in (range(172, -4, -16) if side < 0 else range(8, 184, 16))]
	k = len(arch) - 1
	dye(tube(p, "hair_skin", arch, [s * (0.045 + 0.105 * math.sin(math.pi * min(1, 0.12 + i / k * 0.78)) ** 0.8) for i in range(k + 1)], n=6), lash)
	o = on(1.16 * (1 if side > 0 else -1), 0.10, 0.06)
	for b, L in ((0.34, 0.34), (0.05, 0.27)):
		dye(tube(p, "hair_skin", [o, o + sd * side * L * s * 0.9 + up * b * s], [s * 0.075, s * 0.012], n=5), lash)
	low = [on(math.cos(math.radians(a)) * 0.98, math.sin(math.radians(a)) * 1.02 + 0.10 * happy, 0.11) for a in range(205, 340, 15)]
	dye(tube(p, "hair_skin", low, [s * (0.012 + 0.026 * math.sin(math.pi * i / (len(low) - 1))) for i in range(len(low))], n=5), mix(lash, (0.55, 0.22, 0.13), 0.45))


def boot(p, x, s, sd, z0=0.0, col=(0.255, 0.150, 0.096), strapped=True):
	"""a laced ankle boot: round toe with a cap, a strap and buckle where strapped, a thick stitched sole"""
	hide, dark_, worn = col, tuple(c * 0.51 for c in col), skin.mix(col, (0.62, 0.46, 0.33), 0.45)
	n0 = len(P(p).chunks)
	def tan(q, n, t):
		c = mix(hide, dark_, 0.45 + 0.9 * fbm(q, 14.0))
		c = mix(c, worn, step(0.35, 1.0, n.z + 0.5 * noise.noise(q * 30)) * 0.55)
		return c
	foot = [(0.106, 0.006, 0.004, 0.040), (0.098, 0.060, 0.034, 0.042), (0.080, 0.084, 0.062, 0.062), (0.020, 0.088, 0.088, 0.086), (-0.050, 0.092, 0.080, 0.078), (-0.115, 0.100, 0.072, 0.070), (-0.165, 0.092, 0.062, 0.060), (-0.194, 0.070, 0.050, 0.050), (-0.211, 0.046, 0.034, 0.042), (-0.2185, 0.022, 0.017, 0.038), (-0.2200, 0.003, 0.002, 0.038)]
	grid, cols = [], []
	for y, w, h, z in foot:
		row, dy = [], []
		for m in range(18):
			a = m * math.tau / 18
			o = V(math.cos(a), 0, math.sin(a))
			row.append(V(x + o.x * w * s, y * s, (0.030 + z + o.z * h) * s))
			dy.append(tan(row[-1], o, 0))
		grid.append(row)
		cols.append(dy)
	skin.lay(p, "face_skin", grid, cols, wrap=True, caps=True, out=lambda q: q - V(x, max(-0.150, min(0.040, q.y / s)) * s, 0.085 * s))
	# the shaft, creased at the ankle
	rows, cs = [], []
	for z, r, y in ((0.085, 0.080, 0.028), (0.120, 0.084, 0.022), (0.150, 0.078, 0.026), (0.180, 0.084, 0.024), (0.210, 0.086, 0.024), (0.240, 0.094, 0.022), (0.262, 0.100, 0.022), (0.266, 0.094, 0.022), (0.250, 0.084, 0.022)):
		rows.append([V(x + math.cos(m * math.tau / 20) * r * s, y * s + math.sin(m * math.tau / 20) * r * 1.02 * s, z * s) for m in range(20)])
		cs.append([mix(tan(q, V(0, 0, 0.1), 0), dark_, 0.6 if z == 0.150 else (0.5 if z == 0.250 else 0.0)) for q in rows[-1]])
	skin.lay(p, "face_skin", rows, cs, wrap=True, out=lambda q: V(q.x - x, q.y - 0.024 * s, 0))
	pad = [(math.cos(a) * (0.102 if math.sin(a) > -0.2 else 0.107) * s, (-0.056 + math.sin(a) * 0.174) * s) for a in [i / 26 * math.tau for i in range(26)]]
	poly_prism(p, "lining", pad, 0.034 * s, (x, 0, 0), tint=0.50)
	poly_prism(p, "lining", [(a, b) for a, b in pad if b > 0.0 * s], 0.012 * s, (x, 0, 0.030 * s), tint=0.45)
	for i in range(26):                                        # the welt, stitch by stitch
		a, b = pad[i], pad[(i + 1) % 26]
		q0, q1 = V(x + a[0] * 0.985, a[1] * 0.985, 0.037 * s), V(x + b[0] * 0.985, b[1] * 0.985, 0.037 * s)
		dye(tube(p, "face_skin", [q0.lerp(q1, 0.14), q0.lerp(q1, 0.86)], 0.0062 * s, n=5), (0.560, 0.360, 0.170))
	cap = [V(x + math.cos(a) * 0.097 * s, -0.108 * s - 0.012 * s * math.sin(a), (0.100 + math.sin(a) * 0.071) * s) for a in [math.radians(d) for d in range(-14, 195, 16)]]
	dye(tube(p, "face_skin", cap, 0.0055 * s, n=5), dark_)
	# laces crossing over a tongue
	pts = [(-0.105, 0.150), (-0.075, 0.166), (-0.058, 0.186)]
	for k in range(2):
		for sx in (-1, 1):
			a, b = pts[k], pts[k + 1]
			dye(tube(p, "face_skin", [V(x - sx * 0.036 * s, a[0] * s, a[1] * s), V(x, (a[0] + b[0]) / 2 * s - 0.007 * s, (a[1] + b[1]) / 2 * s + 0.006 * s), V(x + sx * 0.036 * s, b[0] * s, b[1] * s)], 0.0056 * s, n=5), (0.640, 0.420, 0.150))
	for a, b in pts:
		for sx in (-1, 1):
			sphere(p, "brass", 0.0085 * s, (x + sx * 0.040 * s, a * s, b * s), seg=7, rings=5)
	if not strapped:
		return lift_all(p, n0, z0)
	ring = [V(x + math.cos(m * math.tau / 24) * 0.0925 * s, 0.024 * s + math.sin(m * math.tau / 24) * 0.0945 * s, (0.222 - 0.006 * math.sin(m * math.tau / 24)) * s) for m in range(25)]
	skin.lay(p, "face_skin", [[q + V(0, 0, 0.017 * s) for q in ring], [q + V((q.x - x) * 0.07, (q.y - 0.024 * s) * 0.07, 0) for q in ring], [q - V(0, 0, 0.017 * s) for q in ring]], [[dark_] * 25, [hide] * 25, [dark_] * 25], out=lambda q: V(q.x - x, q.y - 0.024 * s, 0))
	frame(p, (x + sd * 0.030 * s, -0.074 * s, 0.226 * s), (sd * 0.30, -1, 0), (0, 0, 1), 0.044 * s, 0.046 * s, 0.0068 * s)
	lift_all(p, n0, z0)


def lift_all(p, n0, z):
	"""raise what has been added to this part since it had n0 pieces"""
	if z:
		for bm, _, _ in P(p).chunks[n0:]:
			bmesh.ops.translate(bm, vec=(0, 0, z), verts=bm.verts)


def spyglass(p, a, b, s=1.0):
	"""three brass tubes one in another from the eye end a to the glass at b"""
	a, b = V(a), V(b)
	d = (b - a)
	L, d = d.length, d.normalized()
	R_ = rot_to(d)
	at = lambda t: a + d * L * t
	prof = [(0.0, 0.0), (0.030, 0.0), (0.034, 0.02), (0.034, 0.07), (0.026, 0.10), (0.024, 0.13), (0.024, 0.34), (0.031, 0.35), (0.031, 0.40), (0.029, 0.42), (0.029, 0.62), (0.037, 0.63), (0.037, 0.69), (0.034, 0.71), (0.034, 0.90), (0.043, 0.92), (0.045, 0.98), (0.041, 1.0), (0.036, 0.985)]
	lathe(p, "brass", [(r * s, z * L) for r, z in prof], a, n=18, rot=R_)
	sphere(p, "lens", 1.0, at(0.985), scale=(0.036 * s, 0.036 * s, 0.010 * s), rot=R_, seg=16, rings=6)
	dye(lathe(p, "face_skin", [(0.0345 * s, 0.735 * L), (0.0375 * s, 0.745 * L), (0.0375 * s, 0.87 * L), (0.0345 * s, 0.88 * L)], a, n=16, rot=R_), (0.150, 0.066, 0.034))


def satchel(p, c, n, w, h, d, col=(0.300, 0.150, 0.080)):
	"""a small leather bag against her side: a soft box, a flap with a worn edge, a strap and buckle"""
	c, n = V(c), V(n).normalized()
	up = (V(0, 0, 1) - n * n.z).normalized()
	s_ = up.cross(n).normalized()
	hide, dark_, worn = col, tuple(x * 0.49 for x in col), mix(col, (0.74, 0.48, 0.28), 0.50)
	def soft(k0, zz, ww, hh, dd, off, shade_):
		rows, cs = [], []
		for i in range(7):
			t = i / 6
			f = math.sin(math.pi * (0.10 + 0.80 * t)) ** 0.35
			row, dy = [], []
			for m in range(24):
				a = m * math.tau / 24
				ca, sa = math.cos(a), math.sin(a)
				u, v = math.copysign(abs(ca) ** 0.45, ca) * ww / 2 * f, math.copysign(abs(sa) ** 0.45, sa) * hh / 2 * f
				q = c + s_ * u + up * (zz + v) + n * (off + dd * (t - 0.5))
				row.append(q)
				edge = max(abs(u) / (ww / 2), abs(v) / (hh / 2))
				k = fbm(q, 16.0, k0)
				dy.append(mix(mix(hide, dark_, 0.45 + 0.8 * k + shade_), worn, step(0.86, 1.0, edge) * step(0.2, 0.8, t) * (0.45 + 0.6 * k)))
			rows.append(row)
			cs.append(dy)
		skin.lay(p, "face_skin", rows, cs, wrap=True, caps=True, out=lambda q: q - (c + up * zz + n * off))
	soft(1.0, 0.0, w, h, d, 0.0, 0.10)
	soft(2.0, h * 0.24, w * 1.07, h * 0.62, d * 0.60, d * 0.36, -0.12)
	st = [c + up * (h * 0.50) + n * (d * 0.62), c + up * (h * 0.10) + n * (d * 0.70), c - up * (h * 0.22) + n * (d * 0.56)]
	slab(p, "leather", st, n, w * 0.20, 0.010, 0, 0.62)
	frame(p, c - up * h * 0.05 + n * (d * 0.70), n, up, w * 0.30, h * 0.20, 0.0050)
	for sx in (-1, 1):
		sphere(p, "brass_old", 0.0065, c + s_ * sx * w * 0.40 + up * h * 0.02 + n * (d * 0.66), seg=7, rings=5)


def ribbed(p, c, ax, prof, n, deep, cols, sy=1.0, slump=0.004):
	"""a band of ribbed knitting round the axis ax through c: prof = [(how far along, radius)], n ribs"""
	c, ax = V(c), V(ax).normalized()
	s_ = ax.cross(V(0, 1, 0))
	s_ = s_.normalized() if s_.length > 1e-3 else V(1, 0, 0)
	u_ = s_.cross(ax).normalized()
	rows, cs = [], []
	for z, r in prof:
		row, dy = [], []
		for m in range(n * 2):
			a = m * math.tau / (n * 2)
			q = r + deep * (m % 2)
			row.append(c + ax * (z + slump * math.sin(a * 3)) + s_ * math.cos(a) * q + u_ * math.sin(a) * q * sy)
			dy.append(tuple(x * (1.0 + 0.30 * noise.noise(row[-1] * 17)) for x in cols[0 if m % 2 else 1]))
		rows.append(row)
		cs.append(dy)
	mid = sum(z for z, r in prof) / len(prof)
	low = min(r for z, r in prof)
	def out(q):
		q = V(q) - c - ax * mid
		f = q - ax * q.dot(ax)
		return f - f.normalized() * low * 0.92 + ax * q.dot(ax) * 0.5
	skin.lay(p, "cloth_skin", rows, cs, wrap=True, out=out)


def limb(p, pts, rr, paint, n=20, deep=0.0055, k0=0.0, mat="flesh_skin"):
	"""a sleeve full of small folds along pts, as wide as rr says. Gives back its middle line and its rings"""
	pts = [V(*q) for q in curve([tuple(q) for q in pts], 14)]
	rad = curve([(r,) for r in rr], 14)
	rows, cs = [], []
	for i, q in enumerate(pts):
		t = (pts[min(14, i + 1)] - pts[max(0, i - 1)]).normalized()
		s_ = t.cross(V(0, 1, 0)).normalized()
		u_ = s_.cross(t).normalized()
		row, dy = [], []
		for m in range(n):
			a = m * math.tau / n
			o = s_ * math.cos(a) + u_ * math.sin(a)
			w = math.sin(i / 14 * 17 + k0 + 2.2 * math.atan2(o.y, o.x) + 3 * noise.noise((q + o * 0.1) * 14))
			row.append(q + o * (rad[i][0] + deep * w * math.sin(math.pi * min(1, i / 14 * 1.1))))
			dy.append(paint(row[-1], o, i / 14))
		rows.append(row)
		cs.append(dy)
	skin.lay(p, mat, rows, cs, wrap=True, caps=True, out=lambda c: c - min(pts, key=lambda q: (q - c).length))
	return pts, rows


def creased(p, pts, rs, col, cuff=None, mat="cloth_skin", n=16):
	"""a sleeve or a trouser leg along pts, creased, darker in its folds, with the end of it in another colour where there is a cuff"""
	k0 = len(P(p).chunks) * 1.7 + pts[0][0] * 9
	low, high = tuple(x * 0.66 for x in col), tuple(min(1.0, x * 1.24 + 0.01) for x in col)
	def paint(q, nn, t):
		w = math.sin(t * 17 + k0 + 2.2 * math.atan2(nn.y, nn.x) + 3 * noise.noise(q * 14))
		c = mix(col, low, 0.55 * step(0.1, -1.0, w) + 0.30 * fbm(q, 9.0, k0))
		c = mix(c, high, 0.50 * step(0.1, 1.0, w) + 0.22 * nn.z)
		return mix(c, cuff, step(0.80, 0.84, t)) if cuff else c
	limb(p, pts, [rs[0] * 0.94] + list(rs[1:]), paint, n, 0.0045, k0, mat)


def hanging_end(p, pts, nrm, ws, th, col, mat="cloth_skin", folds=2.0, ribs=0, ragged=0.0):
	"""the loose end of a scarf or a sash along pts, facing nrm, ws wide: gathered in soft folds, or knitted in ribs"""
	m, n = 22, 26 if not ribs else ribs * 6 + 2
	line = [V(q) for q in curve([tuple(q) for q in pts], m)]
	wide = curve([(w,) for w in ws], m)
	low, high = tuple(x * 0.52 for x in col), tuple(min(1.0, x * 1.30 + 0.012) for x in col)
	torn = [ragged * noise.noise(V(j * 0.9, 3.1, ws[0] * 40)) for j in range(n + 1)]
	F, B, cs = [], [], []
	for i, q in enumerate(line):
		f = (line[min(m, i + 1)] - line[max(0, i - 1)]).normalized()
		o = (V(nrm) - f * V(nrm).dot(f)).normalized()
		s_ = f.cross(o).normalized()
		t = i / m
		fr, bk, dy = [], [], []
		for j in range(n + 1):
			u = j / n * 2 - 1
			w = math.sin((j / n) * ribs * math.tau) if ribs else math.sin(u * folds * math.pi + 1.1 + 0.8 * math.sin(t * 3.0)) * (0.45 + 0.75 * t)
			c = q + s_ * (u * wide[i][0] / 2) + f * (torn[j] * t ** 6) + o * (th * (0.10 if ribs else 0.75) * w - th * 0.9 * u * u)
			fr.append(c + o * th * 0.5)
			bk.append(c - o * th * 0.5)
			g = mix(col, low, max(0.0, -w) * 0.80 + 0.30 * fbm(c, 10.0, 2.0) + 0.5 * step(0.90, 1.0, abs(u)))
			dy.append(mix(g, high, max(0.0, w) * 0.45))
		F.append(fr)
		B.append(bk)
		cs.append(dy)
	d0, d1 = V(nrm), -V(nrm)
	skin.lay(p, mat, F, cs, out=lambda c: d0)
	skin.lay(p, mat, B, [[low] * (n + 1) for _ in B], out=lambda c: d1)
	mid = lambda c: c - min(line, key=lambda q: (q - c).length)
	skin.lay(p, mat, [[r[0] for r in F], [r[0] for r in B]], [[r[0] for r in cs]] * 2, out=mid)
	skin.lay(p, mat, [[r[-1] for r in F], [r[-1] for r in B]], [[r[-1] for r in cs]] * 2, out=mid)
	skin.lay(p, mat, [F[-1], B[-1]], [cs[-1], cs[-1]], out=lambda c, z=(line[-1] - line[-2]): z)


def upper_arm(p, col, sh, el, r, sd, mat="cloth_skin", n=18):
	"""a sleeve from inside the coat, over a round shoulder and down to the elbow. r = how wide at the shoulder, half way, at the elbow"""
	a, b, c = r
	sh, el = V(sh), V(el)
	creased(p, [sh + V(-sd * a * 0.62, 0, 0.010), sh + V(sd * a * 0.10, 0, -0.012), sh.lerp(el, 0.42) + V(sd * 0.014, 0, 0), sh.lerp(el, 0.75) + V(sd * 0.004, 0, 0), el], [a * 0.86, a, b, (b + c) / 2, c], col, None, mat, n)


def trunk(p, col, prof, sy, mat="cloth_skin", deep=0.007, nu=48, seam=True, sx=1.0):
	"""the body of a coat or a shirt, prof = [(radius, height)] from the hem up: drawn in by the belt and the arms into creases, with a seam down each side and down the back.
	col is a colour, or gives one for a point (a striped jersey)"""
	fine = curve(prof, (len(prof) - 1) * 5)
	z0, z1 = min(z for _, z in prof), max(z for _, z in prof)
	dyed = col if callable(col) else lambda q: col
	rows, cs = [], []
	for r, z in fine:
		h = (z - z0) / (z1 - z0)
		row, dy = [], []
		for i in range(nu):
			a = i * math.tau / nu
			ca, sa = math.cos(a), math.sin(a)
			q = V(ca * r * sx, sa * r * sy, z)
			side = abs(ca)
			w = math.sin(z * 58 - side * 7.0 * (1.2 - h) + 3.2 * noise.noise(q * 6.0) + 1.2 * math.copysign(1, ca))
			pull = min(1.0, 0.35 + 0.75 * side * step(0.35, 0.80, h) + 0.55 * step(0.45, 0.10, h)) * step(0.0, 0.06, r)
			cut = min(abs(a - math.pi * k) for k in (0.0, 0.5, 1.0, 2.0)) * r if seam else 1.0
			row.append(q + V(ca * sx, sa * sy, 0) * (deep * (w - 1.0) * 0.5 * pull - 0.004 * step(0.010, 0.0, cut)))
			own = dyed(q)
			low, high = tuple(x * 0.62 for x in own), tuple(min(1.0, x * 1.26 + 0.01) for x in own)
			c = mix(own, low, 0.55 * step(0.1, -1.0, w) * pull + 0.28 * fbm(q, 9.0, 3.0) + 0.55 * step(0.012, 0.002, cut))
			dy.append(mix(c, high, 0.42 * step(0.1, 1.0, w) * pull + 0.10 * h))
		rows.append(row)
		cs.append(dy)
	mid = lambda q: V(q.x, q.y, 0.0)
	skin.lay(p, mat, rows, cs, wrap=True, out=mid)


def rolled(p, col, rx, ry, z, r, mat="cloth_skin", folds=17, nu=72, nv=12):
	"""cloth rolled down round the waist: a thick ring of it, squeezed into folds that run round slantwise"""
	low, high = tuple(x * 0.55 for x in col), tuple(min(1.0, x * 1.26 + 0.01) for x in col)
	rows, cs = [], []
	for i in range(nu):
		a = i * math.tau / nu
		o = V(math.cos(a), math.sin(a) * ry / rx, 0)
		row, dy = [], []
		for j in range(nv):
			b = j * math.tau / nv
			w = math.sin(folds * a + 1.6 * math.sin(b + 0.5) + 2.4 * noise.noise(V(math.cos(a) * 2, math.sin(a) * 2, z)))
			q = r * (0.94 + 0.13 * w) * (1.0 + 0.16 * noise.noise(V(math.cos(a) * 3, math.sin(a) * 3, 7)))
			row.append(o * (rx + math.cos(b) * q) + V(0, 0, z + math.sin(b) * q * 1.05))
			dy.append(mix(mix(col, low, max(0.0, -w) * 0.75 + 0.25 * fbm(row[-1], 9.0, 5.0)), high, max(0.0, w) * 0.5))
		rows.append(row)
		cs.append(dy)
	ring = lambda q: V(q.x, q.y * rx / ry, 0).normalized()
	near = lambda q: V(ring(q).x * rx, ring(q).y * ry, z)
	skin.lay(p, mat, [r_ + [r_[0]] for r_ in rows + rows[:1]], [c_ + [c_[0]] for c_ in cs + cs[:1]], out=lambda q: q - near(q))


def curly(p, shades, a, d, L, r, hook=1.0, droop=0.5, seed=0.0, m=15, axis=None):
	"""a lock that sets off along d, sinks, and ends in a curl"""
	q, d = V(a), V(d).normalized()
	s_ = V(axis) if axis else d.cross(V(0, 0, 1))
	s_ = s_.normalized() if s_.length > 1e-3 else V(1, 0, 0)
	pts = [V(q)]
	st = L / m
	for i in range(m):
		t = i / m
		turn = (droop * 0.16 * math.sin(seed + t * 6) - 0.05 * droop) if t < 0.50 else -hook * (0.10 + 0.95 * (t - 0.50))
		d = (Matrix.Rotation(turn, 3, s_) @ d).normalized()
		d = (d + V(math.sin(seed * 3 + t * 7), math.cos(seed * 5 + t * 6), 0) * 0.17 - V(0, 0, 0.10 * droop * (1 - t))).normalized()
		q = q + d * st * (1.25 if t < 0.5 else 1.0 - 0.7 * (t - 0.5))
		pts.append(V(q))
	locks(p, pts, r, shades[int(abs(seed) * 7) % len(shades)], 9, m, 0.50)


def specs(p, gc, gy, gap, strap, s=1.0):
	"""brass goggles pushed up on a head, at gc and looking along gy. strap(sx) = where their strap goes on that side"""
	gy = V(gy).normalized()
	for sx in (-1, 1):
		ln = (gy + V(sx * 0.16, 0, 0)).normalized()
		q = gc + V(sx * gap, 0.008, -0.002)
		R_ = rot_to(ln)
		dye(lathe(p, "face_skin", [(0.052, -0.034), (0.072, -0.030), (0.074, -0.012), (0.060, -0.010)], q, n=22, rot=R_), (0.105, 0.048, 0.028))
		lathe(p, "brass", [(0.062, -0.014), (0.071, -0.010), (0.074, 0.000), (0.071, 0.010), (0.076, 0.014), (0.077, 0.024), (0.069, 0.030), (0.058, 0.028), (0.055, 0.018), (0.054, 0.010)], q, n=30, rot=R_)
		lu = (V(0, 0, 1) - ln * ln.z).normalized()
		ls = lu.cross(ln).normalized()
		sky = lambda x, z: mix((0.030, 0.085, 0.180), (0.350, 0.560, 0.700), step(-0.055, 0.055, z * 0.8 + x * 0.5 + 0.018 * noise.noise(V(x * 60, z * 60, sx))))
		rows = [[q + ln * (0.012 + 0.012 * (1 - (r / 0.056) ** 2)) + (ls * math.cos(a) + lu * math.sin(a)) * r for a in [m * math.tau / 24 for m in range(24)]] for r in (0.001, 0.018, 0.034, 0.047, 0.056)]
		skin.lay(p, "hair_skin", rows, [[sky(math.cos(m * math.tau / 24) * r, math.sin(m * math.tau / 24) * r) for m in range(24)] for r in (0.001, 0.018, 0.034, 0.047, 0.056)], wrap=True, out=lambda _q: ln)
		glint = [(0.010 + 0.034 * math.cos(math.radians(d_)), 0.034 * math.sin(math.radians(d_))) for d_ in range(100, 171, 14)]
		dye(tube(p, "white", [q + ln * 0.0215 + ls * (x - 0.010) + lu * z for x, z in glint], [0.0010, 0.0030, 0.0040, 0.0040, 0.0028, 0.0008], n=5), (0.95, 0.97, 1.0))
		for m in range(8):
			a = m * math.tau / 8 + 0.2
			sphere(p, "brass_old", 0.0050, q + ln * 0.027 + (ls * math.cos(a) + lu * math.sin(a)) * 0.0695, seg=7, rings=5)
		slab(p, "leather", [q + V(sx * 0.066, 0.020, -0.012)] + strap(sx), (sx * 0.8, 0.2, 0.55), 0.034, 0.010, 0, 0.62)
	box(p, "brass_old", (gap * 0.49, 0.020, 0.018), gc + gy * 0.010, (52, 0, 0), bevel=0.005)


def girl():
	"""after the drawing: a mustard coat too big for her with the islands' wave on it and a hem worn through to its teal lining, a cowl hood, a long sea-green scarf, a belt of useful things, and a great deal of hair"""
	reset(410)
	kit.R.seed(410)
	part("root")
	hip = 0.46
	SKIN, WARM, ROSE, DEEP = (0.920, 0.620, 0.440), (0.960, 0.700, 0.530), (0.850, 0.300, 0.200), (0.620, 0.290, 0.170)
	GOLD, OCHRE, SUN, WORN = (0.760, 0.460, 0.060), (0.500, 0.260, 0.028), (0.880, 0.610, 0.140), (0.860, 0.700, 0.400)
	TEAL, SEA, FOAM = (0.085, 0.250, 0.245), (0.190, 0.415, 0.400), (0.820, 0.720, 0.530)
	SHIRT, SHORT = (0.085, 0.105, 0.098), (0.125, 0.112, 0.094)
	GLOVE = (0.150, 0.090, 0.064)
	flesh = lambda q, n, t=0: mix(mix(SKIN, WARM, 0.5 + 0.5 * n.z), DEEP, 0.30 * max(0.0, fbm(q, 9.0)))
	for sd, nm in ((-1, "L"), (1, "R")):
		x = sd * 0.105
		part("leg_" + nm, "root", (x, 0, hip))
		pant = lambda q, n, t: mix(SHORT, tuple(c * 1.9 for c in SHORT), 0.5 + 0.9 * noise.noise(V(q.x * 22, q.y * 22, q.z * 8)))
		sleeve("leg_" + nm, "cloth_skin", [(x * 0.92, 0, hip + 0.050), (x, 0, hip), (x * 1.05, 0, hip - 0.060), (x * 1.08, -0.002, hip - 0.112)], [(0.090, 0.095), (0.100, 0.106), (0.104, 0.108), (0.104, 0.108)], pant, 16, up=(0, 1, 0))
		# the turn-up
		sleeve("leg_" + nm, "cloth_skin", [(x * 1.07, 0, hip - 0.086), (x * 1.08, -0.002, hip - 0.092), (x * 1.08, -0.002, hip - 0.122), (x * 1.08, -0.002, hip - 0.128)], [(0.105, 0.109), (0.112, 0.116), (0.112, 0.116), (0.100, 0.104)], lambda q, n, t: tuple(c * 1.5 for c in pant(q, n, t)), 18, up=(0, 1, 0))
		sleeve("leg_" + nm, "face_skin", [(x, 0, hip - 0.07), (x, -0.004, 0.335), (x, -0.010, 0.290), (x, -0.002, 0.255)], [0.064, 0.060, 0.060, 0.052], flesh, 14, up=(0, 1, 0))
		part("shin_" + nm, "leg_" + nm, (x, 0, 0.285))
		sleeve("shin_" + nm, "face_skin", [(x, 0, 0.306), (x, -0.004, 0.285), (x, 0.004, 0.255), (x, 0.008, 0.20)], [0.046, 0.057, 0.056, 0.058], flesh, 14, up=(0, 1, 0))
		# ribbed wool socks, a little fallen down
		ribbed("shin_" + nm, (x, 0.014, 0), (0, 0, 1), ((0.262, 0.064), (0.268, 0.074), (0.258, 0.080), (0.240, 0.079), (0.228, 0.075), (0.216, 0.080), (0.200, 0.078)), 20, 0.0030, ((0.740, 0.640, 0.500), (0.480, 0.390, 0.285)))
		boot("shin_" + nm, x, 0.88, sd)
	part("body", "root", (0, 0, hip))
	b = "body"
	# ---- what is under the coat
	wool = lambda q, n, t: mix(SHIRT, tuple(c * 1.8 for c in SHIRT), 0.4 + 0.9 * noise.noise(V(q.x * 26, q.y * 26, q.z * 9)))
	sleeve(b, "cloth_skin", [(0, 0, 0.430), (0, 0, 0.500), (0, 0, 0.600), (0, 0, 0.720), (0, 0, 0.840), (0, 0, 0.930), (0, 0, 0.985)], [(0.170, 0.140), (0.205, 0.172), (0.212, 0.178), (0.218, 0.180), (0.212, 0.172), (0.185, 0.150), (0.120, 0.105)], lambda q, n, t: pant(q, n, t) if q.z < 0.62 else wool(q, n, t), 28, up=(0, 1, 0))
	sleeve(b, "face_skin", [(0, -0.012, 0.95), (0, -0.018, 1.08)], [0.078, 0.074], flesh, 14, up=(0, 1, 0))
	tails = [V(0.0 + 0.012 * math.sin(k * 1.7), -0.186, 0.700 - 0.020 * k) for k in range(5)]
	for k, q in enumerate(tails[:3]):                        # the hem of a cream jersey over the belt
		dye(tube(b, "cloth_skin", [q + V(-0.060, 0.010, 0), q + V(0, -0.004, -0.004), q + V(0.060, 0.010, 0)], 0.0115, n=6), (0.600, 0.520, 0.400) if k % 2 else (0.700, 0.610, 0.470))
	# ---- the coat: one sheet from the neck to the hem, open in front
	PROF = curve([(0.985, 0.140), (0.950, 0.196), (0.905, 0.228), (0.840, 0.243), (0.770, 0.252), (0.700, 0.254), (0.660, 0.241), (0.640, 0.241), (0.600, 0.268), (0.540, 0.300), (0.470, 0.340), (0.410, 0.374), (0.365, 0.398)], 60)
	def girth(z):
		if z >= PROF[0][0]:
			return PROF[0][1]
		for (z0, r0), (z1, r1) in zip(PROF, PROF[1:]):
			if z1 <= z <= z0:
				return r0 + (r1 - r0) * (z0 - z) / max(1e-6, z0 - z1)
		return PROF[-1][1]
	GAP = [(0.985, 34), (0.86, 19), (0.76, 13), (0.65, 10), (0.55, 15), (0.45, 23), (0.365, 30)]
	def gap(z):
		for (z0, g0), (z1, g1) in zip(GAP, GAP[1:]):
			if z1 <= z <= z0:
				return g0 + (g1 - g0) * (z0 - z) / (z0 - z1)
		return GAP[0][1] if z > 0.9 else GAP[-1][1]
	def fold(a, z):
		"""how far it swings out in a fold there: long ones below the belt, small creases above"""
		t = max(0.0, (0.645 - z) / 0.28)
		low = (math.sin(a * 7 + 0.6) + 0.45 * math.sin(a * 11 + 2.0)) * 0.021 * t ** 1.1
		u = max(0.0, min(1.0, (0.86 - z) / 0.20)) if z > 0.66 else 0.0
		return low + 0.0085 * u * math.sin(a * 13 + 14 * z) + 0.005 * noise.noise(V(math.cos(a) * 4, math.sin(a) * 4, z * 16))
	def coat(deg, z, lift=0.0):
		a = math.radians(deg)
		r = girth(z) + fold(a, z) + lift
		sag = 0.012 * math.sin(a * 7 + 0.6) * max(0.0, (0.50 - z) / 0.135)
		return V(math.cos(a) * r, math.sin(a) * r * 0.88, z + sag)
	NU, NV = 76, 34
	ZS = [0.985 - (0.985 - 0.365) * (i / NV) ** 0.94 for i in range(NV + 1)]
	ANG = lambda z, u: -90 + gap(z) + (360 - 2 * gap(z)) * u
	def wax(deg, z):
		a = math.radians(deg)
		q = V(math.cos(a) * 0.3, math.sin(a) * 0.3, z)
		f = fold(a, z) / 0.024
		c = mix(GOLD, OCHRE, step(0.05, -0.95, f) * 0.80 + 0.30 * fbm(q, 9.0, 3.0) + 0.45 * step(0.075, 0.0, abs(z - 0.65)))
		c = mix(c, SUN, step(0.0, 1.0, f) * 0.65 + 0.40 * max(0.0, fbm(q, 6.0, 9.0)))
		c = mix(c, WORN, 0.45 * step(0.12, 0.40, fbm(V(q.x * 1.0, q.y, q.z * 0.45), 22.0, 5.0)) * step(0.62, 0.36, z))
		return c
	sheet_ = [[coat(ANG(z, j / NU), z) for j in range(NU + 1)] for z in ZS]
	paint = [[wax(ANG(z, j / NU), z) for j in range(NU + 1)] for z in ZS]
	mid = lambda q: V(q.x, q.y, 0.15)
	skin.lay(b, "flesh_skin", sheet_, paint, out=mid)
	n2 = 38
	skin.lay(b, "flesh_skin", [[coat(ANG(z, j / n2), z, -0.013) for j in range(n2 + 1)] for z in ZS[::2]], [[tuple(c * 0.62 for c in mix(GOLD, TEAL, 0.75 * step(0.52, 0.40, z) + 0.15))] * (n2 + 1) for z in ZS[::2]], out=lambda q: -mid(q))
	for u in (0, 1):
		dye(tube(b, "flesh_skin", [coat(ANG(z, u), z, -0.006) for z in ZS], 0.0095, n=6), mix(GOLD, SUN, 0.6))
	dye(tube(b, "flesh_skin", [coat(ANG(0.365, j / NU), 0.365, -0.006) for j in range(NU + 1)], 0.0085, n=6), mix(GOLD, OCHRE, 0.4))
	on_coat = lambda deg, z, lift=0.003: (lambda x, y: coat(deg + math.degrees(x / girth(z)), max(0.366, min(0.98, z + y)), lift))
	def blot(place, r, col, n=9):
		k0 = rnd(0, 9)
		skin.decal(b, [([(math.cos(t * math.tau / n) * r * (0.62 + 0.55 * abs(noise.noise(V(t * 1.3, k0, 0)))) * 1.35, math.sin(t * math.tau / n) * r * (0.62 + 0.55 * abs(noise.noise(V(t * 1.3, k0, 4))))) for t in range(n)], col)], place, mat="flesh_skin", cuts=0)
	for k in range(120):
		u, up_ = rnd(0.015, 0.985), abs(kit.R.gauss(0, 0.034))
		if noise.noise(V(u * 9, 3, 0)) < -0.12:
			continue
		z = 0.374 + up_
		blot(on_coat(ANG(z, u), z, 0.0026 + 0.0012 * (k % 3)), rnd(0.010, 0.024) * (1.0 - min(0.6, up_ * 5)), mix(TEAL, SEA, rnd(0, 0.9)))
	for k in range(26):
		u, z = rnd(0.03, 0.97), rnd(0.40, 0.60)
		blot(on_coat(ANG(z, u), z, 0.0024), rnd(0.004, 0.010), mix(WORN, SUN, rnd(0, 0.5)))
	swirl(b, on_coat(88, 0.754, 0.0035), 0.088, SEA, "flesh_skin", 1)
	# horn buttons down one edge, their holes down the other
	for z in (0.590, 0.505, 0.425):
		for sx, bt in ((1, True), (0, False)):
			ang = ANG(z, sx) + (-7.5 if sx else 7.5)
			q, o = coat(ang, z, 0.003), V(math.cos(math.radians(ang)), math.sin(math.radians(ang)), 0.18).normalized()
			if bt:
				dye(lathe(b, "face_skin", [(0, 0), (0.0165, 0), (0.0180, 0.004), (0.0165, 0.0085), (0.0120, 0.0075), (0.0, 0.006)], q, n=14, rot=rot_to(o)), (0.150, 0.070, 0.036))
			else:
				dye(sphere(b, "face_skin", 1.0, q, scale=(0.0045, 0.014, 0.003), rot=rot_to(o), seg=8, rings=5), OCHRE)
	seam = [coat(ANG(z, 1) - 15, z, 0.0015) for z in ZS[14:]]
	dye(tube(b, "flesh_skin", seam, 0.0022, n=4), OCHRE)
	# ---- the hood lying round her shoulders
	def hood(deg, t, lift=0.0):
		a = math.radians(deg)
		bk = max(0.0, math.sin(a)) ** 1.5
		sd_ = abs(math.cos(a))
		r, z = curve([(0.128, 0.965), (0.170, 1.020), (0.228, 1.066), (0.268, 1.066), (0.292, 1.030), (0.300, 0.975), (0.282, 0.925), (0.236, 0.900)], 24)[t]
		z = z - 0.030 * (1 - sd_) * (1 if math.sin(a) < 0 else 0.3) - bk * 0.066 * step(4, 20, t) + 0.010 * math.sin(a * 5 + t * 0.3)
		r = r * (1.0 + 0.10 * bk * step(3, 14, t)) + 0.007 * math.sin(a * 9 + t * 0.45) * step(4, 12, t) + lift
		e = step(0, 46, min(deg + 52, 232 - deg))
		r, z = 0.176 + (r - 0.176) * (0.55 + 0.45 * e), 0.945 + (z - 0.945) * (0.35 + 0.65 * e)
		return V(math.cos(a) * r, math.sin(a) * r * 0.90 + 0.010, z)
	HA = [-52 + 284 * j / 56 for j in range(57)]
	def felt(deg, t):
		q = hood(deg, t)
		c = mix(GOLD, OCHRE, 0.25 + 0.8 * fbm(q, 9.0, 7.0) + 0.35 * step(16, 24, t))
		c = mix(c, SUN, 0.75 * math.exp(-((t - 9) / 4.0) ** 2))
		return mix(c, mix(SUN, WORN, 0.55), 0.8) if t < 6 else c
	skin.lay(b, "flesh_skin", [[hood(d, t) for d in HA] for t in range(25)], [[felt(d, t) for d in HA] for t in range(25)], out=lambda q: V(q.x, q.y, 0) * (1 if V(q.x, q.y, 0).length > 0.20 else -0.4) + V(0, 0, 0.30))
	for e_ in (HA[0], HA[-1]):
		dye(tube(b, "flesh_skin", [hood(e_, t) for t in range(25)], 0.0100, n=6), mix(GOLD, SUN, 0.5))
	for t, col in ((8, OCHRE), (11, OCHRE)):
		dye(tube(b, "flesh_skin", [hood(d, t, 0.0010) for d in HA], 0.0022, n=4), col)
	# ---- the scarf: twice round in soft folds, one long end down her front
	def knit(q, n, t):
		k = 0.5 + 0.5 * math.sin(q.z * 210 + math.atan2(q.y, q.x) * 3 + 5 * noise.noise(q * 9))
		return mix(TEAL, SEA, 0.10 + 0.72 * k + 0.45 * n.z)
	for k, (r_, z, th, ph) in enumerate(((0.168, 1.000, 0.047, 0.4), (0.150, 1.046, 0.044, 2.2), (0.134, 1.082, 0.034, 4.0))):
		pts = [V(math.cos(a) * (r_ + 0.008 * math.sin(a * 3 + ph)), math.sin(a) * r_ * 0.93 - 0.014, z + 0.020 * math.sin(a + ph) - 0.022 * max(0, -math.sin(a)) ** 2 * (k == 0)) for a in [i / 40 * math.tau for i in range(41)]]
		rows, cs = [], []
		for i, q in enumerate(pts):
			o = V(q.x, q.y + 0.014, 0).normalized()
			row, dy = [], []
			for m in range(16):
				a = m * math.tau / 16
				f = 1.0 + 0.13 * math.sin(a * 5 + i * 0.35 + ph)
				w = o * math.cos(a) * th * 0.92 * f + V(0, 0, 1) * math.sin(a) * th * 1.06 * f
				row.append(q + w)
				dy.append(mix(TEAL, SEA, 0.35 + 0.75 * math.sin(a * 5 + i * 0.35 + ph) + 0.30 * math.sin(a) + 0.4 * fbm(q + w, 14.0)))
			rows.append(row)
			cs.append(dy)
		skin.lay(b, "cloth_skin", rows, cs, wrap=True, out=lambda q, r_=r_: V(q.x, q.y + 0.014, 0) - V(q.x, q.y + 0.014, 0).normalized() * r_ + V(0, 0, q.z - z))
	def end_at(u, v, lift=0.0):
		"""the hanging end: u across it, v down it"""
		w = 0.058 + 0.040 * step(0.0, 0.7, v)
		x = -0.066 - 0.020 * v + (u - 0.5) * 2 * w
		z = 0.985 - 0.255 * v - 0.008 * math.sin(u * 5)
		r = girth(min(0.98, max(z, 0.70))) + 0.014
		y = -math.sqrt(max(0.004, 1 - (x / r) ** 2)) * r * 0.88
		y = min(y, -0.175) if v < 0.25 else y
		return V(x, y - 0.012 - 0.010 * math.sin(math.pi * v) - 0.006 * math.sin(u * 8.5 + 0.8) - lift, z)
	rows = [[end_at(j / 14, i / 18) for j in range(15)] for i in range(19)]
	cs = [[mix(TEAL, SEA, 0.55 - 0.65 * math.sin(j / 14 * 8.5 + 0.8 + math.pi) + 0.5 * fbm(q, 14.0)) for j, q in enumerate(row)] for row in rows]
	skin.lay(b, "cloth_skin", rows, cs, out=lambda q: V(0, -1, 0))
	skin.lay(b, "cloth_skin", [[q + V(0, 0.012, 0) for q in row] for row in rows], [[TEAL] * 15 for _ in rows], out=lambda q: V(0, 1, 0))
	for u in (0, 1):
		dye(tube(b, "cloth_skin", [end_at(u, i / 18, -0.005) for i in range(19)], 0.0075, n=5), TEAL)
	for sx in (-1, 1):
		swirl(b, lambda x, y, sx=sx: end_at(0.5 + sx * 0.235 + x / 0.19, 0.80 - y / 0.255, 0.0040), 0.046, FOAM, "cloth_skin", -sx, 0.95)
	dye(tube(b, "cloth_skin", [end_at(j / 12, 0.985, 0.002) for j in range(13)], 0.0085, n=6), FOAM)
	for k in range(9):
		q = end_at((k + 0.5) / 9, 1.0, 0.001)
		dye(tube(b, "cloth_skin", [q, q + V(rnd(-0.003, 0.003), -0.004, -0.020), q + V(rnd(-0.006, 0.006), -0.002, -0.040)], [0.0085, 0.0088, 0.0040], n=6), FOAM if k % 2 else tuple(c * 0.84 for c in FOAM))
	# ---- the belt, the strap across her, and what hangs from them
	hide = (0.260, 0.128, 0.068)
	belt = [[V(math.cos(a) * (0.250 + d + 0.004 * math.sin(a * 4)), math.sin(a) * (0.250 + d) * 0.90 - 0.002, 0.650 + z) for a in [math.radians(-90 + 360 * j / 48) for j in range(48)]] for z, d in ((0.034, -0.004), (0.028, 0.009), (0.0, 0.012), (-0.028, 0.009), (-0.034, -0.004))]
	skin.lay(b, "face_skin", belt, [[mix(hide, (0.36, 0.19, 0.10), (0.75 if i in (1, 3) else 0.10) + 0.5 * fbm(q, 18.0)) for q in row] for i, row in enumerate(belt)], wrap=True, out=lambda q: V(q.x, q.y, 0))
	frame(b, (0.018, -0.243, 0.650), (0.05, -1, 0), (0, 0, 1), 0.082, 0.078, 0.0100)
	across = [(math.degrees(math.atan2(y, x)), z) for x, y, z in ((0.14, -0.16, 0.96), (0.115, -0.20, 0.89), (0.050, -0.22, 0.80), (-0.045, -0.22, 0.715), (-0.10, -0.21, 0.665))]
	pts = [coat(d, z, 0.016) for d, z in curve(across, 9)]
	slab(b, "leather", pts, (0.10, -1, 0.10), 0.046, 0.012, 0, 0.72)
	q = pts[3]
	dq = (pts[4] - pts[2]).normalized()
	frame(b, q + V(0, -0.011, 0), (0.12, -1, 0.05), dq, 0.060, 0.050, 0.0068)
	satchel(b, (-0.226, -0.196, 0.545), (-0.62, -0.78, 0.05), 0.128, 0.150, 0.070)
	satchel(b, (-0.150, -0.236, 0.618), (-0.42, -0.90, 0.10), 0.085, 0.100, 0.046)
	satchel(b, (0.262, 0.030, 0.600), (1.0, 0.05, 0.05), 0.090, 0.105, 0.050)
	cq = coat(-112, 0.505, 0.030)
	for k in range(3):
		torus(b, "brass", 0.0125, 0.0036, cq + V(0, -0.002, 0.108 - 0.020 * k), rot=(90, 0, 90 * (k % 2)), seg=12, segr=5)
	cn = V(-0.30, -0.93, 0.16).normalized()
	cu = (V(0, 0, 1) - cn * cn.z).normalized()
	cs_ = cu.cross(cn).normalized()
	lathe(b, "brass", [(0.0, -0.011), (0.036, -0.011), (0.046, -0.005), (0.047, 0.005), (0.042, 0.011), (0.036, 0.008), (0.0, 0.004)], cq, n=26, rot=rot_to(cn))
	lathe(b, "cream", [(0.0, 0.0052), (0.0355, 0.0052), (0.0360, 0.0030)], cq, n=22, rot=rot_to(cn))
	for k in range(8):
		a = k * math.tau / 8
		L, w = (0.030, 0.0068) if k % 2 == 0 else (0.018, 0.0050)
		o, s_ = cu * math.cos(a) + cs_ * math.sin(a), cs_ * math.cos(a) - cu * math.sin(a)
		f0 = cq + cn * 0.0066
		skin.decal(b, [([(0, -w), (L, 0), (0, w)], (0.42, 0.20, 0.05) if k else (0.45, 0.06, 0.03))], lambda x, y, o=o, s_=s_: f0 + o * x + s_ * -y, mat="face_skin", cuts=0)
	sphere(b, "brass", 0.0050, cq + cn * 0.008, seg=8, rings=5)
	# the spyglass, in two loops at her other side
	g0, g1 = V(0.190, -0.215, 0.725), V(0.268, -0.268, 0.490)
	spyglass(b, g0, g1, 1.0)
	gd = (g1 - g0).normalized()
	for t in (0.30, 0.56):
		dye(torus(b, "face_skin", 0.036, 0.0088, g0.lerp(g1, t), rot=rot_to(gd), seg=16, segr=6), hide)
	# ---- the head
	part("head", "body", (0, 0, 1.05))
	h = "head"
	hc = V(0, -0.025, 1.275)
	head = Blob((0, -0.045, 1.245), [((0, -0.005, 1.292), (0.206, 0.212, 0.202)), ((0, -0.078, 1.212), (0.158, 0.146, 0.116)), ((0, -0.112, 1.152), (0.084, 0.098, 0.082))], 8.0)
	at_ = lambda x, z: (head.front(x, z) - head.c).normalized()
	head.bumps = [(at_(0, 1.236), 0.026, 0.115), (at_(0, 1.262), 0.011, 0.150), (at_(-0.098, 1.215), 0.012, 0.32), (at_(0.098, 1.215), 0.012, 0.32), (at_(-0.082, 1.300), -0.010, 0.30), (at_(0.082, 1.300), -0.010, 0.30), (at_(0, 1.122), 0.006, 0.22)]
	def near(d, x, z, w):
		return math.exp(-((d - at_(x, z)).length / w) ** 2)
	cheeks, tip = [at_(sx * 0.112, 1.212) for sx in (-1, 1)], at_(0, 1.236)
	def face(q, n, d):
		c = mix(SKIN, WARM, 0.55 + 0.6 * n.z)
		c = mix(c, DEEP, 0.16 * step(0.0, -0.9, n.z) + 0.10 * max(0, fbm(q, 9.0)))
		for t in cheeks:
			c = mix(c, ROSE, 0.42 * math.exp(-((d - t).length / 0.34) ** 2))
		return mix(c, ROSE, 0.30 * math.exp(-((d - tip).length / 0.12) ** 2))
	head.lay(h, "face_skin", face, 72, 52)
	LASH = (0.040, 0.016, 0.010)
	for sx in (-1, 1):
		eye(h, head, sx * 0.078, 1.284, 0.046, (0.170, 0.062, 0.022), LASH, sx, 0.0, 0.5)
		brow = [head.at(at_(sx * x, z), 0.004) for x, z in curve([(0.040, 1.358), (0.074, 1.373), (0.108, 1.368), (0.136, 1.346)], 9)]
		dye(tube(h, "hair_skin", brow, [0.0042, 0.0075, 0.0086, 0.0086, 0.0080, 0.0070, 0.0058, 0.0044, 0.0030, 0.0012], n=6), (0.085, 0.032, 0.016))
		for k in range(9):
			x, z = 0.050 + 0.0165 * (k % 5) + rnd(-0.003, 0.003), 1.232 - 0.013 * (k // 5) + rnd(-0.004, 0.006)
			head.spot(h, "face_skin", at_(sx * x, z), 0.0030, 0.0030, 0, mix(DEEP, SKIN, 0.30), 0.0012, 7)
		# an ear
		e = V(sx * 0.206, 0.000, 1.248)
		o = V(sx * 0.80, -0.60, 0.06).normalized()
		dye(sphere(h, "face_skin", 1.0, e, scale=(0.026, 0.040, 0.050), rot=(0, 0, -sx * 24), seg=16, rings=11), mix(SKIN, ROSE, 0.22))
		dye(sphere(h, "face_skin", 1.0, e + o * 0.0165 + V(0, 0, 0.002), scale=(0.013, 0.024, 0.032), rot=(0, 0, -sx * 24), seg=12, rings=8), mix(DEEP, ROSE, 0.35))
	for sx in (-1, 1):
		head.spot(h, "face_skin", at_(sx * 0.0115, 1.2235), 0.0042, 0.0030, 0, mix(DEEP, LASH, 0.35), 0.0012, 8)
	on = lambda lift: (lambda x, z: head.at(at_(x, z), lift))
	top = curve([(-0.047, 1.199), (-0.028, 1.189), (0.0, 1.186), (0.028, 1.189), (0.047, 1.199)], 12)
	low = curve([(0.047, 1.199), (0.038, 1.171), (0.019, 1.155), (0.0, 1.152), (-0.019, 1.155), (-0.038, 1.171), (-0.047, 1.199)], 16)
	grow = lambda pts, k: [(x * k, 1.176 + (z - 1.176) * k) for x, z in pts]
	skin.decal(h, [(grow(top + low[1:-1], 1.0)[::-1], (0.120, 0.018, 0.014))], on(0.0016), mat="face_skin", cuts=1)
	skin.decal(h, [([(x, z) for x, z in curve([(-0.025, 1.1615), (-0.013, 1.1690), (0.0, 1.1670), (0.013, 1.1690), (0.025, 1.1615), (0.013, 1.1568), (0.0, 1.1550), (-0.013, 1.1568), (-0.025, 1.1615)], 18)[:-1]][::-1], (0.620, 0.160, 0.120))], on(0.0026), mat="face_skin", cuts=0)
	teeth = [(x * 0.90, z - 0.0022) for x, z in top] + [(x * 0.84, z - 0.0105 * (1 - (x / 0.052) ** 4)) for x, z in top[::-1]]
	skin.decal(h, [(teeth[::-1], (0.900, 0.840, 0.740))], on(0.0046), mat="face_skin", cuts=0)
	dye(tube(h, "face_skin", [on(0.0016)(x, z) for x, z in top], [0.0012, 0.0024, 0.0032, 0.0036, 0.0038, 0.0038, 0.0038, 0.0038, 0.0038, 0.0036, 0.0032, 0.0024, 0.0012], n=6), (0.420, 0.110, 0.070))
	dye(tube(h, "face_skin", [on(0.0016)(x, z) for x, z in low], [0.0010 + 0.0026 * math.sin(math.pi * i / 16) for i in range(17)], n=6), (0.740, 0.330, 0.235))
	for sx in (-1, 1):                                       # a dimple at each corner
		dye(tube(h, "face_skin", [on(0.0008)(sx * x, z) for x, z in ((0.050, 1.208), (0.055, 1.199), (0.053, 1.190))], [0.0008, 0.0024, 0.0008], n=5), mix(DEEP, ROSE, 0.3))
	# ---- the hair: combed back off her face into a band, and then left to do as it likes
	DARK, BROWN, RED = (0.072, 0.030, 0.015), (0.172, 0.076, 0.035), (0.390, 0.195, 0.082)
	line = lambda d: 0.57 if d.y < -0.72 else (0.57 - 1.00 * step(-0.72, 0.10, d.y) - 0.30 * step(0.10, 0.9, d.y))
	cap = Blob(head.c, [((0, 0.006, 1.300), (0.226, 0.226, 0.212)), ((0, 0.030, 1.230), (0.200, 0.190, 0.150))], 9.0)
	def edge(d):
		k = step(line(d) - 0.07, line(d) + 0.05, d.z)
		return cap.far(d) * k + (head.far(d) - 0.030) * (1 - k)
	mop = Blob(cap.c, [])
	mop.far = edge
	mop.lay(h, "hair_skin", lambda q, n, d: mix(DARK, BROWN, 0.5 + 0.9 * noise.noise(V(math.atan2(d.y, d.x) * 9, d.z * 2, 0))), 64, 40)
	tie = hc + V(-0.020, 0.150, 0.228)
	td = (tie - cap.c).normalized()
	def comb(d0, lift, r, m=9, wob=0.0):
		"""a lock from the edge of the hair over her head to the band"""
		out = []
		for i in range(m + 1):
			t = i / m
			d = (d0 * (1 - t) + td * t + V(0, 0, 1) * 0.55 * math.sin(math.pi * t) * (0.35 + 0.4 * max(0, -d0.y)))
			q = cap.at(d, lift + 0.012 * math.sin(math.pi * t) + wob * math.sin(t * 9))
			out.append(q if i < m else tie - td * 0.02)
		return out
	shades = [(DARK, BROWN), (BROWN, RED), (DARK, RED), (BROWN, tuple(c * 1.25 for c in RED))]
	n = 38
	for k in range(n):
		a = math.radians(-90 + 360 * (k + 0.5) / n)
		d = V(math.cos(a), math.sin(a), 0)
		z = line(d) + (0.02 if k % 2 else 0.09)
		d0 = (d * math.sqrt(max(0.05, 1 - min(0.95, z * z))) + V(0, 0, z)).normalized()
		pts = comb(d0, 0.004 + 0.005 * (k % 3), 0.03)
		# the root is wide where it leaves the brow and narrows into the band
		m = 16
		line_ = [V(q) for q in curve([tuple(q) for q in pts], m)]
		a_, b_ = shades[k % 4]
		k0 = rnd(0, 9)
		w = lambda t: 0.043 * (0.40 + 0.60 * math.sin(math.pi * min(1, 0.22 + t * 0.62))) * (1 - 0.45 * t)
		rows, cs = [], []
		for i, q in enumerate(line_):
			t = i / m
			f = (line_[min(m, i + 1)] - line_[max(0, i - 1)]).normalized()
			o = (q - cap.c).normalized()
			s_ = f.cross(o).normalized()
			o = s_.cross(f).normalized()
			row, dy = [], []
			for j in range(13):
				u = j / 12 * 2 - 1
				# a flat lock of many hairs: ridged across, thin at its sides
				rib = 0.0024 * math.sin(j * 2.6 + k0) + 0.0016 * math.sin(j * 4.1 + t * 5)
				row.append(q + s_ * u * w(t) + o * (w(t) * 0.40 * (1 - abs(u) ** 2.4) + rib * (1 - abs(u)) - 0.010 * abs(u) ** 3 - (0.012 if i == 0 else 0)))
				dy.append(mix(a_, b_, 0.42 + 0.62 * math.sin(j * 2.6 + k0) + 0.30 * noise.noise(V(j * 1.7 + k0, 5 * t, 0)) + 0.35 * math.sin(math.pi * t) - 0.5 * abs(u) ** 3))
			rows.append(row)
			cs.append(dy)
		skin.lay(h, "hair_skin", rows, cs, out=lambda c: c - cap.c)
	# wisps over the brow, at the temples and in front of her ears
	for x, z, dx, L, r, hk in ((-0.040, 1.440, -1.6, 0.140, 0.0135, -1.0), (0.036, 1.446, 1.5, 0.155, 0.0145, -1.0), (0.090, 1.430, 1.7, 0.165, 0.0160, -1.1), (-0.098, 1.425, -1.7, 0.160, 0.0160, -1.1), (0.006, 1.452, 0.7, 0.085, 0.0100, 1.0), (-0.066, 1.445, -1.3, 0.120, 0.0110, 1.1), (0.062, 1.440, 1.3, 0.115, 0.0105, 1.1)):
		q = cap.at(V(x * 4.5, -0.72, (z - 1.245) * 3.6), 0.010)
		curly(h, shades, q, V(dx * 0.75, -0.42, -0.42), L, r, hk, 0.6, x * 40 + 2, axis=(0, 1, 0) if dx > 0 else (0, -1, 0))
	for sx in (-1, 1):
		for k, (y, z, L, r) in enumerate(((-0.095, 1.385, 0.215, 0.0175), (-0.062, 1.360, 0.215, 0.0185), (-0.015, 1.345, 0.170, 0.0165), (-0.115, 1.375, 0.150, 0.0115), (-0.080, 1.350, 0.130, 0.0105))):
			d = V(sx * 0.85, y * 4.2, (z - 1.245) * 3.4).normalized()
			curly(h, shades, cap.at(d, 0.006), V(sx * 0.35, -0.12 - 0.1 * (k % 2), -1.0), L, r, (1.0 if k % 2 else -0.9), 0.35, k * 1.9 + sx, axis=(0, sx, 0))
	for k in range(7):                                       # and at the nape
		a = math.radians(35 + 110 * k / 6)
		curly(h, shades, cap.at(V(math.cos(a), math.sin(a), -0.50), 0.0), V(math.cos(a) * 0.35, math.sin(a) * 0.45, -1), 0.120 + 0.02 * (k % 3), 0.0165, 1.0 if k % 2 else -1.0, 0.3, k * 1.3)
	bn = (td + V(0, 0.15, 0.25)).normalized()
	for k in range(3):
		torus(h, "brass", 0.046 - 0.002 * abs(k - 1), 0.0115, tie + bn * (0.004 + 0.015 * k), rot=rot_to(bn), seg=20, segr=7)
	g = math.pi * (3 - math.sqrt(5))
	root = tie + bn * 0.040
	bs, bu = bn.cross(V(1, 0, 0)).normalized(), V(1, 0, 0)
	for k in range(62):
		t = (k + 0.5) / 62
		wide_ = math.radians(6 + 104 * math.sqrt(t))
		o = bu * math.cos(g * k) + bs * math.sin(g * k)
		d = (bn * math.cos(wide_) + o * math.sin(wide_) + V(-0.10, 0.24, 0.0)).normalized()
		curly(h, shades, root + o * 0.024 * math.sqrt(t), d, rnd(0.26, 0.41) * (1.0 - 0.12 * t), rnd(0.020, 0.031), rnd(1.1, 1.75) * (1 if k % 5 else -1), 0.85, k * 1.7)
	# ---- goggles pushed up over it
	specs(h, cap.at((0, -0.62, 0.80), 0.026), (0, -0.56, 0.83), 0.082, lambda sx: [cap.at((sx * 0.88, -0.42, 0.50), 0.020), cap.at((sx * 1.0, 0.02, 0.36), 0.019), cap.at((sx * 0.80, 0.55, 0.22), 0.020), cap.at((sx * 0.35, 0.92, 0.12), 0.021), cap.at((0, 1, 0.09), 0.021)])
	frame(h, cap.at((-0.96, -0.20, 0.44), 0.029), (-0.92, -0.16, 0.35), (0.1, 1, 0.2), 0.044, 0.046, 0.0062)
	# ---- the arms
	for sd, nm in ((-1, "L"), (1, "R")):
		sh = V(sd * 0.232, 0.0, 0.905)
		part("arm_" + nm, "body", sh)
		el = sh + V(sd * 0.082, 0.008, -0.170)
		hd = el + V(sd * 0.030, -0.030, -0.190)
		def crease(k0):
			def f(q, n, t):
				w = math.sin(t * 17 + k0 + 2.2 * math.atan2(n.y, n.x) + 3 * noise.noise(q * 14))
				c = mix(GOLD, OCHRE, 0.12 + 0.42 * step(0.1, -1.0, w) + 0.35 * fbm(q, 10.0, k0))
				return mix(c, SUN, 0.55 * step(0.1, 1.0, w) + 0.25 * n.z)
			return f
		line_, rows = limb("arm_" + nm, [sh + V(-sd * 0.060, 0, 0.052), sh + V(-sd * 0.010, 0, 0.034), sh.lerp(el, 0.45) + V(sd * 0.016, 0, 0), el, el + V(sd * 0.012, -0.002, -0.050)], [0.040, 0.086, 0.098, 0.096, 0.050], crease(1.0 + sd), k0=sd)
		mid_ = sh.lerp(el, 0.50) + V(sd * 0.016, 0, 0)
		def on_arm(x, y):
			t = max(0.0, min(0.999, 0.50 - y / 0.330)) * 14
			i, k = int(t), t - int(t)
			a = ((0 if sd > 0 else math.pi) - sd * math.radians(30) + x / 0.095) / math.tau * 20
			m, f = math.floor(a), a - math.floor(a)
			on_ = lambda row: row[m % 20].lerp(row[(m + 1) % 20], f)
			q = on_(rows[i]).lerp(on_(rows[i + 1]), k)
			return q + (q - line_[i].lerp(line_[i + 1], k)).normalized() * 0.0035
		swirl("arm_" + nm, on_arm, 0.070, SEA, "flesh_skin", sd)
		part("fore_" + nm, "arm_" + nm, el)
		dn = (hd - el).normalized()
		limb("fore_" + nm, [el + V(-sd * 0.006, 0.002, 0.056), el + V(0, 0, 0.010), el.lerp(hd, 0.20), el.lerp(hd, 0.40)], [0.044, 0.088, 0.093, 0.092], crease(3.0 + sd), k0=sd)
		# the cuff, turned back to its paler side
		cq0 = el.lerp(hd, 0.42)
		cuff = [(-0.040, 0.092), (-0.040, 0.108), (-0.030, 0.113), (0.012, 0.114), (0.028, 0.111), (0.031, 0.104), (0.026, 0.088), (0.000, 0.070)]
		s_ = dn.cross(V(0, 1, 0)).normalized()
		u_ = s_.cross(dn).normalized()
		rows = [[cq0 + dn * z + (s_ * math.cos(m * math.tau / 26) + u_ * math.sin(m * math.tau / 26)) * (r + 0.0025 * math.sin(m * 1.9)) for m in range(26)] for z, r in cuff]
		skin.lay("fore_" + nm, "flesh_skin", rows, [[mix(mix(SUN, WORN, 0.55), GOLD, 0.35 + 0.9 * fbm(q, 18.0) + (0.5 if i in (0, 4) else 0) + (0.8 if i > 5 else 0)) for q in row] for i, row in enumerate(rows)], wrap=True, out=lambda q: (q - cq0) - dn * (q - cq0).dot(dn) + dn * (0.8 * (q - cq0).dot(dn)))
		bo = V(sd * 0.72, -0.70, 0).normalized()
		dye(lathe("fore_" + nm, "face_skin", [(0, 0), (0.0150, 0), (0.0165, 0.004), (0.0150, 0.008), (0.0105, 0.007), (0.0, 0.0055)], cq0 + bo * 0.1135 - dn * 0.004, n=14, rot=rot_to(bo)), (0.150, 0.070, 0.036))
		hide_ = lambda q, n, t: mix(GLOVE, tuple(c * 2.0 for c in GLOVE), 0.35 + 0.9 * fbm(q, 20.0))
		wr = hd + V(0, -0.004, 0.030)
		sleeve("fore_" + nm, "face_skin", [el.lerp(hd, 0.40), el.lerp(hd, 0.60), el.lerp(hd, 0.80), wr], [0.050, 0.049, 0.043, 0.038], hide_, 14, up=(0, -1, 0))
		for t in (0.66, 0.80):
			q = el.lerp(hd, t)
			dye(torus("fore_" + nm, "face_skin", 0.0465 - 0.02 * (t - 0.66), 0.0070, q, rot=rot_to(dn), seg=16, segr=6), tuple(c * 1.7 for c in GLOVE))
		sphere("fore_" + nm, "brass", 0.0080, el.lerp(hd, 0.66) + V(sd * 0.034, -0.038, 0), seg=8, rings=6)
		hand("fore_" + nm, hd + V(0, -0.004, -0.010), 1.0, sd, GLOVE, SKIN)
	# things that only appear while she uses them
	hr = V(0.232 + 0.112, -0.022, 0.905 - 0.36)
	part("scope", "fore_R", hr)
	spyglass("scope", hr + V(0, 0, 0.07), hr + V(0, 0, -0.31), 1.12)
	part("trowel", "fore_R", hr)
	tube("trowel", "wood", [hr + V(0, 0, -0.02), hr + V(0, -0.01, -0.14)], [0.020, 0.018], n=6)
	slab("trowel", "steel", [hr + V(0, -0.012, -0.14), hr + V(0, -0.022, -0.23), hr + V(0, -0.030, -0.31)], (0, -1, 0.1), [0.07, 0.085, 0.01], 0.012)
	part("rod", "fore_R", hr)
	tube("rod", "wood_pale", [hr + V(0, 0.02, 0.10), hr + V(0, -0.05, -0.30), hr + V(0, -0.10, -0.75), hr + V(0, -0.10, -1.15)], [0.020, 0.016, 0.011, 0.006], n=6)
	cyl("rod", "brass", 0.036, 0.05, hr + V(-0.025, -0.045, -0.10), n=10, rot=(0, 90, 0))
	tube("rod", "rope", [hr + V(0, -0.10, -1.15), hr + V(0, 0.30, -1.20), hr + V(0, 0.85, -1.18)], 0.004, n=3)
	build_objects()
	gone = lambda ph: (None, None, (0.001, 0.001, 0.001))
	here = lambda ph: (None, None, (1, 1, 1))
	hide = {"scope": gone, "trowel": gone, "rod": gone}
	walk, idle = walk_spec(30, 44, 30, 26, 0.040, 6.0, extra_walk=hide, extra_idle=hide)
	run, _ = walk_spec(44, 78, 46, 62, 0.075, 8.0, extra_walk=dict(hide, **{"body": lambda ph: ((0, 0, abs(S(ph, 0.085, 0.25)) - 0.02), (15, S(ph, 3.0), S(ph, 8)), None), "head": lambda ph: (None, (-11 + S(ph * 2, 2.5), 0, -S(ph, 8)), None)}))
	point = dict(hide, **{"arm_R": lambda ph: (None, (92 + S(ph, 3), 0, -10), None), "fore_R": lambda ph: (None, (4, 0, 0), None), "head": lambda ph: (None, (-6, 0, -10), None),
		"body": lambda ph: ((0, 0, abs(S(ph * 2, 0.012))), (0, 0, -6), None), "fore_L": lambda ph: (None, (20, 0, 0), None)})
	scope = dict(hide, **{"arm_R": lambda ph: (None, (86, 0, -26), None), "fore_R": lambda ph: (None, (26, 0, -18), None), "arm_L": lambda ph: (None, (66, 0, 22), None), "fore_L": lambda ph: (None, (56, 0, 24), None),
		"head": lambda ph: (None, (-6, 0, S(ph, 5)), None), "body": lambda ph: (None, (-3, 0, S(ph, 7)), None), "scope": here})
	cheer = dict(hide, **{"arm_L": lambda ph: (None, (0, 138 + S(ph * 2, 10), 0), None), "arm_R": lambda ph: (None, (0, -138 - S(ph * 2, 10), 0), None), "fore_L": lambda ph: (None, (16, 0, 0), None), "fore_R": lambda ph: (None, (16, 0, 0), None),
		"body": lambda ph: ((0, 0, abs(S(ph, 0.11))), (-4, 0, S(ph, 5)), None), "head": lambda ph: (None, (-10, 0, S(ph, 8)), None),
		"leg_L": lambda ph: ((0, 0, abs(S(ph, 0.11))), None, None), "leg_R": lambda ph: ((0, 0, abs(S(ph, 0.11))), None, None)})
	low = 0.20
	dig = dict(hide, **{"body": lambda ph: ((0, 0, -low), (24 + S(ph, 7), 0, 0), None), "leg_L": lambda ph: ((0, 0, -low), (76, 0, 0), None), "shin_L": lambda ph: (None, (-80, 0, 0), None),
		"leg_R": lambda ph: ((0, 0.02, -low), (-2, 0, 0), None), "shin_R": lambda ph: (None, (-86, 0, 0), None), "head": lambda ph: (None, (10, 0, S(ph, 5)), None),
		"arm_R": lambda ph: (None, (26 + S(ph, 24), 0, -10), None), "fore_R": lambda ph: (None, (26 + S(ph, 26, 0.2), 0, 0), None), "arm_L": lambda ph: (None, (34, 0, 16), None), "fore_L": lambda ph: (None, (18, 0, 0), None), "trowel": here})
	up = lambda ph: math.sin(min(1.0, ph) * math.pi)
	pick = dict(hide, **{"body": lambda ph: ((0, 0.03 * up(ph), -0.10 * up(ph)), (58 * up(ph), 0, 0), None), "head": lambda ph: (None, (-14 * up(ph), 0, 0), None),
		"arm_R": lambda ph: (None, (30 * up(ph), 0, 0), None), "fore_R": lambda ph: (None, (18 * up(ph), 0, 0), None), "arm_L": lambda ph: (None, (-26 * up(ph), 0, 0), None),
		"leg_L": lambda ph: ((0, 0, -0.06 * up(ph)), (26 * up(ph), 0, 0), None), "shin_L": lambda ph: (None, (-44 * up(ph), 0, 0), None), "leg_R": lambda ph: ((0, 0, -0.06 * up(ph)), (14 * up(ph), 0, 0), None), "shin_R": lambda ph: (None, (-34 * up(ph), 0, 0), None)})
	cast = dict(hide, **{"arm_R": lambda ph: (None, (40 + S(ph, 5), 0, -8), None), "fore_R": lambda ph: (None, (62 + S(ph, 7, 0.1), 0, 0), None), "arm_L": lambda ph: (None, (36, 0, 20), None), "fore_L": lambda ph: (None, (66 + S(ph, 5), 0, 16), None),
		"body": lambda ph: (None, (-3 + S(ph, 2), 0, 0), None), "head": lambda ph: (None, (6 + S(ph, 2), 0, S(ph, 6)), None), "rod": here})
	anims(limbs({"walk": (16, walk), "run": (12, run), "idle": (64, idle), "point": (24, point), "scope": (56, scope), "cheer": (16, cheer), "dig": (16, dig), "pick": (17, pick), "cast": (50, cast)}), n=14)
	export("girl", ao_dist=0.20, ao_k=0.55)


# ------------------------------------------------------------------ everybody else's face
def visage(h, hc, s=1.0, flesh="skin", tint=1.0, jaw=1.0, nose=1.0, age=0.0, mood=1.0, stern=0.0, iris=(0.170, 0.066, 0.026), brow="hair_nut", lash=False, specs=False, grin=False, freckles=0, bushy=None):
	"""a painted head about hc, for a hat or hair that would sit on a ball 0.19 s wide. flesh = the finish that gives the colour of the skin; age 0 to 1 = wrinkles and heavier brows;
	mood = how far the corners of the mouth go up (below 0: down); stern = brows drawn together; grin = mouth open, all teeth. Gives back the head, to put things on"""
	hc = V(hc)
	c = tuple(x * tint for x in kit.PAL[flesh][0])
	SKIN, WARM, DEEP = (c[0] * 0.98, c[1] * 0.87, c[2] * 0.78), (min(1, c[0] * 1.05), c[1] * 0.99, c[2] * 0.93), (c[0] * 0.62, c[1] * 0.40, c[2] * 0.30)
	ROSE, DARK = (min(1, c[0] * 1.02), c[1] * 0.40, c[2] * 0.32), (c[0] * 0.20, c[1] * 0.10, c[2] * 0.075)
	at = lambda x, y, z: hc + V(x, y, z) * s
	head = Blob(at(0, -0.030, -0.035), [(at(0, 0, 0.004), tuple(V(0.184, 0.182, 0.204) * s)), (at(0, -0.044, -0.088), (0.150 * jaw * s, 0.136 * s, 0.112 * s)), (at(0, -0.078, -0.138), (0.078 * jaw * s, 0.092 * s, 0.072 * s))], 8.0)
	at_ = lambda x, z: (head.front(hc.x + x * s, hc.z + z * s) - head.c).normalized()
	n_ = 0.55 + 0.45 * nose
	head.bumps = [(at_(0, -0.030), 0.036 * nose * s, 0.150 * n_), (at_(0, 0.006), 0.017 * nose * s, 0.140), (at_(-0.026 * n_, -0.038), 0.007 * nose * s, 0.080), (at_(0.026 * n_, -0.038), 0.007 * nose * s, 0.080),
		(at_(-0.092, -0.044), 0.011 * s, 0.30), (at_(0.092, -0.044), 0.011 * s, 0.30), (at_(-0.068, 0.026), -0.009 * s, 0.24), (at_(0.068, 0.026), -0.009 * s, 0.24), (at_(-0.062, 0.068), (0.004 + 0.008 * age) * s, 0.24), (at_(0.062, 0.068), (0.004 + 0.008 * age) * s, 0.24),
		(at_(0, -0.158), 0.006 * s, 0.20)]
	cheeks, tip = [at_(sx * 0.102, -0.048) for sx in (-1, 1)], at_(0, -0.032)
	def face(q, n, d):
		k = mix(SKIN, WARM, 0.52 + 0.65 * n.z)
		k = mix(k, DEEP, 0.20 * step(0.0, -0.9, n.z) + (0.14 + 0.20 * age) * max(0, fbm(q, 10.0)))
		for t in cheeks:
			k = mix(k, ROSE, 0.36 * math.exp(-((d - t).length / 0.30) ** 2))
		return mix(k, ROSE, (0.16 + 0.22 * age) * math.exp(-((d - tip).length / 0.15) ** 2))
	head.lay(h, "face_skin", face, 52, 38)
	hair = kit.PAL[brow][0] if isinstance(brow, str) else brow
	line = mix(DEEP, DARK, 0.55)
	stroke = lambda pts, r, col, lift=0.0004, m=9: dye(tube(h, "face_skin", [head.at(at_(x, z), lift * s) for x, z in curve(pts, m)], [r * s * math.sin(math.pi * (0.06 + 0.88 * i / m)) for i in range(m + 1)], n=5), col)
	bushy = age > 0.5 if bushy is None else bushy
	for sx in (-1, 1):
		eye(h, head, hc.x + sx * 0.068 * s, hc.z + 0.024 * s, (0.037 if lash else 0.0345) * s, iris, mix(DARK, (0.02, 0.012, 0.01), 0.6), sx, 0.0, 0.3, None if lash else mix(SKIN, DEEP, 0.12))
		if not lash:
			arc = [(sx * 0.034, 0.030), (sx * 0.050, 0.0475), (sx * 0.070, 0.0515), (sx * 0.090, 0.0445), (sx * 0.104, 0.028)]
			stroke(arc, 0.0040, line, 0.0045)
		in_, mid, out = 0.072 - 0.020 * stern, 0.084 - 0.002 * stern, 0.068 + 0.016 * stern
		if bushy:
			for k in range(6):
				t = k / 5
				x, z = 0.024 + 0.066 * t, in_ + (mid - in_) * math.sin(math.pi * 0.5 * min(1, t * 1.6)) + (out - mid) * max(0, t - 0.5) * 2 + 0.003 * (k % 2)
				q = head.at(at_(sx * x, z), 0.003 * s)
				d = V(sx * 0.9, -0.30, 0.38 - 0.75 * t + 0.15 * (k % 2)).normalized() * s
				locks(h, [q - d * 0.006, q + d * 0.016 + V(0, -0.005, 0.003) * s, q + d * 0.036], 0.0095 * s, (tuple(x * 0.70 for x in hair), tuple(min(1, x * 1.15) for x in hair)), 7, 6, 0.75)
		else:
			stroke([(sx * 0.024, in_), (sx * 0.050, mid), (sx * 0.078, mid - 0.002), (sx * 0.106, out)], 0.0088, hair, 0.0028)
		if age > 0.15:
			w = mix(SKIN, line, 0.45 + 0.4 * age)
			for z0, z1 in ((0.030, 0.042), (0.020, 0.014)):
				stroke([(sx * 0.112, z0), (sx * 0.126, (z0 + z1) / 2), (sx * 0.138, z1)], 0.0017, w)
			stroke([(sx * 0.044, -0.008), (sx * 0.068, -0.016), (sx * 0.094, -0.008)], 0.0018, w)
			stroke([(sx * 0.038, -0.032), (sx * 0.056, -0.052), (sx * 0.066, -0.080)], 0.0026, w)
			if stern > 0.3:
				stroke([(sx * 0.011, 0.040), (sx * 0.012, 0.056), (sx * 0.017, 0.070)], 0.0022, w)
		head.spot(h, "face_skin", at_(sx * 0.0145 * n_, -0.0475 - 0.004 * nose), 0.0056 * s * n_, 0.0038 * s, 0, line, 0.0012, 9)
		e, o = at(sx * 0.182, 0.006, -0.012), V(sx * 0.80, -0.60, 0.06).normalized()
		dye(sphere(h, "face_skin", 1.0, e, scale=(0.025 * s, 0.038 * s, 0.049 * s), rot=(0, 0, -sx * 24), seg=14, rings=10), mix(SKIN, ROSE, 0.26))
		dye(sphere(h, "face_skin", 1.0, e + o * 0.0155 * s, scale=(0.0125 * s, 0.022 * s, 0.031 * s), rot=(0, 0, -sx * 24), seg=10, rings=7), mix(DEEP, ROSE, 0.35))
		for k in range(freckles):
			x, z = 0.046 + 0.0145 * (k % 5) + rnd(-0.003, 0.003), -0.030 - 0.012 * (k // 5) + rnd(-0.004, 0.005)
			head.spot(h, "face_skin", at_(sx * x, z), 0.0026 * s, 0.0026 * s, 0, mix(DEEP, SKIN, 0.35), 0.0010, 6)
		if specs:
			q = head.front(hc.x + sx * 0.068 * s, hc.z + 0.022 * s) + V(0, -0.030 * s, 0)
			dye(torus(h, "brass", 0.0475 * s, 0.0052 * s, q, rot=(90, 0, sx * 12), seg=26, segr=7), kit.PAL["brass"][0])
			tube(h, "brass", [q + V(sx * 0.046, 0.010, 0.004) * s, at(sx * 0.150, -0.110, 0.030), at(sx * 0.186, 0.0, 0.026)], 0.0042 * s, n=6)
	if specs:
		q = head.front(hc.x, hc.z + 0.028 * s)
		tube(h, "brass", [q + V(-0.025, -0.012, -0.004) * s, q + V(0, -0.016, 0.008) * s, q + V(0.025, -0.012, -0.004) * s], 0.0044 * s, n=6)
	z0 = -0.094
	if grin:
		w = 0.074
		top = curve([(-w, z0 + 0.020), (-w * 0.55, z0 + 0.008), (0.0, z0 + 0.004), (w * 0.55, z0 + 0.008), (w, z0 + 0.020)], 14)
		low = curve([(w, z0 + 0.020), (w * 0.80, z0 - 0.016), (w * 0.40, z0 - 0.034), (0.0, z0 - 0.038), (-w * 0.40, z0 - 0.034), (-w * 0.80, z0 - 0.016), (-w, z0 + 0.020)], 18)
		on = lambda lift: (lambda x, z: head.at(at_(x, z), lift * s))
		skin.decal(h, [((top + low[1:-1])[::-1], (0.075, 0.016, 0.014))], on(0.0016), mat="face_skin", cuts=1)
		bone = (0.830, 0.740, 0.560)
		for a0, dz in ((top, -0.017), (low[::-1], 0.014)):
			for k in range(1, 13 if a0 is top else 16, 2):
				(x0, za), (x1, zb) = a0[k], a0[k + 2] if k + 2 < len(a0) else a0[-1]
				gap = (x1 - x0) * 0.07
				pts = [(x0 + gap, za), (x1 - gap, zb), (x1 - gap * 1.6, zb + dz), (x0 + gap * 1.6, za + dz)]
				skin.decal(h, [(pts if dz > 0 else pts[::-1], tuple(x * (0.86 + 0.20 * ((k // 2) % 2)) for x in bone))], on(0.0042), mat="face_skin", cuts=0)
		stroke(top, 0.0052, mix(ROSE, DEEP, 0.5), 0.003, 14)
		stroke(low, 0.0060, mix(SKIN, ROSE, 0.55), 0.003, 18)
	else:
		up = 0.013 * mood
		ln = [(-0.052, z0 + up), (-0.030, z0 + up * 0.12), (0.0, z0 - up * 0.22 + 0.001), (0.032, z0 + up * 0.12), (0.056, z0 + up * 1.12)]
		stroke(ln, 0.0036, line, 0.0004, 12)
		stroke([(-0.032, z0 - 0.0125 + up * 0.05), (0.0, z0 - 0.0175 - up * 0.12), (0.034, z0 - 0.0125 + up * 0.05)], 0.0072 if lash else 0.0060, mix(SKIN, ROSE, 0.62 if lash else 0.42), -0.0016)
		stroke([(-0.036, z0 + 0.0075 + up * 0.2), (-0.010, z0 + 0.0115), (0.0, z0 + 0.0095), (0.010, z0 + 0.0115), (0.038, z0 + 0.0075 + up * 0.2)], 0.0044, mix(SKIN, ROSE, 0.55 if lash else 0.36), -0.0010)
		if mood > 0.4:
			for x in (-0.060, 0.064):
				stroke([(x, z0 + up + 0.008), (x * 1.08, z0 + up), (x * 1.04, z0 + up - 0.009)], 0.0020, mix(DEEP, ROSE, 0.3))
	return head


# ------------------------------------------------------------------ the Keeper
class Drape:
	"""cloth hanging round someone: prof = [(radius, z)] from top to hem, gap = [(how far down 0..1, half the opening in front, in degrees)], sy = how flat front to back, fold(a, t) = how far it swings out"""

	def __init__(self, prof, gap, sy=0.82, fold=None, c=(0, 0, 0), turn=0.0):
		self.p = curve(prof, 80)
		self.g, self.sy, self.fold, self.c, self.turn = gap, sy, fold or (lambda a, t: 0.0), V(c), turn

	def rz(self, t):
		x = max(0.0, min(0.99999, t)) * 80
		i = int(x)
		a, b = self.p[i], self.p[i + 1]
		return a[0] + (b[0] - a[0]) * (x - i), a[1] + (b[1] - a[1]) * (x - i)

	def gap(self, t):
		for (t0, g0), (t1, g1) in zip(self.g, self.g[1:]):
			if t0 <= t <= t1:
				return g0 + (g1 - g0) * (t - t0) / (t1 - t0)
		return self.g[-1][1]

	def ang(self, t, u):
		g = self.gap(t)
		return -90 + self.turn + g + (360 - 2 * g) * u

	def at(self, deg, t, lift=0.0):
		a = math.radians(deg)
		r, z = self.rz(t)
		r += self.fold(a, t) + lift
		return self.c + V(math.cos(a) * r, math.sin(a) * r * self.sy, z)

	def t_of(self, z):
		"""how far down it is at the height z"""
		return min(range(81), key=lambda i: abs(self.p[i][1] - z)) / 80

	def on(self, deg, t, lift=0.004):
		"""for painting on it: place(x to the right, y up) round the point at deg, t"""
		r, z = self.rz(t)
		up = max(0.05, self.rz(max(0, t - 0.1))[1] - self.rz(min(1, t + 0.1))[1]) / (min(1, t + 0.1) - max(0, t - 0.1))
		return lambda x, y: self.at(deg + math.degrees(x / r), max(0.0, min(1.0, t - y / up)), lift)

	def lay(self, p, mat, paint, nu, nv, back, edge, r=0.012, t0=0.0, hem=True):
		ts = [t0 + (1 - t0) * i / nv for i in range(nv + 1)]
		mid = lambda q: V(q.x - self.c.x, q.y - self.c.y, 0)
		grid = [[self.at(self.ang(t, j / nu), t) for j in range(nu + 1)] for t in ts]
		skin.lay(p, mat, grid, [[paint(grid[i][j], math.radians(self.ang(t, j / nu)), t) for j in range(nu + 1)] for i, t in enumerate(ts)], out=mid)
		n2 = nu // 2
		skin.lay(p, mat, [[self.at(self.ang(t, j / n2), t, -0.016) for j in range(n2 + 1)] for t in ts[::2]], [[back] * (n2 + 1) for t in ts[::2]], out=lambda q: -mid(q))
		for u in (0, 1):
			dye(tube(p, mat, [self.at(self.ang(t, u), t, -0.006) for t in ts], r, n=6), edge)
		if hem:
			dye(tube(p, mat, [self.at(self.ang(1, j / nu), 1, -0.006) for j in range(nu + 1)], r, n=6), edge)


def worn(p, place, w, h, col, mat="flesh_skin"):
	"""where a hem has worn through to the thread: a ragged patch w wide standing h high on it"""
	xs, x = [-1.0], -1.0
	while x < 1.0:
		x = min(1.0, x + rnd(0.10, 0.24))
		xs.append(x)
	ys = [0.03]
	for x in xs[1:-1]:                                       # threads go one after another: it climbs, drops, and climbs again
		y = ys[-1] + rnd(-0.55, 0.50)
		ys.append(max(0.08, min(1.0, y)) * (1 - abs(x) ** 2.4))
	ys.append(0.03)
	strip(p, place, [[(x * w / 2, 0.0) for x in xs], [(x * w / 2, max(0.002, y * h)) for x, y in zip(xs, ys)]], col, mat)


def laid(p, pts, r, cols, m=60, pitch=0.170, n=12):
	"""rope: three strands laid round each other along pts"""
	line = [V(q) for q in curve([tuple(q) for q in pts], m)]
	run = [0.0]
	for a, b in zip(line, line[1:]):
		run.append(run[-1] + (b - a).length)
	rows, cs, s_ = [], [], None
	for i, q in enumerate(line):
		f = (line[min(m, i + 1)] - line[max(0, i - 1)]).normalized()
		if s_ is None:
			s_ = f.cross(V(0, 0, 1) if abs(f.z) < 0.9 else V(0, 1, 0))
		s_ = (s_ - f * s_.dot(f)).normalized()
		u_ = s_.cross(f).normalized()
		row, dy = [], []
		for j in range(n):
			a = j * math.tau / n
			k = abs(math.cos(1.5 * (a - run[i] / pitch * math.tau)))
			row.append(q + (s_ * math.cos(a) + u_ * math.sin(a)) * r * (0.74 + 0.30 * k))
			dy.append(mix(cols[0], cols[1], step(0.10, 0.85, k) + 0.25 * noise.noise(row[-1] * 40)))
		rows.append(row)
		cs.append(dy)
	near = lambda c: min(line, key=lambda q: (q - c).length)
	skin.lay(p, "cloth_skin", rows, cs, wrap=True, caps=True, out=lambda c: c - near(c))


def hand_lamp(p, top, s=1.0):
	"""the Keeper's lantern: a warm glass in a riveted brass cage. top = where the hand holds it. Gives back the middle of the light"""
	t = V(top)
	torus(p, "brass", 0.062 * s, 0.0095 * s, t - V(0, 0, 0.055 * s), rot=(90, 0, 90), seg=26, segr=8)
	c = t - V(0, 0, 0.36 * s)
	lathe(p, "brass_old", [(0.0, -0.004 * s), (0.092 * s, -0.004 * s), (0.103 * s, 0.004 * s), (0.103 * s, 0.022 * s), (0.094 * s, 0.032 * s), (0.086 * s, 0.040 * s), (0.0, 0.044 * s)], c, n=28)
	lathe(p, "glass", [(0.066 * s, 0.040 * s), (0.092 * s, 0.080 * s), (0.098 * s, 0.125 * s), (0.088 * s, 0.172 * s), (0.062 * s, 0.205 * s)], c, n=22)
	for k in range(8):
		a = k * math.tau / 8 + 0.2
		tube(p, "brass", [c + V(math.cos(a) * r_ * s, math.sin(a) * r_ * s, z * s) for r_, z in ((0.090, 0.034), (0.100, 0.075), (0.107, 0.125), (0.097, 0.176), (0.068, 0.214))], 0.0062 * s, n=6)
		sphere(p, "brass", 0.0070 * s, c + V(math.cos(a + 0.39) * 0.104 * s, math.sin(a + 0.39) * 0.104 * s, 0.013 * s), seg=7, rings=5)
	for z, r_ in ((0.084, 0.1025), (0.150, 0.1045)):
		torus(p, "brass", r_ * s, 0.0062 * s, c + V(0, 0, z * s), seg=28, segr=6)
	lathe(p, "brass", [(0.074 * s, 0.198 * s), (0.090 * s, 0.203 * s), (0.092 * s, 0.215 * s), (0.078 * s, 0.226 * s), (0.056 * s, 0.243 * s), (0.044 * s, 0.248 * s), (0.044 * s, 0.264 * s), (0.050 * s, 0.268 * s), (0.034 * s, 0.284 * s), (0.014 * s, 0.290 * s), (0.014 * s, 0.302 * s), (0.0, 0.306 * s)], c, n=26)
	for sx in (-1, 1):
		sphere(p, "brass_old", 0.0120 * s, c + V(0, sx * 0.066 * s, 0.252 * s), seg=9, rings=7)
		tube(p, "brass", [c + V(0, sx * 0.066 * s, 0.252 * s), c + V(0, sx * 0.074 * s, 0.285 * s), t - V(0, -sx * 0.056 * s, 0.062 * s)], 0.0070 * s, n=6)
	return c + V(0, 0, 0.12 * s)


KEEPER = {"coat": (0.105, 0.200, 0.295), "deep": (0.050, 0.100, 0.165), "light": (0.190, 0.315, 0.420), "lining": (0.215, 0.160, 0.138), "trim": (0.620, 0.420, 0.130), "bare": (0.780, 0.620, 0.330),
	"moss": (0.150, 0.175, 0.040), "sign": (0.820, 0.720, 0.530), "cap": (0.105, 0.115, 0.135), "worn_cap": (0.225, 0.225, 0.240), "wool": (0.720, 0.560, 0.360), "wool_deep": (0.400, 0.270, 0.150),
	"hair": ((0.560, 0.500, 0.450), (0.900, 0.860, 0.810)), "brow": ((0.600, 0.550, 0.500), (0.920, 0.890, 0.850)), "iris": (0.085, 0.130, 0.160), "legs": (0.120, 0.132, 0.150)}
OSK = dict(KEEPER, coat=(0.520, 0.270, 0.060), deep=(0.270, 0.120, 0.022), light=(0.680, 0.410, 0.130), lining=(0.150, 0.090, 0.050), trim=(0.300, 0.170, 0.070), bare=(0.760, 0.600, 0.340), sign=(0.120, 0.250, 0.250),
	cap=(0.120, 0.140, 0.080), worn_cap=(0.240, 0.260, 0.150), wool=(0.180, 0.330, 0.340), wool_deep=(0.080, 0.170, 0.180), hair=((0.330, 0.110, 0.028), (0.680, 0.300, 0.085)), brow=((0.300, 0.100, 0.026), (0.560, 0.230, 0.060)),
	iris=(0.080, 0.150, 0.090), legs=(0.130, 0.105, 0.080))


def osk():
	"""Osk of Heron Point: the same trade, another man. Ginger where the Keeper is white, in an old mustard coat"""
	keeper("osk", OSK)


def keeper(name="keeper", C=KEEPER):
	"""after the drawing: broad and square, a weather-red face between a peaked cap and a great white beard, a navy greatcoat worn gold at its hems, a coil of rope, a belt of brass things and the lantern"""
	reset(400)
	kit.R.seed(400)
	part("root")
	hip = 0.54
	SKIN, WARM, ROSE, DEEP = (0.880, 0.570, 0.410), (0.940, 0.660, 0.510), (0.800, 0.290, 0.190), (0.560, 0.270, 0.165)
	NAVY, INK, SKY, TRIM, BARE = C["coat"], C["deep"], C["light"], C["trim"], C["bare"]
	GLOVE, HIDE = (0.190, 0.105, 0.070), (0.260, 0.128, 0.068)
	M = "flesh_skin"
	twice = lambda c, k: tuple(min(1.0, x * k) for x in c)
	for sd, nm in ((-1, "L"), (1, "R")):
		x = sd * 0.155
		part("leg_" + nm, "root", (x, 0, hip))
		pant = lambda q, n, t: mix(C["legs"], twice(C["legs"], 2.0), 0.42 + 0.9 * noise.noise(V(q.x * 15, q.y * 15, q.z * 9)) + 0.3 * n.z)
		limb("leg_" + nm, [(x * 0.95, 0, hip + 0.080), (x, 0, hip), (x * 1.04, -0.012, hip - 0.120), (x * 1.02, -0.008, 0.310), (x, -0.004, 0.265)], [0.080, 0.138, 0.146, 0.134, 0.090], pant, 20, 0.008, sd)
		part("shin_" + nm, "leg_" + nm, (x, 0, 0.32))
		limb("shin_" + nm, [(x, -0.002, 0.392), (x, -0.004, 0.340), (x * 1.01, 0.004, 0.280), (x, 0.012, 0.215)], [0.080, 0.130, 0.140, 0.112], pant, 20, 0.007, sd * 2)
		# thick turn-ups
		limb("shin_" + nm, [(x, 0.012, 0.272), (x, 0.012, 0.264), (x, 0.013, 0.226), (x, 0.014, 0.206), (x, 0.014, 0.198)], [0.118, 0.140, 0.150, 0.146, 0.110], lambda q, n, t: twice(pant(q, n, t), 1.55), 22, 0.004, sd * 3)
		boot("shin_" + nm, x, 1.22, sd)
	part("body", "root", (0, 0, hip))
	b = "body"
	# ---- the coat, buttoned over to one side and open below the belt
	def swing(a, t):
		k = max(0.0, (t - 0.52) / 0.48)
		low = (math.sin(a * 8 + 0.9) + 0.5 * math.sin(a * 13 + 2.0)) * 0.024 * k ** 1.1
		up = 0.012 * step(0.10, 0.30, t) * step(0.54, 0.42, t) * math.sin(a * 11 + t * 20)
		return low + up + 0.007 * noise.noise(V(math.cos(a) * 4, math.sin(a) * 4, t * 13))
	coat = Drape([(0.175, 1.240), (0.300, 1.200), (0.382, 1.125), (0.412, 1.030), (0.422, 0.920), (0.424, 0.840), (0.410, 0.775), (0.410, 0.735), (0.440, 0.680), (0.480, 0.590), (0.525, 0.480), (0.566, 0.345)],
		[(0.0, 18), (0.18, 9), (0.32, 1.4), (0.60, 1.0), (0.78, 7), (1.0, 13)], 0.82, swing, turn=5)
	def navy(q, a, t, shape=swing, k=0.024):
		f = shape(a, t) / k
		c = mix(NAVY, INK, step(0.1, -0.95, f) * 0.85 + 0.30 * fbm(q, 7.0, 3.0))
		c = mix(c, SKY, step(0.0, 1.0, f) * 0.60 + 0.55 * max(0.0, fbm(V(q.x * 1.0, q.y * 1.0, q.z * 0.35), 15.0, 9.0)))
		return c
	coat.lay(b, M, navy, 84, 40, C["lining"], TRIM, 0.0105)
	# its under-flap, with two buttons
	flap = [[V(-0.110 + 0.250 * j / 8, -coat.rz(0.55 + 0.45 * i / 8)[0] * 0.82 * math.sqrt(1 - ((-0.110 + 0.250 * j / 8) / 0.5) ** 2) + 0.030, coat.rz(0.55 + 0.45 * i / 8)[1] + 0.012) for j in range(9)] for i in range(9)]
	skin.lay(b, M, flap, [[mix(INK, C["lining"], 0.45 + 0.5 * fbm(q, 9.0)) for q in row] for row in flap], out=lambda q: V(0, -1, 0))
	def button(q, n, r=0.026):
		lathe(b, "brass", [(0.0, 0.0), (r, 0.0), (r * 1.06, r * 0.18), (r * 0.98, r * 0.40), (r * 0.80, r * 0.44), (r * 0.66, r * 0.30), (r * 0.42, r * 0.32), (r * 0.20, r * 0.52), (0.0, r * 0.56)], q, n=20, rot=rot_to(V(n).normalized()))
	for z in (0.630, 0.500):
		t = coat.t_of(z)
		button(V(0.012, -coat.rz(t)[0] * 0.82 + 0.028, z), (0, -1, 0.14))
	for sx, zs in ((-1, (0.985, 0.890, 0.812)), (1, (0.985, 0.890, 0.812))):
		for z in zs:
			deg = -90 + 5 + sx * 17.5
			t = coat.t_of(z)
			button(coat.at(deg, t, 0.002), (math.cos(math.radians(deg)), math.sin(math.radians(deg)) * 1.2, 0.10))
	seam = [coat.at(coat.ang(t, 1) - 5, t, 0.0015) for t in [0.33 + 0.67 * i / 20 for i in range(21)]]
	dye(tube(b, M, seam, 0.0028, n=4), TRIM)
	def tatter(D, n, w, h, moss=0.18):
		"""its hem worn to the thread all the way round, green here and there where it dips in the sea"""
		for k in range(n):
			u = (k + rnd(0.2, 0.8)) / n
			tall = rnd(0.40, 1.0) * (0.50 + 1.1 * abs(noise.noise(V(u * 11, 2, 0))))
			deg = D.ang(1, 0.02 + 0.96 * u)
			worn(b, D.on(deg, 1.0, 0.0036 + 0.0012 * (k % 3)), w * rnd(0.6, 1.25), h * tall, mix(TRIM, BARE, rnd(0, 1)) if rnd(0, 1) > moss else mix(C["moss"], TRIM, rnd(0, 0.35)))
		for k in range(n):
			deg, up = D.ang(1, rnd(0.03, 0.97)), h * rnd(0.6, 1.9)
			at = D.on(deg, 1.0, 0.0036)
			r = rnd(0.0045, 0.0100)
			skin.decal(b, [([(-r, up), (0, up - r * 1.5), (r, up), (0, up + r * 1.6)], mix(TRIM, BARE, rnd(0, 1)))], at, mat=M, cuts=0)
		dye(tube(b, M, [D.at(D.ang(1, j / 60), 0.972, 0.0030) for j in range(61)], 0.0028, n=4), mix(TRIM, BARE, 0.5))
	tatter(coat, 44, 0.130, 0.200)
	# ---- jersey and roll-neck
	knit = lambda q, n, t: mix(C["wool_deep"], C["wool"], 0.55 + 0.45 * math.sin(math.atan2(q.y, q.x) * 46))
	sleeve(b, "cloth_skin", [(0, -0.004, 0.98), (0, -0.004, 1.08), (0, -0.004, 1.16), (0, 0, 1.225)], [(0.360, 0.312), (0.352, 0.300), (0.290, 0.245), (0.190, 0.165)], knit, 92, up=(0, 1, 0))
	ribbed(b, (0, -0.012, 1.215), (0, -0.10, 1), ((-0.040, 0.190), (-0.045, 0.214), (-0.020, 0.232), (0.020, 0.234), (0.056, 0.224), (0.078, 0.206), (0.082, 0.190), (0.060, 0.176)), 40, 0.0055, (C["wool"], C["wool_deep"]), 0.93, 0.006)
	# ---- the short cape over his shoulders
	def ripple(a, t):
		return (math.sin(a * 6 + 0.5) + 0.4 * math.sin(a * 10 + 1.0)) * 0.017 * t ** 1.4 + 0.005 * noise.noise(V(math.cos(a) * 4, math.sin(a) * 4, t * 7))
	cape = Drape([(0.205, 1.262), (0.300, 1.236), (0.392, 1.170), (0.446, 1.080), (0.476, 0.985), (0.492, 0.905)], [(0.0, 40), (0.5, 38), (1.0, 34)], 0.82, ripple)
	cape.lay(b, M, lambda q, a, t: navy(q, a, t, ripple, 0.020), 76, 20, C["lining"], TRIM, 0.0110)
	tatter(cape, 32, 0.110, 0.125, 0.10)
	swirl(b, cape.on(-37, 0.64, 0.0045), 0.088, C["sign"], M, 1, 1.15)
	# ---- the collar, turned down over it, and the lapels
	def stand(deg, t, lift=0.0):
		a = math.radians(deg)
		e = step(0, 60, min(deg + 66, 246 - deg))
		r, z = curve([(0.232, 1.215), (0.246, 1.275), (0.284, 1.335), (0.318, 1.352), (0.346, 1.328), (0.372, 1.268), (0.392, 1.205)], 24)[t]
		z -= (1 - e) * (0.030 + 0.060 * max(0, t - 12) / 12)
		r = r + lift + 0.004 * math.sin(a * 6)
		return V(math.cos(a) * r, math.sin(a) * r * 0.90, z)
	CA = [-66 + 312 * j / 60 for j in range(61)]
	brown = lambda q, k=0.0: mix(mix(C["lining"], twice(C["lining"], 0.45), 0.35 + 0.9 * fbm(q, 9.0, 2.0) + k), twice(C["lining"], 2.0), 0.8 * max(0.0, fbm(q, 21.0, 6.0)))
	rows = [[stand(d, t) for d in CA] for t in range(25)]
	skin.lay(b, M, rows, [[brown(q, 0.5 * step(10, 0, t)) for q in row] for t, row in enumerate(rows)], out=lambda q: V(q.x, q.y, 0) * (1 if V(q.x, q.y / 0.9, 0).length > 0.300 else -0.4) + V(0, 0, 0.12))
	dye(tube(b, M, [stand(d, 24, 0.001) for d in CA], 0.0125, n=7), TRIM)
	for d in (CA[0], CA[-1]):
		dye(tube(b, M, [stand(d, t) for t in range(10, 25)], 0.0125, n=7), TRIM)
	dye(tube(b, M, [stand(d, 21, 0.004) for d in CA], 0.0030, n=4), TRIM)
	def chest(x, z, lift=0.0):
		t = coat.t_of(z)
		r = coat.rz(t)[0] + 0.010 + lift
		return V(x, -math.sqrt(max(0.01, 1 - (x / r) ** 2)) * r * 0.82, z)
	for sx in (-1, 1):
		edge = [(0.030 + 0.02 * (sx > 0), 0.985), (0.150, 1.040), (0.232, 1.098), (0.190, 1.120), (0.206, 1.165), (0.120, 1.196), (0.066, 1.110)]
		lp = [(sx * x + 0.018, z) for x, z in edge]
		skin.decal(b, [(lp if sx > 0 else lp[::-1], C["lining"])], lambda x, z: chest(x, z, 0.018), mat=M, cuts=2)
		ring = lp + [lp[0]]
		fine = [q for a, c_ in zip(ring, ring[1:]) for q in [(a[0] + (c_[0] - a[0]) * k / 4, a[1] + (c_[1] - a[1]) * k / 4) for k in range(4)]] + [lp[0]]
		dye(tube(b, M, [chest(x, z, 0.014) for x, z in fine], 0.0110, n=6), TRIM)
		dye(tube(b, M, [chest(sx * x + 0.018, z, 0.022) for x, z in ((0.162, 1.092), (0.196, 1.104))], 0.0030, n=4), TRIM)
	# ---- the belt and what hangs from it
	belt = [[V(math.cos(a) * (0.428 + d + 0.004 * math.sin(a * 5)), math.sin(a) * (0.428 + d) * 0.82, 0.757 + z) for a in [math.radians(-90 + 360 * j / 56) for j in range(56)]] for z, d in ((0.048, -0.008), (0.042, 0.008), (0.0, 0.012), (-0.042, 0.008), (-0.048, -0.008))]
	skin.lay(b, "face_skin", belt, [[mix(HIDE, (0.42, 0.23, 0.13), (0.75 if i in (1, 3) else 0.05) + 0.5 * fbm(q, 14.0)) for q in row] for i, row in enumerate(belt)], wrap=True, out=lambda q: V(q.x, q.y, 0))
	hang = lambda x, z, lift=0.0: V(x, -math.sqrt(max(0.02, 1 - (x / (0.440 + lift)) ** 2)) * (0.440 + lift) * 0.82, z)
	frame(b, hang(0.010, 0.757, 0.012), (0, -1, 0), (0, 0, 1), 0.132, 0.118, 0.0145)
	for x in (-0.115, 0.125, 0.300):
		q = hang(x, 0.757, 0.006)
		n_ = V(q.x, q.y / 0.67, 0).normalized()
		slab(b, "leather", [q + V(0, 0, 0.060), q + n_ * 0.006, q - V(0, 0, 0.060)], n_, 0.040, 0.012, 0, 0.70)
	satchel(b, hang(-0.292, 0.655, 0.060), (-0.62, -0.80, 0.05), 0.190, 0.205, 0.098)
	satchel(b, hang(0.386, 0.672, 0.040), (0.88, -0.46, 0.05), 0.120, 0.140, 0.070)
	q = hang(-0.135, 0.650, 0.050)
	for k in range(3):
		torus(b, "brass", 0.0170, 0.0050, q + V(0, 0, 0.052 - 0.028 * k), rot=(90, 0, 90 * (k % 2)), seg=14, segr=6)
	torus(b, "brass", 0.0440, 0.0115, q - V(0, 0.004, 0.066), rot=(82, 0, 12), seg=26, segr=8)
	q = hang(0.208, 0.700, 0.048)
	torus(b, "brass", 0.0160, 0.0048, q + V(0, 0, 0.004), rot=(90, 0, 0), seg=14, segr=6)
	lathe(b, "brass", [(0.0, 0.0), (0.012, 0.0), (0.012, -0.010), (0.024, -0.016), (0.034, -0.030), (0.037, -0.060), (0.040, -0.080), (0.052, -0.098), (0.052, -0.106), (0.044, -0.106), (0.034, -0.080), (0.0, -0.040)], q - V(0, 0, 0.012), n=22)
	sphere(b, "brass_old", 0.0120, q - V(0, 0, 0.118), seg=9, rings=7)
	across = curve([(0.330, 1.125), (0.265, 1.050), (0.150, 0.970), (0.000, 0.890), (-0.150, 0.818), (-0.215, 0.788)], 12)
	pts = [chest(x, z, 0.026) for x, z in across]
	slab(b, "leather", pts, (0.10, -1, 0.10), 0.062, 0.014, 0, 0.72)
	frame(b, pts[5] + V(0, -0.014, 0), (0.12, -1, 0.05), (pts[6] - pts[4]).normalized(), 0.086, 0.070, 0.0095)
	# ---- the rope: a skein hung over his shoulder, bound at the bottom
	ROPE = ((0.200, 0.120, 0.055), (0.640, 0.450, 0.240))
	for k in range(5):
		o = (k - 2) * 0.040
		lift = 0.020 * (1 - abs(k - 2) * 0.55)
		laid(b, [(-0.300 + o * 0.25, 0.430, 0.930 + 0.02 * (k % 2)), (-0.330 + o * 0.9, 0.400, 1.050), (-0.345 + o, 0.235, 1.205 - o * 0.35), (-0.345 + o, 0.020, 1.278 + lift + o * 0.45), (-0.325 + o, -0.200, 1.225 + lift + o * 0.30), (-0.290 + o * 0.9, -0.365, 1.090 + 0.012 * (k % 2)), (-0.250 + o * 0.5, -0.420 - 0.012 * (k % 2), 0.955), (-0.226 + o * 0.16, -0.425, 0.850)], 0.0300, ROPE, 52)
	kc = V(-0.226, -0.425, 0.0)
	for k in range(4):
		z = 0.905 - 0.036 * k
		laid(b, [kc + V(-0.012 * (k - 1), 0.004, z) + V(math.cos(a) * (0.050 - 0.004 * k), math.sin(a) * (0.044 - 0.004 * k), 0.008 * math.sin(a + k)) for a in [i / 12 * math.tau for i in range(13)]], 0.0230, ROPE, 26, 0.105)
	lathe(b, "brass", [(0.0, 0.020), (0.022, 0.018), (0.026, 0.006), (0.020, -0.006), (0.013, -0.012), (0.013, -0.040), (0.020, -0.046), (0.020, -0.060), (0.012, -0.066), (0.012, -0.096), (0.018, -0.102), (0.016, -0.114), (0.0, -0.118)], kc + V(0, 0, 0.782), n=18)
	# ---- the head
	part("head", "body", (0, 0, 1.27))
	h = "head"
	hc = V(0, -0.035, 1.505)
	head = Blob((0, -0.045, 1.475), [((0, -0.020, 1.525), (0.206, 0.204, 0.205)), ((0, -0.062, 1.420), (0.170, 0.156, 0.130))], 9.0)
	at_ = lambda x, z: (head.front(x, z) - head.c).normalized()
	head.bumps = [(at_(0, 1.490), 0.058, 0.165), (at_(0, 1.530), 0.026, 0.150), (at_(-0.034, 1.478), 0.013, 0.09), (at_(0.034, 1.478), 0.013, 0.09), (at_(-0.106, 1.478), 0.016, 0.28), (at_(0.106, 1.478), 0.016, 0.28), (at_(-0.074, 1.578), 0.016, 0.24), (at_(0.074, 1.578), 0.016, 0.24), (at_(-0.080, 1.538), -0.012, 0.20), (at_(0.080, 1.538), -0.012, 0.20)]
	cheeks, tip = [at_(sx * 0.112, 1.480) for sx in (-1, 1)], at_(0, 1.486)
	def face(q, n, d):
		c = mix(SKIN, WARM, 0.50 + 0.7 * n.z)
		c = mix(c, DEEP, 0.25 * step(0.0, -0.9, n.z) + 0.30 * max(0, fbm(q, 11.0)))
		for t in cheeks:
			c = mix(c, ROSE, 0.44 * math.exp(-((d - t).length / 0.27) ** 2))
		return mix(c, ROSE, 0.40 * math.exp(-((d - tip).length / 0.17) ** 2))
	head.lay(h, "face_skin", face, 72, 52)
	CREASE = mix(DEEP, (0.10, 0.03, 0.02), 0.35)
	wrinkle = lambda pts, r: dye(tube(h, "face_skin", [head.at(at_(x, z), -0.0006) for x, z in curve(pts, 8)], [r * math.sin(math.pi * (0.06 + 0.88 * i / 8)) for i in range(9)], n=5), CREASE)
	for sx in (-1, 1):
		eye(h, head, sx * 0.076, 1.537, 0.0370, C["iris"], CREASE, sx, -0.03 * sx, 0.2, mix(SKIN, DEEP, 0.10))
		wrinkle([(sx * 0.116, 1.546), (sx * 0.132, 1.552), (sx * 0.144, 1.562)], 0.0022)
		wrinkle([(sx * 0.118, 1.535), (sx * 0.134, 1.533), (sx * 0.146, 1.536)], 0.0022)
		wrinkle([(sx * 0.050, 1.508), (sx * 0.076, 1.498), (sx * 0.104, 1.506)], 0.0024)
		wrinkle([(sx * 0.044, 1.490), (sx * 0.060, 1.470), (sx * 0.072, 1.445)], 0.0034)
		wrinkle([(sx * 0.013, 1.556), (sx * 0.014, 1.572), (sx * 0.020, 1.586)], 0.0026)
		head.spot(h, "face_skin", at_(sx * 0.021, 1.466), 0.0085, 0.0050, 0, mix(CREASE, (0.05, 0.02, 0.015), 0.5), 0.0014, 10)
		# a brow like a gorse bush
		for k in range(8):
			x, z = 0.020 + 0.0145 * k, 1.576 + 0.0125 * math.sin(math.pi * min(1, k / 6.5)) + 0.004 * (k % 2)
			q = head.at(at_(sx * x, z), 0.004)
			d = V(sx * (0.85 + 0.03 * k), -0.35, 0.42 - 0.11 * k + 0.20 * (k % 2)).normalized()
			locks(h, [q - d * 0.008, q + d * 0.018 + V(0, -0.006, 0.004), q + d * 0.040 + V(0, 0.004 * k * 0.5, -0.002)], 0.0110, C["brow"], 7, 6, 0.75)
		e = V(sx * 0.205, 0.004, 1.500)
		o = V(sx * 0.80, -0.60, 0.06).normalized()
		dye(sphere(h, "face_skin", 1.0, e, scale=(0.030, 0.046, 0.058), rot=(0, 0, -sx * 24), seg=16, rings=11), mix(SKIN, ROSE, 0.35))
		dye(sphere(h, "face_skin", 1.0, e + o * 0.0185 + V(0, 0, 0.003), scale=(0.015, 0.027, 0.037), rot=(0, 0, -sx * 24), seg=12, rings=8), mix(DEEP, ROSE, 0.35))
	# ---- the beard: a full round one, lock over lock, and a moustache that turns up at its ends
	mass = Blob((0, -0.070, 1.415), [((0, -0.095, 1.392), (0.188, 0.152, 0.128)), ((0, -0.110, 1.345), (0.128, 0.128, 0.110))], 9.0)
	grey, white = C["hair"]
	mass.lay(h, "hair_skin", lambda q, n, d: mix(twice(grey, 0.62), grey, 0.5 + 0.8 * noise.noise(V(math.atan2(d.y, d.x) * 8, d.z * 2, 0))), 34, 24)
	for up_, n, lf, w in ((-0.42, 9, 0.004, 0.030), (-0.05, 13, 0.010, 0.031), (0.30, 15, 0.014, 0.029), (0.46, 16, 0.012, 0.025)):
		for k in range(n):
			u = (k + 0.5 + rnd(-0.15, 0.15)) / n
			a = math.radians(-90 + (u - 0.5) * 2 * (100 if up_ > 0 else 84))
			if up_ > 0.4 and abs(u - 0.5) < 0.27:
				continue                                          # not over his mouth
			d0 = V(math.cos(a), math.sin(a), up_ + 0.35 * abs(u - 0.5) * 2).normalized()
			d1 = V(math.cos(a) * 0.62, math.sin(a) * 0.80, up_ - rnd(0.95, 1.25)).normalized()
			pts = []
			for i in range(6):
				t = i / 5
				d = (d0 * (1 - t) + d1 * t + V(math.cos(a), math.sin(a), 0) * 0.20 * math.sin(math.pi * t)).normalized()
				side = V(-math.sin(a), math.cos(a), 0) * 0.007 * math.sin(t * 7 + k * 2.1)
				pts.append(mass.at(d, lf + 0.010 * math.sin(math.pi * t) + 0.012 * t ** 3) + side)
			locks(h, pts, w * rnd(0.85, 1.12), (grey, white), 8, 11, 0.50)
	lipq = [mass.at(V(x, -0.150, z - 1.415), 0.014) for x, z in ((-0.030, 1.437), (0.0, 1.431), (0.030, 1.437))]
	dye(tube(h, "face_skin", lipq, [0.004, 0.0085, 0.004], n=7), mix(SKIN, ROSE, 0.55))
	for sx in (-1, 1):
		for k in range(7):
			q = head.at(at_(sx * (0.006 + 0.004 * k), 1.462 - 0.0022 * k), 0.004)
			L = 0.146 - 0.010 * abs(k - 2)
			dz = 0.010 - 0.0105 * k
			pts = [q, q + V(sx * L * 0.34, -0.030, -0.012 + dz * 0.6), q + V(sx * L * 0.76, -0.008, -0.030 + dz), q + V(sx * L * 1.08, 0.046, -0.022 + dz * 1.1), q + V(sx * L * 1.20, 0.066, 0.002 + dz)]
			locks(h, pts, 0.0195, (grey, white), 8, 11, 0.78)
	# ---- hair curling out from under the cap
	under = lambda d: 0.95 if d.y < -0.55 else (0.95 - 1.45 * step(-0.55, 0.15, d.y))
	def scalp(d):
		k = step(under(d) - 0.08, under(d) + 0.06, d.z)
		return (head.far(d) + 0.016) * k + (head.far(d) - 0.025) * (1 - k)
	mop = Blob(head.c, [])
	mop.far = scalp
	mop.lay(h, "hair_skin", lambda q, n, d: mix(twice(grey, 0.75), twice(grey, 1.25), 0.5 + 0.9 * noise.noise(V(math.atan2(d.y, d.x) * 11, d.z * 3, 0))), 48, 26)
	hue = [(grey, white), (twice(grey, 0.8), white)]
	for k in range(44):
		a = math.radians(-24 + 228 * (k * 0.618034 % 1.0))
		d = V(math.cos(a), math.sin(a), 0)
		z = 1.595 - 0.150 * (k / 43) * (1 if d.y > -0.1 else 0.4)
		q = head.c + V(d.x, d.y, (z - 1.475) / 0.2).normalized() * (head.far(V(d.x, d.y, (z - 1.475) / 0.2).normalized()) + 0.006)
		front = max(0.0, -d.y / 0.4)
		curly(h, hue, q, V(d.x, d.y - 0.2 * front, -0.42 + 0.35 * (k % 2)), rnd(0.095, 0.150), rnd(0.0180, 0.0240), rnd(1.2, 1.8) * (1 if k % 2 else -1), 0.55, k * 1.9, 11)
	# ---- the cap, pushed back off his brow
	brow_, cc, lean = hc, hc + V(0, 0.010, 0.030), Matrix.Rotation(math.radians(-13), 3, "X")
	tip_ = lambda q: cc + lean @ ((V(q) - brow_) * 0.955)
	back_ = lambda q: tip_(q + V(0, 0.020 * max(0, (q.z - hc.z - 0.12) / 0.2), -0.030 * max(0, (q.y - hc.y) / 0.25) * step(0.12, 0.25, q.z - hc.z)))
	CP = curve([(0.214, 0.092), (0.224, 0.104), (0.226, 0.146), (0.232, 0.162), (0.268, 0.180), (0.284, 0.206), (0.268, 0.238), (0.205, 0.264), (0.110, 0.280), (0.006, 0.284)], 22)
	rows, cs = [], []
	for r, z in CP:
		row, dy = [], []
		for m in range(48):
			a = m * math.tau / 48
			seam_ = abs(math.sin(a * 4)) ** 0.35
			puff = 1.0 - 0.030 * (1 - seam_) * step(0.18, 0.24, z) + 0.012 * math.sin(a * 5 + z * 40) * step(0.17, 0.22, z)
			q = back_(hc + V(math.cos(a) * r * puff, math.sin(a) * r * puff * 1.02, z))
			row.append(q)
			k = 0.45 + 0.9 * fbm(q, 9.0) - 0.7 * (1 - seam_) * step(0.18, 0.24, z)
			dy.append(mix(mix(C["cap"], twice(C["cap"], 0.45), 0.8 - k), C["worn_cap"], 0.7 * max(0.0, fbm(q, 17.0, 4.0)) + 0.35 * step(0.22, 0.29, r) * step(0.30, 0.2, z)))
		rows.append(row)
		cs.append(dy)
	skin.lay(h, M, rows, cs, wrap=True, caps=True, out=lambda q: q - tip_(hc + V(0, 0, 0.12)))
	dye(sphere(h, M, 1.0, back_(hc + V(0, 0, 0.286)), scale=(0.022, 0.022, 0.012), seg=12, rings=8), C["worn_cap"])
	def peak(u, t, lift=0.0):
		a = math.radians(-90 + (u - 0.5) * 2 * 66)
		r = 0.218 + 0.092 * t * math.cos((u - 0.5) * math.pi * 0.90) ** 0.6
		return tip_(hc + V(math.cos(a) * r, math.sin(a) * r * 1.02, 0.112 - 0.040 * t - 0.040 * t * (abs(u - 0.5) * 2) ** 2 + 0.006 * math.sin(math.pi * t) + lift))
	for lift, sgn in ((0.010, 1), (-0.006, -1)):
		rows = [[peak(j / 20, i / 6, lift) for j in range(21)] for i in range(7)]
		skin.lay(h, M, rows, [[mix(C["cap"], C["worn_cap"], 0.25 + 0.6 * fbm(q, 12.0) + 0.35 * (i / 6) ** 3) for q in row] for i, row in enumerate(rows)], out=lambda q: V(0, 0, sgn))
	dye(tube(h, M, [peak(j / 24, 1.0, 0.002) for j in range(25)], 0.0095, n=7), C["worn_cap"])
	dye(tube(h, M, [peak(j / 24, 0.86, 0.0115) for j in range(25)], 0.0024, n=4), twice(C["cap"], 0.5))
	band = [[tip_(hc + V(math.cos(a) * r, math.sin(a) * r * 1.02, z)) for a in [j * math.tau / 40 for j in range(40)]] for z, r in ((0.112, 0.224), (0.116, 0.234), (0.158, 0.236), (0.163, 0.226))]
	skin.lay(h, "face_skin", band, [[mix(HIDE, (0.42, 0.23, 0.13), 0.10 + 0.6 * fbm(q, 16.0)) for q in row] for row in band], wrap=True, out=lambda q: V(q.x, q.y - hc.y, 0))
	rim = lambda deg, z, r=0.262: tip_(hc + V(math.cos(math.radians(deg)) * r, math.sin(math.radians(deg)) * r * 1.02, z))
	specs(h, tip_(hc + V(0, -0.262, 0.206)), (0, -0.80, 0.60), 0.086, lambda sx: [rim(-90 + sx * 48, 0.182, 0.272), rim(-90 + sx * 75, 0.160, 0.252), rim(-90 + sx * 110, 0.142, 0.242), rim(-90 + sx * 145, 0.136, 0.241), rim(-90 + sx * 180, 0.136, 0.241)])
	frame(h, rim(-90 - 62, 0.170, 0.272), (-0.90, -0.42, 0.10), (0.42, -0.90, 0.25), 0.048, 0.050, 0.0068)
	# ---- the arms
	for sd, nm in ((-1, "L"), (1, "R")):
		sh = V(sd * 0.415, 0.0, 1.085)
		part("arm_" + nm, "body", sh)
		el = sh + V(sd * 0.095, 0.015, -0.255)
		hd = el + V(sd * 0.030, -0.040, -0.265)
		def crease(k0):
			def f(q, n, t):
				w = math.sin(t * 17 + k0 + 2.2 * math.atan2(n.y, n.x) + 3 * noise.noise(q * 14))
				c = mix(NAVY, INK, 0.10 + 0.55 * step(0.1, -1.0, w) + 0.35 * fbm(q, 8.0, k0))
				return mix(c, SKY, 0.45 * step(0.1, 1.0, w) + 0.25 * n.z + 0.4 * max(0, fbm(q, 18.0, k0 + 3)))
			return f
		limb("arm_" + nm, [sh + V(-sd * 0.090, 0, 0.060), sh + V(-sd * 0.020, 0, 0.040), sh.lerp(el, 0.45) + V(sd * 0.018, 0, 0), el, el + V(sd * 0.014, -0.002, -0.070)], [0.050, 0.118, 0.130, 0.124, 0.064], crease(1.0 + sd), 22, 0.007, sd)
		# the cape's own piece over that arm, which goes where the arm goes
		ax = (el - sh).normalized()
		s_ = V(sd, 0, 0) - ax * ax.x * sd
		s_ = s_.normalized()
		u_ = V(0, 1, 0) - ax * ax.y
		u_ = u_.normalized()
		def cap_at(deg, t, lift=0.0):
			a = math.radians(deg)
			r, z = curve([(0.020, -0.128), (0.098, -0.108), (0.140, -0.050), (0.158, 0.030), (0.174, 0.115), (0.188, 0.180)], 16)[int(round(t * 16))]
			k = 0.012 * math.sin(a * 4 + 1.0 + sd) * t * t
			return sh + V(sd * 0.012, 0, 0) + s_ * math.cos(a) * (r + k + lift) + u_ * math.sin(a) * (r + k + lift) * 1.06 + ax * z
		rows = [[cap_at(d * 360 / 32, i / 16) for d in range(32)] for i in range(17)]
		skin.lay("arm_" + nm, M, rows, [[mix(mix(NAVY, INK, 0.35 + 0.7 * fbm(q, 8.0, 5.0) + 0.4 * math.sin(d * math.tau / 32 * 4 + 1.0 + sd + math.pi) * i / 16), SKY, 0.6 * max(0, fbm(q, 17.0, 2.0)) + 0.35 * max(0, math.sin(d * math.tau / 32 * 4 + 1.0 + sd)) * i / 16) for d, q in enumerate(row)] for i, row in enumerate(rows)], wrap=True, out=lambda q: (q - sh) - ax * (q - sh).dot(ax) * 0.8)
		skin.lay("arm_" + nm, M, [[cap_at(d * 360 / 32, i / 16, -0.016) for d in range(32)] for i in range(9, 17)], [[C["lining"]] * 32 for i in range(9, 17)], wrap=True, out=lambda q: -((q - sh) - ax * (q - sh).dot(ax)))
		dye(tube("arm_" + nm, M, [cap_at(d * 360 / 40, 1.0, -0.005) for d in range(41)], 0.0105, n=6), TRIM)
		dye(tube("arm_" + nm, M, [cap_at(d * 360 / 40, 0.9375, 0.0035) for d in range(41)], 0.0028, n=4), mix(TRIM, BARE, 0.5))
		for k in range(15):
			deg = (k + rnd(0.1, 0.9)) * 24
			def on_cap(x, y, deg=deg):
				t = max(0.5, min(1.0, 1.0 - y / 0.290))
				i = min(15, int(t * 16))
				f = t * 16 - i
				d = deg + sd * math.degrees(x / 0.185)
				return cap_at(d, i / 16, 0.0050).lerp(cap_at(d, (i + 1) / 16, 0.0050), f)
			worn("arm_" + nm, on_cap, 0.105 * rnd(0.6, 1.2), 0.120 * rnd(0.35, 1.1), mix(TRIM, BARE, rnd(0, 1)) if k % 6 else mix(C["moss"], TRIM, 0.3))
		part("fore_" + nm, "arm_" + nm, el)
		dn = (hd - el).normalized()
		limb("fore_" + nm, [el + V(-sd * 0.006, 0.002, 0.074), el + V(0, 0, 0.012), el.lerp(hd, 0.16), el.lerp(hd, 0.34)], [0.056, 0.116, 0.121, 0.114], crease(3.0 + sd), 22, 0.007, sd)
		ribbed("fore_" + nm, el.lerp(hd, 0.42), dn, ((-0.052, 0.100), (-0.058, 0.128), (-0.040, 0.144), (-0.004, 0.150), (0.032, 0.146), (0.052, 0.130), (0.052, 0.108), (0.034, 0.080)), 30, 0.0060, (C["wool"], C["wool_deep"]), 1.0, 0.006)
		hide_ = lambda q, n, t: mix(mix(GLOVE, twice(GLOVE, 0.55), 0.40 + 0.9 * fbm(q, 13.0)), twice(GLOVE, 1.9), 0.7 * max(0, fbm(q, 24.0, 5.0)))
		sleeve("fore_" + nm, "face_skin", [el.lerp(hd, 0.46), el.lerp(hd, 0.60), el.lerp(hd, 0.74), el.lerp(hd, 0.90), hd + V(0, -0.004, 0.012)], [0.078, 0.080, 0.074, 0.064, 0.060], hide_, 18, up=(0, -1, 0))
		q = el.lerp(hd, 0.72)
		dye(torus("fore_" + nm, "face_skin", 0.0745, 0.0125, q, rot=rot_to(dn), seg=24, segr=8), twice(HIDE, 0.8))
		button_ = q + V(sd * 0.052, -0.062, 0)
		lathe("fore_" + nm, "brass", [(0.0, 0.0), (0.0125, 0.0), (0.0130, 0.004), (0.0090, 0.0085), (0.0, 0.010)], button_, n=14, rot=rot_to(V(sd * 0.64, -0.77, 0)))
		hand("fore_" + nm, hd + V(0, -0.005, -0.020), 1.52, sd, GLOVE, twice(GLOVE, 1.15), 0.85)
		if nm == "R":
			lp = hand_lamp("fore_R", hd + V(0, -0.012, -0.075), 1.02)
			marker("lamp", tuple(lp), "fore_R")
	build_objects()
	run, _ = walk_spec(38, 66, 34, 58, 0.060, 7.0, extra_walk={"body": lambda ph: ((0, 0, abs(S(ph, 0.075, 0.25)) - 0.02), (13, S(ph, 3.0), S(ph, 7)), None), "head": lambda ph: (None, (-9 + S(ph * 2, 2.0), 0, -S(ph, 7)), None),
		"arm_R": lambda ph: (None, (34 + S(ph, 16, 0.5), 0, -8), None), "fore_R": lambda ph: (None, (46 + S(ph, 10, 0.3), 0, 0), None)})
	walk, idle = walk_spec(24, 30, 18, 14, 0.030, 4.5, extra_walk={"fore_R": lambda ph: (None, (10 + S(ph, 5, 0.5), 0, 0), None)})
	kneel = {"body": lambda ph: ((0, 0.0, -0.24), (22 + S(ph, 2), 0, 0), None), "leg_L": lambda ph: ((0, 0, -0.24), (74, 0, 0), None), "shin_L": lambda ph: (None, (-78, 0, 0), None),
		"leg_R": lambda ph: ((0, 0.02, -0.24), (-4, 0, 0), None), "shin_R": lambda ph: (None, (-84, 0, 0), None),
		"arm_L": lambda ph: (None, (28 + S(ph, 14), 0, 18), None), "fore_L": lambda ph: (None, (48 + S(ph, 22), 0, 0), None),
		"arm_R": lambda ph: (None, (34, 0, -14), None), "fore_R": lambda ph: (None, (30, 0, 0), None), "head": lambda ph: (None, (12 + S(ph, 3), 0, S(ph, 4)), None)}
	cheer = {"arm_R": lambda ph: (None, (0, -128 - S(ph * 2, 8), 0), None), "fore_R": lambda ph: (None, (12, -20, 0), None), "arm_L": lambda ph: (None, (0, 24 + S(ph, 6), 0), None), "fore_L": lambda ph: (None, (60, 0, 0), None),
		"body": lambda ph: ((0, 0, abs(S(ph, 0.07))), (-5, 0, S(ph, 4)), None), "head": lambda ph: (None, (-12, 0, S(ph, 6)), None)}
	point = {"arm_L": lambda ph: (None, (86 + S(ph, 2), 0, 14), None), "fore_L": lambda ph: (None, (4, 0, 0), None), "fore_R": lambda ph: (None, (10, 0, 0), None),
		"head": lambda ph: (None, (-2, 0, 10 + S(ph, 3)), None), "body": lambda ph: ((0, 0, S(ph, 0.005)), (0, 0, 8), None)}
	anims(limbs({"walk": (18, walk), "run": (13, run), "idle": (72, idle), "fix": (16, kneel), "cheer": (18, cheer), "point": (30, point)}), n=16)
	export(name, ao_dist=0.22, ao_k=0.55)


# ------------------------------------------------------------------ the seal
def pup():
	"""a stranded seal pup: the same shape in pale baby fur, and no scarf"""
	seal("pup")


def seal(name="seal"):
	"""after the board: a dappled coat, grey as wet slate on its back and cream in front, big brown eyes and a smile, a plaited scarf twice round its neck with a worked end, and its medal"""
	baby = name == "pup"
	reset(420)
	part("root")
	part("body", "root", (0, 0, 0.0))
	b, F = "body", "fur_skin"
	slate, smoke, cream, dark = ((0.225, 0.200, 0.235), (0.400, 0.360, 0.385), (0.830, 0.640, 0.480), (0.048, 0.038, 0.048)) if not baby else ((0.560, 0.530, 0.500), (0.720, 0.690, 0.650), (0.860, 0.800, 0.730), (0.240, 0.215, 0.210))
	kit.R.seed(420)
	body = Blob((0, 0.02, 0.36), [((0, 0.10, 0.27), (0.36, 0.46, 0.31)), ((0, -0.05, 0.42), (0.315, 0.285, 0.36)), ((0, -0.05, 0.64), (0.245, 0.225, 0.18)), ((0, 0.42, 0.13), (0.20, 0.22, 0.12))])
	def pale(n):
		"""how much of the cream shows where the skin faces n"""
		return -n.y * 1.0 - n.z * 0.42 - abs(n.x) * 0.22 - 0.26
	def coat(q, n, d):
		m = fbm(q, 5.0)
		c = mix(smoke, slate, step(-0.2, 0.9, n.z * 0.6 + n.y * 0.6 + 0.9 * m))
		c = mix(c, cream, step(-0.14, 0.30, pale(n) + 0.28 * m))
		# single hairs of it lighter and darker
		k = 1.0 + 0.30 * noise.noise(V(q.x * 60, q.y * 60, q.z * 17))
		return tuple(x * k for x in c)
	body.lay(b, F, coat, 60, 40)
	g = math.pi * (3 - math.sqrt(5))
	def dapple(p, blob, n, lo, hi, keep, near):
		for i in range(n):
			z = 1 - (i + 0.5) / n * 2
			r_ = math.sqrt(max(0, 1 - z * z))
			a = g * i + rnd(-0.25, 0.25)
			d = V(math.cos(a) * r_, math.sin(a) * r_, z + rnd(-0.03, 0.03)).normalized()
			if not keep(d, blob.at(d)):
				continue
			w = pale(blob.n(d)) if near is None else near(d)
			if w > -0.05 and (w > 0.45 or rnd(0, 1) > 0.42):
				continue
			sz = rnd(lo, hi) * (1.0 if w < -0.05 else 0.50)
			blob.spot(p, F, d, sz * rnd(0.62, 0.85), sz * rnd(0.95, 1.45), rnd(-0.5, 0.5), dark if w < -0.05 else (mix(dark, cream, 0.42)))
	if not baby:
		dapple(b, body, 300, 0.015, 0.033, lambda d, q: q.z > 0.045 and q.z < 0.62, None)
	# the hind flippers, side by side behind
	fin = lambda q, n, t: tuple(x * (1.0 + 0.35 * noise.noise(q * 24.0)) for x in mix(smoke, slate, 0.35 + 0.5 * t))
	for sx in (-1, 1):
		c = V(sx * 0.080, 0.545, 0.075)
		sleeve(b, F, [c - V(0, 0.10, -0.02), c, c + V(sx * 0.025, 0.07, -0.010)], [(0.085, 0.070), (0.072, 0.048), (0.066, 0.034)], fin, 12)
		for k in range(4):
			a = math.radians(-20 + 19 * k) * sx + sx * 0.22
			d = V(math.sin(a), math.cos(a), 0)
			L = (0.20, 0.235, 0.225, 0.19)[k]
			q = c + V(sx * 0.012, 0.045, -0.010)
			sleeve(b, F, [q, q + d * L * 0.45 + V(0, 0, 0.012), q + d * L * 0.8 + V(0, 0, 0.004), q + d * L - V(0, 0, 0.010)], [(0.030, 0.026), (0.037, 0.022), (0.032, 0.017), (0.013, 0.009)], fin, 10)
	# ---- the head
	part("head", "body", (0, -0.03, 0.70))
	h = "head"
	hc = V(0, -0.095, 0.885)
	head = Blob((0, -0.12, 0.872), [(hc, (0.258, 0.246, 0.236)), ((0, -0.232, 0.826), (0.142, 0.142, 0.098)), ((0.088, -0.165, 0.792), (0.158, 0.146, 0.124)), ((-0.088, -0.165, 0.792), (0.158, 0.146, 0.124))], 11.0)
	face = lambda d: -d.y * 1.12 - d.z * 0.80 - abs(d.x) * 0.20 - 0.24
	def fur(q, n, d):
		m = fbm(q, 6.0)
		c = mix(smoke, slate, step(-0.1, 0.9, d.z * 0.8 + 0.8 * m))
		c = mix(c, cream, step(-0.16, 0.34, face(d) + 0.22 * m))
		c = mix(c, (0.900, 0.720, 0.560) if not baby else (0.900, 0.850, 0.790), step(0.86, 0.99, -d.y) * 0.6)
		k = 1.0 + 0.26 * noise.noise(V(q.x * 60, q.y * 60, q.z * 17))
		return tuple(x * k for x in c)
	head.lay(h, F, fur, 56, 40)
	if not baby:
		dapple(h, head, 170, 0.010, 0.024, lambda d, q: q.z > 0.76 and (d.y > -0.30 or d.z > 0.72), face)
	brown = (0.230, 0.075, 0.022)
	for sx in (-1, 1):
		d = V(sx * 0.455, -0.800, 0.205).normalized()
		e, nn = head.at(d), (head.n(d) * 0.6 + V(0, -0.5, 0)).normalized()
		up = (V(0, 0, 1) - nn * nn.z).normalized()
		sd = up.cross(nn).normalized()
		R_ = rot_to(nn)
		sphere(h, "eye_dark", 1.0, e - nn * 0.012, scale=(0.051, 0.055, 0.032), rot=R_, seg=20, rings=12)
		# the brown shows at the bottom of it, where the light comes through
		dye(torus(h, F, 0.034, 0.0075, e + nn * 0.0165 - up * 0.004, rot=R_, seg=20, segr=6, arc=1.0), brown)
		sphere(h, "eye_dark", 1.0, e + nn * 0.012 - up * 0.003, scale=(0.031, 0.034, 0.014), rot=R_, seg=16, rings=8)
		sphere(h, "white", 1.0, e + nn * 0.0225 + up * 0.018 + sd * 0.014, scale=(0.0135, 0.0150, 0.006), rot=R_, seg=10, rings=6)
		sphere(h, "white", 1.0, e + nn * 0.0225 - up * 0.017 - sd * 0.013, scale=(0.0060, 0.0065, 0.004), rot=R_, seg=8, rings=5)
		# lids, and a brow of two short strokes
		lid = [e + nn * (0.004 + 0.012 * math.sin(math.pi * t)) + sd * (math.cos(math.pi * (0.98 - 0.96 * t)) * 0.060) + up * (math.sin(math.pi * (0.98 - 0.96 * t)) * 0.063) for t in [m / 9 for m in range(10)]]
		dye(tube(h, F, lid, [0.002, 0.004, 0.0055, 0.0065, 0.007, 0.007, 0.0065, 0.0055, 0.004, 0.002], n=6), dark)
		for k, (x, z) in enumerate(((0.30, 0.52), (0.38, 0.50))):
			q = V(sx * x, -0.80, z)
			dye(tube(h, F, [head.at(q, 0.003), head.at(q + V(sx * 0.03, 0, 0.07), 0.004), head.at(q + V(sx * 0.055, 0, 0.12), 0.002)], [0.002, 0.0055, 0.002], n=5), dark)
	# its eyelids, which are only there while it sleeps
	part("lids", "head", (0, -0.25, 0.94))
	for sx in (-1, 1):
		d = V(sx * 0.455, -0.800, 0.205).normalized()
		e, nn = head.at(d), (head.n(d) * 0.6 + V(0, -0.5, 0)).normalized()
		up = (V(0, 0, 1) - nn * nn.z).normalized()
		sd = up.cross(nn).normalized()
		dye(sphere("lids", F, 1.0, e - nn * 0.010, scale=(0.060, 0.064, 0.044), rot=rot_to(nn), seg=20, rings=12), mix(smoke, cream, 0.62))
		shut = [e + nn * (0.031 - 0.016 * (x / 0.05) ** 2) + sd * x + up * (-0.012 - 0.018 * (1 - (x / 0.052) ** 2)) for x in [-0.050 + 0.0111 * k for k in range(10)]]
		dye(tube("lids", F, shut, [0.002, 0.004, 0.0052, 0.006, 0.0064, 0.0064, 0.006, 0.0052, 0.004, 0.002], n=6), dark)
	nose = head.at((0, -1, -0.075))
	sphere(h, "eye_dark", 1.0, nose + V(0, -0.004, 0.006), scale=(0.038, 0.022, 0.023), seg=16, rings=10)
	sphere(h, "white", 1.0, nose + V(0.010, -0.022, 0.019), scale=(0.010, 0.004, 0.004), seg=8, rings=5)
	lip = (0.095, 0.034, 0.030)
	dye(tube(h, F, [head.at((0, -1, z), 0.002) for z in (-0.145, -0.205, -0.262)], [0.003, 0.0042, 0.0046], n=5), lip)
	for sx in (-1, 1):
		m_ = curve([(0.0, -0.262), (0.085, -0.335), (0.200, -0.345), (0.310, -0.285), (0.385, -0.190), (0.405, -0.135)], 14)
		dye(tube(h, F, [head.at((sx * x, -1, z), 0.002) for x, z in m_], [0.0046] * 11 + [0.0042, 0.0036, 0.0028, 0.0015], n=5), lip)
		for k in range(8):
			# the freckles its whiskers grow out of
			x, z = 0.13 + 0.062 * (k % 3) + 0.02 * (k // 3), -0.115 - 0.058 * (k // 3)
			q = head.at((sx * x, -1, z), 0.001)
			dye(sphere(h, F, 0.0042, q, seg=6, rings=4), dark)
			if k in (0, 2, 4, 5, 7):
				L = 0.145 + 0.025 * (k % 3)
				o = V(sx * 1.0, -0.42 + 0.10 * (k % 2), -0.10 - 0.06 * (k // 2)).normalized()
				tube(h, "white", bez(q, q + o * L * 0.55 + V(0, 0, 0.018), q + o * L - V(0, 0, 0.045 + 0.010 * k), 6), [0.0030, 0.0027, 0.0023, 0.0019, 0.0014, 0.0009, 0.0004], n=4)
	ARM = [(0.055, 0.050), (0.096, 0.088), (0.108, 0.098), (0.104, 0.094), (0.093, 0.083), (0.080, 0.070), (0.064, 0.056), (0.040, 0.034)]
	# ---- the front flippers: an arm, a wrist and five toes grown together
	for sd_, nm in ((-1, "fl_L"), (1, "fl_R")):
		sh = V(sd_ * 0.265, -0.115, 0.395)
		part(nm, "body", sh)
		m = V(sh.x + sd_ * 0.085, sh.y - 0.050, 0.075)
		arm = lambda q, n, t: tuple(x * (1.0 + 0.30 * noise.noise(V(q.x * 50, q.y * 50, q.z * 16))) for x in mix(mix(smoke, slate, 0.30 + 0.5 * t + 0.5 * fbm(q, 6.0)), cream, 0.0))
		line = bez(sh + V(-sd_ * 0.060, 0.015, 0.075), sh + V(sd_ * 0.085, -0.010, -0.110), m + V(0, 0, 0.020), 7)
		sleeve(nm, F, line, ARM, arm, 16, up=(0, -1, 0.2))
		sleeve(nm, F, [m + V(0, 0.030, 0.012), m + V(sd_ * 0.004, -0.030, -0.018), m + V(sd_ * 0.014, -0.085, -0.036)], [(0.066, 0.052), (0.090, 0.050), (0.088, 0.028)], arm, 14)
		for k in range(5):
			a = math.radians(-40 + 20 * k)
			d = V(math.sin(a) + sd_ * 0.18, -math.cos(a), 0).normalized()
			q = V(m.x + sd_ * 0.004, m.y - 0.020, 0.052)
			L = (0.135, 0.165, 0.178, 0.165, 0.130)[k]
			sleeve(nm, F, [q, q + d * L * 0.45 - V(0, 0, 0.010), q + d * L * 0.80 - V(0, 0, 0.026), q + d * L - V(0, 0, 0.044)], [(0.027, 0.027), (0.031, 0.026), (0.027, 0.020), (0.012, 0.010)], fin, 10)
		if not baby:
			for k in range(13):
				t = 0.12 + 0.58 * (k / 12)
				q = line[min(7, int(t * 7))].lerp(line[min(7, int(t * 7) + 1)], t * 7 - int(t * 7))
				a = rnd(-1.1, 1.1)
				o = V(sd_ * math.cos(a), -math.sin(a), 0.0)
				w_, h_ = ARM[int(t * 7)][0] * (1 - t * 7 % 1) + ARM[int(t * 7) + 1][0] * (t * 7 % 1), ARM[int(t * 7)][1] * (1 - t * 7 % 1) + ARM[int(t * 7) + 1][1] * (t * 7 % 1)
				r = math.hypot(w_ * o.x, h_ * o.y)
				sz = rnd(0.011, 0.022)
				u_ = V(0, 0, 1)
				s_ = u_.cross(o).normalized()
				skin.decal(nm, [([(math.cos(w * math.tau / 9) * sz * 0.7, math.sin(w * math.tau / 9) * sz * 1.3) for w in range(9)], dark)], lambda x, y: q + (o + s_ * (x / r)).normalized() * (r + 0.0025) + u_ * y, mat=F, cuts=0)
	if baby:
		return finish_seal(name)
	# ---- the scarf: a flat plait, twice round
	rose = [(0.500, 0.215, 0.155), (0.570, 0.262, 0.190), (0.430, 0.175, 0.128)]
	def plait(p, path, side, out, n, w, r, seg=7):
		"""three strands over and under along path. side(t), out(t): across it and away from what it lies on"""
		for st in range(3):
			pts = []
			for i in range(len(path)):
				t = i / (len(path) - 1)
				m = t * n * math.tau + st * math.tau / 3
				pts.append(V(path[i]) + side(t) * w * math.sin(m) + out(t) * w * 0.52 * math.sin(2 * m))
			dye(tube(p, "knit_red", pts, r, n=seg), rose[st])
	for k, (rx, ry, z, n) in enumerate(((0.300, 0.282, 0.628, 11), (0.276, 0.258, 0.712, 10))):
		ring = [V(math.cos(t * math.tau) * rx, -0.047 + math.sin(t * math.tau) * ry, z + 0.014 * math.sin(t * math.tau + k * 2)) for t in [i / 132 for i in range(133)]]
		plait(b, ring, lambda t: V(0, 0, 1), lambda t: V(math.cos(t * math.tau), math.sin(t * math.tau), 0), n, 0.038, 0.0275)
	# one end blown back over its shoulder, bound and fringed
	e0 = V(-0.250, 0.080, 0.655)
	back = [e0, e0 + V(-0.060, 0.050, 0.030), e0 + V(-0.120, 0.110, 0.030), e0 + V(-0.170, 0.170, 0.000), e0 + V(-0.200, 0.215, -0.045)]
	line = [V(*q) for q in curve([tuple(q) for q in back], 26)]
	plait(b, line, lambda t: V(0, 0.3, 1).normalized(), lambda t: V(-0.75, -0.65, 0), 3, 0.032, 0.0245)
	dn = (line[-1] - line[-3]).normalized()
	for k in range(3):
		dye(torus(b, "knit_red", 0.034, 0.011, line[-1] + dn * (0.010 + 0.015 * k), rot=rot_to(dn), seg=14, segr=6), (0.560, 0.330, 0.090))
	for k in range(9):
		a = k * math.tau / 9
		o = V(math.cos(a), 0.4 * math.sin(a), math.sin(a)) * 0.022
		q = line[-1] + dn * 0.045
		dye(tube(b, "knit_red", [q + o * 0.7, q + dn * 0.050 + o * 1.6, q + dn * 0.100 + o * 1.9 - V(0, 0, 0.016)], [0.013, 0.012, 0.004], n=6), rose[k % 3])
	# the other one hangs in front: ribbed red wool, a sea-green band with a wave in it, a gold edge and three tassels
	wide, long = 0.135, 0.265
	def end_at(u, v, lift=0.0):
		x, z = -0.150 + (u - 0.5) * wide * (1.0 + 0.10 * v) - 0.030 * v, 0.612 - long * v
		q = body.front(x, z)
		nn = body.n(q - body.c)
		return q + nn * (0.034 + 0.012 * math.sin(math.pi * v) + lift + 0.004 * math.sin(u * 9))
	teal, gold = (0.045, 0.190, 0.205), (0.600, 0.370, 0.120)
	def wool(i, j):
		v, u = (i + 0.5) / 26, (j + 0.5) / 14
		if v < 0.50:
			c = rose[(i + abs(j - 7)) % 3]                 # a chevron
		elif v < 0.90:
			c = teal
		else:
			c = gold
		return tuple(x * (1.0 + 0.14 * ((i + j) % 2)) for x in c)
	sheet_ = [[end_at(j / 14, i / 26) for j in range(15)] for i in range(27)]
	nn_ = body.n(sheet_[13][7] - body.c)
	skin.lay(b, "knit_red", sheet_, crisp=wool, out=lambda q: nn_)
	skin.lay(b, "knit_red", [[q - nn_ * 0.012 for q in row] for row in sheet_], crisp=lambda i, j: tuple(x * 0.6 for x in rose[2]), out=lambda q: -nn_)
	rim_ = [end_at(0, i / 26, -0.006) for i in range(27)], [end_at(1, i / 26, -0.006) for i in range(27)]
	for e_ in rim_:
		dye(tube(b, "knit_red", e_, 0.009, n=6), rose[0])
	for k in range(2):
		dye(tube(b, "knit_red", [end_at(u / 12, 0.905 + 0.075 * k, 0.004) for u in range(13)], 0.0085, n=6), gold)
	wv = curve([(0.04, 0.74), (0.18, 0.62), (0.34, 0.62), (0.44, 0.72), (0.36, 0.80), (0.27, 0.74)], 16), curve([(0.36, 0.80), (0.52, 0.80), (0.64, 0.66), (0.80, 0.60), (0.92, 0.70), (0.84, 0.79), (0.76, 0.74)], 18)
	for w_ in wv:
		dye(tube(b, "knit_red", [end_at(u, v, 0.005) for u, v in w_], 0.0062, n=5), (0.780, 0.640, 0.420))
	for k in range(3):
		q = end_at(0.16 + 0.34 * k, 1.0, 0.0)
		dye(sphere(b, "knit_red", 0.0165, q - V(0, 0, 0.010), seg=10, rings=7), rose[1])
		dye(torus(b, "knit_red", 0.0125, 0.005, q - V(0, 0, 0.026), seg=10, segr=5), gold)
		for m in range(6):
			o = V(math.cos(m * math.tau / 6), math.sin(m * math.tau / 6) * 0.7, 0) * 0.010
			dye(tube(b, "knit_red", [q - V(0, 0, 0.026) + o * 0.6, q - V(0, 0, 0.052) + o * 1.5, q - V(0, 0, 0.082) + o * 1.6], [0.007, 0.008, 0.003], n=5), rose[m % 3])
	# ---- the medal, on a thick loop
	mq = body.front(0.0, 0.500)
	md = mq + V(0, -0.040, 0.010)
	lean_ = body.n(mq - body.c)
	R_ = rot_to((lean_ + V(0, -0.8, 0)).normalized())
	ax = (lean_ + V(0, -0.8, 0)).normalized()
	upm = (V(0, 0, 1) - ax * ax.z).normalized()
	lathe(b, "brass", [(0.0, -0.010), (0.074, -0.010), (0.084, -0.004), (0.084, 0.008), (0.076, 0.015), (0.068, 0.013), (0.064, 0.005), (0.0, 0.005)], md, n=32, rot=R_)
	for k in range(24):
		a = k * math.tau / 24
		sphere(b, "brass_old", 0.0048, md + (upm * math.cos(a) + V(1, 0, 0) * math.sin(a)) * 0.076 + ax * 0.0145, seg=6, rings=4)
	on = lambda x, y: md + V(1, 0, 0) * x + upm * y + ax * 0.009
	tube(b, "brass", [on(0, 0.034), on(0, -0.040)], [0.0075, 0.0085], n=7)
	tube(b, "brass", [on(-0.024, 0.020), on(0.024, 0.020)], 0.0068, n=7)
	torus(b, "brass", 0.0095, 0.0045, on(0, 0.044), rot=R_, seg=12, segr=5)
	tube(b, "brass", [on(x, y) for x, y in ((-0.045, -0.004), (-0.038, -0.026), (-0.020, -0.042), (0, -0.046), (0.020, -0.042), (0.038, -0.026), (0.045, -0.004))], [0.002, 0.007, 0.0085, 0.009, 0.0085, 0.007, 0.002], n=7)
	for sx in (-1, 1):
		slab(b, "brass", [on(sx * 0.052, -0.022), on(sx * 0.044, -0.006), on(sx * 0.030, -0.010)], ax, [0.004, 0.020, 0.004], 0.006)
	torus(b, "brass", 0.021, 0.0080, md + upm * 0.098, rot=(0, 90, 0), seg=16, segr=7)
	torus(b, "brass", 0.034, 0.0110, md + upm * 0.098 + V(0, 0.016, 0.040), rot=(12, 90, 0), seg=18, segr=7)
	finish_seal(name)


def finish_seal(name):
	build_objects()
	walk = {"body": lambda ph: ((0, S(ph, 0.02), abs(S(ph, 0.085))), (S(ph * 2, 7, 0.1), S(ph, 4), S(ph, 7)), (1 + abs(C(ph, 0.03)), 1 + abs(C(ph, 0.05)), 1 - abs(C(ph, 0.06)))),
		"fl_L": lambda ph: (None, (S(ph, 30), 0, -S(ph, 10)), None), "fl_R": lambda ph: (None, (-S(ph, 30), 0, -S(ph, 10)), None),
		"head": lambda ph: (None, (-S(ph * 2, 7, 0.05), 0, -S(ph, 5)), None)}
	idle = {"body": lambda ph: (None, None, (1 + S(ph, 0.010), 1 + S(ph, 0.012), 1 + S(ph, 0.018))), "head": lambda ph: (None, (S(ph * 2, 3), S(ph, 7, 0.1), S(ph, 14, 0.25)), None),
		"fl_L": lambda ph: (None, (0, S(ph, 3), 0), None), "fl_R": lambda ph: (None, (0, -S(ph, 3), 0), None)}
	cheer = {"fl_L": lambda ph: (None, (0, 74 + S(ph * 2, 26), 0), None), "fl_R": lambda ph: (None, (0, -74 - S(ph * 2, 26), 0), None),
		"body": lambda ph: ((0, 0, abs(S(ph, 0.13))), (-6, 0, S(ph, 6)), None), "head": lambda ph: (None, (-14, S(ph, 6), 0), None)}
	sleep = {"body": lambda ph: ((0, 0.10, 0.02), (52, 0, 0), (1 + S(ph, 0.02), 1, 1 + S(ph, 0.03))), "head": lambda ph: ((0, 0, -0.02), (-34, 0, 14), None),
		"fl_L": lambda ph: (None, (-40, 0, 0), None), "fl_R": lambda ph: (None, (-40, 0, 0), None)}
	swim = {"body": lambda ph: ((0, 0.12, -0.16 + S(ph, 0.035)), (48 + S(ph, 5), 0, S(ph, 7)), None), "head": lambda ph: (None, (-42 - S(ph, 4), 0, 0), None),
		"fl_L": lambda ph: (None, (S(ph, 34) - 20, 0, 0), None), "fl_R": lambda ph: (None, (-S(ph, 34) - 20, 0, 0), None)}
	for a in (walk, idle, cheer, swim):
		a["lids"] = lambda ph: (None, None, (0.001, 0.001, 0.001))
	sleep["lids"] = lambda ph: (None, None, (1, 1, 1))
	anims({"walk": (16, walk), "idle": (60, idle), "cheer": (16, cheer), "sleep": (72, sleep), "swim": (28, swim)}, n=14)
	export(name, ao_dist=0.22, ao_k=0.5)


ALL = {"keeper": keeper, "osk": osk, "girl": girl, "seal": seal, "pup": pup}
if __name__ == "__main__":
	which = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["all"]
	for k, fn in ALL.items():
		if "all" in which or k in which:
			fn()
