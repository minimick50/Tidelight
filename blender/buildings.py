import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import kit
from critter import V, slab, bez, rot_to, tusk, leaf, barn, chain, coral_fan
from towers import beam, bolt, lashing, wave, hang, star, shells, around, rail, deck, pennant, big_flag, arch_window, crate as crate_on, big_gear, foot_lantern
from people import lantern_big

# The lighthouse, the Keeper's buildings and the harbour, from the design boards. Front = -Y.

FRONT = -math.pi / 2      # the side facing the camera (-Y)


# ------------------------------------------------------------------ masonry that fits
def ashlar(p, r0, r1, z0, z1, mats, row=0.30, blen=0.55, gap=0.012, bev=0.022, out=0.0, jit=0.012, steps=3):
	"""a round wall of dressed blocks that follow the curve and sit tight, in several shades"""
	rows = max(1, round((z1 - z0) / row))
	rh = (z1 - z0) / rows
	total = sum(w for _, w in mats)
	for i in range(rows):
		za, zb = z0 + i * rh, z0 + (i + 1) * rh
		n = max(6, round(2 * math.pi * r0 / (blen * rnd(0.92, 1.08))))
		off = rnd(0, 1)
		cuts = [(k + off + rnd(-0.16, 0.16)) / n * 2 * math.pi for k in range(n)]
		for k in range(n):
			a0, a1 = cuts[k], cuts[(k + 1) % n] + (2 * math.pi if k == n - 1 else 0)
			o = out + rnd(-jit, jit)
			def R(z):
				return r0 + (r1 - r0) * (z - z0) / (z1 - z0) + o
			rm = R(za)
			ga, ba = gap / rm, bev / rm
			cols = [(a0 + ga, 1), (a0 + ga + ba, 0)] + [(a0 + ga + ba + (a1 - a0 - 2 * (ga + ba)) * j / steps, 0) for j in range(1, steps)] + [(a1 - ga - ba, 0), (a1 - ga, 1)]
			rws = [(za + gap, 1), (za + gap + bev, 0), (zb - gap - bev, 0), (zb - gap, 1)]
			bm = bmesh.new()
			el = bm.faces.layers.int.new("edge")
			g = [[bm.verts.new((math.cos(a) * (R(z) - bev * max(ea, ez) * 1.3), math.sin(a) * (R(z) - bev * max(ea, ez) * 1.3), z)) for a, ea in cols] for z, ez in rws]
			for y in range(3):
				for x in range(len(cols) - 1):
					f = bm.faces.new((g[y][x], g[y][x + 1], g[y + 1][x + 1], g[y + 1][x]))
					f[el] = 1 if y in (0, 2) or x in (0, len(cols) - 2) else 0
			pick, mat = rnd(0, total), mats[-1][0]
			for m, w in mats:
				if pick < w:
					mat = m
					break
				pick -= w
			kit._put(p, bm, mat, (0, 0, 0), (0, 0, 0), rnd(0.86, 1.12), False)
	lathe(p, "mortar", [(r0 + out - bev * 1.6, z0), (r1 + out - bev * 1.6, z1)], n=32)


def block_wall(p, a, b, z0, z1, mats, row=0.27, blen=0.44, out=0.05, holes=(), base=0.0):
	"""a straight wall of fitted blocks facing right of the way from a to b. holes = [(from, to, low, high)] left bare"""
	a, b = V(a[0], a[1], 0), V(b[0], b[1], 0)
	d = (b - a)
	L = d.length
	d.normalize()
	n = V(d.y, -d.x, 0)
	ang = math.degrees(math.atan2(d.y, d.x))
	rows = max(1, round((z1 - z0) / row))
	rh = (z1 - z0) / rows
	total = sum(w for _, w in mats)
	for i in range(rows):
		x = 0.0
		first = True
		while x < L - 0.02:
			w = blen * rnd(0.7, 1.3) * (0.5 if first and i % 2 else 1.0)
			first = False
			if L - x - w < blen * 0.45:
				w = L - x
			m = x + w / 2
			za = z0 + (i + 0.5) * rh
			x += w
			if any(h0 < m < h1 and l0 < za < l1 for h0, h1, l0, l1 in holes):
				continue
			pick, mat = rnd(0, total), mats[-1][0]
			for mt, wt in mats:
				if pick < wt:
					mat = mt
					break
				pick -= wt
			o = out + rnd(-0.012, 0.014)
			c = a + d * m + n * (o - 0.09) + V(0, 0, za)
			box(p, mat, (w - 0.022, 0.18, rh - 0.022), c, (0, 0, ang), bevel=0.022, tint=rnd(0.86, 1.12))


def tile_roof(p, corner, along, up, nrm, L, H, mat, rows=8, w=0.26, th=0.038, tints=(0.72, 1.22), rag=0.02, shrink=0.0):
	"""overlapping slates. corner = low left end, along = level direction, up = up the slope; shrink narrows it to the top"""
	c, u, v, n = V(corner), V(along).normalized(), V(up).normalized(), V(nrm).normalized()
	rh = H / rows
	for i in range(rows):
		y = i * rh
		k = 1.0 - shrink * (i / rows)
		LL = L * k
		m = max(1, round(LL / w))
		ww = LL / m
		x0 = (L - LL) / 2
		for j in range(m + (1 if i % 2 else 0)):
			x = x0 + (j + (0.0 if i % 2 else 0.5)) * ww
			half = ww
			if i % 2 and j in (0, m):
				half = ww * 0.5
				x += ww * 0.25 * (1 if j == 0 else -1)
			a = c + u * x + v * (y - rh * 0.18 + rnd(-rag, rag)) + n * 0.022
			b = c + u * x + v * (y + rh * 1.05) - n * 0.004
			slab(p, mat, [a, b], n, half * 0.95, th, 0.010, rnd(*tints))


def door_arch(p, c, w, h, rot=0.0, wood="timber", steps=0, trim="lh_warm", sign=None):
	"""a round-topped plank door in a deep stone frame; c = middle of the threshold on the wall's face"""
	c = V(c)
	M = Euler((0, 0, rot)).to_matrix()
	def at(x, y, z):
		return c + M @ V(x, y, z)
	r = w / 2
	hs = h - r
	n = 6
	for k in range(n):
		x = -r + (k + 0.5) * w / n
		top = hs + math.sqrt(max(0.0, r * r - x * x))
		box(p, wood, (w / n * 0.94, 0.06, top), at(x, -0.030, top / 2), M, bevel=0.010, tint=rnd(0.78, 1.15))
	for z in (h * 0.20, h * 0.62):
		box(p, "brass_old", (w * 0.80, 0.022, 0.055), at(-w * 0.06, -0.070, z), M, bevel=0.006)
		for k in range(4):
			bolt(p, at(-w * 0.40 + k * w * 0.22, -0.085, z), 0.020, "brass")
	torus(p, "brass", 0.050, 0.013, at(w * 0.30, -0.095, h * 0.46), rot=(math.degrees(0) + 90, 0, math.degrees(rot)), seg=14, segr=5)
	m = 9
	for i in range(m):
		a = (i + 0.5) / m * math.pi
		q = at(math.cos(a) * (r + 0.085), -0.045, hs + math.sin(a) * (r + 0.085))
		box(p, trim, (0.165, 0.20, (r + 0.085) * math.pi / m * 0.94), q, M @ Euler((0, -a, 0)).to_matrix(), bevel=0.022, tint=rnd(0.92, 1.15))
	for sx in (-1, 1):
		k_ = max(2, round(hs / 0.24))
		for k in range(k_):
			box(p, trim, (0.19 if k % 2 else 0.155, 0.20, hs / k_ * 0.95), at(sx * (r + 0.080), -0.045, hs * (k + 0.5) / k_), M, bevel=0.022, tint=rnd(0.92, 1.15))
	for k in range(steps):
		box(p, "lh_grey", (w + 0.42 + 0.28 * k, 0.26, 0.10), at(0, -0.22 - 0.23 * k, -0.05 - 0.10 * k), M, bevel=0.024, tint=rnd(0.9, 1.1))


def plate(p, ang, r, z, w, h, curve=True):
	"""a riveted brass patch bent round the tower"""
	pts = [around(r, ang - w / 2 / r + w / r * i / 4, z) for i in range(5)]
	slab(p, "brass_old", pts, [V(q.x, q.y, 0) for q in pts], h, 0.028, 0, rnd(0.9, 1.1))
	for i in (0, 2, 4):
		for sg in (-1, 1):
			bolt(p, pts[i] * 1.0 + V(pts[i].x, pts[i].y, 0).normalized() * 0.032 + V(0, 0, sg * h * 0.36), 0.026, "brass")


def mooring(p, c, h=0.55, r=0.085):
	"""a short timber post with a brass cap"""
	c = V(c)
	cyl(p, "timber", r, h, c, n=10, r2=r * 0.92)
	torus(p, "brass_old", r * 1.05, 0.016, c + V(0, 0, h * 0.30), seg=12, segr=4)
	lathe(p, "brass", [(r * 0.95, 0.0), (r * 1.28, 0.01), (r * 1.30, 0.05), (r * 1.05, 0.085), (r * 0.4, 0.115), (0.0, 0.12)], c + V(0, 0, h - 0.02), n=12, smooth=False)
	return c + V(0, 0, h * 0.72)


def coil(p, c, r=0.26, turns=4, th=0.045):
	c = V(c)
	for k in range(turns):
		torus(p, "rope", r - 0.035 * (k % 2), th, c + V(0, 0, th + k * th * 1.45), seg=20, segr=6, tint=rnd(0.85, 1.1))


# ------------------------------------------------------------------ lighthouse
def lighthouse(lvl):
	"""a tapering tower of pale stone with a brass gallery and a great amber lamp; each level adds what the boards show"""
	reset(100 + lvl)
	p = "tower"
	part(p)
	H = 4.2 + 0.2 * (lvl - 1)
	z0 = 0.32
	cream = [("lh_cream", 5), ("lh_warm", 3), ("lh_grey", 2)]
	# the platform it stands on, with steps to the door
	ashlar(p, 1.80, 1.76, 0.0, z0, [("lh_base", 3), ("lh_grey", 1)], row=z0, blen=0.52, bev=0.035, jit=0.03, steps=2)
	flagstones(p, 1.74, z0 + 0.01, "cobble", tile=0.44)
	for k in range(2):
		box(p, "lh_grey", (1.30 - 0.16 * k, 0.36, 0.16), (0, -1.86 - 0.0 + 0.22 * k, 0.08 + 0.12 * k), bevel=0.03, tint=1.0)
	r0, r1 = 1.40, 1.02
	rr = lambda z: r0 + (r1 - r0) * (z - z0) / H
	ashlar(p, r0 + 0.10, r0 + 0.05, z0, z0 + 0.34, [("lh_base", 2), ("lh_grey", 2)], row=0.34, blen=0.62, bev=0.035, jit=0.02)
	ashlar(p, rr(z0 + 0.34), r1, z0 + 0.34, z0 + H, cream, row=0.335, blen=0.60)
	door_arch(p, (0, -rr(z0 + 0.3) - 0.035, z0), 0.72, 1.32, wood="timber")
	for ang, z, s in ((FRONT + 0.42, 2.45, 1.0), (FRONT - 0.40, 3.45, 0.95), (FRONT + 1.45, 3.05, 1.0), (FRONT - 1.5, 2.2, 1.0)):
		arch_window(p, around(rr(z0 + z) + 0.015, ang, z0 + z - 0.28), 0.30 * s, 0.56 * s, rot=ang + math.pi / 2)
	hang(p, (0.62, -rr(z0 + 1.35) + 0.10, z0 + 1.52), (0.35, -1, 0), 0.26, 1.35, 0.08)
	# corbels and gallery
	zt = z0 + H
	for k in range(20):
		a = (k + 0.5) * math.pi / 10
		slab(p, "lh_grey", [around(r1 - 0.02, a, zt - 0.20), around(r1 + 0.12, a, zt - 0.02), around(r1 + 0.31, a, zt + 0.10)], (-math.cos(a) * 0.6, -math.sin(a) * 0.6, 1), [0.13, 0.15, 0.17], 0.10, 0, rnd(0.9, 1.12))
	ashlar(p, r1 + 0.36, r1 + 0.40, zt + 0.10, zt + 0.32, [("lh_cream", 2), ("lh_grey", 2)], row=0.22, blen=0.44, bev=0.026)
	zg = zt + 0.34
	cyl(p, "cobble", r1 + 0.39, 0.03, (0, 0, zg - 0.02), n=32, smooth=False)
	gr = r1 + 0.34
	if lvl >= 3:
		# riveted brass skirt round the gallery
		N = 16
		for k in range(N):
			a0 = k * 2 * math.pi / N
			pts = [around(gr + 0.085, a0 + 2 * math.pi / N * i / 3 * 0.97, zt + 0.22) for i in range(4)]
			slab(p, "brass_old" if k % 2 else "brass_dull", pts, [V(q.x, q.y, 0) for q in pts], 0.20, 0.030, 0, rnd(0.9, 1.1))
			bolt(p, around(gr + 0.12, a0 + 0.06, zt + 0.22), 0.028, "brass")
	N = 12
	posts = []
	for k in range(N):
		a = (k + 0.5) * 2 * math.pi / N
		q = around(gr, a, zg)
		posts.append((a, q))
		cyl(p, "brass_old" if lvl > 1 else "lh_grey", 0.040 if lvl > 1 else 0.075, 0.46, q, n=8)
		sphere(p, "brass", 0.068, q + V(0, 0, 0.52), seg=10, rings=7)
	for zz, th in ((0.46, 0.034), (0.24, 0.024)):
		tube(p, "brass", [around(gr, k * 2 * math.pi / 36, zg + zz) for k in range(37)], th, n=6)
	# lamp room
	cyl(p, "bronze", 0.90, 0.10, (0, 0, zg), n=24, smooth=False, bevel=0.02)
	lathe(p, "brass_old", [(0.84, 0.0), (0.86, 0.04), (0.86, 0.20), (0.92, 0.23), (0.92, 0.28), (0.80, 0.29)], (0, 0, zg + 0.08), n=12, rot=(0, 0, 15), smooth=False)
	for k in range(12):
		bolt(p, around(0.87, k * math.pi / 6, zg + 0.20), 0.030, "brass")
	zl = zg + 0.36
	lg = 1.02
	cyl(p, "lamp_glass", 0.77, lg, (0, 0, zl), n=12, rot=(0, 0, 15), smooth=False, caps=False)
	for k in range(12):
		a = (k + 0.5) * math.pi / 6
		tube(p, "brass_old", [around(0.80, a, zl - 0.02), around(0.80, a, zl + lg + 0.02)], 0.040, n=6)
	for f in (0.34, 0.68):
		tube(p, "brass_old", [around(0.80, (k + 0.5) * math.pi / 6, zl + lg * f) for k in range(13)], 0.024, n=5)
	marker("lamp", (0, 0, zl + lg * 0.5))
	zd = zl + lg
	lathe(p, "brass", [(0.78, 0.0), (0.98, 0.0), (1.02, 0.03), (1.02, 0.09), (0.95, 0.13), (0.80, 0.14)], (0, 0, zd), n=24, smooth=False)
	dome = [(0.96, 0.12), (0.93, 0.24), (0.83, 0.44), (0.62, 0.64), (0.36, 0.77), (0.16, 0.82)]
	lathe(p, "bronze", dome, (0, 0, zd), n=24, tint=0.85)
	for k in range(12):
		a = k * math.pi / 6
		tube(p, "brass_old", [around(r_ + 0.015, a, zd + z + 0.01) for r_, z in dome], 0.024, n=5)
	lathe(p, "brass", [(0.18, 0.80), (0.21, 0.84), (0.13, 0.90), (0.10, 0.96), (0.19, 1.02), (0.22, 1.11), (0.17, 1.20), (0.08, 1.25), (0.06, 1.32), (0.09, 1.36), (0.05, 1.42), (0.022, 1.50), (0.0, 1.66)], (0, 0, zd), n=14)
	# what each level brings
	def swag(a0, a1, z, drop, th=0.040):
		rope(p, sag(around(gr + 0.10, a0, z), around(gr + 0.10, a1, z), drop, 10), th)
	if lvl >= 2:
		for k in range(N):
			a = posts[k][0]
			b = posts[(k + 1) % N][0] + (2 * math.pi if k == N - 1 else 0)
			m = [around(gr + 0.075, a + (b - a) * i / 8, zg + 0.38 - 0.26 * math.sin(math.pi * i / 8)) for i in range(9)]
			rope(p, m, 0.036)
			if k % 3 == 0:
				torus(p, "rope", 0.075, 0.026, posts[k][1] + V(0, 0, 0.38), seg=12, segr=5)
		plate(p, FRONT - 0.62, rr(z0 + 2.2) + 0.012, z0 + 2.2, 0.46, 0.34)
		# posts and rope along the platform edge, coils, the bell on its arm
		for sg in (-1, 1):
			tops = [mooring(p, around(1.62, FRONT + sg * (0.58 + 0.46 * k), z0)) for k in range(3)]
			for u, v in zip(tops, tops[1:]):
				rope(p, sag(u, v, 0.14, 7), 0.034)
		coil(p, (1.20, -1.02, z0), 0.24, 4, 0.042)
		bz = z0 + 2.75
		q = around(1.60, FRONT + 1.15, z0)
		if lvl < 4:
			beam(p, q, q + V(0, 0, 2.55), 0.13, 0.13, "timber", up=(0, 1, 0), straps=(0.05, 0.5, 0.95))
			e = q + V(0.10, -0.55, 2.45)
			beam(p, q + V(0, 0.12, 2.45), e, 0.09, 0.10, "timber", straps=(0.95,))
			beam(p, q + V(0, 0, 2.0), q + V(0.06, -0.32, 2.42), 0.06, 0.06, "timber")
			chain(p, [e - V(0, 0, 0.05), e - V(0, 0, 0.25)], 0.030, 0.009, "brass_old")
			lathe(p, "brass", [(0.0, 0.0), (0.05, 0.0), (0.085, -0.04), (0.10, -0.17), (0.14, -0.27), (0.165, -0.31), (0.12, -0.30), (0.0, -0.10)], e - V(0, 0, 0.24), n=16)
			sphere(p, "brass_old", 0.036, e - V(0, 0, 0.57), seg=8, rings=6)
	if lvl >= 3:
		plate(p, FRONT + 0.95, rr(z0 + 1.75) + 0.012, z0 + 1.75, 0.50, 0.30)
		plate(p, FRONT - 0.20, rr(z0 + 3.0) + 0.012, z0 + 3.0, 0.44, 0.30)
		pf = around(1.62, FRONT - 1.50, z0)
		cyl(p, "brass_old", 0.10, 0.30, pf, n=8, smooth=False)
		big_flag(p, pf, 2.35, 0.62)
		crate_on(p, V(-1.10, -1.12, z0), 0.36, 18)
		crate_on(p, V(-0.78, -1.32, z0), 0.27, -12)
		rope(p, sag(around(rr(z0 + 3.9) + 0.03, FRONT - 0.9, z0 + 3.95), around(rr(z0 + 3.9) + 0.06, FRONT + 0.9, z0 + 3.75), 0.0, 2)[:1] + [around(rr(z0 + 3.6) + 0.05, FRONT - 0.9 + 1.8 * i / 10, z0 + 3.95 - 0.45 * math.sin(math.pi * i / 10)) for i in range(11)], 0.042)
	if lvl >= 4:
		# the northern crystal: a crown of it round the dome, and clear blades standing between the panes
		from north import crystal
		from north2 import CLEAR
		for k in range(12):
			a = (k + 0.5) * math.pi / 6
			crystal(p, around(0.95, a, zd + 0.06), around(0.42, a, 1.0), 0.62 if k % 2 else 0.42, 0.088 if k % 2 else 0.070, CLEAR, core=False)
			slab(p, "sea_glass_hi", [around(0.835, a, zl + 0.10), around(0.845, a, zl + lg * 0.5), around(0.835, a, zl + lg - 0.10)], around(1, a, 0), [0.05, 0.085, 0.05], 0.030, 0.0)
		big_flag(p, around(gr - 0.05, math.pi * 0.36, zg), 2.75, 0.95)
		# the hoist with a lantern, and the winch
		q = around(1.60, FRONT + 1.15, z0)
		beam(p, q, q + V(0, 0, 3.10), 0.14, 0.14, "timber", up=(0, 1, 0), straps=(0.05, 0.35, 0.65, 0.95))
		e = q + V(0.18, -0.75, 3.0)
		beam(p, q + V(0, 0.16, 3.0), e, 0.10, 0.11, "timber", straps=(0.5, 0.95))
		beam(p, q + V(0, 0, 2.4), q + V(0.10, -0.42, 2.96), 0.07, 0.07, "brass_old")
		chain(p, [e - V(0, 0, 0.05), e - V(0, 0, 0.22)], 0.035, 0.010, "brass_old")
		lantern_big(p, e - V(0, 0, 0.18), 1.7)
		w = V(1.02, -1.42, z0 + 0.30)
		for sx in (-1, 1):
			beam(p, w + V(sx * 0.30, 0.18, -0.30), w + V(sx * 0.30, 0, 0.10), 0.08, 0.08, "timber")
			beam(p, w + V(sx * 0.30, -0.18, -0.30), w + V(sx * 0.30, 0, 0.10), 0.08, 0.08, "timber")
			cyl(p, "brass_old", 0.24, 0.04, w + V(sx * 0.25 - 0.02, 0, 0), rot=(0, 90, 0), n=18, bevel=0.008)
		cyl(p, "timber_dark", 0.13, 0.48, w - V(0.24, 0, 0), rot=(0, 90, 0), n=12)
		for k in range(9):
			torus(p, "rope", 0.165, 0.030, w + V(-0.20 + k * 0.05, 0, 0), rot=(0, 90, 0), seg=16, segr=5, tint=rnd(0.85, 1.1))
		big_gear(p, w + V(0.37, 0, 0), 0.20, 12, 0.05)
		for k in range(6):
			plate(p, FRONT + k * math.pi / 3 + 0.5, r0 + 0.075, z0 + 0.17, 0.62, 0.16)
	star(p, around(1.80, FRONT - 0.72, 0.17), around(1, FRONT - 0.72, 0), 0.10, 0.3)
	shells(p, around(1.80, FRONT + 0.80, 0.14), around(1, FRONT + 0.80, 0.2), 7, 0.045, 0.13)
	export("lighthouse_%d" % lvl, ao_dist=0.6)


# ------------------------------------------------------------------ cottage
def cottage():
	"""the Keeper's stone cottage under a mossy slate roof"""
	reset(200)
	p = "house"
	part(p)
	w, d, h = 2.9, 2.45, 1.85
	mats = [("lh_warm", 3), ("lh_cream", 3), ("lh_grey", 3)]
	box(p, "lh_base", (w + 0.34, d + 0.34, 0.20), (0, 0, 0.10), bevel=0.04)
	box(p, "mortar", (w - 0.02, d - 0.02, h - 0.18), (0, 0, 0.18 + (h - 0.18) / 2), bevel=0)
	block_wall(p, (-w / 2, -d / 2), (w / 2, -d / 2), 0.2, h, mats)
	block_wall(p, (w / 2, -d / 2), (w / 2, d / 2), 0.2, h, mats)
	block_wall(p, (-w / 2, d / 2), (-w / 2, -d / 2), 0.2, h, mats)
	for sx in (-1, 1):
		for sy in (-1, 1):
			for k in range(6):
				box(p, "lh_cream", (0.27 if k % 2 else 0.19, 0.19 if k % 2 else 0.27, 0.262), (sx * (w / 2 - 0.02), sy * (d / 2 - 0.02), 0.335 + k * 0.275), bevel=0.028, tint=rnd(0.95, 1.12))
	rise = 1.28
	for sx in (-1, 1):
		poly_prism(p, "mortar", [(-d / 2, 0), (d / 2, 0), (0, rise)], 0.10, (sx * (w / 2 - 0.05) - 0.05, 0, h), (90, 0, 90))
		for i in range(5):
			z = h + (i + 0.5) * rise / 5
			half = d / 2 * (1 - (i + 0.35) / 5)
			m = max(1, round(half * 2 / 0.42))
			for k in range(m):
				box(p, mats[(i + k) % 3][0], (0.15, half * 2 / m * 0.95, rise / 5 * 0.93), (sx * (w / 2 + 0.01), -half + (k + 0.5) * half * 2 / m, z), bevel=0.022, tint=rnd(0.88, 1.1))
	arch_window(p, (w / 2 + 0.09, 0.0, h + 0.22), 0.34, 0.54, rot=math.pi / 2)
	arch_window(p, (w / 2 + 0.07, -0.35, 0.80), 0.40, 0.66, rot=math.pi / 2)
	# roof: rafters, slates, ridge, brass at the gable ends
	ov = 0.30
	sl = V(0, d / 2 + ov, rise * (d / 2 + ov) / (d / 2)).length
	for sy in (-1, 1):
		up = V(0, -sy * (d / 2), rise).normalized()
		n = V(0, sy * rise, d / 2).normalized()
		low = V(0, sy * (d / 2 + ov), h - rise * ov / (d / 2)) + n * 0.05
		for k in range(9):
			x = -w / 2 - 0.12 + k * (w + 0.24) / 8
			beam(p, low + V(x, 0, 0) - n * 0.075 - up * 0.02, low + V(x, 0, 0) - n * 0.075 + up * 0.36, 0.07, 0.08, "timber", up=n)
		box(p, "timber_dark", (w + 0.44, sl, 0.05), low + up * sl / 2 - n * 0.02, Matrix((V(1, 0, 0), up * 1.0, V(1, 0, 0).cross(up))).transposed(), bevel=0)
		tile_roof(p, low + V(-(w + 0.52) / 2, 0, 0), (1, 0, 0), up, n, w + 0.52, sl, "slate_blue", 9, 0.27, 0.040)
		for sx in (-1, 1):
			a = low + V(sx * (w / 2 + 0.27), 0, 0)
			beam(p, a - up * 0.05, a + up * (sl + 0.02), 0.09, 0.13, "timber", up=n)
			box(p, "brass_old", (0.12, 0.20, 0.16), a + up * 0.05, Matrix((V(1, 0, 0), up, V(1, 0, 0).cross(up))).transposed(), bevel=0.014)
	for k in range(9):
		box(p, "lh_base", ((w + 0.5) / 9 * 0.95, 0.24, 0.13), (-(w + 0.5) / 2 + (k + 0.5) * (w + 0.5) / 9, 0, h + rise + 0.10), bevel=0.035, tint=rnd(0.85, 1.15))
	# chimney
	cx, cy = -0.85, 0.42
	stone_base(p, 0.50, 0.50, 1.55, "lh_warm", (cx, cy, h + 0.35), row=0.22, blen=0.26)
	box(p, "lh_grey", (0.64, 0.64, 0.10), (cx, cy, h + 1.94), bevel=0.025)
	lathe(p, "roof_tile", [(0.13, 0.0), (0.15, 0.03), (0.11, 0.08), (0.10, 0.24), (0.13, 0.27), (0.13, 0.30), (0.08, 0.30), (0.08, 0.20)], (cx, cy, h + 1.99), n=12)
	marker("smoke", (cx, cy, h + 2.3))
	# front: door with a little roof, windows with flower boxes
	y = -d / 2 - 0.05
	door_arch(p, (-0.80, y - 0.02, 0.20), 0.62, 1.22, wood="plank_teal", steps=0)
	box(p, "lh_grey", (1.05, 0.42, 0.12), (-0.80, y - 0.30, 0.10), bevel=0.03)
	for x in (0.18, 0.95):
		arch_window(p, (x, y - 0.03, 0.86), 0.42, 0.62)
		box(p, "timber", (0.60, 0.17, 0.13), (x, y - 0.18, 0.73), bevel=0.015)
		for k in range(11):
			q = V(x - 0.25 + k * 0.05, y - 0.19 + rnd(-0.05, 0.04), 0.82 + rnd(0, 0.05))
			leaf(p, "leaf_green", [q - V(0, 0, 0.04), q + V(rnd(-0.03, 0.03), rnd(-0.04, 0), 0.05), q + V(rnd(-0.06, 0.06), rnd(-0.08, 0), 0.07)], 0.05, (1, 0.3, 0))
			if k % 2 == 0:
				sphere(p, ("petal_red", "coral_pink", "yellow")[k // 2 % 3], 0.034, q + V(0, -0.02, 0.06), seg=6, rings=5)
	hang(p, (-1.28, y + 0.02, 1.52), (-0.15, -1, 0), 0.24, 1.15)
	barrel_on(p, (1.42, y - 0.36, 0.0), 0.92)
	coil(p, (0.55, y - 0.40, 0.0), 0.19, 3, 0.036)
	# firewood under the eaves on the right
	for i in range(3):
		for k in range(5 - i):
			cyl(p, "wood_pale" if (i + k) % 2 else "wood", 0.075, 0.42, (w / 2 + 0.14, 0.42 + i * 0.075 + k * 0.155, 0.10 + i * 0.13), rot=(0, 90, 0), n=8, tint=rnd(0.8, 1.15))
	export("cottage", ao_dist=0.5)


def barrel_on(p, c, s=1.0):
	"""a coopered barrel: bulging staves, brass hoops, a lid"""
	c = V(c)
	n = 12
	for k in range(n):
		a = k * 2 * math.pi / n
		pts = [c + around(r_ * s, a, z * s) for r_, z in ((0.225, 0.0), (0.272, 0.20), (0.285, 0.36), (0.272, 0.52), (0.225, 0.72))]
		slab(p, "timber" if k % 3 else "wood", pts, (math.cos(a), math.sin(a), 0), [q * s for q in (0.112, 0.135, 0.142, 0.135, 0.112)], 0.022 * s, 0.006 * s, rnd(0.8, 1.15))
	for z, r_ in ((0.10, 0.268), (0.24, 0.300), (0.49, 0.300), (0.63, 0.268)):
		lathe(p, "brass_old", [(r_ * s, (z - 0.026) * s), ((r_ + 0.012) * s, (z - 0.018) * s), ((r_ + 0.012) * s, (z + 0.018) * s), (r_ * s, (z + 0.026) * s)], c, n=18, smooth=False)
		for k in range(4):
			bolt(p, c + around((r_ + 0.012) * s, k * math.pi / 2 + z * 3, z * s), 0.014 * s, "brass")
	cyl(p, "wood", 0.215 * s, 0.03 * s, c + V(0, 0, 0.665 * s), n=16, smooth=False)
	for k in range(3):
		box(p, "timber_dark", (0.008 * s, 0.38 * s, 0.006 * s), c + V((k - 1) * 0.11 * s, 0, 0.697 * s), bevel=0)


# ------------------------------------------------------------------ workshop
def workshop():
	"""an open-fronted forge and workshop under a teal plank roof"""
	reset(210)
	p = "shop"
	part(p)
	mats = [("lh_grey", 3), ("lh_warm", 2), ("lh_base", 2)]
	W, D = 3.7, 2.5
	box(p, "lh_base", (W + 0.2, D + 0.2, 0.18), (0, 0, 0.09), bevel=0.04)
	for k in range(13):
		box(p, "timber" if k % 3 else "wood", (0.270, D - 0.08, 0.05), (-W / 2 + 0.16 + k * 0.282, 0, 0.205), bevel=0.010, tint=rnd(0.78, 1.15))
	box(p, "mortar", (W - 0.1, 0.12, 1.9), (0, D / 2 - 0.12, 1.15), bevel=0)
	block_wall(p, (-W / 2, D / 2 - 0.20), (W / 2, D / 2 - 0.20), 0.2, 2.1, mats, out=0.10)
	box(p, "mortar", (0.12, D * 0.62, 1.0), (-W / 2 + 0.10, D * 0.16, 0.7), bevel=0)
	block_wall(p, (-W / 2 + 0.02, D / 2), (-W / 2 + 0.02, -D * 0.14), 0.2, 1.2, mats, out=0.05)
	block_wall(p, (W / 2 - 0.02, -D * 0.02), (W / 2 - 0.02, D / 2), 0.2, 1.2, mats, out=0.05)
	# frame
	zp = 2.30
	for x in (-W / 2 + 0.10, 0.0, W / 2 - 0.10):
		for y in (-D / 2 + 0.10, D / 2 - 0.10):
			if x == 0.0 and y < 0:
				continue
			beam(p, (x, y, 0.2), (x, y, zp), 0.18, 0.18, "timber", up=(0, 1, 0), straps=(0.04, 0.55, 0.95))
	for y in (-D / 2 + 0.10, D / 2 - 0.10):
		beam(p, (-W / 2 - 0.10, y, zp), (W / 2 + 0.10, y, zp), 0.17, 0.19, "timber", straps=(0.04, 0.35, 0.65, 0.96))
	for sx in (-1, 1):
		x = sx * (W / 2 - 0.10)
		beam(p, (x, -D / 2, zp), (x, D / 2, zp), 0.15, 0.17, "timber")
		beam(p, (x, -D / 2 + 0.10, 1.75), (x - sx * 0.52, -D / 2 + 0.10, zp - 0.05), 0.09, 0.10, "timber")
	# roof of teal boards with battens
	rise, ov = 0.98, 0.32
	for sy in (-1, 1):
		up = V(0, -sy * D / 2, rise).normalized()
		n = V(0, sy * rise, D / 2).normalized()
		sl = V(0, D / 2 + ov, rise * (D / 2 + ov) / (D / 2)).length
		low = V(0, sy * (D / 2 + ov), zp + 0.10 - rise * ov / (D / 2)) + n * 0.03
		L = W + 0.62
		m = 13
		for k in range(m):
			x = -L / 2 + (k + 0.5) * L / m
			f = rnd(0.42, 0.62)
			slab(p, "plank_teal", [low + V(x, 0, 0) - up * rnd(0, 0.05), low + V(x, 0, 0) + up * sl * f * 0.5, low + V(x, 0, 0) + up * sl * f], n, L / m * 0.94, 0.042, 0.015, rnd(0.72, 1.25))
			slab(p, "plank_teal", [low + V(x, 0, 0) + up * sl * (f - 0.04) - n * 0.012, low + V(x, 0, 0) + up * sl], n, L / m * 0.94, 0.042, 0.015, rnd(0.72, 1.25))
		for f in (0.10, 0.92):
			beam(p, low + V(-L / 2 - 0.02, 0, 0) + up * sl * f + n * 0.05, low + V(L / 2 + 0.02, 0, 0) + up * sl * f + n * 0.05, 0.055, 0.035, "timber", up=n)
		for sx in (-1, 1):
			a = low + V(sx * (L / 2 + 0.03), 0, 0)
			beam(p, a - up * 0.08, a + up * (sl + 0.05), 0.09, 0.16, "timber", up=n)
			R_ = Matrix((V(1, 0, 0), up, V(1, 0, 0).cross(up))).transposed()
			for f in (0.02, 0.97):
				box(p, "brass_old", (0.13, 0.24, 0.20), a + up * sl * f, R_, bevel=0.016)
				bolt(p, a + up * sl * f + n * 0.11, 0.030, "brass")
	zr = zp + 0.10 + rise
	beam(p, (-W / 2 - 0.42, 0, zr + 0.07), (W / 2 + 0.42, 0, zr + 0.07), 0.19, 0.15, "timber", straps=(0.02, 0.27, 0.5, 0.73, 0.98))
	for sx in (-1, 1):
		x = sx * (W / 2 - 0.02)
		for k in range(8):
			y = -D / 2 + 0.16 + (k + 0.5) * (D - 0.32) / 8
			hh = rise * (1 - abs(y) / (D / 2)) - 0.04
			if hh > 0.10:
				box(p, "timber_dark" if k % 2 else "timber", (0.05, (D - 0.32) / 8 * 0.94, hh), (x, y, zp + 0.10 + hh / 2), bevel=0.008, tint=rnd(0.85, 1.15))
	arch_window(p, (W / 2 + 0.03, 0.0, zp + 0.20), 0.30, 0.44, rot=math.pi / 2)
	# little lantern tower on the ridge with the golden fish
	box(p, "timber", (0.46, 0.46, 0.10), (0.95, 0, zr + 0.12), bevel=0.015)
	cyl(p, "glass", 0.17, 0.26, (0.95, 0, zr + 0.17), n=8, smooth=False)
	for k in range(8):
		a = (k + 0.5) * math.pi / 4
		tube(p, "brass", [around(0.18, a, zr + 0.16) + V(0.95, 0, 0), around(0.18, a, zr + 0.44) + V(0.95, 0, 0)], 0.016, n=5)
	lathe(p, "bronze", [(0.29, 0.0), (0.28, 0.04), (0.17, 0.15), (0.05, 0.22), (0.03, 0.30), (0.0, 0.30)], (0.95, 0, zr + 0.43), n=8, smooth=False, tint=1.3)
	tube(p, "brass", [V(0.95 + x, 0, zr + 0.80 + z) for x, z in ((-0.20, 0.0), (-0.10, 0.03), (0.03, 0.02), (0.13, -0.01), (0.22, 0.05))], [0.012, 0.055, 0.060, 0.026, 0.045], n=8)
	# striped awning along the front, on brass poles
	ax0, ax1 = -W / 2 + 0.05, W / 2 - 0.9
	m = 9
	for k in range(m):
		x0, x1 = ax0 + (ax1 - ax0) * k / m, ax0 + (ax1 - ax0) * (k + 1) / m
		mat = "canvas_teal" if k % 2 == 0 else "cream"
		xm = (x0 + x1) / 2
		a, b = V(xm, -D / 2 + 0.02, zp - 0.10), V(xm, -D / 2 - 0.86, zp - 0.52)
		pts = [a.lerp(b, i / 5) - V(0, 0, 0.07 * math.sin(math.pi * i / 5)) for i in range(6)]
		slab(p, mat, pts, (0, -0.4, 1), (x1 - x0) * 1.01, 0.020, 0, 1.0)
		e = pts[-1]
		slab(p, mat, [e + V(0, -0.008, 0.01), e + V(0, -0.015, -0.07), e + V(0, -0.012, -0.155)], (0, -1, 0), [(x1 - x0) * 1.0, (x1 - x0) * 0.92, (x1 - x0) * 0.30], 0.016, 0, 0.95)
	tube(p, "brass_old", [(ax0 - 0.04, -D / 2 - 0.86, zp - 0.53), (ax1 + 0.04, -D / 2 - 0.86, zp - 0.53)], 0.024, n=6)
	for x in (ax0, ax1):
		tube(p, "brass_old", [(x, -D / 2 - 0.86, zp - 0.53), (x, -D / 2 - 0.86, 0.0)], 0.030, n=7)
		sphere(p, "brass", 0.05, (x, -D / 2 - 0.86, zp - 0.49), seg=8, rings=6)
	# the forge
	fx, fy = -1.05, 0.45
	stone_base(p, 1.05, 0.90, 0.72, "lh_base", (fx, fy, 0.2), row=0.24, blen=0.30)
	box(p, "coal", (0.86, 0.70, 0.08), (fx, fy, 0.93), bevel=0.02)
	for k in range(26):
		q = V(fx + rnd(-0.34, 0.34), fy + rnd(-0.27, 0.27), 0.97 + rnd(0, 0.03))
		sphere(p, "flame" if k % 3 == 0 else ("glass" if k % 3 == 1 else "coal"), rnd(0.045, 0.075), q, seg=6, rings=5, bump=0.3)
	lathe(p, "bronze", [(0.52, 0.0), (0.50, 0.06), (0.24, 0.45), (0.20, 0.62)], (fx, fy + 0.10, 1.55), n=8, smooth=False, tint=1.2)
	stone_base(p, 0.46, 0.46, 1.75, "lh_warm", (fx, fy + 0.18, 2.10), row=0.23, blen=0.26)
	box(p, "lh_grey", (0.60, 0.60, 0.10), (fx, fy + 0.18, 3.90), bevel=0.025)
	marker("forge", (fx, fy, 1.15))
	marker("smoke", (fx, fy + 0.18, 4.1))
	# anvil on a stump, bench with tools, vice
	cyl(p, "wood", 0.21, 0.34, (0.02, -0.38, 0.22), n=12)
	torus(p, "iron", 0.21, 0.018, (0.02, -0.38, 0.46), seg=14, segr=4)
	box(p, "iron", (0.20, 0.17, 0.12), (0.02, -0.38, 0.62), bevel=0.02)
	box(p, "steel", (0.44, 0.20, 0.10), (0.02, -0.38, 0.73), bevel=0.02, tint=0.8)
	cone(p, "steel", 0.08, 0.24, (0.24, -0.38, 0.73), n=8, rot=(0, 90, 0), tint=0.8)
	beam(p, (-0.10, -0.46, 0.83), (0.16, -0.30, 0.85), 0.035, 0.035, "wood_pale")
	box(p, "iron", (0.09, 0.15, 0.09), (-0.11, -0.47, 0.84), (0, 0, 32), bevel=0.012)
	box(p, "timber", (1.45, 0.55, 0.09), (0.95, 0.70, 0.92), bevel=0.016)
	for x in (0.32, 1.58):
		beam(p, (x, 0.70, 0.2), (x, 0.70, 0.9), 0.10, 0.40, "timber_dark", up=(0, 1, 0))
	big_gear(p, (1.45, 0.72, 1.16), 0.13, 10, 0.035)
	coil(p, (0.62, 0.70, 0.965), 0.13, 3, 0.026)
	pouch_y = 0.70
	for k in range(4):
		x = 0.50 + k * 0.28
		beam(p, (x, D / 2 - 0.36, 1.85), (x, D / 2 - 0.36, 1.45), 0.030, 0.030, "wood_pale", up=(0, 1, 0))
		box(p, "steel" if k % 2 else "iron", (0.13, 0.06, 0.08), (x, D / 2 - 0.37, 1.45), bevel=0.012)
	# crane with a crate on a chain
	c = V(W / 2 + 0.02, -D / 2 - 0.16, 0.0)
	beam(p, c, c + V(0, 0, 3.05), 0.17, 0.17, "timber", up=(0, 1, 0), straps=(0.04, 0.3, 0.62, 0.97))
	e = c + V(0.92, -0.12, 2.92)
	beam(p, c + V(-0.20, 0.03, 2.92), e, 0.12, 0.14, "timber", straps=(0.05, 0.6, 0.96))
	beam(p, c + V(0, 0, 2.25), c + V(0.55, -0.07, 2.86), 0.09, 0.09, "timber")
	big_gear(p, c + V(-0.13, 0, 1.55), 0.17, 10, 0.045)
	chain(p, [e - V(0.06, 0, 0.06), e - V(0.06, 0, 1.20)], 0.045, 0.013, "iron")
	crate_on(p, e - V(0.06, 0, 1.66), 0.40, 24)
	for sg in (-1, 1):
		rope(p, [e - V(0.06, 0, 1.18), e + V(-0.06 + sg * 0.20, 0.10, -1.26)], 0.013)
	# crates, barrel, lantern, banner
	crate_on(p, V(1.40, -0.62, 0.23), 0.46, 12)
	crate_on(p, V(1.34, -0.58, 0.69), 0.33, -16)
	barrel_on(p, (0.98, -0.95, 0.22), 0.85)
	barrel_on(p, (-W / 2 - 0.10, -D / 2 - 0.42, 0.0), 0.95)
	hang(p, (-W / 2 + 0.10, -D / 2 - 0.02, 1.98), (-0.2, -1, 0), 0.24, 1.2)
	pennant(p, V(W / 2 + 0.12, -0.42, 2.05), 0.34, 0.75, rot=math.pi / 2)
	export("workshop", ao_dist=0.5)


# ------------------------------------------------------------------ pet station
def station():
	"""a round stone hut with a shaggy shingle roof for the animals"""
	reset(220)
	p = "shed"
	part(p)
	r = 1.04
	h = 1.08
	mats = [("lh_warm", 3), ("lh_grey", 3), ("lh_cream", 2)]
	ashlar(p, 1.28, 1.26, 0.0, 0.16, [("lh_base", 1)], row=0.16, blen=0.40, bev=0.03, jit=0.03, steps=2)
	flagstones(p, 1.24, 0.17, "cobble", tile=0.34)
	ashlar(p, r, r * 0.97, 0.16, 0.16 + h, mats, row=0.215, blen=0.36, jit=0.022)
	# shaggy roof in four rows, each shingle its own length
	z0 = 0.16 + h - 0.10
	RR, HH = 1.30, 0.92
	lathe(p, "timber_dark", [(RR - 0.10, 0.0), (0.10, HH - 0.08), (0.0, HH - 0.08)], (0, 0, z0), n=20, smooth=False)
	rows = 6
	for i in range(rows):
		f0, f1 = i / rows, (i + 1) / rows
		ra, rb = RR * (1 - f0) + 0.08 * f0, RR * (1 - f1) + 0.08 * f1
		za, zb = z0 + HH * f0 ** 0.86, z0 + HH * f1 ** 0.86
		n = max(8, round(2 * math.pi * ra / 0.235))
		for k in range(n):
			a = (k + (i % 2) * 0.5) * 2 * math.pi / n + rnd(-0.02, 0.02)
			lo, hi = around(ra, a, za), around(rb, a, zb)
			d = (hi - lo).normalized()
			nn = V(math.cos(a) * (zb - za), math.sin(a) * (zb - za), ra - rb).normalized()
			slab(p, "shingle", [lo - d * rnd(0.03, 0.12) + nn * 0.030, lo.lerp(hi, 0.5) + nn * 0.018, hi + d * 0.05], nn, [2 * math.pi * ra / n * rnd(0.88, 1.02), 2 * math.pi * ra / n * 0.95, 2 * math.pi * rb / n * 0.98], 0.045, 0.02, rnd(0.70, 1.28))
	for k in range(8):
		a = k * math.pi / 4 + 0.39
		tube(p, "timber", [around(r - 0.05, a, z0 - 0.04), around(RR - 0.02, a, z0 - 0.035)], 0.040, n=6)
	lathe(p, "brass", [(0.17, 0.0), (0.19, 0.03), (0.12, 0.08), (0.07, 0.14), (0.11, 0.20), (0.12, 0.26), (0.07, 0.33), (0.03, 0.36), (0.0, 0.36)], (0, 0, z0 + HH - 0.02), n=12)
	big_flag(p, (0, 0, z0 + HH + 0.30), 1.05, 0.56)
	# teal door with the paw on it, and the small door beside it
	door_arch(p, (0.0, -r - 0.015, 0.16), 0.58, 0.98, wood="plank_teal", trim="lh_cream")
	q = V(0, -r - 0.115, 0.74)
	sphere(p, "brass", 1.0, q, scale=(0.070, 0.016, 0.058), seg=12, rings=7)
	for k in range(4):
		a = math.radians(28 + 41 * k)
		sphere(p, "brass", 1.0, q + V(math.cos(a) * 0.105, 0, math.sin(a) * 0.105 - 0.005), scale=(0.027, 0.014, 0.034), seg=8, rings=6)
	for sx in (-1, 1):
		hang(p, (sx * 0.50, -r * 0.90, 1.16), (sx * 0.25, -1, 0), 0.20, 0.95, 0.06)
	arch_window(p, around(r + 0.012, FRONT + 1.02, 0.52), 0.28, 0.44, rot=1.02)
	arch_window(p, around(r + 0.012, FRONT - 1.05, 0.52), 0.28, 0.44, rot=-1.05)
	# ramp, bowl, basket of scrolls, barrel, awning
	for k in range(5):
		box(p, "timber" if k % 2 else "wood", (0.50, 0.105, 0.04), (0, -1.24 - 0.10 * k, 0.17 - 0.032 * k), (18, 0, 0), bevel=0.010, tint=rnd(0.85, 1.15))
	lathe(p, "plank_teal", [(0.0, 0.0), (0.12, 0.0), (0.15, 0.08), (0.13, 0.085), (0.10, 0.03), (0.0, 0.03)], (-0.52, -1.32, 0.0), n=14)
	for k in range(4):
		tube(p, "steel", [(-0.56 + k * 0.03, -1.36 + 0.025 * (k % 2), 0.055), (-0.52 + k * 0.03, -1.27 + 0.02 * (k % 2), 0.085)], [0.018, 0.008], n=5)
	bk = V(0.70, -1.10, 0.16)
	for k in range(5):
		torus(p, "rope", 0.125 + 0.012 * k, 0.020, bk + V(0, 0, 0.02 + k * 0.050), seg=14, segr=5, tint=rnd(0.8, 1.05))
	for k in range(5):
		a = k * 1.3
		cyl(p, "cream", 0.030, 0.42, bk + V(math.cos(a) * 0.055, math.sin(a) * 0.055, 0.05), n=8, rot=(math.cos(a) * 9, math.sin(a) * 13, 0), tint=rnd(0.8, 1.0))
	barrel_on(p, (-0.95, -0.92, 0.16), 0.62)
	for k in range(5):
		a0 = 0.10 + k * 0.17
		a = around(r + 0.02, a0, 1.10)
		b = around(r + 0.62, a0 - 0.02, 0.86)
		slab(p, "canvas_teal" if k % 2 == 0 else "cream", [a, a.lerp(b, 0.5) - V(0, 0, 0.05), b], (math.cos(a0) * 0.4, math.sin(a0) * 0.4, 1), [0.18, 0.225, 0.275], 0.018, 0, 1.0)
	for a0 in (0.02, 0.86):
		tube(p, "timber", [around(r + 0.60, a0, 0.86), around(r + 0.60, a0, 0.0)], 0.030, n=6)
	marker("door", (0, -1.5, 0.05))
	export("station", ao_dist=0.45)


# ------------------------------------------------------------------ tide pool
def tidepool():
	"""a rock pool kept by the Keeper: weathered boulders round clear still water"""
	reset(230)
	p = "pool"
	part(p)
	n = 17
	for k in range(n):
		a = k * 2 * math.pi / n + rnd(-0.08, 0.08)
		s = rnd(0.24, 0.40) * (1.12 if math.sin(a) > 0.2 else 0.88)
		q = around(1.16 + rnd(-0.04, 0.06), a, s * 0.30)
		bm = sphere(p, "stone_dark" if k % 3 else "stone", s, q, scale=(rnd(0.9, 1.25), rnd(0.85, 1.1), rnd(0.62, 0.95)), seg=8, rings=6, rot=(rnd(-14, 14), rnd(-14, 14), rnd(0, 180)), smooth=False, bump=0.42)
	for k in range(9):
		a = rnd(0, 6.28)
		sphere(p, "stone", rnd(0.07, 0.13), around(rnd(1.38, 1.55), a, 0.03), scale=(1.1, 1, 0.7), seg=6, rings=5, smooth=False, bump=0.4)
	cyl(p, "sand", 1.08, 0.03, (0, 0, 0.02), n=24, smooth=False)
	for k in range(26):
		sphere(p, ("stone", "stone_pale", "stone_dark")[k % 3], rnd(0.04, 0.10), around(rnd(0.1, 0.95), rnd(0, 6.28), 0.045), scale=(1.1, 1, 0.55), seg=6, rings=5, smooth=False, bump=0.3)
	poly_prism(p, "still", [(math.cos(k * math.pi / 14) * 1.10, math.sin(k * math.pi / 14) * 1.10) for k in range(28)], 0.004, (0, 0, 0.225))
	# anemones, urchins, a starfish, weed and barnacles
	for c, m, s in (((0.42, -0.38, 0.10), "coral_pink", 0.13), ((-0.50, 0.30, 0.10), "coral", 0.11)):
		for k in range(16):
			a = k * 2.4
			o = 0.25 + 0.75 * (k / 16)
			tube(p, m, [V(c), V(c) + V(math.cos(a) * s * o * 0.7, math.sin(a) * s * o * 0.7, s * 0.8), V(c) + V(math.cos(a) * s * o * 1.25, math.sin(a) * s * o * 1.25, s * (1.0 - 0.4 * o))], [0.022, 0.017, 0.008], n=5)
	for k in range(26):
		z = 1 - (k + 0.5) / 26
		q = math.sqrt(1 - z * z)
		d = V(math.cos(k * 2.4) * q, math.sin(k * 2.4) * q, z)
		tube(p, "spine_purple", [V(0.70, 0.10, 0.10) + d * 0.04, V(0.70, 0.10, 0.10) + d * 0.15], [0.014, 0.002], n=4)
	star(p, (-0.30, -0.55, 0.07), (0, -0.2, 1), 0.12, 0.3)
	star(p, (-0.92, -0.74, 0.34), (-0.4, -0.4, 1), 0.10, 0.9)
	shells(p, (0.88, -0.86, 0.30), (0.3, -0.7, 0.7), 7, 0.050, 0.14)
	shells(p, (-1.12, 0.36, 0.34), (-0.7, 0.1, 0.8), 5, 0.045, 0.10)
	from critter import weed
	for a in (2.3, 4.0, 5.6, 0.9):
		weed(p, around(1.16, a, 0.36), 0.34, 4, (-math.cos(a) * 0.12, -math.sin(a) * 0.12, 0), 0.09)
	marker("water", (0, 0, 0.23))
	export("tidepool", ao_dist=0.4)


# ------------------------------------------------------------------ small props
def lamppost(stone=True):
	reset(250 + stone)
	p = "post"
	part(p)
	if stone:
		stone_base(p, 0.34, 0.34, 0.56, "lh_grey", (0, 0, 0), row=0.19, blen=0.20)
		y = 0.56
	else:
		cyl(p, "timber", 0.075, 0.86, (0, 0, 0), r2=0.062, n=9)
		for z in (0.12, 0.70):
			torus(p, "brass_old", 0.074, 0.013, (0, 0, z), seg=12, segr=4)
		y = 0.86
	lathe(p, "brass_old", [(0.0, 0.0), (0.20, 0.0), (0.21, 0.025), (0.17, 0.05), (0.0, 0.05)], (0, 0, y), n=14, smooth=False)
	# a storm lantern: caged glass between two side tubes under a vented cap
	c = V(0, 0, y + 0.05)
	lathe(p, "brass", [(0.13, 0.0), (0.15, 0.03), (0.12, 0.07), (0.09, 0.08)], c, n=14, smooth=False)
	lathe(p, "glass", [(0.085, 0.07), (0.128, 0.13), (0.132, 0.20), (0.108, 0.28), (0.078, 0.31)], c, n=14)
	for k in range(4):
		a = k * math.pi / 2 + math.pi / 4
		tube(p, "brass", [c + around(r_, a, z) for r_, z in ((0.10, 0.06), (0.143, 0.13), (0.147, 0.20), (0.120, 0.29), (0.085, 0.32))], 0.011, n=5)
	torus(p, "brass", 0.142, 0.010, c + V(0, 0, 0.17), seg=16, segr=4)
	lathe(p, "brass_old", [(0.105, 0.305), (0.135, 0.32), (0.10, 0.365), (0.062, 0.385), (0.062, 0.415), (0.085, 0.43), (0.045, 0.465), (0.0, 0.47)], c, n=14, smooth=False)
	torus(p, "brass", 0.060, 0.010, c + V(0, 0, 0.515), rot=(90, 0, 0), seg=14, segr=5)
	marker("light", (0, 0, y + 0.22))
	export("lamppost" if stone else "lamppost_wood", ao_dist=0.25)


def crate():
	reset(260)
	part("c")
	crate_on("c", V(0, 0, 0), 0.6, 0)
	for sg in (-1, 1):
		beam("c", (-0.24, sg * 0.305, 0.08), (0.24, sg * 0.305, 0.52), 0.05, 0.08, "timber", up=(0, sg, 0))
		beam("c", (sg * 0.305, -0.24, 0.08), (sg * 0.305, 0.24, 0.52), 0.05, 0.08, "timber", up=(sg, 0, 0))
	for sx in (-1, 1):
		for sy in (-1, 1):
			for z in (0.05, 0.56):
				box("c", "brass_old", (0.12, 0.12, 0.09), (sx * 0.27, sy * 0.27, z), bevel=0.012)
	export("crate", ao_dist=0.25)


def barrel():
	reset(261)
	part("b")
	barrel_on("b", (0, 0, 0), 0.97)
	export("barrel", ao_dist=0.25)


def bollard():
	reset(262)
	part("b")
	cyl("b", "timber", 0.105, 0.46, (0, 0, 0), r2=0.092, n=10)
	lathe("b", "brass", [(0.10, 0.0), (0.132, 0.012), (0.135, 0.055), (0.11, 0.095), (0.05, 0.12), (0.0, 0.125)], (0, 0, 0.44), n=12, smooth=False)
	for k in range(3):
		torus("b", "rope", 0.118, 0.026, (0, 0, 0.22 + k * 0.046), seg=14, segr=5, tint=rnd(0.85, 1.1))
	export("bollard", ao_dist=0.2)


def flagpole():
	reset(263)
	part("f")
	stone_base("f", 0.44, 0.44, 0.24, "lh_grey", (0, 0, 0), row=0.24, blen=0.22)
	big_flag("f", (0, 0, 0.22), 3.15, 1.05)
	for z in (0.30, 1.4):
		torus("f", "brass", 0.036, 0.012, (0, 0, z), seg=10, segr=4)
	export("flagpole", ao_dist=0.3)


# ------------------------------------------------------------------ the sailing boat
def boat():
	"""the girl's little boat: planked teal hull, amber sail with the lighthouse, a lantern at the bow"""
	reset(270)
	p = "hull"
	part(p)
	L = 3.4
	n = 13
	def sec(t):
		x = -L / 2 + L * t
		half = 0.66 * math.sin(math.pi * min(1.0, 0.14 + t * 0.94)) ** 0.62
		if t > 0.80:
			half *= max(0.03, 1 - ((t - 0.80) / 0.20) ** 1.6)
		depth = 0.54
		sheer = 0.58 + 0.30 * max(0, t - 0.55) ** 1.6 * 3.0 + 0.10 * max(0, 0.2 - t) * 4
		return x + (0.10 * t ** 6), half, depth, sheer
	def at(t, s, sy):
		"""s = 0 at the keel, 1 at the rail"""
		x, half, depth, sheer = sec(t)
		a = s * math.pi / 2
		return V(x, sy * half * math.sin(a) ** 0.72, sheer - depth * (1 - s ** 1.7) - 0.05 * (1 - s))
	rows = 6
	for sy in (-1, 1):
		for j in range(rows):
			s0, s1 = 0.14 + 0.86 * j / rows, 0.14 + 0.86 * (j + 1) / rows
			pts, nr, ws = [], [], []
			for i in range(n):
				t = i / (n - 1)
				a, b = at(t, s0, sy), at(t, s1, sy)
				pts.append((a + b) / 2)
				e = (at(min(1, t + 0.02), (s0 + s1) / 2, sy) - at(max(0, t - 0.02), (s0 + s1) / 2, sy)).normalized()
				nn = e.cross(b - a) * sy * (-1)
				if nn.y * sy < 0 and abs(nn.y) > 0.01:
					nn = -nn
				nr.append(nn.normalized() if nn.length > 1e-6 else V(0, sy, 0))
				ws.append(max(0.03, (b - a).length * 1.10))
			slab(p, "timber" if j < 2 else "plank_teal", pts, nr, ws, 0.030, 0, rnd(0.82, 1.18))
		# rail and rubbing strake
		rl = [at(i / (n - 1), 1.0, sy) for i in range(n)]
		slab(p, "timber", [q + V(0, sy * 0.01, 0.0) for q in rl], (0, 0, 1), 0.10, 0.045, 0, 1.05)
		tube(p, "brass_old", [at(i / (n - 1), 0.80, sy) + V(0, sy * 0.035, 0) for i in range(1, n - 1)], 0.016, n=5)
		wave(p, at(0.80, 0.62, sy) + V(0, sy * 0.05, 0.0), (-sy if sy > 0 else 1, 0, 0.10), (0, 0, 1), 0.15, "cream", 0.014) if sy < 0 else None
	# stern board, stem, floor, ribs, thwarts
	st = [at(0, s, 1) for s in (0.14, 0.4, 0.7, 1.0)]
	poly_prism(p, "timber", [(-q.y, q.z) for q in reversed(st)] + [(q.y, q.z) for q in st], 0.05, (-L / 2 - 0.03, 0, 0), (90, 0, 90), bevel=0.0)
	tube(p, "brass_old", [V(L / 2 - 0.22, 0, 0.12), V(L / 2 + 0.02, 0, 0.32), V(L / 2 + 0.13, 0, 0.70), V(L / 2 + 0.12, 0, 0.98)], [0.040, 0.045, 0.045, 0.034], n=7)
	sphere(p, "brass", 0.060, (L / 2 + 0.12, 0, 1.01), seg=9, rings=7)
	for k in range(6):
		y = -0.40 + k * 0.16
		m = 2.35 - abs(y) * 1.4
		box(p, "wood" if k % 2 else "timber", (m, 0.150, 0.035), (-0.18, y, 0.235), bevel=0.008, tint=rnd(0.85, 1.15))
	for t in (0.18, 0.34, 0.50, 0.66):
		for sy in (-1, 1):
			tube(p, "timber_dark", [at(t, s, sy) * 1.0 - V(0, sy * 0.035, 0) for s in (0.4, 0.6, 0.8, 0.98)], 0.022, n=5)
	for t in (0.33, 0.62):
		x, half, _, sheer = sec(t)
		box(p, "wood", (0.24, half * 1.92, 0.045), (x, 0, sheer - 0.12), bevel=0.010)
	# cargo, rope, fender, oar, lantern
	crate_on(p, V(-1.12, 0.14, 0.26), 0.36, 6)
	coil(p, (-0.72, -0.26, 0.255), 0.13, 3, 0.026)
	beam(p, (-1.25, -0.34, 0.60), (0.85, -0.42, 0.62), 0.040, 0.030, "wood_pale")
	fd = at(0.44, 0.7, -1) + V(0, -0.14, -0.06)
	sphere(p, "cream", 1.0, fd, scale=(0.115, 0.115, 0.165), seg=14, rings=10)
	for z in (-0.05, 0.05):
		torus(p, "canvas_teal", 0.110, 0.020, fd + V(0, 0, z), seg=14, segr=5)
	rope(p, [fd + V(0, 0, 0.15), at(0.44, 1.0, -1) + V(0, 0, 0.03)], 0.014)
	b = V(L / 2 - 0.16, 0, 0.86)
	tube(p, "brass_old", [b, b + V(0.03, 0, 0.42), b + V(0.14, 0, 0.66), b + V(0.34, 0, 0.70), b + V(0.42, 0, 0.62)], 0.024, n=6)
	lantern_big(p, b + V(0.42, 0, 0.66), 1.25)
	# mast, yards and the amber sail
	cyl(p, "timber", 0.070, 3.05, (0.12, 0, 0.22), r2=0.050, n=10)
	for z in (0.55, 1.10, 3.05):
		torus(p, "brass_old", 0.068, 0.018, (0.12, 0, z), seg=12, segr=5)
	sphere(p, "brass", 0.070, (0.12, 0, 3.32), seg=10, rings=7)
	top0, top1 = V(-1.12, -0.05, 2.80), V(1.12, -0.05, 3.10)
	bot0, bot1 = V(-1.05, -0.05, 1.12), V(0.98, -0.05, 1.08)
	beam(p, top0 - V(0.12, 0, 0.02), top1 + V(0.12, 0, 0.02), 0.075, 0.075, "timber", straps=(0.02, 0.98))
	beam(p, bot0 - V(0.10, 0, 0), bot1 + V(0.10, 0, 0), 0.060, 0.060, "timber", straps=(0.02, 0.98))
	nu, nv = 12, 9
	def S_(u, v):
		q = bot0.lerp(bot1, u).lerp(top0.lerp(top1, u), v)
		return q + V(0, -0.40 * math.sin(math.pi * u) * math.sin(math.pi * v) ** 0.8, -0.05 * math.sin(math.pi * u) * (1 - v))
	for flip in (False, True):
		bm = bmesh.new()
		g = [[bm.verts.new(S_(i / nu, j / nv) + V(0, 0.008 if flip else 0, 0)) for i in range(nu + 1)] for j in range(nv + 1)]
		for j in range(nv):
			for i in range(nu):
				f = (g[j][i], g[j][i + 1], g[j + 1][i + 1], g[j + 1][i])
				bm.faces.new(tuple(reversed(f)) if flip else f)
		kit._put(p, bm, "sail_amber", (0, 0, 0), (0, 0, 0), 1.0, True)
	for v in (0.25, 0.5, 0.75):
		tube(p, "cloth_trim", [S_(i / 12, v) - V(0, 0.006, 0) for i in range(13)], 0.007, n=4)
	for u in (0.0, 1.0):
		tube(p, "rope", [S_(u, j / 8) for j in range(9)], 0.016, n=5)
	for k in range(7):
		for v in (0.0, 1.0):
			torus(p, "rope", 0.050, 0.012, S_((k + 0.5) / 7, v), rot=(0, 90, 0), seg=10, segr=4)
	# the lighthouse sign, laid on the belly of the sail
	def em(pts):
		bm = bmesh.new()
		vs = [bm.verts.new(S_(u, v) - V(0, 0.018, 0)) for u, v in pts]
		f = bm.faces.new(vs)
		bm.normal_update()
		if f.normal.y > 0:
			bmesh.ops.reverse_faces(bm, faces=[f])
		kit._put(p, bm, "canvas_teal", (0, 0, 0), (0, 0, 0), 0.9, True)
	for k in range(4):
		a, b_ = k / 4, (k + 1) / 4
		wa, wb = 0.062 - 0.022 * a, 0.062 - 0.022 * b_
		em([(0.5 - wa, 0.30 + 0.30 * a), (0.5 + wa, 0.30 + 0.30 * a), (0.5 + wb, 0.30 + 0.30 * b_), (0.5 - wb, 0.30 + 0.30 * b_)])
	em([(0.445, 0.605), (0.555, 0.605), (0.555, 0.635), (0.445, 0.635)])
	em([(0.468, 0.645), (0.532, 0.645), (0.532, 0.72), (0.468, 0.72)])
	em([(0.452, 0.73), (0.548, 0.73), (0.50, 0.80)])
	for k in range(2):
		tube(p, "canvas_teal", [S_(0.30 + 0.40 * i / 10, 0.255 - 0.05 * k + 0.018 * math.sin(i * 1.3 + k)) - V(0, 0.016, 0) for i in range(11)], [0.004 + 0.018 * math.sin(math.pi * i / 10) for i in range(11)], n=5)
	for sx, e in ((1, V(L / 2 + 0.02, 0, 0.92)), (-1, V(-L / 2 + 0.05, 0, 0.66))):
		rope(p, [(0.12, 0, 3.20), e], 0.014, twist=False)
	leaf(p, "canvas_teal", [V(0.12 - 0.42 * t, 0.02 + 0.05 * math.sin(t * 6), 3.42 + 0.05 * math.sin(t * 5)) for t in [i / 7 for i in range(8)]], 0.13, (0, 0.2, 1), 0.2)
	marker("seat", (-0.35, 0, 0.32))
	export("boat", ao_dist=0.35)


if __name__ == "__main__":
	which = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["all"]
	jobs = {"cottage": cottage, "workshop": workshop, "station": station, "tidepool": tidepool, "lamppost": lamppost, "lamppost_wood": lambda: lamppost(False),
		"crate": crate, "barrel": barrel, "bollard": bollard, "flagpole": flagpole, "boat": boat}
	for l in (1, 2, 3, 4):
		jobs["lighthouse_%d" % l] = lambda l=l: lighthouse(l)
	for name, fn in jobs.items():
		if "all" in which or name in which or name.split("_")[0] in which or ("props" in which and name in ("lamppost", "lamppost_wood", "crate", "barrel", "bollard", "flagpole")):
			fn()
