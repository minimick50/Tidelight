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


def dome_plank(p, dome, mat, x0, y0, ang, L, w, th, lift=0.0, jag=0.04, n=5, tint=None):
	"""a plank laid over the dome through (x0, y0)"""
	a = math.radians(ang)
	pts, nr = [], []
	for i in range(n + 1):
		t = (i / n - 0.5) * L
		q, nn = dome.top(x0 + math.cos(a) * t, y0 + math.sin(a) * t, lift)
		pts.append(q)
		nr.append(nn)
	return slab(p, mat, pts, nr, w, th, jag, rnd(0.72, 1.2) if tint is None else tint)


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
	"""a barnacle: ribbed cone with a dark mouth"""
	rt = rot_to(V(d) + V(rnd(-0.25, 0.25), rnd(-0.25, 0.25), rnd(-0.1, 0.25)))
	lathe(p, "barnacle", [(s * 0.75, -s * 0.2), (s * 0.70, s * 0.3), (s * 0.50, s * 0.95), (s * 0.34, s * 0.98), (s * 0.28, s * 0.6)], a, n=n, rot=rt, smooth=False, tint=rnd(0.82, 1.1))
	lathe(p, "barnacle_in", [(s * 0.32, s * 0.72), (0.0, s * 0.45)], a, n=n, rot=rt, smooth=False)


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


def weed(p, a, L=0.45, n=3, out=(0, 0, 0), w=0.1):
	"""a bunch of kelp leaves hanging from a"""
	a, out = V(a), V(out)
	for k in range(n):
		l = L * rnd(0.65, 1.1)
		dx, dy = rnd(-0.18, 0.18) * L * 1.5, rnd(-0.18, 0.18) * L * 1.5
		o = out * rnd(0.6, 1.2)
		ph = rnd(0, 6)
		pts = [a + V(dx * t + o.x * t + math.sin(t * 5 + ph) * 0.05 * L, dy * t + o.y * t, 0.10 * L * math.sin(t * 3) - l * t * t * 0.55 - l * t * 0.45 + o.z * t) for t in [i / 6 for i in range(7)]]
		leaf(p, "kelp", pts, w * rnd(0.8, 1.2), V(rnd(-1, 1), rnd(-1, 1), 0.2), rnd(-1.5, 1.5), rnd(0.75, 1.25))


def coral_fan(p, a, d, s, mat="coral", n=5):
	"""branching coral growing along d"""
	a, d = V(a), V(d).normalized()
	t = d.cross(V(0, 1, 0.2)).normalized()
	for k in range(n):
		q = (k / (n - 1) - 0.5) * 2 if n > 1 else 0
		tip = a + (d + t * q * 0.8 + V(rnd(-0.15, 0.15), rnd(-0.15, 0.15), 0)) * s * rnd(0.75, 1.1)
		mid = a.lerp(tip, 0.5) + t * q * 0.05 * s
		tube(p, mat, [a, mid, tip], [s * 0.10, s * 0.075, s * 0.045], n=5)
		sphere(p, mat, s * 0.06, tip, seg=6, rings=4)
		for sg in (-1, 1):
			tube(p, mat, [mid, mid + (d * 0.7 + t * sg * 0.55) * s * 0.35], [s * 0.06, s * 0.035], n=4)


def cuff(p, mat, a, b, r0, r1, n=9, tint=None):
	"""one flared piece of leg armour"""
	a, b = V(a), V(b)
	return tube(p, mat, [a.lerp(b, t) for t in (0.0, 0.10, 0.55, 0.86, 1.0)], [r0 * 0.8, r0, (r0 + r1) * 0.53, r1 * 1.18, r1 * 0.95], n=n, tint=tint)


def tusk(p, pts, r, base="shell_rust", tip="shell_tip", cut=0.45, n=8):
	"""a curved pointed claw: coloured at the root, pale at the point"""
	m = len(pts) - 1
	k = max(1, int(round(m * cut)))
	rs = [max(r * (1.0 - (i / m) ** 1.35), r * 0.05) for i in range(m + 1)]
	tube(p, base, pts[:k + 1], rs[:k + 1], n=n)
	tube(p, tip, pts[k:], [q * 1.02 for q in rs[k:]], n=n)


def leg(name, parent, hip, side, ang, reach, r, lift=0.3, mats=("shell_rust", "shell_teal"), rim=None, plate=True):
	"""an armoured crab leg: two cuffs up to the knee, one down, then a curved point. Returns the way it reaches."""
	hip = V(hip)
	part(name, parent, hip)
	a = math.radians(ang)
	out = V(side * math.cos(a), math.sin(a), 0)
	knee = hip + out * reach * 0.52 + V(0, 0, lift)
	ank = hip + out * reach * 0.92 + V(0, 0, lift * 0.35)
	tip = V(hip.x + out.x * reach * 0.98, hip.y + out.y * reach * 0.98, 0.0)
	mid = hip.lerp(knee, 0.48) + V(0, 0, lift * 0.12)
	cuff(name, "flesh_red", hip, mid, r * 0.80, r * 0.85, tint=0.9)
	cuff(name, mats[0], hip.lerp(mid, 0.35), knee, r * 0.95, r * 1.12)
	sphere(name, "brass_old", r * 0.62, knee + V(0, 0, r * 0.1), scale=(1.45, 1.45, 1.1), seg=8, rings=5)
	cuff(name, mats[0], knee, ank, r * 1.12, r * 1.0, tint=rnd(0.85, 1.1))
	if plate:
		up = V(out.x * 0.55, out.y * 0.55, 0.85)
		q0, q1 = knee + out * r * 0.2, ank
		pts = [q0.lerp(q1, t) + up * r * 0.82 for t in (0.02, 0.35, 0.7, 0.98)]
		slab(name, mats[1], pts, up, [r * 1.0, r * 1.75, r * 1.6, r * 0.5], r * 0.32)
		if rim:
			tube(name, rim, [pts[0] + up * r * 0.3, pts[1] + up * r * 0.42, pts[2] + up * r * 0.42, pts[3] + up * r * 0.3], r * 0.13, n=4)
	tusk(name, bez(ank + V(0, 0, r * 0.3), ank + out * r * 1.5 - V(0, 0, ank.z * 0.35), tip, 6), r * 0.98, mats[0])
	return out


def pincer(name, parent, shoulder, wrist, side, s, yaw=0.0, tilt=0.0, mats=("shell_rust", "shell_teal"), rim=None, teeth=4, armour=10, seg=10, core=None):
	"""an arm and a real pincer that opens sideways, so its jaws show from above. name+'_f' is the jaw that moves.
	side = which way the big outer jaw curves; s = size of the hand"""
	sh, wr = V(shoulder), V(wrist)
	part(name, parent, sh)
	el = sh.lerp(wr, 0.5) + V(side * 0.35 * (wr - sh).length, 0, 0.22 * (wr - sh).length)
	cuff(name, "flesh_red", sh, el, s * 0.15, s * 0.17)
	cuff(name, mats[0], sh.lerp(el, 0.3), el, s * 0.17, s * 0.21)
	cuff(name, mats[0], el, wr, s * 0.20, s * 0.24)
	M = Euler((math.radians(tilt), 0, math.radians(yaw))).to_matrix()
	def L(x, y, z):
		return wr + M @ (V(side * x, y, z) * s)
	hand = Dome((0, 0, 0), (0.37 * s, 0.44 * s, 0.27 * s))
	hc = L(0.03, -0.28, 0.0)
	# core: something bright showing between the plates of the hand
	k = 1.0 if core is None else 0.94
	sphere(name, core or mats[0], 1.0, hc, scale=(0.35 * s * k, 0.42 * s * k, 0.25 * s * k), rot=(tilt, 0, yaw), seg=seg + 4, rings=8, tint=0.75 if core is None else 1.0)
	n0 = len(P(name).chunks)
	cracked(name, hand, armour, [(mats[1], 3), (mats[0], 1.2)], thick=0.06 * s, gap=(0.012 if core is None else 0.020) * s, sub=3 if armour > 8 else 2,
		keep=(lambda d: d.z > -0.35 and d.y > -0.75) if core is None else None, rough=0.012 * s)
	X = Matrix.Translation(hc) @ M.to_4x4()
	for bm, _, _ in P(name).chunks[n0:]:
		bmesh.ops.transform(bm, matrix=X, verts=bm.verts)
	if rim:
		ring = []
		for i in range(13):
			a = math.pi * (i / 12)
			ring.append(hc + M @ V(math.cos(a) * 0.40 * s, 0.10 * s + 0.04 * s * math.sin(a * 6), math.sin(a) * 0.30 * s))
		tube(name, rim, ring, 0.035 * s, n=5)
	# outer jaw, fixed: long and sweeping in
	big = bez(L(0.20, -0.48, 0.0), L(0.52, -1.00, -0.02), L(-0.04, -1.30, -0.03), 9)
	rs = [0.235, 0.25, 0.24, 0.22, 0.195, 0.165, 0.13, 0.095, 0.055, 0.012]
	tube(name, mats[1] if rim else mats[0], big[:4], [q * s for q in rs[:4]], n=seg)
	tube(name, "shell_tip", big[3:], [q * s * 1.01 for q in rs[3:]], n=seg)
	inn = (M @ V(-side, 0, 0))
	for i in range(teeth):
		t = 0.32 + 0.5 * i / max(1, teeth - 1)
		k = t * 9
		q = big[int(k)].lerp(big[min(9, int(k) + 1)], k - int(k))
		r_ = rs[int(k)] * s
		cone(name, "shell_tip", r_ * 0.72, r_ * 0.95, q + inn * r_ * 0.65, n=5, rot=rot_to(inn + M @ V(0, 0.25, 0)), smooth=False)
	# inner jaw, moving
	hinge = L(-0.20, -0.52, 0.0)
	fn = name + "_f"
	part(fn, name, hinge)
	sm = bez(L(-0.20, -0.46, 0.0), L(-0.46, -0.86, 0.0), L(-0.12, -1.10, 0.0), 7)
	r2 = [0.16, 0.165, 0.155, 0.135, 0.11, 0.08, 0.05, 0.01]
	tube(fn, mats[0], sm[:3], [q * s for q in r2[:3]], n=seg)
	tube(fn, "shell_tip", sm[2:], [q * s * 1.01 for q in r2[2:]], n=seg)
	for i in range(max(2, teeth - 1)):
		k = 2.4 + 3.0 * i / max(1, teeth - 2)
		q = sm[int(k)].lerp(sm[min(7, int(k) + 1)], k - int(k))
		r_ = r2[int(k)] * s
		cone(fn, "shell_tip", r_ * 0.72, r_ * 0.9, q - inn * r_ * 0.65, n=5, rot=rot_to(-inn + M @ V(0, 0.25, 0)), smooth=False)
	return hc


def big_eye(p, c, r, look, lid="shell_rust", mat="eye", slit=False, lids=True):
	"""a glassy eye set in heavy lids"""
	c, d = V(c), V(look).normalized()
	rt = rot_to(d)
	sphere(p, "flesh_red", r * 1.12, c - d * r * 0.25, seg=14, rings=8, tint=0.55)
	sphere(p, mat, r, c, seg=18, rings=12)
	side = d.cross(V(0, 0, 1)).normalized()
	up = side.cross(d)
	if slit:
		sphere(p, "eye_dark", 1.0, c + d * r * 0.80, scale=(r * 0.10, r * 0.62, r * 0.26), rot=(0, 0, 0) if abs(d.y) < 0.5 else rot_to(d), seg=8, rings=6)
	else:
		sphere(p, "eye_dark", r * 0.17, c + d * r * 0.88, scale=(1, 1, 0.6), rot=rt, seg=8, rings=5)
	if lids:
		for sg, a0, a1, wd in ((1, -12, 192, 0.62), (-1, 8, 172, 0.42)):
			pts, nr = [], []
			for i in range(9):
				a = math.radians(a0 + (a1 - a0) * i / 8)
				o = side * math.cos(a) + up * math.sin(a) * sg
				pts.append(c + o * r * 1.02 + d * r * 0.30)
				nr.append((o + d * 0.35).normalized())
			slab(p, lid, pts, nr, [r * wd * (0.45 + 0.75 * math.sin(math.pi * i / 8)) for i in range(9)], r * 0.30, tint=rnd(0.9, 1.1))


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
