"""The hidden places on the islands: one room for each, open towards the camera like a stage. Front = -Y, the middle of the floor = 0, 0, 0.
What stands in them has to agree with scripts/explore/places.gd (there +y is towards the camera, so it is turned round here).
  python rooms.py -- room_reef room_wreck ...     then tools/finish.sh room_reef ..."""
from kit import *
import kit
from critter import *
from skin import *
from towers import beam, bolt, around, star, whale, crate
from people import lantern_big
from buildings import barrel_on, coil, mooring
import pieces5
from pieces5 import board_wall, books, sash, porthole, marble_post, arch_stones, flat_star, flat_moon, gilt_ring, drip, brass_corner
from pieces6 import ivy, bottle, pointed, clustered, wheel
from pieces7 import jar
from pieces3 import bunting
from harbour import pot, float_ball, bell_body, wooden_fish, marigold
from pieces2 import skull
from folk import robe

kit.PAL.update({
	"void": ((0.0015, 0.0018, 0.004), 1.0, 0.0, None, 0, 0.0),
	"rock_wet": ((0.20, 0.25, 0.27), 0.45, 0.0, None, 0, 0.25),
	"flag_grey": ((0.33, 0.32, 0.31), 0.85, 0.0, None, 0, 0.03),
	"flag_warm": ((0.50, 0.41, 0.31), 0.88, 0.0, None, 0, 0.10),
	"slate_board": ((0.045, 0.060, 0.058), 0.85, 0.0, None, 0, 0.0),
	"quilt_a": ((0.42, 0.10, 0.075), 0.95, 0.0, None, 0, 0.0), "quilt_b": ((0.10, 0.25, 0.30), 0.95, 0.0, None, 0, 0.0),
})


def drift(p, mat, x, y, r):
	"""what has blown or washed into a corner: one long heap, a few small ones against it and thin tongues of it running out"""
	sphere(p, mat, r, (x, y, -0.05), scale=(1.25, 0.85, 0.24), seg=16, rings=8, bump=0.16, rot=(0, 0, rnd(-25, 25)))
	for k in range(7):
		a = rnd(0, math.tau)
		q = rnd(0.55, 1.05) * r
		sphere(p, mat, r * rnd(0.24, 0.5), (x + math.cos(a) * q * 1.2, y + math.sin(a) * q * 0.85, -0.04), scale=(rnd(1.1, 1.8), rnd(0.6, 1.0), rnd(0.16, 0.26)), seg=12, rings=6, bump=0.16,
			rot=(0, 0, rnd(0, 180)), tint=rnd(0.90, 1.04))


# ------------------------------------------------------------------ the shell of a room
def at(p, x, y, z, yaw, fn):
	"""build something round the origin, then stand it there"""
	turned(p, Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(yaw), 4, 'Z'), fn)


def nothing(p):
	"""the dark all round"""
	box(p, "void", (70, 70, 0.1), (0, 0, -0.62), bevel=0.0)


def boards(p, hw, hd, mats=("timber", "wood", "timber_dark"), w=0.36, z=0.0, tint=(0.62, 0.95), across=False):
	"""a floor of planks"""
	n = int(round((hd if not across else hw) * 2 / w))
	for i in range(n):
		y = -(hd if not across else hw) + (i + 0.5) * w
		x, L = -(hw if not across else hd), (hw if not across else hd)
		while x < L - 0.05:
			l = min(rnd(1.6, 3.2), L - x)
			if L - x - l < 0.6:
				l = L - x
			c = (x + l / 2, y, z - 0.05 + rnd(-0.006, 0.006))
			m = mats[int(rnd(0, len(mats) - 0.01))]
			if across:
				box(p, m, (w * 0.975, l - 0.012, 0.10), (c[1], c[0], c[2]), bevel=0.010, tint=rnd(*tint))
			else:
				box(p, m, (l - 0.012, w * 0.975, 0.10), c, bevel=0.010, tint=rnd(*tint))
			x += l


def flags(p, hw, hd, mat="flag_grey", s=0.86, z=0.0, tint=(0.75, 1.10), shape=None, second=None):
	"""a floor of fitted flagstones"""
	ny = int(round(hd * 2 / (s * 0.8)))
	h = hd * 2 / ny
	for j in range(ny):
		y = -hd + (j + 0.5) * h
		x = -hw - (0.4 * s if j % 2 else 0)
		while x < hw - 0.04:
			l = s * rnd(0.75, 1.35)
			a, b = max(x, -hw), min(x + l, hw)
			x += l
			if b - a < 0.12 or (shape and not shape((a + b) / 2, y)):
				continue
			box(p, second if second and rnd(0, 1) < 0.16 else mat, (b - a - 0.028, h - 0.028, 0.14), ((a + b) / 2, y, z - 0.07 + rnd(-0.010, 0.010)), (rnd(-0.5, 0.5), rnd(-0.5, 0.5), 0), bevel=0.020, tint=rnd(*tint))


def ground(p, hw, hd, mat, col, rough=0.05, z=-0.02, n=(40, 32), seed=1.0, puddle=None):
	"""a floor of sand, earth or rock"""
	g = [[None] * (n[1] + 1) for _ in range(n[0] + 1)]
	for i in range(n[0] + 1):
		for j in range(n[1] + 1):
			x, y = (i / n[0] * 2 - 1) * (hw + 0.5), (j / n[1] * 2 - 1) * (hd + 0.5)
			g[i][j] = V(x, y, z + (noise.noise(V(x * 0.6 + seed, y * 0.6, 0)) * 1.0 + noise.noise(V(x * 2.1, y * 2.1 + seed, 3)) * 0.4) * rough)
	lay(p, mat, g, [[col(q) for q in row] for row in g] if col else None, out=lambda c: V(0, 0, 1))


def track(hw, hd, front=0.35):
	"""the way the walls go: from the front on the left, round the back, to the front on the right"""
	return [V(-hw, -hd * front, 0), V(-hw, hd, 0), V(hw, hd, 0), V(hw, -hd * front, 0)]


def along(pts, step):
	"""points every step along it, with the way out and how far round"""
	out = []
	total = sum((pts[i + 1] - pts[i]).length for i in range(len(pts) - 1))
	s = 0.0
	for i in range(len(pts) - 1):
		d = pts[i + 1] - pts[i]
		L = d.length
		d = d / L
		n = max(1, int(round(L / step)))
		for k in range(n):
			t = (k + 0.5) / n
			out.append((pts[i] + d * L * t, V(-d.y, d.x, 0), (s + L * t) / total, L / n, math.degrees(math.atan2(d.y, d.x)), i))
		s += L
	return out


def rise(u, H, low=0.55):
	"""how high the wall is: low at the front, full at the back"""
	return low + (H - low) * min(1.0, step(0.0, 0.26, min(u, 1 - u)))


def rockwall(p, hw, hd, H=3.2, mat="rock", mat2=None, front=0.6, low=0.5, wide=0.55):
	"""basalt columns, two rows deep, and what has fallen off them"""
	pts = track(hw, hd, front)
	for k, (c, n, u, w, yaw, i) in enumerate(along(pts, wide)):
		for r in range(2):
			h = rise(u, H, low) * rnd(0.80, 1.12) + r * rnd(0.2, 0.6)
			q = c + n * (0.16 + r * 0.50 + rnd(-0.06, 0.06)) + V(rnd(-0.05, 0.05), rnd(-0.05, 0.05), 0)
			cyl(p, mat2 if mat2 and rnd(0, 1) < 0.3 else mat, w * rnd(0.60, 0.74), h + 0.5, q + V(0, 0, -0.5), n=6, rot=(rnd(-3, 3), rnd(-3, 3), rnd(0, 60)), bevel=0.035, tint=rnd(0.62, 1.05), smooth=False)
		if rnd(0, 1) < 0.55:
			sphere(p, mat, rnd(0.10, 0.26), c - n * rnd(0.10, 0.34) + V(0, 0, 0.04), scale=(1.1, 1, 0.75), seg=8, rings=6, smooth=False, bump=0.3, tint=rnd(0.6, 0.95))


def stonewall(p, hw, hd, H=3.0, mat="lh_warm", cap="lh_grey", front=0.35, low=0.5, row=0.36, blen=0.60, holes=(), tint=(0.78, 1.04), mats=None):
	"""courses of cut stone with a coping. holes = [(side 0 1 2, from, to, z from, z to)] along each side from the middle of it"""
	pts = track(hw, hd, front)
	for i in range(3):
		a, b = pts[i], pts[i + 1]
		d = (b - a)
		L = d.length
		d = d / L
		n = V(-d.y, d.x, 0)
		yaw = math.degrees(math.atan2(d.y, d.x))
		before = [0.0, (pts[1] - pts[0]).length, (pts[1] - pts[0]).length + (pts[2] - pts[1]).length][i]
		total = 2 * (pts[1] - pts[0]).length + (pts[2] - pts[1]).length
		rows = int(math.ceil(H / row))
		for j in range(rows):
			x = 0.0
			first = True
			while x < L - 0.02:
				w = blen * rnd(0.75, 1.3) * (0.5 if first and j % 2 else 1.0)
				first = False
				if L - x - w < blen * 0.4:
					w = L - x
				m, x = x + w / 2, x + w
				top = rise((before + m) / total, H, low)
				z = (j + 0.5) * row
				if z > top + row * 0.3 or any(s == i and f < m - L / 2 < t and z0 < z < z1 for s, f, t, z0, z1 in holes):
					continue
				mt = mats[int(rnd(0, len(mats) - 0.01))] if mats else mat
				box(p, mt, (w - 0.022, 0.46, row - 0.02), a + d * m + n * (0.23 + rnd(-0.015, 0.015)) + V(0, 0, z), (0, 0, yaw), bevel=0.026, tint=rnd(*tint))
				if z + row > top + row * 0.3 and cap:
					box(p, cap, (w - 0.012, 0.70, 0.17), a + d * m + n * 0.25 + V(0, 0, z + row / 2 + 0.085), (rnd(-1, 1), rnd(-1, 1), yaw), bevel=0.035, tint=rnd(0.85, 1.12))


def plankwall(p, hw, hd, H=2.9, mat="timber", post="timber_dark", front=0.35, low=0.5, w=0.26, tints=(0.60, 0.95), holes=(), every=1.7, rail=None):
	"""upright boards between posts, with a beam along the top"""
	pts = track(hw, hd, front)
	total = sum((pts[i + 1] - pts[i]).length for i in range(3))
	s = 0.0
	for i in range(3):
		a, b = pts[i], pts[i + 1]
		L = (b - a).length
		n = V(-(b - a).y, (b - a).x, 0) / L
		hs = [(f + L / 2, t + L / 2, z0, z1) for sd, f, t, z0, z1 in holes if sd == i]
		q = n * 0.06
		board_wall(p, a + q, b + q, -0.05, H, mat, hs, w, 0.09, lambda t, s=s: rise((s + t) / total, H, low), tints)
		board_wall(p, a + n * 0.17, b + n * 0.17, -0.05, H, post, [], w * 1.6, 0.05, lambda t, s=s: rise((s + t) / total, H, low) - 0.05, (0.35, 0.5))
		k = int(round(L / every))
		for m in range(k + 1):
			t = L * m / k
			c = a + (b - a) * (m / k)
			h = rise((s + t) / total, H, low) + 0.10
			box(p, post, (0.17, 0.17, h + 0.05), c - n * 0.03 + V(0, 0, h / 2), (0, 0, math.degrees(math.atan2((b - a).y, (b - a).x))), bevel=0.02, tint=rnd(0.8, 1.05))
		run = [a + (b - a) * (m / 14) + n * 0.10 + V(0, 0, rise((s + L * m / 14) / total, H, low) + 0.10) for m in range(15)]
		for m in range(14):
			beam(p, run[m], run[m + 1] + (run[m + 1] - run[m]) * 0.02, 0.30, 0.13, post)
		if rail:
			beam(p, a - n * 0.03 + V(0, 0, rail), b - n * 0.03 + V(0, 0, rail), 0.10, 0.12, post)
		s += L


def hullwall(p, hw, hd, H=2.7, mats=("timber", "timber_dark", "wood_dark"), rib="timber_dark", front=0.30, flare=0.55, holes=()):
	"""the inside of a ship: planks that lean out, and ribs"""
	pts = track(hw, hd, front)
	total = sum((pts[i + 1] - pts[i]).length for i in range(3))
	s = 0.0
	for i in range(3):
		a, b = pts[i], pts[i + 1]
		L = (b - a).length
		d = (b - a) / L
		n = V(-d.y, d.x, 0)
		yaw = math.degrees(math.atan2(d.y, d.x))
		rows = 9
		for j in range(rows):
			z0, z1 = H * j / rows, H * (j + 1) / rows
			x = 0.0
			while x < L - 0.05:
				w = min(rnd(1.2, 2.6), L - x)
				if L - x - w < 0.5:
					w = L - x
				m, x = x + w / 2, x + w
				z = (z0 + z1) / 2
				if z > rise((s + m) / total, H, 0.5) + 0.12 or any(sd == i and f < m - L / 2 < t and lo < z < hi for sd, f, t, lo, hi in holes):
					continue
				o = flare * (z / H) ** 1.6
				tilt = math.degrees(math.atan2(flare * 1.6 * (z / H) ** 0.6 / H, 1))
				M = Matrix.Translation(a + d * m + n * (0.10 + o) + V(0, 0, z)) @ Matrix.Rotation(math.radians(yaw), 4, 'Z') @ Matrix.Rotation(math.radians(-tilt), 4, 'X')
				def plank(w=w, h=z1 - z0):
					box(p, mats[int(rnd(0, len(mats) - 0.01))], (w - 0.012, 0.08, h - 0.012), (0, 0, 0), bevel=0.012, tint=rnd(0.60, 0.95))
				turned(p, M, plank)
		k = max(2, int(round(L / 1.15)))
		for m in range(k + 1):
			t = L * m / k
			h = rise((s + t) / total, H, 0.5) + 0.16
			c = a + d * t
			line = [c + n * (-0.04 + flare * (z / H) ** 1.6) + V(0, 0, z) for z in [h * q / 6 for q in range(7)]]
			for q in range(6):
				beam(p, line[q], line[q + 1], 0.16, 0.20, rib)
		s += L


# ------------------------------------------------------------------ what stands in them
def lamp_at(p, x, y, z, s=1.5, drop=0.5):
	"""a lantern on a hook in the wall behind it"""
	tube(p, "brass_old", [V(x, y + 0.42, z + 0.10), V(x, y + 0.20, z + 0.30), V(x, y, z + 0.22), V(x, y, z + 0.05)], 0.028, n=6)
	lantern_big(p, V(x, y, z + 0.05), s)


def table(p, w, d, h=0.78, mat="wood", leg="timber_dark"):
	n = max(2, int(round(d / 0.24)))
	for i in range(n):
		box(p, mat, (w, d / n - 0.012, 0.07), (0, -d / 2 + (i + 0.5) * d / n, h), bevel=0.012, tint=rnd(0.75, 1.05))
	for sx in (-1, 1):
		for sy in (-1, 1):
			box(p, leg, (0.11, 0.11, h - 0.03), (sx * (w / 2 - 0.12), sy * (d / 2 - 0.12), (h - 0.03) / 2), bevel=0.015)
	box(p, leg, (w - 0.24, 0.05, 0.10), (0, -d / 2 + 0.12, h - 0.10), bevel=0.01)


def stool(p, h=0.46, r=0.20, mat="wood"):
	cyl(p, mat, r, 0.06, (0, 0, h - 0.06), n=14, bevel=0.012)
	for k in range(3):
		a = math.radians(30 + 120 * k)
		tube(p, "timber_dark", [V(math.cos(a) * r * 0.6, math.sin(a) * r * 0.6, h - 0.05), V(math.cos(a) * r * 1.05, math.sin(a) * r * 1.05, 0)], 0.028, n=6)


def chair(p, mat="wood"):
	box(p, mat, (0.46, 0.44, 0.06), (0, 0, 0.44), bevel=0.014)
	for sx in (-1, 1):
		box(p, "timber_dark", (0.06, 0.06, 0.44), (sx * 0.19, -0.18, 0.22), bevel=0.01)
		box(p, "timber_dark", (0.06, 0.06, 1.00), (sx * 0.19, 0.19, 0.50), bevel=0.01)
	for z in (0.66, 0.80, 0.94):
		box(p, mat, (0.40, 0.04, 0.09), (0, 0.19, z), bevel=0.01)


def cloth_grid(p, w, d, z, col, puff=0.05, nu=22, nv=30, drop=0.0, mat="cloth_skin"):
	g = [[V((i / nu - 0.5) * w, (j / nv - 0.5) * d, z + puff * max(0, math.sin(math.pi * i / nu)) ** 0.5 * max(0, math.sin(math.pi * j / nv)) ** 0.5 + 0.012 * noise.noise(V(i * 0.5, j * 0.5, w)) - drop * (max(0, abs(i / nu - 0.5) - 0.42) / 0.08) ** 1.5) for j in range(nv + 1)] for i in range(nu + 1)]
	lay(p, mat, g, crisp=lambda i, j: col(i / nu, j / nv), out=lambda c: V(0, 0, 1))


def patches(a, b, c):
	"""the colours of a patchwork"""
	def f(u, v):
		k = int(u * 5) + int(v * 7)
		return (a, b, c)[k % 3] if (int(u * 5) * 7 + int(v * 7) * 3) % 5 else tuple(0.8 * q + 0.15 for q in a)
	return f


def bed(p, w=1.05, L=2.0, a=(0.40, 0.09, 0.07), b=(0.10, 0.25, 0.30), c=(0.62, 0.50, 0.30)):
	"""head towards +y"""
	for sx in (-1, 1):
		box(p, "timber", (0.08, L, 0.24), (sx * w / 2, 0, 0.30), bevel=0.015)
		for sy in (-1, 1):
			box(p, "timber_dark", (0.11, 0.11, 0.95 if sy > 0 else 0.62), (sx * w / 2, sy * L / 2, 0.475 if sy > 0 else 0.31), bevel=0.02)
	for k in range(5):
		box(p, "timber", (0.10, 0.05, 0.52), (-w / 2 + 0.16 + k * (w - 0.32) / 4, L / 2, 0.62), bevel=0.01)
	box(p, "timber_dark", (w, 0.07, 0.09), (0, L / 2, 0.90), bevel=0.015)
	box(p, "cream", (w - 0.08, L - 0.08, 0.18), (0, 0, 0.44), bevel=0.05, tint=0.8)
	at(p, 0, -0.20, 0, 0, lambda: cloth_grid(p, w + 0.08, L - 0.46, 0.55, patches(a, b, c), 0.07, 24, 34, 0.16))
	sphere(p, "cream", 1.0, (0, L / 2 - 0.30, 0.61), scale=(w * 0.36, 0.20, 0.10), seg=14, rings=8)


def hammock(p, a, b, col=(0.50, 0.42, 0.30), blanket=(0.10, 0.25, 0.30)):
	a, b = V(a), V(b)
	d = (b - a)
	s = V(-d.y, d.x, 0).normalized()
	def f(u, v):
		w = 0.42 * math.sin(math.pi * min(1, max(0, 0.06 + 0.88 * u))) ** 0.6
		x = (v - 0.5) * 2
		return a + d * u + s * x * w + V(0, 0, -0.75 * math.sin(math.pi * u) - 0.16 * (1 - x * x) * math.sin(math.pi * u))
	g = [[f(i / 18, j / 8) for j in range(9)] for i in range(19)]
	lay(p, "cloth_skin", g, crisp=lambda i, j: blanket if 5 < i < 13 else tuple(q * (1.0 if j % 2 else 0.82) for q in col), out=lambda c: V(0, 0, 1))
	lay(p, "cloth_skin", [[q - V(0, 0, 0.02) for q in r] for r in g], crisp=lambda i, j: tuple(q * 0.6 for q in col), out=lambda c: V(0, 0, -1))
	for e, i in ((a, 0), (b, 18)):
		for j in (0, 3, 5, 8):
			tube(p, "rope", [e + V(0, 0, 0.10), g[i][j]], 0.012, n=4)


def shelf(p, w, rows=2, gap=0.55, z=0.7, d=0.30, fill=None, back=True):
	"""shelves against a wall behind, +y. fill(p, x, z, row) puts something down and says how wide it was"""
	if back:
		box(p, "timber_dark", (w, 0.04, gap * rows + 0.2), (0, d / 2, z + gap * rows / 2 - 0.05), bevel=0.0, tint=0.6)
	for k in range(rows + 1):
		box(p, "timber", (w, d, 0.05), (0, 0, z + gap * k), bevel=0.008, tint=rnd(0.8, 1.0))
	for sx in (-1, 1):
		box(p, "timber", (0.06, d + 0.02, gap * rows + 0.10), (sx * w / 2, 0, z + gap * rows / 2), bevel=0.01)
	if fill:
		for k in range(rows):
			x = -w / 2 + 0.12
			while x < w / 2 - 0.14:
				x += fill(p, x, z + gap * k + 0.025, k)


def pots_(cols):
	"""jars with lids"""
	def f(p, x, z, k):
		h, r = rnd(0.18, 0.30), rnd(0.075, 0.115)
		lathe(p, cols[int(rnd(0, len(cols) - 0.01))], [(0, 0), (r, 0), (r, h * 0.72), (r * 0.72, h * 0.86), (r * 0.72, h)], (x + r, 0, z), n=12, smooth=False, tint=rnd(0.8, 1.2))
		cyl(p, "cream" if rnd(0, 1) < 0.6 else "brass_old", r * 0.82, 0.035, (x + r, 0, z + h), n=12)
		return r * 2 + rnd(0.03, 0.10)
	return f


def bits(p, x, z, k):
	"""odds and ends"""
	r = rnd(0, 5)
	if r < 1:
		box(p, "timber_red", (0.26, 0.20, 0.17), (x + 0.13, 0, z + 0.085), (0, 0, rnd(-9, 9)), bevel=0.014)
		return 0.32
	if r < 2:
		lathe(p, "bell_green", [(0, 0), (0.06, 0), (0.06, 0.15), (0.025, 0.21), (0.025, 0.29)], (x + 0.08, 0, z), n=10)
		return 0.18
	if r < 3:
		coil(p, (x + 0.15, 0, z + 0.03), 0.12, 3, 0.03)
		return 0.33
	if r < 4:
		lathe(p, "brass_dull", [(0.05, 0), (0.09, 0.02), (0.10, 0.14), (0.07, 0.19), (0.0, 0.19)], (x + 0.11, 0, z), n=12)
		return 0.24
	for m in range(int(rnd(2, 4.9))):
		box(p, ("quilt_a", "quilt_b", "leather")[m % 3], (0.055, 0.19, rnd(0.20, 0.30)), (x + 0.04 + 0.062 * m, 0, z + 0.13), (0, rnd(-3, 3), 0), bevel=0.006)
	return 0.30


def rug(p, w, d, a, b, c, seed=0):
	def f(u, v):
		e = min(min(u, 1 - u) * w, min(v, 1 - v) * d)
		if e < 0.10:
			return b
		if e < 0.17:
			return c
		x, y = abs(u - 0.5) * w, abs(v - 0.5) * d
		return c if (x + y) % 0.44 < 0.10 else (b if (x + y) % 0.44 < 0.20 and seed else a)
	cloth_grid(p, w, d, 0.012, f, 0.012, 34, 26)


def picture(p, c, n, w, h, col, frame="timber_gold"):
	"""col(u, v) is what is on it"""
	c, n = V(c), V(n).normalized()
	s = V(-n.y, n.x, 0)
	g = [[c + s * (i / 16 - 0.5) * w + V(0, 0, (j / 12 - 0.5) * h) + n * 0.02 for j in range(13)] for i in range(17)]
	lay(p, "cloth_skin", g, crisp=lambda i, j: col(i / 16, j / 12), smooth=False, out=lambda q: n)
	for sg in (-1, 1):
		beam(p, c + s * sg * w / 2 + V(0, 0, -h / 2 - 0.03) + n * 0.03, c + s * sg * w / 2 + V(0, 0, h / 2 + 0.03) + n * 0.03, 0.05, 0.05, frame)
		beam(p, c - s * w / 2 + V(0, 0, sg * h / 2) + n * 0.03, c + s * w / 2 + V(0, 0, sg * h / 2) + n * 0.03, 0.05, 0.05, frame)


def heronpic(turn=1):
	def f(u, v):
		x = (u - 0.5) * turn
		body = (x + 0.02) ** 2 / 0.030 + (v - 0.45) ** 2 / 0.012 < 1
		neck = abs(x - 0.13 - 0.06 * math.sin((v - 0.5) * 9)) < 0.035 and 0.45 < v < 0.80
		legs = abs(abs(x + 0.01) - 0.03) < 0.018 and v < 0.38
		beak = abs(v - 0.80) < 0.03 and 0.10 < x < 0.34
		return (0.16, 0.22, 0.27) if body or neck or legs or beak else (0.72, 0.64, 0.48)
	return f


def seapic(u, v):
	return (0.62, 0.58, 0.44) if v > 0.55 else ((0.10, 0.28, 0.32) if (v * 9 + math.sin(u * 14) * 0.5) % 1 < 0.7 else (0.40, 0.52, 0.50))


def mappic(u, v):
	n_ = noise.noise(V(u * 4, v * 4, 2.5)) + 0.25 - 2.2 * ((u - 0.5) ** 2 + (v - 0.5) ** 2)
	return (0.46, 0.36, 0.20) if abs(n_) < 0.035 else ((0.66, 0.56, 0.34) if n_ > 0 else (0.42, 0.52, 0.46))


def stove(p, h=0.95):
	"""a fat iron stove with a door that glows"""
	lathe(p, "iron", [(0.0, 0.10), (0.40, 0.10), (0.46, 0.20), (0.46, h - 0.18), (0.40, h - 0.06), (0.24, h)], (0, 0, 0), n=18, smooth=False)
	for z in (0.22, h - 0.20):
		torus(p, "brass_old", 0.465, 0.025, (0, 0, z), seg=20, segr=5)
	for k in range(4):
		a = math.radians(45 + 90 * k)
		cyl(p, "iron", 0.05, 0.14, (math.cos(a) * 0.32, math.sin(a) * 0.32, 0), n=7)
	box(p, "iron", (0.40, 0.08, 0.36), (0, -0.44, 0.46), bevel=0.02)
	box(p, "coal", (0.30, 0.05, 0.26), (0, -0.475, 0.46), bevel=0.01)
	for k in range(4):
		box(p, "iron", (0.03, 0.05, 0.27), (-0.10 + 0.068 * k, -0.495, 0.46), bevel=0.005)
	tube(p, "iron", [V(0, 0.05, h - 0.02), V(0, 0.05, h + 0.75), V(0, 0.30, h + 1.15), V(0, 0.75, h + 1.30)], 0.10, n=10)
	torus(p, "brass_old", 0.115, 0.022, (0, 0.05, h + 0.36), seg=14, segr=5)
	box(p, "flag_grey", (1.25, 1.15, 0.07), (0, -0.05, 0.02), bevel=0.02)


def candle(p, c, h=0.18, r=0.035, lit=True, mat="cream"):
	c = V(c)
	cyl(p, mat, r, h, c, n=9)
	sphere(p, mat, r * 1.5, c + V(0, 0, 0.01), scale=(1.2, 1.1, 0.4), seg=9, rings=5)
	if lit:
		sphere(p, "flame", r * 0.75, c + V(0, 0, h + r * 1.5), scale=(1, 1, 2.0), seg=8, rings=6)


def root(p, pts, r0, r1, mat="wood_dark", n=8):
	pts = [V(*q) for q in curve([tuple(q) for q in pts], 14)]
	tube(p, mat, pts, [r0 + (r1 - r0) * i / (len(pts) - 1) for i in range(len(pts))], n=n)


def spike(p, x, y, h, r, mat="rock_wet", up=True):
	"""a stalagmite, or with up=False what hangs over it"""
	k = 5
	z = 0 if up else h
	for i in range(k):
		t0, t1 = i / k, (i + 1) / k
		cyl(p, mat, r * (1 - t0) ** 0.8 + 0.02, h / k + 0.02, (x + rnd(-0.02, 0.02), y + rnd(-0.02, 0.02), t0 * h), r2=r * (1 - t1) ** 0.8 + 0.015, n=9, tint=rnd(0.8, 1.1))


def weed(p, x, y, h, n=5, mat="kelp", lean=0.2):
	for k in range(n):
		a = rnd(0, math.tau)
		w = rnd(0.05, 0.09)
		pts = [V(x + math.cos(a) * 0.06 + lean * math.sin(t * 3 + k) * t, y + math.sin(a) * 0.06, h * t * rnd(0.95, 1.05)) for t in [i / 7 for i in range(8)]]
		slab(p, mat, pts, (math.cos(a + 1.2), math.sin(a + 1.2), 0), [w * (1 - t * 0.7) for t in [i / 7 for i in range(8)]], 0.012, 0.0, rnd(0.7, 1.25))


def sack(p, x, y, s=1.0, col=(0.48, 0.37, 0.22)):
	robe(p, [(0.0, -0.02), (0.25 * s, 0.0), (0.29 * s, 0.14 * s), (0.25 * s, 0.36 * s), (0.10 * s, 0.48 * s), (0.14 * s, 0.56 * s), (0.0, 0.52 * s)], lambda u, v: tuple(q * (0.82 if int(u * 34 + v * 9) % 5 == 0 else 1.0) for q in col), 7, 0.012, 1, 1, c=(x, y, 0.0), nu=26)
	torus(p, "rope", 0.105 * s, 0.014, (x, y, 0.48 * s), seg=14, segr=4)


def grating(p, c, w, d):
	c = V(c)
	for k in range(int(w / 0.12) + 1):
		box(p, "iron", (0.03, d, 0.04), c + V(-w / 2 + k * w / int(w / 0.12), 0, 0), bevel=0.004)
	for k in range(int(d / 0.16) + 1):
		box(p, "iron", (w, 0.03, 0.03), c + V(0, -d / 2 + k * d / int(d / 0.16), 0.0), bevel=0.004)


def steps_out(p, hd, w=1.5, mat="flag_grey", n=3, x=0.0):
	"""the way out, at the front: a few steps going up towards the camera and out of sight"""
	for k in range(n):
		box(p, mat, (w, 0.42, 0.24), (x, -hd - 0.30 - 0.40 * k, -0.02 - 0.18 * k), bevel=0.03, tint=rnd(0.7, 0.95) * (1 - 0.18 * k))


def curb(p, hw, hd, mat, gap, x=0.0, h=0.22, d=0.34, step_=0.62):
	"""a low edge along the front, with a gap for the way out"""
	n = int(round(hw * 2 / step_))
	for k in range(n):
		c = -hw + (k + 0.5) * hw * 2 / n
		if abs(c - x) < gap:
			continue
		box(p, mat, (hw * 2 / n - 0.02, d, h + 0.5), (c, -hd - 0.10, h / 2 - 0.25), (0, 0, rnd(-1.5, 1.5)), bevel=0.04, tint=rnd(0.72, 1.0))


def begin(name, seed):
	reset(seed)
	part("room")
	nothing("room")
	return "room"


def done(name, moss=0.12):
	build_objects()
	export(name, ao_dist=0.75, ao_k=0.8, moss_k=moss)


ROOMS = {}
def room(f):
	ROOMS["room_" + f.__name__] = f
	return f


# ------------------------------------------------------------------ The Quiet Reef: the cave behind the face
@room
def reef():
	p = begin("room_reef", 11)
	hw, hd = 5.2, 4.2
	def sand(q):
		k = noise.noise(V(q.x * 0.5, q.y * 0.5, 1.0))
		d = math.hypot(q.x - 1.7, q.y - 0.3)
		if d < 2.1:
			return mix((0.10, 0.16, 0.17), (0.36, 0.33, 0.27), step(1.4, 2.1, d))
		return mix((0.40, 0.35, 0.27), (0.20, 0.23, 0.23), step(-0.05, 0.25, k))
	ground(p, hw, hd, "sand_skin", sand, 0.05, seed=3.0)
	rockwall(p, hw, hd, 3.5, "rock_wet", "rock", 0.95, 0.7, 0.62)
	# the pool, and what glows in it
	c = V(1.7, 0.3, 0)
	for k in range(17):
		a = k * math.tau / 17
		r = 1.40 + rnd(-0.06, 0.08)
		sphere(p, "rock", rnd(0.17, 0.30), c + V(math.cos(a) * r, math.sin(a) * r, 0.04), scale=(1.15, 1.0, 0.8), seg=9, rings=6, smooth=False, bump=0.28, tint=rnd(0.7, 1.0))
	cyl(p, "coal", 1.36, 0.02, c + V(0, 0, 0.0), n=26)
	cyl(p, "still", 1.36, 0.02, c + V(0, 0, 0.10), n=26)
	for k in range(9):
		a, r = rnd(0, 6.28), rnd(0.3, 1.15)
		q = c + V(math.cos(a) * r, math.sin(a) * r, 0.115)
		if k % 3 == 0:
			for m in range(9):
				b = m * math.tau / 9
				tube(p, "eel_glow", [q, q + V(math.cos(b) * 0.09, math.sin(b) * 0.09, 0.06), q + V(math.cos(b) * 0.12, math.sin(b) * 0.12, 0.13)], [0.020, 0.016, 0.008], n=4)
		else:
			sphere(p, "eel_glow", 0.035, q, seg=7, rings=5)
	# ledges for the shells, with a dry bit on each
	for x, y, r, h in ((-3.5, 2.05, 0.62, 0.30), (-0.7, 2.85, 0.58, 0.34), (3.6, 2.45, 0.58, 0.38), (-3.8, -1.0, 0.46, 0.24)):
		cyl(p, "rock", r, h + 0.3, (x, y, -0.3), n=7, rot=(0, 0, rnd(0, 50)), bevel=0.05, smooth=False, tint=0.9)
		for k in range(4):
			a = rnd(0, 6.28)
			sphere(p, "rock_wet", rnd(0.10, 0.18), (x + math.cos(a) * r, y + math.sin(a) * r, 0.05), scale=(1.1, 1, 0.8), seg=8, rings=6, smooth=False, bump=0.3)
	for x, y, h, r in ((-4.4, 0.6, 1.5, 0.30), (-4.7, -0.3, 0.8, 0.22), (4.6, 1.1, 1.8, 0.34), (4.8, 0.3, 0.9, 0.24), (-2.1, 3.5, 1.2, 0.26), (1.5, 3.6, 2.0, 0.36), (0.8, 3.5, 0.9, 0.22), (4.5, -2.6, 0.7, 0.22), (-4.6, -3.0, 0.9, 0.26)):
		spike(p, x, y, h, r)
	# weed, stars, anemones, a drowned lamp
	for x, y, h in ((-2.6, 3.4, 1.1), (2.6, 3.5, 1.4), (-4.7, 2.6, 0.9), (4.7, 3.0, 1.2), (-4.7, -2.0, 0.6)):
		weed(p, x, y, h, 5, "kelp")
	for x, y, s_ in ((-1.6, 1.0, 0.13), (3.6, -0.9, 0.11), (-2.4, -1.8, 0.12), (0.2, -2.4, 0.10), (-3.0, 0.6, 0.09)):
		starfish(p, (x, y, 0.03), s_, rnd(0, 70))
	for k in range(12):
		a = rnd(0.3, 2.8)
		q = V(math.cos(a) * 4.7, math.sin(a) * 3.8, 0)
		for m in range(5):
			sphere(p, ("coral", "coral_pink", "cream")[k % 3], rnd(0.04, 0.10), q + V(rnd(-0.2, 0.2), rnd(-0.15, 0.1), rnd(0.02, 0.5)), seg=7, rings=5)
	# the teeth of the face, from behind
	for x in (-2.35, -1.75, -0.25, 0.35):
		box(p, "flag_warm", (0.46, 0.30, 0.62), (x, -hd - 0.05, 0.14), (0, 0, rnd(-3, 3)), bevel=0.08, tint=rnd(0.8, 1.0))
	curb(p, hw, hd, "rock_wet", 1.75, -1.0, 0.25, 0.5, 0.7)
	lamp_at(p, -4.35, 2.55, 2.25, 1.6)
	lamp_at(p, 4.25, 2.85, 2.15, 1.6)
	done("room_reef", 0.7)


# ------------------------------------------------------------------ The Marigold: the hold
@room
def wreck():
	p = begin("room_wreck", 12)
	hw, hd = 5.6, 3.8
	boards(p, hw, hd, ("timber", "timber_dark", "wood_dark"), 0.40, 0.0, (0.55, 0.85))
	hullwall(p, hw, hd, 2.9, flare=0.60)
	# knees and beams overhead, along the back
	for x in (-3.7, -1.25, 1.25, 3.7):
		beam(p, V(x, hd + 0.35, 2.75), V(x, hd - 0.75, 2.75), 0.22, 0.24, "timber_dark")
		root(p, [(x, hd + 0.02, 1.75), (x, hd - 0.10, 2.25), (x, hd - 0.60, 2.62)], 0.11, 0.09, "timber_dark", 6)
	beam(p, V(-hw, hd - 0.70, 2.92), V(hw, hd - 0.70, 2.92), 0.24, 0.16, "timber")
	# cargo
	for x, y, z in ((-2.25, 2.75, 0), (-1.55, 2.80, 0), (-1.95, 2.15, 0), (-1.90, 2.70, 0.74)):
		barrel_on(p, (x, y, z), 1.02)
	for x, y, z, s_, r in ((2.25, 2.95, 0.30, 0.60, 8), (2.95, 2.90, 0.26, 0.52, -12), (2.45, 2.85, 0.86, 0.46, 24), (4.9, -1.6, 0.30, 0.60, 10), (4.95, -1.0, 0.24, 0.48, -20), (4.9, -1.5, 0.82, 0.42, 30)):
		crate(p, (x, y, z), s_, r)
	coil(p, (-4.6, -0.6, 0.03), 0.32, 5, 0.05)
	coil(p, (3.4, -2.8, 0.03), 0.26, 4, 0.05)
	# where they slept
	for x0, x1, y, col in ((-5.2, -3.1, 3.2, (0.42, 0.10, 0.07)), (0.0, 2.0, 3.35, (0.10, 0.25, 0.30)), (3.3, 5.2, 3.2, (0.55, 0.42, 0.16))):
		hammock(p, (x0, y, 1.95), (x1, y, 1.95), blanket=col)
	# the ladder up to the hatch
	for sx in (-1, 1):
		beam(p, V(-4.2 + sx * 0.36, -hd - 0.55, 2.2), V(-4.2 + sx * 0.36, -hd + 0.75, -0.02), 0.09, 0.12, "wood")
	for k in range(6):
		t = (k + 0.7) / 7
		beam(p, V(-4.60, -hd + 0.75 - 1.30 * t, 2.2 * t), V(-3.80, -hd + 0.75 - 1.30 * t, 2.2 * t), 0.10, 0.05, "wood")
	# loose things: a shoe, a bowl, a cork float, a net on a peg
	box(p, "leather", (0.13, 0.30, 0.09), (0.9, -0.9, 0.06), (0, 0, 40), bevel=0.03)
	box(p, "leather", (0.12, 0.15, 0.15), (0.99, -0.80, 0.12), (0, 0, 40), bevel=0.03)
	lathe(p, "cream", [(0.0, 0.0), (0.08, 0.0), (0.16, 0.07), (0.15, 0.08), (0.0, 0.03)], (-0.9, -1.9, 0.0), n=16)
	for x, y in ((-3.4, 2.4), (-3.0, 2.0), (4.1, 0.1)):
		float_ball(p, (x, y, 0.12), 0.13)
	for k in range(7):
		barnacles(p, (rnd(-5, 5), hd - 0.12, rnd(0.1, 0.7)), 5, 0.05, 0.2)
	for x in (-5.0, 1.0, 5.1):
		weed(p, x, hd - 0.35, rnd(0.5, 0.9), 4, "kelp")
	beam(p, V(-hw, -hd - 0.1, 0.02), V(-5.0, -hd - 0.1, 0.02), 0.26, 0.26, "timber_dark")
	beam(p, V(-3.4, -hd - 0.1, 0.02), V(hw, -hd - 0.1, 0.02), 0.26, 0.26, "timber_dark")
	lamp_at(p, -3.05, 2.9, 2.2, 1.7)
	lamp_at(p, 3.15, 2.9, 2.2, 1.7)
	done("room_wreck")


# ------------------------------------------------------------------ Gull Rocks: the nursery
def feather(p, x, y, yaw, L=0.34, z=0.02):
	d = V(math.cos(yaw), math.sin(yaw), 0)
	s = V(-d.y, d.x, 0)
	g = [[V(x, y, z) + d * L * (i / 7 - 0.5) + s * (j - 1) * 0.045 * math.sin(math.pi * min(1, i / 7 * 0.9 + 0.1)) + V(0, 0, 0.02 * abs(i / 7 - 0.5)) for j in range(3)] for i in range(8)]
	lay(p, "cloth_skin", g, crisp=lambda i, j: (0.72, 0.70, 0.66) if i < 5 else (0.20, 0.21, 0.24), out=lambda c: V(0, 0, 1))


@room
def gulls():
	p = begin("room_gulls", 13)
	hw, hd = 5.0, 4.2
	def earth(q):
		d = math.hypot(q.x - 0.2, q.y - 0.8)
		c = mix((0.34, 0.31, 0.26), (0.24, 0.24, 0.23), step(-0.2, 0.3, noise.noise(V(q.x * 0.6, q.y * 0.6, 4))))
		return mix((0.62, 0.57, 0.44), c, step(0.9, 2.2, d))
	ground(p, hw, hd, "sand_skin", earth, 0.05, seed=8.0)
	rockwall(p, hw, hd, 3.6, "rock", "rock_wet", 0.9, 0.7, 0.58)
	# ledges
	for x, y, r, h in ((-3.3, 2.35, 0.78, 0.26), (0.3, 2.95, 0.80, 0.34), (3.5, 2.15, 0.76, 0.28), (-1.5, 3.2, 0.7, 0.75), (2.0, 3.3, 0.6, 0.95), (-3.7, -1.3, 0.55, 0.16)):
		cyl(p, "rock", r, h + 0.3, (x, y, -0.3), n=8, rot=(0, 0, rnd(0, 45)), bevel=0.06, smooth=False, tint=rnd(0.85, 1.05))
	# the patch of day on the floor, and dust and down
	cyl(p, "shell_moon", 0.95, 0.012, (0.2, 0.75, 0.016), n=24, scale=(1.15, 0.85, 1.0))
	for k in range(26):
		a, r = rnd(0, 6.28), rnd(0.4, 3.9)
		x, y = math.cos(a) * r, math.sin(a) * r * 0.85
		feather(p, x, y, rnd(0, 6.28), rnd(0.22, 0.42))
	# old nests up on the ledges, grass coming down from the hole
	for x, y, z in ((-1.5, 3.2, 0.78), (2.0, 3.3, 0.98), (4.6, 0.7, 0.05)):
		for k in range(26):
			a = rnd(0, 6.28)
			r = rnd(0.22, 0.34)
			q = V(x + math.cos(a) * r, y + math.sin(a) * r, z + rnd(0.0, 0.12))
			tube(p, "straw_reed", [q, q + V(-math.sin(a), math.cos(a), rnd(-0.1, 0.1)) * 0.26], 0.012, n=3)
	for k in range(16):
		x = rnd(-2.0, 2.4)
		ivy(p, (x, hd - 0.10 + rnd(0, 0.15), 3.3 + rnd(-0.2, 0.2)), rnd(0.6, 1.5), 0.35, 14, 0.14)
	# what gulls bring home
	for x, y, fn in ((-4.2, 0.4, "spoon"), (-3.4, 0.6, "button"), (4.0, -1.4, "cup")):
		if fn == "spoon":
			tube(p, "steel", [V(x, y, 0.03), V(x + 0.26, y + 0.08, 0.03)], 0.014, n=5)
			sphere(p, "steel", 0.055, (x + 0.31, y + 0.095, 0.03), scale=(1.3, 1, 0.35), seg=9, rings=6)
		elif fn == "button":
			for m in range(5):
				cyl(p, "brass", 0.05, 0.015, (x + rnd(-0.3, 0.3), y + rnd(-0.3, 0.3), 0.02), n=10)
		else:
			lathe(p, "cream", [(0.0, 0.0), (0.06, 0.0), (0.09, 0.12), (0.08, 0.12), (0.05, 0.02), (0.0, 0.02)], (x, y, 0.01), n=14)
			torus(p, "cream", 0.045, 0.011, (x + 0.11, y, 0.07), rot=(90, 0, 0), seg=12, segr=4)
	for x, y, h, r in ((-4.6, -2.4, 0.8, 0.26), (4.6, 2.7, 1.3, 0.30), (-4.5, 3.4, 1.6, 0.32), (4.6, -2.8, 0.6, 0.24)):
		spike(p, x, y, h, r, "rock")
	curb(p, hw, hd, "rock", 1.1, 0.6, 0.2, 0.5, 0.7)
	lamp_at(p, -4.15, 2.75, 1.95, 1.5)
	done("room_gulls", 0.8)


# ------------------------------------------------------------------ The Sunken Garden: the cistern
@room
def garden():
	p = begin("room_garden", 14)
	hw, hd = 5.4, 4.4
	flags(p, hw, hd, "tile_sand", 0.92, 0.0, (0.55, 0.80), second="plank_teal")
	stonewall(p, hw, hd, 3.2, "marble_warm", "marble_warm", tint=(0.62, 0.90))
	# the walks stand out of a film of water, which the game lays over the floor (wet, in places.gd)
	def walk(x, y, w, d):
		nx_, ny_ = max(1, int(round(w / 0.62))), max(1, int(round(d / 0.62)))
		for i in range(nx_):
			for j in range(ny_):
				box(p, "marble_warm", (w / nx_ - 0.03, d / ny_ - 0.03, 0.12), (x - w / 2 + (i + 0.5) * w / nx_, y - d / 2 + (j + 0.5) * d / ny_, 0.015), bevel=0.025, tint=rnd(0.72, 0.98))
	walk(0, -2.6, 1.6, 3.4)
	walk(0, 2.6, 1.6, 2.2)
	walk(-3.1, 0.0, 3.2, 1.3)
	walk(3.1, 0.0, 3.2, 1.3)
	for sx in (-1, 1):
		for y in (2.5, -2.2):
			walk(sx * 3.9, y, 1.5, 1.4)
		walk(sx * 3.9, 1.0, 0.9, 1.6)
		walk(sx * 3.9, -1.1, 0.9, 1.2)
	# the pillars, with fish carved round them
	for sx in (-1, 1):
		for y in (1.6, -1.5):
			lathe(p, "marble_warm", [(0.40, 0.0), (0.40, 0.14), (0.31, 0.20), (0.27, 0.30), (0.25, 1.4), (0.26, 2.55), (0.36, 2.70), (0.44, 2.78), (0.44, 2.94)], (sx * 2.3, y, 0), n=16, smooth=False, tint=0.9)
			for k in range(8):
				a = k * math.tau / 8
				q = V(sx * 2.3 + math.cos(a) * 0.265, y + math.sin(a) * 0.265, 1.15 + 0.10 * math.sin(a * 2))
				sphere(p, "teal", 0.075, q, scale=(1.4, 0.5, 0.7), rot=(0, 0, math.degrees(a) + 90), seg=8, rings=5, smooth=False)
			box(p, "marble_warm", (0.98, 0.98, 0.18), (sx * 2.3, y, 3.03), bevel=0.04, tint=0.95)
		# half arches from the pillars at the back to the wall
		arch_stones(p, (sx * 2.3, 1.95, 0), (sx * 2.3, hd + 0.1, 0), 2.75, 0.55, 0.32, 0.40, "marble_warm", 8)
	# the basin
	c = V(0, 0.4, 0)
	lathe(p, "marble_warm", [(1.02, 0.0), (1.02, 0.10), (0.90, 0.16), (0.88, 0.46), (1.00, 0.54), (1.00, 0.64), (0.84, 0.64), (0.80, 0.50), (0.0, 0.42)], c, n=24, smooth=False, tint=0.95)
	cyl(p, "moon_water", 0.83, 0.02, c + V(0, 0, 0.55), n=22, tint=1.6)
	lathe(p, "bell_green", [(0.16, 0.42), (0.10, 0.60), (0.08, 0.95), (0.14, 1.02), (0.30, 1.10), (0.32, 1.16), (0.0, 1.10)], c, n=16, smooth=False)
	for k in range(4):
		a = math.radians(45 + 90 * k)
		sphere(p, "bell_green", 0.09, c + V(math.cos(a) * 0.92, math.sin(a) * 0.92, 0.70), scale=(1.3, 0.8, 0.9), rot=(0, 0, math.degrees(a)), seg=9, rings=6)
	# a picture in tiles on the back wall: a whale and waves
	for i in range(30):
		for j in range(11):
			u, v = (i + 0.5) / 30, (j + 0.5) / 11
			x = (u - 0.5) * 3.2
			z = 1.35 + (v - 0.5) * 1.15
			w_ = ((u - 0.45) / 0.27) ** 2 + ((v - 0.52) / 0.26) ** 2 < 1 or (0.68 < u < 0.86 and abs(v - 0.55 - (u - 0.68) * 0.9) < 0.12)
			box(p, "cream" if w_ else ("teal" if v < 0.30 + 0.09 * math.sin(u * 20) else "quilt_b"), (0.098, 0.03, 0.096), (x, hd - 0.015, z), bevel=0.0, tint=rnd(0.75, 1.15))
	for sx in (-1, 1):
		box(p, "marble_warm", (0.16, 0.16, 1.45), (sx * 1.72, hd - 0.04, 1.35), bevel=0.02)
	box(p, "marble_warm", (3.6, 0.18, 0.16), (0, hd - 0.04, 2.05), bevel=0.02)
	box(p, "marble_warm", (3.6, 0.18, 0.16), (0, hd - 0.04, 0.68), bevel=0.02)
	for x, y in ((-1.7, 3.3), (1.9, 3.4), (-4.9, 3.6), (4.9, 3.5), (-1.6, -3.6), (1.8, -3.5)):
		weed(p, x, y, rnd(0.4, 0.8), 4, "leaf_green", 0.12)
	for x, y in ((-1.4, -0.9), (1.5, 2.3), (4.6, 1.8), (-4.8, -0.7)):
		for m in range(3):
			cyl(p, "leaf_green", rnd(0.13, 0.22), 0.01, (x + rnd(-0.3, 0.3), y + rnd(-0.3, 0.3), 0.046), n=12)
		sphere(p, "coral_pink", 0.07, (x, y, 0.08), scale=(1, 1, 0.8), seg=8, rings=5)
	steps_out(p, hd, 1.7, "marble_warm")
	curb(p, hw, hd, "marble_warm", 1.0, 0.0, 0.30, 0.40, 0.66)
	lamp_at(p, -4.0, 3.75, 2.35, 1.7)
	lamp_at(p, 4.0, 3.75, 2.35, 1.7)
	done("room_garden", 0.5)


# ------------------------------------------------------------------ The Drowned Light: the bottom of the tower
@room
def drowned():
	p = begin("room_drowned", 15)
	hw, hd = 4.9, 4.4
	flags(p, hw, hd, "flag_grey", 0.88, 0.0, (0.60, 0.95))
	holes = [(1, -0.95, 0.95, -0.1, 1.95)]
	stonewall(p, hw, hd, 3.4, "lh_grey", "lh_base", holes=holes, tint=(0.60, 0.95), mats=("lh_grey", "lh_grey", "lh_base", "lh_warm"))
	# the store cupboard at the back, with a round arch
	for k in range(9):
		a = math.radians(k * 180 / 8)
		box(p, "lh_warm", (0.34, 0.60, 0.40), (math.cos(a) * 1.08, hd + 0.18, 1.35 + math.sin(a) * 0.92), (0, 90 - math.degrees(a), 0), bevel=0.04, tint=rnd(0.8, 1.05))
	for sx in (-1, 1):
		for k in range(4):
			box(p, "lh_warm", (0.36, 0.60, 0.33), (sx * 1.10, hd + 0.18, 0.16 + 0.34 * k), bevel=0.04, tint=rnd(0.8, 1.05))
	box(p, "coal", (2.2, 0.1, 2.4), (0, hd + 0.95, 1.1), bevel=0.0)
	at(p, 0, hd + 0.62, 0, 0, lambda: shelf(p, 1.9, 2, 0.52, 0.72, 0.34, pots_(("terracotta", "cream", "teal"))))
	# four steps of a stair, and then none
	for k in range(4):
		box(p, "lh_warm", (1.25, 0.46, 0.26 * (k + 1)), (3.9, 0.9 + 0.46 * k, 0.13 * (k + 1)), bevel=0.03, tint=rnd(0.8, 1.0))
	for k in range(7):
		box(p, "lh_grey", (rnd(0.3, 0.6), rnd(0.3, 0.5), rnd(0.18, 0.3)), (3.6 + rnd(-0.7, 0.7), 3.2 + rnd(-0.5, 0.6), rnd(0.1, 0.5)), (rnd(-30, 30), rnd(-30, 30), rnd(0, 90)), bevel=0.04, tint=rnd(0.7, 1.0))
	# his things
	for x, y in ((-3.9, 2.8), (-3.4, 3.35), (-4.2, 3.5)):
		barrel_on(p, (x, y, 0), 0.98)
	at(p, -1.9, 2.9, 0, 6, lambda: table(p, 1.3, 0.75))
	lathe(p, "cream", [(0.0, 0.0), (0.05, 0.0), (0.065, 0.10), (0.055, 0.10), (0.0, 0.02)], (-1.7, 2.85, 0.82), n=12)
	box(p, "quilt_a", (0.30, 0.22, 0.06), (-2.2, 2.95, 0.85), (0, 0, 12), bevel=0.01)
	at(p, -1.1, 2.4, 0.18, 70, lambda: at(p, 0, 0, 0, 0, lambda: chair(p)))
	# a coat on a hook by the door
	at(p, -4.72, 0.9, 0, 90, lambda: robe(p, [(0.05, 2.02), (0.20, 1.95), (0.24, 1.60), (0.27, 1.10), (0.32, 0.75)], lambda u, v: (0.10, 0.13, 0.18) if (u * 20) % 5 > 0.3 else (0.45, 0.33, 0.12), 8, 0.03, 1, 0.5, nu=30))
	cyl(p, "brass_old", 0.03, 0.10, (-4.85, 0.9, 2.05), n=8, rot=(0, 90, 0))
	for sx in (0, 1):
		box(p, "boot", (0.15, 0.30, 0.10), (-4.3, 0.75 + sx * 0.24, 0.05), (0, 0, 80 + 8 * sx), bevel=0.03)
		cyl(p, "boot", 0.085, 0.28, (-4.38, 0.75 + sx * 0.24, 0.06), n=9)
	# claw marks, and the violet that was left in them
	for k in range(5):
		x = 1.75 + k * 0.30
		pts = [V(x + 0.10 * math.sin(t * 3) + 0.5 * t, hd - 0.03, 2.9 - 2.0 * t) for t in [i / 8 for i in range(9)]]
		tube(p, "coal", pts, [0.02 + 0.05 * math.sin(math.pi * i / 8) for i in range(9)], n=5)
		tube(p, "eye", [q + V(0, -0.045, 0) for q in pts[2:7]], [0.005, 0.014, 0.017, 0.014, 0.005], n=4)
	# round the walls: rope, oars, oil cans, a cracked lens
	coil(p, (4.2, -1.6, 0.03), 0.32, 5, 0.05)
	for k in range(3):
		tube(p, "wood", [V(-4.7 + 0.12 * k, -0.4 - 0.25 * k, 0.0), V(-4.85, -0.2 - 0.28 * k, 2.1)], 0.032, n=7)
		box(p, "wood_teal", (0.16, 0.035, 0.55), (-4.84, -0.2 - 0.28 * k, 2.0), (4, -4, 90), bevel=0.015)
	for x, y in ((-4.2, -2.2), (-3.75, -2.35), (-4.05, -1.75)):
		lathe(p, "brass_old", [(0.0, 0.0), (0.16, 0.0), (0.17, 0.30), (0.06, 0.42), (0.06, 0.50), (0.0, 0.50)], (x, y, 0), n=14, smooth=False)
	for k in range(5):
		sphere(p, "lens", rnd(0.05, 0.12), (rnd(1.0, 3.4), rnd(-2.8, -1.0), 0.03), scale=(1.3, 1, 0.3), seg=6, rings=4, smooth=False)
	at(p, 0.0, -0.4, 0, 0, lambda: rug(p, 2.2, 1.6, (0.13, 0.24, 0.26), (0.40, 0.30, 0.14), (0.30, 0.08, 0.06)))
	steps_out(p, hd, 1.4, "lh_base", 3, 0.4)
	curb(p, hw, hd, "lh_base", 0.95, 0.4, 0.28, 0.40, 0.66)
	lamp_at(p, -3.0, 3.75, 2.25, 1.7)
	lamp_at(p, 2.9, 3.75, 2.20, 1.6)
	done("room_drowned")


# ------------------------------------------------------------------ Heron Point: Osk's kitchen
@room
def heron():
	p = begin("room_heron", 16)
	hw, hd = 5.2, 4.0
	boards(p, hw, hd, ("wood", "timber", "wood_pale"), 0.38, 0.0, (0.60, 0.88))
	holes = [(0, -0.2, 1.0, 1.1, 2.0), (2, -1.0, 0.2, 1.1, 2.0)]
	stonewall(p, hw, hd, 3.2, "lh_warm", "lh_cream", holes=holes, tint=(0.72, 0.98), mats=("lh_warm", "lh_warm", "lh_cream"))
	at(p, -hw - 0.10, 1.52, 1.55, 0, lambda: sash(p, (0, 0, 0), (1, 0, 0), 1.15, 0.86))
	at(p, hw + 0.10, 1.52, 1.55, 0, lambda: sash(p, (0, 0, 0), (-1, 0, 0), 1.15, 0.86))
	# the clockwork that turns the lamp: a frame, a great wheel, a weight on a chain
	for sx in (-1, 1):
		beam(p, V(sx * 2.35, 2.55, -0.02), V(sx * 2.35, 2.55, 2.75), 0.20, 0.20, "timber_dark", (0, 1, 0), (0.12, 0.55))
	beam(p, V(-2.55, 2.55, 2.70), V(2.55, 2.55, 2.70), 0.22, 0.22, "timber_dark", straps=(0.1, 0.5, 0.9))
	box(p, "timber_dark", (4.6, 0.12, 1.9), (0, 3.2, 1.45), bevel=0.02, tint=0.6)
	gear(p, (0, 2.95, 1.62), 0.92, 0.12, 30, "brass_old", spokes=6)
	gear(p, (-1.32, 2.85, 2.05), 0.42, 0.10, 16, "brass", spokes=5)
	gear(p, (1.30, 2.85, 2.10), 0.38, 0.10, 15, "brass", spokes=5)
	tube(p, "brass", [V(0, 3.0, 1.62), V(0, 2.55, 1.62)], 0.06, n=10)
	tube(p, "brass_old", [V(0, 3.05, 2.5), V(0, 3.05, 3.4)], 0.07, n=10)
	for sx in (-1, 1):
		tube(p, "rope", [V(sx * 0.95, 2.72, 2.65), V(sx * 0.95, 2.72, 0.95 if sx < 0 else 1.35)], 0.022, n=5)
		lathe(p, "iron", [(0.0, 0.0), (0.12, 0.02), (0.13, 0.36), (0.05, 0.44), (0.0, 0.44)], (sx * 0.95, 2.72, 0.52 if sx < 0 else 0.92), n=14, smooth=False)
	# a dial with a heron for a hand
	cyl(p, "cream", 0.30, 0.04, (0, 2.42, 2.36), n=24, rot=(90, 0, 0))
	torus(p, "brass", 0.31, 0.03, (0, 2.42, 2.36), rot=(90, 0, 0), seg=24, segr=6)
	for k in range(12):
		a = k * math.tau / 12
		box(p, "timber_dark", (0.018, 0.02, 0.05), (math.sin(a) * 0.25, 2.37, 2.36 + math.cos(a) * 0.25), (0, math.degrees(a), 0), bevel=0.0)
	tube(p, "quilt_a", [V(0, 2.36, 2.36), V(0.12, 2.36, 2.50)], [0.02, 0.008], n=5)
	# kitchen things
	at(p, -4.3, 1.75, 0, 20, lambda: stove(p))
	lathe(p, "brass_old", [(0.0, 0.0), (0.16, 0.0), (0.18, 0.10), (0.12, 0.20), (0.0, 0.22)], (-4.35, 1.55, 0.98), n=16)
	tube(p, "brass_old", [V(-4.20, 1.48, 1.05), V(-4.06, 1.42, 1.15), V(-4.00, 1.40, 1.20)], [0.035, 0.025, 0.02], n=7)
	at(p, 4.25, 1.55, 0, 0, lambda: bed(p, 1.10, 2.15, (0.12, 0.28, 0.30), (0.52, 0.36, 0.12), (0.46, 0.13, 0.09)))
	at(p, 1.3, -1.1, 0, 12, lambda: table(p, 1.35, 0.95))
	at(p, 0.45, -1.35, 0, -70, lambda: chair(p))
	at(p, 2.25, -0.7, 0, 0, lambda: stool(p))
	for x, y in ((1.10, -1.0), (1.55, -1.25)):
		lathe(p, "cream", [(0.0, 0.0), (0.05, 0.0), (0.062, 0.10), (0.052, 0.10), (0.0, 0.02)], (x, y, 0.82), n=12)
	sphere(p, "rope", 0.16, (1.55, -0.85, 0.90), scale=(1.3, 0.9, 0.62), seg=12, rings=8)
	box(p, "wood_pale", (0.44, 0.30, 0.03), (1.55, -0.85, 0.83), (0, 0, 20), bevel=0.01)
	# herons, everywhere
	for x, z, w, t in ((-4.35, 2.35, 0.50, 1), (-3.72, 1.90, 0.42, -1), (-3.62, 2.52, 0.40, 1), (-4.45, 1.55, 0.34, -1), (3.55, 2.45, 0.46, -1), (4.20, 2.55, 0.42, 1), (4.75, 2.10, 0.38, -1), (3.10, 1.90, 0.40, 1), (3.68, 1.86, 0.36, 1)):
		picture(p, (x, hd - 0.03, z), (0, -1, 0), w, w * 1.2, heronpic(t))
	for y, z, w, t in ((-0.6, 1.45, 0.42, 1), (0.05, 1.75, 0.38, -1), (3.15, 2.2, 0.46, 1)):
		picture(p, (-hw + 0.03, y, z), (1, 0, 0), w, w * 1.2, heronpic(t))
	# a line of herring over the stove, boots, a net, wood
	tube(p, "rope", sag((-4.9, 2.9, 2.35), (-2.7, 3.3, 2.45), 0.15, 9), 0.012, n=4)
	for k in range(6):
		t = 0.12 + 0.14 * k
		q = V(-4.9 + 2.2 * t, 2.9 + 0.4 * t, 2.35 + 0.1 * t - 0.6 * t * (1 - t))
		sphere(p, "steel", 0.05, q - V(0, 0, 0.17), scale=(0.7, 0.45, 2.6), seg=8, rings=7)
		box(p, "steel", (0.09, 0.012, 0.06), q - V(0, 0, 0.32), bevel=0.0)
	at(p, -0.7, 0.35, 0, 0, lambda: rug(p, 2.7, 1.7, (0.44, 0.14, 0.09), (0.12, 0.26, 0.28), (0.60, 0.47, 0.24), 1))
	at(p, -4.75, -0.15, 0, 90, lambda: shelf(p, 1.3, 2, 0.46, 0.45, 0.30, pots_(("terracotta", "cream", "teal"))))
	for sx in (0, 1):
		cyl(p, "bell_green", 0.09, 0.40, (3.0 + 0.24 * sx, -3.1, 0.0), n=10)
		box(p, "bell_green", (0.17, 0.32, 0.11), (3.0 + 0.24 * sx, -3.2, 0.055), bevel=0.04)
	coil(p, (4.6, -2.5, 0.03), 0.26, 4, 0.05)
	for k in range(6):
		cyl(p, "wood_dark", 0.08, 0.55, (-4.9 + 0.17 * (k % 3), 0.62, 0.09 + 0.15 * (k // 3)), n=8, rot=(90, 0, 0))
	box(p, "timber_dark", (1.7, 0.5, 0.08), (-1.8, -hd - 0.28, -0.03), bevel=0.02)
	curb(p, hw, hd, "lh_base", 1.0, -1.8, 0.24, 0.40, 0.66)
	lamp_at(p, -2.95, 3.35, 2.2, 1.7)
	lamp_at(p, 3.0, 3.35, 2.2, 1.7)
	done("room_heron")


# ------------------------------------------------------------------ The cove: the raiders' strongroom
@room
def cove():
	p = begin("room_cove", 17)
	hw, hd = 4.9, 3.8
	def dirt(q):
		c = mix((0.27, 0.20, 0.14), (0.17, 0.13, 0.10), step(-0.25, 0.3, noise.noise(V(q.x * 0.7, q.y * 0.7, 9))))
		return mix((0.08, 0.06, 0.05), c, step(0.7, 1.7, math.hypot(q.x - 3.9, q.y + 1.3)))
	ground(p, hw, hd, "sand_skin", dirt, 0.05, seed=5.0)
	plankwall(p, hw, hd, 2.8, "wood_dark", "timber_dark", tints=(0.55, 0.95), every=1.5, holes=[(1, -1.75, 1.75, -0.1, 2.35)])
	# the iron door
	box(p, "iron", (3.4, 0.22, 2.30), (0, hd + 0.02, 1.15), bevel=0.03, tint=1.7)
	for x in (-1.62, -0.75, 0.75, 1.62):
		box(p, "iron", (0.13, 0.10, 2.30), (x, hd - 0.12, 1.15), bevel=0.02, tint=2.3)
		for k in range(7):
			sphere(p, "brass_old", 0.035, (x, hd - 0.18, 0.18 + 0.33 * k), seg=7, rings=5)
	for z in (0.10, 2.20):
		box(p, "iron", (3.4, 0.10, 0.15), (0, hd - 0.12, z), bevel=0.02, tint=2.3)
	skull(p, (0, hd - 0.20, 1.92), 1.4)
	for sx in (-1, 1):
		tube(p, "bone", [V(-0.42, hd - 0.17, 1.68 - 0.10 * sx), V(0.42, hd - 0.17, 1.68 + 0.10 * sx)], 0.035, n=7)
	box(p, "timber_dark", (3.5, 0.55, 0.42), (0, hd - 0.45, 0.20), bevel=0.03)
	# racks of lamps in cages, all of them dark
	def cage(x, y, z, s_=1.0):
		lathe(p, "brass_old", [(0.0, 0.0), (0.085, 0.0), (0.095, 0.03), (0.0, 0.03)], (x, y, z), n=12, smooth=False)
		lathe(p, "glass_cold", [(0.055, 0.03), (0.090, 0.10), (0.080, 0.20), (0.045, 0.24)], (x, y, z), n=12)
		lathe(p, "brass_old", [(0.075, 0.23), (0.05, 0.28), (0.0, 0.31)], (x, y, z), n=12, smooth=False)
		for k in range(8):
			a = k * math.tau / 8
			tube(p, "iron", [V(x + math.cos(a) * 0.15 * s_, y + math.sin(a) * 0.15 * s_, z), V(x + math.cos(a) * 0.15 * s_, y + math.sin(a) * 0.15 * s_, z + 0.30), V(x, y, z + 0.40)], 0.010, n=4)
		for zz in (0.0, 0.18):
			torus(p, "iron", 0.15 * s_, 0.010, (x, y, z + zz), seg=14, segr=4)
	def lampshelf(w):
		def fill(p, x, z, k):
			return 0.38
		shelf(p, w, 3, 0.62, 0.28, 0.42, fill)
	at(p, -4.5, 1.65, 0, 90, lambda: lampshelf(2.2))
	for k in range(3):
		for m in range(5):
			cage(-4.5, 0.78 + 0.43 * m, 0.31 + 0.62 * k)
	at(p, 3.2, 3.4, 0, 0, lambda: lampshelf(2.0))
	for k in range(3):
		for m in range(4):
			cage(2.50 + 0.46 * m, 3.4, 0.31 + 0.62 * k)
	at(p, -3.2, 3.4, 0, 0, lambda: lampshelf(2.0))
	for k in range(3):
		for m in range(4):
			cage(-3.90 + 0.46 * m, 3.4, 0.31 + 0.62 * k)
	# the pot of fire
	c = V(3.9, -1.3, 0)
	lathe(p, "iron", [(0.14, 0.40), (0.34, 0.52), (0.42, 0.74), (0.40, 0.78), (0.0, 0.66)], c, n=16, smooth=False)
	for k in range(3):
		a = math.radians(90 + 120 * k)
		tube(p, "iron", [c + V(math.cos(a) * 0.22, math.sin(a) * 0.22, 0.52), c + V(math.cos(a) * 0.40, math.sin(a) * 0.40, 0.0)], 0.030, n=6)
	for k in range(9):
		a, r = rnd(0, 6.28), rnd(0.0, 0.26)
		sphere(p, "coal" if k % 3 else "fire_eye", rnd(0.06, 0.11), c + V(math.cos(a) * r, math.sin(a) * r, 0.74), seg=7, rings=5, smooth=False)
	for k in range(6):
		a = k * 1.05
		r = 0.13
		q = c + V(math.cos(a) * r, math.sin(a) * r, 0.76)
		tube(p, "fire_eye", [q, q + V(0.03 * math.sin(k), 0.02, 0.18), q + V(-0.02, 0.01, 0.36 + 0.10 * (k % 2))], [0.07, 0.05, 0.004], n=6)
	# crates, powder, rope, a hat, a chart table with a knife in it
	for x, y, z, s_, r in ((4.35, 2.55, 0.28, 0.56, 12), (4.35, 1.95, 0.24, 0.48, -14), (4.35, 2.4, 0.78, 0.42, 30), (-4.3, -2.9, 0.30, 0.60, 8)):
		crate(p, (x, y, z), s_, r)
	barrel_on(p, (-3.5, -2.9, 0), 1.0)
	at(p, 0.6, 1.0, 0, -8, lambda: rug(p, 2.8, 1.7, (0.36, 0.05, 0.04), (0.10, 0.08, 0.08), (0.50, 0.36, 0.12)))
	coil(p, (-1.8, 1.6, 0.03), 0.28, 5, 0.05)
	for k in range(3):
		sphere(p, "iron", 0.14, (1.9 + 0.30 * (k % 2), 1.9 + 0.26 * (k // 2), 0.13), seg=12, rings=8)
	bunting(p, (-4.6, hd - 0.15, 2.75), (4.6, hd - 0.15, 2.75), 11, 0.32, 0.30)
	for sx in (-1, 1):
		beam(p, V(-0.8 + sx * 0.36, -hd - 0.60, 2.0), V(-0.8 + sx * 0.36, -hd + 0.05, -0.02), 0.09, 0.12, "wood")
	for k in range(5):
		t = (k + 0.7) / 6
		beam(p, V(-1.20, -hd + 0.05 - 0.65 * t, 2.0 * t), V(-0.40, -hd + 0.05 - 0.65 * t, 2.0 * t), 0.10, 0.05, "wood")
	for a_, b_ in ((-hw, -1.7), (0.1, hw)):
		beam(p, V(a_, -hd - 0.1, 0.04), V(b_, -hd - 0.1, 0.04), 0.26, 0.26, "timber_dark")
	done("room_cove")


# ------------------------------------------------------------------ Kite Cliffs: the loft
def paperkite(p, c, w, h, a, b, tail=5, lean=0.0, kind="diamond"):
	c = V(c)
	r = Matrix.Rotation(math.radians(lean), 3, 'Y')
	pt = lambda x, z, y=0.0: c + r @ V(x, y, z)
	if kind == "box":
		for z0 in (-h * 0.42, h * 0.14):
			for k in range(4):
				a0, a1 = math.radians(45 + 90 * k), math.radians(135 + 90 * k)
				g = [[pt(math.cos(q) * w * 0.5, z0 + (h * 0.28) * j, math.sin(q) * w * 0.5) for j in (0, 1)] for q in (a0, a1)]
				for sg in (0.004, -0.004):
					lay(p, "cloth_skin", [[q + V(0, sg, 0) for q in row] for row in g], crisp=lambda i, j, k=k: a if k % 2 else b, out=lambda n_, sg=sg: V(0, -1 if sg < 0 else 1, 0))
		for k in range(4):
			q = math.radians(45 + 90 * k)
			tube(p, "wood_pale", [pt(math.cos(q) * w * 0.5, -h * 0.5, math.sin(q) * w * 0.5), pt(math.cos(q) * w * 0.5, h * 0.5, math.sin(q) * w * 0.5)], 0.012, n=4)
		return
	quads = [((0, h * 0.42), (w * 0.5, 0.10 * h)), ((w * 0.5, 0.10 * h), (0, -h * 0.58)), ((0, -h * 0.58), (-w * 0.5, 0.10 * h)), ((-w * 0.5, 0.10 * h), (0, h * 0.42))]
	for k, (u, v) in enumerate(quads):
		for sg in (-1, 1):
			lay(p, "cloth_skin", [[pt(0, 0.10 * h, 0.012 * sg + 0.05), pt(0, 0.10 * h, 0.012 * sg + 0.05)], [pt(u[0], u[1], 0.012 * sg), pt(v[0], v[1], 0.012 * sg)]], crisp=lambda i, j, k=k: a if k % 2 else b, out=lambda n_, sg=sg: V(0, sg, 0))
	tube(p, "wood_pale", [pt(0, h * 0.42), pt(0, -h * 0.58)], 0.014, n=4)
	tube(p, "wood_pale", [pt(-w * 0.5, 0.10 * h), pt(w * 0.5, 0.10 * h)], 0.012, n=4)
	pts = [pt(0.10 * math.sin(i * 0.9), -h * 0.58 - i * 0.11) for i in range(tail + 3)]
	tube(p, "rope", pts, 0.008, n=3)
	for q in pts[2::2]:
		for sx in (-1, 1):
			box(p, "quilt_a" if sx > 0 else "quilt_b", (0.10, 0.012, 0.06), q + V(sx * 0.05, 0, 0), (0, sx * 20, 0), bevel=0.0)


@room
def kites():
	p = begin("room_kites", 18)
	hw, hd = 5.4, 4.0
	boards(p, hw, hd, ("wood_pale", "wood", "timber"), 0.38, 0.0, (0.62, 0.92), across=True)
	plankwall(p, hw, hd, 3.2, "wood", "timber", tints=(0.62, 0.98), every=1.8, rail=1.25, holes=[(1, -0.75, 0.75, 1.55, 2.75)])
	# the round window at the back, full of sky
	sash(p, (0, hd + 0.10, 2.15), (0, -1, 0), 1.45, 1.15, "shell_moon", "timber_gold", (2, 1))
	# rafters
	for x in (-4.2, -1.4, 1.4, 4.2):
		beam(p, V(x, hd + 0.3, 3.30), V(x, hd - 0.9, 3.42), 0.14, 0.18, "timber_dark")
	# where the pipes hang from
	beam(p, V(-3.9, 2.35, 2.55), V(3.9, 2.35, 2.55), 0.13, 0.13, "timber")
	for sx in (-1, 1):
		beam(p, V(sx * 3.9, 2.35, 0.0), V(sx * 3.9, 2.35, 2.60), 0.13, 0.13, "timber", (0, 1, 0))
	T, R_, Y, C, N_ = (0.10, 0.33, 0.33), (0.55, 0.13, 0.08), (0.70, 0.46, 0.13), (0.74, 0.66, 0.50), (0.12, 0.16, 0.26)
	for c, w, h, a, b, l, k in (((-4.3, 3.5, 2.35), 0.95, 1.15, R_, C, 14, "diamond"), ((-3.0, 3.6, 2.75), 0.80, 0.95, T, Y, -10, "diamond"), ((-1.75, 3.55, 2.45), 0.62, 0.85, N_, C, 8, "box"), ((1.75, 3.6, 2.6), 0.85, 1.05, Y, R_, 12, "diamond"),
			((3.05, 3.5, 2.75), 0.65, 0.90, T, C, -8, "box"), ((4.35, 3.5, 2.3), 0.90, 1.10, N_, Y, -14, "diamond"), ((-5.1, 1.2, 2.0), 0.7, 0.85, T, R_, 0, "box"), ((5.1, 1.5, 1.95), 0.6, 0.85, R_, C, 0, "box")):
		paperkite(p, c, w, h, a, b, 4, l, k)
	# Doris: a kite in the shape of a cow
	c = V(0.1, 3.35, 3.25)
	for (x, z, sx, sz) in ((0, 0, 0.55, 0.26), (0.55, 0.16, 0.20, 0.17)):
		sphere(p, "cream", 1.0, c + V(x, 0, z), scale=(sx, 0.05, sz), seg=16, rings=8)
	for x, z, s_ in ((-0.22, 0.06, 0.13), (0.12, -0.06, 0.15), (0.34, 0.10, 0.08), (0.62, 0.20, 0.07)):
		sphere(p, "timber_dark", 1.0, c + V(x, -0.035, z), scale=(s_, 0.03, s_ * 0.8), seg=10, rings=6)
	for x in (-0.38, -0.20, 0.20, 0.36):
		box(p, "cream", (0.08, 0.04, 0.30), c + V(x, 0, -0.34), bevel=0.01)
	for sx in (-1, 1):
		tube(p, "bone", [c + V(0.55 + sx * 0.09, 0, 0.30), c + V(0.55 + sx * 0.16, 0, 0.42)], [0.025, 0.006], n=5)
	tube(p, "rope", [c + V(-0.55, 0, 0.08), c + V(-0.75, 0, -0.10), c + V(-0.72, 0, -0.32)], [0.02, 0.015, 0.03], n=5)
	# the sewing machine and half a wing
	at(p, 4.2, -0.7, 0, 0, lambda: table(p, 1.3, 1.0, 0.78, "wood"))
	c = V(4.05, -0.55, 0.82)
	box(p, "iron", (0.62, 0.22, 0.05), c + V(0, 0, 0.02), bevel=0.01)
	box(p, "iron", (0.12, 0.15, 0.32), c + V(0.22, 0, 0.18), bevel=0.03)
	box(p, "iron", (0.56, 0.13, 0.11), c + V(0.0, 0, 0.34), bevel=0.03)
	box(p, "iron", (0.09, 0.12, 0.20), c + V(-0.22, 0, 0.24), bevel=0.02)
	torus(p, "brass", 0.11, 0.018, c + V(0.33, 0, 0.30), rot=(0, 90, 0), seg=16, segr=5)
	wing = [[V(4.55 - 2.3 * u, -0.95 - 0.55 * u - 0.5 * v * (1 - 0.4 * u), 0.86 - 0.80 * min(1, u * 1.5) + 0.03 * math.sin(v * 9)) for v in [j / 6 for j in range(7)]] for u in [i / 16 for i in range(17)]]
	lay(p, "cloth_skin", wing, crisp=lambda i, j: C if i % 4 else (0.50, 0.38, 0.22), out=lambda n_: V(0, 0, 1))
	at(p, 3.3, -0.2, 0, 60, lambda: stool(p))
	# rolls of cloth, reels of line, a glue pot
	def rolls(p, x, z, k):
		cyl(p, ("quilt_a", "quilt_b", "sail_amber", "cream", "teal")[int(rnd(0, 4.99))], 0.10, 0.34, (x + 0.10, 0.17, z + 0.10), n=12, rot=(90, 0, 0))
		return 0.22
	at(p, -4.75, 1.4, 0, 90, lambda: shelf(p, 1.9, 3, 0.36, 0.35, 0.36, rolls))
	for x, y in ((-4.5, -0.6), (-4.1, -0.9), (-4.55, -1.15)):
		for z in (0.0, 0.26):
			cyl(p, "wood", 0.19, 0.035, (x, y, z), n=16)
		cyl(p, "rope", 0.13, 0.23, (x, y, 0.03), n=14)
	for k in range(9):
		box(p, ("quilt_a", "sail_amber", "teal", "cream")[k % 4], (rnd(0.12, 0.3), rnd(0.1, 0.2), 0.008), (rnd(-2.4, 2.6), rnd(-2.6, 1.6), 0.008), (0, 0, rnd(0, 90)), bevel=0.0)
	at(p, -0.6, -0.2, 0, 0, lambda: rug(p, 2.5, 1.7, (0.12, 0.30, 0.31), (0.60, 0.40, 0.12), (0.64, 0.56, 0.42), 1))
	for k in range(4):
		tube(p, "wood_pale", [V(5.0 - 0.12 * k, 2.6 - 0.1 * k, 0), V(5.25, 2.8 - 0.16 * k, 2.4)], 0.018, n=5)
	box(p, "timber_dark", (1.7, 0.5, 0.08), (1.6, -hd - 0.28, -0.03), bevel=0.02)
	for a_, b_ in ((-hw, 0.7), (2.5, hw)):
		beam(p, V(a_, -hd - 0.1, 0.06), V(b_, -hd - 0.1, 0.06), 0.22, 0.26, "timber")
	lamp_at(p, -3.25, 3.3, 2.05, 1.6)
	lamp_at(p, 3.35, 3.3, 2.05, 1.6)
	done("room_kites")


# ------------------------------------------------------------------ Stormhead: the oil cellar
@room
def stormhead():
	p = begin("room_stormhead", 19)
	hw, hd = 5.2, 4.0
	flags(p, hw, hd, "lh_base", 0.95, 0.0, (0.62, 1.0))
	stonewall(p, hw, hd, 3.0, "lh_grey", "lh_base", tint=(0.55, 0.90), mats=("lh_grey", "lh_base", "lh_base"), row=0.42, blen=0.72)
	# a vault of ribs over the tanks
	for x in (-4.8, -2.4, 0.0, 2.4, 4.8):
		for k in range(5):
			a = math.radians(8 + 17 * k)
			box(p, "lh_grey", (0.42, 0.44, 0.40), (x, hd + 0.05 - 1.5 * (1 - math.cos(a)), 1.7 + 1.35 * math.sin(a)), (90 - math.degrees(a), 0, 0), bevel=0.05, tint=rnd(0.65, 0.9))
		box(p, "lh_grey", (0.46, 0.42, 1.75), (x, hd - 0.12, 0.85), bevel=0.05, tint=0.75)
	# four tanks, numbered, with a glass up the side that shows what is in them
	fill_ = (("quilt_b", 0.75), ("glass", 0.62), ("coal", 0.08), ("glass", 0.80))
	for i, x in enumerate((-3.6, -1.2, 1.2, 3.6)):
		c = V(x, hd - 0.85, 0)
		lathe(p, "bell_green" if i % 2 else "brass_old", [(0.0, 0.18), (0.66, 0.18), (0.72, 0.28), (0.72, 1.70), (0.62, 1.92), (0.30, 2.06), (0.14, 2.10), (0.14, 2.22), (0.0, 2.22)], c, n=22, smooth=False, tint=0.85)
		for z in (0.34, 1.0, 1.64):
			torus(p, "brass", 0.735, 0.030, c + V(0, 0, z), seg=26, segr=5)
			for k in range(9):
				a = -math.pi * (k + 0.5) / 9
				sphere(p, "brass", 0.026, c + V(math.cos(a) * 0.77, math.sin(a) * 0.77, z), seg=6, rings=4)
		for k in range(3):
			a = math.radians(-150 + 60 * k)
			cyl(p, "iron", 0.07, 0.20, c + V(math.cos(a) * 0.5, math.sin(a) * 0.5, 0), n=8)
		# the gauge
		tube(p, "glass_cold", [c + V(0.42, -0.64, 0.46), c + V(0.42, -0.64, 1.50)], 0.045, n=8)
		mt, hh = fill_[i]
		tube(p, mt, [c + V(0.42, -0.66, 0.46), c + V(0.42, -0.66, 0.46 + 1.04 * hh)], 0.042, n=8)
		for z in (0.44, 1.52):
			cyl(p, "brass", 0.06, 0.06, c + V(0.42, -0.64, z - 0.03), n=10)
		# its number, in dots of brass
		cyl(p, "cream", 0.20, 0.03, c + V(-0.18, -0.735, 1.32), n=20, rot=(76, 0, -14))
		for m in range(i + 1):
			sphere(p, "quilt_a", 0.034, c + V(-0.18 + (m % 2) * 0.13 - (0.065 if i else 0.0), -0.775, 1.32 + (0.055 if m < 2 else -0.075) if i > 1 else 1.32), seg=8, rings=5)
		# its pipe: down, forward to where the valve goes, and into the long one
		tube(p, "brass", [c + V(0, -0.62, 0.42), c + V(0, -0.86, 0.42), c + V(0, -0.95, 0.36), c + V(0, -0.95, 0.10)], 0.065, n=9)
		torus(p, "brass_old", 0.085, 0.022, c + V(0, -0.76, 0.42), rot=(90, 0, 0), seg=14, segr=5)
	y = hd - 1.95
	tube(p, "brass_old", [V(-3.6, y + 0.15, 0.10), V(4.35, y + 0.15, 0.10), V(4.55, y + 0.15, 0.20), V(4.55, y + 0.15, 0.6), V(4.55, y + 0.4, 0.9), V(4.55, hd - 0.1, 1.2), V(4.55, hd - 0.1, 3.3)], 0.055, n=8)
	for x in (-2.4, 0.0, 2.4, 4.0):
		torus(p, "brass", 0.075, 0.018, (x, y + 0.15, 0.10), rot=(0, 90, 0), seg=12, segr=5)
	# the little burner in the corner
	c = V(4.4, 1.0, 0)
	lathe(p, "brass", [(0.0, 0.0), (0.22, 0.0), (0.22, 0.06), (0.06, 0.14), (0.05, 0.72), (0.15, 0.80), (0.15, 0.86), (0.0, 0.86)], c, n=16, smooth=False)
	# what is left of a chair, an axe, a heap of ash and nails
	for k in range(3):
		tube(p, "wood_dark", [V(-4.6 + 0.2 * k, -0.45 - 0.12 * k, 0.05), V(-4.2 + 0.1 * k, -0.95 + 0.1 * k, 0.05 + 0.03 * k)], 0.030, n=6)
	box(p, "wood", (0.42, 0.40, 0.05), (-4.3, 0.1, 0.03), (0, 0, 25), bevel=0.01)
	tube(p, "wood", [V(-4.95, -1.4, 0.0), V(-5.05, -1.2, 0.95)], 0.028, n=6)
	box(p, "steel", (0.05, 0.26, 0.17), (-5.05, -1.24, 0.92), (0, 0, 10), bevel=0.02)
	# oil cans in a row, two pegs, two oilskins
	for k in range(6):
		lathe(p, "brass_old", [(0.0, 0.0), (0.15, 0.0), (0.16, 0.28), (0.05, 0.40), (0.05, 0.48), (0.0, 0.48)], (4.85, -0.2 - 0.38 * k, 0), n=12, smooth=False, tint=rnd(0.7, 1.1))
	for k, col in enumerate(((0.62, 0.40, 0.10), (0.13, 0.17, 0.24))):
		at(p, -5.02, 1.4 - 0.85 * k, 0, 90, lambda col=col: robe(p, [(0.05, 2.0), (0.20, 1.92), (0.25, 1.55), (0.28, 1.05), (0.33, 0.80)], lambda u, v: col, 8, 0.03, 1, 0.5, nu=28))
	# the sea has been in here as well
	for x, y_ in ((-4.6, 3.0), (-0.1, 3.4), (4.8, 3.2)):
		weed(p, x, y_, rnd(0.4, 0.8), 4, "kelp")
	for k in range(8):
		barnacles(p, (rnd(-5, 5), hd - 0.25, rnd(0.1, 0.5)), 5, 0.045, 0.16)
	steps_out(p, hd, 1.5, "lh_base", 3, -3.6)
	curb(p, hw, hd, "lh_base", 1.0, -3.6, 0.26, 0.40, 0.70)
	lamp_at(p, -2.4, 3.15, 2.35, 1.6)
	lamp_at(p, 2.4, 3.15, 2.35, 1.6)
	done("room_stormhead")


# ------------------------------------------------------------------ The Drowned Town: the schoolroom
@room
def town():
	p = begin("room_town", 20)
	hw, hd = 5.4, 4.2
	flags(p, hw, hd, "tile_sand", 0.80, 0.0, (0.45, 0.75), second="plank_teal")
	holes = [(1, -4.3, -3.1, 1.35, 2.35), (1, 3.1, 4.3, 1.35, 2.35)]
	stonewall(p, hw, hd, 3.1, "ruin_pale", "ruin", holes=holes, tint=(0.60, 0.95), mats=("ruin_pale", "ruin", "ruin_pale"))
	for x in (-3.7, 3.7):
		sash(p, (x, hd + 0.12, 1.85), (0, -1, 0), 1.15, 0.95, "still", "wood_teal", (1, 1))
	# the slate, with a row of bells on it in chalk, and a line of writing nearly gone
	box(p, "slate_board", (4.3, 0.06, 1.35), (0, hd - 0.04, 1.75), bevel=0.0)
	for z in (1.04, 2.46):
		box(p, "wood_teal", (4.5, 0.12, 0.11), (0, hd - 0.06, z), bevel=0.02)
	for sx in (-1, 1):
		box(p, "wood_teal", (0.11, 0.12, 1.5), (sx * 2.2, hd - 0.06, 1.75), bevel=0.02)
	for k in range(4):
		x, r_ = -1.35 + 0.9 * k, 0.19 - 0.025 * k
		pts = [V(x + a * r_, hd - 0.085, 1.62 + b * r_) for a, b in ((-1.0, -0.6), (-0.7, -0.3), (-0.55, 0.5), (0, 0.95), (0.55, 0.5), (0.7, -0.3), (1.0, -0.6), (-1.0, -0.6))]
		tube(p, "cream", pts, 0.012, n=3)
		sphere(p, "cream", 0.022, (x, hd - 0.085, 1.62 - 0.75 * r_), seg=6, rings=4)
	for k in range(17):
		if k in (3, 6, 10):
			continue
		x = -1.7 + 0.2 * k
		tube(p, "cream", [V(x, hd - 0.085, 2.16 + rnd(-0.03, 0.03)), V(x + 0.05, hd - 0.085, 2.25), V(x + 0.10, hd - 0.085, 2.16 + rnd(-0.03, 0.05))], 0.007, n=3)
	# the long desk at the front, where the bells stand
	at(p, 0, 2.95, 0, 0, lambda: table(p, 6.4, 0.72, 0.62, "wood_teal", "wood_grey"))
	# eight small desks
	def desk():
		box(p, "wood_teal", (0.62, 0.42, 0.05), (0, 0.10, 0.50), (12, 0, 0), bevel=0.012)
		for sx in (-1, 1):
			box(p, "wood_grey", (0.05, 0.40, 0.48), (sx * 0.26, 0.10, 0.24), bevel=0.01)
		box(p, "wood_grey", (0.60, 0.22, 0.05), (0, -0.38, 0.30), bevel=0.012)
		for sx in (-1, 1):
			box(p, "wood_grey", (0.05, 0.18, 0.30), (sx * 0.24, -0.38, 0.15), bevel=0.01)
		cyl(p, "bell_green", 0.035, 0.05, (0.22, 0.24, 0.54), n=8)
	for x in (-3.05, -2.15, 1.95, 2.85):
		for y in (-0.05, -1.05):
			at(p, x, y, 0, rnd(-9, 9), desk)
	# what the sea has done: weed, sand in the corners, coral on the shelf, a chair on its back
	for x, y, h in ((-4.8, 3.6, 1.9), (-4.4, 3.8, 1.3), (4.9, 3.6, 1.7), (4.6, 0.4, 1.0), (-5.0, 0.4, 1.2), (-4.9, -2.8, 0.8), (4.8, -2.9, 0.9), (0.9, -3.2, 0.5)):
		weed(p, x, y, h, 6, ("kelp", "leaf_green")[int(rnd(0, 1.99))], 0.25)
	for x, y, r_ in ((-4.9, 2.6, 0.7), (4.9, 2.2, 0.8), (-4.8, -3.6, 0.8), (4.8, -3.7, 0.7)):
		drift(p, "sand_skin", x, y, r_ * 1.25)
	for k in range(14):
		x, y = rnd(-5, 5), rnd(3.4, 3.9)
		for m in range(4):
			sphere(p, ("coral", "coral_pink", "cream")[k % 3], rnd(0.05, 0.11), (x + rnd(-0.15, 0.15), y, rnd(0.02, 0.28)), seg=7, rings=5)
	at(p, -4.55, 1.45, 0, 90, lambda: shelf(p, 1.5, 3, 0.42, 0.25, 0.30, bits))
	at(p, 4.1, -2.4, 0.18, 40, lambda: turned(p, Matrix.Rotation(math.radians(80), 4, 'X'), lambda: chair(p, "wood_teal")))
	for x, y in ((-1.0, -2.4), (1.4, -1.9), (0.3, 0.4), (-3.6, -2.6)):
		starfish(p, (x, y, 0.02), rnd(0.09, 0.13), rnd(0, 70))
	for x, y in ((-2.0, -2.8), (3.4, -2.0), (0.6, -0.6)):
		at(p, x, y, 0.0, rnd(0, 360), lambda: (box(p, "slate_board", (0.30, 0.22, 0.02), (0, 0, 0.015), bevel=0.0), box(p, "wood_teal", (0.34, 0.03, 0.03), (0, 0.125, 0.015), bevel=0.0)))
	# hooks along the wall at the height of a child, with one small coat still on
	for k in range(6):
		cyl(p, "bell_green", 0.018, 0.10, (hw - 0.02, 2.9 - 0.42 * k, 1.05), n=6, rot=(0, -90, 0))
	at(p, hw - 0.14, 2.06, -0.55, -90, lambda: robe(p, [(0.04, 1.60), (0.13, 1.54), (0.16, 1.30), (0.20, 1.02)], lambda u, v: (0.42, 0.13, 0.09), 6, 0.02, 1, 0.5, nu=22))
	steps_out(p, hd, 1.4, "ruin")
	curb(p, hw, hd, "ruin", 0.95, 0.0, 0.26, 0.40, 0.66)
	lamp_at(p, -2.75, 3.55, 2.35, 1.5)
	lamp_at(p, 2.75, 3.55, 2.35, 1.5)
	done("room_town", 0.35)


# ------------------------------------------------------------------ The Keepers' Stair: the hall of lessons
@room
def stair():
	p = begin("room_stair", 21)
	hw, hd = 5.4, 4.4
	flags(p, hw, hd, "ruin_pale", 1.0, 0.0, (0.55, 0.80), second="quilt_b")
	stonewall(p, hw, hd, 3.4, "ruin_pale", "ruin_pale", tint=(0.55, 0.85), mats=("ruin_pale", "ruin_pale", "ruin"), row=0.44, blen=0.78)
	# a line of light let into the floor, round the four of them
	for (x0, y0), (x1, y1) in (((-3.2, 2.5), (3.2, 2.5)), ((3.2, 2.5), (3.2, -1.6)), ((3.2, -1.6), (-3.2, -1.6)), ((-3.2, -1.6), (-3.2, 2.5))):
		beam(p, V(x0, y0, 0.0), V(x1, y1, 0.0), 0.10, 0.05, "brass")
	for x, y in ((-3.2, 2.5), (3.2, 2.5), (3.2, -1.6), (-3.2, -1.6)):
		cyl(p, "ruin_pale", 0.72, 0.12, (x, y, 0.0), n=20, bevel=0.03, tint=0.95)
		torus(p, "brass", 0.62, 0.02, (x, y, 0.125), seg=26, segr=4)
	# niches along the back, a crystal in each
	for k, x in enumerate((-3.9, -1.95, 1.95, 3.9)):
		for sx in (-1, 1):
			box(p, "ruin_pale", (0.22, 0.30, 1.7), (x + sx * 0.55, hd - 0.06, 1.35), bevel=0.03, tint=0.9)
		arch_stones(p, (x - 0.55, hd - 0.06, 0), (x + 0.55, hd - 0.06, 0), 2.18, 0.42, 0.24, 0.32, "ruin_pale", 7)
		box(p, "slate_board", (0.90, 0.05, 1.7), (x, hd - 0.03, 1.35), bevel=0.0)
		box(p, "slate_board", (0.62, 0.05, 0.34), (x, hd - 0.03, 2.30), bevel=0.0)
		box(p, "ruin_pale", (1.35, 0.42, 0.14), (x, hd - 0.12, 0.48), bevel=0.03, tint=0.95)
		for m in range(3):
			a = (-14, 0, 14)[m]
			cone(p, "puff_pale", 0.12 if m == 1 else 0.08, 0.66 if m == 1 else 0.42, (x + (m - 1) * 0.15, hd - 0.18, 0.54), n=6, rot=(0, a, 0), smooth=False)
	# the words, over the middle
	box(p, "ruin_pale", (2.5, 0.10, 0.50), (0, hd - 0.05, 2.35), bevel=0.03, tint=1.0)
	for j in range(2):
		for k in range(13):
			if rnd(0, 1) < 0.86:
				box(p, "slate_board", (rnd(0.06, 0.13), 0.02, 0.09), (-1.05 + 0.175 * k, hd - 0.105, 2.46 - 0.20 * j), bevel=0.0)
	# the bowl in the middle, for whatever is passed round to end in
	c = V(0, 0.5, 0)
	lathe(p, "ruin_pale", [(0.62, 0.0), (0.62, 0.12), (0.34, 0.24), (0.26, 0.60), (0.40, 0.74), (0.70, 0.84), (0.70, 0.94), (0.52, 0.92), (0.0, 0.80)], c, n=24, smooth=False, tint=0.95)
	torus(p, "brass", 0.70, 0.03, c + V(0, 0, 0.94), seg=28, segr=5)
	cyl(p, "moon_water", 0.54, 0.02, c + V(0, 0, 0.88), n=22, tint=1.4)
	# benches worn in the middle, and things left on them
	for x, y, yaw in ((-1.9, -2.7, 4), (1.9, -2.7, -3), (-4.75, 0.6, 90), (4.75, 0.6, 90)):
		at(p, x, y, 0, yaw, lambda: (box(p, "ruin", (1.7, 0.42, 0.12), (0, 0, 0.40), bevel=0.04), box(p, "ruin", (0.26, 0.36, 0.36), (-0.62, 0, 0.18), bevel=0.03), box(p, "ruin", (0.26, 0.36, 0.36), (0.62, 0, 0.18), bevel=0.03)))
	box(p, "slate_board", (0.30, 0.22, 0.02), (-2.2, -2.7, 0.47), (0, 0, 20), bevel=0.0)
	for k in range(3):
		sphere(p, ("teal", "quilt_a", "brass")[k], 0.035, (1.6 + 0.12 * k, -2.65 + 0.05 * k, 0.49), seg=8, rings=6)
	candle(p, (2.4, -2.72, 0.46), 0.12, 0.035, False)
	for x, y, h in ((-5.0, 3.9, 0.7), (5.0, 3.9, 0.8)):
		weed(p, x, y, h, 4, "leaf_green", 0.1)
	for x in (-4.9, 4.9):
		clustered(p, x, hd - 0.35, 0.0, 3.1, 0.15, "ruin_pale")
	steps_out(p, hd, 1.8, "ruin_pale", 4)
	curb(p, hw, hd, "ruin_pale", 1.1, 0.0, 0.30, 0.42, 0.72)
	lamp_at(p, -2.92, 3.85, 2.5, 1.6)
	lamp_at(p, 2.92, 3.85, 2.5, 1.6)
	done("room_stair", 0.25)


# ------------------------------------------------------------------ The Winter Station: Harald's cabin
@room
def winter():
	p = begin("room_winter", 22)
	hw, hd = 5.0, 3.8
	boards(p, hw, hd, ("wood", "timber", "wood_pale"), 0.38, 0.0, (0.60, 0.90))
	plankwall(p, hw, hd, 2.9, "timber_red", "timber", tints=(0.70, 1.10), every=1.66, rail=1.05, holes=[(1, -0.55, 0.65, 1.25, 2.25), (2, -0.6, 0.5, 1.15, 2.05)])
	sash(p, (0.05, hd + 0.10, 1.75), (0, -1, 0), 1.15, 0.92, "glass_cold", "paint_cream", (1, 1))
	at(p, hw + 0.10, 1.35, 1.60, 0, lambda: sash(p, (0, 0, 0), (-1, 0, 0), 1.05, 0.84, "glass_cold", "paint_cream", (1, 1)))
	# ice: along the top of the walls, round the windows, on the sills
	for k in range(34):
		x = -hw + 0.15 + k * (hw * 2 - 0.3) / 33
		drip(p, (x, hd - 0.10, 2.88), rnd(0.12, 0.55), rnd(0.030, 0.055))
	for k in range(12):
		for sx in (-1, 1):
			drip(p, (sx * (hw - 0.10), hd - 0.3 - 0.33 * k, 2.86 - 0.02 * k), rnd(0.10, 0.36), 0.036)
	for x, y, r_ in ((3.3, 3.2, 0.95), (4.3, 3.2, 0.7), (2.3, 3.5, 0.5)):
		drift(p, "snow_pack", x, y, r_)
	# the stove, and the shelf of jam over it
	at(p, -3.45, 2.75, 0, 12, lambda: stove(p, 1.0))
	def jam(p, x, z, k):
		if abs(x) < 0.11:
			return 0.22
		lathe(p, "quilt_a", [(0.0, 0.0), (0.075, 0.0), (0.080, 0.15), (0.06, 0.18), (0.0, 0.18)], (x + 0.09, 0, z), n=12, tint=1.4)
		cyl(p, "paint_cream", 0.082, 0.04, (x + 0.09, 0, z + 0.175), n=12)
		return 0.215
	at(p, -1.75, 3.55, 0, 0, lambda: shelf(p, 2.0, 1, 0.42, 1.80, 0.28, jam, False))
	# table, porridge, a log book, two chairs because you never know
	at(p, 0.5, 0.7, 0, -5, lambda: table(p, 1.5, 1.05))
	lathe(p, "iron", [(0.0, 0.0), (0.15, 0.0), (0.20, 0.10), (0.20, 0.18), (0.17, 0.18), (0.0, 0.12)], (0.25, 0.85, 0.82), n=16)
	sphere(p, "snow_pack", 0.16, (0.25, 0.85, 0.96), scale=(1, 1, 0.35), seg=12, rings=6)
	tube(p, "wood", [V(0.32, 0.82, 0.98), V(0.46, 0.76, 1.22)], [0.018, 0.012], n=5)
	box(p, "quilt_b", (0.34, 0.26, 0.07), (0.85, 0.55, 0.85), (0, 0, 14), bevel=0.01)
	at(p, -0.35, 0.3, 0, -100, lambda: chair(p))
	at(p, 1.25, 1.30, 0, 20, lambda: chair(p))
	# the bunk, and a chest of flags at the end of it
	at(p, 4.3, 0.0, 0, 0, lambda: bed(p, 1.05, 2.1, (0.46, 0.09, 0.07), (0.72, 0.64, 0.48), (0.10, 0.18, 0.30)))
	for k in range(3):
		box(p, ("paint_cream", "quilt_b", "sail_amber")[k], (0.42, 0.30, 0.08), (3.3, -0.9, 0.05 + 0.085 * k), (0, 0, 6 * k), bevel=0.02)
	# skis, a harpoon that has never been used, snow shoes, a seal in a frame
	for k in range(2):
		pts = [V(-4.80 + 0.16 * k, 1.1 - 0.05 * k, 0.0), V(-4.86 + 0.16 * k, 1.12 - 0.05 * k, 1.7), V(-4.80 + 0.16 * k, 1.05 - 0.05 * k, 2.0)]
		slab(p, "wood_orange", pts, (1, -0.4, 0), 0.10, 0.03, 0.0, 1.1)
	for z in (1.35, 1.9):
		q = V(-4.86, -0.3 + (z - 1.35) * 0.2, z)
		torus(p, "wood", 0.20, 0.018, q, rot=(0, 90, 0), seg=18, segr=5)
		for a in range(4):
			tube(p, "rope", [q + V(0, math.cos(a * 0.785) * 0.2, math.sin(a * 0.785) * 0.2), q - V(0, math.cos(a * 0.785) * 0.2, math.sin(a * 0.785) * 0.2)], 0.008, n=3)
	def sealpic(u, v):
		return (0.33, 0.33, 0.35) if ((u - 0.5) / 0.30) ** 2 + ((v - 0.42) / 0.26) ** 2 < 1 or ((u - 0.68) / 0.13) ** 2 + ((v - 0.62) / 0.16) ** 2 < 1 else (0.66, 0.74, 0.78)
	picture(p, (2.0, hd - 0.03, 1.95), (0, -1, 0), 0.75, 0.55, sealpic)
	# eleven winters of lines on the wall
	for k in range(44):
		x = 3.05 + (k % 15) * 0.105
		z = 2.45 - (k // 15) * 0.22
		box(p, "paint_cream", (0.018, 0.02, 0.15), (x, hd - 0.02, z), (0, rnd(-6, 6), 0), bevel=0.0)
	at(p, -0.9, -0.9, 0, 3, lambda: rug(p, 2.7, 1.7, (0.44, 0.09, 0.07), (0.74, 0.66, 0.50), (0.12, 0.20, 0.32), 1))
	for k in range(5):
		cyl(p, "wood_dark", 0.05, 0.02, (rnd(-3.8, -2.4), rnd(1.0, 1.9), 0.005), n=7)
	barrel_on(p, (-4.4, -2.8, 0), 0.95)
	crate(p, (-3.6, -3.0, 0.26), 0.52, 14)
	coil(p, (4.5, -2.7, 0.03), 0.28, 5, 0.05)
	box(p, "timber", (1.7, 0.5, 0.08), (0.8, -hd - 0.28, -0.03), bevel=0.02)
	for a_, b_ in ((-hw, -0.1), (1.7, hw)):
		beam(p, V(a_, -hd - 0.1, 0.06), V(b_, -hd - 0.1, 0.06), 0.24, 0.26, "timber")
		x = a_ + 0.12
		while x < b_ - 0.1:
			sphere(p, "snow_pack", rnd(0.15, 0.24), (x, -hd - 0.12 + rnd(-0.03, 0.03), 0.15), scale=(rnd(1.5, 2.1), rnd(0.7, 0.9), rnd(0.36, 0.5)), seg=10, rings=6, bump=0.12, tint=rnd(0.94, 1.0))
			x += rnd(0.20, 0.30)
	lamp_at(p, -2.35, 3.1, 1.72, 1.6)
	lamp_at(p, 2.95, 3.1, 2.15, 1.6)
	done("room_winter", 0.0)


# ------------------------------------------------------------------ The Pearl Theatre: under the stage
@room
def theatre():
	p = begin("room_theatre", 23)
	hw, hd = 5.6, 4.0
	boards(p, hw, hd, ("timber_dark", "timber", "wood_dark"), 0.40, 0.0, (0.70, 1.05), across=True)
	plankwall(p, hw, hd, 3.0, "wood_dark", "timber", tints=(0.65, 1.05), every=1.87)
	# the underside of the stage along the back, on posts
	for i in range(7):
		box(p, "wood", (hw * 2 + 0.2, 0.20, 0.09), (0, hd + 0.25 - 0.21 * i, 3.10), bevel=0.012, tint=rnd(0.7, 0.95))
	for x in (-4.7, -2.4, 0.0, 2.4, 4.7):
		beam(p, V(x, hd - 1.05, -0.02), V(x, hd - 1.05, 3.05), 0.18, 0.18, "timber", (0, 1, 0), (0.1, 0.9))
	# the moon, on a string; the sea, on a crank
	c = V(-3.6, 3.15, 2.05)
	cyl(p, "paint_moon", 0.46, 0.06, c + V(0, 0.03, 0), n=28, rot=(90, 0, 0))
	torus(p, "brass", 0.48, 0.025, c, rot=(90, 0, 0), seg=30, segr=5)
	for x, z, r_ in ((-0.12, 0.12, 0.09), (0.16, -0.05, 0.12), (-0.05, -0.20, 0.06)):
		cyl(p, "cream", r_, 0.01, c + V(x, -0.035, z), n=14, rot=(90, 0, 0), tint=0.8)
	tube(p, "rope", [c + V(0, 0, 0.46), c + V(0, 0, 1.0)], 0.012, n=4)
	for j in range(3):
		pts = [V(-2.15 + 0.10 * i, 3.35 - 0.22 * j, 0.95 + 0.20 * abs(math.sin(i * 0.95 + j)) - 0.12 * j) for i in range(19)]
		g = [[q, V(q.x, q.y, 0.50 - 0.12 * j)] for q in pts]
		for sg in (-1, 1):
			lay(p, "cloth_skin", [[a + V(0, 0.015 * sg, 0) for a in row] for row in g], crisp=lambda i, k, j=j: ((0.10, 0.34, 0.36), (0.07, 0.26, 0.32), (0.16, 0.44, 0.43))[j], out=lambda n_, sg=sg: V(0, sg, 0), smooth=False)
		tube(p, "cream", [q + V(0, -0.02, 0.0) for q in pts], 0.018, n=4)
	tube(p, "brass_old", [V(-2.3, 3.1, 0.42), V(-0.2, 3.1, 0.42)], 0.03, n=7)
	# the thunder: a sheet of tin, and balls in a trough
	g = [[V(3.05 + 0.13 * i, 3.40 + 0.05 * math.sin(j * 1.3 + i * 0.4), 1.0 + 0.13 * j) for j in range(11)] for i in range(9)]
	for sg in (-1, 1):
		lay(p, "steel", [[a + V(0, 0.006 * sg, 0) for a in row] for row in g], out=lambda n_, sg=sg: V(0, sg, 0))
	box(p, "timber", (1.4, 0.06, 0.09), (3.57, 3.40, 2.34), bevel=0.01)
	# the curtain's ropes, and sandbags with faces on
	for k in range(5):
		x = 0.75 + 0.22 * k
		tube(p, "rope", [V(x, 3.3, 3.0), V(x, 3.3, 0.9 + 0.18 * (k % 3))], 0.018, n=5)
		at(p, x, 3.3, 0.35 + 0.18 * (k % 3), 0, lambda: robe(p, [(0.0, 0.0), (0.10, 0.02), (0.12, 0.22), (0.05, 0.42), (0.07, 0.50)], lambda u, v: (0.50, 0.38, 0.22), 5, 0.008, 1, 1, nu=16))
	# the rack of crabs
	tube(p, "brass", [V(-4.65, -2.1, 1.75), V(-4.65, 0.5, 1.75)], 0.03, n=7)
	for y in (-2.1, 0.5):
		tube(p, "brass", [V(-4.65, y, 1.75), V(-4.65, y, 0.0)], 0.03, n=7)
		tube(p, "brass", [V(-4.95, y, 0.03), V(-4.35, y, 0.03)], 0.03, n=7)
	for k in range(6):
		y = -1.85 + 0.43 * k
		col = ((0.55, 0.13, 0.07), (0.62, 0.24, 0.10), (0.42, 0.09, 0.08))[k % 3]
		at(p, -4.65, y, 0, 90, lambda col=col: robe(p, [(0.03, 1.72), (0.18, 1.62), (0.24, 1.30), (0.20, 0.95), (0.26, 0.62)], lambda u, v: col if v < 0.9 else (0.74, 0.62, 0.42), 7, 0.03, 0.5, 1.0, nu=24))
		for sx in (-1, 1):
			sphere(p, "timber_red", 0.12, (-4.65 + sx * 0.20, y, 1.15), scale=(0.7, 0.6, 1.1), seg=8, rings=6, smooth=False)
	# a dressing table with lights round the glass, a crown, a rubber fish, masks
	at(p, 2.0, -0.9, 0, -90, lambda: table(p, 1.2, 0.65, 0.78, "wood"))
	box(p, "lens", (0.05, 0.75, 0.62), (2.32, -0.9, 1.22), (0, -8, 0), bevel=0.0)
	for k in range(4):
		for sy in (-1, 1):
			sphere(p, "lamp_glass", 0.040, (2.27 + 0.01 * k, -0.9 + sy * 0.42, 0.95 + 0.18 * k), seg=8, rings=6)
	for sy in (-1, 1):
		box(p, "brass", (0.06, 0.05, 0.70), (2.31, -0.9 + sy * 0.42, 1.22), (0, -8, 0), bevel=0.01)
	lathe(p, "brass", [(0.11, 0.0), (0.12, 0.08), (0.10, 0.08), (0.09, 0.0)], (1.85, -0.65, 0.82), n=14, smooth=False)
	for k in range(5):
		a = k * math.tau / 5
		cone(p, "brass", 0.03, 0.10, (1.85 + math.cos(a) * 0.105, -0.65 + math.sin(a) * 0.105, 0.88), n=4)
	wooden_fish(p, (1.85, -1.15, 0.90), 0.34)
	for x, z, m in ((-4.95, 1.9, "cream"), (4.45, 2.05, "sail_amber"), (4.95, 1.55, "quilt_a")):
		c = V(x, hd - 0.10, z)
		sphere(p, m, 1.0, c, scale=(0.19, 0.08, 0.25), seg=14, rings=9)
		for sx in (-1, 1):
			sphere(p, "coal", 1.0, c + V(sx * 0.075, -0.065, 0.05), scale=(0.040, 0.03, 0.028), seg=8, rings=5)
		tube(p, "coal", [c + V(-0.08, -0.07, -0.10), c + V(0, -0.085, -0.14 if m != "sail_amber" else -0.07), c + V(0.08, -0.07, -0.10)], 0.013, n=4)
	at(p, -0.4, -0.8, 0, 2, lambda: rug(p, 2.6, 1.6, (0.44, 0.06, 0.08), (0.62, 0.42, 0.14), (0.24, 0.05, 0.08)))
	for x, y, z, s_, r_ in ((4.9, 2.2, 0.30, 0.60, 8), (4.9, 1.5, 0.25, 0.50, -10), (4.9, 1.9, 0.80, 0.42, 20)):
		crate(p, (x, y, z), s_, r_)
	at(p, 3.4, -2.6, 0, 20, lambda: stool(p))
	for sx in (-1, 1):
		beam(p, V(sx * 0.36, -hd - 0.60, 2.0), V(sx * 0.36, -hd + 0.05, -0.02), 0.09, 0.12, "wood")
	for k in range(5):
		t = (k + 0.7) / 6
		beam(p, V(-0.40, -hd + 0.05 - 0.65 * t, 2.0 * t), V(0.40, -hd + 0.05 - 0.65 * t, 2.0 * t), 0.10, 0.05, "wood")
	for a_, b_ in ((-hw, -0.8), (0.8, hw)):
		beam(p, V(a_, -hd - 0.1, 0.05), V(b_, -hd - 0.1, 0.05), 0.24, 0.26, "timber")
	lamp_at(p, -2.4, 2.45, 2.3, 1.5)
	lamp_at(p, 2.4, 2.45, 2.3, 1.5)
	done("room_theatre", 0.0)


# ------------------------------------------------------------------ The Mangrove Lookout: Bertram's hut
@room
def mangrove():
	p = begin("room_mangrove", 24)
	hw, hd = 4.9, 3.8
	boards(p, hw, hd, ("wood_pale", "wood", "driftwood"), 0.34, 0.0, (0.62, 0.95))
	# walls of woven reed between poles, with a thatch over them
	pts = track(hw, hd, 0.35)
	total = sum((pts[i + 1] - pts[i]).length for i in range(3))
	run = 0.0
	for i in range(3):
		a, b = pts[i], pts[i + 1]
		L = (b - a).length
		d = (b - a) / L
		n = V(-d.y, d.x, 0)
		for k in range(int(L / 0.115)):
			t = (k + 0.5) * 0.115
			u = (run + t) / total
			h = rise(u, 2.75, 0.5)
			if i == 1 and abs(t - L / 2) < 0.75:
				bits_ = [(0.0, 1.25), (2.15, h)]
			else:
				bits_ = [(0.0, h)]
			for z0, z1 in bits_:
				q = a + d * t + n * (0.05 + 0.03 * (k % 2))
				tube(p, "straw_reed", [q + V(0, 0, z0), q + V(0, 0, z1)], 0.056, n=5, tint=rnd(0.55, 1.0))
		for z in (0.35, 1.05, 1.75, 2.45):
			run_ = [a + d * (L * m / 10) - n * 0.01 + V(0, 0, z) for m in range(11) if rise((run + L * m / 10) / total, 2.75, 0.5) > z]
			if len(run_) > 1:
				tube(p, "wood", run_, 0.032, n=5)
		k = int(round(L / 1.6))
		for m in range(k + 1):
			c = a + d * (L * m / k)
			h = rise((run + L * m / k) / total, 2.75, 0.5) + 0.25
			tube(p, "wood_dark", [c - n * 0.06 - V(0, 0, 0.1), c - n * 0.06 + V(rnd(-0.04, 0.04), 0, h)], 0.085, n=8)
			for z in (0.35, 1.75):
				if z < h:
					torus(p, "rope", 0.10, 0.022, c - n * 0.06 + V(0, 0, z), seg=12, segr=5)
		run += L
	for k in range(120):
		x = rnd(-hw - 0.2, hw + 0.2)
		q = V(x, hd + rnd(-0.30, 0.25), 2.95 + rnd(-0.05, 0.10))
		tube(p, "straw_reed", [q, q + V(rnd(-0.08, 0.08), -0.30, -0.12), q + V(rnd(-0.12, 0.12), -0.46, -rnd(0.35, 0.62))], [0.030, 0.026, 0.008], n=4, tint=rnd(0.6, 1.1))
	# the window he looks out of, with the telescope at it
	box(p, "shell_moon", (1.5, 0.03, 0.9), (0, hd + 0.16, 1.70), bevel=0.0)
	for z in (1.24, 2.16):
		tube(p, "wood_dark", [V(-0.82, hd - 0.02, z), V(0.82, hd - 0.02, z)], 0.055, n=7)
	c = V(0.0, hd - 0.75, 0)
	for k in range(3):
		a = math.radians(90 + 120 * k)
		tube(p, "wood", [c + V(0, 0, 1.15), c + V(math.cos(a) * 0.38, math.sin(a) * 0.38, 0)], 0.026, n=6)
	tube(p, "brass", [c + V(0, -0.42, 1.12), c + V(0, 0.12, 1.28)], [0.045, 0.06], n=12)
	tube(p, "brass_old", [c + V(0, 0.12, 1.28), c + V(0, 0.55, 1.41)], [0.075, 0.085], n=12)
	# EVERYTHING, in books
	for y0 in (0.85, -0.35):
		at(p, -4.72, y0 + 1.2, 0, 90, lambda: books(p, (0, 0.02, 1.12), (0, -1, 0), 1.12, 2.1, 4))
	for sx in (-1, 1):
		at(p, sx * 2.65, hd - 0.18, 0, 0, lambda: books(p, (0, 0.02, 1.22), (0, -1, 0), 2.1, 2.2, 4))
	for x, y, n_ in ((-4.1, -0.25, 7), (-3.75, -0.55, 4), (4.3, -2.4, 5), (3.0, 1.0, 3)):
		for k in range(n_):
			box(p, ("quilt_a", "quilt_b", "leather", "teal")[(k * 3 + n_) % 4], (0.34, 0.25, 0.075), (x + rnd(-0.02, 0.02), y + rnd(-0.02, 0.02), 0.04 + 0.078 * k), (0, 0, rnd(-16, 16)), bevel=0.008, tint=rnd(0.8, 1.2))
	# the shelf the jars stand on
	at(p, 0, 2.25, 0, 0, lambda: table(p, 7.2, 0.62, 0.42, "wood", "wood_dark"))
	# his desk, a lamp, an open book with nothing in it but MUD; a hammock; a fishing rod
	at(p, 1.2, -0.4, 0, 8, lambda: table(p, 1.25, 0.8, 0.76, "driftwood", "wood_dark"))
	for sx in (-1, 1):
		box(p, "cream", (0.24, 0.32, 0.03), (1.2 + sx * 0.125, -0.42, 0.82), (0, sx * 6, 8), bevel=0.005)
		for k in range(6):
			box(p, "timber_dark", (0.17, 0.010, 0.004), (1.2 + sx * 0.125, -0.30 - 0.045 * k, 0.838), (0, sx * 6, 8), bevel=0.0)
	lathe(p, "bell_green", [(0.0, 0.0), (0.05, 0.0), (0.05, 0.07), (0.0, 0.07)], (1.6, -0.22, 0.80), n=10)
	tube(p, "cream", [V(1.6, -0.22, 0.84), V(1.70, -0.15, 1.05)], [0.012, 0.004], n=4)
	at(p, 1.1, -1.15, 0, 170, lambda: chair(p, "wood"))
	hammock(p, (4.6, 2.9, 1.75), (4.6, 0.3, 1.65), (0.44, 0.40, 0.24), (0.14, 0.30, 0.22))
	at(p, -1.2, -0.9, 0, -4, lambda: rug(p, 2.4, 1.5, (0.38, 0.30, 0.14), (0.16, 0.24, 0.12), (0.56, 0.42, 0.18), 1))
	for k in range(3):
		tube(p, "wood_pale", [V(4.55 + 0.08 * k, -0.9, 0), V(4.80, -0.6 - 0.1 * k, 2.1)], [0.022, 0.008], n=5)
	# a heron
	picture(p, (hw - 0.05, 1.9, 2.15), (-1, 0, 0), 0.44, 0.52, heronpic(-1))
	# things in jars, a rubber plant, roots coming up through the floor
	at(p, 4.55, -1.6, 0, -90, lambda: shelf(p, 1.3, 2, 0.45, 0.35, 0.28, pots_(("bell_green", "cream", "terracotta")), False))
	for (x, y) in ((-4.6, -2.7), (4.5, 3.3), (-2.6, -3.2)):
		root(p, [(x - 0.4, y - 0.3, -0.15), (x - 0.2, y, 0.16), (x + 0.2, y + 0.1, 0.20), (x + 0.6, y + 0.1, -0.12)], 0.09, 0.06)
	pot(p, (-4.3, -1.6, 0.0), 0.20, 0.30)
	ivy(p, (-4.3, -1.6, 1.15), 0.9, 0.5, 40, 0.20)
	for sx in (-1, 1):
		beam(p, V(-0.4 + sx * 0.42, -hd - 0.75, -0.62), V(-0.4 + sx * 0.42, -hd + 0.05, 0.02), 0.09, 0.12, "wood_dark")
	for k in range(4):
		box(p, "wood", (0.95, 0.20, 0.05), (-0.4, -hd - 0.08 - 0.20 * k, -0.04 - 0.16 * k), bevel=0.012)
	for a_, b_ in ((-hw, -1.1), (0.3, hw)):
		tube(p, "wood_dark", [V(a_, -hd - 0.05, 0.42), V(b_, -hd - 0.05, 0.42)], 0.05, n=7)
		for k in range(3):
			x = a_ + (b_ - a_) * k / 2
			tube(p, "wood_dark", [V(x, -hd - 0.05, -0.2), V(x, -hd - 0.05, 0.50)], 0.06, n=7)
	lamp_at(p, -1.25, 3.05, 2.05, 1.5)
	lamp_at(p, 1.25, 3.05, 2.05, 1.5)
	done("room_mangrove", 0.1)


# ------------------------------------------------------------------ The Whale House: the long room
@room
def bones():
	p = begin("room_bones", 25)
	hw, hd = 5.8, 4.2
	# a polished floor laid in herringbone
	L, W = 0.92, 0.23
	y = -hd - 0.4
	row = 0
	while y < hd + 0.5:
		x = -hw - 0.5
		k = 0
		while x < hw + 0.5:
			a = 45 if k % 2 else -45
			q = (x, y)
			if abs(q[0]) < hw - 0.42 and abs(q[1]) < hd - 0.36:
				box(p, ("wood", "wood_orange", "timber")[(k + row) % 3], (L, W - 0.012, 0.08), (q[0], q[1], -0.04 + rnd(-0.003, 0.003)), (0, 0, a), bevel=0.006, tint=rnd(0.58, 0.86))
			x += L * 0.707
			k += 1
		y += W * 1.4142
		row += 1
	box(p, "timber_dark", (hw * 2, hd * 2, 0.06), (0, 0, -0.10), bevel=0.0)
	for y0 in (-hd + 0.12, hd - 0.14):
		box(p, "timber_dark", (hw * 2, 0.34, 0.10), (0, y0, -0.03), bevel=0.01)
	for x0 in (-hw + 0.14, hw - 0.14):
		box(p, "timber_dark", (0.34, hd * 2, 0.10), (x0, 0, -0.03), bevel=0.01)
	# panelled walls, cream over green
	plankwall(p, hw, hd, 3.3, "plank_teal", "timber_gold", tints=(0.75, 1.05), every=1.93, rail=1.10, w=0.32)
	for x in (-4.83, -2.90, -0.97, 0.97, 2.90, 4.83):
		box(p, "plaster_cream", (1.60, 0.05, 1.70), (x, hd - 0.02, 2.12), bevel=0.02, tint=0.95)
	# the skull of a whale over the middle, very big
	c = V(0.0, hd - 0.42, 2.45)
	sphere(p, "bone", 1.0, c, scale=(0.62, 0.42, 0.40), seg=18, rings=12, bump=0.06)
	for sx in (-1, 1):
		pts = [c + V(sx * x, -y_, z) for x, y_, z in ((0.42, 0.10, -0.18), (0.95, 0.24, -0.24), (1.55, 0.26, -0.10), (2.0, 0.20, 0.16))]
		tube(p, "bone", [V(*q) for q in curve([tuple(q) for q in pts], 12)], [0.13 - 0.007 * i for i in range(13)], n=9)
		sphere(p, "coal", 1.0, c + V(sx * 0.36, -0.36, 0.02), scale=(0.11, 0.07, 0.09), seg=10, rings=7)
		tube(p, "bone", [c + V(sx * 0.16, -0.30, 0.10), c + V(sx * 0.10, -0.62, -0.10), c + V(sx * 0.03, -1.05, -0.30)], [0.16, 0.12, 0.04], n=8)
		tube(p, "brass", [c + V(sx * 1.2, -0.05, 0.05), c + V(sx * 1.2, 0.35, 0.85)], 0.015, n=5)
	# glass cases on legs, with a labelled something in each
	def case(what):
		def f():
			table(p, 1.45, 0.75, 0.72, "timber_gold", "timber_gold")
			box(p, "quilt_b", (1.32, 0.62, 0.03), (0, 0, 0.77), bevel=0.0)
			for sx in (-1, 1):
				for sy in (-1, 1):
					box(p, "brass", (0.03, 0.03, 0.44), (sx * 0.69, sy * 0.34, 0.98), bevel=0.004)
			for sy in (-1, 1):
				box(p, "brass", (1.40, 0.03, 0.03), (0, sy * 0.34, 1.20), bevel=0.004)
			for sx in (-1, 1):
				box(p, "brass", (0.03, 0.70, 0.03), (sx * 0.69, 0, 1.20), bevel=0.004)
			what()
			for k in range(3):
				box(p, "cream", (0.20, 0.06, 0.012), (-0.42 + 0.42 * k, -0.24, 0.79), bevel=0.0)
		return f
	def shells_():
		for k in range(3):
			a = V(-0.42 + 0.42 * k, 0.06, 0.80)
			if k == 0:
				torus(p, "shell_tip", 0.10, 0.045, a + V(0, 0, 0.04), seg=16, segr=7)
				torus(p, "shell_rust", 0.045, 0.030, a + V(0, 0, 0.06), seg=12, segr=6)
			elif k == 1:
				cone(p, "coral_pink", 0.09, 0.28, a + V(0.12, 0, 0.08), n=12, rot=(0, -80, 10))
			else:
				starfish(p, a + V(0, 0, 0.03), 0.12, 20)
	def shoes_():
		for k in (0, 1):
			box(p, "leather", (0.09, 0.20, 0.06), (-0.40 + 0.13 * k, 0.06, 0.82), (0, 0, 8 * k), bevel=0.02)
		for k in range(5):
			cyl(p, "brass", 0.035, 0.012, (-0.06 + 0.07 * k, 0.05 + 0.03 * (k % 2), 0.80), n=9)
		tube(p, "bone", [V(0.28, 0.12, 0.82), V(0.45, 0.02, 0.84), V(0.55, -0.05, 0.92)], [0.05, 0.035, 0.006], n=7)
	at(p, -1.8, -0.3, 0, 0, case(shells_))
	at(p, 2.6, -0.2, 0, 0, case(shoes_))
	# along the sides: a globe, a map of where whales go, a stuffed penguin, tall jars
	c = V(-5.0, 2.9, 0)
	for k in range(3):
		a = math.radians(30 + 120 * k)
		tube(p, "timber", [c + V(0, 0, 0.62), c + V(math.cos(a) * 0.32, math.sin(a) * 0.32, 0)], 0.035, n=6)
	g = [[c + V(0, 0, 1.05) + V(math.cos(b) * math.sin(a), math.sin(b) * math.sin(a), math.cos(a)) * 0.42 for b in [j * math.tau / 24 for j in range(25)]] for a in [math.pi * i / 14 for i in range(15)]]
	lay(p, "shell_skin", g, crisp=lambda i, j: (0.62, 0.50, 0.28) if noise.noise(V(i * 0.35, math.cos(j * 0.26) * 2, math.sin(j * 0.26) * 2)) > 0.06 else (0.12, 0.30, 0.34), out=lambda q: q - (c + V(0, 0, 1.05)))
	torus(p, "brass", 0.47, 0.022, c + V(0, 0, 1.05), rot=(90, 0, 20), seg=30, segr=5)
	def whaleways(u, v):
		if abs(v - 0.5 - 0.22 * math.sin(u * 7)) < 0.025 or abs(v - 0.35 - 0.12 * math.cos(u * 9)) < 0.02:
			return (0.52, 0.10, 0.07)
		return mappic(u, v)
	picture(p, (-3.55, hd - 0.05, 2.12), (0, -1, 0), 1.25, 0.95, whaleways)
	picture(p, (3.55, hd - 0.05, 2.12), (0, -1, 0), 1.25, 0.95, seapic)
	c = V(5.1, 2.9, 0)
	box(p, "timber_gold", (0.62, 0.62, 0.40), c + V(0, 0, 0.20), bevel=0.03)
	sphere(p, "coat_navy", 1.0, c + V(0, 0, 0.88), scale=(0.24, 0.20, 0.48), seg=14, rings=10)
	sphere(p, "cream", 1.0, c + V(0, -0.07, 0.84), scale=(0.18, 0.16, 0.40), seg=14, rings=10)
	sphere(p, "coat_navy", 0.15, c + V(0, -0.02, 1.42), seg=12, rings=8)
	cone(p, "orange", 0.045, 0.20, c + V(0, -0.13, 1.40), n=7, rot=(95, 0, 0))
	for sx in (-1, 1):
		sphere(p, "coat_navy", 1.0, c + V(sx * 0.24, -0.02, 0.92), scale=(0.05, 0.10, 0.30), rot=(0, sx * -14, 0), seg=8, rings=7)
		sphere(p, "eye_dark", 0.02, c + V(sx * 0.07, -0.13, 1.46), seg=6, rings=4)
	for k in range(3):
		lathe(p, "glass_cold", [(0.0, 0.0), (0.14, 0.0), (0.14, 0.55), (0.10, 0.62), (0.0, 0.62)], (5.3, 1.5 - 0.42 * k, 0.55), n=14)
		cyl(p, "brass", 0.10, 0.05, (5.3, 1.5 - 0.42 * k, 1.17), n=12)
		tube(p, "coral_pink" if k % 2 else "kelp", [V(5.3, 1.5 - 0.42 * k, 0.62), V(5.26, 1.5 - 0.42 * k, 0.85), V(5.33, 1.5 - 0.42 * k, 1.05)], [0.03, 0.05, 0.01], n=6)
	at(p, 5.3, 1.08, 0, 90, lambda: table(p, 1.4, 0.45, 0.55, "timber_gold", "timber_gold"))
	at(p, 0.0, -2.0, 0, 0, lambda: rug(p, 5.2, 1.5, (0.36, 0.06, 0.05), (0.60, 0.42, 0.16), (0.10, 0.22, 0.24), 1))
	for sx in (-1, 1):
		lathe(p, "brass", [(0.17, 0.0), (0.17, 0.05), (0.04, 0.10), (0.035, 0.85), (0.08, 0.90), (0.0, 0.95)], (sx * 1.0, -hd + 0.30, 0.0), n=14, smooth=False)
		q = V(sx * (hw - 0.3), -hd + 0.30, 0.85)
		rope(p, sag((sx * 1.0, -hd + 0.30, 0.85), tuple(q), 0.25, 10), 0.03, "cloth_gold")
		lathe(p, "brass", [(0.17, 0.0), (0.17, 0.05), (0.04, 0.10), (0.035, 0.85), (0.08, 0.90), (0.0, 0.95)], (q.x, q.y, 0.0), n=14, smooth=False)
	steps_out(p, hd, 1.7, "timber_dark", 3)
	lamp_at(p, -2.0, 3.65, 2.7, 1.6)
	lamp_at(p, 2.0, 3.65, 2.7, 1.6)
	done("room_bones", 0.0)


# ------------------------------------------------------------------ The Pear Tree: the root cellar
@room
def pear():
	p = begin("room_pear", 26)
	hw, hd = 4.9, 4.0
	def soil(q):
		return mix((0.30, 0.20, 0.12), (0.18, 0.12, 0.08), step(-0.25, 0.3, noise.noise(V(q.x * 0.7, q.y * 0.7, 2))))
	ground(p, hw, hd, "sand_skin", soil, 0.06, seed=12.0)
	# a wall of earth with stones in it, and the roots coming through
	pts = track(hw, hd, 0.5)
	rows = []
	for (c, n, u, w, yaw, i) in along(pts, 0.42):
		h = rise(u, 3.1, 0.6)
		rows.append([c + n * (0.02 + 0.16 * noise.noise(V(c.x, c.y, z)) + 0.10 * z / 3) + V(0, 0, z - 0.1) for z in [h * q / 8 for q in range(9)]] + [c + n * 0.9 + V(0, 0, h + 0.05), c + n * 1.3 + V(0, 0, h - 0.6)])
	lay(p, "sand_skin", rows, [[mix((0.30, 0.20, 0.12), (0.15, 0.10, 0.07), 0.5 + 0.8 * noise.noise(q * 1.3)) if j < 9 else (0.30, 0.25, 0.10) for j, q in enumerate(row)] for row in rows], out=lambda q: V(-q.x, -q.y, 1.0))
	for (c, n, u, w, yaw, i) in along(pts, 0.55):
		h = rise(u, 3.1, 0.6)
		if rnd(0, 1) < 0.8:
			sphere(p, "stone", rnd(0.10, 0.22), c + n * 0.04 + V(0, 0, rnd(0.1, h * 0.8)), scale=(1.2, 0.8, 0.8), rot=(0, 0, yaw), seg=8, rings=6, smooth=False, bump=0.25, tint=rnd(0.5, 0.85))
	for k in range(15):
		u = (k + 0.5) / 15
		q, n, _u, _w, _y, _i = along(pts, 0.42)[int(u * len(along(pts, 0.42)))]
		h = rise(_u, 3.1, 0.6) + 0.2
		s_ = V(-n.y, n.x, 0) * rnd(-0.9, 0.9)
		root(p, [tuple(q + n * 0.5 + V(0, 0, h)), tuple(q - n * 0.10 + V(0, 0, h * 0.92)), tuple(q - n * rnd(0.15, 0.40) + s_ * 0.4 + V(0, 0, h * 0.55)), tuple(q - n * rnd(0.10, 0.5) + s_ * 0.8 + V(0, 0, h * 0.2)), tuple(q - n * rnd(0.3, 0.9) + s_ + V(0, 0, -0.06))], rnd(0.10, 0.20), 0.045, "wood_dark" if k % 3 else "timber_dark")
	for k in range(10):
		x = rnd(-4.2, 4.2)
		root(p, [(x, hd + 0.2, 3.2), (x + rnd(-0.3, 0.3), hd - 0.45, 3.0), (x + rnd(-0.4, 0.4), hd - 0.6, rnd(1.9, 2.5))], 0.05, 0.008, "wood_dark", 6)
	# shelves between them: plum, plum, plum, pear
	def plums(p, x, z, k):
		lathe(p, "quilt_a" if rnd(0, 1) < 0.86 else "sail_amber", [(0.0, 0.0), (0.085, 0.0), (0.092, 0.17), (0.07, 0.21), (0.0, 0.21)], (x + 0.10, 0, z), n=12, tint=rnd(0.7, 1.1))
		cyl(p, ("paint_cream", "teal", "cream")[int(rnd(0, 2.99))], 0.095, 0.05, (x + 0.10, 0, z + 0.20), n=12)
		return 0.225
	at(p, -2.6, 3.45, 0, 0, lambda: shelf(p, 2.0, 3, 0.48, 0.50, 0.34, plums))
	at(p, 2.7, 3.45, 0, 0, lambda: shelf(p, 2.1, 3, 0.48, 0.50, 0.34, plums))
	at(p, -4.5, 1.9, 0, 78, lambda: shelf(p, 1.6, 2, 0.48, 0.40, 0.34, plums))
	# a barrel of cider, baskets of pears, a ladder, a drying line of apples
	at(p, -4.1, -0.6, 0, 0, lambda: turned(p, Matrix.Translation((0.35, 0, 0.42)) @ Matrix.Rotation(math.radians(-90), 4, 'Y'), lambda: barrel_on(p, (0, 0, 0), 1.25)))
	for sy in (-1, 1):
		box(p, "timber", (0.10, 0.12, 0.30), (-4.35 + 0.1 * sy, -0.6 + 0.26 * sy, 0.12), (0, 0, 0), bevel=0.02)
	def basket(x, y, s_=1.0):
		for z in range(5):
			torus(p, "rope", (0.24 + 0.022 * z) * s_, 0.032 * s_, (x, y, 0.04 + 0.055 * z * s_), seg=16, segr=5, tint=rnd(0.6, 0.95))
		cyl(p, "timber", 0.24 * s_, 0.03, (x, y, 0.02), n=14)
		for k in range(9):
			a, r_ = rnd(0, 6.28), rnd(0, 0.20) * s_
			sphere(p, "sail_amber", 0.075, (x + math.cos(a) * r_, y + math.sin(a) * r_, 0.30 * s_), scale=(1, 1, 1.25), seg=9, rings=7)
	basket(4.3, -0.75)
	basket(4.0, -1.35, 0.85)
	basket(-1.4, 2.9, 0.9)
	tube(p, "rope", sag((-2.0, 3.2, 2.75), (2.0, 3.2, 2.75), 0.28, 12), 0.012, n=4)
	for k in range(9):
		t = (k + 0.5) / 9
		q = V(-2.0 + 4.0 * t, 3.2, 2.75 - 0.28 * 4 * t * (1 - t) - 0.07)
		torus(p, "cream", 0.055, 0.022, q, rot=(90, 0, rnd(-20, 20)), seg=12, segr=5, tint=0.9)
	at(p, 0.4, 1.9, 0, 0, lambda: cyl(p, "stone", 1.05, 0.10, (0, 0, 0.0), n=9, bevel=0.03, tint=0.8))
	for k in range(10):
		a = rnd(-2.8, -0.4)
		q = V(rnd(-3.2, 3.2), rnd(-3.2, 0.6), 0)
		cyl(p, "stone", rnd(0.28, 0.46), 0.06, q, n=7, rot=(0, 0, rnd(0, 60)), bevel=0.02, tint=rnd(0.55, 0.8))
	# a bed for whoever needed one, and a drawing pinned to a root
	for k in range(26):
		a = rnd(0, 6.28)
		tube(p, "straw_reed", [V(3.6 + rnd(-0.7, 0.7), 0.9 + rnd(-0.5, 0.5), 0.04), V(3.6 + rnd(-0.8, 0.8), 0.9 + rnd(-0.5, 0.5), 0.09)], 0.014, n=3)
	def serpentpic(u, v):
		return (0.10, 0.32, 0.36) if abs(v - 0.45 - 0.16 * math.sin(u * 11)) < 0.08 and 0.1 < u < 0.85 else ((0.72, 0.50, 0.12) if (u - 0.88) ** 2 + (v - 0.62) ** 2 < 0.006 else (0.74, 0.67, 0.50))
	picture(p, (0.4, hd - 0.22, 1.6), (0, -1, 0), 0.62, 0.46, serpentpic, "timber")
	for x, y in ((-3.9, 3.2), (4.3, 3.1), (4.6, -2.9), (-4.4, -2.9), (-4.5, 0.6)):
		for m in range(4):
			q = V(x + rnd(-0.25, 0.25), y + rnd(-0.2, 0.2), 0)
			h = rnd(0.10, 0.20)
			tube(p, "cream", [q, q + V(0.01, 0, h)], 0.022, n=6)
			sphere(p, "sail_amber" if m % 2 else "roof_red", 1.0, q + V(0.01, 0, h), scale=(0.075, 0.075, 0.045), seg=10, rings=6)
	for k in range(5):
		box(p, "timber", (0.95, 0.28, 0.09), (-0.8, -hd - 0.12 - 0.30 * k, 0.0 - 0.13 * k), bevel=0.02, tint=rnd(0.7, 1.0) * (1 - 0.12 * k))
	lamp_at(p, -1.35, 3.35, 2.2, 1.5)
	lamp_at(p, 1.35, 3.35, 2.2, 1.5)
	done("room_pear", 0.5)


# ------------------------------------------------------------------ The Abbey of the Round Window: the crypt
@room
def abbey():
	p = begin("room_abbey", 27)
	hw, hd = 5.6, 4.2
	flags(p, hw, hd, "ruin", 0.95, 0.0, (0.60, 0.92), second="flag_warm")
	stonewall(p, hw, hd, 3.3, "ruin_pale", "ruin_pale", tint=(0.55, 0.85), mats=("ruin_pale", "ruin"), row=0.40)
	# ribs of a vault along the back, coming down on short thick pillars
	for x in (-4.5, -1.5, 1.5, 4.5):
		lathe(p, "ruin_pale", [(0.34, 0.0), (0.34, 0.12), (0.24, 0.20), (0.22, 1.30), (0.30, 1.42), (0.36, 1.50), (0.36, 1.62), (0.0, 1.62)], (x, hd - 0.42, 0), n=14, smooth=False, tint=0.95)
	for a, b in ((-4.5, -1.5), (-1.5, 1.5), (1.5, 4.5)):
		pointed(p, (a, hd - 0.42, 0), (b, hd - 0.42, 0), 1.60, 0.36, 0.26, "ruin_pale", 9)
	for x, y in ((-3.0, -0.6), (3.0, -0.6)):
		lathe(p, "ruin_pale", [(0.42, 0.0), (0.42, 0.14), (0.30, 0.22), (0.27, 1.55), (0.36, 1.68), (0.44, 1.76), (0.44, 1.92), (0.0, 1.92)], (x, y, 0), n=16, smooth=False, tint=0.95)
		for k in range(3):
			candle(p, (x + 0.16 * (k - 1), y + 0.08 * (k % 2), 1.92), 0.12 + 0.06 * (k % 2), 0.030)
	# the small window: the great one upstairs, piece for piece, with rock behind it
	c = V(0, hd - 0.10, 1.95)
	torus(p, "ruin_pale", 0.92, 0.13, c, rot=(90, 0, 0), seg=36, segr=7, tint=1.05)
	cyl(p, "slate_board", 0.92, 0.04, c + V(0, 0.06, 0), n=32, rot=(90, 0, 0))
	pane = (("leaf_green", 1.5), ("quilt_b", 2.0), ("sail_amber", 1.1), ("quilt_a", 1.4))
	for ring, (r0, r1, n) in enumerate(((0.16, 0.44, 8), (0.48, 0.82, 16))):
		for k in range(n):
			a0, a1 = (k + 0.08) * math.tau / n, (k + 0.92) * math.tau / n
			g = [[c + V(math.cos(a) * r_, -0.02, math.sin(a) * r_) for r_ in (r0, r1)] for a in (a0, (a0 + a1) / 2, a1)]
			m, t = pane[(k + ring) % 4]
			lay(p, m, g, smooth=False, tint=t, out=lambda q: V(0, -1, 0))
			tube(p, "ruin_pale", [c + V(math.cos(a0 - 0.02) * r0, -0.04, math.sin(a0 - 0.02) * r0), c + V(math.cos(a0 - 0.02) * r1, -0.04, math.sin(a0 - 0.02) * r1)], 0.022, n=4)
	for r_ in (0.15, 0.46):
		torus(p, "ruin_pale", r_, 0.030, c + V(0, -0.03, 0), rot=(90, 0, 0), seg=28, segr=5)
	cyl(p, "sail_amber", 0.13, 0.02, c + V(0, -0.02, 0), n=14, rot=(90, 0, 0), tint=1.3)
	# the altar under it with a cloth, a book on a stand
	box(p, "ruin_pale", (1.9, 0.78, 0.78), (0, hd - 0.78, 0.39), bevel=0.04)
	hanging(p, "cloth_skin", lambda u, v: V(-0.62 + 1.24 * u, hd - 1.20 - 0.015 * math.sin(u * 22), 0.80 - 0.52 * v), 22, 8, lambda u, v, q: (0.62, 0.45, 0.14) if v > 0.84 or abs(u - 0.5) < 0.03 or abs(v - 0.42) < 0.07 and abs(u - 0.5) < 0.16 else (0.72, 0.68, 0.58), back=(0.5, 0.46, 0.38), out=lambda q: V(0, -1, 0))
	box(p, "cream", (1.26, 0.80, 0.02), (0, hd - 0.80, 0.80), bevel=0.0, tint=0.85)
	for sx in (-1, 1):
		box(p, "scroll", (0.24, 0.32, 0.03), (sx * 0.125, hd - 0.80, 0.88), (18, sx * 7, 0), bevel=0.004)
	# desks where they wrote, one with a whale half drawn
	for x, yaw in ((-4.5, 74), (4.5, -74)):
		def desk():
			box(p, "timber", (1.0, 0.60, 0.06), (0, 0, 0.92), (24, 0, 0), bevel=0.012)
			for sx in (-1, 1):
				box(p, "timber_dark", (0.09, 0.42, 0.84), (sx * 0.42, 0.04, 0.42), bevel=0.012)
			box(p, "timber", (0.95, 0.30, 0.06), (0, -0.62, 0.46), bevel=0.012)
			for sx in (-1, 1):
				box(p, "timber_dark", (0.08, 0.26, 0.44), (sx * 0.38, -0.62, 0.22), bevel=0.01)
			box(p, "scroll", (0.56, 0.40, 0.02), (0, -0.02, 0.965), (24, 0, 0), bevel=0.0)
		at(p, x, 1.9, 0, yaw, desk)
	for k in range(9):
		candle(p, (-0.75 + 0.02 * k if k < 4 else 0.62 + 0.03 * k - 0.1, hd - 0.62 - 0.07 * (k % 3), 0.80), rnd(0.08, 0.2), 0.026, k % 2 == 0)
	# niches with sleeping stone monks along the sides
	for sx in (-1, 1):
		c = V(sx * (hw - 0.55), -0.9, 0)
		box(p, "ruin_pale", (0.95, 2.05, 0.50), c + V(0, 0, 0.25), bevel=0.05, tint=0.9)
		sphere(p, "ruin_pale", 1.0, c + V(0, -0.10, 0.60), scale=(0.28, 0.72, 0.20), seg=12, rings=8)
		sphere(p, "ruin_pale", 0.16, c + V(0, 0.76, 0.62), seg=12, rings=8)
		box(p, "ruin_pale", (0.44, 0.30, 0.10), c + V(0, 0.80, 0.54), bevel=0.04)
		sphere(p, "ruin_pale", 1.0, c + V(0, -0.72, 0.62), scale=(0.15, 0.10, 0.17), seg=10, rings=7)
	# the star again, small, in the floor
	for k in range(8):
		a = k * math.tau / 8
		L = 0.95 if k % 2 == 0 else 0.62
		d, s_ = V(math.cos(a), math.sin(a), 0), V(-math.sin(a), math.cos(a), 0)
		for sg, m in ((1, "quilt_a" if k % 2 else "sail_amber"), (-1, "quilt_b")):
			lay(p, m, [[V(0, -1.0, 0.012), V(0, -1.0, 0.012)], [V(0, -1.0, 0.012) + d * 0.34 + s_ * 0.13 * sg, V(0, -1.0, 0.012) + d * L]], smooth=False, tint=1.1, out=lambda q: V(0, 0, 1))
	ivy(p, (-5.2, hd - 0.15, 3.1), 1.8, 0.8, 60, 0.17)
	ivy(p, (4.9, hd - 0.15, 3.1), 1.4, 0.7, 46, 0.17)
	steps_out(p, hd, 1.7, "ruin_pale", 4)
	curb(p, hw, hd, "ruin_pale", 1.05, 0.0, 0.28, 0.42, 0.70)
	lamp_at(p, -3.0, 3.75, 1.45, 1.4)
	lamp_at(p, 3.0, 3.75, 1.45, 1.4)
	done("room_abbey", 0.08)


# ------------------------------------------------------------------ The Salvage Yard: Finch's workshop, in half a ship
@room
def yard():
	p = begin("room_yard", 28)
	hw, hd = 5.6, 3.8
	boards(p, hw, hd, ("timber", "wood", "timber_dark"), 0.36, 0.0, (0.60, 0.92))
	hullwall(p, hw, hd, 3.1, ("wood_teal", "timber", "timber_dark"), "timber_dark", flare=0.50)
	# the hole in the middle, a rim round it, and the frame with the big wheel over it
	box(p, "coal", (1.5, 1.5, 0.02), (0, 0.2, 0.004), bevel=0.0)
	for a, b in (((-0.85, -0.65), (0.85, -0.65)), ((0.85, -0.65), (0.85, 1.05)), ((0.85, 1.05), (-0.85, 1.05)), ((-0.85, 1.05), (-0.85, -0.65))):
		beam(p, V(a[0], a[1], 0.05), V(b[0], b[1], 0.05), 0.20, 0.16, "timber", straps=(0.1, 0.9))
	for sx in (-1, 1):
		beam(p, V(sx * 1.35, 1.35, 0.0), V(sx * 0.12, 1.15, 3.0), 0.16, 0.16, "timber", (0, 1, 0), (0.3, 0.8))
	beam(p, V(-0.45, 1.18, 2.92), V(0.45, 1.18, 2.92), 0.18, 0.18, "timber")
	big = V(0, 0.95, 2.62)
	torus(p, "brass_old", 0.34, 0.06, big, rot=(0, 90, 0), seg=26, segr=6)
	for k in range(6):
		a = k * math.tau / 6
		tube(p, "brass_old", [big, big + V(0, math.cos(a) * 0.33, math.sin(a) * 0.33)], 0.022, n=5)
	for k in range(14):
		torus(p, "iron", 0.055, 0.018, (0, 0.62, 2.45 - 0.14 * k), rot=(90, 0, 90 * (k % 2)), seg=9, segr=4, tint=1.8)
	# eleven hundred boxes
	def boxes_(p, x, z, k):
		w = rnd(0.20, 0.34)
		h = rnd(0.16, 0.28)
		box(p, ("timber_red", "wood_teal", "timber", "wood_orange", "quilt_b")[int(rnd(0, 4.99))], (w, 0.26, h), (x + w / 2, 0, z + h / 2), bevel=0.012, tint=rnd(0.75, 1.15))
		box(p, "cream", (w * 0.55, 0.012, 0.07), (x + w / 2, -0.135, z + h * 0.55), bevel=0.0)
		return w + 0.025
	for x, w in ((-3.55, 2.6), (3.55, 2.6)):
		at(p, x, 3.35, 0, 0, lambda w=w: shelf(p, w, 5, 0.40, 0.30, 0.34, boxes_))
	at(p, -4.95, 1.35, 0, 90, lambda: shelf(p, 2.4, 4, 0.40, 0.30, 0.34, boxes_))
	at(p, 4.95, 1.35, 0, -90, lambda: shelf(p, 2.4, 4, 0.40, 0.30, 0.34, boxes_))
	# the bench: a vice, half a clock, a lamp with a shade
	at(p, -2.7, -1.5, 0, 4, lambda: table(p, 1.7, 0.75, 0.80, "wood", "timber_dark"))
	gear(p, (-3.1, -1.5, 0.90), 0.20, 0.05, 14, "brass", rot=(0, 0, 0))
	gear(p, (-2.8, -1.65, 0.88), 0.12, 0.05, 10, "brass_old", rot=(0, 0, 0))
	cyl(p, "cream", 0.17, 0.05, (-2.45, -1.45, 0.86), n=18)
	torus(p, "brass", 0.175, 0.022, (-2.45, -1.45, 0.90), seg=20, segr=5)
	box(p, "iron", (0.20, 0.14, 0.16), (-2.05, -1.62, 0.92), bevel=0.02, tint=1.8)
	tube(p, "iron", [V(-2.05, -1.80, 0.93), V(-2.05, -1.62, 0.93)], 0.02, n=6, tint=1.8)
	at(p, -2.7, -2.35, 0, 30, lambda: stool(p))
	# spoons on strings, a wheel, an anchor, a figurehead's hand, bells
	tube(p, "rope", sag((-2.2, 3.05, 2.85), (2.2, 3.05, 2.85), 0.18, 12), 0.012, n=4)
	for k in range(13):
		t = (k + 0.5) / 13
		if abs(t - 0.5) < 0.12:
			continue
		q = V(-2.2 + 4.4 * t, 3.05, 2.85 - 0.18 * 4 * t * (1 - t))
		tube(p, "steel", [q, q - V(0, 0, 0.24)], 0.010, n=4)
		sphere(p, "steel", 1.0, q - V(0, 0, 0.29), scale=(0.040, 0.014, 0.060), seg=8, rings=6)
	wheel(p, V(4.4, -1.6, 0.62), 0.52, V(-0.6, -1, 0.15), "wood")
	for k in range(3):
		bell_body(p, (4.9 - 0.42 * (k % 2), -0.5 - 0.42 * (k // 2), 0.0), 0.34)
	coil(p, (3.2, -2.9, 0.03), 0.32, 6, 0.055)
	coil(p, (-4.8, -2.6, 0.03), 0.28, 5, 0.05)
	at(p, 2.4, -1.7, 0, -5, lambda: rug(p, 1.9, 1.3, (0.12, 0.26, 0.28), (0.52, 0.36, 0.14), (0.42, 0.12, 0.08)))
	for a_, b_ in ((-hw, -0.8), (0.8, hw)):
		beam(p, V(a_, -hd - 0.1, 0.05), V(b_, -hd - 0.1, 0.05), 0.24, 0.26, "timber_dark")
	box(p, "timber", (1.5, 0.5, 0.08), (0, -hd - 0.28, -0.05), bevel=0.02)
	lamp_at(p, -1.95, 2.95, 2.1, 1.6)
	lamp_at(p, 1.95, 2.95, 2.1, 1.6)
	done("room_yard", 0.0)


kit.PAL.update({
	"sand_skin": ((0.40, 0.36, 0.28), 0.95, 0.0, None, 0, 0.0),
	"straw_reed": ((0.52, 0.40, 0.19), 0.95, 0.0, None, 0, 0.0),
	"terracotta": ((0.46, 0.20, 0.11), 0.85, 0.0, None, 0, 0.0),
})
if __name__ == "__main__":
	which = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["all"]
	for k, fn in ROOMS.items():
		if "all" in which or k in which:
			fn()
