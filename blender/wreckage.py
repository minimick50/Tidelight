"""What the sea leaves behind, for the first creatures and the first defences: splintered planks, barnacles, armour gone to rust and
verdigris, horns, claws, glassy eyes. Everything is painted on (skin.lay), so one finish serves many colours."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import kit
from critter import V, bez, rot_to
import skin
from skin import mix, step, fbm, curve, dye
from mathutils import Matrix, noise
from heroes import sleeve, laid

# (finishes that data/palette.json has already)
for k, v in {"wood_skin": ((0.40, 0.26, 0.14), 0.95, 0.0, None, 0, 0.0), "crust_skin": ((0.40, 0.20, 0.10), 0.60, 0.0, None, 0, 0.0), "shell_red": ((0.46, 0.175, 0.075), 0.50, 0.0, None, 0, 0.0), "chalk_skin": ((0.70, 0.60, 0.45), 0.90, 0.0, None, 0, 0.0)}.items():
	kit.PAL.setdefault(k, v)

RUST, EMBER, WINE = (0.500, 0.200, 0.080), (0.690, 0.330, 0.130), (0.250, 0.085, 0.045)
TEAL, DEEP, PALE = (0.170, 0.350, 0.330), (0.080, 0.190, 0.195), (0.350, 0.530, 0.470)
BONE, HONEY, WORN = (0.720, 0.560, 0.390), (0.500, 0.310, 0.165), (0.760, 0.500, 0.250)
ROPE = ((0.190, 0.110, 0.050), (0.610, 0.420, 0.210))


def tones(low, mid, high, k0=0.0, f=6.0):
	"""paint in three tones of one colour, cloudy. The flecks and patches of old paint are the game's own: they come with the finish
	(scripts/units/modellib.gd, WEAR): shell_red is rust with verdigris on it, shell_teal verdigris with rust coming through"""
	def paint(q, n=None, t=0.0):
		m, s = fbm(q, f, k0), fbm(q, f * 2.7, k0 + 5)
		return mix(mix(mid, low, 0.35 - 1.2 * m), high, 0.70 * max(0.0, s + 0.20))
	return paint


rusted = lambda k0=0.0, f=6.0: tones(WINE, RUST, EMBER, k0, f)
greened = lambda k0=0.0, f=6.0: tones(DEEP, TEAL, PALE, k0, f)


def plank(p, a, b, up, w, th, seed=0, teal=0.0, sag=0.0, rag=0.05, cols=((0.175, 0.095, 0.048), (0.430, 0.265, 0.135), (0.680, 0.480, 0.285)), nl=9, taper=1.0):
	"""a weathered plank from a to b with its broad face to up: ridged along the grain, cracked, its ends broken off ragged, teal = how much old paint is left on it"""
	a, b, up = V(a), V(b), V(up)
	d = (b - a)
	L, d = d.length, d.normalized()
	nn = (up - d * up.dot(d)).normalized()
	s_ = d.cross(nn).normalized()
	Q = random.Random(seed)
	crack = [Q.uniform(-0.65, 0.65) for _ in range(2)]
	us = [-1.0, -0.72, -0.36, 0.0, 0.36, 0.72, 1.0]
	ring = [(u, 1) for u in us] + [(1.0, 0), (0.6, -1), (-0.6, -1), (-1.0, 0)]
	e0, e1 = [Q.uniform(-0.3, 1.0) * rag for _ in ring], [Q.uniform(-0.3, 1.0) * rag for _ in ring]
	rows, cs = [], []
	for i in range(nl + 1):
		t = i / nl
		row, dy = [], []
		for j, (u, z) in enumerate(ring):
			g = noise.noise(V(u * 3.1 + seed * 1.7, t * L * 2.2, seed))
			fine = noise.noise(V(u * 7.7 + seed, t * L * 3.0, seed + 4))
			ck = min(abs(u - c - 0.10 * math.sin(t * 5 + k)) for k, c in enumerate(crack)) if z == 1 else 1.0
			cut = step(0.16, 0.02, ck) * step(0.0, 0.3, abs(t - 0.5) * 2 + 0.25 * g)
			h = th * (0.5 * z + (0.14 * g + 0.10 * fine - 0.38 * cut if z == 1 else 0.05 * g))
			ww = w / 2 * (1 + 0.10 * g) * (1.0 + (taper - 1.0) * t)
			edge = 0.10 * th if z == 1 and abs(u) == 1 else 0.0
			row.append(a + d * (L * t + (-e0[j] if i == 0 else (e1[j] if i == nl else 0))) + s_ * u * ww + nn * (h - edge + sag * math.sin(math.pi * t)))
			c = mix(cols[0], cols[1], 0.62 + 1.1 * fine)
			c = mix(c, cols[2], max(0.0, 0.9 * g + 0.30) + (0.35 if z == 1 and abs(u) == 1 else 0) + (0.45 if i in (0, nl) else 0))
			if teal > 0 and z >= 0:
				m = fbm(V(u * 0.7, t * L * 2.0, seed * 2.3), 1.7)
				c = mix(c, mix(TEAL, PALE, 0.4 + fine), step(0.5 - teal - 0.06, 0.5 - teal + 0.06, m + 0.30) * (0 if i in (0, nl) else 1))
			dy.append(mix(c, tuple(x * 0.45 for x in cols[0]), cut * 0.85 + (0.55 if z < 0 else 0)))
		rows.append(row)
		cs.append(dy)
	mid = lambda c: a + d * max(0.0, min(L, (c - a).dot(d)))
	skin.lay(p, "wood_skin", rows, cs, wrap=True, caps=True, smooth=False, out=lambda c: c - mid(c) + d * ((c - mid(c)).dot(d)) * 0.5)


def barnacle(p, q, n, r, h=1.0, seed=0, ribs=8, col=BONE):
	"""a fluted cone open at the top"""
	q, n = V(q), V(n).normalized()
	s_ = n.cross(V(0, 0, 1) if abs(n.z) < 0.9 else V(1, 0, 0)).normalized()
	u_ = n.cross(s_)
	Q = random.Random(seed)
	lean = s_ * Q.uniform(-0.12, 0.12) + u_ * Q.uniform(-0.12, 0.12)
	rows, cs = [], []
	for z, k, fl, c in ((-0.12, 1.02, 0.10, 0.55), (0.30, 0.90, 0.12, 0.85), (0.74, 0.74, 0.10, 1.05), (0.98, 0.62, 0.09, 1.25), (0.92, 0.47, 0.03, 0.62), (0.45, 0.30, 0.0, 0.12)):
		row, dy = [], []
		for m in range(ribs * 2):
			a = m * math.tau / (ribs * 2) + seed
			rr = r * k * (1 + (fl if m % 2 else -fl) + 0.06 * math.sin(a * 2 + seed))
			row.append(q + (n + lean) * z * r * h * (1 + (0.06 * math.sin(a * 3 + seed) if z > 0.9 else 0)) + (s_ * math.cos(a) + u_ * math.sin(a)) * rr)
			dy.append(tuple(min(1.0, x * c * (1.12 if m % 2 else 0.74)) for x in mix(col, (0.86, 0.76, 0.60), 0.35 * Q.random())))
		rows.append(row)
		cs.append(dy)
	core = q + n * r * h * 0.6
	skin.lay(p, "chalk_skin", rows, cs, wrap=True, caps=True, out=lambda c: (c - q) - n * (c - q).dot(n))


def barnacles(p, at, spots, seed=0):
	"""a cluster of them. at(x, y) gives a point and which way is out there; spots = [(x, y, radius)]"""
	for k, (x, y, r) in enumerate(spots):
		q, n = at(x, y)
		barnacle(p, q, V(n) + V(0, 0, 0.15), r, 1.0 + 0.5 * noise.noise(V(k * 1.7, seed, 0)), seed + k, 8 if r > 0.05 else 6)


def plate(p, pts, rr, paint, n=14, edge=WORN, square=0.80, lips=(1, 1), up=(0, 0, 1), rows=9, dent=0.02, mat="shell_red"):
	"""one piece of a jointed leg: a hard shell along pts with a rolled rim at each end that has lips. rr = radii (or width and height) along it"""
	pts = [V(q) for q in curve([tuple(q) for q in pts], 24)]
	rr = curve([(r if isinstance(r, tuple) else (r, r)) for r in rr], 24)
	prof = []
	if lips[0]:
		prof += [(0.0, 0.66), (0.005, 0.98), (0.035, 1.07), (0.085, 1.05), (0.105, 0.97)]
	else:
		prof += [(0.0, 0.90)]
	prof += [(0.12 + 0.74 * i / (rows - 1), 1.0) for i in range(rows)]
	if lips[1]:
		prof += [(0.885, 1.00), (0.915, 1.07), (0.965, 1.05), (0.995, 0.95), (1.0, 0.62)]
	else:
		prof += [(1.0, 0.98)]
	grid, cs = [], []
	for t, k in prof:
		x = min(23.999, t * 24)
		i = int(x)
		q = pts[i].lerp(pts[i + 1], x - i)
		w, h = rr[i][0] + (rr[i + 1][0] - rr[i][0]) * (x - i), rr[i][1] + (rr[i + 1][1] - rr[i][1]) * (x - i)
		f = (pts[min(24, i + 2)] - pts[max(0, i - 1)]).normalized()
		s_ = f.cross(V(up))
		s_ = (s_ if s_.length > 0.05 else f.cross(V(0, 1, 0))).normalized()
		u_ = s_.cross(f).normalized()
		row, dy = [], []
		for m in range(n):
			a = m * math.tau / n
			ca, sa = math.cos(a), math.sin(a)
			o = s_ * math.copysign(abs(ca) ** square, ca) * w + u_ * math.copysign(abs(sa) ** square, sa) * h
			rim = k > 1.02
			row.append(q + o * k * (1 + (0 if rim else dent * 2.2 * noise.noise((q + o) * 13))))
			c = paint(row[-1], o, t)
			dy.append(mix(c, edge, 0.70 + 0.3 * noise.noise(row[-1] * 30)) if rim else (tuple(x * 0.35 for x in c) if k < 0.7 else c))
		grid.append(row)
		cs.append(dy)
	near = lambda c: min(pts, key=lambda q: (q - c).length)
	skin.lay(p, mat, grid, cs, wrap=True, caps=True, out=lambda c: c - near(c))


def talon(p, pts, r, paint, n=12, seed=0.0, where=0.42, tip=BONE, lip=True, flat=1.0, up=(0, 0, 1), m=13, mat="shell_tip"):
	"""a horn or the last piece of a leg: crusted at its root, a jagged line, then bare horn down to a sharp point"""
	pts = [V(q) for q in curve([tuple(q) for q in pts], m)]
	grid, cs = [], []
	s_ = None
	for i, q in enumerate(pts):
		t = i / m
		f = (pts[min(m, i + 1)] - pts[max(0, i - 1)]).normalized()
		if s_ is None:
			s_ = f.cross(V(up))
			s_ = s_ if s_.length > 0.05 else f.cross(V(0, 1, 0))
		s_ = (s_ - f * s_.dot(f)).normalized()
		u_ = s_.cross(f).normalized()
		k = r * (1 - t ** 1.7) * (1.10 if lip and 0 < i < 3 else 1.0) * (0.75 if lip and i == 0 else 1.0) + r * 0.02
		row, dy = [], []
		for j in range(n):
			a = j * math.tau / n
			line = where + 0.13 * noise.noise(V(math.cos(a) * 2.2, math.sin(a) * 2.2, seed * 3.1)) + 0.05 * (1 if j % 2 else -1)
			bare = step(line - 0.03, line + 0.03, t)
			ridge = 1.0 + 0.05 * (1 if j % 2 else -1) * bare + 0.07 * (1 - bare) * step(0.2, 0.3, t)
			row.append(q + (s_ * math.cos(a) + u_ * math.sin(a) * flat) * k * ridge)
			horn = mix(mix(HONEY, tip, 0.35 + 0.9 * t + 0.6 * noise.noise(V(a * 2, t * 2, seed))), (0.86, 0.75, 0.58), max(0.0, t - 0.70) * 2.2)
			horn = tuple(x * (1.10 if j % 2 else 0.72 + 0.25 * t) for x in horn)
			c = mix(paint(row[-1], s_, t), horn, bare)
			dy.append(mix(c, WINE, 0.65 * math.exp(-((t - line) / 0.035) ** 2)))
		grid.append(row)
		cs.append(dy)
	near = lambda c: min(pts, key=lambda q: (q - c).length)
	skin.lay(p, mat, grid, cs, wrap=True, caps=True, out=lambda c: c - near(c))


def scuttler(nm, parent, hip, side, ang, reach, r, knee, paint, seed=0.0):
	"""a jointed leg as a part of its own, turning at the hip: two armoured pieces and a talon. Gives back which way it points"""
	hip = V(hip)
	part(nm, parent, hip)
	out = V(side * math.cos(math.radians(ang)), math.sin(math.radians(ang)), 0)
	kn = hip + out * reach * 0.44 + V(0, 0, knee)
	an = hip + out * reach * 0.90 + V(0, 0, knee * 0.35 - hip.z * 0.34)
	ft = V(hip.x, hip.y, 0) + out * reach * 1.02
	dye(sphere(nm, "crust_skin", r * 0.85, hip, seg=10, rings=7), WINE)
	plate(nm, [hip + out * r * 0.2, hip.lerp(kn, 0.55) + V(0, 0, r * 0.25), kn + out * r * 0.1], [r * 0.74, r * 0.98, r * 1.06], paint, rows=5)
	dye(sphere(nm, "crust_skin", r * 0.92, kn + out * r * 0.25, seg=10, rings=7), WINE)
	plate(nm, [kn + out * r * 0.20 - V(0, 0, r * 0.1), kn.lerp(an, 0.55) + out * r * 0.35 + V(0, 0, r * 0.2), an], [r * 1.14, r * 1.16, r * 0.92], paint, rows=6)
	talon(nm, [an + (kn - an).normalized() * r * 0.35, an.lerp(ft, 0.45) + out * r * 0.62, ft], r * 1.02, paint, seed=seed + ang, where=0.36, flat=0.86)
	return out


def nipper(name, parent, shoulder, wrist, side, s, paint, yaw=0.0, tilt=0.0, seed=0.0, m=16, hand=None, mat="shell_red", trim=None, jawpaint=None, arm="shell_red", jaws="shell_tip", horn=(HONEY, BONE), core=None, edge=WORN):
	"""an arm and a claw that opens sideways, so that it shows from above. name + '_f' is the jaw that moves. hand = how the hand is painted
	where that is not like the arm, trim = a metal round the edges of its armour, which then has a second plate over the first.
	arm, jaws = their finishes, horn = the two colours of the jaws, core = something that glows in the cracks of the hand"""
	hand, jawpaint = hand or paint, jawpaint or paint
	sh, wr = V(shoulder), V(wrist)
	part(name, parent, sh)
	el = sh.lerp(wr, 0.48) + V(side * 0.36 * (wr - sh).length, 0, 0.24 * (wr - sh).length)
	dark = tuple(x * 0.45 for x in paint(sh))
	dye(sphere(name, "crust_skin", s * 0.17, sh, seg=10, rings=7), dark)
	plate(name, [sh, sh.lerp(el, 0.5) + V(0, 0, 0.02), el], [s * 0.15, s * 0.19, s * 0.21], paint, rows=5, mat=arm, edge=edge)
	dye(sphere(name, "crust_skin", s * 0.185, el, seg=10, rings=7), dark)
	plate(name, [el, el.lerp(wr, 0.5) + V(side * 0.03 * s, 0, 0.03 * s), wr], [s * 0.21, s * 0.24, s * 0.23], paint, rows=5, mat=arm, edge=edge)
	M = Euler((math.radians(tilt), 0, math.radians(yaw))).to_matrix()
	L = lambda x, y, z: wr + M @ (V(side * x, y, z) * s)
	out = lambda pts: (lambda c: c - min(pts, key=lambda q: (q - c).length))
	# the hand: a fat drop of armour whose front edge breaks off in points over the jaws
	mid = [L(0.0, 0.10, 0), L(0.01, 0.0, 0.01), L(0.02, -0.14, 0.02), L(0.04, -0.32, 0.02), L(0.05, -0.50, 0.01), L(0.05, -0.62, 0.0)]
	size = [(0.12, 0.10), (0.25, 0.20), (0.36, 0.28), (0.41, 0.31), (0.39, 0.29), (0.33, 0.25)]
	mid = [V(q) for q in curve([tuple(q) for q in mid], 12)]
	size = curve(size, 12)
	sx, up_ = M @ V(side, 0, 0), M @ V(0, 0, 1)
	fw = M @ V(0, -1, 0)
	grid, cs = [], []
	for i, q in enumerate(mid):
		row, dy = [], []
		for j in range(m):
			a = j * math.tau / m
			jag = fw * s * 0.085 * (1 if j % 2 else -0.6) * step(0.80, 1.0, i / 12)
			o = sx * math.cos(a) * size[i][0] * s + up_ * math.sin(a) * size[i][1] * s
			row.append(q + o * (1 + 0.05 * noise.noise((q + o) * 9 / s * 0.4)) * (1.03 if i == 12 else 1.0) + jag)
			dy.append(mix(hand(row[-1], o, i / 12), edge, 0.85 * step(0.86, 0.98, i / 12)))
		grid.append(row)
		cs.append(dy)
	skin.lay(name, mat, grid, cs, wrap=True, caps=True, out=out(mid))
	if trim:
		tube(name, trim, grid[-1] + grid[-1][:1], 0.024 * s, n=6)
		over, oc = [], []
		for i in range(8):
			q, k = mid[i], 1.09 + 0.05 * math.sin(math.pi * i / 7)
			over.append([q + (v - q) * k + fw * s * 0.055 * (1 if j % 2 else -0.5) * step(5, 7, i) for j, v in enumerate(grid[i])])
			oc.append([mix(hand(v * 1.1, None, 0), edge, 0.6 * step(5.5, 7, i)) for v in over[-1]])
		skin.lay(name, mat, over, oc, wrap=True, out=out(mid))
		tube(name, trim, over[-1] + over[-1][:1], 0.028 * s, n=6)
		for j in range(0, m, 2):
			sphere(name, trim, 0.026 * s, over[5][j], seg=8, rings=6)
	if core:
		for k in range(4):
			j0 = int(m * (0.10 + 0.13 * k))
			vein = [mid[i] + (grid[i][(j0 + (1 if (i // 2) % 2 else 0)) % m] - mid[i]) * 1.02 for i in range(1 + k % 2, 12, 2)]
			tube(name, core, vein, [0.004 * s + 0.022 * s * math.sin(math.pi * (i + 0.5) / len(vein)) for i in range(len(vein))], n=6)
	def jaw(p, pts, w, inner, seed, n):
		pts = [V(q) for q in curve([tuple(q) for q in pts], 15)]
		grid, cs = [], []
		for i, q in enumerate(pts):
			t = i / 15
			f = (pts[min(15, i + 1)] - pts[max(0, i - 1)]).normalized()
			in_ = (inner - f * inner.dot(f)).normalized()
			ww = w * s * (1 - t ** 2.1) + 0.006 * s
			row, dy = [], []
			for j in range(n):
				a = j * math.tau / n
				ca = math.cos(a)
				bite = 0.0
				if ca > 0.80 and 0.12 < t < 0.90:        # its biting edge, notched like a saw
					bite = ww * (0.46 if i % 2 else -0.10)
				row.append(q + in_ * (ca * ww + bite) + in_.cross(f) * math.sin(a) * ww * 0.80)
				k = noise.noise(V(math.cos(a) * 2, math.sin(a) * 2, t * 3 + seed))
				c = mix(mix(horn[0], horn[1], 0.45 + 0.8 * t + 0.5 * k), tuple(min(1.0, x * 1.15 + 0.08) for x in horn[1]), max(0.0, t - 0.6) * 1.6)
				c = mix(jawpaint(row[-1], in_, t), c, step(0.16, 0.24, t + 0.13 * k + 0.03 * (j % 2)))
				dy.append(mix(c, mix(horn[0], EMBER, 0.6 if horn[1] == BONE else 0.0), 0.45 * step(0.25, 0.5, noise.noise(V(math.cos(a) * 5, math.sin(a) * 5, t * 5 + seed)))))
			grid.append(row)
			cs.append(dy)
		skin.lay(p, jaws, grid, cs, wrap=True, caps=True, out=out(pts))
	jaw(name, [L(0.17, -0.42, 0.0), L(0.33, -0.72, -0.01), L(0.27, -1.02, -0.03), L(0.02, -1.28, -0.05)], 0.255, -sx, seed, 14)
	hinge = L(-0.17, -0.48, 0.0)
	part(name + "_f", name, hinge)
	jaw(name + "_f", [L(-0.16, -0.40, 0.0), L(-0.30, -0.68, 0.0), L(-0.26, -0.92, -0.02), L(-0.06, -1.10, -0.04)], 0.180, sx, seed + 3, 12)


def orb(p, c, r, look, lid=None, seed=0.0, rim=True, mat="shell_red", fire=False):
	"""a great glassy eye: sea-green light that turns to gold low down, a dark ring, a worn brass rim. lid = how the crust round it is painted"""
	c, d = V(c), V(look).normalized()
	side = d.cross(V(0, 0, 1)).normalized()
	up = side.cross(d)
	R_ = rot_to(d)
	sphere(p, "fire_eye" if fire else "eye", r, c, seg=26, rings=18)
	# gold welling up from below, its edge broken
	def cap(lo, hi, nu, nv, lift, hole, mat, col):
		rows = [[c + (d * math.cos(b) + (side * math.cos(a) + up * math.sin(a)) * math.sin(b)) * r * lift for a in [m * math.tau / nu for m in range(nu)]] for b in [lo + (hi - lo) * i / nv for i in range(nv + 1)]]
		skin.lay(p, mat, rows, [[col] * nu for _ in rows], wrap=True, crisp=lambda i, j: False if hole((i + 0.5) / nv, (j + 0.5) * math.tau / nu) else None, out=lambda q: q - c)
	if fire:
		slit = [c + (d * math.cos(b) + up * math.sin(b)).normalized() * r * 1.004 for b in [math.radians(-46 + 92 * i / 12) for i in range(13)]]
		dye(tube(p, "crust_skin", slit, [r * (0.012 + 0.095 * math.sin(math.pi * i / 12)) for i in range(13)], n=7), (0.016, 0.008, 0.006))
	else:
		cap(0.10, 1.45, 48, 14, 1.006, lambda v, a: v * math.sin(a) > -0.36 + 0.20 * noise.noise(V(v * math.cos(a) * 3.2, seed, 1.0)), "glass", (0.95, 0.50, 0.12))
	g1, g2 = c + (d * 0.86 + up * 0.42 + side * 0.24).normalized() * r, c + (d * 0.88 - up * 0.30 - side * 0.32).normalized() * r
	for q, k in ((g1, 0.150), (g2, 0.070)):
		n = (q - c).normalized()
		sphere(p, "white", 1.0, q, scale=(r * k * 0.70, r * k * 1.15, r * 0.028), rot=rot_to(n), seg=12, rings=6)
	dye(torus(p, "crust_skin", r * 0.985, r * 0.055, c + d * r * 0.20, rot=R_, seg=30, segr=6), (0.020, 0.022, 0.024))
	if rim:
		torus(p, "brass_old", r * 1.09, r * 0.115, c + d * r * 0.10, rot=R_, seg=30, segr=8)
	if lid:
		# crust built up round it like a heavy lid above and a lip below
		for sg, a0, a1, wide, fwd in ((1, -14, 194, 0.60, 0.30), (-1, 4, 176, 0.44, 0.10)):
			rows, cs = [], []
			for i in range(17):
				a = math.radians(a0 + (a1 - a0) * i / 16)
				o = side * math.cos(a) + up * math.sin(a) * sg
				k = wide * (0.40 + 0.70 * math.sin(math.pi * i / 16)) * (1 + 0.22 * noise.noise(V(i * 0.9, seed, sg)))
				row, dy = [], []
				for u, h in ((1.02, -0.30), (1.03, 0.10 + fwd), (1.10, 0.22 + fwd), (1.16 + k * 0.5, 0.14 + fwd * 0.7), (1.12 + k, -0.12), (1.10 + k, -0.45)):
					q = c + o * r * u + d * r * (h + 0.06 * noise.noise(V(i * 1.4, u * 6, seed)))
					row.append(q)
					dy.append(mix(lid(q, o, 0), WORN, 0.65 if u in (1.10,) else 0.0))
				rows.append(row)
				cs.append(dy)
			skin.lay(p, mat, rows, cs, smooth=False, out=lambda q: (q - c))


def hoop(p, mat, pts, r, paint, n=9):
	"""a closed ring of metal along pts (the last one joins the first)"""
	pts = [V(q) for q in pts]
	m = len(pts)
	c = sum(pts, V(0, 0, 0)) / m
	flat = sum(((a - c).cross(b - c) for a, b in zip(pts, pts[1:] + pts[:1])), V(0, 0, 0)).normalized()
	rows = []
	for i, q in enumerate(pts):
		o = (pts[(i + 1) % m] - pts[i - 1]).normalized().cross(flat).normalized()
		rows.append([q + (o * math.cos(j * math.tau / n) + flat * math.sin(j * math.tau / n)) * r for j in range(n)])
	rows.append(rows[0])
	skin.lay(p, mat, rows, [[paint(q) for q in row] for row in rows], wrap=True, out=lambda v: v - min(pts, key=lambda q: (q - v).length))


def small_lamp(p, top, s=1.0):
	"""a little brass lantern hanging from top on two links: a pointed cap, a warm six-sided glass between its bars, a drop below"""
	t = V(top)
	for k in range(2):
		torus(p, "brass_old", 0.026 * s, 0.0070 * s, t - V(0, 0, (0.022 + 0.040 * k) * s), rot=(90, 0, 90 * k), seg=10, segr=5)
	c = t - V(0, 0, 0.330 * s)
	lathe(p, "brass_old", [(0.0, 0.258 * s), (0.014 * s, 0.252 * s), (0.018 * s, 0.232 * s), (0.030 * s, 0.222 * s), (0.044 * s, 0.200 * s), (0.078 * s, 0.180 * s), (0.084 * s, 0.170 * s), (0.070 * s, 0.160 * s), (0.0, 0.160 * s)], c, n=12)
	lathe(p, "glass", [(0.040 * s, 0.040 * s), (0.060 * s, 0.075 * s), (0.064 * s, 0.120 * s), (0.056 * s, 0.162 * s)], c, n=12, smooth=False)
	for k in range(6):
		a = k * math.tau / 6
		tube(p, "brass_old", [c + V(math.cos(a) * r, math.sin(a) * r, z) * s for r, z in ((0.044, 0.036), (0.066, 0.076), (0.070, 0.120), (0.062, 0.166))], 0.0068 * s, n=5)
	lathe(p, "brass_old", [(0.0, 0.050 * s), (0.056 * s, 0.050 * s), (0.060 * s, 0.040 * s), (0.044 * s, 0.026 * s), (0.018 * s, 0.014 * s), (0.016 * s, -0.004 * s), (0.0, -0.022 * s)], c, n=12)
	return c + V(0, 0, 0.10 * s)


def slate(p, blob, a0, a1, e0, e1, lift, paint, seed=0, mat="shell_teal", trim="brass_old", nu=10, jag=0.05, r=0.022):
	"""one plate of a lapped roof on a Blob, between two directions round it and two angles down from its top (degrees), its lower edge broken and bound in metal"""
	Q = random.Random(seed)
	teeth = [Q.uniform(-0.3, 1.0) * jag for _ in range(nu + 1)]
	rows, cs = [], []
	for t, k in ((0.0, 0.10), (0.30, 0.40), (0.62, 0.72), (0.90, 0.96), (1.0, 1.0), (1.0, 0.42)):
		row, dy = [], []
		for j in range(nu + 1):
			u = j / nu
			a = math.radians(a0 + (a1 - a0) * u)
			e = math.radians(e0 + (e1 - e0) * t) + teeth[j] * t ** 3
			d = V(math.sin(e) * math.cos(a), math.sin(e) * math.sin(a), math.cos(e))
			row.append(blob.at(d, lift * k * (1.0 - 0.30 * abs(2 * u - 1) ** 4) + 0.012 * noise.noise(V(j * 0.7, t * 4, seed))))
			dy.append(mix(paint(row[-1]), WORN, (0.8 if t == 1.0 else 0.0) + (0.30 if j in (0, nu) else 0.0)))
		rows.append(row)
		cs.append(dy)
	skin.lay(p, mat, rows, cs, out=lambda q: q - blob.c)
	if trim:
		tube(p, trim, rows[4], r, n=6)
	return rows
