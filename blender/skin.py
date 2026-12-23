"""Big smooth bodies with a pattern painted on them: skins swept along a path, fins, gashes that follow a surface, ice and small wrecks.
Every surface here hands back at(u, a, lift): a point on it and the way it faces, so that other things can be laid on it."""
from kit import *
import kit
from critter import V, slab, bez, rot_to
from mathutils import noise

kit.PAL.update({
	"shell_skin": ((0.40, 0.40, 0.42), 0.60, 0.0, None, 0, 0.0),        # painted hide with a little grain
	"flesh_skin": ((0.40, 0.40, 0.42), 0.70, 0.0, None, 0, 0.0),        # softer: cloth, feathers, fins
	"hull_skin":  ((0.40, 0.36, 0.32), 0.62, 0.25, None, 0, 0.0),       # painted iron, going to rust
	"wood_skin":  ((0.40, 0.30, 0.22), 0.88, 0.0, None, 0, 0.0),        # painted wood
	"ice":        ((0.46, 0.70, 0.80), 0.15, 0.20, None, 0, 0.0),
	"gash":       ((0.070, 0.022, 0.120), 0.60, 0.0, None, 0, 0.0),
	"gash_hot":   ((0.440, 0.180, 0.760), 0.40, 0.0, (0.48, 0.16, 0.98), 0.95, 0.0),
	"shell_whale": ((0.20, 0.26, 0.38), 0.62, 0.0, None, 0, 0.0),
	"rust":       ((0.40, 0.200, 0.095), 0.62, 0.25, None, 0, 0.0),
	"ivory":      ((0.80, 0.72, 0.56), 0.50, 0.0, None, 0, 0.0),
})


def mix(a, b, k):
	k = max(0.0, min(1.0, k))
	return tuple(a[i] + (b[i] - a[i]) * k for i in range(3))


def step(a, b, x):
	t = max(0.0, min(1.0, (x - a) / (b - a)))
	return t * t * (3 - 2 * t)


def fbm(q, f=1.0, off=0.0):
	q = V(q) * f + V(off, off * 1.7, off * 0.6)
	return noise.noise(q) * 0.62 + noise.noise(q * 2.13) * 0.28 + noise.noise(q * 4.4) * 0.14


def spots(q, f, size, off=0.0):
	"""0 between spots, 1 inside one. Each has a size of its own"""
	q = V(q) * f + V(off, off, off)
	d, c = noise.voronoi(q)
	k = 0.55 + 0.75 * (noise.noise(c[0] * 3.7 + V(9, 2, 5)) * 0.5 + 0.5)
	return 1.0 - step(size * k * 0.86, size * k * 1.10, d[0] + 0.10 * noise.noise(q * 3.1))


def curve(pts, n):
	"""n + 1 points along a smooth line through pts, which may have any number of numbers in them"""
	pts = [tuple(q) for q in pts]
	m = len(pts) - 1
	out = []
	for i in range(n + 1):
		x = i / n * m
		k = min(int(x), m - 1)
		t = x - k
		a, b, c, d = pts[max(k - 1, 0)], pts[k], pts[k + 1], pts[min(k + 2, m)]
		out.append(tuple(0.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3) for j in range(len(b))))
	return out


def lay(p, mat, grid, colours=None, wrap=False, caps=False, smooth=True, tint=1.0, out=None, crisp=None):
	"""a sheet from rows of points. colours: one for each point; crisp(i, j): one for each face instead. out(c) = which way it should face at c"""
	bm = bmesh.new()
	pl = bm.loops.layers.float_vector.new("paint")
	uv = bm.loops.layers.uv.new("UV0")
	vs = [[bm.verts.new(q) for q in row] for row in grid]
	# texture coordinates in metres: down the middle column, and across the widest row
	m, n = len(grid), len(grid[0])
	mids = [sum((V(q) for q in row), V(0, 0, 0)) / n for row in grid]
	down = [0.0]
	for i in range(1, m):
		down.append(down[-1] + (mids[i] - mids[i - 1]).length)
	wide = max(grid, key=lambda row: sum((V(row[j + 1]) - V(row[j])).length for j in range(n - 1)))
	over = [0.0]
	for j in range(1, n + 1):
		over.append(over[-1] + (V(wide[j % n]) - V(wide[j - 1])).length)
	o1, o2 = rnd(0, 3), rnd(0, 3)
	who = {}
	for i, row in enumerate(vs):
		for j, v in enumerate(row):
			who[v] = (i, j)
	faces = []
	for i in range(len(grid) - 1):
		for j in range(n if wrap else n - 1):
			k = (j + 1) % n
			q = [vs[i][j], vs[i][k], vs[i + 1][k], vs[i + 1][j]]
			if len({tuple(round(x, 6) for x in v.co) for v in q}) < 3:
				continue
			own = crisp(i, j) if crisp else None
			if own is False:              # a hole
				continue
			f = bm.faces.new(q)
			faces.append(f)
			for l in f.loops:
				a, b = who[l.vert]
				l[pl] = own if own else (colours[a][b] if colours else (0, 0, 0))
				l[uv].uv = (down[a] + o1, over[n if (wrap and j == n - 1 and b == 0) else b] + o2)
	if caps and wrap:
		for row, r in ((0, 1), (-1, 0)):
			f = bm.faces.new(vs[row] if r else vs[row][::-1])
			faces.append(f)
			for l in f.loops:
				a, b = who[l.vert]
				l[pl] = colours[a][b] if colours else (0, 0, 0)
				l[uv].uv = (l.vert.co.x + o1, l.vert.co.z + o2)
	if out and faces:
		bm.normal_update()
		bad = sum(1 if f.normal.dot(out(f.calc_center_median())) > 0 else -1 for f in faces)
		if bad < 0:
			bmesh.ops.reverse_faces(bm, faces=faces)
	kit._put(p, bm, mat, (0, 0, 0), (0, 0, 0), tint, smooth)
	return bm


class Skin:
	"""a body swept along rows of (x, y, z, half width, height above, depth below). boxy < 1 squares it off, > 1 makes it a diamond"""

	def __init__(self, rows, up=(0, 0, 1), boxy=1.0, boxy_low=None, bump=None, fine=160):
		self.r = curve(rows, fine)
		self.n = fine
		self.up = V(up)
		self.e, self.e2 = boxy, boxy if boxy_low is None else boxy_low
		self.bump = bump

	def row(self, u):
		x = max(0.0, min(1.0, u)) * self.n
		k = min(int(x), self.n - 1)
		return [self.r[k][j] + (self.r[k + 1][j] - self.r[k][j]) * (x - k) for j in range(6)]

	def frame(self, u):
		a, b = self.row(u - 0.012), self.row(u + 0.012)
		t = (V(b[:3]) - V(a[:3])).normalized()
		s = t.cross(self.up).normalized()
		return t, s, s.cross(t).normalized()

	def raw(self, u, a):
		q = self.row(u)
		t, s, w = self.frame(u)
		c, d = math.cos(a), math.sin(a)
		e = self.e if d >= 0 else self.e2
		c, d = math.copysign(abs(c) ** e, c), math.copysign(abs(d) ** e, d)
		return V(q[:3]) + s * c * q[3] + w * d * (q[4] if d >= 0 else q[5])

	def at(self, u, a, lift=0.0):
		"""u from first row to last, a round it: 0 and pi its sides, pi / 2 the top. Returns (point, normal)"""
		q = self.raw(u, a)
		n = (self.raw(u, a + 0.03) - self.raw(u, a - 0.03)).cross(self.raw(min(1, u + 0.01), a) - self.raw(max(0, u - 0.01), a))
		n = n.normalized() if n.length > 1e-9 else self.up.copy()
		mid = V(self.row(u)[:3])
		if n.dot(q - mid) < 0:
			n = -n
		if self.bump:
			q = q + n * self.bump(u, a, q)
		return q + n * lift, n

	def lay(self, p, mat, paint=None, nu=60, nv=32, u0=0.0, u1=1.0, a0=None, a1=None, caps=False, crisp=None, lift=0.0, tint=1.0):
		full = a0 is None
		grid, cols = [], []
		for i in range(nu + 1):
			u = u0 + (u1 - u0) * i / nu
			row, cr = [], []
			for j in range(nv if full else nv + 1):
				a = j / nv * math.tau if full else a0 + (a1 - a0) * j / nv
				q, n = self.at(u, a, lift)
				row.append(q)
				cr.append(paint(q, u, a, n) if paint else (0, 0, 0))
			grid.append(row)
			cols.append(cr)
		def out(c):
			best = min((self.row(u0 + (u1 - u0) * k / 24) for k in range(25)), key=lambda r: (V(r[:3]) - c).length_squared)
			return c - V(best[:3])
		lay(p, mat, grid, cols, wrap=full, caps=caps, out=out, crisp=crisp, tint=tint)


class Fin:
	"""a solid blade between a leading and a trailing line, thick in the middle. u runs from root to tip, v from front to back"""

	def __init__(self, lead, trail, thick, up=(0, 0, 1), ragged=0.0, seed=0.0, cup=0.0):
		self.l, self.t = curve([V(q) for q in lead], 80), curve([V(q) for q in trail], 80)
		self.th, self.up, self.rag, self.seed, self.cup = thick, V(up).normalized(), ragged, seed, cup

	def _p(self, line, u):
		x = max(0.0, min(1.0, u)) * 80
		k = min(int(x), 79)
		return V(line[k]).lerp(V(line[k + 1]), x - k)

	def at(self, u, v, lift=0.0, side=1.0):
		a, b = self._p(self.l, u), self._p(self.t, u)
		cut = 1.0
		if self.rag:
			w = noise.noise(V(u * 13.0, self.seed, 0)) * 0.6 + noise.noise(V(u * 31.0, self.seed + 4, 0)) * 0.4
			cut = 1.0 - self.rag * max(0.0, w + 0.25) * step(0.05, 0.3, u)
		vv = v * cut
		th = self.th * (1 - 0.80 * u) * max(0.0, math.sin(math.pi * min(1.0, max(0.0, v)) ** 0.62)) ** 0.75
		along = (self._p(self.l, u + 0.03) - self._p(self.l, u - 0.03))
		n = along.cross(b - a)
		n = n.normalized() if n.length > 1e-9 else self.up.copy()
		if n.dot(self.up) < 0:
			n = -n
		return a.lerp(b, vv) + self.up * self.cup * math.sin(math.pi * v) * (1 - u) + n * side * (th * 0.5 + lift), n * side

	def lay(self, p, mat, paint=None, nu=26, nv=12, crisp=None, tint=1.0):
		for side in (1.0, -1.0):
			grid = [[self.at(i / nu, j / nv, 0.0, side)[0] for j in range(nv + 1)] for i in range(nu + 1)]
			cols = [[paint(grid[i][j], i / nu, j / nv, side) if paint else (0, 0, 0) for j in range(nv + 1)] for i in range(nu + 1)]
			want = self.at(0.4, 0.4, 0.0, side)[1]
			lay(p, mat, grid, cols, out=lambda c: want, crisp=(lambda i, j, s=side: crisp(i / nu, j / nv, s)) if crisp else None, tint=tint)


def gash(p, at, pts, w=0.07, lift=0.006, forks=1, lip=None, seed=None):
	"""a split in a skin, black inside with a violet light at the bottom of it. pts = [(u, a)...] on the surface at"""
	if seed is not None:
		kit.R.seed(seed)
	path = []
	for i in range(len(pts) - 1):
		for k in range(3):
			t = k / 3
			path.append([pts[i][j] + (pts[i + 1][j] - pts[i][j]) * t for j in (0, 1)])
	path.append(list(pts[-1]))
	P3 = [at(q[0], q[1], lift) for q in path]
	m = len(P3)
	mid = []
	for i, (q, n) in enumerate(P3):
		t = (P3[min(i + 1, m - 1)][0] - P3[max(i - 1, 0)][0]).normalized()
		s = t.cross(n).normalized()
		if 0 < i < m - 1:
			q = q + s * rnd(-0.55, 0.55) * w
		mid.append((q, n, s))
	rows = ([("shell_skin", 1.70, 0.0, lip)] if lip else []) + [("gash_hot", 1.0, 0.004, None), ("gash", 0.66, 0.009, None)]
	width = [math.sin(math.pi * (0.06 + 0.88 * i / (m - 1))) ** 0.7 * rnd(0.72, 1.25) for i in range(m)]
	for mat, k, up, col in rows:
		grid = [[q + n * up - s * w * width[i] * k * 0.5, q + n * up + s * w * width[i] * k * 0.5] for i, (q, n, s) in enumerate(mid)]
		lay(p, mat, grid, [[col, col] for _ in grid] if col else None, smooth=False, out=lambda c: min(mid, key=lambda r: (r[0] - c).length_squared)[1])
	for f in range(forks):
		i = max(1, min(m - 2, int(m * (0.30 + 0.38 * f / max(1, forks - 1)) if forks > 1 else m * 0.45)))
		du, da = path[i + 1][0] - path[i - 1][0], path[i + 1][1] - path[i - 1][1]
		sg = 1 if f % 2 else -1
		L = 1.5 + rnd(0, 0.8)
		gash(p, at, [path[i], (path[i][0] + (du * 0.55 - da * 0.05 * sg) * L, path[i][1] + (da * 0.45 + du * 2.4 * sg) * L * 0.8)], w * 0.58, lift, 0, lip)


def scale_of(at, u, a):
	"""how far one whole step in u and in a carries you, in metres"""
	q = at(u, a, 0.0)[0]
	return max(1e-3, (at(min(1, u + 0.01), a, 0.0)[0] - at(max(0, u - 0.01), a, 0.0)[0]).length / 0.02), max(1e-3, (at(u, a + 0.02, 0.0)[0] - q).length / 0.02)


def scatter(at, count, r0, r1, u0=0.05, u1=0.95, a0=0.0, a1=math.tau, gap=1.25, keep=None):
	"""places for spots of different sizes that do not touch: [(u, a, radius)]"""
	out, pts = [], []
	for _ in range(count * 14):
		if len(out) >= count:
			break
		u, a, r = rnd(u0, u1), rnd(a0, a1), r0 + (r1 - r0) * rnd(0, 1) ** 1.6
		q = at(u, a, 0.0)[0]
		if keep and not keep(q, u, a):
			continue
		if all((q - o).length > (r + w) * gap for o, w in pts):
			pts.append((q, r))
			out.append((u, a, r))
	return out


def dapple(p, mat, at, spots, col, lift=0.004, n=7, star=0.0, long=1.0):
	"""spots or star-shaped scars with a clean edge, laid on a surface. col = a colour, or col(point)"""
	bm = bmesh.new()
	pl = bm.loops.layers.float_vector.new("paint")
	for u, a, r in spots:
		su, sa = scale_of(at, u, a)
		q, nn = at(u, a, lift)
		turn = rnd(0, 6.28)
		ring = []
		for k in range(n):
			w = r * (rnd(0.80, 1.16) if star <= 0 else rnd(0.55, 1.35) * ((1 - star) if k % 2 else 1.0))
			t = turn + k * math.tau / n
			ring.append(bm.verts.new(at(min(1.0, max(0.0, u + w * long * math.cos(t) / su)), a + w * math.sin(t) / sa, lift)[0]))
		c = bm.verts.new(q)
		cc = col(q) if callable(col) else tuple(x * rnd(0.88, 1.12) for x in col)
		for k in range(n):
			f = bm.faces.new((c, ring[k], ring[(k + 1) % n]))
			f.normal_update()
			if f.normal.dot(nn) < 0:
				f.normal_flip()
			for l in f.loops:
				l[pl] = cc
	if bm.faces:
		kit._put(p, bm, mat, (0, 0, 0), (0, 0, 0), 1.0, True)
	else:
		bm.free()


def digits(p, mat, wrist, dirs, L, w, th, paint, up=(0, 0, 1), n=8):
	"""a flipper or webbed hand: long flat lobes spreading from a wrist, each lying over the next. dirs = [(direction, length factor)]"""
	for k, (d, f) in enumerate(dirs):
		d = V(d).normalized()
		o = V(wrist) + V(up) * (0.012 * (len(dirs) - k))
		m = Skin([(*(o - d * L * 0.10), w * 0.75, th * 0.9, th * 0.7), (*(o + d * L * f * 0.25), w * 1.0, th, th * 0.7), (*(o + d * L * f * 0.62), w * 1.05, th * 0.72, th * 0.5), (*(o + d * L * f * 0.90), w * 0.66, th * 0.42, th * 0.3), (*(o + d * L * f), w * 0.14, th * 0.16, th * 0.12)], up=up, fine=40)
		m.lay(p, mat, paint, 9, n, caps=True)


# ------------------------------------------------------------------ ice
def frost(p, at, u0, u1, reach, seed=3, teeth=26, lift=0.018):
	"""a hard white crust over the top of a skin, running down its sides in points. reach(u) = how far down, in turns of a"""
	kit.R.seed(seed)
	for sg in (-1, 1):
		grid, col = [], []
		for i in range(teeth * 2 + 1):
			u = u0 + (u1 - u0) * i / (teeth * 2)
			far = reach(u) * (rnd(0.92, 1.32) if i % 2 else rnd(0.52, 0.80))
			row, cr = [], []
			for j in range(6):
				t = j / 5
				q, n = at(u, math.pi / 2 - sg * far * t, lift * (1 - t ** 3) + 0.004)
				row.append(q)
				cr.append(mix((0.46, 0.68, 0.78), (0.84, 0.92, 0.95), 0.35 + 0.65 * t + rnd(-0.25, 0.2)))
			grid.append(row)
			col.append(cr)
		lay(p, "ice", grid, col, smooth=False, out=lambda c: V(0, 0, 1))


def ice_paint(k, n):
	return mix(mix((0.80, 0.90, 0.93), (0.34, 0.62, 0.74), step(0.0, 0.38, k)), (0.66, 0.86, 0.91), step(0.55, 1.0, k))


def icicle(p, a, d, L, r, n=5, lean=0.0, seed=None):
	"""one rough pyramid of ice: white where it grows, blue in the middle, thin and pale at the point"""
	a, d = V(a), V(d).normalized()
	s = d.cross(V(0, 0, 1) if abs(d.z) < 0.9 else V(1, 0, 0)).normalized()
	t = d.cross(s)
	turn = rnd(0, 6.28)
	k = [rnd(0.78, 1.22) for _ in range(n)]
	tip = a + d * L + s * rnd(-0.22, 0.22) * r * 2 + t * rnd(-0.22, 0.22) * r * 2
	rows = []
	for q, w in ((-0.10, 1.06), (0.14, 0.92), (0.52, 0.48 + rnd(-0.05, 0.08))):
		c = a.lerp(tip, q)
		rows.append([c + (s * math.cos(turn + i * math.tau / n) + t * math.sin(turn + i * math.tau / n)) * r * w * k[i] * rnd(0.93, 1.07) for i in range(n)])
	rows.append([tip + (s * math.cos(turn + i * math.tau / n) + t * math.sin(turn + i * math.tau / n)) * r * 0.04 for i in range(n)])
	shade = [rnd(0.72, 1.22) for _ in range(n)]
	bm = bmesh.new()
	pl = bm.loops.layers.float_vector.new("paint")
	el = bm.faces.layers.int.new("edge")
	H = (0.0, 0.22, 0.60, 1.0)
	for j in range(3):
		for i in range(n):
			i1 = (i + 1) % n
			f = bm.faces.new([bm.verts.new(q) for q in (rows[j][i], rows[j][i1], rows[j + 1][i1], rows[j + 1][i])])
			for l, h in zip(f.loops, (H[j], H[j], H[j + 1], H[j + 1])):
				c = ice_paint(h, n)
				l[pl] = tuple(min(1.0, x * shade[i] * (0.94 if j % 2 else 1.06)) for x in c)
	bm.normal_update()
	for f in list(bm.faces):
		c = f.calc_center_median()
		if f.normal.dot(c - (a + d * (c - a).dot(d))) < 0:
			f.normal_flip()
	kit._put(p, bm, "ice", (0, 0, 0), (0, 0, 0), 1.0, False)
	# white along two of its corners
	for i in (0, n // 2):
		pts = [r_[i] for r_ in rows[1:]]
		tube(p, "white", [q + (q - (a + d * (q - a).dot(d))) * 0.02 for q in pts], [r * 0.030, r * 0.026, r * 0.010], n=4)


def ice_field(p, at, u0, u1, n, big, spread=0.55, seed=5, gap=()):
	"""a ridge of ice along the top of a skin: broad pyramids, tallest in the middle. gap = [(u, half width, height factor)] where something is stuck in it"""
	kit.R.seed(seed)
	for k in range(n):
		u = u0 + (u1 - u0) * (k + rnd(0.1, 0.9)) / n
		off = (-1 if k % 2 else 1) * rnd(0.05, 1.0) ** 0.8
		a = math.pi / 2 + off * spread
		h = big * (0.42 + 0.58 * math.sin(math.pi * (u - u0) / (u1 - u0)) ** 0.6) * (1 - 0.40 * abs(off)) * rnd(0.70, 1.25)
		for g in gap:
			if abs(u - g[0]) < g[1]:
				h *= g[2] if abs(off) < 0.40 else 0.75
		q, nn = at(u, a, -0.05)
		icicle(p, q, nn * 0.9 + V(rnd(-0.12, 0.12), rnd(-0.22, 0.22), 0.55), h, h * rnd(0.36, 0.52), 4 + k % 2)
		for m in range(2):
			q2, n2 = at(min(1, max(0, u + rnd(-0.02, 0.02))), a + rnd(-0.22, 0.22), -0.02)
			icicle(p, q2, n2 + V(rnd(-0.4, 0.4), rnd(-0.4, 0.4), 0.3), h * rnd(0.26, 0.45), h * rnd(0.13, 0.20), 4)


# ------------------------------------------------------------------ small wrecks
def wreck(p, c, yaw, pitch, roll, s, masts=1, sail=True, seed=3, cols=("timber_dark", "wood_dark"), deck=True, wide=1.0):
	"""a little ship with her back broken: strakes on both sides with some missing, a stem, ribs showing, a mast with rags on it. s = her length"""
	from storm import membrane
	kit.R.seed(seed)
	M = Matrix.Translation(V(c)) @ Euler([math.radians(q) for q in (pitch, roll, yaw)]).to_matrix().to_4x4()
	T = lambda *q: M @ V(*[x * s for x in q])
	N = lambda *q: (M.to_3x3() @ V(*q)).normalized()
	W = lambda t: 0.155 * wide * math.sin(math.pi * (0.10 + 0.80 * t)) ** 0.55 * (0.35 + 0.65 * step(-0.02, 0.35, t))
	Z = lambda t: 0.10 * (2 * t - 0.9) ** 2
	for sx in (-1, 1):
		for r_ in range(4):
			k = r_ / 3
			t0, t1 = (0.0, 1.0) if r_ != 2 else (0.0, rnd(0.50, 0.72))
			pts, nr = [], []
			for i in range(8):
				t = t0 + (t1 - t0) * i / 7
				w = W(t) * (0.42 + 0.58 * k ** 0.6)
				pts.append(T(sx * w, -0.5 + t, -0.15 + 0.17 * k + Z(t)))
				nr.append(N(sx, -0.25 * (1 - t), -0.35 * (1 - k)))
			slab(p, cols[r_ % 2], pts, nr, 0.062 * s, 0.016 * s, 0.012 * s, rnd(0.42, 0.72))
		slab(p, "timber", [T(sx * (W(i / 9) + 0.006), -0.5 + i / 9, 0.045 + Z(i / 9)) for i in range(10)], (0, 0, 1), 0.030 * s, 0.022 * s, 0.0, 0.85)
		for i in range(7):
			t = 0.16 + 0.115 * i
			h = rnd(0.03, 0.10)
			tube(p, "timber_dark", [T(sx * W(t), -0.5 + t, -0.02 + Z(t)), T(sx * W(t) * 1.02, -0.5 + t, 0.05 + h + Z(t))], 0.010 * s, n=4)
	for i in range(8):
		t = 0.14 + 0.10 * i
		if i in (4,) or (not deck and i not in (2, 6)):
			continue
		slab(p, "wood_dark", [T(-W(t) * 0.92, -0.5 + t, 0.012 + Z(t) * 0.8), T(W(t) * 0.92, -0.5 + t, 0.012 + Z(t) * 0.8)], N(0, 0, 1), 0.085 * s, 0.012 * s, 0.01 * s, rnd(0.55, 0.85))
	tube(p, "timber", [T(0, -0.48, -0.14), T(0, -0.54, 0.02), T(0, -0.60, 0.16), T(0, -0.82, 0.30)], [0.018 * s, 0.020 * s, 0.018 * s, 0.008 * s], n=5)
	for m in range(masts):
		y = -0.06 if masts == 1 else (-0.22 + 0.42 * m)
		h = 0.86 if m == 0 else 0.62
		top = (rnd(-0.05, 0.05), y + rnd(-0.03, 0.06), h)
		tube(p, "timber", [T(0, y, -0.05), T(top[0] * 0.5, (y + top[1]) / 2, h * 0.5), T(*top)], [0.020 * s, 0.016 * s, 0.008 * s], n=6)
		for f, w in ((0.52, 0.27), (0.80, 0.17)):
			q = (top[0] * f, y + (top[1] - y) * f, h * f)
			lean = rnd(-0.05, 0.05)
			tube(p, "timber", [T(q[0] - w, q[1], q[2] + lean), T(q[0], q[1], q[2]), T(q[0] + w, q[1], q[2] - lean)], [0.006 * s, 0.011 * s, 0.006 * s], n=5)
			if sail and (f < 0.6 or m == 0):
				membrane(p, T(q[0] - w * 0.8, q[1], q[2] + lean * 0.8 - 0.01), T(q[0] - w * 0.55, q[1] - 0.05, q[2] - 0.21), T(q[0] + w * 0.75, q[1], q[2] - lean * 0.8 - 0.01), T(q[0] + w * 0.35, q[1] - 0.05, q[2] - 0.12 - 0.12 * rnd(0, 1)), ("sail_torn",), ((0.45, 0.30), (0.62, 0.68), (0.86, 0.45)), 0.02 * s, 0.42, 0.22, 8, 7, seed=seed + m)
		for sx in (-1, 1):
			for b in (-0.12, 0.12):
				tube(p, "rope", [T(top[0] * 0.8, y + (top[1] - y) * 0.8, h * 0.8), T(sx * W(0.5 + y + b) * 0.95, y + b, 0.05)], 0.0032 * s, n=3)
	if masts:
		tube(p, "rope", [T(0, -0.05, 0.80), T(0, -0.80, 0.29)], 0.0032 * s, n=3)


def diamonds(p, mat, f, nu, nv, col, wrap=True, out=None, skip=None):
	"""a surface f(i, k) made of real diamonds, row upon row: nu rows of nv columns (nv even). col(row, column) paints each"""
	bm = bmesh.new()
	pl = bm.loops.layers.float_vector.new("paint")
	vs = {}
	def at(i, k):
		k2 = k % nv if wrap else k
		if (i, k2) not in vs:
			vs[(i, k2)] = bm.verts.new(V(f(i, k2)))
		return vs[(i, k2)]
	for i in range(nu + 1):
		for k in range(0 if wrap else 0, nv if wrap else nv + 1):
			if (i + k) % 2 == 0:
				continue
			cs = [(i - 1, k), (i, k + 1), (i + 1, k), (i, k - 1)]
			cs = [c for c in cs if 0 <= c[0] <= nu and (wrap or 0 <= c[1] <= nv)]
			if len(cs) < 3 or (skip and skip(i, k)):
				continue
			q = []
			for c in cs:
				v = at(*c)
				if v not in q:
					q.append(v)
			if len(q) < 3:
				continue
			try:
				fc = bm.faces.new(q)
			except ValueError:
				continue
			fc.normal_update()
			if out and fc.normal.dot(out(fc.calc_center_median())) < 0:
				fc.normal_flip()
			c = col(i, k)
			for l in fc.loops:
				l[pl] = c
	kit._put(p, bm, mat, (0, 0, 0), (0, 0, 0), 1.0, False)


# ------------------------------------------------------------------ tentacles
def sucker(p, q, n, r, mat="shell_skin", col=(0.66, 0.55, 0.58), dark=(0.30, 0.17, 0.24)):
	n = V(n).normalized()
	t = n.cross(V(0, 0, 1) if abs(n.z) < 0.9 else V(1, 0, 0)).normalized()
	b = n.cross(t)
	prof = ((1.0, -0.10, col), (1.02, 0.26, col), (0.62, 0.36, col), (0.42, 0.10, dark), (0.0, 0.08, dark))
	grid = [[V(q) + (t * math.cos(k * math.tau / 8) + b * math.sin(k * math.tau / 8)) * r * w + n * r * h for k in range(8)] for w, h, _ in prof]
	lay(p, mat, grid, [[c] * 8 for _, _, c in prof], wrap=True, out=lambda c: n + (c - V(q)) * 0.2)


def tentacle(name, parent, pts, r, paint, segs=3, suck=None, tip=0.10, every=0.55, nv=12, up=(0, 0, 1), mat="shell_skin", power=0.9, two=True):
	"""a tentacle in rigid pieces, each hanging from the one before. suck(t) = the side its suckers are on, t from root to tip.
	Returns the names of its parts, and at(t, a, lift) for laying things on it with the part they belong to"""
	line = curve([tuple(q) for q in pts], 120)
	rad = lambda t: r * (tip + (1 - tip) * (1 - t) ** power)
	at = lambda t: V(line[min(120, max(0, int(round(t * 120))))])
	names, skins = [], []
	par = parent
	for k in range(segs):
		nm = name if segs == 1 else "%s_%d" % (name, k)
		t0, t1 = k / segs, (k + 1) / segs
		part(nm, par, at(t0))
		par = nm
		names.append(nm)
		a, b = max(0.0, t0 - 0.05), min(1.0, t1 + 0.03)
		rows = []
		for i in range(10):
			t = a + (b - a) * i / 9
			q = at(t)
			w = rad(t) * (0.95 if (i == 0 and k) or (i == 9 and k < segs - 1) else 1.0)
			rows.append((q.x, q.y, q.z, w, w, w))
		sk = Skin(rows, up=up, fine=60)
		skins.append((sk, a, b))
		sk.lay(nm, mat, paint, max(8, int(26 / segs) + 4), nv, caps=True)
		if suck:
			t = max(t0, 0.06) + 0.01
			row = 0
			while t < min(t1, 0.97):
				w = rad(t)
				q = at(t)
				d = (at(min(1, t + 0.01)) - at(max(0, t - 0.01))).normalized()
				o = V(suck(t))
				o = (o - d * o.dot(d)).normalized()
				side = d.cross(o)
				for sg in ((-1, 1) if two else (0,)):
					n = (o + side * sg * 0.50).normalized()
					sucker(nm, q + d * w * 0.35 * sg + n * w * 0.96, n, w * 0.34)
				L = sum((at((j + 1) / 40) - at(j / 40)).length for j in range(40))
				t += w * every * 1.7 / max(0.2, L)
	def on(t, a, lift=0.0):
		k = min(segs - 1, int(t * segs))
		sk, u0, u1 = skins[k]
		return sk.at((t - u0) / (u1 - u0), a, lift)
	return names, on


def hanging(p, mat, f, nu, nv, paint, back=None, fringe=0.0, fringe_cols=((0.62, 0.42, 0.13), (0.38, 0.235, 0.07)), out=None, holes=()):
	"""cloth hanging from f(u, v), u across and v down, painted by paint(u, v, point), lined with back, with a fringe on its lower edge"""
	grid = [[V(f(i / nu, j / nv)) for i in range(nu + 1)] for j in range(nv + 1)]
	cols = [[paint(i / nu, j / nv, grid[j][i]) for i in range(nu + 1)] for j in range(nv + 1)]
	gone = lambda j, i: any(((i + 0.5) / nu - hu) ** 2 / wu ** 2 + ((j + 0.5) / nv - hv) ** 2 / wv ** 2 < 1 + 0.5 * noise.noise(V(i * 0.9, j * 0.9, hu * 9)) for hu, hv, wu, wv in holes)
	lay(p, mat, grid, cols, out=out, crisp=(lambda j, i: False if gone(j, i) else None) if holes else None)
	inner = [[q - (V(out(q)).normalized() * 0.022 if out else V(0, 0.02, 0)) for q in row] for row in grid]
	lay(p, mat, inner, [[tuple(x * 0.42 for x in c) if not back else back for c in row] for row in cols], out=(lambda c: -V(out(c))) if out else None, crisp=(lambda j, i: False if gone(j, i) else None) if holes else None)
	if fringe:
		hem = grid[-1]
		m = 3
		top, low = [], []
		for i in range(nu):
			for k in range(m):
				q = hem[i].lerp(hem[i + 1], k / m)
				top.append(q + V(0, 0, 0.012))
				o = V(out(q)).normalized() if out else V(0, -1, 0)
				low.append(q - V(0, 0, fringe * (1.0 if (i * m + k) % 2 else 0.86) * rnd(0.9, 1.08)) + o * 0.018 * ((i * m + k) % 2))
		lay(p, mat, [top, low], smooth=False, out=out, crisp=lambda i, j: tuple(x * (1.0 + 0.25 * (j % 3)) for x in fringe_cols[j % 2]))
		lay(p, mat, [[q - (V(out(q)).normalized() if out else V(0, -1, 0)) * 0.012 for q in row] for row in (top, low)], smooth=False, out=(lambda c: -V(out(c))) if out else None, crisp=lambda i, j: fringe_cols[1])
	return grid


def tassel(p, a, s=1.0, mat="cloth_gold"):
	a = V(a)
	lathe(p, mat, [(0.0, 0.0), (0.035 * s, -0.01 * s), (0.055 * s, -0.05 * s), (0.030 * s, -0.09 * s), (0.045 * s, -0.11 * s), (0.075 * s, -0.27 * s), (0.0, -0.265 * s)], a, n=9, smooth=False)


kit.PAL.update({"cloth_gold": ((0.62, 0.42, 0.13), 0.70, 0.0, None, 0, 0.0)})


# ------------------------------------------------------------------ knitting, and snow
KNIT = {"r": (0.56, 0.075, 0.060), "b": (0.085, 0.150, 0.265), "c": (0.84, 0.76, 0.58), "o": (0.70, 0.20, 0.08)}
TAIL = ("cccccccccccccccccccccccccccccccccc",
	"crrrrrrrrrrrcrrrrrrrrrcrrrrrrrrrrc",
	"crrrrrcrrrrcrcrrrrrrrcrcrrrrcrrrrc",
	"crrrrcrcrrrrcrrrrrrrrrcrrrrcrcrrrc",
	"crrrrrcrrrrrrrrrrrrrrrrrrrrrcrrrrc",
	"cccccccccccccccccccccccccccccccccc",
	"cbbbbbcbbbbbbcbbbbbbbcbbbbbbcbbbbc",
	"cbbbbcrcbbbbcrcbbbbbcrcbbbbcrcbbbc",
	"cbbbcrrrcbbcrrrcbbbcrrrcbbcrrrcbbc",
	"cbbcrrcrrccrrcrrcbcrrcrrccrrcrrcbc",
	"cbbbcrrrcbbcrrrcbbbcrrrcbbcrrrcbbc",
	"cbbbbcrcbbbbcrcbbbbbcrcbbbbcrcbbbc",
	"cbbbbbcbbbbbbcbbbbbbbcbbbbbbcbbbbc",
	"cccccccccccccccccccccccccccccccccc",
	"crrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrc",
	"crrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrc")


def knit(u, v, jit=0.10):
	"""one stitch of the pattern: u from the root out, v from edge to edge"""
	if u > 0.93 or v < 0.05 or v > 0.95:
		c = KNIT["c"]
	else:
		row = TAIL[min(len(TAIL) - 1, int((1 - u) * len(TAIL)))]
		c = KNIT[row[min(len(row) - 1, int(v * len(row)))]]
	k = rnd(1 - jit, 1 + jit)
	return tuple(x * k for x in c)


def snowflake(p, at, u, a, r, col=(0.88, 0.86, 0.80), mat="shell_skin", lift=0.004):
	"""six arms, each with two pairs of barbs"""
	su, sa = scale_of(at, u, a)
	turn = rnd(0, 1)
	bm = bmesh.new()
	pl = bm.loops.layers.float_vector.new("paint")
	nn = at(u, a, 0)[1]
	def bar(x0, y0, x1, y1, w):
		d = V(x1 - x0, y1 - y0, 0).normalized()
		s = V(-d.y, d.x, 0) * w * 0.5
		f = bm.faces.new([bm.verts.new(at(min(1, max(0, u + q.x / su)), a + q.y / sa, lift)[0]) for q in (V(x0, y0, 0) - s, V(x1, y1, 0) - s, V(x1, y1, 0) + s, V(x0, y0, 0) + s)])
		f.normal_update()
		if f.normal.dot(nn) < 0:
			f.normal_flip()
		for l in f.loops:
			l[pl] = col
	for k in range(6):
		t = turn + k * math.pi / 3
		c, s_ = math.cos(t), math.sin(t)
		bar(0, 0, c * r, s_ * r, r * 0.13)
		for q, L in ((0.45, 0.34), (0.70, 0.24)):
			for sg in (-1, 1):
				t2 = t + sg * 0.9
				bar(c * r * q, s_ * r * q, c * r * q + math.cos(t2) * r * L, s_ * r * q + math.sin(t2) * r * L, r * 0.10)
	kit._put(p, bm, mat, (0, 0, 0), (0, 0, 0), 1.0, False)


# ------------------------------------------------------------------ bark, leaves, moss, scales and pipes
BARK, BARK_L, BARK_D, MOSS = (0.300, 0.200, 0.155), (0.470, 0.345, 0.275), (0.135, 0.085, 0.070), (0.330, 0.310, 0.070)


def bark(q, u, a, n, twist=3.0, k=6, moss=0.5):
	w = math.sin(a * k + u * twist * math.tau + 1.6 * noise.noise(V(q) * 1.4))
	c = mix(BARK, BARK_L, step(0.1, 0.9, w) * 0.75)
	c = mix(c, BARK_D, step(-0.35, -0.95, w) * 0.85)
	c = mix(c, (0.34, 0.20, 0.24), step(0.15, 0.5, fbm(q, 1.1, 5.0)) * 0.35)
	if moss and n is not None:
		c = mix(c, MOSS, step(0.45, 0.95, n.z + fbm(q, 2.2, 9.0) * 0.9) * moss)
	return c


def trunk(p, rows, twist=3.0, k=6, deep=0.14, nu=None, nv=26, moss=0.5, caps=True, up=(0, 1, 0), mat="wood_skin", fine=90, rough=0.05):
	"""a limb of wood, wound like a rope. rows = [(x, y, z, r)...]"""
	rw = [(*q[:3], q[3], q[3], q[3]) for q in rows]
	def b(u, a, q):
		r = 0.5 * (rows[0][3] + rows[-1][3]) if len(rows) < 3 else rows[min(len(rows) - 1, int(u * len(rows)))][3]
		return r * (deep * math.sin(a * k + u * twist * math.tau + 1.6 * noise.noise(q * 1.4)) + rough * 2.0 * noise.noise(q * (1.2 / max(0.08, r)) * 0.8))
	sk = Skin(rw, up=up, bump=b, fine=fine)
	L = sum((V(rows[i + 1][:3]) - V(rows[i][:3])).length for i in range(len(rows) - 1))
	sk.lay(p, mat, lambda q, u, a, n: bark(q, u, a, n, twist, k, moss), nu or max(6, int(L / (0.07 + 0.28 * sum(q[3] for q in rows) / len(rows)))), nv, caps=caps)
	return sk


def leaves(p, c, rx, ry, rz, n, size, cols, mat="flesh_skin", droop=0.3, points=5, up_only=True, core=None):
	"""a clump of pointed leaves over a flat dome, each lying outwards, darker underneath"""
	c = V(c)
	if core:
		egg = [[c + V(math.cos(j * math.tau / 10) * rx * 0.84 * math.cos(e), math.sin(j * math.tau / 10) * ry * 0.84 * math.cos(e), rz * 0.70 * math.sin(e) - rz * 0.12) for j in range(10)] for e in (-1.45, -0.8, -0.2, 0.35, 0.9, 1.45)]
		lay(p, mat, egg, [[core] * 10 for _ in egg], wrap=True, caps=True, out=lambda q: q - c)
	bm = bmesh.new()
	pl = bm.loops.layers.float_vector.new("paint")
	g = math.pi * (3 - math.sqrt(5))
	t0 = rnd(0, 6)
	for i in range(n):
		z = 1 - (i + 0.5) / n * 1.12
		r = math.sqrt(max(0.0, 1 - z * z))
		a = g * i + t0
		d = V(math.cos(a) * r, math.sin(a) * r, z)
		q = c + V(d.x * rx, d.y * ry, d.z * rz) * rnd(0.88, 1.08)
		o = V(d.x, d.y, 0.0)
		o = o.normalized() if o.length > 0.05 else V(math.cos(a), math.sin(a), 0)
		o = (o + V(rnd(-0.5, 0.5), rnd(-0.5, 0.5), -droop * (1 - max(0, z)))).normalized()
		nn = (V(d.x * 0.45, d.y * 0.45, 1.0)).normalized()
		s_ = o.cross(nn).normalized()
		nn = s_.cross(o)
		sz = size * rnd(0.78, 1.25)
		base = cols[int(rnd(0, len(cols) - 0.001))]
		k = 0.62 + 0.50 * max(0.0, (z + 0.15) / 1.15)
		pts = [q - o * sz * 0.30]
		m = points
		if points == 1:                     # one broad glossy leaf, folded along the middle
			pts = [q - o * sz * 0.5] + [q + o * sz * x + s_ * sz * y - nn * sz * (0.05 + 0.10 * max(0, x)) for x, y in ((-0.15, 0.27), (0.30, 0.30), (0.75, 0.13), (1.0, 0.0), (0.75, -0.13), (0.30, -0.30), (-0.15, -0.27))]
			m = 0
		for j in range(m):
			an = math.radians(-100 + 200 * j / (m - 1))
			w = (1.0 - 0.42 * abs(an) / 1.75)
			if j:
				am = math.radians(-100 + 200 * (j - 0.5) / (m - 1))
				pts.append(q + (o * math.cos(am) + s_ * math.sin(am)) * sz * 0.40)
			pts.append(q + (o * math.cos(an) + s_ * math.sin(an)) * sz * w - nn * sz * 0.10)
		hub = bm.verts.new(q + nn * sz * 0.08)
		vs = [bm.verts.new(x) for x in pts]
		for j in range(len(vs)):
			f = bm.faces.new((hub, vs[j], vs[(j + 1) % len(vs)]))
			f.normal_update()
			if f.normal.dot(nn) < 0:
				f.normal_flip()
			b = tuple(min(1, x * k * (1.12 if j % 2 else 0.92)) for x in base)
			for l in f.loops:
				l[pl] = b if l.vert is not hub else tuple(x * 0.80 for x in b)
	kit._put(p, bm, mat, (0, 0, 0), (0, 0, 0), 1.0, False)


def oldman(p, a, L, w=0.16, n=3, col=((0.42, 0.44, 0.30), (0.58, 0.58, 0.42)), out=(0, 0, 0), mat="flesh_skin", both=True):
	"""grey moss hanging down in ragged strips"""
	a = V(a)
	for k in range(n):
		an = rnd(0, 3.14)
		d = V(math.cos(an), math.sin(an) * 0.6, 0)
		o = a + V(rnd(-0.5, 0.5), rnd(-0.5, 0.5), 0) * w * (n > 1)
		l_ = L * rnd(0.62, 1.12)
		m = max(4, int(l_ / 0.09))
		rows, cr = [], []
		for i in range(m + 1):
			t = i / m
			ww = w * 0.5 * (math.sin(math.pi * min(1, t + 0.22)) ** 0.7 * 0.9 + 0.08) * (1.25 if i % 2 else 0.66) * (1 - t * 0.55)
			q = o + V(out) * t - V(0, 0, l_ * t) + V(0.02 * math.sin(i * 1.3 + k), 0.02 * math.cos(i * 1.1), 0)
			rows.append([q - d * ww, q + V(-d.y, d.x, 0) * 0.018, q + d * ww])
			c = mix(col[0], col[1], (0.25 + 0.75 * t) * (1.0 if i % 2 else 0.6))
			cr.append([c, mix(c, col[1], 0.4), c])
		f = V(-d.y, d.x, 0)
		lay(p, mat, rows, cr, smooth=False, out=lambda c, f=f: f)
		if both:
			lay(p, mat, [[q - f * 0.012 for q in r_] for r_ in rows], cr, smooth=False, out=lambda c, f=f: -f)


def scales(p, sk, u0, u1, nu, angs, L, w, paint, mat="shell_skin", lift=0.03, stagger=True, tip=0.35, size=None):
	"""rows of overlapping plates laid along a skin, each raised at its back edge with a worn rim. angs = the angles round the body"""
	bm = bmesh.new()
	pl = bm.loops.layers.float_vector.new("paint")
	el = bm.faces.layers.int.new("edge")
	for i in range(nu):
		u = u0 + (u1 - u0) * (i + 0.5) / nu
		for j, a in enumerate(angs):
			aa = a + ((angs[1] - angs[0]) * 0.5 if stagger and i % 2 and len(angs) > 1 else 0.0)
			su, sa = scale_of(sk.at, u, aa)
			k = size(u, aa) if size else 1.0
			if k <= 0.05:
				continue
			hl, hw = L * k * 0.5, w * k * 0.5
			def P_(x, y, z):
				q, n = sk.at(min(1.0, max(0.0, u + x / su)), aa + y / sa, z)
				return q
			f0, f1 = P_(-hl, -hw * 0.92, 0.004), P_(-hl, hw * 0.92, 0.004)
			m0, m1, b = P_(hl * 0.45, -hw, lift * k), P_(hl * 0.45, hw, lift * k), P_(hl * (1 + tip), 0, lift * k * 1.35)
			c = P_(0.0, 0.0, lift * k * 1.15)
			lo = [P_(hl * 0.40, -hw * 0.95, 0.0), P_(hl * (0.92 + tip), 0, 0.0), P_(hl * 0.40, hw * 0.95, 0.0)]
			nn = sk.at(u, aa)[1]
			g = rnd(0.82, 1.18)
			q0 = sk.at(u, aa)[0]
			col = tuple(x * g for x in paint(q0, u, aa, nn))
			rim = tuple(min(1, x * 1.55 + 0.03) for x in col)
			for tri, cc in (((f0, f1, c), (col, col, col)), ((f1, m1, c), (col, rim, col)), ((m1, b, c), (rim, rim, col)), ((b, m0, c), (rim, rim, col)), ((m0, f0, c), (rim, col, col))):
				f = bm.faces.new([bm.verts.new(x) for x in tri])
				f.normal_update()
				if f.normal.dot(nn) < 0:
					f.normal_flip()
				look = {id(v): cc[n] for n, v in enumerate(f.verts)}
				for l in f.loops:
					# colours follow the corners, whichever way round the face went
					best = min(range(3), key=lambda n: (l.vert.co - tri[n]).length_squared)
					l[pl] = cc[best]
			for q4 in ((m0, b, lo[1], lo[0]), (b, m1, lo[2], lo[1])):
				f = bm.faces.new([bm.verts.new(x) for x in q4])
				f.normal_update()
				if f.normal.dot(f.calc_center_median() - q0) < 0:
					f.normal_flip()
				f[el] = 1
				for l in f.loops:
					l[pl] = tuple(x * 0.7 for x in rim)
	kit._put(p, bm, mat, (0, 0, 0), (0, 0, 0), 1.0, False)


def pipe(p, a, d, L, r, paint, inside=(0.055, 0.035, 0.025), mat="wood_skin", n=14, rag=0.05, flare=0.0, wall=0.16, mouth=None, rings=6, rim=None, up=(0, 1, 0), bend=(0, 0, 0)):
	"""an open pipe standing on a: outside, a ragged rim and a dark inside. mouth = height of a slot cut in its front, like an organ pipe"""
	a, d = V(a), V(d).normalized()
	s = d.cross(V(up)).normalized()
	t = s.cross(d).normalized()
	k0 = rnd(0, 9)
	def at(h, j, w):
		an = j * math.tau / n
		rr = r * (1 + flare * h ** 3) * w
		return a + d * L * h + V(bend) * h * h + (s * math.cos(an) + t * math.sin(an)) * rr
	top = [1.0 + rag * noise.noise(V(math.cos(j * math.tau / n) * 1.8, math.sin(j * math.tau / n) * 1.8, k0)) * 1.6 for j in range(n)]
	out = [[at(top[j] * i / rings, j, 1.0) for j in range(n)] for i in range(rings + 1)]
	inn = [[at(top[j] - 0.35 * i * min(1.0, 2.2 * r / L), j, 1.0 - wall) for j in range(n)] for i in range(3)]
	cen = lambda c: a + d * (c - a).dot(d)
	lay(p, mat, out, [[paint(out[i][j], i / rings, j * math.tau / n) for j in range(n)] for i in range(rings + 1)], wrap=True, out=lambda c: c - cen(c))
	rc = rim or tuple(min(1, x * 1.35) for x in paint(out[rings][0], 1.0, 0.0))
	lay(p, mat, [out[rings], inn[0]], wrap=True, smooth=False, out=lambda c: d, crisp=lambda i, j: tuple(x * (0.9 + 0.2 * (j % 2)) for x in rc))
	lay(p, mat, inn, [[mix(rc, inside, 0.55 * i + 0.25)] * n for i in range(3)], wrap=True, out=lambda c: cen(c) - c)
	c = a + d * L * (1.0 - 0.7 * min(1.0, 2.2 * r / L)) + V(bend) * 0.8
	lay(p, mat, [inn[2], [c] * n], wrap=True, out=lambda q: d, crisp=lambda i, j: tuple(x * 0.5 for x in inside))
	if mouth is not None:
		q = a + d * L * mouth
		f = -t
		slab(p, "black", [q - d * r * 0.42 + f * r * 0.93, q + d * r * 0.42 + f * r * 0.93], f, r * 0.95, 0.018, 0.0)
		slab(p, mat, [q + d * r * 0.40 + f * r * 0.96, q + d * r * 0.72 + f * r * 0.92], f, r * 1.05, 0.03, 0.0, 1.0)
