"""Building blocks for creatures: cracked armour plates over a dome, bent planks, armoured legs, stepped horns, pincers, barnacles, weed."""
from kit import *
import kit


def V(*a):
	return Vector(a[0]) if len(a) == 1 else Vector(a)


def bend(a, b, up, n=6):
	"""points from a to b bowing out by the vector up in the middle"""
	a, b, up = V(a), V(b), V(up)
	return [a.lerp(b, i / n) + up * math.sin(math.pi * i / n) for i in range(n + 1)]


def bez(a, b, c, n=8):
	a, b, c = V(a), V(b), V(c)
	return [a * (1 - t) ** 2 + b * 2 * t * (1 - t) + c * t * t for t in [i / n for i in range(n + 1)]]


def rot_to(d):
	return tuple(math.degrees(a) for a in V(d).normalized().to_track_quat('Z', 'Y').to_euler())


class Dome:
	"""an egg shape: points and outward directions on it"""
	def __init__(self, c, r):
		self.c, self.r = V(c), V(r)

	def d(self, v, k=1.0):
		v = V(v)
		q = math.sqrt((v.x / self.r.x) ** 2 + (v.y / self.r.y) ** 2 + (v.z / self.r.z) ** 2)
		return self.c + v / q * k

	def u(self, v, k=1.0):
		"""from a direction on a plain ball"""
		v = V(v).normalized()
		return self.c + V(v.x * self.r.x, v.y * self.r.y, v.z * self.r.z) * k

	def n(self, p):
		q = V(p) - self.c
		return V(q.x / self.r.x ** 2, q.y / self.r.y ** 2, q.z / self.r.z ** 2).normalized()

	def top(self, x, y, lift=0.0):
		q = (x / self.r.x) ** 2 + (y / self.r.y) ** 2
		z = self.r.z * math.sqrt(1 - q) if q < 0.93 else self.r.z * (0.265 - (q - 0.93) * 0.9)
		nn = V(x / self.r.x ** 2, y / self.r.y ** 2, max(z, 0.12 * self.r.z) / self.r.z ** 2).normalized()
		return self.c + V(x, y, z) + nn * lift, nn


def slab(p, mat, pts, nrm, w, th, jag=0.0, tint=None):
	"""a plank or metal strip following points, face up along nrm (one or one per point), with worn edges and broken ends"""
	pts = [V(q) for q in pts]
	m = len(pts)
	nl = nrm if isinstance(nrm, list) else [V(nrm)] * m
	ws = w if isinstance(w, (list, tuple)) else [w] * m
	bm = bmesh.new()
	el = bm.faces.layers.int.new("edge")
	rows = []
	for i in range(m):
		t = (pts[min(i + 1, m - 1)] - pts[max(i - 1, 0)]).normalized()
		n = (V(nl[i]) - t * V(nl[i]).dot(t)).normalized()
		s = t.cross(n)
		h = ws[i] / 2
		c = min(h * 0.35, th * 0.4)
		row = []
		for u, v in ((-h, 0), (-h, th * 0.6), (-h + c, th), (h - c, th), (h, th * 0.6), (h, 0)):
			q = pts[i] + s * u + n * v
			if jag > 0 and i in (0, m - 1):
				q += t * rnd(-jag, jag * 0.3) * (1 if i else -1)
			row.append(bm.verts.new(q))
		rows.append(row)
	for i in range(m - 1):
		for j in range(6):
			k = (j + 1) % 6
			f = bm.faces.new((rows[i][j], rows[i][k], rows[i + 1][k], rows[i + 1][j]))
			if j in (1, 3):
				f[el] = 1
	bm.faces.new(rows[0])
	bm.faces.new(list(reversed(rows[-1])))
	bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
	return kit._put(p, bm, mat, (0, 0, 0), (0, 0, 0), tint, False)


def cracked(p, dome, seeds, mats, thick=0.1, gap=0.025, sub=3, keep=None, rough=0.03, warp=0.25, smooth=True):
	"""armour: the dome broken into uneven plates with worn edges. seeds = a number or a list of directions;
	mats = [(material, share)]; keep(dir) says which part of the ball to cover. Returns the plates' middles."""
	src = bmesh.new()
	bmesh.ops.create_icosphere(src, subdivisions=sub, radius=1.0)
	if isinstance(seeds, int):
		g = math.pi * (3 - math.sqrt(5))
		k0 = rnd(0, 6)
		ss = []
		for i in range(seeds):
			z = 1 - (i + 0.5) / seeds * 2
			r_ = math.sqrt(1 - z * z)
			ss.append(V(math.cos(g * i + k0) * r_ + rnd(-0.12, 0.12), math.sin(g * i + k0) * r_ + rnd(-0.12, 0.12), z + rnd(-0.1, 0.1)).normalized())
	else:
		ss = [V(s).normalized() for s in seeds]
	off = V(rnd(0, 50), rnd(0, 50), rnd(0, 50))
	groups = {}
	for f in src.faces:
		c = f.calc_center_median().normalized()
		if keep and not keep(c):
			continue
		q = (c + noise.noise_vector(c * 3.0 + off) * warp * 0.5).normalized()
		i = max(range(len(ss)), key=lambda k: ss[k].dot(q))
		groups.setdefault(i, []).append(f)
	total = sum(w for _, w in mats)
	mids = []
	size = min(dome.r)
	for i, faces in groups.items():
		if len(faces) < 3:
			continue
		pick, mat = rnd(0, total), mats[-1][0]
		for m, w in mats:
			if pick < w:
				mat = m
				break
			pick -= w
		mid = V(0, 0, 0)
		for f in faces:
			mid += f.calc_center_median()
		mid.normalize()
		hi = 1.0 + rnd(-rough, rough) / size
		tilt = V(rnd(-1, 1), rnd(-1, 1), rnd(-1, 1)) * rough / size
		fs = set(faces)
		rim = set()
		for f in faces:
			for e in f.edges:
				if sum(1 for g_ in e.link_faces if g_ in fs) == 1:
					rim |= set(e.verts)
		bm = bmesh.new()
		el = bm.faces.layers.int.new("edge")
		top, low, foot = {}, {}, {}
		def pos(v, inset, k):
			d = v.co.normalized()
			if inset:
				d = (d + (mid - d * d.dot(mid)).normalized() * inset / size).normalized()
			return dome.u(d, k * (1.0 + (d - mid).dot(tilt)))
		for f in faces:
			for v in f.verts:
				if v not in top:
					top[v] = bm.verts.new(pos(v, gap + thick * 0.3 if v in rim else 0, hi))
				if v in rim and v not in low:
					low[v] = bm.verts.new(pos(v, gap * 0.8, hi - thick * 0.35 / size))
					foot[v] = bm.verts.new(pos(v, gap * 0.8, hi - thick / size))
		for f in faces:
			nf = bm.faces.new([top[v] for v in f.verts])
			for e in f.edges:
				if sum(1 for g_ in e.link_faces if g_ in fs) == 1:
					a, b = e.verts
					q1 = bm.faces.new((top[a], top[b], low[b], low[a]))
					q1[el] = 1
					bm.faces.new((low[a], low[b], foot[b], foot[a]))
		bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
		# plates are open underneath, so check they face out
		big = max((f for f in bm.faces if len(f.verts) == 3), key=lambda f: f.calc_area())
		wrong = big.normal.dot(dome.n(big.calc_center_median())) < 0
		if os.environ.get("TL_FLIPS"):
			was = max(bm.faces, key=lambda f: f.calc_area())
			if (was.normal.dot(dome.n(was.calc_center_median())) < 0) != wrong:
				print("INSIDE OUT", mat, len(faces))
		if wrong:
			bmesh.ops.reverse_faces(bm, faces=bm.faces)
		kit._put(p, bm, mat, (0, 0, 0), (0, 0, 0), rnd(0.78, 1.18), False)
		if smooth:
			for f in bm.faces:
				f.smooth = f[el] == 0 and len(f.verts) == 3
		mids.append(dome.u(mid, hi))
	src.free()
	return mids


def scale_plate(p, dome, a0, a1, q0, q1, lift, mat, rim=None, rim_r=0.03, jag=0.04, nu=7, nv=4, tint=None, th=0.06):
	"""one overlapping plate of a layered shell: from height q0 down to q1 (0 = crown, 1 = edge), standing off by lift at its lower lip"""
	bm = bmesh.new()
	el = bm.faces.layers.int.new("edge")
	A, B = [], []
	lip = []
	for j in range(nv + 1):
		ra, rb = [], []
		for i in range(nu + 1):
			u, v = i / nu, j / nv
			a = math.radians(a0 + (a1 - a0) * u)
			q = q0 + (q1 - q0) * v
			if j == nv:
				q += rnd(-jag, jag) * 0.6 - jag * 1.4 * abs(u - 0.5)
			d = V(math.cos(a) * math.sin(q * math.pi / 2), math.sin(a) * math.sin(q * math.pi / 2), math.cos(q * math.pi / 2))
			c = dome.u(d)
			n = dome.n(c)
			o = lift * v ** 1.5
			ra.append(bm.verts.new(c + n * (o + th)))
			rb.append(bm.verts.new(c + n * o))
			if j == nv:
				lip.append(c + n * (o + th * 0.5))
		A.append(ra)
		B.append(rb)
	for j in range(nv):
		for i in range(nu):
			bm.faces.new((A[j][i], A[j + 1][i], A[j + 1][i + 1], A[j][i + 1]))
			bm.faces.new((B[j][i], B[j][i + 1], B[j + 1][i + 1], B[j + 1][i]))
	for i in range(nu):
		bm.faces.new((A[nv][i], B[nv][i], B[nv][i + 1], A[nv][i + 1]))[el] = 1
	for j in range(nv):
		bm.faces.new((A[j][0], B[j][0], B[j + 1][0], A[j + 1][0]))[el] = 1
		bm.faces.new((A[j][nu], A[j + 1][nu], B[j + 1][nu], B[j][nu]))[el] = 1
	bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
	kit._put(p, bm, mat, (0, 0, 0), (0, 0, 0), rnd(0.8, 1.15) if tint is None else tint, True)
	if rim:
		tube(p, rim, lip, rim_r, n=5)
	return lip


def horn(p, a, d, L, r, n=7):
	"""a thick stepped spike: rust collar, brown horn, pale point"""
	a, d = V(a), V(d).normalized()
	rt = rot_to(d)
	lathe(p, "shell_rust", [(r * 1.35, -r * 0.6), (r * 1.4, r * 0.15), (r * 1.05, r * 0.5), (r * 0.9, r * 0.5)], a, n=n, rot=rt, smooth=False)
	lathe(p, "horn", [(r * 1.0, r * 0.2), (r * 0.98, L * 0.3), (r * 0.80, L * 0.33), (r * 0.72, L * 0.55)], a, n=n, rot=rt, smooth=False)
	lathe(p, "spike", [(r * 0.62, L * 0.5), (r * 0.60, L * 0.58), (r * 0.30, L * 0.82), (0.0, L)], a, n=n, rot=rt, smooth=False)


def barn(p, a, d, s, n=8):
	"""a barnacle: a fluted cone with a dark mouth"""
	with aside(5):
		d = V(d) + V(rnd(-0.25, 0.25), rnd(-0.25, 0.25), rnd(-0.1, 0.25))
		a0, t, ribs = rnd(0, 6), rnd(0.86, 1.12), 8 if s > 0.07 else 6
		fluted(p, "barnacle", a, d, s * 0.80, s, ribs, a0, t, ((-0.20, 1.00, 0.08), (0.32, 0.90, 0.11), (0.74, 0.74, 0.10), (1.00, 0.61, 0.08), (0.93, 0.46, 0.02)))
		fluted(p, "barnacle_in", a, d, s * 0.80, s, ribs, a0, 1.0, ((0.94, 0.47, 0.02), (0.50, 0.02, 0.0)))


def barn_patch(p, dome, d, count, s, spread):
	"""a tight cluster of barnacles on the dome round the direction d, biggest in the middle"""
	d = V(d).normalized()
	t = d.cross(V(0, 0, 1) if abs(d.z) < 0.9 else V(1, 0, 0)).normalized()
	b = d.cross(t)
	g = math.pi * (3 - math.sqrt(5))
	for i in range(count):
		q = spread * math.sqrt(i / max(1, count - 1)) if count > 1 else 0
		dd = d + (t * math.cos(g * i) + b * math.sin(g * i)) * q
		c = dome.u(dd)
		barn(p, c, dome.n(c), s * (1.25 - 0.6 * i / count) * rnd(0.85, 1.1))


def leaf(p, mat, pts, w, side, twist=0.0, tint=None):
	"""a flat ragged ribbon seen from both sides: weed, cloth, ghostly tails. w = widest width"""
	pts = [V(q) for q in pts]
	m = len(pts)
	side = V(side).normalized()
	bm = bmesh.new()
	rows = []
	for i, q in enumerate(pts):
		t = i / (m - 1)
		k = w * 0.5 * (0.35 + 1.3 * math.sin(min(1.0, t * 1.15 + 0.12) * math.pi * 0.93)) if t < 0.99 else w * 0.03
		d = (pts[min(i + 1, m - 1)] - pts[max(i - 1, 0)]).normalized()
		s = (side - d * side.dot(d)).normalized()
		if twist:
			s = Matrix.Rotation(twist * t, 3, d) @ s
		nn = d.cross(s)
		wig = (0.85 if i % 2 else 1.1)
		rows.append([bm.verts.new(q - s * k * wig), bm.verts.new(q + nn * k * 0.25), bm.verts.new(q + s * k * (1.95 - wig))])
	faces = []
	for i in range(m - 1):
		for j in range(2):
			faces.append(bm.faces.new((rows[i][j], rows[i][j + 1], rows[i + 1][j + 1], rows[i + 1][j])))
	if mat.startswith(("leaf", "petal")):
		# the plant shader lights both sides of one sheet, facing out of the clump
		bm.normal_update()
		if sum((f.normal.z - f.normal.y * 0.8) * f.calc_area() for f in faces) < 0:
			bmesh.ops.reverse_faces(bm, faces=faces)
	else:
		dup = bmesh.ops.duplicate(bm, geom=faces + list({v for f in faces for v in f.verts}) + list({e for f in faces for e in f.edges}))
		bmesh.ops.reverse_faces(bm, faces=[g_ for g_ in dup["geom"] if isinstance(g_, bmesh.types.BMFace)])
	return kit._put(p, bm, mat, (0, 0, 0), (0, 0, 0), tint, True)


def frond(p, pts, w, up=(0, 0, 1), seed=0.0, col=None, gold=(0.520, 0.400, 0.070)):
	"""one blade of kelp lying along pts: ruffled at both edges, a pale rib down the middle, going gold towards its end"""
	import skin
	col = col or kit.PAL["kelp"][0]
	m = 14
	line = [V(q) for q in skin.curve([tuple(q) for q in pts], m)]
	rows, cs = [], []
	for i, q in enumerate(line):
		t = i / m
		f = (line[min(m, i + 1)] - line[max(0, i - 1)]).normalized()
		u_ = (V(up) - f * V(up).dot(f)).normalized()
		s_ = f.cross(u_)
		h = w * 0.5 * (0.22 + 0.78 * math.sin(math.pi * min(1.0, 0.10 + 0.88 * t ** 0.8)) ** 0.7) * (1.0 - 0.35 * t) if i < m else w * 0.02
		row, dy = [], []
		for v in (-1.0, -0.55, 0.0, 0.55, 1.0):
			row.append(q + s_ * h * v * (1 + 0.15 * math.sin(i * 2.3 + seed + v * 2)) + u_ * (h * 0.42 * abs(v) ** 1.6 * math.sin(t * 24 + seed + v * 1.5) + h * 0.22 * (1 - abs(v))))
			c = skin.mix(col, gold, skin.step(0.30, 1.05, t + 0.12 * math.sin(seed + v * 3)))
			dy.append(tuple(x * (1.32 if v == 0 else 1.05 - 0.22 * abs(v)) for x in c))
		rows.append(row)
		cs.append(dy)
	for sg in (1, -1):
		skin.lay(p, "kelp", rows if sg > 0 else [[q - V(up) * 0.003 for q in r] for r in rows], cs if sg > 0 else [[tuple(x * 0.6 for x in c) for c in r] for r in cs], out=lambda q, sg=sg: V(up) * sg)


def weed(p, a, L=0.45, n=3, out=(0, 0, 0), w=0.1):
	"""a bunch of kelp hanging from a: long blades, ruffled at the edges, going gold towards the end"""
	import skin
	a, out = V(a), V(out)
	olive = kit.PAL["kelp"][0]
	for k in range(n):
		with aside(10):
			l = L * rnd(0.65, 1.1)
			dx, dy = rnd(-0.18, 0.18) * L * 1.5, rnd(-0.18, 0.18) * L * 1.5
			o, ph, ww, t0 = out * rnd(0.6, 1.2), rnd(0, 6), w * rnd(0.9, 1.35), rnd(0.75, 1.25)
			m = 11
			pts = [a + V(dx * t + o.x * t + math.sin(t * 5 + ph) * 0.05 * L, dy * t + o.y * t, 0.10 * L * math.sin(t * 3) - l * t * t * 0.55 - l * t * 0.45 + o.z * t) for t in [i / m for i in range(m + 1)]]
			side, turn = V(rnd(-1, 1), rnd(-1, 1), 0.2).normalized(), rnd(-1.5, 1.5)
			rows, cs = [], []
			for i, q in enumerate(pts):
				t = i / m
				f = (pts[min(m, i + 1)] - pts[max(0, i - 1)]).normalized()
				s_ = Matrix.Rotation(turn * t, 3, f) @ (side - f * side.dot(f)).normalized()
				u_ = f.cross(s_)
				h = ww * 0.62 * (0.16 + 0.84 * math.sin(math.pi * min(1.0, 0.10 + 0.86 * t ** 0.85)) ** 0.7) * (1.0 - 0.45 * t) if i < m else ww * 0.02
				row, dy_ = [], []
				for v in (-1.0, -0.5, 0.0, 0.5, 1.0):
					row.append(q + s_ * h * v * (1 + 0.14 * math.sin(i * 2.1 + ph + v)) + u_ * h * (0.30 * abs(v) ** 1.5 * math.sin(t * 19 + ph + v * 1.3) - 0.16 * (1 - abs(v))))
					c = skin.mix(olive, (0.520, 0.400, 0.070), skin.step(0.25, 1.05, t + 0.12 * math.sin(ph + v * 3)))
					dy_.append(tuple(x * t0 * (1.18 if v == 0 else 1.0 - 0.18 * abs(v)) for x in c))
				rows.append(row)
				cs.append(dy_)
			nn = (pts[6] - pts[4]).cross(rows[5][4] - rows[5][0])
			skin.lay(p, "kelp", rows, cs, out=lambda q: nn)
			skin.lay(p, "kelp", rows, [[tuple(x * 0.8 for x in c) for c in r] for r in cs], out=lambda q: -nn)


def coral_fan(p, a, d, s, mat="coral", n=5):
	"""branching coral growing along d: stems that fork, every end a round knob"""
	a, d = V(a), V(d).normalized()
	t = d.cross(V(0, 1, 0.2)).normalized()
	def stem(q0, q1, r, bow):
		m = q0.lerp(q1, 0.55) + bow
		tube(p, mat, [q0, q0.lerp(m, 0.6) + bow * 0.2, m, q1], [r, r * 0.86, r * 0.76, r * 0.72], n=7, tint=rnd(0.90, 1.08))
		sphere(p, mat, r * 0.98, q1, seg=8, rings=6, tint=rnd(1.10, 1.25))
		return m
	for k in range(n):
		with aside(7):
			q = (k / (n - 1) - 0.5) * 2 if n > 1 else 0
			tip = a + (d + t * q * 0.8 + V(rnd(-0.15, 0.15), rnd(-0.15, 0.15), 0)) * s * rnd(0.75, 1.1)
			mid = stem(a, tip, s * 0.085, t * q * 0.06 * s)
			for sg in (-1, 1):
				q0 = a.lerp(tip, 0.42 if sg < 0 else 0.62).lerp(mid, 0.5)
				stem(q0, q0 + (d * rnd(0.6, 0.8) + t * sg * rnd(0.45, 0.65) + V(rnd(-0.2, 0.2), rnd(-0.2, 0.2), 0)) * s * 0.36, s * 0.060, d * s * 0.03)


def rubbed(col, k=0.5):
	"""the colour a shell has where it is worn: rust goes to cream, violet and blue only paler"""
	import skin
	return skin.mix(col, (0.800, 0.600, 0.400), k) if col[0] > col[2] * 1.25 else skin.mix(tuple(min(1.0, x * 1.9 + 0.03) for x in col), (0.62, 0.60, 0.66), 0.16)


def cuff(p, mat, a, b, r0, r1, n=9, tint=None):
	"""one flared piece of leg armour with a rolled rim, worn pale where it rubs"""
	import skin
	with aside(1 if tint is None else 0):
		a, b, k = V(a), V(b), rnd(0.92, 1.06) if tint is None else tint
		f = (b - a).normalized()
		s_ = f.cross(V(0, 0, 1) if abs(f.z) < 0.9 else V(1, 0, 0)).normalized()
		u_ = s_.cross(f)
		n = max(n, 12)
		col = tuple(x * k for x in kit.PAL[mat][0])
		pale = rubbed(col, 0.45) if mat.startswith(("shell", "flesh")) else tuple(min(1.0, x * 1.2) for x in col)
		rm = (r0 + r1) * 0.53
		rows, cs = [], []
		for t, r, c in ((0.0, r0 * 0.72, 0), (0.02, r0 * 0.98, 0), (0.07, r0 * 1.04, 1), (0.13, r0 * 1.0, 0), (0.50, rm * 1.02, 0), (0.80, r1 * 1.06, 0), (0.87, r1 * 1.17, 1), (0.95, r1 * 1.15, 1), (1.0, r1 * 0.96, 0)):
			rows.append([a.lerp(b, t) + (s_ * math.cos(j * math.tau / n) + u_ * math.sin(j * math.tau / n)) * r for j in range(n)])
			cs.append([pale if c else col] * n)
		return skin.lay(p, mat, rows, cs, wrap=True, caps=True, out=lambda q: (q - a) - f * (q - a).dot(f))


def tusk(p, pts, r, base="shell_rust", tip="shell_tip", cut=0.45, n=8):
	"""a curved pointed claw: crust at the root that breaks off in a jagged line, then bare horn, ridged, pale at the point"""
	import skin
	with aside(2):
		pts = [V(q) for q in skin.curve([tuple(q) for q in pts], 12)]
		n, seed = max(n, 10), rnd(0, 9)
		if n % 2:
			n += 1
		c0, c1 = kit.PAL[base][0], kit.PAL[tip][0]
		frames, s_ = [], None
		for i in range(13):
			f = (pts[min(12, i + 1)] - pts[max(0, i - 1)]).normalized()
			if s_ is None:
				s_ = f.cross(V(0, 0, 1) if abs(f.z) < 0.9 else V(1, 0, 0))
			s_ = (s_ - f * s_.dot(f)).normalized()
			frames.append((f, s_, s_.cross(f).normalized()))
		wide = lambda t: max(r * (1.0 - t ** 1.45), r * 0.03)
		def ring(t, k, jag=0.0, ridge=0.0):
			row = []
			for j in range(n):
				u = max(0.0, min(0.9999, t + jag * (0.7 if j % 2 else -0.6) + jag * 0.5 * noise.noise(V(j * 1.3, seed, 0)))) * 12
				i = int(u)
				f, a_, b_ = frames[i]
				ang = j * math.tau / n
				row.append(pts[i].lerp(pts[i + 1], u - i) + (a_ * math.cos(ang) + b_ * math.sin(ang)) * wide(u / 12) * k * (1 + (ridge if j % 2 else -ridge)))
			return row
		near = lambda c: min(pts, key=lambda q: (q - c).length_squared)
		out = lambda c: c - near(c)
		dark = tuple(x * 0.45 for x in c0)
		rows = [ring(cut * t, k, 0.07 * (t > 0.95)) for t, k in ((0.0, 0.92), (0.06, 1.05), (0.35, 1.04), (0.70, 1.05), (1.0, 1.05), (1.0, 0.93))]
		skin.lay(p, base, rows, [[c0] * n, [c0] * n, [c0] * n, [c0] * n, [skin.mix(c0, c1, 0.45)] * n, [dark] * n], wrap=True, caps=False, out=out)
		ts = [max(0.0, cut - 0.12)] + [cut + (1 - cut) * q for q in (0.10, 0.30, 0.50, 0.70, 0.86, 1.0)]
		rows = [ring(t, 0.965, 0.0, 0.035) for t in ts]
		cs = [[tuple(x * (1.06 if j % 2 else 0.84) * (0.62 + 0.50 * i / 6) for x in c1) for j in range(n)] for i in range(7)]
		return skin.lay(p, tip, rows, cs, wrap=True, caps=True, out=out)


def leg(name, parent, hip, side, ang, reach, r, lift=0.3, mats=("shell_rust", "shell_teal"), rim=None, plate=True):
	"""an armoured crab leg in the colours of mats: two hard pieces with rolled rims, a saddle of the second finish over the shin (plate), bound in rim, then a curved horn. Returns the way it reaches."""
	from wreckage import plate as shell, talon, tones
	import skin
	hip = V(hip)
	part(name, parent, hip)
	a = math.radians(ang)
	out = V(side * math.cos(a), math.sin(a), 0)
	knee = hip + out * reach * 0.52 + V(0, 0, lift)
	ank = hip + out * reach * 0.92 + V(0, 0, lift * 0.35)
	tip = V(hip.x + out.x * reach * 0.98, hip.y + out.y * reach * 0.98, 0.0)
	mid = hip.lerp(knee, 0.48) + V(0, 0, lift * 0.12)
	of = lambda m, k: tones(*[tuple(min(1.0, x * q) for x in kit.PAL[m][0]) for q in (0.55, 0.95, 1.35)], k, 0.45 / r)
	k0 = ang * 0.3 + side
	base, over = of(mats[0], k0), of(mats[1], k0 + 4)
	pale = lambda m: rubbed(kit.PAL[m][0])
	dark = tuple(x * 0.40 for x in kit.PAL[mats[0]][0])
	skin.dye(sphere(name, mats[0], r * 0.84, hip, seg=10, rings=7), dark)
	shell(name, [hip + out * r * 0.15, mid, knee], [r * 0.78, r * 0.98, r * 1.08], base, 12, pale(mats[0]), rows=4, mat=mats[0])
	skin.dye(sphere(name, mats[0], r * 0.94, knee, seg=10, rings=7), dark)
	bow = knee.lerp(ank, 0.5) + V(out.x, out.y, 0.8) * r * 0.22
	shell(name, [knee + out * r * 0.12, bow, ank], [r * 1.12, r * 1.12, r * 0.98], base, 12, pale(mats[0]), rows=5, mat=mats[0])
	if plate:
		line = [V(q) for q in skin.curve([tuple(q) for q in (knee + out * r * 0.12, bow, ank)], 12)]
		rows, cs = [], []
		for i in range(1, 12):
			t = i / 12
			f = (line[i + 1] - line[i - 1]).normalized()
			s_ = f.cross(V(0, 0, 1)).normalized()
			u_ = s_.cross(f)
			w = 1.16 * (0.62 + 0.52 * math.sin(math.pi * min(1.0, 0.16 + t * 0.80)))
			row, dy = [], []
			for j in range(9):
				q = (j / 4 - 1) * w
				h = 1.30 - 0.05 * abs(j - 4) + (0.07 if j == 4 else 0.0) - (0.14 if j in (0, 8) else 0.0) - (0.12 if i in (1, 11) else 0.0)
				row.append(line[i] + (s_ * math.sin(q) + u_ * math.cos(q)) * r * h)
				dy.append(skin.mix(over(row[-1]), pale(mats[1]), 0.75 if j in (0, 8) or i in (1, 11) else 0.0))
			rows.append(row)
			cs.append(dy)
		skin.lay(name, mats[1], rows, cs, out=lambda q: q - min(line, key=lambda v: (v - q).length))
		if rim:
			tube(name, rim, [row[0] for row in rows] + rows[-1][1:] + [row[8] for row in rows[-2::-1]] + rows[0][-2::-1], r * 0.10, n=6)
			for row in (rows[2], rows[-3]):
				sphere(name, rim, r * 0.15, row[4], seg=8, rings=6)
	talon(name, bez(ank + V(0, 0, r * 0.35), ank + out * r * 1.5 - V(0, 0, ank.z * 0.35), tip, 6), r * 1.0, base, 10, k0, 0.36, kit.PAL["shell_tip"][0], flat=0.88, m=11)
	return out


def pincer(name, parent, shoulder, wrist, side, s, yaw=0.0, tilt=0.0, mats=("shell_rust", "shell_teal"), rim=None, core=None, tip="shell_tip"):
	"""an arm and a real pincer that opens sideways, so its jaws show from above. name+'_f' is the jaw that moves. mats = the arm and the hand, tip = the jaws,
	rim = what its armour is bound in, core = what glows in its cracks; side = which way the big outer jaw curves; s = size of the hand"""
	from wreckage import nipper, tones
	of = lambda m, k, f: tones(*[tuple(min(1.0, x * q) for x in kit.PAL[m][0]) for q in (0.55, 0.95, 1.35)], k, f)
	bone = kit.PAL[tip][0]
	nipper(name, parent, shoulder, wrist, side, s, of(mats[0], side + s, 2.2 / s), yaw, tilt, side + s * 3, 18 if s > 0.7 else 14, of(mats[1], side + 5, 1.9 / s), mats[1], rim, of(mats[0], side + 9, 2.2 / s),
		mats[0], tip, (tuple(x * 0.62 for x in bone), bone), core, rubbed(kit.PAL[mats[1]][0]))


def chain(p, pts, r=0.06, th=0.018, mat="bronze"):
	"""links along points"""
	pts = [V(q) for q in pts]
	run = [0.0]
	for i in range(len(pts) - 1):
		run.append(run[-1] + (pts[i + 1] - pts[i]).length)
	n = max(2, int(run[-1] / (r * 1.45)))
	for k in range(n + 1):
		s = run[-1] * k / n
		i = 0
		while i < len(run) - 2 and run[i + 1] < s:
			i += 1
		t = (s - run[i]) / max(1e-6, run[i + 1] - run[i])
		q = pts[i].lerp(pts[i + 1], t)
		d = (pts[i + 1] - pts[i]).normalized()
		flat = d.cross(V(0, 0, 1) if abs(d.z) < 0.9 else V(1, 0, 0)).normalized()
		if k % 2:
			flat = d.cross(flat).normalized()
		torus(p, mat, r, th, q, rot=rot_to(flat), seg=10, segr=5)


def tilt(p, n0, loc, rot):
	M = Matrix.Translation(V(loc)) @ Euler(tuple(math.radians(a) for a in rot)).to_matrix().to_4x4()
	for bm, _a, _b in P(p).chunks[n0:]:
		bmesh.ops.transform(bm, matrix=M, verts=bm.verts)
