"""The landmarks on the islands: arches, columns, walls, the stone lady, the wreck, the two ruined lights, trees.
Each is built round its own origin (front = -y) by explore.py, which then turns it and stands it on the ground."""
from kit import *
import kit
from critter import V, slab, bez, rot_to, leaf, barn, barn_patch, Dome, cracked, weed
from towers import beam, bolt, wave, lashing, around
from buildings import ashlar, door_arch, barrel_on, crate_on, coil
from people import cloth, lantern_big

X = None      # explore.py, set when it loads us


def stone_for():
	return {"tropic": "sandstone", "ruin": "sandstone", "drowned": "stone_dark"}.get(X.LVL.pal, "stone")


def wedge(p, mat, r0, r1, a0, a1, d, c, tilt=0.0, bev=0.030, tint=None):
	"""one arch stone standing in the XZ plane round c, d deep"""
	g = 0.010 / r0
	pts = [(math.cos(a) * r, math.sin(a) * r) for r, a in ((r0, a0 + g), (r1, a0 + g), (r1, (a0 + a1) / 2), (r1, a1 - g), (r0, a1 - g), (r0, (a0 + a1) / 2))]
	poly_prism(p, mat, pts, d, V(c) + V(0, d / 2, 0), (90 + tilt, 0, 0), bevel=bev, tint=rnd(0.80, 1.14) if tint is None else tint)


def vine(p, a, L, out=(0, -0.3, 0), w=0.13, mat="leaf"):
	"""a hanging strand with leaves down both sides"""
	a, out = V(a), V(out)
	n = max(4, int(L / 0.14))
	ph = rnd(0, 6)
	pts = [a + out * math.sin(min(1, t * 2) * 1.57) * 0.35 + V(math.sin(t * 5 + ph) * 0.05, math.cos(t * 4 + ph) * 0.03, -L * t) for t in [i / n for i in range(n + 1)]]
	tube(p, "bark", pts, 0.014, n=4)
	for i in range(1, n + 1):
		for sg in (-1, 1):
			d = V(sg * rnd(0.5, 1.0), rnd(-0.9, -0.1), rnd(-0.6, 0.1)).normalized()
			q = pts[i]
			leaf(p, mat, [q, q + d * w * 0.6 + V(0, 0, 0.02), q + d * w * 1.25 - V(0, 0, w * 0.35)], w * 0.75, d.cross(V(0, 0, 1)), 0, rnd(0.75, 1.25))


def foliage(p, mat, c, r, n, size, flat=0.72):
	"""a clump of single leaves lying over each other like a real crown"""
	c = V(c)
	bm = bmesh.new()
	g = math.pi * (3 - math.sqrt(5))
	k0 = rnd(0, 6)
	for i in range(n):
		z = 1 - (i + 0.5) / n * 1.75
		q = math.sqrt(max(0, 1 - z * z))
		d = V(math.cos(g * i + k0) * q, math.sin(g * i + k0) * q, z)
		o = c + V(d.x * r, d.y * r, d.z * r * flat) * rnd(0.72, 1.06)
		tip = (d * 0.75 + V(rnd(-0.6, 0.6), rnd(-0.6, 0.6), rnd(-0.55, 0.25))).normalized()
		s = tip.cross(d + V(rnd(-0.3, 0.3), rnd(-0.3, 0.3), 0.1)).normalized()
		L = size * rnd(0.75, 1.3)
		up = s.cross(tip)
		if up.dot(d) < 0:
			up = -up
		a, b1, b2, m, e = o, o + tip * L * 0.5 + s * L * 0.24, o + tip * L * 0.5 - s * L * 0.24, o + tip * L * 0.5 + up * L * 0.07, o + tip * L - up * L * 0.10
		vs = [bm.verts.new(q_) for q_ in (a, b1, m, b2, e)]
		fs = [(0, 1, 2), (0, 2, 3), (1, 4, 2), (2, 4, 3)]
		made = [bm.faces.new([vs[k] for k in f]) for f in fs]
		bm.normal_update()
		if made[0].normal.dot(d) < 0:
			bmesh.ops.reverse_faces(bm, faces=made)
	kit._put(p, bm, mat, (0, 0, 0), (0, 0, 0), rnd(0.82, 1.18), True)


def rubble_blocks(pc, mat, n, r0, r1, s=0.42, keep=None):
	for _ in range(n):
		a, r = rnd(0, 6.28), rnd(r0, r1)
		x, y = math.cos(a) * r, math.sin(a) * r
		if keep and not keep(x, y):
			continue
		k = s * rnd(0.6, 1.25)
		box(pc.name, mat, (k * rnd(1.0, 1.6), k, k * rnd(0.6, 0.9)), (x, y, pc.ground(x, y) + k * 0.12), (rnd(-24, 24), rnd(-24, 24), rnd(0, 180)), bevel=0.05, seg=2, tint=rnd(0.75, 1.05))


# ------------------------------------------------------------------ ruins
def pc_arch(pc):
	"""a ruined arch: moulded piers, two rings of wedge stones, what is left of the wall above, and vines"""
	p, mat = pc.name, stone_for()
	pale = "kerb" if mat == "sandstone" else "stone_pale"
	span, spring, d = 1.7, 2.25, 0.92
	for sx in (-1, 1):
		g = pc.ground(sx * span, 0)
		box(p, mat, (1.34, d + 0.44, 0.60), (sx * span, 0, g - 0.06), bevel=0.06, seg=2, tint=rnd(0.85, 1.0))
		box(p, pale, (1.16, d + 0.26, 0.16), (sx * span, 0, g + 0.31), bevel=0.05, seg=2)
		z, i = g + 0.40, 0
		rows = max(3, round((spring - z) / 0.40))
		hh = (spring - z) / rows
		for i in range(rows):
			f = rnd(0.40, 0.60) if i % 2 else rnd(0.0, 0.0)
			if i % 2:
				w = 0.94
				box(p, mat, (w * f - 0.014, d * rnd(0.97, 1.03), hh - 0.018), (sx * span - w / 2 + w * f / 2, 0, z + hh / 2), (0, 0, rnd(-1.5, 1.5)), bevel=0.045, seg=2, tint=rnd(0.80, 1.12))
				box(p, mat, (w * (1 - f) - 0.014, d * rnd(0.97, 1.03), hh - 0.018), (sx * span + w / 2 - w * (1 - f) / 2, 0, z + hh / 2), (0, 0, rnd(-1.5, 1.5)), bevel=0.045, seg=2, tint=rnd(0.80, 1.12))
			else:
				box(p, mat, (0.95, d * rnd(0.97, 1.04), hh - 0.018), (sx * span, 0, z + hh / 2), (0, 0, rnd(-1.5, 1.5)), bevel=0.045, seg=2, tint=rnd(0.80, 1.12))
			z += hh
		box(p, pale, (1.14, d + 0.24, 0.13), (sx * span, 0, spring + 0.02), bevel=0.04, seg=2)
		box(p, pale, (1.26, d + 0.36, 0.10), (sx * span, 0, spring + 0.13), bevel=0.04, seg=2)
	c = V(0, 0, spring + 0.18)
	r0, r1 = span - 0.47, span + 0.02
	n = 11
	for k in range(n):
		a0, a1 = math.pi * k / n, math.pi * (k + 1) / n
		key = k == n // 2
		wedge(p, pale if key else mat, r0 - (0.07 if key else 0), r1 + (0.16 if key else rnd(-0.02, 0.02)), a0, a1, d + (0.18 if key else rnd(-0.04, 0.04)), c, rnd(-1, 1))
	wave(p, c + V(0, -d / 2 - 0.11, (r0 + r1) / 2 + 0.04), (1, 0, 0), (0, 0, 1), 0.15, pale, 0.022)
	m = 13
	side = rnd(0, 1) < 0.5
	for k in range(m):
		a0, a1 = math.pi * k / m, math.pi * (k + 1) / m
		am = (a0 + a1) / 2
		left = am > math.pi / 2
		if (left == side and 0.55 < abs(am - math.pi / 2) < 1.15 and rnd(0, 1) < 0.65):
			continue
		wedge(p, mat, r1 + 0.03, r1 + 0.36, a0, a1, d * 0.92, c, 0, 0.026)
	# the wall that once stood on it, taller on one side
	for row in range(4):
		z = c.z + 0.30 + row * 0.40
		for sx in (-1, 1):
			keep_ = 4 - row if (sx > 0) == side else 2 - row
			inner = math.sqrt(max(0.0, (r1 + 0.42) ** 2 - (z - c.z) ** 2)) if z - c.z < r1 + 0.42 else 0.0
			x = max(inner, 0.02)
			outer = span + 0.47
			while x < outer - 0.12 and keep_ > 0:
				w = min(outer - x, rnd(0.42, 0.70))
				if rnd(0, 1) < 0.88:
					box(p, mat, (w - 0.02, d * rnd(0.90, 0.98), 0.38), (sx * (x + w / 2), 0, z), (rnd(-1, 1), rnd(-1.5, 1.5), rnd(-2, 2)), bevel=0.045, seg=2, tint=rnd(0.80, 1.12))
				x += w
	rubble_blocks(pc, mat, 7, 1.1, 2.9, 0.40, lambda x, y: abs(x) > 0.95 or abs(y) > 1.3)
	lf = "leaf_olive" if X.LVL.pal == "ruin" else "leaf"
	if X.LVL.pal != "drowned":
		for k in range(7):
			a = rnd(0.12, 0.88) * math.pi
			vine(p, c + V(math.cos(a) * (r1 + 0.30), -d * 0.47 * (1 if k % 3 else -1), math.sin(a) * (r1 + 0.30)), rnd(0.7, 1.9), (0, -0.25 if k % 3 else 0.25, 0), 0.15, lf)
	else:
		for k in range(4):
			a = rnd(0.2, 0.8) * math.pi
			weed(p, c + V(math.cos(a) * r1, -d * 0.45, math.sin(a) * r1), 0.8, 3, (0, -0.08, 0), 0.14)


def fluted(p, mat, r0, r1, z0, z1, c=(0, 0), turn=0.0, top=None, tint=None, M=None, n=16):
	"""a drum of a fluted column: n hollows with a sharp edge between them. top(a) -> how much is broken away there"""
	m, h = n * 2, 4
	bm = bmesh.new()
	el = bm.faces.layers.int.new("edge")
	gone = [top(turn + k * 2 * math.pi / m) for k in range(m)] if top else [0.0] * m
	def at(k, z, r, t):
		"""k = how many hundredths of a hollow round, z and r = height and width there, t = 1 at the broken end"""
		x = k / h
		a = turn + (x + 0.5) * 2 * math.pi / n
		q = r * (1.0 - 0.115 * math.sin(math.pi * (x % 1.0)) ** 0.75)
		y = (x * 2) % m
		i = int(y)
		return Vector((c[0] + math.cos(a) * q, c[1] + math.sin(a) * q, z - (gone[i] + (gone[(i + 1) % m] - gone[i]) * (y - i)) * t))
	levels = [(z0, r0, 0), (z0 + (z1 - z0) * 0.5, (r0 + r1) / 2, 0), (z1, r1, 1)]
	hollows = []
	for k in range(n):
		rows = [[bm.verts.new(at(k * h + j, z, r, t)) for j in range(h + 1)] for z, r, t in levels]
		for i in range(2):
			for j in range(h):
				hollows.append(bm.faces.new((rows[i][j], rows[i][j + 1], rows[i + 1][j + 1], rows[i + 1][j])))
	for (z, r, t), up in ((levels[0], False), (levels[2], True)):
		rough = bool(top) and up
		rim = [at(k, z, r, t) for k in range(n * h)]
		mid = sum(rim, Vector()) / len(rim) + Vector((0, 0, 0.05 if rough else 0.0))
		rings = [[bm.verts.new(q) for q in rim]]
		for w in (0.72, 0.40):
			rings.append([bm.verts.new(mid.lerp(q, w) + Vector((0, 0, 0.055 * noise.noise(q * 9 + Vector((w * 7, 0, 0))) if rough else 0.0))) for q in rim[::2 if w > 0.5 else 4]])
		out, x = rings[0], len(rim)
		for w, inner in ((2, rings[1]), (2, rings[2])):
			for k in range(len(inner)):
				a_, b_, c_ = out[(k * w) % len(out)], out[(k * w + 1) % len(out)], out[(k * w + 2) % len(out)]
				i0, i1 = inner[k], inner[(k + 1) % len(inner)]
				for q in ((a_, b_, i0), (b_, i1, i0), (b_, c_, i1)):
					bm.faces.new(q if up else q[::-1])[el] = 1 if rough else 0
			out = inner
		f = bm.verts.new(mid)
		for k in range(len(out)):
			q = (out[k], out[(k + 1) % len(out)], f)
			bm.faces.new(q if up else q[::-1])[el] = 1 if rough else 0
	if M is not None:
		bmesh.ops.transform(bm, matrix=M, verts=bm.verts)
	kit._put(p, bm, mat, (0, 0, 0), (0, 0, 0), rnd(0.88, 1.08) if tint is None else tint, False)
	for f in hollows:
		f.smooth = True


def pc_column(pc, broken=False):
	"""a fluted marble column with a carved head, or the stump and fallen drums of one"""
	p = pc.name
	g = pc.ground(0, 0)
	box(p, "marble", (1.10, 1.10, 0.42), (0, 0, g + 0.02), bevel=0.05, seg=2, tint=0.9)
	box(p, "marble", (0.96, 0.96, 0.12), (0, 0, g + 0.29), bevel=0.03, seg=2)
	z = g + 0.35
	lathe(p, "marble", [(0.0, 0.0), (0.45, 0.0), (0.485, 0.05), (0.46, 0.10), (0.415, 0.12), (0.41, 0.15), (0.44, 0.18), (0.43, 0.22), (0.39, 0.24), (0.0, 0.24)], (0, 0, z), n=24)
	z += 0.24
	if broken:
		h = rnd(0.9, 1.7)
		ph, dp = rnd(0, 6), rnd(0.25, 0.5)
		fluted(p, "marble", 0.375, 0.365, z, z + h, top=lambda a: dp * (0.5 + 0.5 * math.sin(a + ph)) + rnd(0, 0.14))
		a = rnd(-0.6, 0.6) + (math.pi if rnd(0, 1) < 0.5 else 0)
		at = 1.15
		for k in range(3):
			L = rnd(0.62, 0.95)
			at += L / 2
			x, y = math.cos(a) * at, math.sin(a) * at + 0.12 * k
			M = Matrix.Translation(V(x, y, pc.ground(x, y) + 0.24)) @ Euler((0, math.pi / 2, a + rnd(-0.15, 0.15))).to_matrix().to_4x4() @ Matrix.Rotation(rnd(0, 6), 4, 'Z')
			fluted(p, "marble", 0.36, 0.355, -L / 2, L / 2, M=M, top=(lambda q: rnd(0, 0.10)) if k == 2 else None, tint=rnd(0.85, 1.0))
			at += L / 2 + rnd(0.05, 0.28)
		rubble_blocks(pc, "marble", 5, 0.8, 1.6, 0.24)
	else:
		hs = [1.02, 0.96, 0.90]
		r = 0.385
		for i, L in enumerate(hs):
			fluted(p, "marble", r, r - 0.020, z, z + L - 0.012, c=(rnd(-0.02, 0.02), rnd(-0.02, 0.02)), turn=rnd(0, 0.4))
			r -= 0.020
			z += L
		lathe(p, "marble", [(0.325, 0.0), (0.365, 0.03), (0.33, 0.07), (0.34, 0.12), (0.40, 0.28), (0.50, 0.38), (0.0, 0.38)], (0, 0, z), n=24)
		for k in range(8):
			b = k * math.pi / 4
			q = around(1, b, 0)
			slab(p, "marble", [q * 0.345 + V(0, 0, z + 0.06), q * 0.42 + V(0, 0, z + 0.22), q * 0.53 + V(0, 0, z + 0.33), q * 0.57 + V(0, 0, z + 0.26)], q, [0.17, 0.19, 0.13, 0.05], 0.035, 0, rnd(0.95, 1.1))
		for sx in (-1, 1):
			for sy in (-1, 1):
				torus(p, "marble", 0.075, 0.036, (sx * 0.36, sy * 0.36, z + 0.31), rot=(90, 0, 45 * sx * sy), seg=12, segr=5)
		box(p, "marble", (1.02, 1.02, 0.13), (0, 0, z + 0.44), bevel=0.035, seg=2)
		if rnd(0, 1) < 0.7:
			box(p, "sandstone", (rnd(0.9, 1.3), 0.78, 0.34), (rnd(-0.15, 0.15), 0, z + 0.68), (0, 0, rnd(-8, 8)), bevel=0.05, seg=2)
		for k in range(4):
			b = rnd(0, 6.28)
			vine(p, around(0.52, b, z + 0.44), rnd(0.7, 2.0), around(0.25, b, 0), 0.13, "leaf_olive")


def pc_ruin_wall(pc, L=5.0):
	"""a fallen garden wall: fitted courses, a ragged top, an arched window if there is room"""
	p, mat = pc.name, "sandstone"
	n = max(3, int(L / 0.62))
	ph = rnd(0, 6)
	tops = [max(0.35, 1.35 + 0.85 * math.sin(k / n * 5.2 + ph) + rnd(-0.30, 0.30)) for k in range(n)]
	mats = [("sandstone", 5), ("kerb", 1.5), ("flag", 1.5)]
	rh = 0.33
	win = n // 2 if L > 5.5 else -1
	if win > 0:
		for k in (win - 1, win, win + 1):
			tops[k] = max(tops[k], 2.35)
	for k in range(n):
		x0, x1 = -L / 2 + k * L / n, -L / 2 + (k + 1) * L / n
		g = min(pc.ground(x0, 0), pc.ground(x1, 0)) - 0.25
		rows = int((tops[k] + 0.25) / rh)
		for i in range(rows):
			z = g + (i + 0.5) * rh
			if win > 0 and k == win and 0.75 < z - g - 0.25 < 1.80:
				continue
			o = (0.5 if i % 2 else 0.0) * L / n * 0.5
			m = mats[0][0] if rnd(0, 1) < 0.65 else ("kerb" if rnd(0, 1) < 0.5 else "flag")
			w = L / n
			box(p, m, (w - 0.02, 0.56 * rnd(0.93, 1.05), rh - 0.018), ((x0 + x1) / 2 + (o if k < n - 1 and not (win > 0 and abs(k - win) <= 1) else 0), 0, z), (rnd(-1, 1), rnd(-1, 1), rnd(-1.5, 1.5)), bevel=0.040, seg=2, tint=rnd(0.80, 1.12))
		if rnd(0, 1) < 0.55 and not (win > 0 and k == win):
			box(p, "kerb", (L / n * 0.98, 0.70, 0.13), ((x0 + x1) / 2, 0, g + rows * rh + 0.05), (rnd(-2, 2), rnd(-2, 2), rnd(-3, 3)), bevel=0.035, seg=2)
	if win > 0:
		xc = -L / 2 + (win + 0.5) * L / n
		g = pc.ground(xc, 0)
		for k in range(5):
			wedge(p, "kerb", 0.30, 0.50, math.pi * k / 5, math.pi * (k + 1) / 5, 0.66, (xc, 0, g + 1.42), 0, 0.02)
		box(p, "kerb", (0.86, 0.72, 0.10), (xc, 0, g + 0.72), bevel=0.03)
	for _ in range(int(L)):
		x, y = rnd(-L / 2, L / 2), rnd(-1.25, 1.25)
		if abs(y) < 0.4:
			continue
		s = rnd(0.25, 0.48)
		box(p, mat, (s * 1.4, s, s * 0.75), (x, y, pc.ground(x, y) + s * 0.16), (rnd(-20, 20), rnd(-20, 20), rnd(0, 180)), bevel=0.045, seg=2)
	for _ in range(int(L * 1.2)):
		k = int(rnd(0, n - 0.01))
		x = -L / 2 + (k + 0.5) * L / n
		sg = -1 if rnd(0, 1) < 0.7 else 1
		vine(p, (x + rnd(-0.2, 0.2), sg * 0.29, pc.ground(x, 0) + tops[k] - 0.1), rnd(0.5, min(1.7, tops[k] + 0.2)), (0, sg * 0.16, 0), 0.14, "leaf_olive")


def pc_statue(pc):
	"""the stone lady of the garden: a hooded figure in a long pleated robe, holding out an empty lamp"""
	p = pc.name
	g = pc.ground(0, 0)
	for k, (w, h) in enumerate(((2.05, 0.22), (1.72, 0.22), (1.42, 0.62))):
		z = g - 0.10 + sum((0.22, 0.22, 0.62)[:k])
		box(p, "marble", (w, w, h - 0.015), (0, 0, z + h / 2), bevel=0.045, seg=2, tint=0.92 + 0.05 * k)
	box(p, "marble", (1.56, 1.56, 0.11), (0, 0, g + 1.00), bevel=0.04, seg=2)
	for a in range(4):
		n_ = around(1, a * math.pi / 2 - math.pi / 2, 0)
		t_ = V(-n_.y, n_.x, 0)
		wave(p, n_ * 0.725 + V(0, 0, g + 0.62), t_, V(0, 0, 1), 0.33, "kerb", 0.035)
	z0 = g + 1.05
	# robe in deep pleats, gathered at the waist, spreading over the plinth
	lathe(p, "marble", [(0.0, 0.0), (0.40, 0.0), (0.30, 0.9), (0.24, 1.3), (0.0, 1.35)], (0, 0, z0), n=18, scale=(1, 0.85, 1), tint=0.7)
	cloth(p, "marble", [(0.235, 1.18), (0.27, 1.00), (0.33, 0.70), (0.40, 0.36), (0.49, 0.10), (0.60, 0.0)], -90, 270, 15, 0.052, 1.0, 0.86, (0, 0, z0), nu=90)
	cloth(p, "marble", [(0.27, 1.60), (0.31, 1.46), (0.285, 1.28), (0.275, 1.16), (0.33, 1.02)], -90, 270, 11, 0.030, 1.05, 0.80, (0, 0, z0), nu=66)
	torus(p, "marble", 0.255, 0.026, (0, 0, z0 + 1.18), seg=24, segr=6)
	sphere(p, "marble", 1.0, (0, 0, z0 + 1.56), scale=(0.31, 0.21, 0.17), seg=16, rings=10)
	lathe(p, "marble", [(0.095, 0.0), (0.080, 0.10), (0.085, 0.20)], (0, 0.0, z0 + 1.66), n=12)
	h = V(0, -0.020, z0 + 1.96)
	sphere(p, "marble", 1.0, h, scale=(0.130, 0.150, 0.180), seg=16, rings=12)
	slab(p, "marble", [h + V(0, -0.142, 0.045), h + V(0, -0.176, -0.012), h + V(0, -0.160, -0.030)], (0, -1, 0), [0.024, 0.040, 0.040], 0.014)
	for sx in (-1, 1):
		sphere(p, "marble", 1.0, h + V(sx * 0.052, -0.136, 0.022), scale=(0.032, 0.012, 0.012), seg=8, rings=5, tint=0.6)
		tube(p, "marble", [h + V(sx * 0.020, -0.150, 0.060), h + V(sx * 0.055, -0.148, 0.070), h + V(sx * 0.090, -0.120, 0.055)], 0.009, n=4)
	tube(p, "marble", [h + V(-0.035, -0.150, -0.078), h + V(0, -0.160, -0.074), h + V(0.035, -0.150, -0.078)], [0.006, 0.012, 0.006], n=4, tint=0.75)
	cloth(p, "marble", [(0.075, 0.262), (0.150, 0.205), (0.188, 0.080), (0.200, -0.080), (0.215, -0.24), (0.275, -0.42), (0.330, -0.62)], -44, 224, 5, 0.026, 1.0, 0.98, tuple(h + V(0, 0.020, 0)), nu=44, trim="marble", trim_r=0.014)
	sphere(p, "marble", 1.0, h + V(0, 0.035, 0.165), scale=(0.125, 0.125, 0.095), seg=12, rings=7)
	# sleeves and hands held out with the lamp
	lamp = V(0, -0.95, g + 2.95)
	for sx in (-1, 1):
		sh = V(sx * 0.27, -0.04, z0 + 1.55)
		el = V(sx * 0.31, -0.44, z0 + 1.42)
		hd = lamp + V(sx * 0.13, 0.07, -0.24)
		tube(p, "marble", [sh, el, el.lerp(hd, 0.45)], [0.115, 0.125, 0.150], n=10)
		tube(p, "marble", [el.lerp(hd, 0.3), hd], [0.052, 0.040], n=8)
		for k in range(4):
			leaf(p, "marble", [el + V(sx * 0.03 * (k - 1.5), -0.05 * k, -0.06), el + V(sx * 0.03 * (k - 1.5), -0.05 * k, -0.34), el + V(sx * 0.03 * (k - 1.5), -0.06 * k, -0.60)], 0.13, (0, 1, 0), 0.4)
		sphere(p, "marble", 1.0, hd, scale=(0.045, 0.060, 0.030), seg=8, rings=6)
		for k in range(4):
			tube(p, "marble", [hd + V(-sx * 0.01, -0.030 + 0.020 * k, 0.0), hd + V(-sx * 0.060, -0.030 + 0.020 * k, 0.022)], [0.012, 0.009], n=5)
	lathe(p, "bronze", [(0.0, 0.0), (0.17, 0.0), (0.18, 0.025), (0.14, 0.05), (0.0, 0.05)], lamp - V(0, 0, 0.23), n=14, smooth=False)
	lathe(p, "dark_glass", [(0.11, 0.0), (0.135, 0.09), (0.135, 0.20), (0.10, 0.29)], lamp - V(0, 0, 0.18), n=12)
	for k in range(6):
		a = k * math.pi / 3
		tube(p, "bronze", [lamp + around(r, a, z) for r, z in ((0.13, -0.19), (0.158, -0.06), (0.158, 0.03), (0.115, 0.13))], 0.012, n=5)
	lathe(p, "bronze", [(0.17, 0.0), (0.18, 0.02), (0.10, 0.08), (0.04, 0.12), (0.0, 0.13)], lamp + V(0, 0, 0.12), n=14, smooth=False)
	torus(p, "bronze", 0.050, 0.012, lamp + V(0, 0, 0.29), rot=(90, 0, 0), seg=12, segr=5)
	for k in range(5):
		a = rnd(0, 6.28)
		vine(p, around(0.80, a, g + 1.02) * 1.0, rnd(0.4, 0.95), around(0.2, a, 0), 0.14, "leaf_olive")
	rubble_blocks(pc, "marble", 4, 1.2, 1.7, 0.22)


def pc_vault(pc):
	"""a temple front cut into the cliff: steps, pilasters, a carved lintel and a gable (the door slab is an item)"""
	p, mat = pc.name, "sandstone"
	g = pc.ground(0, -1.4)     # it stands on the garden floor, round the door slab, and is moved forward to it below
	box(p, "black", (2.7, 0.6, 2.75), (0, 1.0, g + 1.3), bevel=0)
	for sx in (-1, 1):
		box(p, mat, (0.98, 1.00, 0.55), (sx * 1.72, 0.52, g - 0.05), bevel=0.06, seg=2)
		box(p, "kerb", (0.86, 0.90, 0.14), (sx * 1.72, 0.52, g + 0.29), bevel=0.04, seg=2)
		for k in range(6):
			box(p, mat, (0.72, 0.78 * rnd(0.97, 1.03), 0.385), (sx * 1.72, 0.52, g + 0.56 + k * 0.40), (0, 0, rnd(-1, 1)), bevel=0.045, seg=2, tint=rnd(0.84, 1.10))
		for k in range(3):
			tube(p, "kerb", [(sx * 1.72 + (k - 1) * 0.19, 0.115, g + 0.42), (sx * 1.72 + (k - 1) * 0.19, 0.115, g + 2.66)], 0.050, n=6)
		box(p, "kerb", (0.94, 0.98, 0.13), (sx * 1.72, 0.52, g + 2.80), bevel=0.04, seg=2)
		box(p, "kerb", (1.06, 1.08, 0.11), (sx * 1.72, 0.52, g + 2.92), bevel=0.04, seg=2)
	for k in range(5):
		w = 4.5 / 5
		box(p, mat, (w - 0.02, 1.0, 0.52), (-2.25 + (k + 0.5) * w, 0.52, g + 3.24), bevel=0.045, seg=2, tint=rnd(0.88, 1.08))
	box(p, "kerb", (4.90, 1.20, 0.14), (0, 0.52, g + 3.57), bevel=0.045, seg=2)
	for sx in (-1, 1):
		a, b = V(sx * 2.40, 0.52, g + 3.74), V(0, 0.52, g + 4.78)
		beam(p, a, b, 1.10, 0.20, "kerb", up=(0, 0, 1))
	poly_prism(p, mat, [(-2.05, 0), (2.05, 0), (0, 0.92)], 0.66, (0, 0.95, g + 3.66), (90, 0, 0), bevel=0.02)
	sphere(p, "kerb", 0.17, (0, 0.46, g + 5.02), seg=12, rings=8)
	# the carved lamp with its rays, and waves along the lintel
	cyl(p, "kerb", 0.26, 0.08, (0, 0.32, g + 4.06), rot=(90, 0, 0), n=20, bevel=0.015)
	cyl(p, "bronze", 0.14, 0.05, (0, 0.24, g + 4.06), rot=(90, 0, 0), n=16, bevel=0.01)
	for k in range(9):
		a = math.pi * (0.06 + 0.88 * k / 8)
		tube(p, "kerb", [V(math.cos(a) * 0.34, 0.27, g + 4.06 + math.sin(a) * 0.34), V(math.cos(a) * (0.52 if k % 2 else 0.62), 0.27, g + 4.06 + math.sin(a) * (0.52 if k % 2 else 0.62) * 0.75)], [0.035, 0.012], n=5)
	for x in (-1.55, -0.52, 0.52, 1.55):
		wave(p, (x, -0.02, g + 3.23), (1, 0, 0), (0, 0, 1), 0.34, "kerb", 0.032)
	for k in range(2):
		box(p, "kerb", (3.4 + 0.45 * k, 0.40, 0.17), (0, -0.05 - 0.34 * k, pc.ground(0, -1.45 - 0.34 * k) + 0.03 - 0.02 * k), bevel=0.04, seg=2)
	for sx in (-1, 1):
		c = V(sx * 2.55, -0.35, pc.ground(sx * 2.55, -1.75))
		lathe(p, "kerb", [(0.0, 0.0), (0.34, 0.0), (0.34, 0.12), (0.18, 0.20), (0.15, 0.62), (0.24, 0.74), (0.40, 0.92), (0.42, 1.00), (0.34, 1.00), (0.20, 0.88), (0.0, 0.86)], c, n=16)
		for k in range(5):
			sphere(p, "coal", rnd(0.07, 0.11), c + V(rnd(-0.18, 0.18), rnd(-0.18, 0.18), 0.94), seg=6, rings=5, bump=0.3)
	for k in range(14):
		x = rnd(-2.4, 2.4)
		z = g + 3.68 + max(0.0, 1.0 - abs(x) / 2.4) * 1.0
		vine(p, (x, -0.10, z), rnd(0.5, 1.9) if abs(x) > 1.25 else rnd(0.4, 0.9), (0, -0.2, 0), 0.16, "leaf_olive")
	bmesh_shift = Matrix.Translation(V(0, -1.4, 0))
	for bm, _, _ in P(p).chunks:
		bmesh.ops.transform(bm, matrix=bmesh_shift, verts=bm.verts)


# ------------------------------------------------------------------ the wreck of the Marigold
def pc_hull(pc, ring):
	"""ribs, planking and deck of a broken ship round the walls the game uses, open where the breach is"""
	p = pc.name
	n = len(ring)
	gap = 9
	c = V(sum(q[0] for q in ring) / n, -sum(q[1] for q in ring) / n, 0)
	def G_(x, y):
		return X.LVL.at(x, -y) - pc.y
	def foot(q):
		# she lies on the bank, not on the sea floor beside it
		return max(G_(q.x, q.y), -0.35 - pc.y)
	P_ = [V(q[0], -q[1], 0) for q in ring]
	out = [(q - c).normalized() for q in P_]
	H = [3.3 if i < 2 or i == n - 1 else (3.0 if 2 <= i <= 6 else 2.3) for i in range(n)]
	def side(i, z, k=0.0):
		"""a point on the ship's side: she widens above the bilge and tucks in at the rail"""
		o = 0.62 * math.sin(min(1.0, max(0.0, z) / 3.0) * 2.0) + k
		return P_[i] + out[i] * o + V(0, 0, foot(P_[i]) + z)
	m = 3
	def mix(i, f, z, k=0.0):
		return side(i, z, k).lerp(side((i + 1) % n, z, k), f)
	for i in range(n):
		if i == gap:
			continue
		for j in range(m):
			f = j / m
			h = H[i] + (H[(i + 1) % n] - H[i]) * f + rnd(-0.25, 0.75)
			if i in (gap - 1, gap + 1):
				h *= rnd(0.4, 0.8)
			pts = [mix(i, f, -1.7 + (h + 1.7) * t, -0.12) for t in [q / 7 for q in range(8)]]
			d = out[i].lerp(out[(i + 1) % n], f).normalized()
			slab(p, "timber_dark", pts, d.cross(V(0, 0, 1)), [0.24, 0.25, 0.25, 0.24, 0.23, 0.21, 0.19, 0.16], 0.19, 0.12, rnd(0.8, 1.15))
	rows = 11
	for i in range(n):
		if i == gap:
			continue
		near = i in (gap - 1, gap + 1)
		L = (P_[(i + 1) % n] - P_[i]).length
		for k in range(rows):
			z = -0.52 + k * 0.315
			if z > min(H[i], H[(i + 1) % n]) - 0.1 or (near and z > 1.0 and rnd(0, 1) < 0.55) or rnd(0, 1) < 0.07:
				continue
			a, b = -0.04, 1.04
			if rnd(0, 1) < 0.28:
				a, b = (0.0, rnd(0.45, 0.8)) if rnd(0, 1) < 0.5 else (rnd(0.2, 0.55), 1.0)
			pts = [mix(i, a + (b - a) * t, z + rnd(-0.02, 0.02)) for t in (0, 0.33, 0.67, 1.0)]
			d = (out[i] + out[(i + 1) % n]).normalized()
			mat = "timber" if k < 5 else ("plank_teal" if k < 9 else "timber")
			slab(p, mat, pts, d + V(0, 0, 0.15), 0.29, 0.075, 0.12, rnd(0.62, 1.12))
	# wales, rail stumps, deck beams still spanning the bow end
	for z, w in ((1.30, 0.17), (2.55, 0.20)):
		run = [mix(i, t, z, 0.09) for i in range(0, 8) for t in (0.0, 0.5)]
		slab(p, "timber_dark", run, [((q - c) * 1.0).normalized() for q in run], w, 0.10, 0.1, 1.05)
	for (i, j, f) in ((1, 11, 1.0), (2, 10, 0.62), (4, 8, 1.0), (5, 8, 0.7)):
		a, b = side(i, 2.35, -0.15), side(j, 2.05, -0.15)
		b = a.lerp(b, f)
		slab(p, "timber", [a, a.lerp(b, 0.5) + V(0, 0, 0.10), b], (0, 0, 1), 0.24, 0.20, 0.15, rnd(0.85, 1.05))
	for k in range(9):
		a, b = side(1, 2.55, -0.2).lerp(side(3, 2.55, -0.2), k / 8), side(11, 2.25, -0.2).lerp(side(10, 2.25, -0.2), k / 8)
		if k in (3, 6):
			continue
		b = a.lerp(b, rnd(0.35, 0.8))
		slab(p, "wood", [a, b], (0, 0, 1), 0.27, 0.06, 0.18, rnd(0.65, 1.05))
	# the stern: post, windows and her name board; the bow: stem and bowsprit
	st = side(0, 0)
	o = out[0]
	t_ = V(-o.y, o.x, 0)
	beam(p, st + o * 0.35 - V(0, 0, 0.4), st + o * 0.95 + V(0, 0, 3.7), 0.34, 0.30, "timber_dark", up=o)
	for sg in (-1, 1):
		w = st + o * 0.78 + t_ * sg * 0.75 + V(0, 0, 2.55)
		box(p, "dark_glass", (0.05, 0.52, 0.50), w, (0, -9, math.degrees(math.atan2(o.y, o.x))), bevel=0.0)
		for q in (-0.28, 0.28):
			beam(p, w + t_ * q - V(0, 0, 0.32), w + t_ * q + V(0, 0, 0.32), 0.07, 0.09, "brass_old", up=o)
		for q in (-0.30, 0.30):
			beam(p, w - t_ * 0.32 + V(0, 0, q), w + t_ * 0.32 + V(0, 0, q), 0.07, 0.09, "brass_old", up=o)
	slab(p, "cream", [st + o * 0.92 + t_ * (-1.05 + 0.7 * k) + V(0, 0, 1.92 - 0.05 * abs(k - 1.5)) for k in range(4)], o, 0.30, 0.05, 0.03, 0.92)
	wave(p, st + o * 0.99 + V(0, 0, 1.92), t_, V(0, 0, 1), 0.24, "canvas_teal", 0.020)
	bw = side(6, 0)
	o = (out[6] + V(0.25, 0, 0)).normalized()
	slab(p, "timber_dark", [bw + o * 0.2 - V(0, 0, 0.3), bw + o * 0.65 + V(0, 0, 1.4), bw + o * 0.85 + V(0, 0, 2.7), bw + o * 1.35 + V(0, 0, 3.5)], o.cross(V(0, 0, 1)), [0.45, 0.42, 0.36, 0.26], 0.26, 0.05, 1.0)
	e = bw + o * 3.7 + V(0, 0, 4.0)
	tube(p, "timber", [bw + o * 0.3 + V(0, 0, 2.6), e], [0.17, 0.09], n=9)
	for f in (0.35, 0.7):
		q = (bw + o * 0.3 + V(0, 0, 2.6)).lerp(e, f)
		torus(p, "brass_old", 0.15 - 0.05 * f, 0.026, q, rot=rot_to(e - bw), seg=12, segr=5)
	rope(p, sag(e - V(0, 0, 0.05), side(4, 3.0), 0.7, 10), 0.030)
	leaf(p, "sail", [e.lerp(bw + V(0, 0, 2.8), 0.15 + 0.35 * t) - V(0, 0, 0.5 * t * (1.6 - t) + 0.1) for t in [q / 6 for q in range(7)]], 0.75, (0, 0, 1), 0.5, 0.85)
	# cargo washed about inside, barnacles and weed outside
	for k, (x, y, s) in enumerate(((1.9, 0.5, 0.62), (2.5, 0.0, 0.48), (-2.2, -0.5, 0.55), (3.4, 1.4, 0.45))):
		q = c + V(x, y, 0)
		crate_on(p, V(q.x, q.y, G_(q.x, q.y) - 0.06), s, rnd(0, 90))
	for x, y in ((-1.0, 1.7), (0.2, 2.1), (4.2, 0.3)):
		q = c + V(x, y, 0)
		barrel_on(p, (q.x, q.y, G_(q.x, q.y) - 0.08), 1.0)
	coil(p, c + V(-2.9, 0.6, 0) + V(0, 0, G_(c.x - 2.9, c.y + 0.6)), 0.30, 3, 0.05)
	for i in range(n):
		if i == gap:
			continue
		for _ in range(2):
			q = mix(i, rnd(0.1, 0.9), rnd(0.15, 0.9), 0.08)
			for k in range(6):
				barn(p, q + V(rnd(-0.2, 0.2), rnd(-0.2, 0.2), rnd(-0.16, 0.16)), out[i], rnd(0.06, 0.12), n=6)
		weed(p, mix(i, rnd(0.2, 0.8), rnd(1.2, 2.2), 0.10), rnd(0.6, 1.1), 4, tuple(out[i] * 0.15), 0.16)


def pc_mast(pc, top):
	"""the fallen main mast: banded timber, a yard with its torn sail, shrouds, and the crow's nest at the end"""
	p = pc.name
	d = V(top[0] - pc.x, -(top[1] - pc.z), 0)
	L = d.length
	u = d.normalized()
	s = V(-u.y, u.x, 0)
	g = lambda q: X.LVL.at(pc.x + q.x, pc.z - q.y) - pc.y
	pts = []
	for i in range(8):
		q = d * (i / 7 * 0.87)
		pts.append(V(q.x, q.y, g(q) + 0.30))
	tube(p, "timber", pts, [0.34, 0.33, 0.31, 0.29, 0.27, 0.25, 0.23, 0.21], n=12)
	for k in range(5):
		a = k * 2 * math.pi / 5
		cone(p, "timber", 0.12, rnd(0.4, 0.8), pts[0] + V(0, 0, math.cos(a) * 0.17) + s * math.sin(a) * 0.17, n=5, rot=rot_to(-u + V(0, 0, rnd(-0.2, 0.2))), smooth=False)
	for i in (1, 2, 4, 6):
		torus(p, "iron", 0.345 - i * 0.018, 0.034, pts[i], rot=rot_to(u), seg=16, segr=5)
	lashing(p, pts[3], u, 0.33, 5, 0.032)
	y0, y1 = pts[3] - s * 2.6 + V(0, 0, 0.25), pts[3] + s * 2.5 + V(0, 0, 0.12)
	tube(p, "timber", [y0, pts[3] + V(0, 0, 0.35), y1], [0.09, 0.15, 0.09], n=9)
	for q in (y0, y1):
		sphere(p, "brass_old", 0.11, q, seg=8, rings=6)
	# canvas in long torn gores draped from the yard over the sand
	nu, nv = 14, 7
	for flip in (False, True):
		bm = bmesh.new()
		R_ = random.Random(5)
		lens = [R_.uniform(1.5, 3.0) for _ in range(nu + 1)]
		grid = []
		for i in range(nu + 1):
			a = y0.lerp(pts[3] + V(0, 0, 0.35), min(1, i / nu * 2)) if i <= nu / 2 else (pts[3] + V(0, 0, 0.35)).lerp(y1, i / nu * 2 - 1)
			col = []
			for j in range(nv + 1):
				t = j / nv
				q = a - u * lens[i] * t + s * 0.10 * math.sin(i * 1.7 + t * 4)
				z = g(q) + 0.05 + 0.10 * (0.5 + 0.5 * math.sin(i * 1.3 + j * 1.9))
				q = V(q.x, q.y, max(z, a.z * (1 - t * 2.2) + z * min(1, t * 2.2)))
				col.append(bm.verts.new(q - V(0, 0, 0.012 if flip else 0)))
			grid.append(col)
		R2 = random.Random(9)
		for i in range(nu):
			tear = R2.random() < 0.28
			for j in range(nv):
				hole = tear and j >= 3 or R2.random() < 0.05
				if hole:
					continue
				f = (grid[i][j], grid[i][j + 1], grid[i + 1][j + 1], grid[i + 1][j])
				bm.faces.new(tuple(reversed(f)) if flip else f)
		bm.normal_update()
		fs = list(bm.faces)
		if fs and sum(f.normal.z for f in fs) * (-1 if flip else 1) < 0:
			bmesh.ops.reverse_faces(bm, faces=fs)
		bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
		kit._put(p, bm, "sail", (0, 0, 0), (0, 0, 0), 0.96, True)
	for i in range(0, 15, 2):
		q = y0.lerp(y1, i / 14)
		torus(p, "rope", 0.13, 0.020, q + V(0, 0, 0.10 * math.sin(math.pi * i / 14)), rot=rot_to(s), seg=10, segr=4)
	# shrouds and a ladder of ropes
	for sg in (-1, 1):
		ends = []
		for k in range(4):
			e = pts[2] + s * sg * (1.2 + 0.35 * k) - u * (0.9 - 0.45 * k)
			e = V(e.x, e.y, g(e) + 0.05)
			ends.append(e)
			rope(p, sag(pts[5] + V(0, 0, 0.15), e, 0.15, 6), 0.026)
		for t in (0.35, 0.55, 0.75, 0.92):
			tube(p, "rope", [(pts[5] + V(0, 0, 0.15)).lerp(e, t) - V(0, 0, 0.12) for e in ends], 0.018, n=4)
	# the crow's nest on its side: staves, hoops, a floor, a pennant still tied to it
	nest = V(d.x, d.y, 0)
	nest.z = g(nest) + 0.52
	M = Euler((0, math.radians(80), math.atan2(u.y, u.x))).to_matrix()
	for k in range(14):
		a = k * 2 * math.pi / 14
		if k in (9, 10):
			continue
		q = [nest + M @ V(math.cos(a) * r, math.sin(a) * r, z) for r, z in ((0.52, -0.42), (0.62, 0.0), (0.72, 0.42))]
		slab(p, "timber" if k % 3 else "wood", q, M @ V(math.cos(a), math.sin(a), 0), [0.215, 0.255, 0.29], 0.045, 0.04, rnd(0.8, 1.15))
	for r, z in ((0.575, -0.25), (0.70, 0.27)):
		pts2 = [nest + M @ V(math.cos(a) * (r + 0.045), math.sin(a) * (r + 0.045), z) for a in [k / 20 * 2 * math.pi for k in range(21)]]
		tube(p, "brass_old", pts2, 0.030, n=5)
	cyl(p, "wood", 0.50, 0.05, nest + M @ V(0, 0, -0.42), n=14, rot=M, smooth=False)
	leaf(p, "canvas_teal", [nest + M @ V(-0.4, 0.3, 0.5) + V(0.0, 0.0, 0.1) + s * 1.3 * t - V(0, 0, 0.45 * t * t) for t in [k / 7 for k in range(8)]], 0.36, (0, 0, 1), 0.6)


# ------------------------------------------------------------------ the two ruined lights
def ribs_dome(p, z, r, h, mat="verdigris", n=10):
	prof = [(r, 0.0), (r * 0.97, h * 0.22), (r * 0.84, h * 0.50), (r * 0.60, h * 0.76), (r * 0.30, h * 0.94), (r * 0.10, h)]
	lathe(p, mat, prof, (0, 0, z), n=24)
	for k in range(n):
		a = k * 2 * math.pi / n
		tube(p, "bronze", [around(q + 0.012, a, z + y + 0.01) for q, y in prof], 0.026, n=5)
	lathe(p, "bronze", [(r + 0.02, -0.06), (r + 0.08, -0.04), (r + 0.08, 0.04), (r, 0.06)], (0, 0, z), n=24, smooth=False)


def pc_buoy_light(pc):
	"""the reef's old day-beacon: faded painted blocks, a rusty gallery, a green copper cap with a pane or two gone"""
	p = pc.name
	base = pc.ground(0, 0) - 0.6
	h = 4.7
	ashlar(p, 1.62, 1.52, base, 0.30, [("stone_dark", 2), ("stone", 2)], row=0.30, blen=0.55, bev=0.04, jit=0.03)
	r = lambda z: 1.40 - 0.36 * z / h
	bands = [("cream", 6), ("stone_pale", 1.2)], [("plank_teal", 6), ("stone", 0.9)]
	nb = 5
	for i in range(nb):
		z0, z1 = 0.30 + (h - 0.30) * i / nb, 0.30 + (h - 0.30) * (i + 1) / nb
		ashlar(p, r(z0), r(z1), z0, z1, bands[i % 2], row=0.30, blen=0.52, jit=0.012)
	g = pc.ground(0, -1.5)
	door_arch(p, (0, -r(0.4) - 0.04, max(g, 0.02)), 0.86, 1.72, wood="black", trim="stone_pale")
	slab(p, "timber", [(0.50, -r(0.4) - 0.16, g + 0.05), (0.78, -r(0.4) - 0.52, g + 1.45)], (0.6, -0.6, 0.2), 0.62, 0.06, 0.05, 0.9)
	for a, z in ((-math.pi / 2 + 0.75, 2.6), (-math.pi / 2 - 0.65, 3.5)):
		q = around(r(z) + 0.02, a, z)
		from towers import arch_window
		n0 = len(P(p).chunks)
		arch_window(p, q, 0.30, 0.52, rot=a + math.pi / 2)
		P(p).chunks[n0] = (P(p).chunks[n0][0], "dark_glass", 1.0)
	for k in range(16):
		a = k * math.pi / 8
		slab(p, "stone_pale", [around(r(h) - 0.02, a, h - 0.30), around(r(h) + 0.12, a, h - 0.10), around(r(h) + 0.34, a, h)], (-math.cos(a), -math.sin(a), 1), [0.13, 0.15, 0.16], 0.09, 0, rnd(0.85, 1.1))
	cyl(p, "iron", 1.46, 0.11, (0, 0, h), n=28, smooth=False, bevel=0.02)
	gone = (3, 4)
	n = 14
	for k in range(n):
		a = k * 2 * math.pi / n - math.pi / 2 + 0.2
		if k in gone:
			continue
		tube(p, "rust", [around(1.38, a, h + 0.1), around(1.38, a, h + 0.70)], 0.030, n=6)
		sphere(p, "rust", 0.050, around(1.38, a, h + 0.74), seg=7, rings=5)
	for z in (0.38, 0.70):
		tube(p, "rust", [around(1.38, (gone[1] + 1 + k * 0.5) * 2 * math.pi / n - math.pi / 2 + 0.2, h + z) for k in range(2 * (n - 3) + 1)], 0.024, n=5)
	a = gone[0] * 2 * math.pi / n - math.pi / 2
	tube(p, "rust", [around(1.38, a - 0.25, h + 0.70), around(1.55, a + 0.1, h + 0.45), around(1.62, a + 0.25, h + 0.05)], 0.024, n=5)
	lathe(p, "rust", [(0.90, 0.0), (0.92, 0.05), (0.92, 0.24), (0.98, 0.28), (0.86, 0.30)], (0, 0, h + 0.1), n=10, smooth=False)
	for k in range(10):
		a, b = k * math.pi / 5, (k + 1) * math.pi / 5
		tube(p, "bronze", [around(0.86, a, h + 0.38), around(0.86, a, h + 1.50)], 0.040, n=6)
		if k not in (2, 7):
			A, B = around(0.84, a + 0.05, h + 0.42), around(0.84, b - 0.05, h + 0.42)
			bm = bmesh.new()
			top_ = 1.46 if k not in (4, 8) else 0.95
			f = bm.faces.new([bm.verts.new(q) for q in (A, B, B + V(0, 0, top_ - 0.42), A.lerp(B, 0.5) + V(0, 0, top_ - 0.42 - (0.25 if k in (4, 8) else 0)), A + V(0, 0, top_ - 0.42))])
			kit._put(p, bm, "dark_glass", (0, 0, 0), (0, 0, 0), 1.0, False)
	ribs_dome(p, h + 1.52, 0.98, 0.72)
	lathe(p, "bronze", [(0.12, 0.0), (0.09, 0.08), (0.16, 0.16), (0.17, 0.24), (0.10, 0.32), (0.03, 0.38), (0.0, 0.62)], (0, 0, h + 2.20), n=12)
	bd = Dome((0, 0, 0.0), (1.56, 1.56, 1.0))
	for k in range(9):
		a = rnd(0, 6.28)
		if abs(a - math.pi * 1.5) < 0.6:
			continue
		q = around(1.55, a, rnd(-0.1, 0.4))
		for j in range(6):
			barn(p, q + V(rnd(-0.18, 0.18), rnd(-0.18, 0.18), rnd(-0.12, 0.12)), (math.cos(a), math.sin(a), 0.1), rnd(0.05, 0.10), n=6)
	for k in range(5):
		a = rnd(-0.2, 3.3)
		vine(p, around(r(h) + 0.32, a, h), rnd(0.8, 2.4), around(0.12, a, 0), 0.15, "leaf")
	rubble_blocks(pc, "stone_dark", 8, 1.9, 2.7, 0.42, lambda x, y: y > -1.2 or abs(x) > 1.0)


def pc_broken_light(pc):
	"""the Drowned Light: a great banded tower with its head torn off, the stairs showing, claw marks down its side"""
	p = pc.name
	g = pc.ground(0, 0)
	h = 7.6
	r = lambda z: 2.30 - 0.50 * (z - g) / 8.4
	ashlar(p, 2.62, 2.50, g - 0.7, g + 0.45, [("stone_dark", 1)], row=0.38, blen=0.75, bev=0.05, jit=0.05)
	nb = 6
	for i in range(nb):
		z0, z1 = g + 0.45 + (h - 0.45) * i / nb, g + 0.45 + (h - 0.45) * (i + 1) / nb
		ashlar(p, r(z0), r(z1), z0, z1, [("stone_pale", 4), ("stone", 1.6)] if i % 2 == 0 else [("stone_dark", 4), ("rock", 1.4)], row=0.40, blen=0.70, bev=0.035, jit=0.030)
	# the torn crown: blocks rising to a jagged edge
	for k in range(26):
		a = k * 2 * math.pi / 26
		left = 0.25 + 1.9 * max(0.0, math.sin(a - 0.7)) ** 1.3 + rnd(0, 0.45)
		for j in range(int(left / 0.40)):
			z = g + h + (j + 0.5) * 0.40
			q = around(r(z) - 0.16, a + (0.12 if j % 2 else 0), z)
			box(p, "stone_pale" if j < 3 else "stone_dark", (0.38, r(z) * 2 * math.pi / 26 * 0.96, 0.385), q, (rnd(-3, 3), rnd(-3, 3), math.degrees(a + (0.12 if j % 2 else 0))), bevel=0.045, seg=2, tint=rnd(0.7, 1.0))
	cyl(p, "mortar", r(g + h) - 0.38, 0.08, (0, 0, g + h - 0.6), n=20, smooth=False)
	for k in range(16):
		a = k * 0.33 + 0.6
		z = g + h - 0.45 + k * 0.115
		q = around(0.98, a, z)
		box(p, "stone", (1.15, 0.40, 0.10), q, (0, 0, math.degrees(a)), bevel=0.02, tint=rnd(0.7, 0.95))
	door_arch(p, (0, -r(g + 0.6) - 0.20, g + 0.02), 1.12, 2.30, wood="black", trim="stone_pale")
	from towers import arch_window
	for a, z in ((-math.pi / 2 + 0.55, 3.2), (-math.pi / 2 - 0.55, 5.1), (-math.pi / 2 + 0.25, 6.4), (0.2, 4.2)):
		n0 = len(P(p).chunks)
		arch_window(p, around(r(g + z) + 0.03, a, g + z), 0.42, 0.78, rot=a + math.pi / 2, bars=False)
		P(p).chunks[n0] = (P(p).chunks[n0][0], "black", 1.0)
	# bent frame of the lamp room and a panel of its dome hanging on
	for k in range(9):
		a = k * 2 * math.pi / 9 + 0.2
		p0 = around(1.55, a, g + h + 0.2)
		up = 1.0 + 1.3 * max(0, math.sin(a - 0.7))
		tube(p, "rust", bez(p0, p0 + V(math.cos(a) * 0.2, math.sin(a) * 0.2, up), p0 + V(math.cos(a) * rnd(0.3, 1.2) + rnd(-0.4, 0.4), math.sin(a) * rnd(0.3, 1.0), up * rnd(1.0, 1.5)), 6), [0.065, 0.06, 0.058, 0.055, 0.05, 0.045, 0.035], n=6)
	dm = Dome((1.0, 1.2, g + h + 1.0), (1.2, 1.2, 0.95))
	cracked(p, dm, 9, [("verdigris", 1)], thick=0.06, gap=0.02, sub=2, keep=lambda d: d.z > 0.1 and d.x > -0.1, rough=0.05)
	tube(p, "rust", [around(1.95, math.radians(-160 + 14 * k), g + h - 0.55 + 0.05 * math.sin(k * 2.1)) for k in range(12)], 0.045, n=6)
	# the gouges, torn through the blocks with the dark still in them
	for k in range(3):
		a = -0.95 + k * 0.17
		pts, nn = [], []
		for i in range(9):
			t = i / 8
			z = g + 6.6 - t * 4.6
			pts.append(around(r(z) + 0.035, a + t * 0.28 + 0.02 * math.sin(i * 2.3), z))
			nn.append(around(1, a, 0))
		slab(p, "coal", pts, nn, [0.05, 0.16, 0.22, 0.25, 0.25, 0.23, 0.19, 0.12, 0.03], 0.030, 0, 1.0)
		tube(p, "violet", [q + n_ * 0.035 for q, n_ in zip(pts, nn)], [0.008, 0.030, 0.045, 0.050, 0.050, 0.045, 0.034, 0.020, 0.006], n=5)
	rubble_blocks(pc, "stone_pale", 13, 2.7, 4.2, 0.55, lambda x, y: not (y < -1.6 and abs(x) < 1.8))
	rubble_blocks(pc, "stone_dark", 13, 2.7, 4.4, 0.55, lambda x, y: not (y < -1.6 and abs(x) < 1.8))
	for k in range(6):
		a = rnd(0, 6.28)
		weed(p, around(r(g + 2) + 0.10, a, g + rnd(1.2, 3.0)), 1.1, 4, tuple(around(0.1, a, 0)), 0.18)


# ------------------------------------------------------------------ shells, boats, wood
def pc_claw_shell(pc):
	"""a cast-off claw as long as a rowing boat, half sunk, the corruption still glowing in its cracks"""
	p = pc.name
	g = pc.ground(0, 0)
	hand = Dome((0, 0, g + 0.15), (1.45, 1.00, 0.86))
	sphere(p, "violet", 1.0, hand.c, scale=(1.33, 0.90, 0.76), seg=18, rings=11)
	cracked(p, hand, 24, [("shell_rust", 3), ("shell_teal", 1.6), ("shell_dark", 1)], thick=0.13, gap=0.030, sub=3, rough=0.05, keep=lambda d: d.z > -0.3)
	for k in range(7):
		a = math.radians(-60 + 20 * k)
		q = hand.u(V(-0.75, math.sin(a), math.cos(a)), 1.02)
		cone(p, "horn", 0.13, 0.30, q, n=6, rot=rot_to(hand.n(q) + V(-0.4, 0, 0)), smooth=False)
	for sg, L, w in ((1, 2.9, 0.55), (-1, 2.3, 0.46)):
		f = bez(V(1.0, sg * 0.42, g + 0.25), V(1.0 + L * 0.55, sg * 1.25, g + 0.55), V(1.0 + L, sg * 0.18, g + 0.22), 11)
		rs = [w * (1 - (i / 11) ** 1.7) + 0.02 for i in range(12)]
		tube(p, "shell_rust", f[:5], rs[:5], n=12, tint=0.85)
		tube(p, "shell_tip", f[4:], [q * 1.02 for q in rs[4:]], n=12)
		for i in range(3, 10):
			d = V(0, -sg, 0.1)
			cone(p, "shell_tip", rs[i] * 0.55, rs[i] * 0.85, f[i] + d * rs[i] * 0.70, n=5, rot=rot_to(d + V(0.2, 0, 0)), smooth=False)
	barn_patch(p, hand, (-0.3, -0.5, 0.8), 9, 0.15, 0.32)
	barn_patch(p, hand, (0.4, 0.6, 0.7), 6, 0.12, 0.25)
	for k in range(3):
		weed(p, hand.u(V(rnd(-0.8, 0.6), rnd(-0.8, 0.8), 0.6)), 0.8, 4, (0, -0.1, 0), 0.16)


def strakes(p, L, W, z0, mats, rows=5, skip=None, depth=0.62, dark=1.0, end=0.02):
	"""the planks of an open rowing boat"""
	def at(t, s, sy):
		half = W / 2 * math.sin(math.pi * min(1, max(0, t))) ** 0.55
		a = s * math.pi / 2
		return V((t - 0.5) * L * (0.90 + 0.10 * s), sy * half * math.sin(a) ** 0.75, z0 + depth * s ** 1.6 + 0.26 * abs(t - 0.5) ** 2 * 4 * s)
	n = 11
	for sy in (-1, 1):
		for j in range(rows):
			s0, s1 = 0.12 + 0.88 * j / rows, 0.12 + 0.88 * (j + 1) / rows
			i0, i1 = 0, n
			if skip:
				i0, i1 = skip(sy, j, n)
			if i1 - i0 < 2:
				continue
			pts, nr, ws = [], [], []
			for i in range(i0, i1 + 1):
				t = end + (1 - 2 * end) * i / n
				a, b = at(t, s0, sy), at(t, s1, sy)
				pts.append((a + b) / 2)
				nr.append(V(0.0, sy * max(0.2, s1), -0.6 * (1 - s0)))
				ws.append(max(0.04, (b - a).length * 1.12))
			slab(p, mats[(j + (sy > 0)) % len(mats)], pts, nr, ws, 0.034, 0.05, rnd(0.8, 1.15) * dark)
	return at


def pc_burnt_boat(pc):
	"""the fire-raiders' boat: charred strakes, one side burnt through, embers that never quite go out"""
	p = pc.name
	g = pc.ground(0, 0) - 0.05
	L, W = 3.7, 1.45
	at = strakes(p, L, W, g, ["charred", "timber_dark", "charred"], 5, lambda sy, j, n: (0, n) if sy < 0 or j < 2 else (0, n - 3 - j) if j < 4 else (0, 3), 0.66, 0.75)
	for i in range(8):
		t = 0.12 + 0.76 * i / 7
		for sy in (-1, 1):
			top = 1.12 if sy < 0 or i < 3 else rnd(0.45, 0.8)
			tube(p, "charred", [at(t, s, sy) - V(0, sy * 0.05, -0.02) for s in (0.15, 0.4, 0.7, top)], [0.045, 0.045, 0.04, 0.025], n=5)
	slab(p, "charred", [at(0.03, 0.12, 1) * 1.0, V(0, 0, g + 0.02), at(0.97, 0.12, 1)], (0, 0, 1), 0.16, 0.10, 0.05)
	for x, w in ((-0.9, 1.15), (0.25, 0.7)):
		slab(p, "timber_dark", [(x, -0.62, g + 0.46), (x + 0.03, -0.62 + w, g + 0.44)], (0, 0, 1), 0.24, 0.05, 0.10, 0.6)
	tube(p, "charred", [at(0.0, 0.2, 1), at(0.0, 0.9, 1) + V(-0.10, 0, 0.1), at(0.0, 1.0, 1) + V(-0.22, 0, 0.45)], [0.09, 0.08, 0.06], n=6)
	for k in range(16):
		q = V(rnd(-1.3, 1.5), rnd(-0.35, 0.5), g + 0.10)
		sphere(p, "ember" if k % 2 else "coal", rnd(0.05, 0.11), q, seg=6, rings=5, bump=0.3)
	leaf(p, "charred", [V(0.9 + 0.8 * t, 0.5 + 0.7 * t, g + 0.62 - 0.55 * t) for t in [k / 6 for k in range(7)]], 0.55, (1, -0.6, 0), 0.4)


def palm(pc):
	"""a leaning ringed trunk and a crown of feathered fronds, the old ones hanging dead beneath"""
	p = pc.name
	g = pc.ground(0, 0)
	hgt, lean = rnd(4.4, 5.3), rnd(-0.9, 0.9)
	tr = bez(V(0, 0, g - 0.3), V(lean * 0.1, 0, hgt * 0.5), V(lean, -0.5, hgt), 12)
	tube(p, "bark", tr, [0.30, 0.235] + [0.205 - 0.007 * i for i in range(11)], n=10)
	for i in range(1, 12):
		for f in (0.0, 0.5):
			q = tr[i].lerp(tr[i + 1], f)
			torus(p, "bark_pale", 0.200 - 0.0065 * i, 0.024, q, rot=rot_to(tr[i + 1] - tr[i]), seg=12, segr=4, tint=rnd(0.75, 1.0))
	top = tr[-1]
	up_ = V(0, 0, 1)
	for k in range(17):
		dead = k >= 14
		a = k * 2.399 + rnd(-0.1, 0.1)
		el = rnd(-1.0, -0.8) if dead else 0.95 - k * 0.085
		L = rnd(1.5, 1.8) if dead else rnd(2.0, 2.5)
		h = V(math.cos(a), math.sin(a), 0)
		fr = []
		for j in range(9):
			t = j / 8
			fr.append(top + h * L * t * (0.45 if dead else math.cos(el * 0.6)) + V(0, 0, L * (math.sin(el) * t - (0.35 if dead else 0.85) * t * t)))
		mat = "dune" if dead else "palm"
		tube(p, "bark" if dead else "leaf", fr, [0.040, 0.034, 0.030, 0.026, 0.022, 0.018, 0.014, 0.010, 0.005], n=4)
		tn = rnd(0.72, 1.2)
		for j in range(1, 25):
			t = j / 25
			i = min(7, int(t * 8))
			q = fr[i].lerp(fr[i + 1], t * 8 - i)
			d = (fr[i + 1] - fr[i]).normalized()
			s = d.cross(up_).normalized()
			w = 0.62 * math.sin(math.pi * min(1, t * 0.86 + 0.13)) ** 0.7 + 0.05
			for sg in (-1, 1):
				o = (s * sg + d * 0.55).normalized()
				leaf(p, mat, [q, q + o * w * 0.55 + V(0, 0, 0.03), q + o * w - V(0, 0, w * 0.40)], 0.105, s.cross(d) if s.cross(d).z > 0 else d.cross(s), 0, tn * rnd(0.88, 1.12))
	for k in range(5):
		sphere(p, "wood", 0.125, top + around(0.17, k * 1.26, -0.20), seg=10, rings=7, tint=rnd(0.7, 1.0))


def pc_tree(pc):
	"""palms on the reef, golden ones leaning in the wind, bare storm-bleached ones at the Drowned Light. The green ones are plants (wild.py)"""
	p, pal = pc.name, X.LVL.pal
	if pal == "tropic":
		return palm(pc)
	g = pc.ground(0, 0)
	if pal in ("drowned", "storm"):
		hgt = rnd(2.8, 3.6)
		tr = bez(V(0, 0, g - 0.3), V(rnd(-0.3, 0.3), 0, hgt * 0.5), V(rnd(0.3, 0.8), rnd(-0.2, 0.2), hgt), 7)
		tube(p, "bark_pale", tr, [0.30, 0.24, 0.20, 0.17, 0.14, 0.11, 0.07, 0.03], n=9, tint=0.75)
		for k in range(5):
			a = k * 1.25
			tube(p, "bark_pale", bez(tr[0] + V(0, 0, 0.25), tr[0] + around(0.35, a, 0.18), around(0.75, a, pc.ground(math.cos(a) * 0.75, math.sin(a) * 0.75) - 0.05), 3), [0.13, 0.10, 0.06, 0.02], n=6, tint=0.7)
		for k in range(8):
			b0 = tr[2 + k % 5]
			a = rnd(0, 6.28)
			b1 = b0 + V(math.cos(a) * rnd(0.7, 1.2), math.sin(a) * rnd(0.5, 0.9), rnd(0.2, 0.8))
			tube(p, "bark_pale", bez(b0, b0.lerp(b1, 0.5) - V(0, 0, 0.12), b1, 4), [0.075, 0.055, 0.038, 0.022, 0.008], n=6, tint=0.75)
			for _ in range(2):
				e = b1 + V(rnd(-0.35, 0.35), rnd(-0.35, 0.35), rnd(0.1, 0.4))
				tube(p, "bark_pale", [b0.lerp(b1, rnd(0.6, 0.95)), e], [0.022, 0.005], n=4, tint=0.75)
		return
	lf = "leaf_gold"
	hgt, bend = rnd(2.7, 3.3), rnd(1.4, 1.9)      # leaning away from the wind
	tr = bez(V(0, 0, g - 0.3), V(-0.25 * bend, 0.1, hgt * 0.45), V(0.8 * bend, 0.15, hgt), 7)
	for k in range(3):
		o = around(0.085, k * 2.1, 0)
		tube(p, "bark", [q + V(o.x * math.cos(i * 0.5) - o.y * math.sin(i * 0.5), o.x * math.sin(i * 0.5) + o.y * math.cos(i * 0.5), 0) * (1 - i / 9) for i, q in enumerate(tr)], [0.25, 0.19, 0.165, 0.145, 0.125, 0.11, 0.095, 0.075], n=8, tint=rnd(0.85, 1.1))
	for k in range(6):
		a = k * 1.05 + 0.3
		tube(p, "bark", bez(tr[0] + V(0, 0, 0.32), tr[0] + around(0.42, a, 0.28), around(0.85, a, pc.ground(math.cos(a) * 0.85, math.sin(a) * 0.85) - 0.04), 3), [0.15, 0.12, 0.07, 0.02], n=6)
	crowns = [tr[-1] + V(0.1, 0, 0.35)]
	for k in range(6):
		a = k * 1.05 + rnd(-0.25, 0.25)
		b0 = tr[4 + k % 3]
		b1 = tr[-1] + V(math.cos(a) * rnd(0.9, 1.35), math.sin(a) * rnd(0.8, 1.2), rnd(-0.35, 0.30))
		tube(p, "bark", bez(b0, b0.lerp(b1, 0.5) - V(0, 0, 0.15), b1, 4), [0.095, 0.075, 0.055, 0.04, 0.02], n=6)
		crowns.append(b1)
	for q in crowns:
		sphere(p, lf, 1.0, q, scale=(0.52, 0.50, 0.34), seg=8, rings=6, tint=0.45)
		foliage(p, lf, q, 0.74 * rnd(0.88, 1.15), 95, 0.27)


def pc_crates(pc):
	"""a heap of salvage: crates, a barrel on its side, rope"""
	p = pc.name
	for k, (x, y, s) in enumerate(((-0.45, 0.10, 0.62), (0.22, 0.38, 0.52), (0.05, -0.38, 0.44))):
		crate_on(p, V(x, y, pc.ground(x, y) - 0.06), s, rnd(0, 90))
	if rnd(0, 1) < 0.6:
		crate_on(p, V(-0.38, 0.14, pc.ground(-0.45, 0.1) + 0.56), 0.36, rnd(0, 90))
	n0 = len(P(p).chunks)
	barrel_on(p, (0, 0, -0.36), 1.0)
	x, y = 0.98, -0.05
	M = Matrix.Translation(V(x, y, pc.ground(x, y) + 0.24)) @ Euler((0, math.radians(86), rnd(0, 1.2))).to_matrix().to_4x4()
	for bm, _, _ in P(p).chunks[n0:]:
		bmesh.ops.transform(bm, matrix=M, verts=bm.verts)
	coil(p, (-0.15, -0.95, pc.ground(-0.15, -0.95)), 0.22, 3, 0.040)


def pc_pier(pc):
	"""the jetty where the boat ties up"""
	p = pc.name
	deck_ = 0.82 - pc.y
	y0, y1 = 3.2, -3.0
	for xx in (-0.70, 0.70):
		beam(p, (xx, y0 - 0.05, deck_ - 0.12), (xx, y1, deck_ - 0.12), 0.16, 0.17, "timber_dark")
	y = y0
	while y > y1:
		box(p, "timber" if rnd(0, 1) < 0.7 else "wood", (1.80 + rnd(-0.08, 0.08), 0.255, 0.075), (rnd(-0.03, 0.03), y, deck_ + rnd(-0.012, 0.012)), (rnd(-1, 1), rnd(-1, 1), rnd(-1.5, 1.5)), bevel=0.014, tint=rnd(0.75, 1.15))
		for sx in (-1, 1):
			bolt(p, (sx * 0.70, y, deck_ + 0.042), 0.018, "iron")
		y -= 0.283
	for yy in (2.75, 0.85, -1.05, -2.85):
		for xx in (-0.92, 0.92):
			g = pc.ground(xx, yy)
			top_ = 0.55 if yy < -2 or yy > 2 else 0.16
			cyl(p, "timber", 0.125, deck_ - g + 0.6 + top_, (xx, yy, g - 0.6), r2=0.110, n=10, tint=rnd(0.8, 1.05))
			if top_ > 0.3:
				lathe(p, "brass_old", [(0.115, 0.0), (0.15, 0.01), (0.15, 0.06), (0.12, 0.10), (0.0, 0.12)], (xx, yy, deck_ + top_ - 0.02), n=12, smooth=False)
			for k in range(3):
				torus(p, "rope", 0.135, 0.022, (xx, yy, deck_ + 0.02 + k * 0.040), seg=12, segr=5) if yy < -2 else None
			for k in range(5):
				a = rnd(0, 6.28)
				barn(p, V(xx, yy, -pc.y + rnd(-0.15, 0.25)) + around(0.12, a, 0), (math.cos(a), math.sin(a), 0), rnd(0.035, 0.06), n=6)
	for xx in (-0.92, 0.92):
		rope(p, sag((xx, 2.75, deck_ + 0.42), (xx, -2.85, deck_ + 0.42), 0.30, 14), 0.026) if xx < 0 else None
	q = V(0.66, -2.55, deck_ + 0.03)
	beam(p, V(-0.92, -2.85, deck_), V(-0.92, -2.85, deck_ + 1.85), 0.11, 0.11, "timber", up=(0, 1, 0), straps=(0.3, 0.95))
	beam(p, V(-1.02, -2.85, deck_ + 1.76), V(-0.38, -2.85, deck_ + 1.80), 0.075, 0.085, "timber", straps=(0.93,))
	beam(p, V(-0.92, -2.85, deck_ + 1.38), V(-0.60, -2.85, deck_ + 1.74), 0.05, 0.05, "timber")
	lantern_big(p, V(-0.42, -2.85, deck_ + 1.74), 1.15)
	coil(p, q, 0.17, 3, 0.032)


def pc_driftwood(pc):
	"""a bleached log with broken limbs"""
	p = pc.name
	L = rnd(2.3, 3.3)
	pts = []
	for i in range(8):
		t = i / 7
		x = (t - 0.5) * L
		pts.append(V(x, math.sin(t * 3) * 0.20, pc.ground(x, 0) + 0.15 + 0.05 * math.sin(t * 5)))
	for k in range(3):
		o = around(0.055, k * 2.1, 0)
		tube(p, "driftwood", [q + V(0, o.x * math.cos(i * 0.6) - o.y * math.sin(i * 0.6), o.x * math.sin(i * 0.6) + o.y * math.cos(i * 0.6)) for i, q in enumerate(pts)], [0.14, 0.175, 0.17, 0.155, 0.14, 0.12, 0.09, 0.05], n=7, tint=rnd(0.85, 1.15))
	for k in range(5):
		a = k * 1.25
		tube(p, "driftwood", [pts[0], pts[0] + V(-0.22, math.cos(a) * 0.28, math.sin(a) * 0.24 + 0.05), pts[0] + V(-0.40, math.cos(a) * 0.48, math.sin(a) * 0.38 + 0.06)], [0.095, 0.055, 0.012], n=6, tint=0.95)
	for k in range(3):
		b0 = pts[2 + k * 2 if k < 2 else 5]
		b1 = b0 + V(rnd(-0.3, 0.4), rnd(0.35, 0.7) * (1 if k % 2 else -1), rnd(0.25, 0.55))
		tube(p, "driftwood", bez(b0, b0.lerp(b1, 0.5) + V(0, 0, 0.1), b1, 4), [0.075, 0.06, 0.045, 0.03, 0.012], n=6)
	for k in range(6):
		barn(p, pts[4] + V(rnd(-0.3, 0.3), rnd(-0.06, 0.06), 0.15), (0, 0, 1), rnd(0.035, 0.065), n=6)


TABLE = {"arch": pc_arch, "buoy_light": pc_buoy_light, "pier": pc_pier, "tree": pc_tree, "driftwood": pc_driftwood, "crates": pc_crates,
	"statue": pc_statue, "vault": pc_vault, "broken_light": pc_broken_light, "claw_shell": pc_claw_shell, "burnt_boat": pc_burnt_boat}
