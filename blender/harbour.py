"""What gets built round Lantern Rock in the last two chapters, each standing in the water on its own deck: the glasshouse full of marigolds, the
tackle shop under its wooden fish, the diving platform, and the lens maker's workshop. Water is at z = 0, front = -Y."""
from kit import *
import kit
from critter import *
from skin import *
from towers import beam, bolt, lashing, around, wave
from towers2 import anchor
from people import lantern_big
from buildings import barrel_on, crate_on, coil
from storm import band
from pieces5 import capped_post, rope_run, brass_corner, board_wall, sash, porthole, gable_roof, X_SLATE, leaves
from pieces6 import ivy, IVY
import pieces5

TEAL, CREAM = (0.045, 0.275, 0.265), (0.72, 0.64, 0.48)
SKY = [(0.34, 0.50, 0.56), (0.46, 0.62, 0.66), (0.28, 0.42, 0.50), (0.60, 0.74, 0.76), (0.24, 0.40, 0.38)]
GOLD = [(0.86, 0.33, 0.030), (0.92, 0.45, 0.050), (0.74, 0.22, 0.020)]


def marigold(p, c, r, n=V(0, -0.4, 1)):
	"""one flower: a ruffled orange ball, darker in the middle"""
	c, n = V(c), V(n).normalized()
	k = rnd(0, len(GOLD) - 0.01)
	a, b = GOLD[int(k)], GOLD[2]
	s = n.orthogonal().normalized()
	t = n.cross(s)
	rows = []
	for q, h in ((1.0, 0.0), (0.92, 0.32), (0.62, 0.55), (0.25, 0.52)):
		rows.append([c + (s * math.cos(i * math.tau / 10) + t * math.sin(i * math.tau / 10)) * r * q * (1.0 if i % 2 else 0.80) + n * r * h for i in range(10)])
	lay(p, "flower_skin", rows, wrap=True, caps=True, smooth=False, out=lambda q: q - c + n * r * 0.5, crisp=lambda i, j: tuple(x * (1.12 if j % 2 else 0.80) for x in (a if i < 2 else mix(a, b, 0.55))))


def bush(p, c, rx, ry, h, n, r=0.095):
	"""leaves with marigolds all over them"""
	c = V(c)
	leaves(p, c + V(0, 0, h * 0.35), rx, ry, h * 0.75, int(n * 1.6), 0.17, [(0.110, 0.215, 0.035), (0.165, 0.290, 0.050), (0.080, 0.150, 0.028)], "leaf_mangrove", 0.35, 5, core=(0.045, 0.085, 0.018))
	for k in range(n):
		a, q = k * 2.4, math.sqrt((k + 0.5) / n) * 0.92
		d = V(math.cos(a) * q, math.sin(a) * q, 0)
		marigold(p, c + V(d.x * rx, d.y * ry, h * (0.42 + 0.62 * math.sqrt(max(0.0, 1 - q * q)))), r * rnd(0.85, 1.2), V(d.x * 0.8, d.y * 0.8 - 0.25, 1))


def pot(p, c, r, h, n=9, fr=0.09):
	c = V(c)
	lathe(p, "terracotta", [(0.0, 0.0), (r * 0.68, 0.0), (r * 0.95, h * 0.72), (r * 1.10, h * 0.74), (r * 1.10, h), (r * 0.90, h), (r * 0.88, h * 0.85), (0.0, h * 0.85)], c, n=16, tint=rnd(0.88, 1.12))
	bush(p, c + V(0, 0, h * 0.90), r * 1.45, r * 1.35, r * 1.25, n, fr)


def flower_box(p, c, w, d=0.34, h=0.34, yaw=0.0, n=12):
	"""a painted box with a gilded wave on it, full of flowers"""
	c = V(c)
	def f():
		box(p, "paint_teal", (w, d, h), (0, 0, h / 2), bevel=0.02)
		for z in (0.03, h - 0.02):
			box(p, "copper_old", (w + 0.05, d + 0.05, 0.05), (0, 0, z), bevel=0.012, tint=1.1)
		for sx in (-1, 1):
			box(p, "copper_old", (0.06, d + 0.06, h + 0.03), (sx * w / 2, 0, h / 2), bevel=0.012)
			tube(p, "hull_gold", [V(sx * x, -d / 2 - 0.02, h * 0.5 + z) for x, z in ((0.03, 0.02), (0.12, 0.06), (w * 0.30, -0.03), (w * 0.38, 0.05))], 0.015, n=5)
		sphere(p, "hull_gold", 0.04, (0, -d / 2 - 0.015, h * 0.5), seg=8, rings=5)
		for k in range(max(1, int(round(w / 0.5)))):
			m = max(1, int(round(w / 0.5)))
			bush(p, ((k + 0.5) / m * w - w / 2, 0, h - 0.04), w / m * 0.60, d * 0.62, 0.24, max(4, n // m), 0.090)
	turned(p, Matrix.Translation(c) @ Matrix.Rotation(math.radians(yaw), 4, "Z"), f)


def awning(p, a, b, out, drop, bays=9, col=(TEAL, CREAM), valance=0.20):
	"""a striped awning from the line a to b, coming out and down, with a scalloped edge"""
	a, b, o = V(a), V(b), V(out)
	N = bays * 4
	def f(u, v):
		sagg = 0.05 * math.sin(math.pi * v)
		if v <= 0.86:
			t = v / 0.86
			return a.lerp(b, u) + o * t - V(0, 0, drop * t + sagg)
		t = (v - 0.86) / 0.14
		sc = abs(math.sin(u * bays * math.pi)) ** 0.6
		return a.lerp(b, u) + o * 1.005 - V(0, 0, drop + valance * t * (0.35 + 0.65 * sc))
	hanging(p, "cloth_skin", f, N, 8, lambda u, v, q: tuple(x * (0.94 + 0.10 * math.sin(v * 9)) for x in col[int(u * bays * 0.9999) % 2]), out=lambda q: o.normalized() + V(0, 0, 1))
	tube(p, "brass_old", [a, b], 0.035, n=6)
	tube(p, "brass_old", [a + o - V(0, 0, drop), b + o - V(0, 0, drop)], 0.028, n=6)


def deck(p, pts, z, along="x", mat=("timber", "timber", "driftwood"), rim="timber_dark", w=0.26, hole=None):
	"""planks over an outline of (x, y), a beam round the edge. hole = (x, y, r) left open"""
	ys = [q[1] for q in pts]
	xs = [q[0] for q in pts]
	k0, k1 = (min(ys), max(ys)) if along == "x" else (min(xs), max(xs))
	n = int(round((k1 - k0) / w))
	def cut(c):
		"""where the line at c crosses the outline"""
		out = []
		for i in range(len(pts)):
			a, b = pts[i], pts[(i + 1) % len(pts)]
			if along == "y":
				a, b = (a[1], a[0]), (b[1], b[0])
			if (a[1] - c) * (b[1] - c) < 0:
				out.append(a[0] + (b[0] - a[0]) * (c - a[1]) / (b[1] - a[1]))
		return sorted(out)
	for i in range(n):
		c = k0 + (i + 0.5) * (k1 - k0) / n
		q = cut(c)
		for a, b in zip(q[::2], q[1::2]):
			runs = [(a, b)]
			if hole:
				hx, hy, r = hole if along == "x" else (hole[1], hole[0], hole[2])
				if abs(c - hy) < r:
					h = math.sqrt(r * r - (c - hy) ** 2)
					runs = [(a, hx - h), (hx + h, b)]
			for s, e in runs:
				if e - s < 0.05:
					continue
				m = max(1, int(round((e - s) / 2.1)))
				for j in range(m):
					u0, u1 = s + (e - s) * j / m, s + (e - s) * (j + 1) / m
					cc, sz = ((u0 + u1) / 2, c, z - 0.04), (u1 - u0 - 0.015, (k1 - k0) / n * 0.95, 0.08)
					if along == "y":
						cc, sz = (cc[1], cc[0], cc[2]), (sz[1], sz[0], sz[2])
					box(p, mat[(i + j) % len(mat)], sz, cc, bevel=0.012, tint=rnd(0.78, 1.12))
	for i in range(len(pts)):
		a, b = V(*pts[i], z - 0.13), V(*pts[(i + 1) % len(pts)], z - 0.13)
		beam(p, a, b, 0.17, 0.24, rim)


def piles(p, at, z, r=0.17, over=0.55, cap=True, depth=1.5):
	"""round piles standing in the water, wet and grown over at the foot. Returns where a rope would be tied"""
	out = []
	for x, y in at:
		cyl(p, "timber_dark", r, z + depth, (x, y, -depth), r2=r * 0.95, n=11, tint=rnd(0.85, 1.1))
		for k in range(5):
			a = rnd(0, 6.28)
			sphere(p, "moss", 1.0, (x + math.cos(a) * r * 0.9, y + math.sin(a) * r * 0.9, rnd(0.10, 0.34)), scale=(0.075, 0.075, 0.15), seg=6, rings=5, tint=rnd(0.7, 1.1))
		barn_patch(p, Dome((x, y, 0.22), (r * 1.05, r * 1.05, 0.2)), (rnd(-1, 1), -1, 0.1), 4, 0.05, 0.35)
		out.append(capped_post(p, x, y, z - 0.05, over, r * 0.86, 0.60, cap))
		band(p, V(x, y, z - 0.02), V(0, 0, 1), r * 1.05, "brass_old", 0.10)
	return out


def hanging_basket(p, a, s=1.0):
	a = V(a)
	c = a - V(0, 0, 0.62 * s)
	for k in range(4):
		t = k * math.pi / 2 + 0.4
		rope(p, [a, c + V(math.cos(t) * 0.22 * s, math.sin(t) * 0.22 * s, 0)], 0.012)
	lathe(p, "timber", [(0.0, -0.20 * s), (0.13 * s, -0.18 * s), (0.22 * s, -0.03 * s), (0.235 * s, 0.02 * s), (0.20 * s, 0.02 * s), (0.0, -0.02 * s)], c, n=14, smooth=False)
	torus(p, "copper_old", 0.215 * s, 0.018 * s, c - V(0, 0, 0.02 * s), seg=16, segr=5)
	bush(p, c, 0.30 * s, 0.30 * s, 0.24 * s, 10, 0.085 * s)


def float_ball(p, c, r=0.13, mat=((0.62, 0.52, 0.38), (0.46, 0.115, 0.055))):
	"""a net float, banded"""
	c = V(c)
	g = [[c + V(math.cos(j * math.tau / 12) * r * math.sin(math.pi * i / 8), math.sin(j * math.tau / 12) * r * math.sin(math.pi * i / 8), -r * 1.25 * math.cos(math.pi * i / 8)) for j in range(12)] for i in range(9)]
	lay(p, "float_skin", g, wrap=True, out=lambda q: q - c, crisp=lambda i, j: mat[0] if i in (0, 1, 2, 5, 6, 7) else mat[1])


# ------------------------------------------------------------------ the glasshouse
def vault(p, x0, x1, y0, y1, z0, rise, axis, nseg, nlen, rib=0.042, skip=()):
	"""half a barrel of glass in a copper frame. axis = which way the barrel runs"""
	def at(i, j, l=0.0):
		"""i along, j round"""
		a = math.pi * j / nseg
		t = i / nlen
		if axis == "y":
			hw, cx = (x1 - x0) / 2, (x0 + x1) / 2
			return V(cx - math.cos(a) * (hw + l), y0 + (y1 - y0) * t, z0 + math.sin(a) * (rise + l))
		hw, cy = (y1 - y0) / 2, (y0 + y1) / 2
		return V(x0 + (x1 - x0) * t, cy - math.cos(a) * (hw + l), z0 + math.sin(a) * (rise + l))
	g = [[at(i, j) for j in range(nseg + 1)] for i in range(nlen + 1)]
	c = V((x0 + x1) / 2, (y0 + y1) / 2, z0 - 0.5)
	lay(p, "pane_sky", g, smooth=False, out=lambda q: q - V(q.x if axis == "x" else c.x, q.y if axis == "y" else c.y, c.z), crisp=lambda i, j: tuple(x * rnd(0.82, 1.2) for x in SKY[int(rnd(0, 4.99))]))
	for i in range(nlen + 1):
		big = i in (0, nlen)
		tube(p, "copper_old", [at(i, j * 0.5, 0.012) for j in range(nseg * 2 + 1)], rib * (1.6 if big else 1.0), n=6, tint=1.15)
	for j in range(nseg + 1):
		tube(p, "copper_old", [at(0, j, 0.012), at(nlen, j, 0.012)], rib * (1.5 if j in (0, nseg) else 0.8), n=5, tint=1.1)
	return at


def glass_wall(p, a, b, z0, z1, n, base=0.55):
	"""an upright wall of tall panes over teal panels, from a to b"""
	a, b = V(a[0], a[1], 0), V(b[0], b[1], 0)
	d = (b - a) / n
	yaw = math.degrees(math.atan2(d.y, d.x))
	nn = V(d.y, -d.x, 0).normalized()
	for i in range(n):
		m = a + d * (i + 0.5)
		box(p, "paint_teal", (d.length, 0.07, base), (m.x, m.y, z0 + base / 2), (0, 0, yaw), bevel=0.01, tint=rnd(0.9, 1.1))
		box(p, "copper_old", (d.length * 0.62, 0.09, base * 0.55), (m.x, m.y, z0 + base / 2), (0, 0, yaw), bevel=0.02, tint=0.75)
		for k in range(2):
			h = (z1 - z0 - base) / 2
			dye(box(p, "pane_sky", (d.length, 0.03, h), (m.x, m.y, z0 + base + h * (k + 0.5)), (0, 0, yaw), bevel=0.0), tuple(x * rnd(0.85, 1.2) for x in SKY[int(rnd(0, 4.99))]))
	for i in range(n + 1):
		q = a + d * i
		beam(p, (q.x, q.y, z0), (q.x, q.y, z1), 0.085, 0.085, "copper_old", up=(0, 1, 0))
	for z in (z0 + base, (z0 + base + z1) / 2, z1):
		beam(p, V(a.x, a.y, z), V(b.x, b.y, z), 0.07, 0.07, "copper_old")


def greenhouse():
	reset(1200)
	p = "house"
	part(p)
	kit.R.seed(21)
	zd = 0.95
	out = [(-3.0, -1.55), (-2.3, -2.25), (2.3, -2.25), (3.15, -1.45), (3.15, 1.75), (-3.0, 1.75)]
	# the barge she stands on
	for k, (h, s) in enumerate(((0.74, 1.0), (0.50, 0.985), (0.24, 0.955), (-0.05, 0.90), (-0.35, 0.82))):
		q = [V(x * s, y * s + 0.05 * (1 - s), h) for x, y in out]
		for i in range(6):
			a, b = q[i], q[(i + 1) % 6]
			slab(p, "timber_dark" if k % 2 else "timber", [a, (a + b) / 2, b], (a + b) / 2 - V(0, 0.1, (a.z)), 0.30, 0.10, 0.012, rnd(0.70, 0.95))
	deck(p, out, zd, "x", rim="timber_red2" if False else "timber")
	tops = []
	for x, y in ((-2.95, -1.5), (-2.3, -2.2), (-0.95, -2.28), (0.95, -2.28), (2.3, -2.2), (3.1, -1.4), (3.1, 0.2), (3.1, 1.7)):
		box(p, "paint_teal", (0.24, 0.24, 0.66), (x, y, zd + 0.26), bevel=0.03)
		brass_corner(p, (x, y, zd + 0.62), (0.32, 0.32, 0.14))
		box(p, "copper_old", (0.29, 0.29, 0.07), (x, y, zd + 0.06), bevel=0.015)
		tops.append(V(x, y, zd + 0.44))
	for a, b in ((0, 1), (4, 5), (5, 6), (6, 7)):
		beam(p, tops[a] + V(0, 0, 0.02), tops[b] + V(0, 0, 0.02), 0.08, 0.10, "timber")
	for a, b in ((1, 2), (3, 4)):
		m = (tops[a] + tops[b]) / 2
		flower_box(p, (m.x, m.y + 0.02, zd - 0.02), 0.98, 0.34, 0.36, 0, 14)
	# floats along her side
	edge = [V(-3.05, -0.2, 0.78), V(-3.02, -1.55, 0.78), V(-2.35, -2.38, 0.78), V(-1.2, -2.42, 0.78), V(0.0, -2.42, 0.78), V(1.2, -2.42, 0.78), V(2.35, -2.36, 0.78), V(3.2, -1.5, 0.78), V(3.25, -0.2, 0.78), V(3.25, 1.2, 0.78)]
	rope_run(p, edge, 0.20, 0.030)
	for a, b in zip(edge, edge[1:]):
		m = (a + b) / 2 - V(0, 0, 0.26)
		m += V(m.x * 0.02, -0.05, 0)
		for k in range(2 if (a - b).length > 1.2 else 1):
			q = m + (b - a) * (0.16 * (k * 2 - 1) if (a - b).length > 1.2 else 0)
			rope(p, [q + V(0, 0, 0.12), q], 0.018)
			float_ball(p, q - V(0, 0, 0.14), 0.115)
	# the long house behind, the tall one in front of it, and the lean-to
	zs = zd + 1.45
	glass_wall(p, (-2.35, -0.15), (-1.02, -0.15), zd, zs - 0.35, 3)
	glass_wall(p, (1.02, -0.15), (2.45, -0.15), zd, zs, 3)
	glass_wall(p, (2.45, -0.15), (2.45, 1.5), zd, zs, 3)
	glass_wall(p, (-2.45, 1.5), (-2.45, -0.15), zd, zs, 3)
	at = vault(p, -2.45, 2.45, -0.15, 1.5, zs, 0.92, "x", 6, 8)
	for x in (-2.45, 2.45):
		g = [[V(x, 0.675 + math.cos(math.pi * j / 8) * 0.80 * k, zs + math.sin(math.pi * j / 8) * 0.90 * k) for j in range(9)] for k in (1.0, 0.5, 0.02)]
		lay(p, "pane_sky", g, smooth=False, out=lambda q, x=x: V(x, 0, 0), crisp=lambda i, j: SKY[(i * 3 + j) % 5])
	zf = zd + 1.55
	for sx in (-1, 1):
		glass_wall(p, (sx * 1.02, -1.05) if sx < 0 else (1.02, 0.0), (sx * 1.02, 0.0) if sx < 0 else (1.02, -1.05), zd, zf, 2) if sx > 0 else glass_wall(p, (-1.02, 0.0), (-1.02, -1.05), zd, zf, 2)
	vault(p, -1.02, 1.02, -1.05, 1.0, zf, 1.10, "y", 8, 4, 0.05)
	# the great arch over the doors: carved teal, with sunrays of glass under it
	for r0, r1, m, th, y in ((1.02, 1.17, "timber", 0.16, -1.10), (0.80, 1.02, "paint_teal", 0.10, -1.08), (0.72, 0.80, "copper_old", 0.15, -1.09)):
		for k in range(14):
			a0, a1 = math.pi * k / 14, math.pi * (k + 1) / 14
			am = (a0 + a1) / 2
			rm = (r0 + r1) / 2
			q0 = V(-math.cos(a0) * rm, y, zf + math.sin(a0) * rm * 1.08)
			q1 = V(-math.cos(a1) * rm, y, zf + math.sin(a1) * rm * 1.08)
			slab(p, m, [q0 - (q1 - q0) * 0.02, q1 + (q1 - q0) * 0.02], V(-math.cos(am), 0, math.sin(am)), th, (r1 - r0) * 1.05, 0.0, rnd(0.95, 1.08))
	for sx in (-1, 1):
		for k in range(4):
			a = math.radians(20 + 19 * k)
			c = V(sx * math.cos(a) * 0.91, -1.145, zf + math.sin(a) * 0.98)
			scroll = [c + V(sx * math.cos(a + t) * r, 0, math.sin(a + t) * r) for t, r in ((0.6, 0.10), (1.5, 0.085), (2.5, 0.07), (3.6, 0.05), (4.7, 0.025))]
			tube(p, "hull_gold", scroll, 0.014, n=5, tint=1.15)
	lathe(p, "teal_enamel", [(0.0, 0.0), (0.09, 0.03), (0.07, 0.10), (0.0, 0.11)], (0, -1.13, zf + 1.05), n=6, rot=(90, 0, 0), smooth=False)
	for k in range(7):
		a = math.pi * (k + 0.5) / 7
		o = V(-math.cos(a), 0, math.sin(a) * 1.05)
		dye(slab(p, "pane_sky", [V(0, -1.04, zf + 0.02) + o * 0.24, V(0, -1.04, zf + 0.02) + o * 0.72], (0, -1, 0), [0.09, 0.30], 0.02, 0.0), SKY[k % 5])
		if k:
			a = math.pi * k / 7
			o = V(-math.cos(a), 0, math.sin(a) * 1.05)
			tube(p, "timber", [V(0, -1.07, zf + 0.02) + o * 0.20, V(0, -1.07, zf + 0.02) + o * 0.74], 0.026, n=5)
	beam(p, (-1.05, -1.08, zf), (1.05, -1.08, zf), 0.12, 0.12, "timber")
	for sx in (-1, 1):
		beam(p, (sx * 1.06, -1.08, zd), (sx * 1.06, -1.08, zf), 0.17, 0.17, "timber", up=(0, 1, 0))
		brass_corner(p, (sx * 1.06, -1.08, zf), (0.26, 0.26, 0.18))
		# the doors, folded back
		def door(sx=sx):
			box(p, "timber_red", (0.70, 0.07, 1.46), (sx * 0.35, 0, 0.75), bevel=0.02)
			for k in range(2):
				for j in range(2):
					dye(box(p, "pane_sky", (0.24, 0.09, 0.32), (sx * (0.20 + 0.30 * k), 0, 0.76 + 0.40 * j), bevel=0.0), SKY[(k + j * 2) % 5])
			box(p, "timber", (0.52, 0.09, 0.40), (sx * 0.35, 0, 0.28), bevel=0.02)
			for z in (0.12, 1.38):
				box(p, "brass_old", (0.16, 0.10, 0.06), (sx * 0.07, 0, z), bevel=0.01)
			sphere(p, "brass", 0.035, (sx * 0.62, -0.06, 0.72), seg=8, rings=6)
		turned(p, Matrix.Translation((sx * 1.0, -1.13, zd + 0.02)) @ Matrix.Rotation(math.radians(sx * -62), 4, "Z"), door)
	# inside: shelves of pots, seen through the doors
	box(p, "leaf_dark", (1.96, 0.05, 1.6), (0, 0.35, zd + 0.8), bevel=0.0)
	for z, y, n in ((0.25, 0.15, 5), (0.80, 0.22, 5), (1.30, 0.26, 4)):
		box(p, "timber", (1.85, 0.32, 0.06), (0, y, zd + z), bevel=0.01)
		for k in range(n):
			pot(p, ((k + 0.5) / n * 1.8 - 0.9, y - 0.06, zd + z + 0.03), 0.11, 0.16, 5, 0.075)
	for sx in (-1, 1):
		for k in range(2):
			pot(p, (sx * 0.78, -0.75 + 0.42 * k, zd), 0.14, 0.24, 7, 0.08)
	# cupola
	cz = zf + 1.05
	cc = V(0, 0.35, cz)
	lathe(p, "copper_old", [(0.66, 0.0), (0.70, 0.04), (0.70, 0.12), (0.60, 0.16)], cc, n=8, smooth=False, tint=1.1)
	for k in range(8):
		a0, a1 = k * math.pi / 4 + 0.39, (k + 1) * math.pi / 4 + 0.39
		q0, q1 = cc + around(0.56, a0, 0.14), cc + around(0.56, a1, 0.14)
		lay(p, "pane_sky", [[q0, q1], [q0 + V(0, 0, 0.42), q1 + V(0, 0, 0.42)]], smooth=False, out=lambda q: q - cc, crisp=lambda i, j, k=k: SKY[k % 5])
		tube(p, "copper_old", [q0, q0 + V(0, 0, 0.42)], 0.035, n=5)
		dm = [cc + around(0.60 * math.cos(e), a0, 0.58 + 0.50 * math.sin(e)) for e in [i * math.pi / 12 for i in range(7)]]
		dm1 = [cc + around(0.60 * math.cos(e), a1, 0.58 + 0.50 * math.sin(e)) for e in [i * math.pi / 12 for i in range(7)]]
		lay(p, "pane_sky", [dm, dm1], smooth=False, out=lambda q: q - cc, crisp=lambda i, j, k=k: SKY[(k + j) % 5])
		tube(p, "copper_old", [q + (q - cc) * 0.015 for q in dm], 0.028, n=5, tint=1.1)
	torus(p, "copper_old", 0.60, 0.045, cc + V(0, 0, 0.57), seg=24, segr=6, tint=1.1)
	lathe(p, "copper_old", [(0.14, 0.0), (0.16, 0.05), (0.07, 0.10), (0.05, 0.16), (0.13, 0.24), (0.14, 0.32), (0.06, 0.40), (0.05, 0.45), (0.08, 0.50), (0.0, 0.72)], cc + V(0, 0, 1.05), n=14, tint=1.2)
	for x, y, z in ((-2.45, -0.15, zs), (2.45, -0.15, zs), (0, -1.12, zf + 1.24)):
		lathe(p, "copper_old", [(0.09, 0.0), (0.10, 0.05), (0.04, 0.10), (0.09, 0.18), (0.04, 0.26), (0.0, 0.36)], (x, y, z), n=10, tint=1.2)
	# the lean-to: a sloping glass roof, an awning, and a potting bench under it
	lx0, lx1 = -2.75, -1.10
	for k in range(4):
		for j in range(2):
			u0, u1 = lx0 + (lx1 - lx0) * k / 4, lx0 + (lx1 - lx0) * (k + 1) / 4
			f = lambda x, v: V(x, -0.15 - 0.80 * v, zs - 0.12 - 0.30 * v ** 1.6)
			lay(p, "pane_sky", [[f(u0, j / 2), f(u1, j / 2)], [f(u0, (j + 1) / 2), f(u1, (j + 1) / 2)]], smooth=False, out=lambda q: V(0, -0.3, 1), crisp=lambda a, b, k=k, j=j: SKY[(k * 2 + j) % 5])
	for k in range(5):
		x = lx0 + (lx1 - lx0) * k / 4
		tube(p, "copper_old", [V(x, -0.15 - 0.80 * v, zs - 0.10 - 0.30 * v ** 1.6) for v in (0, 0.5, 1)], 0.035, n=5, tint=1.1)
	for x in (lx0, lx1):
		beam(p, (x, -0.95, zd), (x, -0.95, zs - 0.42), 0.12, 0.12, "timber", up=(0, 1, 0))
	awning(p, (lx0 - 0.05, -0.96, zs - 0.42), (lx1 + 0.02, -0.96, zs - 0.42), (0, -0.62, 0), 0.32, 7)
	box(p, "timber", (1.45, 0.50, 0.07), (-1.92, -1.08, zd + 0.62), bevel=0.014)
	for sx in (-1, 1):
		for sy in (-1, 1):
			beam(p, (-1.92 + sx * 0.64, -1.08 + sy * 0.19, zd), (-1.92 + sx * 0.64, -1.08 + sy * 0.19, zd + 0.60), 0.08, 0.08, "timber_dark", up=(0, 1, 0))
	hanging(p, "cloth_skin", lambda u, v: V(-1.95 + 0.42 * u, -1.34 - 0.012, zd + 0.665 - 0.36 * v) if v > 0.0 else V(-1.95 + 0.42 * u, -0.95, zd + 0.665), 8, 6, lambda u, v, q: TEAL if int(v * 6) in (3, 4) else CREAM, out=lambda q: V(0, -1, 0.3))
	for k in range(3):
		pot(p, (-2.50 + 0.30 * k, -0.95, zd + 0.655), 0.10, 0.15, 5, 0.075)
	cw = V(-1.46, -1.10, zd + 0.655)
	lathe(p, "copper_old", [(0.0, 0.0), (0.13, 0.0), (0.14, 0.05), (0.12, 0.20), (0.09, 0.24), (0.0, 0.25)], cw, n=16, tint=1.25)
	tube(p, "copper_old", [cw + V(-0.11, -0.02, 0.06), cw + V(-0.24, -0.04, 0.16), cw + V(-0.31, -0.05, 0.27)], [0.026, 0.020, 0.016], n=6, tint=1.25)
	lathe(p, "copper_old", [(0.0, 0.0), (0.05, 0.0), (0.055, 0.02), (0.018, -0.05)], cw + V(-0.33, -0.06, 0.29), n=10, rot=(0, -40, 0), tint=1.3)
	tube(p, "copper_old", [cw + V(0.10, 0, 0.05), cw + V(0.20, 0, 0.13), cw + V(0.12, 0, 0.27), cw + V(0, 0, 0.29)], 0.014, n=5, tint=1.2)
	for k in range(3):
		lathe(p, "terracotta", [(0.0, 0.0), (0.075, 0.0), (0.105, 0.17), (0.12, 0.17), (0.12, 0.22), (0.095, 0.22), (0.09, 0.19), (0.0, 0.10)], (-2.45 + 0.33 * k, -1.12, zd + 0.01), n=12, tint=rnd(0.9, 1.1))
	# flowers everywhere else
	pot(p, (-0.62, -1.78, zd), 0.26, 0.42, 16, 0.105)
	pot(p, (1.50, -1.30, zd), 0.22, 0.36, 13, 0.10)
	pot(p, (1.95, -0.72, zd), 0.17, 0.28, 9, 0.09)
	pot(p, (-2.72, -1.25, zd), 0.17, 0.26, 8, 0.09)
	flower_box(p, (2.78, -0.55, zd - 0.02), 0.90, 0.32, 0.34, 90, 10)
	for sx, x, y, z in ((-1, -2.62, -0.95, zs - 0.05), (1, 2.52, -0.18, zs + 0.45)):
		tube(p, "brass_old", [V(x, y, z), V(x + sx * 0.30, y - 0.12, z + 0.12), V(x + sx * 0.55, y - 0.22, z + 0.04)], 0.030, n=6)
		tube(p, "teal_enamel", [V(x, y, z - 0.26), V(x + sx * 0.18, y - 0.07, z - 0.14), V(x + sx * 0.36, y - 0.14, z + 0.06)], 0.020, n=5)
		hanging_basket(p, (x + sx * 0.55, y - 0.22, z + 0.04), 1.05)
	# a climber over the glass
	for k in range(9):
		t = k / 8
		q = V(-1.12 + 0.20 * math.sin(k * 1.3), -1.02 + 0.45 * t, zd + 0.5 + 2.2 * t) if k < 5 else V(-0.90 + 0.42 * (k - 5), -0.55 + 0.2 * (k % 2), zf + 0.75 + 0.18 * (k - 5))
		leaves(p, q, 0.24, 0.18, 0.10, 12, 0.16, IVY, "leaf_mangrove", 0.6, 5)
		if k % 2 == 0:
			for m in range(4):
				marigold(p, q + V(rnd(-0.16, 0.16), -0.10, rnd(0.0, 0.14)), 0.09, (0, -0.7, 0.8))
	for k in range(4):
		q = at(5.0 + k * 0.7, 1.2 + 0.5 * k, 0.05)
		leaves(p, q, 0.26, 0.20, 0.10, 12, 0.16, IVY, "leaf_mangrove", 0.5, 5)
		for m in range(3):
			marigold(p, q + V(rnd(-0.18, 0.18), -0.08, rnd(0.02, 0.12)), 0.09, (0, -0.6, 0.8))
	# nets and rope at the far end
	coil(p, (2.72, 0.75, zd + 0.01), 0.24, 3, 0.04)
	sphere(p, "rope", 0.20, (2.70, 1.25, zd + 0.19), seg=10, rings=7, smooth=False)
	# the landing
	for k in range(6):
		box(p, "timber" if k % 3 else "driftwood", (1.05, 0.22, 0.08), (0.0, -2.52 - 0.23 * k, zd - 0.22), bevel=0.012, tint=rnd(0.8, 1.1))
	piles(p, ((-0.62, -2.72), (0.62, -2.72), (-0.62, -3.68), (0.62, -3.68)), zd - 0.24, 0.135, 0.55)
	marker("lamp", (0, -0.7, zf + 0.35), p)
	marker("lamp2", (-1.9, -1.2, zs - 0.6), p)
	build_objects()
	export("greenhouse", ao_dist=0.5)


# ------------------------------------------------------------------ the tackle shop
def wooden_fish(p, c, L):
	"""the sign: a carved golden cod with a white moustache"""
	c = V(c)
	n0 = len(P(p).chunks)
	Skin([(-0.52, 0, 0.02, 0.03, 0.05, 0.05), (-0.36, 0, 0.01, 0.05, 0.10, 0.09), (-0.05, 0, 0.0, 0.085, 0.18, 0.15), (0.22, 0, 0.0, 0.09, 0.17, 0.15), (0.42, 0, 0.0, 0.07, 0.12, 0.11), (0.53, 0, 0.01, 0.03, 0.05, 0.05)], up=(0, 0, 1), fine=50).lay(p, "wood_skin", lambda q, u, a, n: mix((0.42, 0.185, 0.045), (0.66, 0.345, 0.095), 0.5 + 0.5 * math.sin(q.x * 38 + abs(q.z) * 26)), 24, 16, caps=True)
	for s in (-1, 1):
		Fin([(-0.48, 0, s * 0.02), (-0.62, 0, s * 0.13), (-0.74, 0, s * 0.21)], [(-0.50, 0, 0), (-0.62, 0, s * 0.02), (-0.70, 0, s * 0.05)], 0.04, up=(0, -1, 0)).lay(p, "wood_skin", lambda q, u, v, w: mix((0.36, 0.15, 0.035), (0.60, 0.30, 0.08), 0.5 + 0.5 * math.sin(v * 22)), 8, 7)
	Fin([(0.16, 0, 0.15), (0.02, 0, 0.27), (-0.20, 0, 0.27)], [(-0.22, 0, 0.12), (-0.24, 0, 0.16), (-0.27, 0, 0.20)], 0.04, up=(0, -1, 0)).lay(p, "wood_skin", lambda q, u, v, w: mix((0.36, 0.15, 0.035), (0.60, 0.30, 0.08), 0.5 + 0.5 * math.sin(v * 24)), 8, 8)
	Fin([(0.12, -0.08, -0.02), (0.02, -0.12, -0.10), (-0.10, -0.12, -0.16)], [(0.04, -0.08, -0.06), (-0.04, -0.12, -0.14), (-0.12, -0.12, -0.18)], 0.03, up=(0, -1, 0)).lay(p, "wood_skin", lambda q, u, v, w: (0.56, 0.27, 0.07), 6, 5)
	sphere(p, "white", 0.042, (0.36, -0.075, 0.045), seg=10, rings=7)
	sphere(p, "eye_dark", 0.026, (0.365, -0.108, 0.048), seg=8, rings=6)
	for s in (-1, 1):
		pts = [V(0.44, -0.09, -0.035), V(0.44 + s * 0.13, -0.11, -0.095), V(0.44 + s * 0.27, -0.10, -0.075), V(0.44 + s * 0.33, -0.09, 0.0), V(0.44 + s * 0.27, -0.09, 0.03), V(0.44 + s * 0.245, -0.09, -0.01)]
		tube(p, "paint_cream", [V(*q) for q in curve([tuple(q) for q in pts], 14)], [0.030 + 0.030 * math.sin(math.pi * min(1, i / 9)) - 0.0016 * i for i in range(15)], n=8, tint=1.15)
	M = Matrix.Translation(c) @ Matrix.Diagonal((L, L, L, 1))
	for bm, _, _ in P(p).chunks[n0:]:
		bmesh.ops.transform(bm, matrix=M, verts=bm.verts)


def tackleshop():
	reset(1210)
	p = "shop"
	part(p)
	kit.R.seed(33)
	X_SLATE[0] = "slate_blue"
	zd = 1.05
	out = [(-2.55, -1.75), (0.6, -2.15), (2.65, -1.35), (2.65, 1.45), (-2.55, 1.45)]
	deck(p, out, zd, "x")
	tops = piles(p, ((-2.5, -1.7), (-1.0, -1.92), (0.6, -2.1), (2.6, -1.3), (2.6, 0.1), (2.6, 1.4), (-2.5, 1.4), (-2.5, -0.1)), zd, 0.17, 0.62)
	for a, b in ((0, 1), (1, 2), (3, 4), (4, 5)):
		rope_run(p, [tops[a], tops[b]], 0.20, 0.034)
	for a, b in (((-2.5, -1.7), (-1.0, -1.92)), ((-1.0, -1.92), (0.6, -2.1)), ((2.6, -1.3), (2.6, 0.1))):
		for q, r in ((a, b), (b, a)):
			beam(p, (q[0], q[1], 0.15), (q[0] + (r[0] - q[0]) * 0.32, q[1] + (r[1] - q[1]) * 0.32, zd - 0.20), 0.09, 0.09, "timber_dark", up=(0, 0, 1))
	# the hut, gable to the front
	cx, hw, y0, y1 = -0.80, 1.35, -0.55, 1.20
	hz = 1.55
	for sx in (-1, 1):
		board_wall(p, (cx + sx * hw, y0), (cx + sx * hw, y1), zd, zd + hz, "timber", w=0.21)
		for y in (y0, y1):
			beam(p, (cx + sx * hw, y, zd), (cx + sx * hw, y, zd + hz + 0.05), 0.17, 0.17, "timber_dark", up=(0, 1, 0))
			brass_corner(p, (cx + sx * hw, y, zd + hz), (0.25, 0.25, 0.20))
	rz = 3.05
	gable = lambda t: zd + hz + (rz - hz) * (1 - abs(t / (2 * hw) - 0.5) * 2)
	board_wall(p, (cx - hw, y1), (cx + hw, y1), zd, 0, "timber", w=0.21, top=gable)
	board_wall(p, (cx - hw, y0), (cx + hw, y0), zd, 0, "timber", w=0.21, top=gable, holes=((0.22, 2.48, zd + 0.62, zd + 1.42),))
	box(p, "coal", (2 * hw - 0.2, 0.05, 0.95), (cx, y0 + 0.62, zd + 1.02), bevel=0.0)
	def roof():
		gable_roof(p, hw, (y1 - y0) / 2, zd + hz, zd + rz, 0.36, 0.34, rows=7, cols=8)
		for sx in (-1, 1):
			for sy in (-1, 1):
				beam(p, (sx * (hw + 0.38), sy * ((y1 - y0) / 2 + 0.36), zd + hz - 0.42), (0, sy * ((y1 - y0) / 2 + 0.36), zd + rz + 0.04), 0.13, 0.17, "timber", up=(0, 1, 0))
			brass_corner(p, (sx * (hw + 0.36), -(y1 - y0) / 2 - 0.36, zd + hz - 0.40), (0.24, 0.22, 0.22))
	turned(p, Matrix.Translation((cx, (y0 + y1) / 2, 0)), roof)
	beam(p, (cx, y0 - 0.42, zd + rz + 0.12), (cx, y1 + 0.42, zd + rz + 0.12), 0.18, 0.14, "timber_dark")
	brass_corner(p, (cx, y0 - 0.40, zd + rz + 0.10), (0.30, 0.24, 0.30))
	lathe(p, "brass_old", [(0.09, 0.0), (0.11, 0.06), (0.05, 0.12), (0.10, 0.20), (0.10, 0.27), (0.0, 0.40)], (cx, y0 - 0.40, zd + rz + 0.24), n=12, tint=1.1)
	porthole(p, (cx, y0 - 0.07, zd + 2.42), (0, -1, 0), 0.20)
	# the sign
	bd = V(cx + 0.02, y0 - 0.20, zd + 1.93)
	pts = [(-1.12, -0.10), (-1.05, 0.08), (-0.80, 0.13), (-0.55, 0.26), (0, 0.32), (0.55, 0.26), (0.80, 0.13), (1.05, 0.08), (1.12, -0.10), (0.9, -0.20), (-0.9, -0.20)]
	poly_prism(p, "paint_teal", pts, 0.08, bd + V(0, 0.08, 0), rot=(90, 0, 0), bevel=0.015)
	tube(p, "hull_gold", [bd + V(x, -0.0, z) for x, z in pts + pts[:1]], 0.030, n=6, tint=1.15)
	for sx in (-1, 1):
		tube(p, "hull_gold", [bd + V(sx * 0.94, -0.03, -0.05), bd + V(sx * 1.10, -0.03, 0.10), bd + V(sx * 1.26, -0.03, 0.06), bd + V(sx * 1.25, -0.03, -0.06), bd + V(sx * 1.17, -0.03, -0.04)], 0.035, n=6, tint=1.15)
	wooden_fish(p, bd + V(-0.05, -0.12, 0.07), 1.45)
	awning(p, (cx - hw + 0.02, y0 - 0.10, zd + 1.66), (cx + hw - 0.02, y0 - 0.10, zd + 1.66), (0, -0.72, 0), 0.40, 11)
	# the counter and what is on it
	ct = zd + 0.62
	box(p, "timber", (2.62, 0.52, 0.09), (cx, y0 - 0.12, ct), bevel=0.018, tint=1.1)
	board_wall(p, (cx - hw + 0.12, y0 - 0.22), (cx + hw - 0.12, y0 - 0.22), zd, ct - 0.04, "timber", w=0.26)
	for k in range(4):
		beam(p, (cx - 1.12 + 0.75 * k, y0 - 0.30, zd), (cx - 1.12 + 0.75 * k, y0 - 0.30, ct - 0.04), 0.10, 0.07, "timber_dark", up=(0, 1, 0))
	def bowl(x, r, col, n, q):
		lathe(p, "timber", [(0.0, 0.0), (r * 0.6, 0.0), (r, r * 0.55), (r * 0.92, r * 0.55), (r * 0.5, 0.08), (0.0, 0.08)], (x, y0 - 0.20, ct + 0.045), n=14, tint=0.9)
		for k in range(n):
			a, w = k * 2.4, math.sqrt((k + 0.3) / n) * r * 0.70
			sphere(p, col, q * rnd(0.85, 1.15), (x + math.cos(a) * w, y0 - 0.20 + math.sin(a) * w, ct + 0.045 + r * 0.55 + 0.02 * (n - k) / n), seg=7, rings=5)
	bowl(cx - 0.98, 0.20, "stone_dark", 9, 0.070)
	bowl(cx - 0.42, 0.15, "stone_dark", 7, 0.052)
	bowl(cx + 0.08, 0.15, "coat_red", 12, 0.030)
	tx = V(cx + 0.72, y0 - 0.16, ct + 0.045)
	box(p, "timber_red", (0.52, 0.30, 0.13), tx + V(0, 0, 0.065), bevel=0.012)
	box(p, "timber_red", (0.52, 0.05, 0.30), tx + V(0, 0.18, 0.27), (-14, 0, 0), bevel=0.012)
	for k in range(5):
		c = tx + V(-0.18 + 0.09 * k, 0.145, 0.27)
		sphere(p, ("yellow", "teal_enamel", "coat_red", "paint_cream", "yellow")[k], 1.0, c, scale=(0.022, 0.018, 0.055), seg=7, rings=6)
		sphere(p, ("teal_enamel", "yellow")[k % 2], 0.03, tx + V(-0.18 + 0.09 * k, -0.02, 0.14), seg=7, rings=5)
	rl = V(cx - 0.02, y0 + 0.30, zd + 1.24)
	cyl(p, "timber_gold", 0.13, 0.34, rl - V(0.17, 0, 0), n=14, rot=(0, 90, 0))
	for sx in (-1, 1):
		cyl(p, "timber", 0.17, 0.04, rl + V(sx * 0.19 - 0.02, 0, 0), n=16, rot=(0, 90, 0))
	# rods against the wall, a net and a float on the corner
	for k in range(4):
		x = cx - hw - 0.55 + 0.20 * k
		a, b = V(x, y0 - 0.55, zd + 0.10), V(x - 0.10 + 0.02 * k, y0 - 0.12, zd + 1.95)
		tube(p, ("timber_red", "teal_enamel", "timber_gold", "timber_red")[k], [a, a.lerp(b, 0.5) + V(0, -0.04, 0), b], [0.022, 0.016, 0.006], n=6)
		tube(p, "cork", [a, a.lerp(b, 0.14)], 0.032, n=7) if "cork" in kit.PAL else tube(p, "driftwood", [a, a.lerp(b, 0.14)], 0.032, n=7)
		c = a.lerp(b, 0.20) + V(0, -0.06, 0)
		cyl(p, "brass", 0.052, 0.06, c - V(0.03, 0, 0), n=12, rot=(0, 90, 0))
	for z in (0.34, 0.80):
		beam(p, (cx - hw - 0.70, y0 - 0.46 + 0.10 * z, zd + z), (cx - hw + 0.18, y0 - 0.46 + 0.10 * z, zd + z), 0.07, 0.07, "timber")
	for x in (cx - hw - 0.70, cx - hw + 0.18):
		beam(p, (x, y0 - 0.55, zd), (x, y0 - 0.30, zd + 0.90), 0.08, 0.08, "timber", up=(0, 1, 0))
	hk = V(cx - hw - 0.22, y0 + 0.15, zd + 1.50)
	torus(p, "brass", 0.06, 0.016, hk, rot=(90, 0, 30), seg=14, segr=5)
	for k in range(6):
		a = k * math.pi / 3
		rope(p, [hk, hk + V(math.cos(a) * 0.12, math.sin(a) * 0.10, -0.35), hk + V(math.cos(a) * 0.10, math.sin(a) * 0.09, -0.62), hk + V(0, 0, -0.80)], 0.011)
	for z in (-0.28, -0.42, -0.56):
		torus(p, "rope", 0.115, 0.009, hk + V(0, 0, z), seg=12, segr=4)
	fl = V(cx - hw - 0.16, y0 - 0.20, zd + 1.12)
	rope(p, [fl + V(0, 0, 0.42), fl + V(0, 0, 0.2)], 0.014)
	float_ball(p, fl, 0.125, ((0.72, 0.65, 0.50), TEAL))
	tube(p, "timber", [fl - V(0, 0, 0.14), fl - V(0, 0, 0.34)], [0.03, 0.018], n=6)
	# a crab pot, a stool, a barrel, coils
	for k in range(5):
		for j in range(2):
			pass
	cp = V(-2.15, -0.98, zd)
	for k in range(9):
		a = k * math.tau / 9
		tube(p, "wicker" if "wicker" in kit.PAL else "driftwood", [cp + around(0.24, a, 0.0), cp + around(0.26, a, 0.18), cp + around(0.16, a, 0.36), cp + around(0.09, a, 0.40)], 0.018, n=5)
	for r, z in ((0.245, 0.02), (0.265, 0.12), (0.25, 0.22), (0.20, 0.31), (0.09, 0.40)):
		torus(p, "driftwood", r, 0.019, cp + V(0, 0, z), seg=18, segr=5)
	st = V(cx + 0.30, -1.30, zd)
	cyl(p, "teal_fold", 0.19, 0.07, st + V(0, 0, 0.40), n=18, bevel=0.02)
	for k in range(4):
		a = k * math.pi / 2 + 0.78
		tube(p, "timber", [st + around(0.12, a, 0.40), st + around(0.19, a, 0.0)], 0.026, n=6)
	torus(p, "timber", 0.15, 0.016, st + V(0, 0, 0.17), seg=14, segr=5)
	barrel_on(p, V(1.02, -0.62, zd + 0.01), 0.85)
	coil(p, (1.32, -1.30, zd + 0.01), 0.22, 3, 0.038)
	for x, y in ((1.90, -1.35), (2.05, -0.25)):
		lathe(p, "brass_old", [(0.15, 0.0), (0.15, 0.04), (0.08, 0.08), (0.085, 0.20), (0.15, 0.24), (0.15, 0.30), (0.0, 0.33)], (x, y, zd), n=14, tint=1.1)
	# the jib, with a float and a hook on the line
	jb = V(1.72, 0.45, zd)
	beam(p, jb, jb + V(0, 0, 2.30), 0.22, 0.22, "timber", up=(0, 1, 0))
	brass_corner(p, jb + V(0, 0, 0.55), (0.30, 0.30, 0.16))
	brass_corner(p, jb + V(0, 0, 2.18), (0.32, 0.32, 0.30))
	tip = jb + V(1.45, -0.25, 2.48)
	beam(p, jb + V(-0.12, 0.02, 2.22), tip, 0.17, 0.18, "timber")
	beam(p, jb + V(0.05, 0, 1.35), jb + V(0.85, -0.15, 2.28), 0.11, 0.11, "timber", up=(0, 1, 0))
	brass_corner(p, tip, (0.24, 0.24, 0.24))
	cyl(p, "brass_old", 0.17, 0.10, jb + V(-0.02, -0.12, 2.20), n=18, rot=(90, 0, 0), bevel=0.01)
	cyl(p, "rope", 0.15, 0.26, jb + V(-0.13, -0.18, 1.16), n=14, rot=(0, 90, 0))
	for sx in (-1, 1):
		cyl(p, "brass_old", 0.20, 0.03, jb + V(sx * 0.15 - 0.01, -0.18, 1.16), n=16, rot=(0, 90, 0))
	rope(p, sag(jb + V(0.02, -0.28, 1.25), tip - V(0.04, 0, 0.12), 0.35, 9), 0.016)
	part("line", p, tip - V(0, 0, 0.10))
	rope("line", [tip - V(0, 0, 0.10), tip - V(0, 0, 0.95)], 0.012)
	chain("line", [tip - V(0, 0, 0.08), tip - V(0, 0, 0.24)], 0.045, 0.014, "brass_old")
	float_ball("line", tip - V(0, 0, 0.72), 0.085, ((0.72, 0.65, 0.50), (0.46, 0.06, 0.04)))
	tube("line", "iron", [tip - V(0, 0, 0.92), tip - V(0, 0, 1.10), tip + V(0.06, 0, -1.19), tip + V(0.13, 0, -1.12), tip + V(0.13, 0, -1.04)], 0.013, n=5)
	# greenery on the roof and down one side, steps to the water
	ivy(p, (cx - 0.55, y0 + 0.15, zd + 2.62), 0.25, 0.55, 30, 0.17, (-0.6, -0.5, 1))
	for k in range(8):
		q = V(cx - 0.55 + rnd(-0.45, 0.45), y0 + 0.10 + rnd(-0.2, 0.3), zd + 2.78 + rnd(-0.12, 0.12))
		for m in range(5):
			sphere(p, "white", 1.0, q + V(math.cos(m * 1.257) * 0.04, math.sin(m * 1.257) * 0.04, 0), scale=(0.034, 0.034, 0.012), seg=6, rings=4)
		sphere(p, "yellow", 0.018, q + V(0, 0, 0.012), seg=6, rings=4)
	leaves(p, (-2.35, -0.45, zd + 0.10), 0.30, 0.34, 0.30, 30, 0.18, IVY, "leaf_mangrove", 0.4, 5)
	for k in range(3):
		box(p, "timber", (0.98, 0.32, 0.09), (2.10, -1.72 - 0.33 * k, zd - 0.24 - 0.20 * k), (0, 0, 8), bevel=0.014, tint=rnd(0.85, 1.1))
	piles(p, ((1.62, -2.45), (2.62, -2.30)), zd - 0.55, 0.13, 0.48)
	lantern_big(p, V(cx - hw + 0.10, y0 - 0.92, zd + 1.32), 1.0)
	marker("lamp", (cx - hw + 0.10, y0 - 1.0, zd + 1.05), p)
	marker("lamp2", (cx, y0 - 0.1, zd + 1.25), p)
	build_objects()
	anims({"idle": (70, {"line": lambda ph: (None, (S(ph, 4), S(ph, 6, 0.2), 0), None)})}, n=12)
	export("tackleshop", ao_dist=0.45)


# ------------------------------------------------------------------ the diving platform
def bell_body(p, c, s=1.0):
	"""the great copper bell itself, hung by the ring on its crown; c = the middle of it"""
	c = V(c)
	n0 = len(P(p).chunks)
	cop = lambda q: mix(mix((0.34, 0.150, 0.060), (0.56, 0.285, 0.115), 0.5 + fbm(q, 2.2) * 1.4), (0.110, 0.250, 0.225), step(0.16, 0.40, fbm(q, 1.7, 6)) * 0.75)
	pr = curve([(0.42, -0.86), (0.74, -0.74), (0.93, -0.38), (0.96, 0.0), (0.86, 0.38), (0.60, 0.68), (0.32, 0.82), (0.30, 0.90)], 24)
	g = [[V(math.cos(j * math.tau / 32) * r, math.sin(j * math.tau / 32) * r, z) for j in range(32)] for r, z in pr]
	lay(p, "hull_copper", g, [[cop(q) for q in r_] for r_ in g], wrap=True, out=lambda q: q - V(0, 0, 0))
	for z, r, w in ((0.56, 0.74, 0.040), (-0.60, 0.86, 0.045), (0.02, 0.965, 0.026)):
		torus(p, "brass_old", r, w, (0, 0, z), seg=36, segr=6, tint=1.05)
	for k in range(8):
		a = k * math.pi / 4 + 0.39
		pts = [V(math.cos(a) * r * 1.015, math.sin(a) * r * 1.015, z) for r, z in pr[2:22:2]]
		slab(p, "brass_old", pts, [V(q.x, q.y, q.z * 0.8) for q in pts], 0.085, 0.03, 0.0, 1.0)
		for q in pts[::2]:
			sphere(p, "brass", 0.020, q * 1.022, seg=6, rings=4)
	for k in range(4):
		a = k * math.pi / 2 - math.pi / 2
		n = V(math.cos(a), math.sin(a), 0.04).normalized()
		q = n * 0.945
		rt = rot_to(n)
		cyl(p, "dark_glass", 0.265, 0.03, q, n=22, rot=rt)
		torus(p, "brass_old", 0.300, 0.062, q + n * 0.03, rot=rt, seg=28, segr=7, tint=1.15)
		s_ = n.cross(V(0, 0, 1)).normalized()
		u_ = s_.cross(n)
		for m in range(8):
			b = m * math.pi / 4 + 0.39
			sphere(p, "brass", 0.026, q + n * 0.09 + (s_ * math.cos(b) + u_ * math.sin(b)) * 0.300, seg=7, rings=5)
		for m in (-1, 0, 1):
			tube(p, "brass_old", [q + n * 0.05 + s_ * 0.10 * m - u_ * 0.25, q + n * 0.09 + s_ * 0.10 * m, q + n * 0.05 + s_ * 0.10 * m + u_ * 0.25], 0.012, n=4)
			tube(p, "brass_old", [q + n * 0.05 + u_ * 0.10 * m - s_ * 0.25, q + n * 0.09 + u_ * 0.10 * m, q + n * 0.05 + u_ * 0.10 * m + s_ * 0.25], 0.012, n=4)
		sphere(p, "glint", 0.05, q + n * 0.030 + s_ * 0.09 + u_ * 0.11, scale=(1, 1, 1), seg=8, rings=5) if False else None
	torus(p, "brass_old", 0.66, 0.030, (0, 0, -0.80), seg=30, segr=6, tint=1.1)
	for k in range(10):
		a = k * math.tau / 10
		tube(p, "brass_old", [V(math.cos(a) * 0.72, math.sin(a) * 0.72, -0.70), V(math.cos(a) * 0.52, math.sin(a) * 0.52, -0.98)], 0.022, n=5)
	torus(p, "brass_old", 0.52, 0.045, (0, 0, -0.98), seg=26, segr=6, tint=1.05)
	lathe(p, "brass_old", [(0.32, 0.86), (0.36, 0.90), (0.36, 0.98), (0.20, 1.03), (0.12, 1.06), (0.0, 1.06)], (0, 0, 0), n=18, smooth=False, tint=1.1)
	torus(p, "brass", 0.11, 0.035, (0, 0, 1.15), rot=(90, 0, 0), seg=18, segr=7)
	M = Matrix.Translation(c) @ Matrix.Diagonal((s, s, s, 1))
	for bm, _, _ in P(p).chunks[n0:]:
		bmesh.ops.transform(bm, matrix=M, verts=bm.verts)


def divingrig():
	reset(1220)
	p = "rig"
	part(p)
	kit.R.seed(44)
	zd = 0.95
	W, D_ = 2.45, 2.15
	out = [(-W, -D_), (W, -D_), (W, D_), (-W, D_)]
	hole = (0.05, -0.55, 1.10)
	deck(p, out, zd, "x", mat=("timber_red", "timber", "timber_red"), hole=hole, w=0.24)
	for i in range(4):
		a, b = V(*out[i], zd + 0.02), V(*out[(i + 1) % 4], zd + 0.02)
		beam(p, a, b, 0.20, 0.12, "timber")
		d = (b - a).normalized()
		n = V(d.y, -d.x, 0)
		slab(p, "teal_enamel", [a + n * 0.11 - V(0, 0, 0.16), b + n * 0.11 - V(0, 0, 0.16)], n, 0.16, 0.03, 0.0)
	# the moon pool: brass and teal round it, and a wall going down to the water
	for r, w, m, z in ((1.12, 0.065, "brass_old", 0.05), (1.40, 0.050, "brass_old", 0.05)):
		torus(p, m, r, w, (hole[0], hole[1], zd + z), seg=44, segr=6, tint=1.1)
	for k in range(24):
		a0, a1 = k * math.tau / 24, (k + 1) * math.tau / 24
		pts = [(math.cos(a) * r, math.sin(a) * r) for r, a in ((1.40, a0), (1.40, a1), (1.12, a1), (1.12, a0))]
		poly_prism(p, "teal_enamel" if k % 3 else "brass_old", pts, 0.07, (hole[0], hole[1], zd - 0.005), bevel=0.008, tint=rnd(0.9, 1.1))
	g = [[V(hole[0] + math.cos(j * math.tau / 28) * 1.10, hole[1] + math.sin(j * math.tau / 28) * 1.10, z) for j in range(28)] for z in (zd, 0.4, -0.5)]
	lay(p, "hull_dark", g, wrap=True, smooth=False, out=lambda q: V(hole[0] - q.x, hole[1] - q.y, 0), crisp=lambda i, j: tuple(x * rnd(0.7, 1.2) for x in (0.12, 0.075, 0.05)))
	at = [(-W, -D_), (-0.75, -D_), (0.75, -D_), (W, -D_), (W, -0.7), (W, 0.75), (W, D_), (0.4, D_), (-W, D_), (-W, 0.6), (-W, -0.8)]
	tops = piles(p, at, zd, 0.165, 0.66)
	for a, b in ((0, 1), (2, 3), (3, 4), (4, 5), (5, 6), (9, 10), (10, 0)):
		rope_run(p, [tops[a], tops[b]], 0.18, 0.034)
	# the crane
	cb = V(-1.70, 1.10, zd)
	for sx in (-1, 1):
		beam(p, cb + V(sx * 0.46, 0.30 * sx, 0), cb + V(sx * 0.14, 0.08 * sx, 2.35), 0.24, 0.24, "timber_red", up=(0, 1, 0))
		brass_corner(p, cb + V(sx * 0.45, 0.29 * sx, 0.16), (0.36, 0.36, 0.30))
	for z, w in ((0.75, 0.42), (1.45, 0.32)):
		beam(p, cb + V(-w, -0.26, z), cb + V(w, 0.26, z), 0.14, 0.16, "timber")
	beam(p, cb + V(0, 0, 0.0), cb + V(0, 0, 2.95), 0.30, 0.30, "timber_red", up=(0, 1, 0))
	brass_corner(p, cb + V(0, 0, 1.95), (0.52, 0.52, 0.24))
	brass_corner(p, cb + V(0, 0, 2.86), (0.44, 0.44, 0.34))
	tip = V(hole[0], hole[1], zd + 3.62)
	d = (tip - (cb + V(0, 0, 2.62)))
	beam(p, cb + V(0, 0, 2.62) - d * 0.10, tip, 0.27, 0.29, "timber_red")
	beam(p, cb + V(0, 0, 1.30), cb + V(0, 0, 2.62) + d * 0.48, 0.17, 0.18, "timber_red", up=(0, 0, 1))
	yaw = math.degrees(math.atan2(d.y, d.x))
	brass_corner(p, cb + V(0, 0, 2.62) + d * 0.93, (0.40, 0.42, 0.40), yaw)
	brass_corner(p, cb + V(0, 0, 2.62) + d * 0.50, (0.26, 0.36, 0.38), yaw)
	s_ = V(-d.y, d.x, 0).normalized()
	cyl(p, "brass_old", 0.30, 0.16, tip + V(0, 0, 0.05) - s_ * 0.08, n=22, rot=rot_to(s_), bevel=0.02)
	cyl(p, "brass", 0.12, 0.26, tip + V(0, 0, 0.05) - s_ * 0.13, n=14, rot=rot_to(s_))
	coil_at = cb + V(-0.02, -0.24, 1.10)
	for k in range(5):
		torus(p, "rope", 0.22 - 0.012 * k, 0.028, coil_at + V(0, -0.02 * k, -0.10), rot=(90 + 4 * k, 0, 10 * k), seg=18, segr=5, scale=None) if False else torus(p, "rope", 0.22 - 0.012 * k, 0.028, coil_at + V(0, -0.02 * k, -0.10), rot=(90 + 4 * k, 0, 10 * k), seg=18, segr=5)
	# the bell, hanging over the pool
	part("bell", p, tip)
	bc = V(hole[0], hole[1], zd + 1.70)
	chain("bell", [tip - V(0, 0, 0.18), bc + V(0, 0, 1.18)], 0.085, 0.028, "brass_old")
	bell_body("bell", bc, 0.98)
	# the winch
	wc = V(1.55, 0.62, zd)
	for sx in (-1, 1):
		beam(p, wc + V(sx * 0.42, -0.25, 0), wc + V(sx * 0.42, 0, 0.52), 0.11, 0.11, "timber", up=(1, 0, 0))
		beam(p, wc + V(sx * 0.42, 0.25, 0), wc + V(sx * 0.42, 0, 0.52), 0.11, 0.11, "timber", up=(1, 0, 0))
		gear(p, wc + V(sx * 0.34, 0, 0.54), 0.31, 0.06, 16, "brass_old", (0, 90, 0))
	cyl(p, "rope", 0.21, 0.60, wc + V(-0.30, 0, 0.54), n=16, rot=(0, 90, 0))
	for k in range(8):
		torus(p, "rope", 0.215, 0.036, wc + V(-0.26 + 0.075 * k, 0, 0.54), rot=(0, 90, 0), seg=18, segr=5, tint=rnd(0.85, 1.1))
	tube(p, "brass_old", [wc + V(0.44, 0, 0.54), wc + V(0.62, 0, 0.54), wc + V(0.62, -0.18, 0.74), wc + V(0.76, -0.18, 0.74)], 0.026, n=6)
	box(p, "timber_dark", (1.10, 0.62, 0.08), wc + V(0, 0, 0.03), bevel=0.015)
	rope(p, [wc + V(0, 0.05, 0.74), cb + V(0.2, 0.0, 2.95), tip + V(0, 0, 0.34)], 0.026)
	# a chest under a painted awning, a mast with streamers, a lifebuoy
	ch = V(0.55, 1.62, zd)
	box(p, "timber", (0.85, 0.48, 0.42), ch + V(0, 0, 0.22), bevel=0.03)
	box(p, "timber_red", (0.90, 0.52, 0.14), ch + V(0, 0, 0.50), bevel=0.04)
	for x in (-0.30, 0.30):
		box(p, "brass_old", (0.08, 0.56, 0.60), ch + V(x, 0, 0.29), bevel=0.012)
	box(p, "brass", (0.12, 0.05, 0.16), ch + V(0, -0.27, 0.40), bevel=0.012)
	ps = [V(-0.20, 1.20, 0), V(1.40, 1.20, 0), V(1.40, 2.05, 0), V(-0.20, 2.05, 0)]
	for q, h in zip(ps, (1.20, 1.20, 1.55, 1.55)):
		beam(p, V(q.x, q.y, zd), V(q.x, q.y, zd + h), 0.09, 0.09, "timber", up=(0, 1, 0))
		brass_corner(p, (q.x, q.y, zd + h), (0.15, 0.15, 0.10))
	aw = lambda u, v: V(-0.30 + 1.80 * u, 2.12 - 1.05 * v, zd + 1.58 - 0.38 * v - 0.12 * math.sin(math.pi * u) * math.sin(math.pi * v))
	hanging(p, "cloth_skin", aw, 14, 10, lambda u, v, q: TEAL if v < 0.10 or v > 0.90 or u < 0.06 or u > 0.94 else CREAM, out=lambda q: V(0, -0.35, 1))
	w_ = [(0.24, 0.60), (0.36, 0.52), (0.47, 0.36), (0.58, 0.32), (0.66, 0.42), (0.63, 0.54), (0.55, 0.54), (0.55, 0.47)]
	tube(p, "teal_fold", [aw(u, v) + V(0, -0.02, 0.05) for u, v in [(q[0], q[1]) for q in curve([(a, b, 0) for a, b in w_], 18)]], [0.075 - 0.0028 * i for i in range(19)], n=6)
	mt = V(1.95, 1.62, zd)
	lathe(p, "copper_old", [(0.11, 0.0), (0.12, 0.10), (0.075, 0.16), (0.065, 0.9), (0.09, 0.95), (0.055, 1.02), (0.050, 1.7), (0.075, 1.74), (0.045, 1.80), (0.040, 2.95), (0.075, 3.0), (0.05, 3.06), (0.08, 3.16), (0.0, 3.36)], mt, n=12, tint=1.15)
	flags = []
	for k, (z, L, dz) in enumerate(((2.85, 1.5, -0.10), (2.40, 1.75, -0.20), (1.95, 0.85, -0.35))):
		nm = "flag%d" % k
		part(nm, p, mt + V(0, 0, z))
		streamer(nm, mt + V(0.03, 0, z), (1.0, -0.15, dz), L, 0.24, ((0.36, 0.035, 0.035), (0.62, 0.085, 0.065)), 13, 0.10, k * 1.3, "cloth_skin", (0, 0.15, 1), True, 0.05)
		flags.append(nm)
	rope(p, sag(mt + V(0, 0, 2.6), V(1.40, 2.05, zd + 1.5), 0.25, 7), 0.018)
	lb = V(1.55, -D_ - 0.13, zd + 0.02)
	for k in range(4):
		pts = [lb + V(math.cos(a) * 0.23, 0, math.sin(a) * 0.23) for a in [k * math.pi / 2 + i * math.pi / 8 for i in range(5)]]
		tube(p, "coat_red" if k % 2 else "paint_cream", pts, 0.075, n=9, tint=1.3 if k % 2 else 1.0)
	rope(p, [lb + V(math.cos(t) * 0.32, -0.02, math.sin(t) * 0.32) for t in [i * math.tau / 16 for i in range(17)]], 0.016)
	coil(p, (1.15, -1.48, zd + 0.01), 0.28, 3, 0.042)
	coil(p, (-1.75, -0.35, zd + 0.01), 0.22, 3, 0.038)
	# the landing
	for k in range(6):
		box(p, "timber" if k % 3 else "driftwood", (1.15, 0.23, 0.08), (0.0, -D_ - 0.26 - 0.24 * k, zd - 0.24), bevel=0.012, tint=rnd(0.8, 1.1))
	piles(p, ((-0.68, -D_ - 0.45), (0.68, -D_ - 0.45), (-0.68, -D_ - 1.45), (0.68, -D_ - 1.45)), zd - 0.26, 0.135, 0.52)
	lantern_big(p, V(-1.70, 0.62, zd + 2.55), 1.15)
	tube(p, "brass_old", [cb + V(0, -0.15, 2.55), cb + V(0, -0.38, 2.66), cb + V(0, -0.48, 2.58)], 0.026, n=6)
	marker("lamp", (-1.70, 0.50, zd + 2.2), p)
	marker("lamp2", (hole[0], hole[1] - 1.1, zd + 1.7), p)
	build_objects()
	mv = {"bell": lambda ph: ((0, 0, S(ph, 0.05)), (S(ph, 1.6, 0.2), S(ph, 2.0), 0), None)}
	for k, nm in enumerate(flags):
		mv[nm] = lambda ph, k=k: (None, (0, S(ph * 2, 3, k * 0.3), S(ph * 2, 10, k * 0.2)), None)
	anims({"idle": (80, mv)}, n=14)
	export("divingrig", ao_dist=0.45)


def copper_bell():
	"""the same bell by itself, for the bottom of the sea: it stands on its foot ring, with the chain going up"""
	reset(1221)
	part("bell")
	bell_body("bell", (0, 0, 1.02), 1.0)
	chain("bell", [V(0, 0, 2.14), V(0, 0, 3.3)], 0.10, 0.032, "brass_old")
	for k in range(3):
		a = k * math.tau / 3 + 0.5
		beam("bell", around(0.46, a, 0.06), around(0.80, a, -0.02), 0.10, 0.08, "brass_old")
	rope("bell", [V(0.35, -0.1, 1.9), V(0.6, -0.2, 2.4), V(0.3, 0, 3.3)], 0.030)
	marker("lamp", (0, -0.9, 1.0), "bell")
	build_objects()
	export("copper_bell", ao_dist=0.35)


# ------------------------------------------------------------------ the lens maker's workshop
def crag(p, pts, h, n, seed=0):
	"""broken columns of dark rock round an outline"""
	kit.R.seed(seed)
	L = sum((V(*a, 0) - V(*b, 0)).length for a, b in zip(pts, pts[1:] + pts[:1]))
	for ring in range(3):
		for i in range(n):
			d = (i + 0.5 * (ring % 2)) / n * L
			for a, b in zip(pts, pts[1:] + pts[:1]):
				l = (V(*a, 0) - V(*b, 0)).length
				if d <= l:
					break
				d -= l
			q = V(*a, 0).lerp(V(*b, 0), d / l)
			o = V(b[1] - a[1], a[0] - b[0], 0).normalized()
			q += o * (0.02 + 0.40 * ring + rnd(-0.10, 0.14))
			top = h * (0.99 - 0.33 * ring) * rnd(0.86, 1.02) if ring else h * rnd(0.93, 1.0)
			r = rnd(0.32, 0.50) * (1.0 - 0.08 * ring)
			m = 5 + (i + ring) % 2
			ph = rnd(0, 6)
			tl = V(rnd(-0.08, 0.08), rnd(-0.08, 0.08), 0) + o * 0.10
			rows = []
			for z, k in ((-1.2, 1.16), (0.15, 1.06), (top - 0.14, 0.98), (top, 0.80)):
				rows.append([q - tl * (z / max(0.3, top)) + V(math.cos(ph + j * math.tau / m) * r * k, math.sin(ph + j * math.tau / m) * r * k, z + (0.10 * math.sin(ph + j * 1.7) if z > 0.2 else 0)) for j in range(m)])
			g_ = rnd(0.78, 1.15)
			lay(p, "rock_skin", rows, wrap=True, caps=True, smooth=False, out=lambda w, q=q, top=top: V(w.x - q.x, w.y - q.y, (w.z - top * 0.6) * 0.3), crisp=lambda a_, b_, g_=g_: tuple(x * g_ * (1.35 if a_ == 2 else (0.95 + 0.13 * math.sin(b_ * 2.1 + g_ * 9))) for x in (0.155, 0.160, 0.182)))
			if rnd(0, 1) < 0.55 and top > 0.25:
				leaves(p, q + V(0, 0, top + 0.01), r * 0.85, r * 0.85, 0.07, 9, 0.15, [(0.25, 0.27, 0.045), (0.33, 0.36, 0.06), (0.17, 0.20, 0.035)], "leaf_mangrove", 0.3, 5)


def fresnel(p, c, n, r, tilt=0.0):
	"""a great ringed lens in a brass hoop, facing n"""
	c, n = V(c), V(n).normalized()
	s = V(0, 0, 1).cross(n).normalized()
	u = n.cross(s)
	N = 40
	rows = []
	cols = []
	for k in range(9):
		r0 = r * (k + 0.05) / 9.0
		r1 = r * (k + 0.95) / 9.0
		for rr, lift, c_ in ((r0, 0.075, 1), (r1, 0.012, 0)):
			rows.append([c + (s * math.cos(j * math.tau / N) + u * math.sin(j * math.tau / N)) * rr + n * (lift + 0.10 * (1 - (rr / r) ** 2)) for j in range(N)])
			cols.append([mix(mix((0.10, 0.36, 0.34), (0.46, 0.76, 0.70), max(0.0, math.cos(j * math.tau / N * 2 + 0.8)) ** 2), (0.80, 0.94, 0.88), 0.35 * c_ * max(0.0, math.cos(j * math.tau / N - 2.0)) ** 3) for j in range(N)])
	lay(p, "glass_lens", rows, cols, wrap=True, caps=True, out=lambda q: n)
	back = [[c + (s * math.cos(j * math.tau / N) + u * math.sin(j * math.tau / N)) * rr - n * 0.05 for j in range(N)] for rr in (r, r * 0.5, 0.01)]
	lay(p, "glass_lens", back, [[(0.12, 0.36, 0.33)] * N] * 3, wrap=True, out=lambda q: -n)
	torus(p, "brass_old", r * 1.05, r * 0.065, c, rot=rot_to(n), seg=44, segr=7, tint=1.1)
	for k in range(6):
		a = k * math.pi / 3
		o = s * math.cos(a) + u * math.sin(a)
		box(p, "brass_old", (0.13, 0.13, 0.13), c + o * r * 1.08, bevel=0.02, tint=1.15)


def lensworks():
	reset(1230)
	p = "works"
	part(p)
	kit.R.seed(55)
	X_SLATE[0] = "slate_blue"
	pieces5.X = None
	zg = 1.35
	rim = [(-2.95, -0.95), (-2.05, -1.85), (0.0, -2.05), (2.35, -1.85), (3.05, -0.8), (2.95, 1.35), (1.6, 2.0), (-1.7, 2.0), (-2.95, 1.2)]
	crag(p, rim, zg, 30, 5)
	# paving over the top, a wall with steps in front
	poly_prism(p, "stone_dark", rim, 0.5, (0, 0, zg - 0.56))
	for i in range(13):
		for j in range(9):
			x, y = -2.9 + 0.48 * i + 0.24 * (j % 2), -1.85 + 0.46 * j
			ins = all((b[0] - a[0]) * (y - a[1]) - (b[1] - a[1]) * (x - a[0]) > 0.10 for a, b in zip(rim, rim[1:] + rim[:1]))
			if ins:
				box(p, "stone_pale" if (i + j) % 3 else "stone", (0.455, 0.435, 0.10), (x, y, zg - 0.02 + rnd(-0.01, 0.01)), (0, 0, rnd(-1.5, 1.5)), bevel=0.03, tint=rnd(0.80, 1.05))
	for sx in (-1, 1):
		for k in range(4):
			for j in range(3):
				box(p, "stone", (0.42, 0.34, 0.40), (sx * (0.95 + 0.43 * k) + 0.2, -2.03 + 0.03 * (j % 2), zg - 0.24 - 0.41 * j), (0, 0, rnd(-3, 3)), bevel=0.045, tint=rnd(0.78, 1.05))
	for k in range(5):
		for j in range(3):
			box(p, "stone_pale", (0.46, 0.34, 0.24), (0.2 + (j - 1) * 0.47, -2.05 - 0.29 * k, zg - 0.12 - 0.20 * k), (0, 0, rnd(-1.5, 1.5)), bevel=0.035, tint=rnd(0.80, 1.05))
	for k in range(5):
		box(p, "timber" if k % 3 else "driftwood", (1.20, 0.24, 0.08), (0.2, -3.42 - 0.25 * k, 0.42), bevel=0.012, tint=rnd(0.8, 1.1))
	piles(p, ((-0.50, -3.45), (0.90, -3.45), (-0.50, -4.40), (0.90, -4.40)), 0.40, 0.14, 0.52)
	# the hall: open to the front, a timber frame, slates with moss on them
	z0 = zg + 0.03
	hx0, hx1, hy0, hy1, hh, rz = -1.45, 1.05, -0.35, 1.45, 2.05, 3.35
	cx, hw, cy, hd = (hx0 + hx1) / 2, (hx1 - hx0) / 2, (hy0 + hy1) / 2, (hy1 - hy0) / 2
	for x in (hx0, hx1):
		for y in (hy0, hy1):
			beam(p, (x, y, z0), (x, y, z0 + hh), 0.21, 0.21, "timber", up=(0, 1, 0))
			brass_corner(p, (x, y, z0 + hh - 0.06), (0.29, 0.29, 0.22))
			box(p, "stone", (0.36, 0.36, 0.24), (x, y, z0 + 0.08), bevel=0.04)
	gable = lambda t: z0 + hh + (rz - hh) * (1 - abs(t / (2 * hw) - 0.5) * 2)
	board_wall(p, (hx0, hy1), (hx1, hy1), z0, 0, "timber", w=0.24, top=gable)
	board_wall(p, (hx0, hy0 + 0.15), (hx0, hy1), z0, z0 + hh, "timber", w=0.24)
	kit.stone_wall(p, (hx1, hy0 + 0.5), (hx1, hy1), z0, z0 + hh * 0.98, "stone", 0.27, 0.40, 0.24) if False else board_wall(p, (hx1, hy0 + 0.35), (hx1, hy1), z0, z0 + hh, "timber", w=0.24)
	for w_ in (0.0,):
		beam(p, (hx0 - 0.1, hy0, z0 + hh), (hx1 + 0.1, hy0, z0 + hh), 0.21, 0.22, "timber")
		beam(p, (cx, hy0, z0 + hh), (cx, hy0, z0 + rz), 0.16, 0.16, "timber", up=(0, 1, 0))
		for sx in (-1, 1):
			beam(p, (cx + sx * 0.72, hy0, z0 + hh), (cx, hy0, z0 + hh + 0.85), 0.13, 0.13, "timber", up=(0, 1, 0))
			tube(p, "timber", [V(cx + sx * hw * 0.95, hy0, z0 + hh - 0.62), V(cx + sx * hw * 0.72, hy0, z0 + hh - 0.24), V(cx + sx * hw * 0.42, hy0, z0 + hh - 0.08)], 0.075, n=6)
	def roof():
		gable_roof(p, hw, hd, z0 + hh, z0 + rz, 0.42, 0.42, rows=7, cols=8)
		for sx in (-1, 1):
			beam(p, (sx * (hw + 0.45), -hd - 0.44, z0 + hh - 0.44), (0, -hd - 0.44, z0 + rz + 0.05), 0.15, 0.20, "timber", up=(0, 1, 0))
			brass_corner(p, (sx * (hw + 0.42), -hd - 0.44, z0 + hh - 0.42), (0.26, 0.26, 0.26))
	turned(p, Matrix.Translation((cx, cy, 0)), roof)
	beam(p, (cx, hy0 - 0.50, z0 + rz + 0.13), (cx, hy1 + 0.45, z0 + rz + 0.13), 0.19, 0.15, "timber_dark")
	brass_corner(p, (cx, hy0 - 0.46, z0 + rz + 0.10), (0.34, 0.26, 0.32))
	hub = V(cx, hy0 - 0.13, z0 + hh + 0.55)
	torus(p, "timber_gold", 0.25, 0.035, hub, rot=(90, 0, 0), seg=24, segr=6)
	torus(p, "timber_gold", 0.12, 0.025, hub, rot=(90, 0, 0), seg=16, segr=5)
	for k in range(8):
		a = k * math.pi / 4
		tube(p, "timber_gold", [hub, hub + V(math.cos(a) * 0.34, 0, math.sin(a) * 0.34)], 0.018, n=5)
	sphere(p, "brass", 0.05, hub - V(0, 0.03, 0), seg=8, rings=6)
	# the lens on its stand
	lc = V(cx + 0.18, hy0 + 0.30, z0 + 1.14)
	part("lens", p, lc)
	fresnel("lens", lc, (0.10, -1, 0.06), 0.72)
	for sx in (-1, 1):
		pts = [V(lc.x + sx * 0.34, lc.y, z0 + 0.20), V(lc.x + sx * 0.72, lc.y, z0 + 0.52), V(lc.x + sx * 0.90, lc.y, z0 + 1.14), V(lc.x + sx * 0.88, lc.y, z0 + 1.45)]
		tube(p, "timber", [V(*q) for q in curve([tuple(q) for q in pts], 10)], 0.070, n=7)
		cyl(p, "brass", 0.085, 0.16, V(lc.x + sx * 0.90 - 0.08, lc.y, z0 + 1.14), n=12, rot=(0, 90, 0))
		box(p, "brass_old", (0.16, 0.16, 0.14), (lc.x + sx * 0.88, lc.y, z0 + 1.48), bevel=0.02)
	lathe(p, "timber", [(0.0, 0.0), (0.72, 0.0), (0.74, 0.03), (0.74, 0.10), (0.60, 0.13), (0.56, 0.20), (0.0, 0.21)], (lc.x, lc.y, z0), n=26, smooth=False)
	torus(p, "brass_old", 0.735, 0.030, (lc.x, lc.y, z0 + 0.06), seg=36, segr=5, tint=1.1)
	# the grinding wheel
	gc = V(hx0 + 0.32, hy0 - 0.42, z0 + 0.74)
	part("stone", p, gc)
	cyl("stone", "stone_dark", 0.55, 0.16, gc - V(0, 0.08, 0), n=30, rot=(-90, 0, 0), bevel=0.02)
	torus("stone", "rust", 0.55, 0.030, gc, rot=(90, 0, 0), seg=34, segr=5)
	for k in range(6):
		a = k * math.pi / 3
		tube("stone", "timber", [gc + V(0, -0.10, 0), gc + V(math.cos(a) * 0.48, -0.10, math.sin(a) * 0.48)], 0.038, n=6)
	sphere("stone", "brass", 0.075, gc - V(0, 0.13, 0), seg=10, rings=7)
	for sy in (-0.18, 0.18):
		for sx in (-1, 1):
			beam(p, gc + V(sx * 0.42, sy, -0.74), gc + V(0, sy, 0.05), 0.09, 0.09, "timber", up=(0, 1, 0))
	tube(p, "brass_old", [gc + V(0, 0.2, 0), V(lc.x - 0.95, lc.y, z0 + 1.14)], 0.035, n=7)
	slab(p, "timber", [gc + V(0.35, -0.02, -0.70), gc + V(0.72, -0.32, -0.66), gc + V(0.98, -0.50, -0.70)], (0, 0, 1), 0.30, 0.04)
	# the little stone wing with its window, and the chimney
	wx0, wx1, wy0, wy1 = -2.55, hx0 - 0.08, -0.05, 1.35
	for a, b in (((wx0, wy0), (wx1, wy0)), ((wx0, wy1), (wx0, wy0))):
		n = 4
		for j in range(6):
			L = (V(*b) - V(*a)).length
			m = int(round(L / 0.34))
			for i in range(m + (j % 2)):
				t = min(1.0, max(0.0, (i + 0.5 - 0.5 * (j % 2)) / m))
				x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
				if a[1] == b[1] and abs(x - (wx0 + wx1) / 2) < 0.20 and 0.55 < 0.13 + 0.28 * j < 1.32:
					continue
				box(p, ("stone", "stone_pale")[(i + j) % 2], (0.335 if a[1] == b[1] else 0.22, 0.22 if a[1] == b[1] else 0.335, 0.272), (x, y, z0 + 0.13 + 0.28 * j), (0, 0, rnd(-1.5, 1.5)), bevel=0.035, tint=rnd(0.80, 1.06))
	wm = V((wx0 + wx1) / 2, wy0 - 0.02, z0 + 0.92)
	box(p, "window", (0.36, 0.05, 0.60), wm, bevel=0.0)
	cyl(p, "window", 0.18, 0.05, wm + V(0, 0.025, 0.30), n=16, rot=(90, 0, 0))
	tube(p, "timber_gold", [wm + V(-0.20, -0.05, -0.32), wm + V(-0.20, -0.05, 0.28)] + [wm + V(-math.cos(a) * 0.20, -0.05, 0.30 + math.sin(a) * 0.20) for a in [i * math.pi / 8 for i in range(1, 8)]] + [wm + V(0.20, -0.05, 0.28), wm + V(0.20, -0.05, -0.32)], 0.035, n=6)
	tube(p, "timber_gold", [wm + V(0, -0.05, -0.30), wm + V(0, -0.05, 0.48)], 0.018, n=4)
	for z in (-0.05, 0.22):
		tube(p, "timber_gold", [wm + V(-0.19, -0.05, z), wm + V(0.19, -0.05, z)], 0.018, n=4)
	box(p, "stone_pale", (0.55, 0.16, 0.09), wm + V(0, -0.06, -0.38), bevel=0.02)
	def wing():
		gable_roof(p, (wy1 - wy0) / 2, (wx1 - wx0) / 2, z0 + 1.66, z0 + 2.55, 0.30, 0.26, rows=5, cols=5)
	turned(p, Matrix.Translation(((wx0 + wx1) / 2, (wy0 + wy1) / 2, 0)) @ Matrix.Rotation(math.radians(90), 4, "Z"), wing)
	chx, chy = wx0 + 0.55, 1.10
	for j in range(12):
		for i in range(2):
			for k in range(2):
				if j < 5:
					continue
				box(p, ("stone", "stone_pale")[(i + j + k) % 2], (0.25, 0.25, 0.20), (chx + (i - 0.5) * 0.26, chy + (k - 0.5) * 0.26, z0 + 0.95 + 0.205 * j), (0, 0, rnd(-2, 2)), bevel=0.03, tint=rnd(0.8, 1.05))
	box(p, "stone_pale", (0.68, 0.68, 0.10), (chx, chy, z0 + 3.42), bevel=0.02)
	box(p, "coal", (0.34, 0.34, 0.10), (chx, chy, z0 + 3.46), bevel=0.0)
	# the bench under its awning, with lenses in racks
	bx0, bx1 = hx1 + 0.10, 2.70
	board_wall(p, (bx0, 0.95), (bx1, 0.95), z0, z0 + 1.72, "timber", w=0.24)
	def lean():
		pass
	n_ = V(0, -0.30, 1).normalized()
	for r_ in range(5):
		for k in range(5):
			u = (k + 0.5 - 0.5 * (r_ % 2)) / 4.5
			if 0 <= u <= 1:
				q0 = V(bx0 + (bx1 + 0.15 - bx0) * u, -0.30 + 0.29 * r_, z0 + 1.72 + 0.10 * r_)
				slab(p, "slate_blue", [q0, q0 + V(0, 0.38, 0.13)], n_, (bx1 - bx0) / 4.5 * 0.97, 0.045, 0.01, rnd(0.72, 1.22))
	beam(p, (bx0, -0.32, z0 + 1.62), (bx1 + 0.15, -0.32, z0 + 1.62), 0.13, 0.13, "timber")
	for x in (bx0 + 0.05, bx1 + 0.08):
		beam(p, (x, -0.32, z0), (x, -0.32, z0 + 1.62), 0.13, 0.13, "timber", up=(0, 1, 0))
	awning(p, (bx0, -0.38, z0 + 1.62), (bx1 + 0.15, -0.38, z0 + 1.62), (0, -0.75, 0), 0.42, 9)
	for x in (bx0 + 0.02, bx1 + 0.13):
		tube(p, "brass_old", [V(x, -0.36, z0 + 1.05), V(x, -1.10, z0 + 1.20)], 0.022, n=5)
	bt = z0 + 0.66
	box(p, "timber", (1.62, 0.62, 0.09), ((bx0 + bx1) / 2 + 0.04, 0.10, bt), bevel=0.018, tint=1.1)
	for x in (bx0 + 0.12, (bx0 + bx1) / 2 + 0.04, bx1 - 0.05):
		beam(p, (x, -0.12, z0), (x, -0.12, bt), 0.10, 0.10, "timber_dark", up=(0, 1, 0))
	for k in range(2):
		box(p, "timber_red", (0.42, 0.08, 0.20), (bx0 + 0.42 + 0.72 * k, -0.20, bt - 0.20), bevel=0.015)
		sphere(p, "brass", 0.028, (bx0 + 0.42 + 0.72 * k, -0.26, bt - 0.20), seg=7, rings=5)
	for k, r in enumerate((0.27, 0.20, 0.13)):
		q = V(bx0 + 0.36 + 0.48 * k, 0.05, bt + 0.05 + r)
		cyl(p, "glass_lens", r, 0.05, q, n=26, rot=(78, 0, 0), bevel=0.012)
		dye(P(p).chunks[-1][0] if False else sphere(p, "glass_lens", 1.0, q - V(0, 0.03, 0), scale=(r * 0.92, 0.05, r * 0.92), seg=20, rings=10), ((0.34, 0.66, 0.60), (0.48, 0.76, 0.70), (0.62, 0.84, 0.78))[k])
		box(p, "timber_gold", (r * 1.4, 0.16, 0.08), (q.x, q.y + 0.02, bt + 0.06), bevel=0.012)
	for k in range(4):
		x = bx0 + 0.25 + 0.36 * k
		cyl(p, ("brass_old", "copper_old", "teal_enamel", "brass_old")[k], 0.07, 0.15, (x, 0.82, z0 + 1.22), n=11)
	box(p, "timber", (1.5, 0.22, 0.05), ((bx0 + bx1) / 2, 0.82, z0 + 1.19), bevel=0.01)
	jar = V(bx1 - 0.02, 0.05, bt + 0.05)
	cyl(p, "copper_old", 0.075, 0.18, jar, n=12)
	for k in range(5):
		a = k * 1.25
		tube(p, "timber_gold", [jar + V(0, 0, 0.12), jar + V(math.cos(a) * 0.08, math.sin(a) * 0.06, 0.40)], 0.012, n=4)
		sphere(p, "driftwood", 0.030, jar + V(math.cos(a) * 0.085, math.sin(a) * 0.065, 0.42), scale=(1, 1, 1.4), seg=6, rings=5)
	for sg in (-1, 1):
		tube(p, "brass", [V(bx1 - 0.35, 0.88, z0 + 1.62), V(bx1 - 0.35 + sg * 0.07, 0.88, z0 + 1.48), V(bx1 - 0.35 + sg * 0.03, 0.88, z0 + 1.33)], 0.014, n=5)
	# posts and rope along the front, moss, flowers, coral at the foot
	tops = [capped_post(p, x, y, zg - 0.05, 0.60, 0.10, 0.66) for x, y in ((-2.80, -0.92), (-1.95, -1.72), (-0.65, -1.90))]
	rope_run(p, tops, 0.16, 0.026)
	tops = [capped_post(p, x, y, zg - 0.05, 0.60, 0.10, 0.66) for x, y in ((1.05, -1.90), (2.25, -1.72), (2.90, -0.80))]
	rope_run(p, tops, 0.16, 0.026)
	for q, L, o in (((hx0 - 0.42, 0.45, z0 + 1.80), 0.4, (-1, -0.4, 0.5)), ((cx - 0.55, hy0 - 0.35, z0 + 2.72), 0.2, (-0.5, -0.4, 1)), ((cx + 0.75, 0.6, z0 + 2.55), 0.2, (0.7, -0.3, 1)), ((2.30, 0.6, z0 + 2.05), 0.1, (0, -0.4, 1)), ((-2.35, -0.25, z0 + 1.72), 0.5, (-0.2, -1, 0.3))):
		ivy(p, q, L, 0.42, 24, 0.16, o)
		for k in range(4):
			w = V(*q) + V(rnd(-0.3, 0.3), rnd(-0.15, 0.15), 0.13)
			for m in range(5):
				sphere(p, "white", 1.0, w + V(math.cos(m * 1.257) * 0.036, math.sin(m * 1.257) * 0.036, 0), scale=(0.030, 0.030, 0.011), seg=6, rings=4)
	for q in ((-1.55, -2.45, 0.55), (1.95, -2.5, 0.5), (-2.9, -1.7, 0.45)):
		coral_fan(p, q, (0, -0.4, 1), 0.34, "coral_red", 5)
	lantern_big(p, V(hx1 + 0.02, hy0 - 0.34, z0 + 1.70), 1.1)
	tube(p, "brass_old", [V(hx1, hy0 - 0.08, z0 + 1.66), V(hx1, hy0 - 0.28, z0 + 1.76), V(hx1 + 0.02, hy0 - 0.34, z0 + 1.68)], 0.024, n=6)
	marker("lamp", (hx1 + 0.02, hy0 - 0.5, z0 + 1.35), p)
	marker("lamp2", (cx, hy0 - 0.4, z0 + 1.5), p)
	build_objects()
	anims({"idle": (120, {"stone": lambda ph: (None, (0, 360 * ph, 0), None), "lens": lambda ph: (None, (S(ph, 2.0), 0, S(ph, 7)), None)})}, n=16)
	export("lensworks", ao_dist=0.5)


kit.PAL.update({
	"pane_sky": ((0.40, 0.55, 0.60), 0.12, 0.0, None, 0, 0.0), "flower_skin": ((0.86, 0.36, 0.04), 0.85, 0.0, None, 0, 0.0), "terracotta": ((0.46, 0.175, 0.085), 0.85, 0.0, None, 0, 0.0),
	"paint_teal": ((0.070, 0.215, 0.195), 0.75, 0.0, None, 0, 0.2), "leaf_dark": ((0.050, 0.095, 0.022), 0.95, 0.0, None, 0, 0.0), "rock_skin": ((0.16, 0.165, 0.185), 0.95, 0.0, None, 0, 0.0),
	"leaf_mangrove": ((0.2, 0.33, 0.06), 0.8, 0.0, None, 0, 0.0), "copper_old": ((0.42, 0.20, 0.095), 0.62, 0.25, None, 0, 0.0), "hull_copper": ((0.46, 0.22, 0.10), 0.62, 0.25, None, 0, 0.0), "hull_gold": ((0.52, 0.35, 0.10), 0.62, 0.25, None, 0, 0.0),
	"teal_enamel": ((0.020, 0.215, 0.215), 0.45, 0.0, None, 0, 0.0), "teal_fold": ((0.045, 0.265, 0.250), 0.92, 0.0, None, 0, 0.0), "paint_cream": ((0.820, 0.740, 0.560), 0.80, 0.0, None, 0, 0.0),
	"glass_lens": ((0.20, 0.50, 0.32), 0.10, 0.10, None, 0, 0.0), "float_skin": ((0.5, 0.3, 0.3), 0.60, 0.0, None, 0, 0.0), "cloth_skin": ((0.40, 0.40, 0.42), 0.90, 0.0, None, 0, 0.0), "wood_skin": ((0.4, 0.25, 0.12), 0.85, 0.0, None, 0, 0.0),
	"hull_dark": ((0.120, 0.072, 0.048), 0.85, 0.0, None, 0, 0.0), "coral_red": ((0.60, 0.085, 0.045), 0.80, 0.0, None, 0, 0.0), "coat_red": ((0.36, 0.035, 0.040), 0.88, 0.0, None, 0, 0.0), "dark_glass": ((0.050, 0.085, 0.095), 0.10, 0.4, None, 0, 0.0),
})
ALL = {"greenhouse": greenhouse, "tackleshop": tackleshop, "divingrig": divingrig, "copper_bell": copper_bell, "lensworks": lensworks}
if __name__ == "__main__":
	which = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["all"]
	for k, fn in ALL.items():
		if "all" in which or k in which:
			fn()
