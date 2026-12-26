"""The raiders' first fleet: the landing boat, the gun-brig and the Cinder Queen. Fire is theirs, never a clean lamp.
Ships are built with the bow at -Y and turned at the end: in the game they lie along X, bow at -X (Puppet.BOW)."""
from kit import *
import kit
from critter import *
from raiders import flame, brazier, torch, skull_torch
from raiders2 import ship_line
from skin import *
from towers import beam, bolt, lashing, around
from buildings import barrel_on, crate_on, coil
import pieces as PC

BLOOD, BLOOD2, ASH, ASH2, CHAR = (0.300, 0.020, 0.014), (0.640, 0.075, 0.040), (0.200, 0.150, 0.110), (0.470, 0.370, 0.270), (0.030, 0.025, 0.024)
BONE, FLAME, FLAME2 = (0.74, 0.65, 0.50), (0.78, 0.20, 0.035), (0.92, 0.46, 0.085)


def torch_sign(col=BONE, dark=CHAR):
	"""the raiders' sign: a skull with a burning torch laid across behind it"""
	out = [([(-0.86, -0.72), (-0.74, -0.80), (0.60, 0.34), (0.50, 0.46)], (0.20, 0.11, 0.06))]
	out.append(([(0.44, 0.30), (0.62, 0.20), (0.86, 0.46), (0.62, 0.66)], (0.36, 0.23, 0.08)))
	for a, c, b, w, k in (((0.66, 0.50), (0.62, 0.88), (0.94, 1.10), 0.26, FLAME), ((0.76, 0.46), (0.98, 0.72), (1.22, 0.74), 0.24, FLAME), ((0.72, 0.48), (0.82, 0.76), (1.04, 0.92), 0.17, FLAME2)):
		out.append((tongue(a, c, b, w), k))
	out.append(([(math.cos(math.radians(a)) * 0.44, 0.16 + math.sin(math.radians(a)) * 0.42) for a in range(-40, 221, 20)] + [(-0.22, -0.26), (-0.21, -0.48), (0.21, -0.48), (0.22, -0.26)], col))
	for s in (-1, 1):
		out.append(([(s * 0.17 + math.cos(math.radians(a)) * 0.120, 0.10 + math.sin(math.radians(a)) * 0.125) for a in range(0, 360, 45)], dark))
	out.append(([(0.0, -0.05), (0.055, -0.18), (-0.055, -0.18)], dark))
	for x in (-0.11, 0.0, 0.11):
		out.append(([(x - 0.014, -0.46), (x + 0.014, -0.46), (x + 0.014, -0.30), (x - 0.014, -0.30)], dark))
	return out


def sail(p, m, w, z1, z0, yaw=56.0, cols=(ASH, ASH2), bulge=0.45, seed=1, sign=0.0, holes=()):
	"""a square sail hung from a braced yard at the mast m, sewn from strips, burnt along the foot, with the fire still in it"""
	m = V(m)
	a = math.radians(yaw)
	u_, n = V(-math.cos(a), math.sin(a), 0), V(-math.sin(a), -math.cos(a), 0)
	nu, nv = 30, 20
	# torn and burnt out along the foot, no two sails alike
	Q = random.Random(seed)
	holes = tuple(holes) + tuple(((k + Q.uniform(0.1, 0.9)) / 6, 1.0, Q.uniform(0.030, 0.070), Q.uniform(0.08, 0.30)) for k in range(6))
	def f(u, v):
		wide = w * (0.92 + 0.10 * v)
		rag = 0.0
		if v > 0.999:
			rag = (z1 - z0) / nv * (0.35 + 0.55 * (int(u * nu + 0.5) % 2))
		q = m + n * 0.13 + u_ * (u - 0.5) * wide + n * bulge * math.sin(math.pi * u) * math.sin(math.pi * min(1.0, 0.12 + v * 0.82))
		return V(q.x, q.y, z1 - (z1 - z0) * v + rag)
	def paint(u, v, q):
		# strips sewn side by side, some of them newer than others, with a dark seam between
		k = u * 6.0
		c = mix(cols[0], cols[1], 0.62 + 0.30 * math.sin(int(k) * 2.4 + seed) + 0.55 * noise.noise(V(u * 5, v * 5, seed)))
		if abs(k - round(k)) < 0.11 and 0.02 < u < 0.98:
			c = tuple(x * 0.48 for x in c)
		c = mix(c, CHAR, step(0.55, 1.02, v + 0.26 * noise.noise(V(u * 5, v * 3, seed + 4))))
		return mix(c, FLAME, step(0.90, 1.0, v) * (0.25 + 0.75 * max(0.0, noise.noise(V(u * 9, 1, seed)) * 2)))
	hanging(p, "cloth_skin", f, nu, nv, paint, out=lambda q: n, holes=holes)
	for z, w2, r in ((z1 + 0.05, w * 1.10, 0.085), (z0 + (z1 - z0) * 0.06, w * 1.16, 0.070)):
		tube(p, "timber_dark", [m + n * 0.10 - u_ * w2 / 2 + V(0, 0, z), m + n * 0.10 + V(0, 0, z + 0.03), m + n * 0.10 + u_ * w2 / 2 + V(0, 0, z)], [0.045, r, 0.045], n=8)
		for s in (-1, 1):
			torus(p, "iron", 0.060, 0.018, m + n * 0.10 + u_ * s * w2 * 0.46 + V(0, 0, z), rot=rot_to(u_), seg=9, segr=4)
	for i in range(1, 20, 2):
		torus(p, "rope", 0.080, 0.016, f(i / 20, 0) - n * 0.03 + V(0, 0, 0.05), rot=rot_to(u_), seg=8, segr=4)
	gone = [(hu, 1.0 - hv) for hu, _, _, hv in holes[-6:]]
	for i, (hu, v) in enumerate(gone):
		if i % 4 != 3:
			q = f(hu + 0.01, v)
			sphere(p, "ember", 0.055, q, seg=6, rings=4)
			if (i + seed) % 2:
				flame(p, q, 0.62, 4)
	if sign:
		k = sign * (z1 - z0) * 0.40
		for s, off in ((1, 0.035), (-1, -0.060)):
			decal(p, [([(x * s, y) for x, y in pts], c) for pts, c in torch_sign()], lambda x, y: f(0.5 + x * k / w, max(0.02, min(0.97, 0.44 - y * k / (z1 - z0)))) + n * off, cuts=1)
	return u_, n


def mast(p, y, z, h, r, at, L, spread=4, top=0.72, pole=True):
	"""a pole with iron on it, a platform to stand on near the top, and rigging with rungs down to both rails"""
	cyl(p, "timber_dark", r, h, (0, y, z), r2=r * 0.52, n=11)
	for k in (0.10, 0.24, 0.52, 0.86):
		torus(p, "iron", r * (1.0 - 0.48 * k) + 0.012, 0.028, (0, y, z + h * k), seg=13, segr=5)
	lathe(p, "timber", [(0.0, 0.0), (r * 1.6, 0.02), (r * 2.9, 0.10), (r * 3.1, 0.13), (r * 3.1, 0.17), (0.0, 0.17)], (0, y, z + h * top), n=12, smooth=False)
	for k in range(8):
		a = k * math.pi / 4
		beam(p, V(0, y, z + h * top + 0.14) + around(r * 2.9, a, 0), V(0, y, z + h * top + 0.40) + around(r * 3.0, a, 0), 0.035, 0.035, "timber_dark")
	torus(p, "iron", r * 3.0, 0.024, (0, y, z + h * top + 0.41), seg=18, segr=5)
	for sy in (-1, 1):
		feet = [at(0.5 + (y + (k - (spread - 1) / 2) * 0.34) / L, 1.0, sy) for k in range(spread)]
		head = V(sy * r * 2.6, y, z + h * top + 0.06)
		for q in feet:
			tube(p, "rope", [q, q.lerp(head, 0.5) - V(0, 0, 0.03), head], 0.020, n=5)
			box(p, "iron", (0.07, 0.09, 0.12), q, bevel=0.01)
		n = int((head - feet[0]).length / 0.36)
		for i in range(1, n):
			t = i / n
			a, b = feet[0].lerp(head, t), feet[-1].lerp(head, t)
			tube(p, "rope", [a, a.lerp(b, 0.5) - V(0, 0, 0.02), b], 0.012, n=4)


def figure(p, at, yaw, s, hands, holds=None, **kw):
	"""one of the crew. holds: which hand has a torch in it, and which way it points"""
	mate(p, at, yaw, s, hands, **kw)
	if holds:
		k, d = holds
		M = Matrix.Translation(V(at)) @ Matrix.Rotation(math.radians(yaw), 4, "Z") @ Matrix.Diagonal((s, s, s, 1.0))
		turned(p, M, lambda: torch(p, hands[k], d, 0.80, 1.15))


def wheel(p, c, r=0.27):
	c = V(c)
	torus(p, "timber", r, 0.034, c, rot=(90, 0, 0), seg=22, segr=6)
	torus(p, "brass_dull", r * 0.50, 0.020, c, rot=(90, 0, 0), seg=16, segr=5)
	for k in range(8):
		a = k * math.pi / 4
		tube(p, "timber", [c, c + V(math.cos(a) * r * 1.40, 0, math.sin(a) * r * 1.40)], 0.018, n=5)
	beam(p, c - V(0, -0.05, r + 0.20), c + V(0, 0.05, 0.02), 0.12, 0.12, "timber_dark", up=(0, 1, 0))


def pots(p, c, n=3):
	"""a rack of fire-pots, ready for the guns"""
	c = V(c)
	box(p, "timber_dark", (0.24, 0.24 * n, 0.10), c + V(0, 0, 0.05), bevel=0.012)
	for k in range(n):
		q = c + V(0, (k - (n - 1) / 2) * 0.23, 0.19)
		sphere(p, "coal", 0.105, q, seg=10, rings=7)
		torus(p, "rope", 0.100, 0.014, q, seg=11, segr=4)
		sphere(p, "ember", 0.050, q + V(0, 0, 0.09), seg=7, rings=5)


def dead_lamp(p, c, s=1.0):
	"""a lamp out of somebody's lighthouse, with nothing burning in it"""
	c = V(c)
	lathe(p, "brass_dull", [(0.0, 0.0), (0.13 * s, 0.0), (0.14 * s, 0.03 * s), (0.10 * s, 0.06 * s), (0.0, 0.06 * s)], c, n=10, smooth=False)
	lathe(p, "dark_glass", [(0.09 * s, 0.0), (0.105 * s, 0.10 * s), (0.085 * s, 0.21 * s)], c + V(0, 0, 0.05 * s), n=9, smooth=False)
	for k in range(5):
		a = k * math.tau / 5
		tube(p, "brass_dull", [c + around(0.115 * s, a, 0.05 * s), c + around(0.120 * s, a, 0.16 * s), c + around(0.095 * s, a, 0.27 * s)], 0.011 * s, n=4)
	lathe(p, "verdigris", [(0.13 * s, 0.0), (0.10 * s, 0.07 * s), (0.04 * s, 0.12 * s), (0.0, 0.13 * s)], c + V(0, 0, 0.26 * s), n=10, smooth=False)
	torus(p, "iron", 0.035 * s, 0.010 * s, c + V(0, 0, 0.42 * s), rot=(90, 0, 0), seg=9, segr=4)


def skull(p, c, s=1.0):
	"""a carved skull on the bow with coals behind its eyes and a torch between its teeth"""
	n0 = len(P(p).chunks)
	sphere(p, "bone", 1.0, (0, 0.06, 0.12), scale=(0.36, 0.42, 0.36), seg=18, rings=12)
	sphere(p, "bone", 1.0, (0, -0.24, -0.08), scale=(0.25, 0.20, 0.20), seg=14, rings=9)
	for sx in (-1, 1):
		sphere(p, "bone", 1.0, (sx * 0.22, -0.22, -0.02), scale=(0.11, 0.10, 0.07), seg=9, rings=6)
		sphere(p, "coal", 1.0, (sx * 0.145, -0.335, 0.115), scale=(0.105, 0.07, 0.10), seg=10, rings=7)
		sphere(p, "ember", 0.050, (sx * 0.145, -0.375, 0.110), seg=8, rings=6)
		tusk(p, [V(sx * 0.30, 0.02, 0.30), V(sx * 0.50, -0.02, 0.42), V(sx * 0.56, -0.16, 0.60)], 0.11, "bone", "coal", 0.5, 7)
	cone(p, "coal", 0.05, 0.10, (0, -0.415, -0.03), n=4)
	slab(p, "bone", [(-0.20, -0.10, -0.32), (0, -0.40, -0.37), (0.20, -0.10, -0.32)], (0, -0.4, 1), [0.10, 0.15, 0.10], 0.09)
	for k in range(5):
		x = (k - 2) * 0.075
		for z in (-0.215, -0.300):
			box(p, "ivory", (0.055, 0.05, 0.085), (x, -0.40 + abs(x) * 0.5, z), bevel=0.012)
	torch(p, V(-0.10, -0.43, -0.255), (1.0, -0.10, 0.22), 1.05, 1.0)
	turned_from(p, n0, Matrix.Translation(V(c)) @ Matrix.Diagonal((s, s, s, 1)))


def queen(p, c, s=1.0):
	"""the Cinder Queen herself: carved, crowned, one arm up with the fire in it and her hair blowing back along the bow as flames"""
	n0 = len(P(p).chunks)
	lathe(p, "hull_blood", [(0.10, -0.95), (0.30, -0.62), (0.36, -0.30), (0.25, 0.0), (0.29, 0.22), (0.27, 0.40), (0.12, 0.50)], (0, 0, 0), n=18, scale=(1.0, 0.85, 1.0))
	for k in range(9):
		a = math.radians(-190 + 200 * k / 8)
		o = V(math.cos(a), math.sin(a) * 0.85, 0)
		tube(p, "brass_dull" if k % 2 else "hull_blood", [o * 0.27 + V(0, 0, 0.0), o * 0.37 + V(0, 0, -0.30), o * 0.31 + V(0, 0, -0.62), o * 0.12 + V(0, 0, -0.94)], [0.030, 0.050, 0.044, 0.02], n=6)
	torus(p, "brass_dull", 0.265, 0.032, (0, 0, 0.0), seg=18, segr=5, rot=(0, 0, 0))
	slab(p, "brass_dull", [(-0.25, -0.12, 0.44), (0, -0.26, 0.30), (0.25, -0.12, 0.44)], (0, -1, 0.3), [0.07, 0.11, 0.07], 0.03)
	skin = "bone"
	tube(p, skin, [(0, 0, 0.44), (0, -0.03, 0.62)], [0.085, 0.080], n=9)
	sphere(p, skin, 1.0, (0, -0.05, 0.78), scale=(0.165, 0.180, 0.205), seg=16, rings=11)
	sphere(p, skin, 0.034, (0, -0.235, 0.765), seg=7, rings=5)
	slab(p, "scarf_blood", [(-0.055, -0.210, 0.690), (0, -0.228, 0.686), (0.055, -0.210, 0.690)], (0, -1, 0), [0.012, 0.030, 0.012], 0.012)
	for sx in (-1, 1):
		sphere(p, "coal", 1.0, (sx * 0.065, -0.196, 0.805), scale=(0.040, 0.026, 0.026), seg=8, rings=5)
		sphere(p, "ember", 0.017, (sx * 0.065, -0.222, 0.805), seg=6, rings=4)
		slab(p, "coal", [(sx * 0.025, -0.218, 0.838), (sx * 0.115, -0.178, 0.868)], (0, -1, 0.3), 0.020, 0.014)
	# the crown
	torus(p, "brass", 0.155, 0.026, (0, -0.02, 0.925), seg=18, segr=6, rot=(8, 0, 0))
	for k in range(7):
		a = math.radians(-90 + (k - 3) * 38)
		q = V(math.cos(a) * 0.155, math.sin(a) * 0.155 - 0.02, 0.93)
		cone(p, "brass", 0.036, 0.20 if k == 3 else 0.14, q, n=5, rot=rot_to(V(math.cos(a) * 0.35, math.sin(a) * 0.35, 1)))
	sphere(p, "ember", 0.034, (0, -0.19, 0.955), seg=8, rings=6)
	# her hair
	kit.R.seed(9)
	for k in range(11):
		a = math.radians(-20 + 220 * k / 10)
		q = V(math.cos(a) * 0.12, 0.05, 0.82 + math.sin(a) * 0.13)
		o = V(math.cos(a) * 0.30, 0.0, math.sin(a) * 0.22)
		tube(p, "fire" if k % 3 else "fire_core", bez(q, q + o + V(0, 0.36, 0.06), q + o * 0.7 + V(0, 0.92 + 0.14 * (k % 2), 0.16 - 0.10 * (k % 3)), 7), [0.050, 0.085, 0.092, 0.080, 0.062, 0.040, 0.020, 0.003], n=6)
	# one arm up with a torch, one holding her skirt
	tube(p, skin, [(0.27, -0.02, 0.40), (0.42, -0.24, 0.56), (0.30, -0.46, 0.86)], [0.070, 0.058, 0.045], n=8)
	tube(p, "hull_blood", [(0.24, 0.0, 0.40), (0.38, -0.17, 0.50)], [0.090, 0.095], n=8)
	sphere(p, skin, 0.062, (0.30, -0.46, 0.88), seg=8, rings=6)
	torch(p, V(0.30, -0.46, 0.88), (-0.05, -0.18, 1.0), 0.80, 1.10)
	tube(p, skin, [(-0.27, -0.02, 0.40), (-0.40, -0.14, 0.10), (-0.30, -0.30, -0.18)], [0.070, 0.058, 0.045], n=8)
	tube(p, "hull_blood", [(-0.24, 0.0, 0.40), (-0.36, -0.09, 0.24)], [0.090, 0.095], n=8)
	turned_from(p, n0, Matrix.Translation(V(c)) @ Matrix.Rotation(math.radians(14), 4, "X") @ Matrix.Diagonal((s, s, s, 1)))


def turned_from(p, n0, M):
	for bm, _, _ in P(p).chunks[n0:]:
		bmesh.ops.transform(bm, matrix=M, verts=bm.verts)


def lay_along_x():
	"""the whole model, bow and all, from -Y round to -X"""
	M = Matrix.Rotation(math.radians(-90), 4, "Z")
	for q in kit._parts.values():
		for bm, _, _ in q.chunks:
			bmesh.ops.transform(bm, matrix=M, verts=bm.verts)
		q.pivot = M @ q.pivot
	for i, (n, loc, parent) in enumerate(kit._markers):
		kit._markers[i] = (n, M @ loc, parent)


def hull(p, L, W, z0, depth, rows, sheer, castle, guns, big):
	"""planks, wales, iron, rails and guns on a ship's line. Returns (at, main deck height, poop height)"""
	at = ship_line(L, W, z0, depth, sheer, castle)
	wood = ("hull_char", "hull_char2")
	n = 26
	lean = lambda t: -1.1 * max(0.0, 0.32 - t) * 3
	for sy in (-1, 1):
		for j in range(rows):
			s0, s1 = 0.02 + 0.98 * j / rows, 0.02 + 0.98 * (j + 1) / rows
			pts, nr, ws = [], [], []
			for i in range(n + 1):
				a, b = at(i / n, s0, sy), at(i / n, s1, sy)
				pts.append((a + b) / 2)
				nr.append(V(sy, lean(i / n), -0.35 * (1 - s1)))
				ws.append((b - a).length * 1.10 + 0.012)
			slab(p, "hull_blood" if j == rows - 3 else wood[(j + (sy > 0)) % 2], pts, nr, ws, 0.060, 0, rnd(0.78, 1.22))
		k_ = 1.35 if big else 1.0
		for s_, w, m in ((1.0, 0.17, "timber_dark"), (0.80, 0.085, "brass_dull" if big else "iron"), (0.56, 0.10, "timber_dark"), (0.30, 0.09, "timber_dark")):
			slab(p, m, [at(i / 32, s_, sy) + V(sy * 0.05, 0, 0.02 if s_ == 1.0 else 0) for i in range(33)], (0, 0, 1) if s_ == 1.0 else [V(sy, lean(i / 32), 0) for i in range(33)], w * k_, 0.060, 0.0, 1.05)
		# iron up the bow and round the quarter
		for t in (0.05, 0.13, 0.22, 0.60, 0.82, 0.97):
			pts = [at(t, s_, sy) + V(sy * 0.045, 0, 0) for s_ in (0.06, 0.3, 0.55, 0.8, 1.0)]
			slab(p, "iron", pts, [V(sy, lean(t), 0)] * 5, 0.10 * k_, 0.05, 0.0, 1.05)
			for q in pts[1:]:
				sphere(p, "brass_dull", 0.028 * k_, q + V(sy * 0.03, lean(t) * 0.02, -0.03), seg=6, rings=4)
		# rails, with room between them for the guns and the boarding steps
		for t0, t1, m in ((0.03, 0.22, 6), (0.29, 0.57, 9), (0.665, 0.985, 10)):
			tops = []
			for k in range(m):
				q = at(t0 + (t1 - t0) * k / (m - 1), 1.0, sy) - V(sy * 0.03, 0, 0)
				lathe(p, "timber_dark", [(0.035, 0.0), (0.050, 0.06), (0.028, 0.12), (0.045, 0.20), (0.030, 0.28)], q, n=7)
				tops.append(q + V(0, 0, 0.30))
			slab(p, "timber", tops, (0, 0, 1), 0.11, 0.055, 0.0, 1.0)
			for q in (tops[0], tops[-1]):
				box(p, "timber_dark", (0.13, 0.13, 0.40), q - V(0, 0, 0.14), bevel=0.02)
				sphere(p, "brass_dull", 0.060, q + V(0, 0, 0.09), seg=8, rings=6)
		for t, s_, g in guns:
			c = at(t, s_, sy) + V(sy * 0.05, 0, 0)
			box(p, "timber_dark", (0.07, 0.50 * g, 0.47 * g), c, bevel=0.012)
			box(p, "black", (0.09, 0.37 * g, 0.34 * g), c, bevel=0.0)
			slab(p, "hull_blood", [c + V(sy * 0.03, 0, 0.25 * g), c + V(sy * 0.25 * g, 0, 0.19 * g)], (sy * 0.3, 0, 1), 0.46 * g, 0.035, 0.0)
			for y in (-0.13, 0.13):
				slab(p, "iron", [c + V(sy * 0.04, y * g, 0.275 * g), c + V(sy * 0.24 * g, y * g, 0.215 * g)], (sy * 0.3, 0, 1), 0.045 * g, 0.02, 0.0)
			lathe(p, "iron", [(0.095 * g, 0.0), (0.120 * g, 0.05 * g), (0.095 * g, 0.10 * g), (0.090 * g, 0.24 * g), (0.105 * g, 0.27 * g), (0.085 * g, 0.31 * g), (0.082 * g, 0.42 * g), (0.120 * g, 0.44 * g), (0.120 * g, 0.51 * g), (0.066 * g, 0.51 * g), (0.058 * g, 0.40 * g)], c, n=13, rot=(0, 90 * sy, 0), smooth=False)
			sphere(p, "ember", 0.064 * g, c + V(sy * 0.42 * g, 0, 0), seg=8, rings=6)
	# the stern
	m = 9
	for k in range(m):
		s0, s1 = 0.04 + 0.96 * k / m, 0.04 + 0.96 * (k + 1) / m
		a, b = at(1.0, s0, -1), at(1.0, s0, 1)
		z1 = at(1.0, s1, 1).z
		box(p, wood[k % 2], (b.x - a.x + 0.08, 0.09, z1 - a.z + 0.02), (0, a.y, (a.z + z1) / 2), bevel=0.01, tint=rnd(0.8, 1.2))
	# decks that meet, and a wall with a door between them
	zd, zc = at(0.45, 0.84, 1).z, at(0.8, 0.90, 1).z
	for t0, t1, z in ((0.03, 0.665, zd), (0.622, 0.992, zc)):
		c = int(L * (t1 - t0) / 0.24)
		for k in range(c):
			t = t0 + (t1 - t0) * (k + 0.5) / c
			w = at(t, 0.88, 1).x * 2 * 0.985
			box(p, "driftwood" if k % 4 == 0 else ("timber_dark" if k % 2 else "hull_char2"), (w, L * (t1 - t0) / c * 0.97, 0.05), (0, (t - 0.5) * L, z + 0.10 * max(0.0, 0.14 - t) * 6), bevel=0.008, tint=rnd(0.72, 1.12))
	yb = (0.622 - 0.5) * L
	w = at(0.63, 0.88, 1).x * 2
	c = max(8, int(w / 0.22))
	for k in range(c):
		box(p, wood[k % 2], (w / c * 0.97, 0.07, zc - zd), ((k - (c - 1) / 2) * w / c, yb, (zd + zc) / 2), bevel=0.01, tint=rnd(0.8, 1.2))
	beam(p, (-w / 2, yb - 0.05, zc + 0.02), (w / 2, yb - 0.05, zc + 0.02), 0.11, 0.13, "timber")
	dh = min(0.98 * (zc - zd), 1.05)
	dx = w * 0.20
	box(p, "black", (dh * 0.62, 0.05, dh * 0.86), (dx, yb - 0.035, zd + dh * 0.45), bevel=0.0)
	for sx in (-1, 1):
		beam(p, (dx + sx * dh * 0.34, yb - 0.06, zd), (dx + sx * dh * 0.34, yb - 0.06, zd + dh * 0.94), 0.075, 0.07, "timber", up=(0, 1, 0))
	for x in (dx - 0.10, dx, dx + 0.10):
		sphere(p, "ember", 0.030, (x, yb - 0.065, zd + dh * 0.55), seg=6, rings=4)
	# steps up to the poop
	x0, st = -w * 0.24, max(3, int((zc - zd) / 0.20))
	for k in range(st):
		box(p, "timber", (0.52, 0.16, 0.05), (x0, yb - 0.12 - 0.13 * (st - 1 - k), zd + (zc - zd) * (k + 1) / (st + 0.35)), bevel=0.01, tint=rnd(0.85, 1.15))
	for sx in (-1, 1):
		beam(p, (x0 + sx * 0.28, yb - 0.22 - 0.13 * (st - 1), zd + 0.02), (x0 + sx * 0.28, yb - 0.05, zc + 0.02), 0.05, 0.12, "timber_dark")
	for k in range(int(w / 0.30) + 1):
		x = -w / 2 + 0.08 + (w - 0.16) * k / int(w / 0.30)
		if abs(x - x0) > 0.30:
			lathe(p, "timber_dark", [(0.035, 0.0), (0.050, 0.06), (0.028, 0.12), (0.045, 0.20), (0.030, 0.28)], (x, yb, zc + 0.04), n=7)
	beam(p, (x0 + 0.30, yb, zc + 0.34), (w / 2, yb, zc + 0.34), 0.10, 0.055, "timber")
	# the stem
	pts = [V(0, at(0.0, s_, 1).y - 0.06, at(0.0, s_, 1).z) for s_ in (0.0, 0.25, 0.5, 0.75, 1.0)]
	slab(p, "iron", pts, (0, -1, 0), 0.20 if big else 0.15, 0.14, 0.0, 1.05)
	return at, zd, zc, yb


def grating(p, c, w, l):
	c = V(c)
	box(p, "timber", (w, l, 0.07), c, bevel=0.012)
	for k in range(4):
		for j in range(3):
			box(p, "ember" if (k + j) % 3 == 0 else "black", (w * 0.16, l * 0.20, 0.076), c + V((k - 1.5) * w * 0.215, (j - 1) * l * 0.28, 0), bevel=0.0)


def windows(p, at, L, side_ts, s_, size, big):
	"""glass with the fire showing through it, along the quarter and across the stern"""
	w, h = size
	for sy in (-1, 1):
		for t in side_ts:
			q = at(t, s_, sy) + V(sy * 0.05, 0, 0)
			box(p, "fire", (0.06, w, h), q, bevel=0.0)
			for d in (-1, 1):
				box(p, "brass_dull", (0.10, w * 1.3, 0.05), q + V(0, 0, d * h * 0.54), bevel=0.01)
				box(p, "brass_dull", (0.10, 0.05, h * 1.1), q + V(0, d * w * 0.54, 0), bevel=0.01)
			box(p, "brass_dull", (0.08, 0.025, h), q, bevel=0.0)
	a = at(1.0, s_, 1)
	c = 5 if big else 3
	for k in range(c):
		q = V((k - (c - 1) / 2) * a.x * 2 * 0.84 / c, a.y + 0.05, a.z)
		box(p, "fire", (w * 1.1, 0.06, h * 1.15), q, bevel=0.0)
		for d in (-1, 1):
			box(p, "brass_dull", (w * 1.4, 0.10, 0.05), q + V(0, 0, d * h * 0.62), bevel=0.01)
			box(p, "brass_dull", (0.05, 0.10, h * 1.25), q + V(d * w * 0.60, 0, 0), bevel=0.01)
		box(p, "brass_dull", (0.025, 0.08, h * 1.15), q, bevel=0.0)


def crew(p, men):
	"""everybody a part of his own, so that they can move. men = [(at, yaw, size, hands, what else)]"""
	for i, (at, yaw, s, hands, kw) in enumerate(men):
		nm = "man_%d" % i
		part(nm, p, at)
		figure(nm, at, yaw, s, hands, **kw)
	return len(men)


def life(n, busy=1.0):
	"""how the crew stands about: shifting, looking round, and never two of them the same"""
	out = {}
	for i in range(n):
		out["man_%d" % i] = lambda ph, i=i: ((0, 0, 0.02 * busy * abs(S(ph * (1 + i % 2), 1, i * 0.21))), (S(ph, 2.5 * busy, i * 0.17), S(ph, 3.5 * busy, i * 0.31), S(ph, 11 * busy, i * 0.23)), None)
	return out


READY = ((0.34, -0.26, 0.96), (-0.32, -0.24, 0.92))
UP = lambda x=0.40: ((x, -0.20, 1.34), (-0.36, -0.12, 0.90))


def rowboat():
	"""an open landing boat: three raiders bent over the oars, a brazier in the bow and a torch going at the stern"""
	reset(370)
	p = "boat"
	part(p)
	at = PC.strakes(p, 3.5, 1.50, -0.28, ["hull_char", "hull_char2", "hull_blood", "hull_char"], 5, None, 0.72, 1.0, 0.0)
	for sy in (-1, 1):
		slab(p, "timber_dark", [at(i / 12, 1.0, sy) for i in range(13)], (0, 0, 1), 0.11, 0.06, 0.02)
		slab(p, "iron", [at(i / 12, 0.80, sy) + V(0, sy * 0.03, 0) for i in range(13)], (0, sy, 0), 0.05, 0.04, 0.0)
		for t in (0.18, 0.40, 0.62, 0.84):
			slab(p, "timber_dark", [at(t, s_, sy) - V(0, sy * 0.05, 0) for s_ in (0.15, 0.5, 0.8, 1.0)], (0, -sy, 0), 0.08, 0.05, 0.0)
	for e, sg in ((0.0, -1), (1.0, 1)):
		slab(p, "timber_dark", [at(e, 0.1, 1), at(e, 0.7, 1) + V(sg * 0.04, 0, 0), at(e, 1.0, 1) + V(sg * 0.10, 0, 0.28)], (sg, 0, 0), [0.12, 0.15, 0.10], 0.12, 0.02)
	# a floor from side to side, above the water she floats in
	for k in range(15):
		t = 0.08 + 0.84 * (k + 0.5) / 15
		q = at(t, 0.42, 1)
		box(p, "hull_char2" if k % 3 else "timber_dark", (0.205, q.y * 2.0, 0.04), (q.x, 0, 0.075), bevel=0.008, tint=rnd(0.8, 1.2))
	for x in (-0.55, 0.15, 0.85):
		box(p, "driftwood", (0.22, 1.15, 0.05), (x, 0, 0.26), bevel=0.01)
	brazier(p, (-1.22, 0, 0.16), 0.80)
	skull_torch(p, at(0.30, 0.68, -1) + V(0, -0.045, 0), (1, 0, 0), (0, 0.2, 1), 0.36)
	skull_torch(p, at(0.30, 0.68, 1) + V(0, 0.045, 0), (-1, 0, 0), (0, -0.2, 1), 0.36)
	for y in (-0.16, 0.20):
		sphere(p, "coal", 0.105, (1.24, y, 0.19), seg=10, rings=7)
		torus(p, "rope", 0.100, 0.014, (1.24, y, 0.19), seg=11, segr=4)
		sphere(p, "ember", 0.045, (1.24, y, 0.28), seg=7, rings=5)
	# they row with their backs to where they are going, both hands on the oars
	for i, x in enumerate((-0.55, 0.15, 0.85)):
		for sy in (-1, 1):
			nm = "oar_%d%s" % (i, "L" if sy < 0 else "R")
			piv = V(x + 0.24, sy * 0.70, 0.50)
			part(nm, p, piv)
			beam(nm, V(x + 0.36, sy * 0.13, 0.60), V(x + 0.12, sy * 1.75, -0.02), 0.042, 0.042, "timber")
			beam(nm, V(x + 0.15, sy * 1.52, 0.06), V(x + 0.07, sy * 2.00, -0.12), 0.15, 0.026, "timber")
			torus(nm, "iron", 0.040, 0.014, piv, rot=(0, 90, 0), seg=9, segr=4)
		nm = "crew_%d" % i
		s = 0.80
		part(nm, p, (x, 0, 0.28))
		mate(nm, (x, 0, 0.28 - 0.64 * s), 90, s, ((0.17, -0.44, 1.03), (-0.17, -0.44, 1.03)), kind=(0, 1, 0)[i], lean=0.05, look=(12, -10, 6)[i], sit=True)
	torch(p, V(1.46, 0.10, 0.35), (0.15, 0.1, 1), 0.85, 1.2)
	marker("lamp", (-1.22, 0, 0.75), p)
	build_objects()
	row = {}
	for i in range(3):
		for sy, q in ((-1, "L"), (1, "R")):
			row["oar_%d%s" % (i, q)] = lambda ph, sy=sy: (None, (S(ph, 9, 0.25) * sy, 0, C(ph, 14) * sy), None)
		row["crew_%d" % i] = lambda ph: (None, (0, C(ph, 17), 0), None)
	anims({"walk": (26, row), "idle": (60, {"boat": lambda ph: (None, (S(ph, 1.5), 0, 0), None)})}, n=14)
	export("rowboat", ao_dist=0.35)


def brig():
	"""the gun-brig: black, narrow, two burnt sails, fire-pots run out on both sides and five hands on deck"""
	reset(371)
	p = "ship"
	part(p)
	L = 8.2
	at, zd, zc, yb = hull(p, L, 2.45, -0.65, 1.62, 9, 0.38, 0.52, [(t, 0.62, 1.0) for t in (0.33, 0.45, 0.57)], False)
	windows(p, at, L, (0.76, 0.88), 0.72, (0.22, 0.24), False)
	skull(p, (0, at(0.0, 0.9, 1).y - 0.06, at(0.0, 0.98, 1).z - 0.02), 0.72)
	b0 = V(0, at(0.0, 1.0, 1).y + 0.45, at(0.0, 1.0, 1).z + 0.20)
	b1 = b0 + V(0, -2.10, 0.72)
	tube(p, "timber_dark", [b0, b0.lerp(b1, 0.5), b1], [0.10, 0.085, 0.045], n=9)
	for k in (0.30, 0.62):
		torus(p, "iron", 0.092, 0.024, b0.lerp(b1, k), rot=rot_to(b1 - b0), seg=11, segr=4)
	for i, (y, h, w, cols, sg) in enumerate(((-1.35, 5.5, 3.0, (ASH, ASH2), 0.0), (0.72, 6.3, 3.4, (BLOOD, BLOOD2), 1.0))):
		mast(p, y, zd, h, 0.13, at, L, 4, 0.80)
		brazier(p, (0, y, zd + h - 0.02), 0.55)
		nm = "sail_%d" % i
		part(nm, p, (0, y, zd + h * 0.80))
		sail(nm, (0, y, 0), w, zd + h * 0.76, zd + h * 0.27, 56, cols, 0.42, 3 + i * 5, sg, ((0.22, 0.55, 0.05, 0.10), (0.80, 0.70, 0.06, 0.08), (0.60, 0.86, 0.05, 0.06)))
	rope(p, [V(0, -1.35, zd + 5.2), V(0, -1.35, zd + 5.2).lerp(b1, 0.5) - V(0, 0, 0.10), b1], 0.020)
	rope(p, [V(0, 0.72, zd + 5.8), V(0, -0.3, zd + 5.30), V(0, -1.35, zd + 5.2)], 0.018)
	rope(p, [V(0, 0.72, zd + 5.8), V(0, 2.4, zd + 3.4), V(0, at(1, 1, 1).y, zc + 0.4)], 0.018)
	streamer("sail_1", (0, 0.72, zd + 5.98), (0.25, 1.0, 0.10), 1.5, 0.28, (BLOOD, BLOOD2), 12, 0.09, 2.0, "cloth_skin", None, True, 0.20)
	grating(p, (0, -0.42, zd + 0.045), 0.72, 0.62)
	pots(p, V(0.62, -0.75, zd + 0.03), 3)
	pots(p, V(-0.66, 0.02, zd + 0.03), 3)
	barrel_on(p, V(-0.45, -2.15, zd + 0.05), 0.62)
	crate_on(p, V(0.42, -2.0, zd + 0.05), 0.34, 18)
	wheel(p, (0, yb + 0.62, zc + 0.56), 0.25)
	brazier(p, (0, 0.455 * L, zc + 0.04), 0.80)
	n = crew(p, [
		(V(0, yb + 1.05, zc + 0.03), 0, 0.86, ((0.26, -0.40, 1.02), (-0.26, -0.40, 1.02)), {"kind": 2, "stride": 0.06}),
		(V(0.60, 0.18, zd + 0.03), 62, 0.84, READY, {"kind": 0, "stride": 0.14}),
		(V(-0.62, -0.85, zd + 0.03), -70, 0.84, ((0.22, -0.40, 0.98), (-0.22, -0.40, 0.98)), {"kind": 1, "lean": 0.10, "stride": 0.15}),
		(V(0.10, -2.55, zd + 0.10), 12, 0.88, UP(), {"kind": 0, "stride": 0.16, "holds": (0, (0.15, -0.10, 1.0))}),
		(V(-0.60, yb + 0.55, zc + 0.03), -35, 0.82, UP(0.36), {"kind": 0, "stride": 0.12, "hold": {0: ("blade", (0.30, -0.30, 0.9))}})])
	marker("lamp", (0, 0.455 * L, zc + 0.65), p)
	lay_along_x()
	build_objects()
	idle = {"sail_0": lambda ph: (None, (0, S(ph) * 2.4, 0), None), "sail_1": lambda ph: (None, (0, S(ph, 1, 0.3) * 2.8, 0), None)}
	idle.update(life(n))
	kick = {p: lambda ph: (None, (6 * math.sin(math.tau * ph) * (1 - ph), 0, 0), None)}
	kick.update(life(n, 1.6))
	anims({"idle": (80, idle), "fire": (26, kick)}, n=12)
	export("brig", ao_dist=0.6)


def flagship():
	"""the Cinder Queen: three masts of burning sail, two rows of guns, her likeness on the bow, eleven stolen lamps along the rail and a furnace where her own should be"""
	reset(372)
	p = "ship"
	part(p)
	L = 13.0
	at, zd, zc, yb = hull(p, L, 3.9, -0.85, 2.30, 12, 0.56, 0.95, [(t, 0.70, 1.15) for t in (0.27, 0.345, 0.42, 0.495, 0.57)] + [(t, 0.43, 1.0) for t in (0.31, 0.385, 0.46, 0.535)], True)
	windows(p, at, L, (0.70, 0.76, 0.82, 0.88, 0.94), 0.80, (0.32, 0.38), True)
	windows(p, at, L, (0.73, 0.79, 0.85, 0.91), 0.56, (0.28, 0.30), True)
	skull_torch(p, V(0, at(1.0, 0.95, 1).y + 0.09, at(1.0, 0.96, 1).z), (-1, 0, 0), (0, 0, 1), 0.95)
	queen(p, (0, at(0.0, 0.9, 1).y - 0.30, at(0.0, 0.86, 1).z - 0.20), 1.12)
	b0 = V(0, at(0.0, 1.0, 1).y + 0.70, at(0.0, 1.0, 1).z + 0.30)
	b1 = b0 + V(0, -3.30, 1.45)
	tube(p, "timber_dark", [b0, b0.lerp(b1, 0.5), b1], [0.16, 0.13, 0.06], n=10)
	for k in (0.25, 0.48, 0.72):
		torus(p, "iron", 0.150 - 0.07 * k, 0.030, b0.lerp(b1, k), rot=rot_to(b1 - b0), seg=12, segr=4)
	masts = ((-3.3, 7.0, 3.9, (ASH, ASH2), 0.0), (-0.55, 8.6, 4.8, (BLOOD, BLOOD2), 1.0), (2.75, 6.8, 3.7, (ASH, ASH2), 0.0))
	for i, (y, h, w, cols, sg) in enumerate(masts):
		z = zd if i < 2 else zc
		h = h if i < 2 else h - (zc - zd)
		mast(p, y, z, h, 0.20, at, L, 5, 0.60)
		brazier(p, (0, y, z + h - 0.02), 0.80)
		nm = "sail_%d" % i
		part(nm, p, (0, y, z + h * 0.90))
		sail(nm, (0, y, 0), w, z + h * 0.58, z + h * 0.20, 57, cols, 0.60, 4 + i * 5, sg, ((0.20, 0.50, 0.04, 0.09), (0.78, 0.62, 0.05, 0.10), (0.56, 0.86, 0.04, 0.06)))
		sail(nm, (0, y, 0), w * 0.70, z + h * 0.90, z + h * 0.68, 57, cols[::-1] if i != 1 else cols, 0.36, 24 + i * 3, 0.0, ((0.30, 0.55, 0.05, 0.12),))
	tops = [V(0, y, (zd if i < 2 else zc) + (h if i < 2 else h - (zc - zd)) * 0.95) for i, (y, h, _, _, _) in enumerate(masts)]
	for a, b in ((tops[0], b1), (tops[0], tops[1]), (tops[1], tops[2]), (tops[2], V(0, at(1, 1, 1).y, zc + 0.5))):
		rope(p, [a, a.lerp(b, 0.5) - V(0, 0, 0.16), b], 0.024)
	streamer("sail_1", tops[1] + V(0, 0.05, 0.10), (0.25, 1.0, 0.08), 2.6, 0.62, (BLOOD, BLOOD2), 14, 0.12, 2.0, "cloth_skin", None, True, 0.22)
	streamer("sail_0", tops[0] + V(0, 0.05, 0.10), (0.25, 1.0, 0.08), 1.6, 0.34, (CHAR, ASH), 12, 0.10, 1.0, "cloth_skin", None, True, 0.22)
	streamer("sail_2", tops[2] + V(0, 0.05, 0.10), (0.25, 1.0, 0.08), 1.6, 0.34, (CHAR, ASH), 12, 0.10, 3.0, "cloth_skin", None, True, 0.22)
	# what she has taken: eleven lamps on her rail
	for k in range(11):
		sy = 1 if k % 2 else -1
		q = at((0.05, 0.11, 0.17, 0.33, 0.41, 0.49, 0.70, 0.77, 0.84, 0.91, 0.97)[k], 1.0, sy)
		dead_lamp(p, q + V(-sy * 0.03, 0, 0.33), 1.25)
	# the furnace on the poop: an iron cage with a bonfire in it
	f = V(0, 0.415 * L, zc + 0.04)
	lathe(p, "stone", [(0.0, 0.0), (0.84, 0.0), (0.88, 0.05), (0.84, 0.12), (0.0, 0.12)], f, n=16, smooth=False)
	f = f + V(0, 0, 0.10)
	brazier(p, f, 2.1)
	for k in range(8):
		a = k * math.pi / 4
		tube(p, "iron", [f + around(0.72, a, 0.0), f + around(0.82, a, 0.9), f + around(0.48, a, 1.75), f + around(0.08, a, 2.10)], 0.040, n=6)
		cone(p, "iron", 0.05, 0.24, f + around(0.82, a, 0.92), n=5, rot=rot_to(around(1.0, a, 0.5)))
	for z, r in ((0.9, 0.82), (1.62, 0.56)):
		torus(p, "iron", r, 0.042, f + V(0, 0, z), seg=22, segr=5)
	cone(p, "brass_dull", 0.10, 0.34, f + V(0, 0, 2.08), n=8)
	for y in (-4.35, -1.90, 0.55):
		grating(p, (0, y + 0.1, zd + 0.045), 1.0, 0.80)
	pots(p, V(1.15, -2.75, zd + 0.03), 4)
	pots(p, V(-1.20, -1.35, zd + 0.03), 4)
	pots(p, V(1.22, 0.35, zd + 0.03), 4)
	for x, y, s in ((-1.05, -3.35, 0.95), (-0.75, -3.75, 0.80), (1.15, -0.95, 0.90)):
		barrel_on(p, V(x, y, zd + 0.03), s)
	crate_on(p, V(0.95, -3.9, zd + 0.03), 0.52, 15)
	crate_on(p, V(-1.15, 0.35, zd + 0.03), 0.46, -12)
	wheel(p, (0, yb + 0.62, zc + 0.68), 0.33)
	n = crew(p, [
		(V(0, yb + 1.10, zc + 0.03), 0, 1.02, ((0.26, -0.42, 1.04), (-0.26, -0.42, 1.04)), {"kind": 0, "stride": 0.06}),
		(V(-1.05, yb + 0.42, zc + 0.03), -18, 1.08, ((0.34, -0.40, 1.20), (-0.38, -0.10, 0.88)), {"kind": 2, "stride": 0.14, "hold": {0: ("blade", (0.05, -0.8, 0.45))}}),
		(V(1.08, -2.15, zd + 0.03), 82, 0.98, ((0.22, -0.40, 0.98), (-0.22, -0.40, 0.98)), {"kind": 1, "lean": 0.10, "stride": 0.15}),
		(V(-1.10, -2.45, zd + 0.03), -78, 0.98, READY, {"kind": 0, "stride": 0.15}),
		(V(0.10, -5.05, zd + 0.24), 6, 1.04, UP(), {"kind": 0, "stride": 0.18, "holds": (0, (0.15, -0.10, 1.0))}),
		(V(0.62, 0.95, zd + 0.03), 40, 0.98, UP(0.36), {"kind": 0, "stride": 0.12, "holds": (0, (0.2, -0.2, 1.0))}),
		(V(-1.12, 1.15, zd + 0.03), -64, 0.98, ((0.30, -0.36, 0.96), (-0.30, -0.36, 0.96)), {"kind": 1, "lean": 0.08, "stride": 0.12}),
		(V(1.15, 0.445 * L, zc + 0.03), 120, 0.98, READY, {"kind": 0, "stride": 0.10})])
	marker("lamp", tuple(f + V(0, 0, 1.2)), p)
	lay_along_x()
	build_objects()
	idle = {"sail_%d" % i: lambda ph, i=i: (None, (0, S(ph, 1, i * 0.3) * 1.9, 0), None) for i in range(3)}
	idle.update(life(n))
	kick = {p: lambda ph: (None, (5 * math.sin(math.tau * ph) * (1 - ph), 0, 0), None)}
	kick.update(life(n, 1.6))
	anims({"idle": (90, idle), "fire": (30, kick)}, n=12)
	export("flagship", ao_dist=0.7)


ALL = {"rowboat": rowboat, "brig": brig, "flagship": flagship}
if __name__ == "__main__":
	which = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["all"]
	for k, fn in ALL.items():
		if "all" in which or k in which:
			fn()
