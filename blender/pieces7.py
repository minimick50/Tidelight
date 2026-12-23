"""Things for the first islands to have more to look at: a beachcomber's camp, a giant clam, old jars half buried in the sand, a signpost, and a great stone
face asleep in the ground. Front = -Y, towards the camera."""
from kit import *
import kit
from critter import *
from skin import *
from towers import beam, around
from people import lantern_big
from buildings import crate_on, coil
from pieces5 import *
from pieces6 import ivy, leaves, IVY
from harbour import awning, TEAL, CREAM
from north import cluster
from pieces4 import CLEAR
from pieces2 import dead_lantern
X = None

RUST_RED = (0.46, 0.085, 0.050)
STRIPES = [(TEAL, CREAM), (RUST_RED, CREAM), ((0.60, 0.36, 0.07), CREAM)]


def seed_of(pc, k=0):
	return int(abs(pc.x * 37 + pc.z * 19)) + 11 + k


def pc_beach_camp(pc):
	"""somebody has been living here, and rather well: a striped awning on four poles, a stool, a crate for a table, a lamp and two rods"""
	p = pc.name
	kit.R.seed(seed_of(pc))
	col = STRIPES[seed_of(pc) % 3]
	W, D = 1.35, 0.95
	g = pc.ground(0, 0)
	tops = {}
	for sx in (-1, 1):
		for sy, h in ((1, 2.25), (-1, 1.72)):
			gg = pc.ground(sx * W, sy * D)
			a, b = V(sx * W * 1.06, sy * D * 1.06, gg - 0.3), V(sx * W, sy * D, g + h)
			tube(p, "timber", [a, a.lerp(b, 0.5) + V(0.02 * sx, 0.02, 0), b + (b - a).normalized() * 0.10], [0.062, 0.052, 0.044], n=8, tint=rnd(0.85, 1.1))
			for k in range(3):
				torus(p, "rope", 0.062, 0.014, b - (b - a).normalized() * (0.02 + 0.032 * k), seg=10, segr=4)
			sphere(p, "brass_old", 0.065, b + (b - a).normalized() * 0.12, seg=9, rings=6)
			tops[(sx, sy)] = b
	awning(p, tops[(-1, 1)] - V(0.12, 0, 0), tops[(1, 1)] + V(0.12, 0, 0), (0, -2 * D - 0.18, 0), 0.52, 8, col, 0.22)
	# lines to pegs in the ground
	for sx in (-1, 1):
		e = V(sx * (W + 0.75), D + 0.55, 0)
		e.z = pc.ground(e.x, e.y) + 0.06
		rope(p, [tops[(sx, 1)], tops[(sx, 1)].lerp(e, 0.5) - V(0, 0, 0.05), e], 0.016)
		tube(p, "timber_dark", [e + V(0, 0, 0.12), e - V(0, 0, 0.2)], 0.032, n=6)
	# a mat, the crate with the lamp on it, the stool
	def mat_(u, v):
		q = V((u - 0.5) * 1.9, (v - 0.5) * 1.25 - 0.10, 0)
		q.z = pc.ground(q.x, q.y) + 0.035 + 0.012 * math.sin(u * 17) * math.sin(v * 11)
		return q
	hanging(p, "cloth_skin", mat_, 18, 12, lambda u, v, q: (0.52, 0.36, 0.16) if min(u, 1 - u) < 0.06 or min(v, 1 - v) < 0.08 else (col[0] if (int(u * 9) + int(v * 5)) % 2 else (0.50, 0.40, 0.25)), out=lambda q: V(0, 0, 1))
	crate_on(p, V(0.55, 0.32, g + 0.02), 0.52, 12)
	lamp = V(0.55, 0.30, g + 0.90)
	lantern_big(p, lamp, 0.9)
	lathe(p, "wood", [(0.0, 0.40), (0.20, 0.40), (0.21, 0.35), (0.0, 0.34)], (-0.45, 0.10, g + 0.02), n=14)
	for k in range(3):
		a = k * math.tau / 3 + 0.4
		tube(p, "timber", [V(-0.45 + math.cos(a) * 0.10, 0.10 + math.sin(a) * 0.10, g + 0.37), V(-0.45 + math.cos(a) * 0.19, 0.10 + math.sin(a) * 0.19, g - 0.02)], 0.024, n=6)
	# rods against a pole, and a line of washing nobody has come back for
	for k in range(2):
		a = V(W + 0.18 + 0.16 * k, -D + 0.10, 0)
		a.z = pc.ground(a.x, a.y)
		b = V(W + 0.04 + 0.10 * k, -D + 0.22, g + 2.15 + 0.12 * k)
		tube(p, ("timber_red", "teal_enamel")[k], [a, a.lerp(b, 0.5) + V(0.03, -0.03, 0), b], [0.022, 0.016, 0.006], n=6)
		c = a.lerp(b, 0.22) + V(0, -0.06, 0)
		cyl(p, "brass", 0.052, 0.06, c - V(0.03, 0, 0), n=12, rot=(0, 90, 0))
	coil(p, V(-W - 0.10, -D - 0.15, pc.ground(-W, -D) + 0.05), 0.24, 3, 0.04)
	sphere(p, "float_red", 0.15, V(-W - 0.42, -D + 0.25, pc.ground(-W - 0.4, -D) + 0.14), seg=12, rings=8)
	sphere(p, "bottle_sea", 0.12, V(-W - 0.62, -D + 0.02, pc.ground(-W - 0.6, -D) + 0.10), seg=12, rings=8)


def pc_giant_clam(pc):
	"""a clam as big as an armchair, a little way open, with its frill out and something shining inside"""
	p = pc.name
	kit.R.seed(seed_of(pc))
	g = pc.ground(0, 0)
	R_ = 1.05
	N, M = 44, 12
	def valve(up):
		def f(i, j, inner=False):
			v = (i / N - 0.5) * 2 * 1.42
			u = j / M
			rib = math.cos(v * 9.0)
			r = R_ * u * (1.0 + 0.055 * rib * u ** 2)
			depth = 0.40 * math.sin(min(1, u * 1.02) * math.pi * 0.62) ** 0.8 * (1.0 + 0.10 * rib * u)
			lip = 0.085 * rib * u ** 4
			k = 0.86 if inner else 1.0
			return V(math.sin(v) * r * 1.18, -math.cos(v) * r, (depth * k * (1 - 0.92 * u ** 3) + 0.0) * 1 + lip)
		return f
	def shell_out(i, j):
		u = j / M
		q = noise.noise(V(i * 0.35, j * 0.6, 3)) * 0.5 + 0.5
		a = shade((0.44, 0.36, 0.33), 0.75 + 0.35 * u, 1.0) if False else tuple(x * (0.70 + 0.40 * u + 0.20 * q) for x in (0.44, 0.36, 0.34))
		return a if (j % 3) else tuple(x * 0.72 for x in a)
	def shell_in(i, j):
		u = j / M
		return mix((0.86, 0.70, 0.62), (0.80, 0.46, 0.46), min(1, u * 1.1)) if u < 0.92 else (0.90, 0.80, 0.68)
	def place(ang, flip):
		return Matrix.Translation(V(0, 0.52, g + 0.44)) @ Matrix.Rotation(math.radians(ang), 4, "X") @ Matrix.Diagonal((1, 1, -1 if flip else 1, 1))
	for ang, flip in ((-78, False), (6, True)):
		T = place(ang, flip)
		F = valve(1)
		mid = T @ V(0, -0.45, 0.0)
		away = (T.to_3x3() @ V(0, 0, 1)).normalized()
		lay(p, "shell_skin", [[T @ F(i, j) for i in range(N + 1)] for j in range(M + 1)], [[shell_out(i, j) for i in range(N + 1)] for j in range(M + 1)], out=lambda c, a=away: a)
		lay(p, "tile_pearl", [[T @ (F(i, j, True) - V(0, 0, 0.03)) for i in range(N + 1)] for j in range(M + 1)], [[shell_in(i, j) for i in range(N + 1)] for j in range(M + 1)], out=lambda c, a=away: -a)
	# the frill along the lower lip, blue with paler spots
	T = place(6, True)
	F = valve(1)
	rows = []
	cols = []
	for j in range(5):
		t = j / 4
		row, cr = [], []
		for i in range(N * 2 + 1):
			q = T @ F(i / 2, M * (0.93 - 0.10 * t))
			row.append(q + V(0, -0.05 + 0.10 * t, 0.05 + 0.10 * math.sin(t * math.pi) + 0.030 * math.sin(i * 1.05) * t))
			cr.append(mix((0.030, 0.30, 0.42), (0.16, 0.62, 0.62), t) if (i // 2 + j) % 3 else (0.62, 0.80, 0.55))
		rows.append(row)
		cols.append(cr)
	lay(p, "flesh_skin", rows, cols, out=lambda c: V(0, -0.4, 1))
	lay(p, "flesh_skin", [[q - V(0, 0, 0.02) for q in r] for r in rows], [[tuple(x * 0.4 for x in c) for c in r] for r in cols], out=lambda c: V(0, 0.4, -1))
	sphere(p, "tile_pearl", 0.21, V(0, -0.06, g + 0.54), seg=20, rings=14, tint=1.35)
	for k in range(16):
		a = rnd(-1.3, 1.3)
		barn(p, T @ F(N * (0.5 + a / 2.84), M * rnd(0.35, 0.8)), (math.sin(a), -math.cos(a), -0.5), rnd(0.035, 0.07), n=7)
	leaves(p, (0.75, 0.35, g + 0.05), 0.35, 0.25, 0.12, 12, 0.18, IVY, "leaf_mangrove", 0.5, 5)


def jar(p, c, s, lean, turn, broken=False):
	"""one old jar with two handles and a wave round its shoulder"""
	def f():
		prof = [(0.0, 0.0), (0.10, 0.02), (0.24, 0.24), (0.33, 0.52), (0.34, 0.68), (0.27, 0.86), (0.13, 0.96), (0.115, 1.10), (0.175, 1.16), (0.175, 1.20), (0.11, 1.20), (0.095, 1.05), (0.0, 1.0)]
		if broken:
			prof = [(0.0, 0.0), (0.10, 0.02), (0.24, 0.24), (0.33, 0.52), (0.34, 0.68), (0.31, 0.70), (0.30, 0.52), (0.21, 0.26), (0.0, 0.10)]
		lathe(p, "terracotta", [(r * s, z * s) for r, z in prof], (0, 0, 0), n=20, tint=rnd(0.80, 1.12))
		for z in (0.60, 0.645):
			torus(p, "paint_cream", 0.343 * s, 0.010 * s, (0, 0, z * s), seg=24, segr=4)
		if not broken:
			for sx in (-1, 1):
				tube(p, "terracotta", [V(sx * 0.12, 0, 1.07) * s, V(sx * 0.31, 0, 1.08) * s, V(sx * 0.35, 0, 0.94) * s, V(sx * 0.29, 0, 0.80) * s], 0.032 * s, n=7)
		for k in range(5):
			a = rnd(0, 6.28)
			barn(p, V(math.cos(a) * 0.33, math.sin(a) * 0.33, rnd(0.45, 0.68)) * s, (math.cos(a), math.sin(a), 0), rnd(0.03, 0.05), n=6)
	turned(p, Matrix.Translation(V(c)) @ Matrix.Rotation(math.radians(turn), 4, "Z") @ Matrix.Rotation(math.radians(lean), 4, "X"), f)


def pc_old_jars(pc):
	"""a cargo of jars that never got where it was going, half under the sand"""
	p = pc.name
	kit.R.seed(seed_of(pc))
	at = lambda x, y, d: V(x, y, pc.ground(x, y) - d)
	jar(p, at(-0.35, 0.25, 0.30), 1.05, 16, 10)
	jar(p, at(0.42, 0.42, 0.42), 0.95, -22, -30)
	jar(p, at(0.95, -0.05, -0.16), 0.90, 82, 62)
	jar(p, at(-1.00, -0.10, 0.12), 0.85, 74, 128, True)
	# what was in the broken one
	for k in range(9):
		q = at(-0.62 + rnd(-0.30, 0.42), -0.62 + rnd(-0.22, 0.22), -0.05)
		sphere(p, ("bottle_sea", "bottle_sea", "tile_pearl")[k % 3], rnd(0.045, 0.080), q, scale=(1, 0.8, 0.6), seg=8, rings=5)
	for k in range(5):
		q = at(-0.90 + rnd(-0.35, 0.35), -0.45 + rnd(-0.15, 0.25), -0.03)
		box(p, "terracotta", (rnd(0.10, 0.20), rnd(0.08, 0.15), 0.03), q, (rnd(-30, 30), rnd(-30, 30), rnd(0, 90)), bevel=0.008, tint=rnd(0.8, 1.1))
	leaves(p, at(0.05, 0.62, -0.06), 0.55, 0.20, 0.13, 16, 0.20, IVY, "leaf_mangrove", 0.4, 5)


def pc_signpost(pc):
	"""a leaning post with a lamp on it, and three boards that disagree"""
	p = pc.name
	kit.R.seed(seed_of(pc))
	g = pc.ground(0, 0)
	a, b = V(0, 0, g - 0.35), V(0.10, 0.03, g + 2.35)
	tube(p, "timber", [a, a.lerp(b, 0.5) + V(0.03, 0, 0), b], [0.095, 0.085, 0.075], n=9)
	sphere(p, "brass_old", 0.10, b + V(0, 0, 0.02), seg=10, rings=7)
	for k in range(4):
		torus(p, "rope", 0.100, 0.020, a.lerp(b, 0.47) + V(0, 0, 0.036 * k), seg=12, segr=5)
	for z, way, yaw, mat, L in ((1.98, 1, -14, "teal_enamel", 1.02), (1.66, -1, 12, "paint_cream", 0.92), (1.36, 1, 9, "timber_red", 0.80)):
		c = a.lerp(b, (z + 0.35) / 2.70) + V(0, -0.10, 0)
		def f(way=way, mat=mat, L=L):
			pts = [(-0.24, -0.115), (L - 0.20, -0.115), (L, 0.0), (L - 0.20, 0.115), (-0.24, 0.115)]
			poly_prism(p, mat, [(x * way, y) for x, y in (pts if way > 0 else pts[::-1])], 0.045, (0, 0, 0), bevel=0.010, tint=rnd(0.85, 1.05))
			for x in (-0.10, 0.10):
				sphere(p, "brass", 0.020, (x * way, 0.05, 0.05), seg=6, rings=4)
			# a wavy line, for a word nobody can read from here
			ink = "timber_dark" if mat == "paint_cream" else "paint_cream"
			tube(p, ink, [V((0.10 + 0.05 * i) * way, 0.028 * math.sin(i * 1.9), 0.050) for i in range(int((L - 0.36) / 0.05))], 0.012, n=4)
		turned(p, Matrix.Translation(c) @ Matrix.Rotation(math.radians(yaw), 4, "Z") @ Matrix.Rotation(math.radians(90), 4, "X"), f)
	arm = b - V(0, 0, 0.10)
	tube(p, "brass_old", [arm, arm + V(-0.30, -0.10, 0.10), arm + V(-0.52, -0.16, 0.0)], 0.022, n=6)
	lantern_big(p, arm + V(-0.52, -0.16, -0.01), 0.95)
	for k in range(7):
		an = k * math.tau / 7 + rnd(-0.2, 0.2)
		q = V(math.cos(an) * 0.30, math.sin(an) * 0.28, 0)
		q.z = pc.ground(q.x, q.y) + 0.05
		rock_ = rnd(0.11, 0.18)
		box(p, ("wall", "ruin", "ruin_pale")[k % 3], (rock_ * 1.4, rock_ * 1.2, rock_), q, (rnd(-12, 12), rnd(-12, 12), rnd(0, 90)), bevel=0.035, tint=rnd(0.85, 1.1))
	leaves(p, (0.10, 0.25, g + 0.05), 0.38, 0.22, 0.14, 12, 0.19, IVY, "leaf_mangrove", 0.4, 5)


def pc_stone_face(pc):
	"""one of the First Keepers, very large, up to the chin in the ground, with his eyes shut and a lamp dish on his head"""
	p = pc.name
	kit.R.seed(seed_of(pc))
	s = 1.0
	g = pc.ground(0, 0)
	H = 3.1
	G = lambda x, c, w: math.exp(-((x - c) / w) ** 2)
	def skin_(u, th):
		body = 0.98 * (1.0 - 0.22 * G(u, 0.02, 0.16)) * (1.0 if u < 0.72 else math.sqrt(max(0.0, 1.0 - ((u - 0.72) / 0.30) ** 2)))
		c = max(0.0, math.cos(th))
		a = abs(th)
		d = 0.0
		nose = max(0.0, min(1.0, (0.70 - u) / 0.28)) if 0.42 < u < 0.70 else (max(0.0, (u - 0.385) / 0.035) if 0.385 < u <= 0.42 else 0.0)
		d += (0.14 + 0.30 * nose) * nose ** 0.5 * G(a, 0, 0.13 + 0.09 * nose) if nose > 0 else 0.0
		d += 0.19 * G(u, 0.715, 0.034) * G(a, 0.18, 0.62)
		d -= 0.20 * G(u, 0.635, 0.050) * G(a, 0.42, 0.20)
		d += 0.175 * G(u, 0.622, 0.032) * G(a, 0.42, 0.155)
		d -= 0.075 * G(u, 0.596, 0.009) * G(a, 0.42, 0.18)
		d += 0.060 * G(u, 0.47, 0.07) * G(a, 0.62, 0.20)
		d += 0.115 * G(a, 0, 0.27) * (G(u, 0.322, 0.017) + 1.15 * G(u, 0.278, 0.020))
		d -= 0.090 * G(u, 0.300, 0.009) * G(a, 0, 0.30)
		d += 0.16 * G(u, 0.195, 0.045) * G(a, 0, 0.26)
		d -= 0.030 * G(u, 0.36, 0.03) * G(a, 0.05, 0.05)
		d += 0.10 * G(a, 1.52, 0.10) * G(u, 0.55, 0.10)      # ears
		rough_ = 0.030 * noise.noise(V(math.sin(th) * 3.2, math.cos(th) * 3.2, u * 7)) + 0.014 * noise.noise(V(math.sin(th) * 9, math.cos(th) * 9, u * 20))
		r = body + d + rough_
		return V(math.sin(th) * r * 0.90, -math.cos(th) * r * 1.02, u * H)
	NU, NV = 66, 72
	def f():
		grid = [[skin_(i / NU, (j / NV) * math.tau - math.pi) for j in range(NV)] for i in range(NU + 1)]
		lay(p, "ruin_pale", grid, wrap=True, caps=True, out=lambda c: V(c.x, c.y, 0.25 * (c.z - H * 0.5)))
		# a band of cut stones round the brow, with a wave on the front one
		for k in range(15):
			a = (k / 15) * math.tau
			q = V(math.sin(a) * 0.90, -math.cos(a) * 1.02, H * 0.805)
			box(p, ("wall", "ruin", "ruin_pale")[k % 3], (0.40, 0.22, 0.26), q, (0, 0, math.degrees(a)), bevel=0.035, tint=rnd(0.88, 1.12))
		disc(p, V(0, -1.165, H * 0.805), (0, -1, 0), 0.15, lambda r, a: (0.62, 0.42, 0.12) if r > 0.75 else (0.060, 0.30, 0.30), "shell_skin")
		# the dish, and what still glows in it
		lathe(p, "brass_old", [(0.0, 0.0), (0.14, 0.0), (0.16, 0.10), (0.46, 0.24), (0.50, 0.32), (0.45, 0.33), (0.40, 0.27), (0.0, 0.20)], (0, 0, H * 0.985), n=20, smooth=False)
		cluster(p, (0, 0, H * 0.985 + 0.12), (0.02, -0.03, 1), 0.95, 5, 0.30, CLEAR, 0.16)
	turned(p, Matrix.Translation(V(0, -0.55, g - 0.35)) @ Matrix.Rotation(math.radians(8), 4, "Y") @ Matrix.Rotation(math.radians(-40), 4, "X"), f)
	for a, L, w in ((V(1.02, 0.75, g + 1.30), 1.0, 0.40), (V(-0.92, 0.95, g + 1.45), 1.1, 0.36)):
		ivy(p, a, L, w, 18, 0.16, (a.x, -0.4, 0.15))
	for k in range(9):
		an = rnd(0, 6.28)
		q = V(math.cos(an) * rnd(1.15, 1.6), 0.5 + math.sin(an) * rnd(1.5, 1.9), 0)
		q.z = pc.ground(q.x, q.y) + 0.06
		rr = rnd(0.16, 0.34)
		box(p, ("wall", "ruin", "ruin_pale")[k % 3], (rr * 1.4, rr * 1.1, rr), q, (rnd(-18, 18), rnd(-18, 18), rnd(0, 90)), bevel=0.045, tint=rnd(0.85, 1.1))
	leaves(p, (0, -1.15, g + 0.06), 1.1, 0.30, 0.18, 34, 0.21, IVY, "leaf_mangrove", 0.4, 5)


def cup(p, c, s=1.0, mat="brass_old"):
	c = V(c)
	lathe(p, mat, [(0.0, 0.0), (0.045 * s, 0.0), (0.050 * s, 0.10 * s), (0.040 * s, 0.10 * s), (0.036 * s, 0.02 * s), (0.0, 0.02 * s)], c, n=9)
	tube(p, mat, [c + V(0.048 * s, 0, 0.08 * s), c + V(0.085 * s, 0, 0.055 * s), c + V(0.046 * s, 0, 0.025 * s)], 0.009 * s, n=4)


def pc_raider_table(pc):
	"""a hatch cover on barrels, benches either side, and supper left where it was"""
	p = pc.name
	kit.R.seed(seed_of(pc))
	g = pc.ground(0, 0)
	z = g + 0.80
	for x in (-1.25, 1.25):
		barrel = [(0.0, 0.0), (0.24, 0.0), (0.31, 0.20), (0.33, 0.38), (0.31, 0.56), (0.24, 0.74), (0.0, 0.74)]
		lathe(p, "timber", barrel, (x, 0, g), n=14, smooth=False, tint=rnd(0.8, 1.0))
		for h in (0.13, 0.60):
			torus(p, "iron" if "iron" in kit.PAL else "rust", 0.300, 0.020, (x, 0, g + h), seg=16, segr=4)
	for k in range(5):
		box(p, ("timber", "timber_dark", "wood")[k % 3], (3.5 + rnd(-0.12, 0.12), 0.215, 0.07), (rnd(-0.04, 0.04), -0.46 + 0.23 * k, z), (0, 0, rnd(-0.6, 0.6)), bevel=0.014, tint=rnd(0.75, 1.05))
	for sy in (-1, 1):
		y = sy * 1.02
		box(p, "timber", (3.0, 0.30, 0.07), (0, y, g + 0.44), (0, 0, sy * 1.5), bevel=0.014, tint=rnd(0.8, 1.05))
		for x in (-1.15, 1.15):
			box(p, "timber_dark", (0.13, 0.26, 0.42), (x, y, g + 0.21), bevel=0.012)
	top = z + 0.036
	for k in range(7):
		cup(p, (-1.45 + 0.48 * k + rnd(-0.08, 0.08), rnd(-0.32, 0.32), top), rnd(0.95, 1.2))
	for k in range(4):
		c = V(-1.1 + 0.75 * k, rnd(-0.28, 0.28), top)
		lathe(p, "paint_cream", [(0.0, 0.0), (0.10, 0.0), (0.16, 0.03), (0.15, 0.04), (0.09, 0.015), (0.0, 0.012)], c, n=14)
		sphere(p, ("float_red", "wood_orange", "pear_gold", "float_red")[k] if ("float_red", "wood_orange", "pear_gold", "float_red")[k] in kit.PAL else "float_red", 0.055, c + V(0.02, 0, 0.05), seg=9, rings=6)
	lathe(p, "coal", [(0.0, 0.0), (0.15, 0.0), (0.22, 0.10), (0.20, 0.24), (0.23, 0.27), (0.20, 0.27), (0.17, 0.22), (0.0, 0.18)], (0.15, 0.02, top), n=16)
	dead_lantern(p, V(-0.35, 0.05, top + 0.42), 1.1)
	# a knife left standing in the wood, and a chart held down by two mugs
	slab(p, "steel" if "steel" in kit.PAL else "metal", [V(1.25, -0.20, top), V(1.29, -0.20, top + 0.20)], (0, -1, 0), [0.012, 0.030], 0.008, 0.0)
	tube(p, "timber_dark", [V(1.29, -0.20, top + 0.20), V(1.315, -0.20, top + 0.31)], 0.020, n=6)
	box(p, "scroll", (0.62, 0.42, 0.010), (0.85, 0.12, top + 0.008), (0, 0, 9), tint=1.0)


def pc_long_table(pc):
	"""supper for everybody: boards on trestles down the plaza, a cloth, candles, and what each of them brought. Only for a story picture"""
	p = pc.name
	kit.R.seed(seed_of(pc))
	g = pc.ground(0, 0)
	z = g + 0.78
	half = 3.1
	for x in (-2.5, 0.0, 2.5):
		for sy in (-1, 1):
			tube(p, "timber_dark", [V(x, sy * 0.42, g), V(x, sy * 0.10, z - 0.03)], 0.040, n=6)
		box(p, "timber_dark", (0.09, 0.80, 0.07), (x, 0, z - 0.05), bevel=0.01)
	for k in range(5):
		box(p, ("timber", "wood", "timber")[k % 3], (half * 2 + rnd(-0.1, 0.1), 0.205, 0.05), (rnd(-0.03, 0.03), -0.42 + 0.21 * k, z), (0, 0, rnd(-0.3, 0.3)), bevel=0.012, tint=rnd(0.85, 1.1))
	# the cloth: a long runner that hangs over both ends
	rows, cols = [], []
	for j in range(9):
		t = j / 8 - 0.5
		row, col = [], []
		for i in range(45):
			u = i / 44 * 2 - 1
			x = u * (half + 0.36)
			over = max(0.0, abs(x) - half - 0.02)
			zz = z + 0.034 + 0.004 * math.sin(i * 1.7 + j) - over * 1.25
			xx = math.copysign(min(abs(x), half + 0.03 + over * 0.12), x)
			row.append(V(xx, t * 0.56 + 0.010 * math.sin(i * 0.8), zz))
			edge = j in (0, 8)
			band = i % 11 in (0, 1)
			col.append((0.075, 0.27, 0.285) if edge or band else (0.74, 0.68, 0.55))
		rows.append(row)
		cols.append(col)
	lay(p, "cloth_skin", rows, cols, out=lambda c: V(0, 0, 1))
	for sy in (-1, 1):
		for x0 in (-1.6, 1.6):
			box(p, "timber", (2.7, 0.28, 0.06), (x0, sy * 1.02, g + 0.44), (0, 0, rnd(-1.5, 1.5)), bevel=0.014, tint=rnd(0.85, 1.05))
			for x in (-1.0, 1.0):
				box(p, "timber_dark", (0.12, 0.24, 0.42), (x0 + x, sy * 1.02, g + 0.21), bevel=0.012)
	top = z + 0.040
	# a plate and a cup for everybody
	for k in range(9):
		x = -2.72 + 0.68 * k
		for sy in (-1, 1):
			c = V(x + rnd(-0.04, 0.04), sy * 0.36, top)
			lathe(p, "paint_cream", [(0.0, 0.0), (0.075, 0.0), (0.125, 0.022), (0.118, 0.030), (0.070, 0.011), (0.0, 0.010)], c, n=16, tint=rnd(0.9, 1.05))
			cup(p, tuple(c + V(0.17, sy * -0.06, 0)), rnd(0.8, 0.95))
			if k % 2 == 0:
				sphere(p, ("float_red", "pear_gold", "wood_orange")[(k + (sy > 0)) % 3], 0.040, c + V(0.02, 0, 0.040), seg=9, rings=6)
	# down the middle: the big pot, bread, a fish on a board, pears in a bowl, jam, and candles
	lathe(p, "coal", [(0.0, 0.0), (0.16, 0.0), (0.235, 0.10), (0.215, 0.25), (0.245, 0.28), (0.215, 0.285), (0.185, 0.23), (0.0, 0.20)], (0.0, 0.0, top), n=18)
	for x, m in ((-1.05, "wood_orange"), (1.95, "wood_orange")):
		sphere(p, m, 1.0, (x, 0.02, top + 0.065), scale=(0.21, 0.105, 0.085), seg=14, rings=9)
		for k in range(4):
			box(p, "paint_cream", (0.012, 0.10, 0.02), (x - 0.10 + 0.065 * k, 0.02, top + 0.142), (0, 0, 24), bevel=0.003)
	box(p, "timber_dark", (0.62, 0.22, 0.03), (1.12, 0.0, top + 0.014), (0, 0, 4), bevel=0.01)
	sphere(p, "fin_blue" if "fin_blue" in kit.PAL else "steel", 1.0, (1.10, 0.0, top + 0.065), scale=(0.215, 0.062, 0.040), seg=14, rings=8)
	slab(p, "steel", [V(1.28, 0.0, top + 0.065), V(1.40, 0.0, top + 0.065)], (0, 0, 1), [0.03, 0.15], 0.012, 0.0)
	lathe(p, "wood", [(0.0, 0.0), (0.10, 0.0), (0.21, 0.09), (0.195, 0.095), (0.09, 0.02), (0.0, 0.02)], (-2.0, 0.0, top), n=18)
	for k in range(8):
		a = k * 2.4
		sphere(p, "pear_gold", 1.0, (-2.0 + math.cos(a) * 0.095 * (k > 0), math.sin(a) * 0.095 * (k > 0), top + 0.085 + 0.045 * (k < 3)), scale=(0.046, 0.046, 0.060), seg=9, rings=7, tint=rnd(0.9, 1.15))
	for x in (-0.48, 2.62):
		lathe(p, "jam" if "jam" in kit.PAL else "float_red", [(0.0, 0.0), (0.058, 0.0), (0.062, 0.02), (0.062, 0.095), (0.048, 0.110), (0.0, 0.110)], (x, 0.05, top), n=14)
		lathe(p, "float_red", [(0.0, 0.135), (0.052, 0.130), (0.064, 0.105), (0.080, 0.085)], (x, 0.05, top), n=14)
	for x in (-2.72, -1.52, -0.26, 0.62, 1.58, 2.32):
		h = rnd(0.12, 0.24)
		y = rnd(-0.08, 0.08)
		lathe(p, "brass_old", [(0.0, 0.0), (0.062, 0.0), (0.066, 0.012), (0.020, 0.020), (0.0, 0.02)], (x, y, top), n=12)
		cyl(p, "paint_cream", 0.021, h, (x, y, top + 0.015 + h / 2), n=9)
		tube(p, "candle", [V(x, y, top + h + 0.010), V(x + 0.003, y, top + h + 0.040), V(x, y, top + h + 0.092)], [0.010, 0.017, 0.002], n=7)


def pc_loot_heap(pc):
	"""everything they have taken off other people's walls: lamps, mostly"""
	p = pc.name
	kit.R.seed(seed_of(pc))
	g = pc.ground(0, 0)
	crate_on(p, V(-0.70, 0.35, g + 0.01), 0.74, 8)
	crate_on(p, V(0.15, 0.55, g + 0.01), 0.66, -14)
	crate_on(p, V(-0.55, 0.40, g + 0.75), 0.52, 24)
	for x, y, z, s in ((0.80, 0.25, 0.42, 1.15), (0.20, -0.10, 0.40, 1.0), (-0.25, -0.35, 0.40, 1.1), (0.62, -0.38, 0.38, 0.95), (-0.52, 0.40, 1.70, 1.05), (0.15, 0.52, 1.08, 1.1), (-1.15, -0.15, 0.42, 1.05), (1.20, -0.10, 0.36, 0.9)):
		dead_lantern(p, V(x, y, g + z), s * 1.25)
	# a rolled carpet, a brass bell on its side, plates and coins
	a, b = V(-1.05, -0.72, g + 0.14), V(0.35, -0.86, g + 0.14)
	d = (b - a).normalized()
	n1 = V(-d.y, d.x, 0)
	roll = lambda u, an, r: a.lerp(b, u) + n1 * math.cos(an) * r + V(0, 0, math.sin(an) * r)
	lay(p, "cloth_skin", [[roll(i / 14, k * math.tau / 16, 0.14 - 0.006 * math.sin(i)) for k in range(16)] for i in range(15)], [[((0.44, 0.055, 0.050) if i in (1, 13) or (i % 4 and (i + k // 4) % 5) else (0.66, 0.46, 0.15)) for k in range(16)] for i in range(15)], wrap=True, caps=True, out=lambda c: c - (a + d * (c - a).dot(d)))
	for u in (0.24, 0.76):
		torus(p, "rope", 0.146, 0.015, a.lerp(b, u), rot=(90, 0, 84), seg=16, segr=4)
	def bell_():
		lathe(p, "brass_old", [(0.0, 0.36), (0.09, 0.35), (0.14, 0.24), (0.17, 0.10), (0.24, 0.0), (0.20, 0.0), (0.13, 0.10), (0.0, 0.30)], (0, 0, 0), n=18)
	turned(p, Matrix.Translation(V(1.05, -0.75, g + 0.22)) @ Matrix.Rotation(math.radians(100), 4, "X") @ Matrix.Rotation(math.radians(20), 4, "Y"), bell_)
	for k in range(26):
		a, r = rnd(0, 6.28), rnd(0.1, 0.85)
		cyl(p, "brass", 0.045, 0.014, (0.35 + math.cos(a) * r, -0.62 + math.sin(a) * r * 0.45, g + 0.012 + rnd(0, 0.05)), n=8, rot=(rnd(-16, 16), rnd(-16, 16), 0))


def pc_boat_frame(pc):
	"""a longboat half built: the keel and the ribs, and the first few planks on one side"""
	p = pc.name
	kit.R.seed(seed_of(pc))
	g = pc.ground(0, 0)
	L, H0 = 5.2, 0.55
	keel = lambda t: V((t - 0.5) * L, 0, g + H0 + 0.95 * abs(t * 2 - 1) ** 3.2)
	tube(p, "timber_dark", [keel(i / 16) for i in range(17)], 0.095, n=8)
	def rib(t, a):
		"""a point on the hull: t along it, a from the keel (0) to the rail (1), either side by its sign"""
		b = 0.92 * math.sin(math.pi * min(1, max(0, t * 0.96 + 0.02))) ** 0.62
		s = 1 if a >= 0 else -1
		q = abs(a)
		k = keel(t)
		return V(k.x, s * b * math.sin(q * math.pi / 2) ** 0.85, k.z + (0.96 - 0.10 * math.sin(math.pi * t)) * (1 - math.cos(q * math.pi / 2)) ** 0.9 * (1.0 - 0.45 * abs(t * 2 - 1) ** 3))
	for i in range(1, 10):
		t = i / 10
		tube(p, "timber", [rib(t, a / 7) for a in range(-7, 8)], 0.050, n=6, tint=rnd(0.85, 1.12))
	for a in (1.0, -1.0):
		tube(p, "timber_dark", [rib(0.03 + 0.94 * i / 14, a) for i in range(15)], 0.055, n=6)
	# planks up one side, and three on the other, seen from in front
	for sgn, rows in ((-1, 4), (1, 2)):
		for k in range(rows):
			a0, a1 = 0.10 + 0.155 * k, 0.10 + 0.155 * k + 0.147
			t0, t1 = 0.05, (0.95, 0.95, 0.80, 0.52)[k]
			n = 14
			pts = [rib(t0 + (t1 - t0) * i / n, sgn * (a0 + a1) / 2) for i in range(n + 1)]
			nrm = [(V(0, q.y, 0) + V(0, 0, q.z - (g + H0 + 1.0))).normalized() for q in pts]
			slab(p, ("wood", "timber", "wood", "timber")[k], [q + m * 0.055 for q, m in zip(pts, nrm)], nrm, 0.205, 0.035, 0.0, rnd(0.85, 1.12))
	for t in (0.24, 0.76):
		x = (t - 0.5) * L
		beam(p, (x, -0.75, g + 0.38), (x, 0.75, g + 0.38), 0.15, 0.15, "timber_dark")
		for sy in (-1, 1):
			beam(p, (x - 0.22, sy * 0.72, g - 0.05), (x, sy * 0.60, g + 0.42), 0.10, 0.10, "timber")
			beam(p, (x + 0.22, sy * 0.72, g - 0.05), (x, sy * 0.60, g + 0.42), 0.10, 0.10, "timber")
	for k in range(4):
		box(p, "wood", (1.7, 0.19, 0.045), (0.4 + rnd(-0.1, 0.1), -1.55 + 0.05 * k, g + 0.04 + 0.05 * k), (0, 0, rnd(-5, 5)), bevel=0.01, tint=rnd(0.85, 1.12))
	lathe(p, "coal", [(0.0, 0.0), (0.16, 0.0), (0.20, 0.10), (0.17, 0.26), (0.20, 0.28), (0.16, 0.28), (0.13, 0.22), (0.0, 0.20)], (-1.5, -1.45, g), n=14)


def pc_raider_mast(pc):
	"""a lookout made out of somebody else's mast, with a barrel to stand in and a flag to be frightened of"""
	p = pc.name
	kit.R.seed(seed_of(pc))
	g = pc.ground(0, 0)
	T = 5.6
	tube(p, "timber_dark", [V(0, 0, g - 0.4), V(0.04, 0, g + T * 0.5), V(0, 0, g + T)], [0.17, 0.14, 0.10], n=10)
	for k in range(5):
		a = k * math.tau / 5 + 0.3
		q = V(math.cos(a) * 0.34, math.sin(a) * 0.34, 0)
		q.z = pc.ground(q.x, q.y) + 0.10
		box(p, ("wall", "ruin", "ruin_pale")[k % 3], (0.34, 0.28, 0.26), q, (rnd(-10, 10), rnd(-10, 10), rnd(0, 90)), bevel=0.05)
	z = g + T * 0.68
	lathe(p, "timber", [(0.0, 0.0), (0.40, 0.0), (0.50, 0.34), (0.48, 0.72), (0.43, 0.72), (0.44, 0.34), (0.35, 0.06), (0.0, 0.06)], (0, 0, z), n=16, smooth=False)
	for h in (0.12, 0.56):
		torus(p, "rust", 0.47, 0.022, (0, 0, z + h), seg=20, segr=4)
	for k in range(9):
		h = g + 0.45 + 0.38 * k
		beam(p, (-0.30, -0.10, h), (0.30, -0.10, h), 0.055, 0.055, "timber")
	for sx, sy in ((-1, 0.6), (1, 0.6), (0.1, -1)):
		e = V(sx * 1.7, sy * 1.5, 0)
		e.z = pc.ground(e.x, e.y) + 0.05
		rope(p, [V(0, 0, z - 0.05), e], 0.020)
		tube(p, "timber_dark", [e + V(0, 0, 0.16), e - V(0, 0, 0.2)], 0.040, n=6)
	def flag_(u, v):
		return V(0.10 + 1.35 * u, 0.10 * math.sin(u * 7 + v * 2) * u, g + T - 0.10 - 0.86 * v * (1 - 0.18 * u) - 0.10 * u)
	hanging(p, "cloth_skin", flag_, 18, 10, lambda u, v, q: (0.035, 0.030, 0.034) if v > 0.12 else (0.30, 0.030, 0.026), out=lambda q: V(0, -1, 0))
	decal(p, skull_sign(), lambda x, y: flag_(0.44 + x * 0.30, 0.52 - y * 0.42) + V(0, -0.035, 0), "cloth_skin", 1)
	sphere(p, "brass_old", 0.12, (0, 0, g + T + 0.05), seg=10, rings=7)
	dead_lantern(p, V(0.52, -0.22, z + 0.62), 1.3)


TABLE = {"long_table": pc_long_table, "raider_table": pc_raider_table, "loot_heap": pc_loot_heap, "boat_frame": pc_boat_frame, "raider_mast": pc_raider_mast, "beach_camp": pc_beach_camp, "giant_clam": pc_giant_clam, "old_jars": pc_old_jars, "signpost": pc_signpost, "stone_face": pc_stone_face}


class Bench:
	"""flat ground for looking at a piece by itself:  python pieces7.py -- giant_clam   makes models/try_giant_clam (not part of the game)"""
	def __init__(self, name):
		self.name, self.x, self.z, self.y, self.s, self.len = name, 3.0, 5.0, 0.0, 1.0, 3.0

	def ground(self, lx, ly):
		return 0.0


if __name__ == "__main__":
	import folk
	kit.PAL.update({"wall": ((0.62, 0.53, 0.43), 0.94, 0.0, None, 0, 0.5), "kerb": ((0.84, 0.71, 0.55), 0.92, 0.0, None, 0, 0.35)})
	which = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
	for k in which:
		reset(5)
		part("try")
		TABLE[k](Bench("try"))
		build_objects()
		export("try_" + k, ao_dist=0.5)
