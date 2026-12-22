import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import kit
from critter import V, slab, bez, barn, rot_to, tusk, leaf

# Every defence stands on a pad: origin = centre of the pad top, front (towards the camera) = -Y, footprint inside 0.95 m.
# The part called "turret" turns to aim; the game rotates it round its vertical axis.


# ------------------------------------------------------------------ carpentry and brasswork
def bolt(p, c, s=0.022, mat="brass_old"):
	sphere(p, mat, s, c, seg=6, rings=4)


def beam(p, a, b, w=0.12, h=0.12, mat="timber", up=(0, 0, 1), straps=(), bev=0.0):
	"""a squared timber from a to b with brass straps at the given places along it (0 to 1)"""
	a, b = V(a), V(b)
	d = (b - a).normalized()
	n = V(up) - d * V(up).dot(d)
	n.normalize()
	s = d.cross(n)
	M = Matrix((s, d, n)).transposed()
	L = (b - a).length
	box(p, mat, (w, L, h), (a + b) / 2, M, bevel=0.016, tint=rnd(0.82, 1.15))
	for t in straps:
		c = a.lerp(b, t)
		box(p, "brass_old", (w + 0.030, 0.07, h + 0.030), c, M, bevel=0.010)
		for sx in (-1, 1):
			bolt(p, c + s * sx * (w / 2 + 0.018))
			bolt(p, c + s * sx * w * 0.25 + n * (h / 2 + 0.018))
	return M


def lashing(p, c, d, r, n=4, th=0.024):
	"""rope wound round something running along d"""
	d = V(d).normalized()
	for k in range(n):
		torus(p, "rope", r, th, V(c) + d * (k - (n - 1) / 2) * th * 1.75, rot=rot_to(d), seg=14, segr=5)


def cross_lash(p, c, u, v, s, out, th=0.022):
	"""an X of rope on the face of a joint"""
	c, u, v, out = V(c), V(u) * s, V(v) * s, V(out)
	for sg in (-1, 1):
		for o in (-0.5, 0.5):
			q = (u * o * 0.35)
			rope(p, [c + q - u - v * sg, c + q + out * th * (1.6 + 0.5 * sg), c + q + u + v * sg], th)


def wave(p, c, u, v, s, mat="brass", r=0.016, out=None, curve=None):
	"""the curling wave sign. curve(x) bends it round a surface: extra offset for a sideways distance x"""
	c, u, v = V(c), V(u), V(v)
	pts = [(-1.0 + i / 6 * 0.72, -0.34 + 0.10 * math.sin(i / 6 * 3.14)) for i in range(6)]
	for i in range(20):
		t = i / 19
		th = -math.pi * 0.62 + t * 2 * math.pi * 1.28
		q = 0.50 * (1 - t * 0.72)
		pts.append((math.cos(th) * q * 0.95 + 0.02, math.sin(th) * q + 0.08))
	def at(x, y):
		return c + u * x * s + v * y * s + (curve(x * s) if curve else V(0, 0, 0))
	tube(p, mat, [at(x, y) for x, y in pts], [r * (0.55 + 0.09 * min(i, 6)) for i in range(len(pts))], n=5)
	tube(p, mat, [at(0.16, -0.40), at(0.55, -0.32), at(0.88, -0.12), at(1.05, 0.06)], [r * 1.1, r * 1.0, r * 0.8, r * 0.4], n=5)


def hang(p, a, out, L=0.28, s=0.9, rise=0.10):
	"""a lantern hanging from a curled bracket that starts at a and reaches along out"""
	a, out = V(a), V(out).normalized()
	e = a + out * L
	tube(p, "brass_old", [a, a + out * L * 0.35 + V(0, 0, rise), a + out * L * 0.8 + V(0, 0, rise * 1.1), e + V(0, 0, rise * 0.4), e], [0.020, 0.018, 0.016, 0.014, 0.012], n=6)
	c = e - V(0, 0, 0.40 * s)
	cyl(p, "brass_old", 0.115 * s, 0.045 * s, c, n=8, smooth=False)
	cyl(p, "glass", 0.094 * s, 0.19 * s, c + V(0, 0, 0.045 * s), n=8, smooth=False)
	for k in range(4):
		m = k * math.pi / 2 + math.pi / 4
		box(p, "brass", (0.020 * s, 0.020 * s, 0.20 * s), c + V(math.cos(m) * 0.098 * s, math.sin(m) * 0.098 * s, 0.14 * s), (0, 0, 45), bevel=0)
	torus(p, "brass", 0.092 * s, 0.009 * s, c + V(0, 0, 0.14 * s), seg=10, segr=4)
	lathe(p, "brass_old", [(0.108 * s, 0.235 * s), (0.085 * s, 0.28 * s), (0.045 * s, 0.33 * s), (0.03 * s, 0.37 * s), (0.0, 0.38 * s)], c, n=8, smooth=False)


def star(p, c, n, s=0.09, turn=0.0):
	"""a starfish lying on a face"""
	c, n = V(c), V(n).normalized()
	t = n.cross(V(0, 0, 1) if abs(n.z) < 0.9 else V(1, 0, 0)).normalized()
	b = n.cross(t)
	for k in range(5):
		a = turn + k * 2 * math.pi / 5
		d = t * math.cos(a) + b * math.sin(a)
		tube(p, "coral", [c + n * 0.01, c + d * s * 0.5 + n * 0.018, c + d * s + n * 0.004], [s * 0.26, s * 0.20, s * 0.06], n=5)


def shells(p, c, n, count=5, s=0.045, spread=0.10):
	c, n = V(c), V(n).normalized()
	t = n.cross(V(0, 0, 1) if abs(n.z) < 0.9 else V(1, 0, 0)).normalized()
	b = n.cross(t)
	g = math.pi * (3 - math.sqrt(5))
	for i in range(count):
		q = spread * math.sqrt(i / max(1, count - 1))
		barn(p, c + t * math.cos(g * i) * q + b * math.sin(g * i) * q, n, s * rnd(0.7, 1.2), n=7)


def ring_pull(p, c, r=0.10):
	"""a brass mooring ring on a plate, facing the camera"""
	c = V(c)
	box(p, "brass_old", (r * 0.8, 0.04, r * 0.9), c + V(0, 0, r * 0.7), bevel=0.012)
	sphere(p, "brass", r * 0.28, c + V(0, -0.03, r * 0.7), seg=8, rings=6)
	torus(p, "brass", r, r * 0.17, c + V(0, -0.05, -r * 0.25), rot=(82, 0, 0), seg=18, segr=7)


def plinth(r0, r1, h, row=0.21, blen=0.34, cap=True):
	"""a round tapering drum of heavy blocks with a paved top"""
	stone_ring("base", r0, 0, h, "stone", r1=r1, row=row, blen=blen, depth=0.24, jitter=0.02, bevel=0.035, top_cap=True)
	cyl("base", "mortar", r1 - 0.02, 0.02, (0, 0, h - 0.03), n=20, smooth=False)
	if cap:
		stone_ring("base", r1 + 0.015, h, h + 0.09, "stone", row=0.09, blen=0.34, depth=0.20, jitter=0.012, bevel=0.025, mortar=False)
		cyl("base", "stone_dark", r1 - 0.06, 0.075, (0, 0, h), n=20, smooth=False)
	return h + (0.09 if cap else 0)


def around(r, a, z):
	return V(math.cos(a) * r, math.sin(a) * r, z)


def rail(p, r, z, n, h=0.20, posts=2, ball=0.03, th=0.016, gap=None):
	"""brass rail round a deck with n sides"""
	for i in range(n):
		a0, a1 = [(i + k) * 2 * math.pi / n + math.pi / n for k in (0, 1)]
		if gap and gap(i):
			continue
		A, B = around(r, a0, z), around(r, a1, z)
		for zz in (h, h * 0.5):
			tube(p, "brass", [A + V(0, 0, zz), B + V(0, 0, zz)], th if zz == h else th * 0.7, n=5)
		for k in range(posts):
			q = A.lerp(B, k / posts)
			cyl(p, "brass_old", th * (1.5 if k == 0 else 0.9), h + (0.03 if k == 0 else 0), q, n=6)
			if k == 0:
				sphere(p, "brass", ball, q + V(0, 0, h + 0.05), seg=8, rings=6)


def deck(p, r, z, n, th=0.09, mat="timber"):
	"""a planked deck with n sides, brass bound"""
	ring = [(math.cos(i * 2 * math.pi / n + math.pi / n) * r, math.sin(i * 2 * math.pi / n + math.pi / n) * r) for i in range(n)]
	poly_prism(p, "timber_dark", [(x * 0.97, y * 0.97) for x, y in ring], th * 0.8, (0, 0, z), bevel=0.0)
	m = int(r * 2 / 0.13)
	for k in range(m):
		x = -r + (k + 0.5) * 2 * r / m
		# how long a plank fits inside the ring here
		half = r
		for i in range(n):
			(x0, y0), (x1, y1) = ring[i], ring[(i + 1) % n]
			if min(x0, x1) <= x <= max(x0, x1) and abs(x1 - x0) > 1e-6:
				half = min(half, abs(y0 + (y1 - y0) * (x - x0) / (x1 - x0)))
		box(p, mat, (2 * r / m * 0.93, half * 1.96, 0.035), (x, 0, z + th * 0.8 + 0.012), bevel=0.008, tint=rnd(0.8, 1.2))
	for i in range(n):
		A, B = V(*ring[i], z + th * 0.45), V(*ring[(i + 1) % n], z + th * 0.45)
		beam(p, A, B, 0.055, th * 1.05, "timber")
		box(p, "brass_old", (0.10, 0.10, th * 1.35), A, (0, 0, math.degrees(i * 2 * math.pi / n + math.pi / n)), bevel=0.014)
		bolt(p, A * 1.0 + V(A.x, A.y, 0).normalized() * 0.055, 0.02, "brass")
	return z + th * 0.8 + 0.03


# ------------------------------------------------------------------ harpoon
def harpoon_head(p, tip, s=1.0, back=False):
	"""a broad barbed point lying flat, so its shape shows from above"""
	d = 1 if back else -1
	y0 = tip[1]
	sh = [(0, 0), (0.115, 0.30), (0.055, 0.235), (0.042, 0.34), (-0.042, 0.34), (-0.055, 0.235), (-0.115, 0.30)]
	poly_prism(p, "steel", [(x * s, -y * s * d) for x, y in sh], 0.026 * s, (tip[0], y0, tip[2] - 0.013 * s), bevel=0.009, tint=1.15)
	poly_prism(p, "steel", [(0, -0.05 * d * s), (0.02 * s, -0.33 * d * s), (-0.02 * s, -0.33 * d * s)], 0.052 * s, (tip[0], y0, tip[2] - 0.026 * s), tint=0.85)
	cyl(p, "brass_old", 0.045 * s, 0.08 * s, (tip[0], y0 - 0.36 * s * d + (0 if d > 0 else 0), tip[2]), rot=(90 * d, 0, 0), n=8)


def harpoon(lvl):
	"""a brass-bound winch gun on a stone drum, throwing a long barbed harpoon"""
	reset(10 + lvl)
	part("base")
	r0, r1, h = [(0.67, 0.50, 0.40), (0.72, 0.54, 0.46), (0.80, 0.58, 0.50)][lvl - 1]
	z0 = plinth(r0, r1, h)
	star("base", around(r0 + 0.03, -1.05, 0.14), around(1, -1.05, 0.15), 0.105, 0.3)
	shells("base", around(r0 + 0.02, -2.15, 0.12), around(1, -2.15, 0.2), 6, 0.048, 0.11)
	shells("base", around(r0 + 0.02, 0.7, 0.10), around(1, 0.7, 0.2), 4, 0.042, 0.08)
	if lvl == 1:
		ring_pull("base", (0, -r1 - 0.12, h * 0.52), 0.095)
	else:
		# teal plates with the wave sign bent round the drum
		rr = (r0 + r1) / 2 + 0.05
		for c in ([-math.pi / 2] if lvl == 2 else [-math.pi / 2, math.pi / 6, math.pi * 5 / 6]):
			pts = [around(rr, c - 0.52 + i * 1.04 / 8, h * 0.56) for i in range(9)]
			slab("base", "plank_teal", pts, [around(1, c - 0.52 + i * 1.04 / 8, 0.1) for i in range(9)], h * 0.62, 0.035, 0, 1.05)
			for zz in (h * 0.24, h * 0.88):
				tube("base", "brass", [V(q.x, q.y, zz) * 1.0 + V(q.x, q.y, 0).normalized() * 0.03 for q in pts], 0.022, n=5)
			t = around(1, c + math.pi / 2, 0)
			n = around(1, c, 0)
			wave("base", n * (rr + 0.05) + V(0, 0, h * 0.55), t, V(0, 0, 1), 0.165, "gold_line" if False else "brass", 0.017,
				curve=lambda x, n=n, rr=rr: n * (math.sqrt(max(0.01, rr * rr - x * x)) - rr))
		if lvl == 3:
			ring_pull("base", (0, -r0 - 0.03, 0.12), 0.075)
	part("turret", pivot=(0, 0, z0))
	t = "turret"
	lathe(t, "brass_old", [(0.0, 0.0), (0.46, 0.0), (0.47, 0.03), (0.44, 0.075), (0.30, 0.085), (0.28, 0.13), (0.0, 0.13)], (0, 0, z0), n=24, smooth=False)
	for k in range(12):
		bolt(t, around(0.40, k * math.pi / 6, z0 + 0.09), 0.022, "brass")
	zc = z0 + [0.56, 0.60, 0.64][lvl - 1]      # the height of the gun
	# cradle: two bowed timbers each side, faced with brass
	for sx in (-1, 1):
		x = sx * 0.27
		for y1, y2, top in ((-0.12, -0.52, zc - 0.10), (0.14, 0.40, zc - 0.10)):
			pts = bez((x, y1, z0 + 0.08), (x, y1 + (y2 - y1) * 0.15, zc - 0.12), (x, y2, top), 6)
			slab(t, "timber", [q - V(sx * 0.045, 0, 0) for q in pts], (sx, 0, 0), [0.19, 0.17, 0.155, 0.145, 0.14, 0.13, 0.12], 0.09, 0, rnd(0.9, 1.1))
			for sd in (-1, 1):
				tube(t, "brass_old", [q + V(sx * 0.045, 0, 0) + ((pts[min(i + 1, 6)] - pts[max(i - 1, 0)]).normalized().cross(V(1, 0, 0))) * sd * (0.085 - 0.004 * i) for i, q in enumerate(pts)], 0.014, n=4)
			for i in (1, 3, 5):
				bolt(t, pts[i] + V(sx * 0.055, 0, 0), 0.024, "brass")
	beam(t, (-0.34, 0, z0 + 0.17), (0.34, 0, z0 + 0.17), 0.15, 0.12, "timber", straps=(0.12, 0.88))
	# the winch drum lying along the gun, wound with rope between square brass frames
	dr = [0.185, 0.195, 0.205][lvl - 1]
	ya, yb = -0.26, 0.26
	cyl(t, "timber_dark", dr * 0.86, yb - ya, (0, yb, zc), n=14, rot=(90, 0, 0))
	m = int((yb - ya - 0.06) / 0.040)
	for k in range(m):
		torus(t, "rope", dr, 0.023, (0, ya + 0.05 + k * 0.040, zc), rot=(90, 0, 0), seg=16, segr=5, tint=rnd(0.85, 1.12))
	for y in (ya - 0.02, yb + 0.02):
		q = dr + 0.055
		for a, b in (((-q, -q), (q, -q)), ((q, -q), (q, q)), ((q, q), (-q, q)), ((-q, q), (-q, -q))):
			beam(t, (a[0], y, zc + a[1]), (b[0], y, zc + b[1]), 0.075, 0.07, "brass_old", up=(0, 1, 0))
		for a in ((-q, -q), (q, -q), (q, q), (-q, q)):
			box(t, "brass", (0.10, 0.10, 0.10), (a[0], y, zc + a[1]), bevel=0.02)
			bolt(t, (a[0], y - 0.055, zc + a[1]), 0.02)
	for sx in (-1, 1):
		tube(t, "brass_old", [(sx * (dr + 0.055), ya, zc + dr + 0.055), (sx * (dr + 0.055), yb, zc + dr + 0.055)], 0.022, n=6)
	# breech and muzzle
	ys = -1.0
	L = [1.02, 1.12, 1.26][lvl - 1]
	lathe(t, "brass", [(0.0, 0.30), (0.10, 0.30), (0.13, 0.27), (0.13, 0.20), (0.155, 0.19), (0.155, 0.12), (0.12, 0.10), (0.12, 0.0), (0.0, 0.0)], (0, 0.28, zc), n=14, rot=(-90, 0, 0), smooth=False)
	lathe(t, "plank_teal", [(0.135, 0.115), (0.150, 0.11), (0.150, 0.02), (0.135, 0.01)], (0, 0.28, zc), n=14, rot=(-90, 0, 0), smooth=False)
	lathe(t, "brass", [(0.14, 0.0), (0.14, 0.08), (0.10, 0.10), (0.10, 0.20), (0.125, 0.21), (0.125, 0.26), (0.075, 0.28), (0.075, 0.38), (0.095, 0.39), (0.095, 0.43), (0.05, 0.44)], (0, -0.28, zc), n=14, rot=(90, 0, 0), smooth=False)
	tube(t, "steel", [(0, 0.50, zc), (0, -L - 0.10, zc)], 0.030, n=8)
	for k in range(2 + lvl):
		cyl(t, "brass_old", 0.042, 0.035, (0, -0.74 - k * 0.075, zc), rot=(90, 0, 0), n=8)
	harpoon_head(t, (0, -L - 0.36, zc), 1.10 + 0.08 * lvl)
	if lvl == 1:
		harpoon_head(t, (0, 0.98, zc), 0.95, back=True)
	else:
		cone(t, "brass", 0.085, 0.16, (0, 0.58, zc), n=10, rot=(-90, 0, 0), smooth=False, r2=0.03)
	# the bow behind the point: what drives it
	bw = [0.52, 0.60, 0.70][lvl - 1]
	arm = [V(-bw, -0.34, zc + 0.02), V(-bw * 0.62, -0.52, zc + 0.05), V(0, -0.60, zc + 0.03), V(bw * 0.62, -0.52, zc + 0.05), V(bw, -0.34, zc + 0.02)]
	slab(t, "timber", arm, (0, 0, 1), [0.055, 0.095, 0.13, 0.095, 0.055], 0.06, 0, 1.05)
	tube(t, "brass_old", [q + V(0, -0.045, 0.045) for q in arm], 0.012, n=4)
	for sx in (-1, 1):
		sphere(t, "brass", 0.042, (sx * bw, -0.34, zc + 0.045), seg=8, rings=6)
		tube(t, "rope", [(sx * bw, -0.34, zc + 0.05), (sx * 0.06, 0.30, zc + 0.07)], 0.011, n=4)
	hang(t, (-0.33, 0.12, z0 + 0.40), (-1, 0.1, 0), 0.26, 1.05)
	if lvl >= 2:
		hang(t, (0.33, 0.12, z0 + 0.40), (1, 0.1, 0), 0.26, 1.05)
		# the winding gear
		big_gear(t, (-0.40, 0.12, zc + 0.02), 0.25 if lvl == 2 else 0.22, 12)
	if lvl == 3:
		R_ = 0.50
		for x in (-0.36, 0.36):
			torus(t, "brass", R_, 0.036, (x, 0.02, zc - 0.02), rot=(0, 90, 0), seg=30, segr=6)
			for k in range(8):
				a = k * math.pi / 4 + 0.2
				tube(t, "brass_old", [(x, 0.02 + math.cos(a) * 0.14, zc - 0.02 + math.sin(a) * 0.14), (x, 0.02 + math.cos(a) * R_, zc - 0.02 + math.sin(a) * R_)], 0.018, n=5)
				bolt(t, (x + math.copysign(0.03, x), 0.02 + math.cos(a) * R_, zc - 0.02 + math.sin(a) * R_), 0.034, "brass")
			cyl(t, "brass_old", 0.10, 0.06, (x - 0.03, 0.02, zc - 0.02), rot=(0, 90, 0), n=12, smooth=False)
		for k in range(6):
			a = 0.5 + k * 0.42
			tube(t, "brass_old", [(-0.36, 0.02 + math.cos(a) * R_, zc - 0.02 + math.sin(a) * R_), (0.36, 0.02 + math.cos(a) * R_, zc - 0.02 + math.sin(a) * R_)], 0.015, n=5)
		for sx in (-1, 1):
			pennant(t, V(sx * 0.42, -0.20, z0 + 0.40), 0.20, 0.42)
	export("harpoon_%d" % lvl)


def big_gear(p, c, r, teeth=12, w=0.07):
	"""a cog facing sideways"""
	c = V(c)
	torus(p, "brass", r, w * 0.48, c, rot=(0, 90, 0), seg=24, segr=6)
	for k in range(teeth):
		a = 2 * math.pi * k / teeth
		box(p, "brass", (w * 0.95, w * 1.05, w * 1.1), c + V(0, math.cos(a), math.sin(a)) * (r + w * 0.55), (math.degrees(a), 0, 0), bevel=0.010)
	for k in range(6):
		a = math.pi * k / 3 + 0.3
		beam(p, c, c + V(0, math.cos(a), math.sin(a)) * r, 0.045, 0.04, "brass_old", up=(1, 0, 0))
	cyl(p, "brass", 0.075, w * 1.6, c - V(w * 0.8, 0, 0), rot=(0, 90, 0), n=10, smooth=False)


def pennant(p, a, w, L, mat="teal_cloth", sway=0.03, sign=True, rot=0.0):
	"""a swallow-tailed banner hanging from a brass bar"""
	a = V(a)
	u = V(math.cos(rot), math.sin(rot), 0)
	n = V(math.sin(rot), -math.cos(rot), 0)
	tube(p, "brass", [a - u * w * 0.62, a + u * w * 0.62], 0.016, n=5)
	for sx in (-1, 1):
		sphere(p, "brass", 0.026, a + u * sx * w * 0.64, seg=6, rings=5)
	bm = bmesh.new()
	rows = []
	N = 6
	for i in range(N + 1):
		t_ = i / N
		row = []
		for j in range(5):
			s = j / 4 - 0.5
			z = -L * t_ - (0 if i < N else -0.24 * L * (1 - abs(s) * 2))
			row.append(bm.verts.new(a + u * s * w * (1 - 0.06 * t_) + V(0, 0, z) + n * (math.sin(t_ * 4 + s * 3) * sway)))
		rows.append(row)
	fs = [bm.faces.new((rows[i][j], rows[i + 1][j], rows[i + 1][j + 1], rows[i][j + 1])) for i in range(N) for j in range(4)]
	dup = bmesh.ops.duplicate(bm, geom=fs + list({v for f in fs for v in f.verts}) + list({e for f in fs for e in f.edges}))
	bmesh.ops.reverse_faces(bm, faces=[g for g in dup["geom"] if isinstance(g, bmesh.types.BMFace)])
	kit._put(p, bm, mat, (0, 0, 0), (0, 0, 0), 1.0, True)
	if sign:
		wave(p, a + V(0, 0, -L * 0.44) + n * (sway + 0.015), u, V(0, 0, 1), w * 0.38, "cream", 0.013)


# ------------------------------------------------------------------ fog bell
def bell(lvl):
	"""a great green-gold bell hung between lashed timbers"""
	reset(20 + lvl)
	part("base")
	W = [1.34, 1.42, 1.50][lvl - 1]
	px = W * 0.5 - 0.10
	fh = [0.24, 0.28, 0.42][lvl - 1]
	# two stone feet and the steps between them
	for sx in (-1, 1):
		stone_base("base", 0.50, 0.78, fh, "stone", (sx * px, 0, 0), row=max(0.13, fh / 2), blen=0.27, taper=0.14, cap_mat="stone")
		if lvl == 3:
			arch_window("base", V(sx * px, -0.40, 0.09), 0.17, 0.24)
	stone_base("base", px * 2 - 0.40, 0.62, 0.12, "stone", (0, 0, 0), row=0.12, blen=0.32)
	for k in range(3):
		box("base", "stone", ((px * 2 - 0.46) / 3 * 0.94, 0.52, 0.05), ((k - 1) * (px * 2 - 0.46) / 3, 0.02, 0.115), bevel=0.02)
	if lvl == 3:
		stone_base("base", px * 2 - 0.40, 0.40, 0.12, "stone", (0, 0.06, 0.12), row=0.12, blen=0.32)
	star("base", (px - 0.02, -0.42, 0.09), (0, -1, 0.1), 0.105, 0.4)
	shells("base", (-px - 0.02, -0.42, 0.08), (0, -1, 0.3), 6, 0.045, 0.11)
	shells("base", (px + 0.25, 0.15, 0.08), (1, 0, 0.3), 4, 0.04, 0.08)
	z0 = fh + 0.10
	H = [1.20, 1.26, 1.16][lvl - 1] + (0.0 if lvl < 3 else 0.0)
	zb = z0 + H                    # middle of the beam
	pw = [0.17, 0.20, 0.21][lvl - 1]
	for sx in (-1, 1):
		x = sx * px
		box("base", "timber", (pw + 0.13, pw + 0.15, 0.20), (x, 0, z0 + 0.08), bevel=0.022)
		for zz in (0.02, 0.17):
			box("base", "brass_old", (pw + 0.16, pw + 0.18, 0.045), (x, 0, z0 + zz), bevel=0.012)
		if lvl < 3:
			beam("base", (x, 0, z0), (x, 0, zb + 0.02), pw, pw, "plank_teal", up=(0, 1, 0))
			for sy in (-1, 1):
				beam("base", (x, sy * pw * 0.44, z0 + 0.1), (x, sy * pw * 0.44, zb), pw * 0.36, 0.05, "timber", up=(0, 1, 0))
		else:
			# carved posts with a teal panel and a domed cap
			beam("base", (x, 0, z0), (x, 0, zb + 0.10), pw, pw, "timber", up=(0, 1, 0))
			box("base", "plank_teal", (pw * 0.62, pw + 0.03, H * 0.48), (x, 0, z0 + H * 0.52), bevel=0.01)
			for zz in (0.24, 0.80):
				box("base", "brass", (pw + 0.05, pw + 0.05, 0.05), (x, 0, z0 + H * zz), bevel=0.012)
			lathe("base", "brass", [(0.0, 0.0), (0.10, 0.0), (0.10, 0.05), (0.15, 0.07), (0.15, 0.10), (0.10, 0.16), (0.03, 0.20), (0.03, 0.23), (0.0, 0.24)], (x, 0, zb + 0.16), n=12, smooth=False)
		if lvl >= 2:
			lashing("base", (x, 0, z0 + H * 0.56), (0, 0, 1), pw * 0.70, 4, 0.024) if lvl == 2 else None
			beam("base", (x - sx * 0.02, 0, z0 + H * 0.62), (x - sx * 0.30, 0, zb - 0.06), 0.075, 0.075, "plank_teal", up=(0, 1, 0))
			beam("base", (x + sx * 0.20, 0, z0 + 0.05), (x + sx * 0.03, 0, z0 + H * 0.45), 0.08, 0.08, "plank_teal", up=(0, 1, 0))
		else:
			beam("base", (x - sx * 0.02, 0, z0 + H * 0.70), (x - sx * 0.26, 0, zb - 0.06), 0.07, 0.07, "plank_teal", up=(0, 1, 0))
	bl = W * 0.5 + [0.12, 0.14, 0.20][lvl - 1]
	beam("base", (-bl, 0, zb), (bl, 0, zb), 0.21, 0.20, "timber", straps=(0.03, 0.97) if lvl == 1 else (0.03, 0.10, 0.90, 0.97))
	for sx in (-1, 1):
		if lvl == 1 or (lvl == 2 and sx < 0):
			box("base", "timber", (0.20, 0.15, 0.14), (sx * px, 0, zb + 0.15), bevel=0.025)
			cross_lash("base", (sx * px, -0.12, zb), (1, 0, 0), (0, 0, 1), 0.13, (0, -1, 0), 0.024)
			cross_lash("base", (sx * px, 0, zb + 0.115), (1, 0, 0), (0, 1, 0), 0.12, (0, 0, 1), 0.024) if lvl == 1 else None
			lashing("base", (sx * px, 0, zb - 0.16), (0, 0, 1), pw * 0.68, 3, 0.024)
		elif lvl == 2:
			box("base", "brass_old", (0.30, 0.27, 0.28), (sx * px, 0, zb + 0.02), bevel=0.03)
			for a in (-1, 1):
				for b_ in (-1, 1):
					bolt("base", (sx * px + a * 0.10, -0.14, zb + 0.02 + b_ * 0.09), 0.026, "brass")
					bolt("base", (sx * px + a * 0.10, b_ * 0.09, zb + 0.165), 0.026, "brass")
		else:
			box("base", "brass_old", (0.27, 0.26, 0.24), (sx * px, 0, zb), bevel=0.03)
			pennant("base", V(sx * (bl + 0.03), -0.02, zb - 0.10), 0.22, 0.62)
			lashing("base", (sx * px * 0.52, 0, zb), (1, 0, 0), 0.155, 3, 0.024)
	lashing("base", (0, 0, zb), (1, 0, 0), 0.155, 6, 0.026) if lvl < 3 else None
	if lvl == 3:
		cyl("base", "brass", 0.20, 0.10, (0, -0.10, zb + 0.02), rot=(90, 0, 0), n=20, bevel=0.015)
		cyl("base", "plank_teal", 0.155, 0.02, (0, -0.195, zb + 0.02), rot=(90, 0, 0), n=20)
		wave("base", (0, -0.225, zb + 0.0), (1, 0, 0), (0, 0, 1), 0.115, "brass", 0.013)
		torus("base", "brass", 0.20, 0.028, (0, 0, zb + 0.13), seg=20, segr=6)
	hang("base", (-px - 0.08, 0, z0 + H * 0.72), (-1, -0.25, 0), 0.24, 1.10)
	if lvl == 3:
		hang("base", (px + 0.08, 0, z0 + H * 0.72), (1, -0.25, 0), 0.24, 1.10)
	if lvl == 2:
		big_gear("base", (px + 0.24, 0, zb - 0.12), 0.15, 10, 0.05)
		rope("base", [(px + 0.24, -0.15, zb - 0.14), (px + 0.25, -0.17, z0 + 0.35), (px + 0.22, -0.20, 0.30)], 0.020)
		sphere("base", "brass", 0.045, (px + 0.22, -0.20, 0.27), seg=8, rings=6)
	# the bell itself
	pz = zb - 0.10
	part("bell", pivot=(0, 0, pz))
	b = [1.0, 1.06, 1.08][lvl - 1]
	torus("bell", "brass_old", 0.075, 0.022, (0, 0, pz - 0.05), rot=(90, 0, 0), seg=14, segr=6)
	zt = pz - 0.13
	def prof(k):
		return [(0.0, 0.0), (0.12 * k, 0.0), (0.185 * k, -0.035), (0.215 * k, -0.11), (0.225 * k, -0.22), (0.245 * k, -0.33), (0.285 * k, -0.43), (0.345 * k, -0.51), (0.385 * k, -0.55)]
	pr = [(r_ * b, zt + z * b) for r_, z in prof(1.0)]
	lathe("bell", "bell_green", pr, n=32, tint=1.05)
	lathe("bell", "brass", [(0.375 * b, zt - 0.535 * b), (0.405 * b, zt - 0.55 * b), (0.41 * b, zt - 0.59 * b), (0.37 * b, zt - 0.61 * b), (0.33 * b, zt - 0.59 * b)], n=32, smooth=False)
	lathe("bell", "bell_in", [(0.335 * b, zt - 0.59 * b), (0.27 * b, zt - 0.46 * b), (0.21 * b, zt - 0.30 * b), (0.18 * b, zt - 0.08 * b), (0.0, zt - 0.05 * b)], n=24)
	cyl("bell", "brass_old", 0.10 * b, 0.06, (0, 0, zt - 0.01), n=14, r2=0.07 * b, smooth=False)
	def rad(z):
		q = prof(1.0)
		for (r0, a), (r1, c) in zip(q, q[1:]):
			if a >= z >= c and a != c:
				return (r0 + (r1 - r0) * (a - z) / (a - c)) * b
		return 0.38 * b
	for z in (-0.075, -0.125, -0.44, -0.485):
		torus("bell", "brass", rad(z) + 0.006, 0.013, (0, 0, zt + z * b), seg=32, segr=5)
	for k in range(4):
		a = -math.pi / 2 + k * math.pi / 2
		n_, t_ = around(1, a, 0), around(1, a + math.pi / 2, 0)
		R0 = rad(-0.29) + 0.016
		wave("bell", n_ * R0 + V(0, 0, zt - 0.285 * b), t_, V(0, 0, 1), 0.185 * b, "cream" if False else "brass", 0.017,
			curve=lambda x, n_=n_, R0=R0: n_ * (math.sqrt(max(0.001, R0 * R0 - min(abs(x), R0 * 0.97) ** 2)) - R0))
	tube("bell", "iron", [(0, 0, zt - 0.08), (0, 0, zt - 0.62 * b)], 0.018, n=5)
	sphere("bell", "brass", 0.080 * b, (0, 0, zt - 0.68 * b), seg=12, rings=8)
	build_objects()
	a = new_action("ring")
	keys(a, "bell", cycle(16, lambda ph: (None, (math.sin(ph * 3 * 2 * math.pi) * 20 * (1 - ph) ** 1.4, 0, 0), None), 40))
	export("bell_%d" % lvl)


def arch_window(p, c, w, h, rot=0.0, bars=True):
	"""a lit arched window in a stone surround; c = middle of the sill on the wall's face, rot = turn round the vertical"""
	c = V(c)
	M = Euler((0, 0, rot)).to_matrix()
	def at(x, y, z):
		return c + M @ V(x, y, z)
	r = w / 2
	pts = [(-r, 0), (r, 0)] + [(math.cos(a) * r, h - r + math.sin(a) * r) for a in [i / 8 * math.pi for i in range(9)]]
	bm = bmesh.new()
	f = bm.faces.new([bm.verts.new(at(x, 0.0, z)) for x, z in pts])
	bm.normal_update()
	if f.normal.dot(M @ V(0, -1, 0)) < 0:
		bmesh.ops.reverse_faces(bm, faces=[f])
	kit._put(p, bm, "window", (0, 0, 0), (0, 0, 0), 1.0, False)
	n = 7
	for i in range(n):
		a = (i + 0.5) / n * math.pi
		q = at(math.cos(a) * (r + 0.045), -0.02, h - r + math.sin(a) * (r + 0.045))
		box(p, "stone_pale", (0.085, 0.09, (r + 0.045) * math.pi / n * 0.92), q, M @ Euler((0, -a, 0)).to_matrix(), bevel=0.014)
	for sx in (-1, 1):
		for k in range(2):
			box(p, "stone_pale", (0.085, 0.09, (h - r) / 2 * 0.94), at(sx * (r + 0.045), -0.02, (h - r) * (0.25 + 0.5 * k)), M, bevel=0.014)
	box(p, "stone_pale", (w + 0.20, 0.13, 0.05), at(0, -0.03, -0.02), M, bevel=0.014)
	if bars:
		tube(p, "timber_dark", [at(0, -0.012, 0), at(0, -0.012, h)], 0.011, n=4)
		tube(p, "timber_dark", [at(-r, -0.012, h * 0.45), at(r, -0.012, h * 0.45)], 0.011, n=4)


# ------------------------------------------------------------------ beacon lamp
def whale(p, c, s=1.0):
	"""the golden weather vane"""
	c = V(c)
	tube(p, "brass", [c, c + V(0, 0, 0.20 * s)], 0.016 * s, n=6)
	for d in ((1, 0), (0, 1)):
		tube(p, "brass", [c + V(d[0], d[1], 0) * -0.20 * s + V(0, 0, 0.10 * s), c + V(d[0], d[1], 0) * 0.20 * s + V(0, 0, 0.10 * s)], 0.011 * s, n=5)
		for sg in (-1, 1):
			sphere(p, "brass", 0.028 * s, c + V(d[0], d[1], 0) * sg * 0.21 * s + V(0, 0, 0.10 * s), seg=7, rings=5)
	b = c + V(0, 0, 0.27 * s)
	pts = [b + V(x * s, 0, z * s) for x, z in ((-0.24, 0.00), (-0.20, 0.02), (-0.10, 0.035), (0.02, 0.02), (0.13, 0.00), (0.21, 0.05), (0.25, 0.12))]
	tube(p, "brass", pts, [0.02 * s, 0.062 * s, 0.085 * s, 0.078 * s, 0.046 * s, 0.024 * s, 0.014 * s], n=9)
	for sg in (-1, 1):
		slab(p, "brass", [b + V(0.25, 0, 0.12) * s, b + V(0.29, sg * 0.06, 0.16) * s, b + V(0.28, sg * 0.12, 0.17) * s], (0, 0, 1), [0.04 * s, 0.07 * s, 0.02 * s], 0.014 * s)
		slab(p, "brass", [b + V(-0.08, sg * 0.06, -0.01) * s, b + V(-0.03, sg * 0.15, -0.05) * s], (0, 0, 1), [0.07 * s, 0.03 * s], 0.014 * s)


def lamp(lvl):
	"""a squat stone lighthouse whose great ringed lens turns to the enemy"""
	reset(30 + lvl)
	part("base")
	r0, r1, h = [(0.70, 0.52, 0.62), (0.76, 0.56, 0.66), (0.90, 0.64, 0.66)][lvl - 1]
	stone_ring("base", r0, 0, h, "stone", r1=r1, row=0.165, blen=0.30, depth=0.22, jitter=0.02, bevel=0.032, top_cap=True)
	stone_ring("base", r0 + 0.03, 0, 0.10, "stone_pale", row=0.10, blen=0.36, depth=0.22, bevel=0.03, mortar=False)
	wr = r0 + (r1 - r0) * 0.35 + 0.035
	arch_window("base", (0, -wr - 0.02, 0.13), 0.24, 0.33)
	if lvl == 3:
		for sg in (-1, 1):
			a = -math.pi / 2 + sg * 1.05
			arch_window("base", around(r0 + 0.01, a, 0.10), 0.16, 0.24, rot=sg * 1.05)
	star("base", around(r0 + 0.045, -1.02 if lvl < 3 else -1.16, 0.11), around(1, -1.02, 0.1), 0.085, 0.2)
	shells("base", around(r0 + 0.03, -2.25 if lvl < 3 else -2.02, 0.09), around(1, -2.2, 0.25), 6, 0.042, 0.09)
	shells("base", around(r0 + 0.02, 0.5, 0.09), around(1, 0.5, 0.25), 5, 0.04, 0.08)
	z = h
	# timber gallery on brackets, with teal panels between
	N = 8
	R_ = [0.70, 0.76, 0.86][lvl - 1]
	lathe("base", "plank_teal", [(r1 + 0.02, 0.0), (r1 + 0.03, 0.06), (r1 + 0.03, 0.20), (r1 + 0.05, 0.24)], (0, 0, z - 0.03), n=16, smooth=False)
	for i in range(N):
		a = i * 2 * math.pi / N + math.pi / N
		pts = bez(around(r1 + 0.03, a, z - 0.12), around(r1 + 0.09, a, z + 0.06), around(R_ - 0.05, a, z + 0.19), 4)
		slab("base", "timber", [q + V(-math.sin(a), math.cos(a), 0) * -0.04 for q in pts], V(-math.sin(a), math.cos(a), 0), [0.13, 0.12, 0.11, 0.11, 0.10], 0.08, 0)
		bolt("base", pts[1] + around(0.06, a, 0), 0.024, "brass")
	if lvl >= 2:
		for i in range(N):
			if i % (2 if lvl == 2 else 1) == 0:
				a = i * 2 * math.pi / N
				n_, t_ = around(1, a, 0), around(1, a + math.pi / 2, 0)
				wave("base", n_ * (r1 + 0.065) + V(0, 0, z + 0.075), t_, V(0, 0, 1), 0.10, "brass", 0.012)
	z = deck("base", R_, z + 0.19, N, 0.10)
	rail("base", R_ - 0.05, z, N, 0.19, 2, 0.040 if lvl < 3 else 0.034, 0.018)
	if lvl == 3:
		for i in range(0, N, 2):
			a = i * 2 * math.pi / N + math.pi / N
			q = around(R_ - 0.03, a, z)
			lathe("base", "brass", [(0.05, 0.0), (0.05, 0.05), (0.032, 0.07), (0.032, 0.30), (0.05, 0.32), (0.05, 0.36), (0.07, 0.40), (0.075, 0.45), (0.05, 0.50), (0.0, 0.52)], q, n=10, smooth=False)
	if lvl >= 2:
		for i in range(N):
			if lvl == 2 and i % 2:
				continue
			a0, a1 = i * 2 * math.pi / N + math.pi / N, (i + 1) * 2 * math.pi / N + math.pi / N
			rope("base", sag(around(R_ + 0.03, a0, z - 0.03), around(R_ + 0.03, a1, z - 0.03), 0.15, 8), 0.022)
	# lamp room: brass sill, slender posts, tiled roof
	rr = [0.40, 0.43, 0.50][lvl - 1]
	gh = [0.66, 0.72, 0.82][lvl - 1]
	lathe("base", "timber_dark", [(rr + 0.03, 0.0), (rr + 0.03, 0.09)], (0, 0, z - 0.01), n=N, rot=(0, 0, 22.5), smooth=False)
	lathe("base", "brass", [(rr + 0.05, 0.08), (rr + 0.06, 0.11), (rr + 0.02, 0.13), (0.0, 0.13)], (0, 0, z - 0.01), n=N, rot=(0, 0, 22.5), smooth=False)
	for i in range(N):
		a = i * 2 * math.pi / N + math.pi / N
		cyl("base", "brass_old", 0.022, gh, around(rr, a, z + 0.10), n=6)
		sphere("base", "brass", 0.032, around(rr, a, z + 0.10 + gh * 0.52), seg=7, rings=5)
	# the lens: a glowing heart behind stepped rings of glass, turning to face what it burns
	zc = z + 0.12 + gh * 0.5
	part("turret", pivot=(0, 0, zc))
	t = "turret"
	lr = rr * 0.90
	cyl(t, "brass_old", lr * 0.55, 0.05, (0, 0, z + 0.12), n=14, smooth=False)
	cyl(t, "brass_old", 0.05, gh * 0.5, (0, 0, z + 0.12), n=8)
	for d in (-1, 1):
		rt = (90, 0, 0) if d < 0 else (-90, 0, 0)
		q = V(0, d * lr * 0.20, zc)
		lathe(t, "lens_hot", [(0.0, 0.16), (lr * 0.20, 0.14), (lr * 0.34, 0.085)], q, n=20, rot=rt)
		for k, (a, b_) in enumerate(((0.36, 0.54), (0.57, 0.74), (0.77, 0.95))):
			lathe(t, "glass", [(lr * a, 0.095 - k * 0.025), (lr * (a + b_) / 2, 0.105 - k * 0.028), (lr * b_, 0.045 - k * 0.025)], q, n=24, rot=rt)
			torus(t, "brass", lr * (b_ + 0.012), 0.010, q + V(0, d * (0.045 - k * 0.022), 0), rot=(90, 0, 0), seg=24, segr=4)
	torus(t, "brass", lr * 1.0, 0.034, (0, 0, zc), rot=(90, 0, 0), seg=28, segr=6)
	cyl(t, "glass", lr * 0.95, lr * 0.40, (0, lr * 0.20, zc), rot=(90, 0, 0), n=24)
	z2 = z + 0.10 + gh
	lathe("base", "brass", [(rr - 0.03, 0.0), (rr + 0.05, 0.0), (rr + 0.06, 0.05), (rr + 0.02, 0.07)], (0, 0, z2), n=N, rot=(0, 0, 22.5), smooth=False)
	Rr = rr + [0.10, 0.11, 0.13][lvl - 1]
	rh = [0.30, 0.32, 0.36][lvl - 1]
	rows = 3
	for j in range(rows):
		f0, f1 = j / rows, (j + 1) / rows
		ra, rb = Rr + (0.09 - Rr) * f0, Rr + (0.09 - Rr) * f1
		za, zb = z2 + 0.05 + rh * f0 ** 0.9, z2 + 0.05 + rh * f1 ** 0.9
		for i in range(N):
			a0, a1 = i * 2 * math.pi / N + math.pi / N, (i + 1) * 2 * math.pi / N + math.pi / N
			A0, A1 = around(ra, a0, za), around(ra, a1, za)
			B0, B1 = around(rb, a0, zb), around(rb, a1, zb)
			m = max(1, 3 - j)
			for k in range(m):
				u0, u1 = k / m + 0.012, (k + 1) / m - 0.012
				lo, hi = A0.lerp(A1, (u0 + u1) / 2), B0.lerp(B1, (u0 + u1) / 2)
				nn = (A1 - A0).cross(B0 - A0).normalized()
				slab("base", "roof_tile", [lo - (hi - lo) * 0.10 + nn * 0.012, hi + nn * 0.0], nn, [(A1 - A0).length * (u1 - u0), (B1 - B0).length * (u1 - u0) + 0.01], 0.040, 0.0, rnd(0.82, 1.2))
	for i in range(N):
		a = i * 2 * math.pi / N + math.pi / N
		tube("base", "brass_old", [around(Rr + 0.035, a, z2 + 0.055), around((Rr + 0.09) / 2, a, z2 + 0.09 + rh * 0.52), around(0.08, a, z2 + 0.09 + rh)], 0.022, n=5)
		sphere("base", "brass", 0.034, around(Rr + 0.04, a, z2 + 0.055), seg=7, rings=5)
	lathe("base", "brass", [(0.12, 0.0), (0.13, 0.03), (0.08, 0.06), (0.05, 0.10), (0.07, 0.13), (0.05, 0.17), (0.0, 0.18)], (0, 0, z2 + 0.05 + rh), n=12, smooth=False)
	whale("base", (0, 0, z2 + 0.20 + rh), [0.95, 1.0, 1.15][lvl - 1])
	export("lamp_%d" % lvl)


# ------------------------------------------------------------------ storm watchtower
def cannons(p, c, yaw, n=3, s=1.0, elev=24):
	"""a sheaf of brass barrels on a timber sled"""
	c = V(c)
	M = Euler((0, 0, yaw)).to_matrix() @ Euler((math.radians(-elev), 0, 0)).to_matrix()
	def at(x, y, z):
		return c + M @ (V(x, y, z) * s)
	box(p, "timber", (0.24 * s, 0.26 * s, 0.08 * s), c - V(0, 0, 0.08 * s), (0, 0, math.degrees(yaw)), bevel=0.012)
	for sx in (-1, 1):
		box(p, "timber_dark", (0.04 * s, 0.22 * s, 0.18 * s), c + Euler((0, 0, yaw)).to_matrix() @ V(sx * 0.13 * s, 0, 0.02 * s), (0, 0, math.degrees(yaw)), bevel=0.01)
		cyl(p, "brass_old", 0.05 * s, 0.03 * s, c + Euler((0, 0, yaw)).to_matrix() @ V(sx * 0.15 * s - 0.015 * s, 0, 0.05 * s), rot=(0, 90, math.degrees(yaw)), n=8)
	d = M @ V(0, -1, 0)
	rt = rot_to(d)
	for x, z in ([(0, 0.03)] if n == 1 else [(-0.065, 0.0), (0.065, 0.0), (0, 0.105)][:n]):
		q = at(x, 0.16, z + 0.04)
		k = 0.060 if n > 1 else 0.085
		lathe(p, "brass", [(0.0, -0.05), (k * 0.6, -0.045), (k * 1.05, 0.0), (k * 1.05, 0.10), (k * 0.92, 0.12), (k * 0.85, 0.34), (k * 1.10, 0.355), (k * 1.12, 0.42), (k * 0.75, 0.42), (k * 0.70, 0.30), (0.0, 0.30)], q, n=10, rot=rt, smooth=False, scale=(s, s, s))
		cyl(p, "black", k * 0.70 * s, 0.01, q + d * 0.36 * s, rot=rt, n=10)
		torus(p, "brass_old", k * 1.0 * s, 0.013 * s, q + d * 0.22 * s, rot=rt, seg=12, segr=4)


def crate(p, c, s=0.22, rot=15):
	c = V(c)
	box(p, "wood", (s, s, s), c + V(0, 0, s / 2), (0, 0, rot), bevel=0.012)
	M = Euler((0, 0, math.radians(rot))).to_matrix()
	for sx in (-1, 1):
		for sy in (-1, 1):
			box(p, "timber", (s * 0.16, s * 0.16, s * 1.04), c + M @ V(sx * s * 0.46, sy * s * 0.46, s / 2), (0, 0, rot), bevel=0.006)
	box(p, "timber", (s * 1.06, s * 1.06, s * 0.12), c + V(0, 0, s * 0.95), (0, 0, rot), bevel=0.006)


def watch(lvl):
	"""a tall timber tower full of guns with a lantern on top"""
	reset(40 + lvl)
	part("base")
	w = 1.30
	stone_base("base", w, w, 0.17, "stone", (0, 0, 0), row=0.17, blen=0.34)
	H = [1.15, 1.25, 1.45, 1.50][lvl - 1]
	z = 0.17
	bw, tw = 0.92, 0.64
	def corner(sx, sy, f, k=1.0):
		s = (bw + (tw - bw) * f) / 2 * k
		return V(sx * s, sy * s, z + H * f)
	# solid tapering walls of upright planks, corner posts bound in brass, braces, lit slots
	poly = [corner(-1, -1, 0, 0.9), corner(1, -1, 0, 0.9), corner(1, 1, 0, 0.9), corner(-1, 1, 0, 0.9)]
	for i in range(4):
		a = [(-1, -1), (1, -1), (1, 1), (-1, 1)][i]
		b = [(1, -1), (1, 1), (-1, 1), (-1, -1)][i]
		n = V((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 0)
		m = 5
		for k in range(m):
			u = (k + 0.5) / m
			lo, hi = corner(*a, 0, 0.93).lerp(corner(*b, 0, 0.93), u), corner(*a, 1, 0.93).lerp(corner(*b, 1, 0.93), u)
			slab("base", "timber_dark" if k % 2 else "timber", [lo, hi], n, [bw * 0.93 / m * 0.96, tw * 0.93 / m * 0.96], 0.03, 0, rnd(0.75, 1.05))
		for f in (0.03, 0.52, 0.95):
			A, B = corner(*a, f), corner(*b, f)
			beam("base", A, B, 0.075, 0.085, "timber", straps=(0.5,) if f == 0.52 else ())
		beam("base", corner(*a, 0.06), corner(*b, 0.48), 0.05, 0.065, "timber", up=n)
		beam("base", corner(*b, 0.06), corner(*a, 0.48), 0.05, 0.065, "timber", up=n)
		mid = (corner(*a, 0.74) + corner(*b, 0.74)) / 2 + n * 0.012
		ang = math.degrees(math.atan2(n.y, n.x)) + 90
		if i != 0:
			for sx in (-1, 1):
				o = V(-n.y, n.x, 0) * sx * 0.14
				box("base", "window", (0.055, 0.03, 0.20), mid + o, (0, 0, ang), bevel=0)
				box("base", "brass_old", (0.09, 0.035, 0.03), mid + o + V(0, 0, 0.115) + n * 0.01, (0, 0, ang), bevel=0.006)
				box("base", "brass_old", (0.09, 0.035, 0.03), mid + o - V(0, 0, 0.115) + n * 0.01, (0, 0, ang), bevel=0.006)
	for sx in (-1, 1):
		for sy in (-1, 1):
			a, b = corner(sx, sy, 0), corner(sx, sy, 1)
			beam("base", a, b, 0.13, 0.13, "timber", up=(0, 1, 0), straps=(0.06, 0.35, 0.65, 0.94))
	# front: door, ladder, banner
	f0 = (corner(-1, -1, 0.20) + corner(1, -1, 0.20)) / 2
	box("base", "timber_dark", (0.24, 0.04, 0.40), f0 + V(0, 0.0, -0.02), (-6, 0, 0), bevel=0.01, tint=0.6)
	lt, lb = V(0, corner(1, -1, 0.42).y - 0.06, z + H * 0.42), V(0, -0.68, 0.03)
	for sx in (-1, 1):
		beam("base", lb + V(sx * 0.13, 0, 0), lt + V(sx * 0.11, 0, 0), 0.045, 0.055, "wood_pale", up=(0, -1, 0))
	for k in range(6):
		q = lb.lerp(lt, (k + 0.7) / 6.4)
		box("base", "wood_pale", (0.25, 0.05, 0.03), q, bevel=0.006)
	bz = z + H * 0.93
	pennant("base", V(0, corner(1, -1, 0.93).y - 0.05, bz), 0.30, 0.46)
	if lvl >= 2:
		for sg in (-1, 1):
			pennant("base", V(sg * (tw / 2 + 0.09), 0, bz), 0.26, 0.44, rot=sg * math.pi / 2)
	z += H
	# jutting platform on struts
	pr = [0.62, 0.66, 0.72, 0.76][lvl - 1]
	for i in range(8):
		a = i * math.pi / 4 + math.pi / 8
		beam("base", around(tw * 0.56, a, z - 0.24), around(pr - 0.05, a, z + 0.02), 0.06, 0.07, "timber", up=(0, 0, 1))
	z = deck("base", pr, z, 8, 0.10)
	rail("base", pr - 0.05, z, 8, 0.20, 2, 0.030, 0.016, gap=None)
	# upper room, lantern, copper dome
	ur = [0.27, 0.28, 0.31, 0.32][lvl - 1]
	uh = [0.30, 0.34, 0.46, 0.48][lvl - 1]
	lathe("base", "timber_dark", [(ur + 0.03, 0.0), (ur, uh)], (0, 0.04, z), n=8, rot=(0, 0, 22.5), smooth=False)
	for i in range(8):
		a = i * math.pi / 4 + math.pi / 8
		beam("base", around(ur + 0.02, a, z) + V(0, 0.04, 0), around(ur - 0.005, a, z + uh) + V(0, 0.04, 0), 0.05, 0.05, "timber", up=(math.cos(a), math.sin(a), 0))
	box("base", "window", (0.13, 0.03, 0.18), (0, 0.04 - ur * 0.94, z + uh * 0.50), bevel=0.0)
	lathe("base", "brass_old", [(ur - 0.02, 0.0), (ur + 0.09, 0.0), (ur + 0.10, 0.04), (ur + 0.02, 0.06), (0.0, 0.06)], (0, 0.04, z + uh), n=16, smooth=False)
	z2 = z + uh + 0.05
	gr, gh = ur * 0.90, [0.31, 0.33, 0.37, 0.38][lvl - 1]
	cyl("base", "glass", gr, gh, (0, 0.04, z2), n=8, rot=(0, 0, 22.5), smooth=False)
	sphere("base", "lens_hot", gr * 0.55, (0, 0.04, z2 + gh * 0.5), seg=10, rings=8)
	for i in range(8):
		a = i * math.pi / 4 + math.pi / 8
		tube("base", "brass", [around(gr + 0.008, a, z2) + V(0, 0.04, 0), around(gr + 0.008, a, z2 + gh) + V(0, 0.04, 0)], 0.018, n=5)
	torus("base", "brass", gr + 0.012, 0.014, (0, 0.04, z2 + gh * 0.5), seg=16, segr=5)
	dm = gr + 0.055
	lathe("base", "copper" if False else "bronze", [(dm, 0.0), (dm + 0.015, 0.03), (dm * 0.90, 0.07), (dm * 0.72, 0.15), (dm * 0.42, 0.22), (0.05, 0.255)], (0, 0.04, z2 + gh), n=16, tint=1.25)
	for i in range(8):
		a = i * math.pi / 4
		tube("base", "brass_old", [around(dm * k, a, zz) + V(0, 0.04, z2 + gh) for k, zz in ((1.0, 0.035), (0.91, 0.08), (0.73, 0.16), (0.42, 0.23), (0.10, 0.265))], 0.013, n=4)
	lathe("base", "brass", [(0.06, 0.0), (0.075, 0.03), (0.04, 0.06), (0.055, 0.10), (0.03, 0.14), (0.0, 0.19)], (0, 0.04, z2 + gh + 0.25), n=10, smooth=False)
	if lvl == 4:
		# the storm ring: great brass hoops caging the lantern
		cz = z2 + gh * 0.62
		R_ = 0.56
		torus("base", "brass", R_, 0.034, (0, 0.04, cz + 0.14), rot=(10, 0, 0), seg=34, segr=7)
		for k in (0, 60, 120):
			torus("base", "brass_old", R_ * 0.98, 0.022, (0, 0.04, cz + 0.05), rot=(90, 0, k + 20), seg=30, segr=5, arc=1.0)
		for k in range(8):
			bolt("base", around(R_, k * math.pi / 4, 0) + V(0, 0.04, cz + 0.14), 0.05, "brass")
	# flag, bell on its arm, lanterns, clutter
	fa = around(pr - 0.06, math.pi * 0.80, z)
	big_flag("base", fa, 1.05 + 0.08 * lvl, 0.46 if lvl < 4 else 0.52)
	if lvl <= 2:
		ba = around(pr - 0.02, 0.15, z + 0.22)
		beam("base", ba - V(0.16, 0, 0), ba + V(0.24, 0, 0), 0.05, 0.05, "timber")
		q = ba + V(0.19, 0, -0.05)
		lathe("base", "brass", [(0.0, 0.0), (0.035, 0.0), (0.055, -0.03), (0.06, -0.11), (0.085, -0.17), (0.10, -0.20), (0.07, -0.19), (0.0, -0.10)], q, n=12)
		sphere("base", "brass_old", 0.026, q - V(0, 0, 0.22), seg=7, rings=5)
		rope("base", [q - V(0, 0, 0.23), q - V(0, 0, 0.42)], 0.013)
	for sg in ((-1, 1) if lvl >= 3 else ()):
		foot_lantern("base", V(sg * 0.54, -0.54, 0.17), 1.25)
		hang("base", around(pr - 0.04, -math.pi / 2 + sg * 0.75, z - 0.02), around(1, -math.pi / 2 + sg * 0.75, 0), 0.14, 0.75, 0.04)
	if lvl >= 2:
		crate("base", V(-0.50, -0.46, 0.17), 0.21, 14)
		torus("base", "rope", 0.095, 0.026, (-0.26, -0.56, 0.20), seg=16, segr=6)
		torus("base", "rope", 0.080, 0.026, (-0.26, -0.56, 0.245), seg=16, segr=6)
	else:
		torus("base", "rope", 0.095, 0.026, (-0.46, -0.52, 0.20), seg=16, segr=6)
	star("base", (0.36, -0.655, 0.10), (0, -1, 0.05), 0.07, 0.3)
	# the guns turn together round the upper room
	part("turret", pivot=(0, 0, z))
	n, s = [(1, 0.95), (3, 0.95), (3, 1.05), (3, 1.18)][lvl - 1]
	spots = {1: [(0.0, -0.44)], 2: [(0.0, -0.46)], 3: [(-0.40, -0.26), (0.40, -0.26)], 4: [(-0.43, -0.28), (0.43, -0.28)]}[lvl]
	for x, y in spots:
		cannons("turret", (x, y, z + 0.17), 0.0, n, s)
	torus("turret", "brass_old", ur + 0.11, 0.018, (0, 0.04 if False else 0.0, z + 0.03), seg=24, segr=5)
	export("watch_%d" % lvl)


def foot_lantern(p, c, s=1.0):
	c = V(c)
	hang_c = c
	cyl(p, "timber_dark", 0.07 * s, 0.05 * s, c, n=8, smooth=False)
	cyl(p, "brass_old", 0.085 * s, 0.035 * s, c + V(0, 0, 0.05 * s), n=8, smooth=False)
	cyl(p, "glass", 0.066 * s, 0.14 * s, c + V(0, 0, 0.085 * s), n=8, smooth=False)
	for k in range(4):
		m = k * math.pi / 2 + math.pi / 4
		box(p, "brass", (0.016 * s, 0.016 * s, 0.15 * s), c + V(math.cos(m) * 0.07 * s, math.sin(m) * 0.07 * s, 0.155 * s), (0, 0, 45), bevel=0)
	lathe(p, "brass_old", [(0.080 * s, 0.225 * s), (0.06 * s, 0.26 * s), (0.025 * s, 0.30 * s), (0.0, 0.31 * s)], c, n=8, smooth=False)


def big_flag(p, c, h, w):
	"""a teal flag with the wave sign, streaming"""
	c = V(c)
	cyl(p, "brass_old", 0.022, h, c, n=6)
	sphere(p, "brass", 0.045, c + V(0, 0, h + 0.03), seg=8, rings=6)
	top = c + V(0, 0, h - 0.03)
	H_ = w * 0.66
	bm = bmesh.new()
	rows = []
	N = 8
	for i in range(N + 1):
		t = i / N
		y = -0.05 * math.sin(t * 6.0) * (0.3 + t)
		cut = 0.0
		rows.append([bm.verts.new(top + V(-t * w - (0.0 if i < N else -abs(j - 2) * 0.0 + (0.07 if j in (0, 4) else 0)), y, -H_ * j / 4 - 0.05 * t * math.sin(t * 3))) for j in range(5)])
	fs = [bm.faces.new((rows[i][j], rows[i][j + 1], rows[i + 1][j + 1], rows[i + 1][j])) for i in range(N) for j in range(4)]
	dup = bmesh.ops.duplicate(bm, geom=fs + list({v for f in fs for v in f.verts}) + list({e for f in fs for e in f.edges}))
	bmesh.ops.reverse_faces(bm, faces=[g for g in dup["geom"] if isinstance(g, bmesh.types.BMFace)])
	kit._put(p, bm, "teal_cloth", (0, 0, 0), (0, 0, 0), 1.0, True)
	for sg in (-1, 1):
		wave(p, top + V(-w * 0.50, 0.0 + sg * 0.05, -H_ * 0.50), (-sg if False else 1, 0, 0), (0, 0, 1), w * 0.25, "cream", 0.013)


if __name__ == "__main__":
	which = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["all"]
	for name, fn, lv in (("harpoon", harpoon, 3), ("bell", bell, 3), ("lamp", lamp, 3), ("watch", watch, 4)):
		for l in range(1, lv + 1):
			if "all" in which or name in which or "%s_%d" % (name, l) in which:
				fn(l)
