"""Set pieces for the last three islands, from the pictures: the salvage yard, the pear tree with letters in it, and the abbey with the round
window. Front = -Y, towards the camera."""
from kit import *
import kit
from critter import *
from skin import *
from towers import beam, bolt, lashing, around
from towers2 import anchor
from people import lantern_big
from buildings import barrel_on, crate_on, coil
from pieces5 import *
import pieces5
X = None

IVY = [(0.165, 0.265, 0.040), (0.240, 0.350, 0.055), (0.120, 0.200, 0.035), (0.330, 0.400, 0.075)]
PEARLEAF = [(0.150, 0.260, 0.045), (0.215, 0.345, 0.060), (0.110, 0.200, 0.040), (0.290, 0.400, 0.080)]


def ivy(p, a, L, w=0.35, n=26, size=0.15, out=(0, -1, 0.2), top=True):
	"""ivy over an edge at a, hanging down L"""
	a, o = V(a), V(out).normalized()
	if top:
		leaves(p, a + V(0, 0, 0.03), w, w * 0.6, 0.13, n, size, IVY, "leaf_mangrove", 0.3, 5)
	s = V(-o.y, o.x, 0)
	s = s.normalized() if s.length > 1e-3 else V(1, 0, 0)
	for k in range(max(2, int(w * 7))):
		x = (k / max(1, int(w * 7) - 1) - 0.5) * 2 * w * 0.85
		l_ = L * rnd(0.45, 1.05)
		m = max(3, int(l_ / 0.14))
		for i in range(m):
			t = (i + 0.5) / m
			q = a + s * (x + 0.04 * math.sin(i * 1.7 + k)) + o * (0.05 + 0.02 * math.sin(i)) - V(0, 0, l_ * t)
			leaves(p, q, 0.07, 0.03, 0.05, 2, size * rnd(0.75, 1.05), IVY, "leaf_mangrove", 0.8, 5)


def poppy(p, c, h=0.42, r=0.13, petal=(0.56, 0.045, 0.025)):
	"""one poppy, wide open"""
	c = V(c)
	top = c + V(rnd(-0.08, 0.08), rnd(-0.08, 0.08), h)
	tube(p, "leaf_mangrove", [c, c.lerp(top, 0.6) + V(0.02, 0, 0), top], 0.009, n=4)
	n = V(rnd(-0.35, 0.35), rnd(-0.6, -0.1), 1).normalized()
	s = n.orthogonal().normalized()
	u = n.cross(s)
	for k in range(5):
		a = k * math.tau / 5 + 0.3
		o = s * math.cos(a) + u * math.sin(a)
		t = s * -math.sin(a) + u * math.cos(a)
		g = [[top, top], [top + o * r * 0.6 - t * r * 0.52 + n * r * 0.18, top + o * r * 0.6 + t * r * 0.52 + n * r * 0.18], [top + o * r - t * r * 0.30 + n * r * 0.35, top + o * r + t * r * 0.30 + n * r * 0.35]]
		k_ = rnd(0.85, 1.25)
		for sg in (1, -1):
			lay(p, "flesh_skin", g, [[tuple(x * 0.35 for x in petal)] * 2, [tuple(x * k_ for x in petal)] * 2, [tuple(min(1, x * 1.5 * k_) for x in petal)] * 2], smooth=False, out=lambda q, sg=sg: n * sg)
	sphere(p, "coal", r * 0.24, top + n * 0.012, scale=(1, 1, 0.6), seg=7, rings=5)


def pc_poppies(pc):
	p = pc.name
	kit.R.seed(int(abs(pc.x * 31 + pc.z * 17)) + 3)
	leaves(p, (0, 0, pc.ground(0, 0) + 0.10), 0.55, 0.42, 0.16, 34, 0.22, PEARLEAF, "leaf_mangrove", 0.3, 5)
	for k in range(9):
		a, r = rnd(0, 6.28), rnd(0.05, 0.55)
		q = V(math.cos(a) * r, math.sin(a) * r * 0.8, 0)
		q.z = pc.ground(q.x, q.y)
		poppy(p, q, rnd(0.34, 0.60), rnd(0.13, 0.18))


# ------------------------------------------------------------------ The Salvage Yard
def scroll_end(p, c, r, w, turns, start, hand, mat, plane=((0, 1, 0), (0, 0, 1)), depth=0.20, shrink=0.80):
	"""a carved scroll, like the top of a violin"""
	c, a, b = V(c), V(plane[0]), V(plane[1])
	n = a.cross(b).normalized()
	pts = []
	for i in range(27):
		t = i / 26
		an = start + hand * t * turns * math.tau
		pts.append(c + (a * math.cos(an) + b * math.sin(an)) * r * (1 - 0.84 * t ** shrink))
	for sg in (0,):
		slab(p, mat, pts, [q - c for q in pts], [depth * (1 - 0.35 * i / 26) for i in range(27)], w, 0.0, 1.0)
	sphere(p, mat, w * 0.9, c, scale=(depth / w * 0.75, 1, 1), seg=10, rings=7)
	return pts[0]


def pc_ship_bow(pc):
	"""the front third of a ship, stood in the rocks: a carved scroll for a prow, ports, and ribs where the rest of her was"""
	p = pc.name
	red = pc.sign
	kit.R.seed(4 if red else 9)
	L, H = 3.4, 3.3
	def at(t, s, sy):
		"""t from the stem back, s up the side"""
		w = 1.30 * (min(1.0, t * 1.15) ** 0.70) * (0.18 + 0.82 * s ** 0.60)
		y = -L * 0.5 + L * t - 0.95 * (1 - t) ** 2 * s ** 1.6 + 0.75 * (1 - s) * (1 - t) ** 2
		return V(sy * w, y, -0.5 + H * (s ** 1.05) * (0.86 + 0.34 * (1 - t) ** 2))
	cols = ("wood_wine", "sail", "wood_wine") if red else ("wood_sea", "wood_sea", "wood_sea2")
	for sy in (-1, 1):
		for j in range(10):
			s0, s1 = j / 10, (j + 1) / 10
			end = rnd(0.70, 1.0) - (0.16 if j > 7 else 0)
			pts, nr, ws = [], [], []
			for i in range(11):
				t = end * i / 10
				a, b = at(t, s0, sy), at(t, s1, sy)
				pts.append((a + b) / 2)
				nr.append(V(sy, -1.3 * (1 - t) ** 2, -0.4 * (1 - s1)))
				ws.append((b - a).length * 1.08 + 0.01)
			slab(p, cols[j % 3] if j not in (0, 1) else "timber_dark", pts, nr, ws, 0.075, 0.05, rnd(0.78, 1.12))
		for s_, w in ((1.0, 0.20), (0.66, 0.11)):
			slab(p, "timber_gold", [at(0.94 * i / 14, s_, sy) + V(sy * 0.06, 0, 0.02) for i in range(15)], (0, 0, 1) if s_ == 1.0 else V(sy, -0.4, 0), w, 0.09, 0.0, rnd(0.9, 1.05))
		for t in (0.30, 0.55):
			c = at(t, 0.80, sy) + V(sy * 0.045, -0.02, 0)
			n = V(sy, -1.0 * (1 - t) ** 2, -0.05).normalized()
			cyl(p, "black", 0.135, 0.03, c, n=16, rot=rot_to(n))
			torus(p, "brass_old", 0.155, 0.040, c + n * 0.03, rot=rot_to(n), seg=18, segr=6)
		for k in range(4):
			t = 0.48 + 0.14 * k
			q = at(t, 0.92, sy)
			beam(p, q - V(sy * 0.10, 0, 0.8), q + V(sy * -0.08, 0, rnd(0.30, 0.75)), 0.15, 0.13, "timber_dark", up=(0, 1, 0))
	st = [at(0.0, s_, 1) * 1.0 for s_ in [i / 8 for i in range(9)]]
	st = [V(0, q.y - 0.05, q.z) for q in st]
	top = st[-1]
	pts = [tuple(q) for q in st] + [(0, top.y - 0.10, top.z + 0.45), (0, top.y - 0.04, top.z + 0.85)]
	pts = [V(*q) for q in curve(pts, 20)]
	slab(p, "timber_gold", pts, [V(0, -1, 0.25)] * 21, [0.30 - 0.004 * i for i in range(21)], 0.20, 0.0, 1.0)
	scroll_end(p, V(0, top.y + 0.30, top.z + 0.90), 0.40, 0.17, 1.35, math.pi, -1, "timber_gold", ((0, 1, 0), (0, 0, 1)), 0.32)
	for k in range(9):
		t = 0.08 + 0.09 * k
		w = at(t, 0.86, 1).x * 2
		if k not in (3, 6):
			box(p, "timber", (w * 0.95, 0.24, 0.07), (0, at(t, 0.86, 1).y, at(t, 0.86, 1).z), (rnd(-2, 2), 0, rnd(-3, 3)), bevel=0.012, tint=rnd(0.7, 1.0))
	ivy(p, at(0.62, 1.0, -1) + V(0, 0, 0.05), 0.8, 0.4, 20, 0.17, (-1, -0.4, 0.2))
	for k in range(7):
		barn_patch(p, Dome((rnd(-0.5, 0.5), -L * 0.35, 0.3), (0.5, 0.4, 0.4)), (rnd(-1, 1), -1, 0.1), 3, 0.07, 0.3)


def pc_yard_crane(pc):
	"""a timber crane on a stone foot, with a drum and a hook"""
	p = pc.name
	g = pc.ground(0, 0)
	for k in range(4):
		for j in range(3):
			for i in range(3):
				if k < 3 or (i, j) != (1, 1):
					box(p, "stone", (0.60, 0.56, 0.30), ((i - 1) * 0.62 + 0.05 * (k % 2), (j - 1) * 0.58, g - 0.10 + 0.31 * k), (0, 0, rnd(-3, 3)), bevel=0.05, tint=rnd(0.80, 1.08)) if k < 3 else None
	z0 = g + 0.68
	for sx in (-1, 1):
		for sy in (-1, 1):
			beam(p, (sx * 0.62, sy * 0.52, z0), (sx * 0.26, sy * 0.24, z0 + 2.45), 0.20, 0.20, "timber_gold", up=(0, 1, 0))
		for k, z in enumerate((0.55, 1.25, 1.95)):
			w = 0.62 - 0.36 * z / 2.45
			beam(p, (sx * w, -0.5 + 0.1 * k, z0 + z), (sx * w, 0.5 - 0.1 * k, z0 + z), 0.12, 0.13, "timber_gold")
		beam(p, (sx * 0.60, -0.50, z0 + 0.1), (sx * 0.40, 0.36, z0 + 1.30), 0.09, 0.10, "timber_gold", up=(1, 0, 0))
	for sy in (-1, 1):
		beam(p, (-0.60, sy * 0.50, z0 + 0.1), (0.36, sy * 0.36, z0 + 1.40), 0.09, 0.10, "timber_gold", up=(0, 1, 0))
	brass_corner(p, (0, 0, z0 + 2.52), (0.86, 0.72, 0.42))
	beam(p, (1.15, 0, z0 + 2.82), (-3.05, 0, z0 + 3.02), 0.40, 0.42, "timber_gold")
	brass_corner(p, (-2.95, 0, z0 + 3.02), (0.36, 0.50, 0.52))
	brass_corner(p, (0.95, 0, z0 + 2.83), (0.30, 0.50, 0.50))
	beam(p, (-0.30, 0, z0 + 1.55), (-1.55, 0, z0 + 2.78), 0.18, 0.18, "timber_gold", up=(0, 1, 0))
	for x in (-2.0, -0.6):
		lashing(p, (x, 0, z0 + 2.95), (1, 0, 0), 0.31, 5, 0.034)
	rope(p, [V(0.75, 0.30, z0 + 0.7), V(0.70, 0.1, z0 + 3.05), V(-2.45, 0.08, z0 + 3.28), V(-2.55, 0.0, z0 + 2.6), V(-2.55, 0, z0 + 1.55)], 0.034)
	rope(p, [V(-2.42, 0, z0 + 2.8), V(-2.42, 0, z0 + 1.55)], 0.030)
	hk = V(-2.48, 0, z0 + 1.35)
	box(p, "timber", (0.24, 0.18, 0.40), hk, bevel=0.05)
	cyl(p, "brass", 0.10, 0.22, hk - V(0, 0.11, 0), n=12, rot=(-90, 0, 0))
	tube(p, "brass_old", [hk - V(0, 0, 0.18), hk - V(0, 0, 0.36), hk + V(0.13, 0, -0.50), hk + V(0.02, 0, -0.62), hk + V(-0.13, 0, -0.52)], [0.034, 0.036, 0.040, 0.032, 0.010], n=7)
	d = V(0.98, 0, z0 + 0.48)
	for y in (-0.42, 0.42):
		gear(p, d + V(0, y, 0), 0.42, 0.10, 14, "timber_gold", (90, 0, 0), 6)
	cyl(p, "rope", 0.27, 0.76, d - V(0, 0.38, 0), n=16, rot=(-90, 0, 0))
	for k in range(7):
		torus(p, "rope", 0.28, 0.048, d + V(0, -0.33 + 0.11 * k, 0), rot=(90, 0, 0), seg=18, segr=5, tint=rnd(0.85, 1.1))
	box(p, "timber", (0.9, 1.05, 0.12), d - V(0, 0, 0.46), bevel=0.02)


def wheel(p, c, r, n=V(0, -1, 0), mat="wood_sea", lean=0.0):
	"""a ship's wheel leant against something"""
	c, n = V(c), V(n).normalized()
	s = V(0, 0, 1).cross(n).normalized()
	u = n.cross(s)
	torus(p, mat, r, r * 0.115, c, rot=rot_to(n), seg=26, segr=6)
	torus(p, "timber", r * 0.80, r * 0.035, c + n * r * 0.05, rot=rot_to(n), seg=24, segr=5)
	sphere(p, "brass", r * 0.17, c + n * 0.02, seg=10, rings=7)
	for k in range(8):
		a = k * math.pi / 4 + 0.2
		o = s * math.cos(a) + u * math.sin(a)
		tube(p, "timber", [c, c + o * r], r * 0.055, n=5)
		tube(p, "timber", [c + o * r, c + o * r * 1.16, c + o * r * 1.34], [r * 0.05, r * 0.075, r * 0.045], n=6)


def bin_of(p, c, w, d, h, yaw, what, n=9):
	"""an open crate, sloping to the front, full of something"""
	c = V(c)
	def body():
		for y, hh in ((-d / 2, h * 0.72), (d / 2, h)):
			box(p, "timber", (w, 0.07, hh), (0, y, hh / 2), bevel=0.012, tint=rnd(0.85, 1.1))
		for sx in (-1, 1):
			slab(p, "timber", [V(sx * w / 2, -d / 2, h * 0.36), V(sx * w / 2, d / 2, h * 0.5)], (sx, 0, 0), h * 0.86, 0.07, 0.0, rnd(0.85, 1.05))
			for y in (-d / 2, d / 2):
				box(p, "timber_dark", (0.10, 0.10, h * (0.76 if y < 0 else 1.04)), (sx * w / 2, y, h * (0.38 if y < 0 else 0.52)), bevel=0.012)
		box(p, "timber_dark", (w * 0.95, d * 0.95, 0.05), (0, 0, h * 0.42), bevel=0.0)
		for k in range(n):
			q = V(rnd(-0.36, 0.36) * w, rnd(-0.34, 0.34) * d, h * rnd(0.55, 0.78))
			if what == "gears":
				gear(p, q, rnd(0.13, 0.21), 0.05, 12, "brass", (rnd(-50, 10), rnd(-35, 35), rnd(0, 90)))
			elif what == "rings":
				torus(p, "brass_old", rnd(0.06, 0.09), 0.026, q, rot=(rnd(-60, 60), rnd(-60, 60), 0), seg=11, segr=5)
			else:
				tube(p, "rust", [q - V(rnd(0.05, 0.12), rnd(0.05, 0.12), 0), q + V(rnd(0.05, 0.12), 0, 0.05)], 0.035, n=6)
	turned(p, Matrix.Translation(c) @ Matrix.Rotation(math.radians(yaw), 4, "Z"), body)


def pc_yard_shed(pc):
	"""an open shed with a slate roof, an awning and everything the sea has ever handed back"""
	p = pc.name
	g = pc.ground(0, 0)
	W, D_, H, rz = 1.75, 1.35, 2.25, 3.25
	X_SLATE[0] = "slate_blue"
	for sx in (-1, 0, 1):
		for sy in (-1, 1):
			beam(p, (sx * W, sy * D_, g - 0.2), (sx * W, sy * D_, g + H), 0.17, 0.17, "timber", up=(0, 1, 0))
	board_wall(p, (-W, D_), (W, D_), g, g + H, "timber_dark", w=0.22)
	board_wall(p, (-W, -D_ * 0.1), (-W, D_), g, g + H, "timber_dark", w=0.22)
	for sy in (-1, 1):
		beam(p, (-W - 0.2, sy * D_, g + H), (W + 0.2, sy * D_, g + H), 0.17, 0.18, "timber")
	def roof():
		gable_roof(p, D_, W, H, rz, 0.34, 0.34, rows=6, cols=12, thick=0.08)
		for sy in (-1, 1):
			for sx in (-1, 1):
				beam(p, (sx * (D_ + 0.36), sy * (W + 0.30), H - 0.22), (0, sy * (W + 0.30), rz + 0.03), 0.12, 0.15, "timber", up=(0, 1, 0))
			beam(p, (0, sy * W, H), (0, sy * W, rz), 0.12, 0.12, "timber", up=(0, 1, 0))
	turned(p, Matrix.Translation((0, 0, g)) @ Matrix.Rotation(math.radians(90), 4, "Z"), roof)
	beam(p, (-W - 0.4, 0, g + rz + 0.10), (W + 0.4, 0, g + rz + 0.10), 0.18, 0.14, "timber_dark")
	# the awning on its two poles
	for x in (-W - 0.02, -0.1):
		beam(p, (x, -D_ - 1.15, g - 0.2), (x, -D_ - 1.15, g + 1.62), 0.10, 0.10, "timber", up=(0, 1, 0))
	def aw(u, v):
		return V(-W - 0.12 + (W + 0.15) * u, -D_ - 0.05 - 1.25 * v, g + 2.05 - 0.38 * v - 0.12 * math.sin(math.pi * v) + (0.04 * (int(u * 14) % 2) - 0.06 if v > 0.999 else 0))
	hanging(p, "cloth_skin", aw, 14, 8, lambda u, v, q: (0.055, 0.30, 0.30) if 0.40 < u < 0.60 or 0.78 < u < 0.90 else (0.66, 0.58, 0.44), out=lambda q: V(0, -0.3, 1))
	wheel(p, (0.62, D_ * 0.35, g + 0.72), 0.52, V(0.1, -1, 0.22))
	wheel(p, (1.32, D_ * 0.05, g + 0.56), 0.40, V(-0.25, -1, 0.22), "wood_wine")
	for x, y, s_ in ((-0.55, 0.75, 0.95), (-0.02, 0.92, 0.85), (-1.15, 0.85, 1.0)):
		barrel_on(p, V(x, y, g + 0.02), s_)
	crate_on(p, V(-1.20, -0.75, g + 0.02), 0.62, 8)
	crate_on(p, V(-0.45, -0.95, g + 0.02), 0.50, -10)
	crate_on(p, V(-1.15, -0.72, g + 0.64), 0.42, 20)
	bin_of(p, (-1.25, -D_ - 0.62, g), 0.95, 0.75, 0.62, 4, "rings", 16)
	lantern_big(p, V(-0.1, -D_ - 1.18, g + 1.55), 1.2)


def pc_gear_bins(pc):
	"""crates of brass gears, sorted by somebody who cared"""
	p = pc.name
	g = pc.ground(0, 0)
	kit.R.seed(int(abs(pc.x * 7 + pc.z)) + 1)
	bin_of(p, (-0.62, 0, g), 1.15, 0.92, 0.66, 10, "gears", 10)
	bin_of(p, (0.62, 0.12, g), 1.10, 0.88, 0.64, -8, "rings", 18)
	crate_on(p, V(-0.10, -0.92, g + 0.01), 0.46, 14)
	for k in range(6):
		torus(p, "brass_old", 0.075, 0.024, (rnd(0.2, 1.1), rnd(-0.95, -0.6), g + 0.05), rot=(rnd(-25, 25), rnd(-25, 25), 0), seg=11, segr=5)


def pc_anchor_heap(pc):
	"""three anchors and a great deal of chain"""
	p = pc.name
	g = pc.ground(0, 0)
	def anc(c, s, rot, mat):
		def f():
			beam(p, (0, 0, 0.1), (0, 0, 2.0), 0.16, 0.13, mat, up=(0, 1, 0))
			torus(p, mat, 0.17, 0.05, (0, 0, 2.15), rot=(90, 0, 0), seg=18, segr=6)
			tube(p, mat, [(-0.52, 0, 1.72), (0, 0, 1.76), (0.52, 0, 1.72)], [0.05, 0.07, 0.05], n=7)
			for sx in (-1, 1):
				sphere(p, mat, 0.075, (sx * 0.55, 0, 1.72), seg=8, rings=6)
				am = bez(V(0, 0, 0.12), V(sx * 0.55, 0, 0.05), V(sx * 0.82, 0, 0.68), 7)
				tube(p, mat, am, [0.12, 0.12, 0.115, 0.11, 0.10, 0.09, 0.075, 0.05], n=8, smooth=False)
				slab(p, mat, [V(sx * 0.62, 0, 0.42), V(sx * 0.80, 0, 0.70), V(sx * 0.92, 0, 0.98)], (sx * 0.8, 0, -0.5), [0.30, 0.34, 0.02], 0.05, 0.0)
		turned(p, Matrix.Translation(V(c)) @ Euler([math.radians(q) for q in rot]).to_matrix().to_4x4() @ Matrix.Diagonal((s, s, s, 1)), f)
	anc((-0.35, 0.30, g + 0.02), 0.92, (-24, -14, 6), "hull_verdi")
	anc((0.42, 0.05, g + 0.02), 0.78, (-30, 10, -6), "rust")
	anc((1.05, 0.35, g + 0.02), 0.60, (-26, 24, -14), "rust")
	kit.R.seed(5)
	for k in range(4):
		a0 = rnd(0, 6)
		chain(p, [V(math.cos(a0 + t) * (0.55 + 0.12 * k), -0.25 + math.sin(a0 + t) * 0.42, g + 0.10 + 0.07 * k) for t in [i * 0.55 for i in range(9)]], 0.085, 0.026, "rust")


# ------------------------------------------------------------------ The Pear Tree
def bottle(p, top, s=1.0, L=0.35):
	"""a stoppered green bottle on a string, with a letter in it"""
	t = V(top)
	rope(p, [t, t - V(0, 0, L)], 0.013)
	c = t - V(0, 0, L + 0.13 * s)
	cyl(p, "wood", 0.060 * s, 0.10 * s, c + V(0, 0, 0.02), n=9)
	lathe(p, "bottle_sea", [(0.062 * s, 0.03 * s), (0.075 * s, 0.0), (0.060 * s, -0.05 * s), (0.150 * s, -0.14 * s), (0.165 * s, -0.24 * s), (0.165 * s, -0.46 * s), (0.140 * s, -0.53 * s), (0.0, -0.53 * s)], c, n=14)
	tube(p, "scroll", [c + V(-0.05 * s, -0.125 * s, -0.24 * s), c + V(0.05 * s, -0.125 * s, -0.42 * s)], 0.052 * s, n=8, tint=1.15)
	torus(p, "float_red", 0.055 * s, 0.010 * s, c + V(0, -0.125 * s, -0.33 * s), rot=(29, 0, 90), seg=10, segr=4)
	for k in range(3):
		torus(p, "rope", 0.070 * s, 0.012 * s, c + V(0, 0, -0.045 * s + 0.018 * k), seg=11, segr=4)


def pc_pear_tree(pc):
	"""a very old pear tree, twisted like a rope: golden pears, letters in bottles, and a swing"""
	p = pc.name
	kit.R.seed(12)
	g = pc.ground(0, 0)
	trunk(p, [(-0.55, 0.0, g - 0.2, 1.05), (-0.62, 0.0, g + 0.45, 0.82), (-0.50, 0.02, g + 1.2, 0.68), (-0.05, 0.05, g + 1.95, 0.62), (0.32, 0.05, g + 2.55, 0.56), (0.25, 0.05, g + 3.2, 0.44), (-0.10, 0.10, g + 3.9, 0.32), (-0.15, 0.10, g + 4.6, 0.20)], 1.6, 7, 0.16, nu=34, nv=30, moss=0.5)
	for k in range(9):
		a = k * math.tau / 9 + 0.2
		o = V(math.cos(a), math.sin(a), 0)
		s = V(-o.y, o.x, 0) * (0.25 if k % 2 else -0.25)
		R_ = rnd(1.7, 2.5)
		q = lambda t, h: V(-0.55, 0, 0) + o * R_ * t + s * t * t + V(0, 0, pc.ground(*(V(-0.55, 0, 0) + o * R_ * t + s * t * t).xy) + h)
		trunk(p, [(*q(0.22, 0.52), 0.30), (*q(0.45, 0.22), 0.24), (*q(0.72, 0.08), 0.17), (*q(1.0, -0.06), 0.08)], 1.2, 4, 0.12, nu=12, nv=10, moss=0.7)
	limbs_ = (((0.30, 0.0, 2.75, 0.36), (1.10, -0.05, 3.20, 0.30), (1.95, -0.10, 3.10, 0.24), (2.80, -0.15, 3.28, 0.17), (3.50, -0.15, 3.15, 0.10)), ((0.15, 0.1, 3.3, 0.30), (0.95, 0.35, 4.10, 0.22), (1.70, 0.5, 4.50, 0.14), (2.3, 0.5, 4.75, 0.07)),
		((-0.05, 0.05, 3.1, 0.30), (-0.85, 0.0, 3.60, 0.23), (-1.65, -0.05, 3.72, 0.16), (-2.40, -0.10, 3.62, 0.08)), ((-0.1, 0.15, 3.8, 0.24), (-0.70, 0.35, 4.6, 0.16), (-1.25, 0.45, 5.05, 0.07)), ((0.1, 0.3, 3.3, 0.24), (0.35, 1.15, 3.9, 0.17), (0.6, 1.8, 4.15, 0.08)), ((0.0, -0.2, 3.3, 0.22), (0.10, -0.95, 3.75, 0.15), (0.15, -1.55, 3.85, 0.07)))
	for rows in limbs_:
		trunk(p, [(x, y, g + z, r) for x, y, z, r in rows], 1.6, 4, 0.11, nv=11, moss=0.45)
	for c, rx, ry, n in (((3.35, -0.15, 3.55), 0.95, 0.75, 46), ((2.55, 0.25, 3.95), 0.95, 0.80, 46), ((2.0, 0.55, 4.90), 1.05, 0.85, 52), ((0.95, 0.35, 4.95), 1.10, 0.95, 56), ((-0.15, 0.15, 5.35), 1.15, 0.95, 58), ((-1.25, 0.40, 5.15), 1.0, 0.85, 50), ((-2.15, -0.10, 4.05), 1.05, 0.80, 50), ((-1.55, -0.45, 4.45), 0.90, 0.70, 42), ((0.15, -1.45, 4.20), 0.95, 0.70, 44), ((0.55, 1.75, 4.55), 1.0, 0.8, 44), ((1.45, -0.55, 4.15), 0.85, 0.65, 40), ((-2.75, 0.05, 3.55), 0.65, 0.55, 28)):
		leaves(p, (c[0], c[1], g + c[2]), rx, ry, 0.42, n, 0.30, PEARLEAF, "leaf_mangrove", 0.35, 1, core=(0.050, 0.090, 0.018))
		for k in range(3):
			a = rnd(0, 6.28)
			q = V(c[0] + math.cos(a) * rx * 0.75, c[1] + math.sin(a) * ry * 0.75, g + c[2] + 0.30)
			for m in range(5):
				b_ = m * math.tau / 5
				sphere(p, "white", 1.0, q + V(math.cos(b_) * 0.055, math.sin(b_) * 0.055, 0.01), scale=(0.046, 0.046, 0.014), seg=6, rings=4)
			sphere(p, "yellow", 0.022, q + V(0, 0, 0.02), seg=6, rings=4)
	for x, y, z in ((-2.25, -0.65, 3.55), (-1.35, -0.95, 3.95), (-0.40, -1.65, 3.62), (0.55, -1.75, 3.70), (1.35, -1.05, 3.72), (2.45, -0.45, 3.40), (3.05, -0.70, 3.05), (3.70, -0.55, 3.10), (0.95, -0.35, 4.45), (-0.9, -0.35, 4.75), (2.2, -0.15, 4.45)):
		c = V(x, y, g + z)
		tube(p, "twig_dark", [c + V(0, 0, 0.22), c + V(0.01, 0, 0.12)], 0.012, n=4)
		lathe(p, "pear_gold", [(0.0, 0.15), (0.040, 0.145), (0.060, 0.10), (0.075, 0.04), (0.125, -0.05), (0.140, -0.12), (0.115, -0.19), (0.05, -0.225), (0.0, -0.22)], c, n=13, tint=rnd(0.92, 1.12))
	for x, y, z, s_, L_ in ((-2.55, -0.35, 3.40, 1.15, 0.45), (-0.95, -0.95, 3.55, 0.95, 0.75), (0.62, -0.75, 3.45, 0.90, 0.25), (3.25, -0.45, 3.02, 1.20, 0.50), (3.75, -0.25, 3.05, 0.85, 0.70)):
		bottle(p, (x, y, g + z), s_, L_)
	# the swing
	for sx in (-1, 1):
		rope(p, [V(1.75 + sx * 0.30, -0.12, g + 3.15), V(1.75 + sx * 0.32, -0.12, g + 0.72)], 0.030)
		for k in range(3):
			torus(p, "rope", 0.055, 0.018, (1.75 + sx * 0.32, -0.12, g + 0.66 + 0.035 * k), seg=10, segr=4)
	box(p, "timber", (0.92, 0.34, 0.07), (1.75, -0.12, g + 0.66), (0, 1.5, 0), bevel=0.02)
	for x, y in ((-1.9, -1.35), (0.55, -1.25), (-0.55, -1.75)):
		box(p, "stone", (0.62, 0.50, 0.40), (x, y, pc.ground(x, y) + 0.14), (rnd(-4, 4), rnd(-4, 4), rnd(-30, 30)), bevel=0.06, tint=rnd(0.85, 1.05))


def pc_cave_mouth(pc):
	"""a low arch in the rock, with dark behind it"""
	p = pc.name
	g = pc.ground(0, 0) - 0.05
	kit.R.seed(3)
	R_ = 1.0
	for k in range(11):
		a = math.radians(-12 + 204 * k / 10)
		q = V(math.cos(a) * (R_ + 0.20), 0.0, g + max(-0.1, math.sin(a) * (R_ + 0.32)))
		box(p, "stone", (0.46, 0.95, 0.42), q, (rnd(-4, 4), -math.degrees(a) + 90, rnd(-4, 4)), bevel=0.08, tint=rnd(0.70, 0.95))
	gd = [[V(math.cos(math.radians(a)) * R_ * k, 0.45 + 0.9 * (1 - k), g + max(0, math.sin(math.radians(a))) * (R_ + 0.12) * k) for a in range(0, 181, 15)] for k in (1.05, 0.7, 0.3, 0.02)]
	lay(p, "coal", gd, smooth=False, out=lambda q: V(0, -1, 0))
	for k in range(5):
		sphere(p, "stone", rnd(0.13, 0.24), (rnd(-0.7, 0.7), rnd(-0.2, 0.3), g + 0.05), scale=(1.1, 1, 0.7), seg=8, rings=6, smooth=False, bump=0.3, tint=0.75)
	ivy(p, (-0.55, -0.45, g + 1.45), 0.65, 0.55, 26, 0.16)
	ivy(p, (0.75, -0.42, g + 1.25), 0.5, 0.35, 18, 0.15)


# ------------------------------------------------------------------ The Abbey of the Round Window
def pointed(p, a, b, z, d=0.42, th=0.26, mat="wall", n=6, over=0.0):
	"""a pointed arch of cut stones between two springing points; returns the height of its tip"""
	a, b = V(a), V(b)
	w = (b - a).length
	s = (b - a) / w
	r = w * 0.92
	m = (a + b) * 0.5
	tipz = 0
	for sg in (-1, 1):
		c = m + s * (-sg) * (r - w / 2) * 1.0
		amax = math.acos(max(-1, min(1, (r - w / 2) / r)))
		for k in range(n):
			t0, t1 = amax * k / n, amax * (k + 1) / n
			q0 = c + s * sg * math.cos(t0) * r + V(0, 0, z + math.sin(t0) * r)
			q1 = c + s * sg * math.cos(t1) * r + V(0, 0, z + math.sin(t1) * r)
			up = (s * sg * math.cos((t0 + t1) / 2) + V(0, 0, math.sin((t0 + t1) / 2)))
			slab(p, mat, [q0 - (q1 - q0) * 0.02, q1], up, d, th, 0.0, rnd(0.82, 1.12))
			tipz = max(tipz, q1.z)
	return tipz + th


def clustered(p, x, y, z0, h, r=0.13, mat="ruin_pale"):
	"""a column with a carved head and foot"""
	box(p, mat, (r * 3.4, r * 3.4, 0.16), (x, y, z0 + 0.08), bevel=0.03)
	lathe(p, mat, [(r * 1.5, 0.16), (r * 1.55, 0.22), (r * 1.15, 0.28), (r, 0.34), (r * 0.95, h - 0.34), (r * 1.15, h - 0.30), (r * 1.05, h - 0.26), (r * 1.60, h - 0.10)], (x, y, z0), n=12, tint=rnd(0.86, 1.05))
	box(p, mat, (r * 3.5, r * 3.5, 0.12), (x, y, z0 + h - 0.05), bevel=0.025)


def pc_rose_window(pc):
	"""the west front, all that is standing of it: a round window as tall as a house, every pane still in"""
	p = pc.name
	g = min(pc.ground(x, 0) for x in (-2.6, 0, 2.6)) - 0.1
	kit.R.seed(8)
	cz, R_ = g + 3.55, 1.62
	c = V(0, 0, cz)
	rows, h = 21, 0.36
	for j in range(rows):
		z = g + h * (j + 0.5)
		wide = 2.75 if j < 12 else 2.75
		n = int(wide * 2 / 0.56)
		for i in range(n + 1):
			x = -wide + (i + (0.5 if j % 2 else 0.0)) * 0.56
			if abs(x) > wide:
				continue
			# filled right up to the great moulding, but for a bite the weather has had out of one shoulder
			edge = g + 3.62 + math.sqrt(max(0.0, 3.90 ** 2 - (abs(x) + 1.78) ** 2)) - 0.10 - (0.75 * max(0.0, 1.0 - abs(x - 1.15) / 0.55)) if abs(x) < 2.12 else g + 4.1 - (abs(x) - 1.9) * 0.6 + 0.6 * noise.noise(V(x * 2, 7, 1))
			if z > edge or (V(x, 0, z) - c).length < R_ + 0.30:
				continue
			if g + 0.95 < z < g + 1.95 and abs(x) < 1.75:
				continue
			box(p, ("wall", "ruin", "wall", "ruin_pale")[(i * 5 + j * 3) % 4], (0.545, 0.62 + 0.06 * (j < 3), h * 0.965), (x, 0, z), (0, 0, rnd(-0.6, 0.6)), bevel=0.03, tint=rnd(0.80, 1.10))
	# the lancets under it
	for k in range(6):
		x = -1.75 + 0.70 * k
		clustered(p, x, -0.05, g + 0.95, 0.72, 0.075)
	for k in range(5):
		pointed(p, (-1.75 + 0.70 * k, 0, 0), (-1.05 + 0.70 * k, 0, 0), g + 1.62, 0.42, 0.13, "ruin_pale", 4)
	box(p, "ruin_pale", (3.9, 0.78, 0.14), (0, -0.04, g + 0.93), bevel=0.03)
	# shafts up the sides and the great moulding over the top
	for sx in (-1, 1):
		clustered(p, sx * 2.12, -0.36, g + 0.10, 3.55, 0.12)
		clustered(p, sx * 2.45, -0.34, g + 0.10, 2.95, 0.10)
	pointed(p, (-2.12, -0.32, 0), (2.12, -0.32, 0), g + 3.62, 0.26, 0.24, "ruin_pale", 9)
	# the window: rings and spokes of stone, and the glass between them
	for r, w in ((R_ + 0.16, 0.16), (R_ * 0.70, 0.050), (0.24, 0.055)):
		torus(p, "ruin_pale", r, w, c + V(0, -0.10, 0), rot=(90, 0, 0), seg=44, segr=7, tint=1.05)
	torus(p, "wall", R_ + 0.30, 0.13, c + V(0, -0.20, 0), rot=(90, 0, 0), seg=44, segr=6)
	fl = lambda x, y: c + V(x, 0.02, y)
	BLUE, RED_, GRN, YEL = (0.030, 0.110, 0.560), (0.520, 0.025, 0.040), (0.040, 0.330, 0.170), (0.680, 0.430, 0.060)
	def pane(pts, col):
		decal(p, [(pts, tuple(x * rnd(0.75, 1.25) for x in col))], fl, "glass_stain", 0)
	cyl(p, "coal", R_ + 0.05, 0.02, c + V(0, 0.06, 0), n=40, rot=(90, 0, 0))
	for k in range(8):
		a = k * math.pi / 4 + math.pi / 8
		o, t = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
		P_ = lambda u, v: (o[0] * u + t[0] * v, o[1] * u + t[1] * v)
		pet = [(0.27, 0.05), (0.45, 0.16), (0.72, 0.265), (0.92, 0.23), (1.05, 0.10), (1.09, 0.0)]
		for sg in (-1, 1):
			for i in range(len(pet) - 1):
				q = [P_(pet[i][0], 0), P_(pet[i + 1][0], 0), P_(pet[i + 1][0], sg * pet[i + 1][1]), P_(pet[i][0], sg * pet[i][1])]
				if i == len(pet) - 2:
					q = q[:2] + q[3:]
				pane(q if sg > 0 else q[::-1], BLUE)
		out = [P_(u, v) for u, v in pet] + [P_(u, -v) for u, v in pet[::-1]]
		tube(p, "ruin_pale", [fl(*q) + V(0, -0.05, 0) for q in out], 0.035, n=5)
		a2 = k * math.pi / 4
		o2, t2 = (math.cos(a2), math.sin(a2)), (-math.sin(a2), math.cos(a2))
		m = (o2[0] * 1.29, o2[1] * 1.29)
		col = (RED_, GRN, YEL, GRN)[k % 4] if k % 2 else (RED_ if k % 4 == 0 else YEL)
		for q_ in range(4):
			b_ = a2 + q_ * math.pi / 2 + math.pi / 4
			cc = (m[0] + math.cos(b_) * 0.105, m[1] + math.sin(b_) * 0.105)
			pane([(cc[0] + math.cos(w) * 0.115, cc[1] + math.sin(w) * 0.115) for w in [i * math.tau / 8 for i in range(8)]], col)
		torus(p, "ruin_pale", 0.255, 0.034, fl(*m) + V(0, -0.05, 0), rot=(90, 0, 0), seg=18, segr=5)
		# the odd corners between
		for sg in (-1, 1):
			b0, b1 = a2 + sg * 0.215, a2 + sg * 0.392
			pane([(math.cos(b0) * 1.50, math.sin(b0) * 1.50), (math.cos(b1) * 1.56, math.sin(b1) * 1.56), (math.cos(b1) * 1.18, math.sin(b1) * 1.18), (math.cos(b0) * 1.26, math.sin(b0) * 1.26)], GRN if k % 2 else BLUE)
		pane([(o2[0] * 0.60 + t2[0] * 0.02, o2[1] * 0.60 + t2[1] * 0.02), (o2[0] * 0.98 + t2[0] * 0.13, o2[1] * 0.98 + t2[1] * 0.13), (o2[0] * 1.03, o2[1] * 1.03), (o2[0] * 0.98 - t2[0] * 0.13, o2[1] * 0.98 - t2[1] * 0.13)], YEL if k % 2 else RED_)
	sphere(p, "brass", 0.16, c + V(0, -0.06, 0), scale=(1, 0.5, 1), seg=12, rings=8)
	for x, z, L_ in ((-2.5, 4.2, 1.5), (2.4, 4.3, 1.7), (-0.9, 6.1, 0.6), (1.05, 5.9, 0.7), (2.7, 2.9, 1.3), (-2.75, 2.6, 1.1)):
		ivy(p, (x, -0.34, g + z), L_, 0.42, 24, 0.18)


def pc_gothic_arcade(pc):
	"""a broken row of pointed arches, with ivy making itself at home"""
	p = pc.name
	L = pc.len
	n = max(1, int(round(L / 1.55)))
	w = L / n
	kit.R.seed(int(abs(pc.x * 13 + pc.z * 7)) + 2)
	gs = [pc.ground((i / n - 0.5) * L, 0) for i in range(n + 1)]
	g = min(gs) - 0.15
	z0 = max(gs)
	blocks = int(L / 0.62)
	for j in range(2):
		for i in range(blocks):
			x = (i + 0.5 + 0.25 * (j % 2)) * L / blocks - L / 2
			box(p, ("wall", "ruin")[(i + j) % 2], (L / blocks * 0.97, 0.52, (z0 + 0.45 - g) / 2 * 0.98), (x, 0, g + (z0 + 0.45 - g) * (j + 0.5) / 2), (0, 0, rnd(-1, 1)), bevel=0.035, tint=rnd(0.80, 1.08))
	box(p, "ruin_pale", (L + 0.1, 0.66, 0.12), (0, 0, z0 + 0.50), bevel=0.03)
	base = z0 + 0.55
	fall = pc.sign
	for i in range(n + 1):
		x = (i / n - 0.5) * L
		broken = fall and i == n
		hh = 1.55 if not broken else 0.75
		for y in (-0.13, 0.13):
			clustered(p, x, y, base, hh, 0.095) if not broken else cyl(p, "ruin_pale", 0.10, hh, (x, y, base), n=11, tint=0.95)
	for i in range(n):
		if fall and i == n - 1:
			# half an arch, and the rest of it on the ground
			for k in range(4):
				x = (i / n - 0.5) * L
				t = k * 0.27
				q = V(x + w * 0.92 * (1 - math.cos(t)), 0, base + 1.55 + math.sin(t) * w * 0.92)
				box(p, "wall", (0.24, 0.44, 0.28), q, (0, -math.degrees(t), 0), bevel=0.03, tint=rnd(0.85, 1.1))
			for k in range(4):
				q = V((i + 0.7) / n * L - L / 2 + rnd(-0.5, 0.6), rnd(-1.0, -0.45), 0)
				box(p, "ruin", (rnd(0.3, 0.5), rnd(0.28, 0.4), rnd(0.22, 0.32)), (q.x, q.y, pc.ground(q.x, q.y) + 0.10), (rnd(-20, 20), rnd(-20, 20), rnd(0, 90)), bevel=0.04)
			continue
		x0, x1 = (i / n - 0.5) * L, ((i + 1) / n - 0.5) * L
		top = pointed(p, (x0, 0, 0), (x1, 0, 0), base + 1.55, 0.46, 0.20, "ruin_pale", 5)
	# the wall over the arches, coming down in steps
	for j in range(7):
		z = base + 1.72 + 0.31 * j
		for i in range(int(L / 0.52)):
			x = (i + 0.5 + 0.5 * (j % 2)) * 0.52 - L / 2
			if x > L / 2:
				continue
			k = min(n - 1, max(0, int((x / L + 0.5) * n)))
			if fall and k == n - 1:
				continue
			u = abs((x / L + 0.5) * n - k - 0.5) * w
			r = w * 0.92
			arch = base + 1.55 + math.sqrt(max(0.0, r * r - (u + r - w / 2) ** 2)) + 0.16
			lim = base + 3.35 + 0.75 * noise.noise(V(x * 1.1, pc.x, 1)) - (0.5 if fall and k == n - 2 else 0)
			if z - 0.10 < arch or z > lim:
				continue
			box(p, ("wall", "ruin", "wall")[(i + j) % 3], (0.505, 0.44, 0.30), (x, 0, z), (0, 0, rnd(-1.5, 1.5)), bevel=0.03, tint=rnd(0.80, 1.08))
	for k in range(max(2, int(L / 1.4))):
		x = rnd(-0.45, 0.40) * L
		ivy(p, (x, -0.26, base + rnd(2.7, 3.2)), rnd(0.7, 1.5), 0.40, 22, 0.17)


def pc_star_floor(pc):
	"""a mosaic of a star let into the floor"""
	p = pc.name
	z = pc.ground(0, 0) + 0.045
	kit.R.seed(2)
	CR, RD, TL, YL = (0.80, 0.70, 0.52), (0.42, 0.060, 0.035), (0.030, 0.215, 0.235), (0.78, 0.46, 0.05)
	def star(k, r, m=0.34):
		"""how far inside the star a point is: < 1 is inside"""
		a = math.atan2(k[1], k[0] * 0.80)
		d = math.hypot(k[0] * 0.80, k[1])
		f = abs(((a / (math.pi / 2)) + 0.5) % 1.0 - 0.5) * 2
		return d / (r * (m + (1 - m) * (1 - f) ** 1.9))
	s = 0.135
	n = 22
	bm = bmesh.new()
	pl = bm.loops.layers.float_vector.new("paint")
	for i in range(-n, n + 1):
		for j in range(-n, n + 1):
			x, y = i * s, j * s
			v = star((x, y), 2.85)
			if v > 1.0:
				continue
			c = RD if v > 0.86 else (CR if v > 0.66 else (TL if v > 0.52 else (CR if v > 0.34 else (YL if v > 0.12 else RD))))
			if noise.noise(V(x * 1.7, y * 1.7, 3)) > 0.60:
				continue
			g = rnd(0.78, 1.18)
			q = [(x + dx * s * 0.455, y + dy * s * 0.455) for dx, dy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
			f = bm.faces.new([bm.verts.new(V(a + rnd(-0.008, 0.008), b + rnd(-0.008, 0.008), z + rnd(0, 0.008))) for a, b in q])
			for l in f.loops:
				l[pl] = tuple(w * g for w in c)
	kit._put(p, bm, "tile_skin", (0, 0, 0), (0, 0, 0), 1.0, False)


kit.PAL.update({
	"wood_wine": ((0.330, 0.085, 0.065), 0.88, 0.0, None, 0, 0.0), "wood_sea": ((0.080, 0.215, 0.235), 0.88, 0.0, None, 0, 0.0), "wood_sea2": ((0.110, 0.265, 0.275), 0.88, 0.0, None, 0, 0.0),
	"hull_verdi": ((0.24, 0.33, 0.34), 0.62, 0.25, None, 0, 0.0),
	"bottle_sea": ((0.045, 0.330, 0.320), 0.12, 0.20, None, 0, 0.0),
	"pear_gold": ((0.780, 0.500, 0.065), 0.35, 0.0, None, 0, 0.0),
	"glass_stain": ((0.3, 0.3, 0.3), 0.10, 0.0, (0.10, 0.10, 0.13), 0.30, 0.0),
	"tile_skin": ((0.5, 0.4, 0.3), 0.92, 0.0, None, 0, 0.0),
	"ruin":      ((0.445, 0.400, 0.340), 0.94, 0.0, None, 0, 0.6), "ruin_pale": ((0.600, 0.540, 0.450), 0.94, 0.0, None, 0, 0.35), "leaf_mangrove": ((0.2, 0.33, 0.06), 0.8, 0.0, None, 0, 0.0),
})
TABLE = {"poppies": pc_poppies, "ship_bow": pc_ship_bow, "yard_crane": pc_yard_crane, "yard_shed": pc_yard_shed, "gear_bins": pc_gear_bins, "anchor_heap": pc_anchor_heap,
	"pear_tree": pc_pear_tree, "cave_mouth": pc_cave_mouth, "rose_window": pc_rose_window, "gothic_arcade": pc_gothic_arcade, "star_floor": pc_star_floor}


def it_pear():
	"""windfalls: two golden pears in the grass"""
	reset(67)
	part("it")
	for x, y, r, k in ((-0.10, 0.0, 78, 1.0), (0.13, -0.08, -64, 0.88)):
		def f(k=k):
			lathe("it", "pear_gold", [(0.0, 0.15), (0.040, 0.145), (0.060, 0.10), (0.075, 0.04), (0.125, -0.05), (0.140, -0.12), (0.115, -0.19), (0.05, -0.225), (0.0, -0.22)], (0, 0, 0), n=14, scale=(k, k, k))
			tube("it", "twig_dark", [(0, 0, 0.14 * k), (0.02, 0, 0.23 * k)], 0.012, n=4)
			leaves("it", (0.05, 0, 0.18 * k), 0.05, 0.03, 0.02, 2, 0.13, PEARLEAF, "leaf_mangrove", 0.2, 1)
		turned("it", Matrix.Translation((x, y, 0.13 * k)) @ Matrix.Rotation(math.radians(r), 4, "X") @ Matrix.Rotation(math.radians(r * 0.4), 4, "Z"), f)
	build_objects()
	export("it_pear", ao_dist=0.12)


if __name__ == "__main__":
	which = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["all"]
	for k, fn in {"it_pear": it_pear}.items():
		if "all" in which or k in which:
			fn()
