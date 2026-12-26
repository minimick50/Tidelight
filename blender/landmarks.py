"""What stands on the rocks round the islands, where nobody can go any more: things to wonder about from the boat and from the path.
One small model each, all of one piece, so that many can be drawn together; wild.py says which stand where. Front = -y, the ground = 0.
  python landmarks.py -- lm_beacon lm_boat ...     then tools/finish.sh lm_beacon ..."""
from kit import *
import kit
import pieces3                                  # for its colours
from critter import V, slab, leaf
from towers import lashing, around, star
from buildings import ashlar, coil, crate_on
from pieces import strakes, vine, wedge
from pieces6 import ivy

kit.PAL.update({
	"snow_ball": ((0.80, 0.85, 0.92), 0.95, 0.0, None, 0, 0.0),
	"carrot": ((0.80, 0.30, 0.05), 0.80, 0.0, None, 0, 0.0),
	"sandstone": ((0.74, 0.62, 0.46), 0.92, 0.0, None, 0, 0.5), "kerb": ((0.84, 0.71, 0.55), 0.92, 0.0, None, 0, 0.35),
	"leaf_olive": ((0.42, 0.50, 0.30), 0.85, 0.0, None, 0, 0.0), "leaf": ((0.30, 0.45, 0.18), 0.85, 0.0, None, 0, 0.0),
	"bark": ((0.42, 0.33, 0.24), 0.9, 0.0, None, 0, 0.0),
	"wrack": ((0.215, 0.150, 0.060), 0.80, 0.0, None, 0, 0.0), "cork": ((0.55, 0.36, 0.20), 0.95, 0.0, None, 0, 0.0),
	"sail_old": ((0.60, 0.52, 0.40), 0.95, 0.0, None, 0, 0.0),
})
MARKS = {}


def mark(f):
	MARKS["lm_" + f.__name__] = f
	return f


def loose(p, mat, n, r0, r1, s):
	for _ in range(n):
		a, r = rnd(0, 6.28), rnd(r0, r1)
		k = s * rnd(0.6, 1.25)
		box(p, mat, (k * rnd(1.0, 1.6), k, k * rnd(0.6, 0.9)), (math.cos(a) * r, math.sin(a) * r, k * 0.10), (rnd(-24, 24), rnd(-24, 24), rnd(0, 180)), bevel=0.05, seg=2, tint=rnd(0.75, 1.05))


@mark
def beacon(p):
	"""one of the First Keepers' lights, long cold: a round stone foot that has lost its corner, the lamp's cage bent over by some winter"""
	ashlar(p, 0.86, 0.70, -0.3, 0.9, [("lh_grey", 3), ("stone", 2), ("lh_base", 1)], row=0.30, blen=0.46)
	ashlar(p, 0.62, 0.50, 0.9, 1.75, [("lh_cream", 4), ("lh_grey", 2), ("teal", 1.4)], row=0.28, blen=0.40)
	cyl(p, "mortar", 0.66, 1.18, (0, 0, -0.3), n=16)
	cyl(p, "mortar", 0.47, 0.90, (0, 0, 0.85), n=16)
	lathe(p, "stone_pale", [(0.0, 1.72), (0.66, 1.72), (0.70, 1.78), (0.68, 1.90), (0.0, 1.92)], n=18, smooth=False)
	c = V(0.10, -0.04, 1.92)
	up = V(0.22, -0.05, 1).normalized()
	side = up.cross(V(0, 1, 0)).normalized()
	deep = side.cross(up)
	ring = lambda z, r, k: c + up * z + (side * math.cos(k * math.tau / 8) + deep * math.sin(k * math.tau / 8)) * r
	for z, r in ((0.06, 0.40), (0.78, 0.40)):
		tube(p, "verdigris", [ring(z, r, k) for k in range(9)], 0.038, n=6)
	for k in range(8):
		if k == 6:
			tube(p, "verdigris", [ring(0.06, 0.40, k), ring(0.30, 0.50, k), ring(0.42, 0.66, k)], 0.022, n=5)
			continue
		tube(p, "verdigris", [ring(0.06, 0.40, k), ring(0.42, 0.43, k), ring(0.78, 0.40, k)], 0.022, n=5)
	n0 = len(P(p).chunks)
	lathe(p, "verdigris", [(0.50, 0.0), (0.47, 0.07), (0.36, 0.24), (0.18, 0.38), (0.06, 0.44), (0.05, 0.54), (0.0, 0.58)], n=16)
	M = Matrix.Translation(c + up * 0.78) @ V(0, 0, 1).rotation_difference(up).to_matrix().to_4x4()
	for bm, _, _ in P(p).chunks[n0:]:
		bmesh.ops.transform(bm, matrix=M, verts=bm.verts)
	lathe(p, "brass_old", [(0.0, 0.0), (0.17, 0.0), (0.12, 0.08), (0.10, 0.20), (0.0, 0.22)], c + up * 0.04, n=12)
	loose(p, "lh_grey", 6, 0.95, 1.7, 0.34)
	for a in (-1.9, -1.2, 0.2):
		ivy(p, V(math.cos(a) * 0.70, math.sin(a) * 0.70, 1.15 + 0.2 * math.sin(a * 5)), 0.95, 0.34, 26, 0.15, (math.cos(a), math.sin(a), 0.2))


@mark
def gate(p):
	"""half of an arch: one pier and the first stones of the curve, and what fell lying in front of it"""
	mat, pale = "sandstone", "kerb"
	z = -0.3
	for k in range(8):
		w = 0.80 if k else 1.0
		box(p, pale if k in (0, 7) else mat, (w + (0.16 if k == 7 else 0), 0.84 if k else 1.02, 0.35), (-1.05 + rnd(-0.015, 0.015), 0, z + 0.175), (rnd(-1, 1), rnd(-1, 1), rnd(-2, 2)), bevel=0.05, seg=2, tint=rnd(0.82, 1.1))
		z += 0.352
	c = V(0.35, 0, z + 0.02)
	for k in range(5):
		a0 = math.pi - k * math.radians(17)
		wedge(p, mat, 1.02, 1.62, a0 - math.radians(17), a0, 0.80, c, tint=rnd(0.84, 1.1))
	for k in range(3):
		box(p, mat, (0.76, 0.82, 0.34), (1.55, 0.02, -0.12 + 0.35 * k), (rnd(-2, 2), rnd(-2, 2), rnd(-5, 5)), bevel=0.05, seg=2, tint=rnd(0.8, 1.05))
	box(p, mat, (0.62, 0.70, 0.36), (0.62, -0.75, 0.06), (14, -9, 34), bevel=0.05, seg=2, tint=0.95)
	box(p, mat, (0.66, 0.60, 0.34), (-0.05, -1.15, 0.05), (-8, 12, -20), bevel=0.05, seg=2, tint=0.88)
	loose(p, mat, 6, 0.9, 1.9, 0.26)
	for x, L in ((-1.40, 1.1), (-1.0, 1.7), (-0.72, 0.8)):
		vine(p, V(x, -0.46, z + 0.1), L, (0, -0.25, 0), 0.15, "leaf_olive")
	for a, L in ((2.4, 0.9), (1.9, 0.7)):
		vine(p, c + V(math.cos(a) * 1.55, -0.42, math.sin(a) * 1.55), L, (0, -0.25, 0), 0.15, "leaf_olive")


@mark
def boat(p):
	"""a rowing boat the sea put down here one winter, higher than any sea has come since. Grass grows in it"""
	n0 = len(P(p).chunks)
	at = strakes(p, 3.3, 1.35, 0.0, ["wood_teal", "cream", "wood_teal"], 5, lambda sy, j, n: (0, n) if sy > 0 or j < 2 else (0, n - 5) if j < 4 else (2, 6), 0.62, 1.15)
	slab(p, "timber_dark", [at(0.02, 0.10, 1), V(0, 0, -0.02), at(0.98, 0.10, 1)], (0, 0, 1), 0.12, 0.10, 0.02)
	for i in range(7):
		t = 0.14 + 0.12 * i
		for sy in (-1, 1):
			tube(p, "wood_pale", [at(t, s, sy) - V(0, sy * 0.05, -0.02) for s in (0.15, 0.4, 0.7, 1.05)], 0.032, n=5)
	for x, w in ((-0.75, 1.0), (0.35, 1.05)):
		slab(p, "wood_pale", [(x, -0.50, 0.40), (x, -0.50 + w, 0.42)], (0, 0, 1), 0.22, 0.045, 0.06)
	for _ in range(9):
		x, y = rnd(-1.1, 1.0), rnd(-0.32, 0.32)
		for k in range(4):
			a = rnd(0, 6.28)
			leaf(p, "leaf_olive", [V(x, y, 0.08), V(x + math.cos(a) * 0.08, y + math.sin(a) * 0.08, 0.34), V(x + math.cos(a) * 0.22, y + math.sin(a) * 0.22, rnd(0.42, 0.62))], 0.055, (math.sin(a), -math.cos(a), 0), 0, rnd(0.8, 1.25))
	M = Matrix.Translation(V(0, 0, 0.30)) @ Euler((math.radians(33), math.radians(-7), 0)).to_matrix().to_4x4()
	for bm, _, _ in P(p).chunks[n0:]:
		bmesh.ops.transform(bm, matrix=M, verts=bm.verts)
	tube(p, "timber", [(-1.0, -1.0, 0.04), (1.25, -1.15, 0.10)], 0.030, n=6)
	slab(p, "timber", [(1.20, -1.15, 0.10), (1.72, -1.18, 0.11)], (0, 0, 1), 0.16, 0.035, 0.03)
	coil(p, (-1.35, -0.85, 0.02), 0.20, 3, 0.04)
	for x, y, s in ((-0.7, -0.62, 0.24), (0.7, -0.66, 0.28), (0.1, 0.55, 0.26)):
		sphere(p, "stone", 1.0, (x, y, 0.05), scale=(s * 1.3, s, s * 0.8), seg=9, rings=6, bump=0.22, smooth=False)


@mark
def mast(p):
	"""the top of a ship's mast, wedged between the stones: the yard still crossed on it, a rag of the sail still tied to that"""
	tube(p, "timber", [(0, 0, -0.4), (0.06, 0, 1.4), (0.16, 0.02, 3.0), (0.30, 0.03, 4.3)], [0.17, 0.155, 0.125, 0.085], n=10)
	for z in (0.5, 1.35, 2.2):
		torus(p, "iron", 0.165 - z * 0.012, 0.022, (0.045 * z, 0, z), seg=14, segr=5)
	a, b = V(-1.45, 0.16, 2.62), V(1.70, 0.10, 3.38)
	tube(p, "timber_dark", [a, a.lerp(b, 0.5), b], [0.055, 0.085, 0.050], n=8)
	lashing(p, a.lerp(b, 0.5), (b - a), 0.10, 5, 0.022)
	# the rag
	n, rows = 9, 5
	for sg in (1, -1):
		bm = bmesh.new()
		grid = []
		for j in range(rows + 1):
			v = j / rows
			row = []
			for i in range(n + 1):
				t = i / n
				q = a.lerp(b, 0.08 + 0.40 * t)
				drop = 1.55 * (0.55 + 0.45 * math.sin(t * 2.4 + 0.5)) * (1.0 if i % 3 else 0.80)
				row.append(bm.verts.new(q + V(0.10 * math.sin(v * 3 + t * 4), -0.10 - 0.16 * math.sin(v * 2.6) * (0.6 + 0.4 * math.sin(t * 9)) - sg * 0.006, -0.06 - drop * v)))
			grid.append(row)
		for j in range(rows):
			for i in range(n):
				if (i, j) in ((5, 2), (6, 3)):
					continue
				f = (grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i])
				bm.faces.new(f if sg > 0 else tuple(reversed(f)))
		kit._put(p, bm, "sail_old", (0, 0, 0), (0, 0, 0), 1.0, True)
	for k in range(6):
		q = a.lerp(b, 0.09 + 0.075 * k)
		torus(p, "rope", 0.085, 0.018, q, rot=(0, 90, 0), seg=10, segr=5)
	rope(p, sag((0.28, 0.03, 4.1), (1.75, -0.9, 0.05), 0.12, 10), 0.022)
	rope(p, sag((0.28, 0.03, 4.1), (-1.5, 0.75, 0.05), 0.10, 10), 0.022)
	for x, y, s in ((0.34, -0.22, 0.32), (-0.34, -0.10, 0.36), (0.05, 0.36, 0.34), (-0.05, -0.42, 0.26)):
		sphere(p, "stone", 1.0, (x, y, 0.05), scale=(s * 1.2, s, s * 0.95), seg=9, rings=6, bump=0.22, smooth=False, tint=rnd(0.8, 1.05))
	coil(p, (0.85, -0.55, 0.02), 0.20, 3, 0.04)


@mark
def stone(p):
	"""three standing stones, older than the lights: a wave cut round the tallest, a cup on the smallest for somebody to leave something in"""
	for x, y, h, w, lean, tn in ((0.0, 0.10, 2.35, 0.56, 4, 1.0), (-1.05, -0.10, 1.55, 0.46, -9, 0.88), (0.98, -0.28, 0.95, 0.44, 6, 0.94)):
		pts = [(-w * 0.5, 0), (w * 0.52, 0), (w * 0.50, h * 0.55), (w * 0.34, h * 0.90), (w * 0.05, h), (-w * 0.36, h * 0.86), (-w * 0.54, h * 0.40)]
		poly_prism(p, "stone", [(a * rnd(0.94, 1.06), b) for a, b in pts], 0.40, (x, y + 0.20, -0.25), (90, 0, 0), tint=tn, bevel=0.085)
		if h > 2:
			for k, z in enumerate((0.95, 1.18, 1.41)):
				tube(p, "stone_pale", [V(x - 0.20 + 0.40 * i / 12, y - 0.215 - 0.004 * k, z + 0.055 * math.sin(i * 1.1 + k)) for i in range(13)], 0.020, n=5, tint=1.12)
			q = [V(x + math.cos(i * 0.62) * (0.155 - i * 0.0072), y - 0.215, 1.72 + math.sin(i * 0.62) * (0.155 - i * 0.0072)) for i in range(20)]
			tube(p, "stone_pale", q, 0.019, n=5, tint=1.12)
	lathe(p, "stone_pale", [(0.0, 0.0), (0.10, 0.0), (0.19, 0.05), (0.21, 0.10), (0.17, 0.10), (0.08, 0.05), (0.0, 0.045)], (0.98, -0.28, 0.67), n=14, smooth=False)
	leaf(p, "petal_red", [V(0.92, -0.30, 0.74), V(1.00, -0.27, 0.80), V(1.08, -0.24, 0.76)], 0.09, (0, 0, 1))
	for x, y in ((0.55, -0.55), (-0.45, -0.62), (-1.6, -0.35), (1.5, 0.1), (0.4, 0.62)):
		sphere(p, "stone", 1.0, (x, y, 0.02), scale=(rnd(0.16, 0.28), rnd(0.14, 0.22), 0.13), seg=8, rings=6, bump=0.22, smooth=False, tint=rnd(0.8, 1.05))


@mark
def shelter(p):
	"""somebody waited here for a boat once: half a sail over two posts, a box to sit on, a ring of stones where the fire was"""
	for x, h in ((-1.05, 1.75), (1.05, 1.90)):
		tube(p, "timber", [(x, -0.55, -0.35), (x * 1.02, -0.50, h)], [0.075, 0.060], n=8)
		lashing(p, (x * 1.02, -0.50, h - 0.07), (0, 0, 1), 0.066, 3, 0.02)
	tube(p, "timber", [(-1.35, -0.52, 1.72), (1.38, -0.50, 1.90)], 0.05, n=7)
	for x, h in ((-1.10, 1.05), (1.14, 1.15)):
		tube(p, "timber", [(x, 1.00, -0.35), (x, 1.02, h)], [0.065, 0.050], n=8)
	n, m = 14, 8
	for sg in (1, -1):
		bm = bmesh.new()
		g = []
		for j in range(m + 1):
			v = j / m
			g.append([bm.verts.new(V(-1.24 + 2.54 * i / n, -0.66 + 1.86 * v, 1.80 + 0.17 * i / n - 0.72 * v - 0.20 * math.sin(math.pi * v) * math.sin(math.pi * i / n) + sg * 0.012 + 0.025 * math.sin(i * 1.7) * v)) for i in range(n + 1)])
		for j in range(m):
			for i in range(n):
				if (i, j) in ((9, 4), (9, 5), (10, 5)):
					continue
				f = (g[j][i], g[j][i + 1], g[j + 1][i + 1], g[j + 1][i])
				bm.faces.new(f if sg > 0 else tuple(reversed(f)))
		kit._put(p, bm, "sail_amber", (0, 0, 0), (0, 0, 0), 0.95 if sg > 0 else 0.7, True)
	box(p, "canvas_teal", (0.52, 0.46, 0.012), (-0.52, 0.10, 1.475), (-21, 1, 4), bevel=0.0)
	for x in (-1.2, 0.0, 1.24):
		sphere(p, "stone", 1.0, (x, 1.22, 0.06), scale=(0.24, 0.19, 0.16), seg=8, rings=6, bump=0.22, smooth=False)
	crate_on(p, V(-0.45, 0.18, -0.02), 0.44, 12)
	box(p, "wood_grey", (0.78, 0.34, 0.06), (0.48, 0.22, 0.24), (0, 0, -6), bevel=0.015)
	box(p, "wood_grey", (0.10, 0.30, 0.24), (0.22, 0.24, 0.10), (0, 0, -6), bevel=0.015)
	box(p, "wood_grey", (0.10, 0.30, 0.24), (0.74, 0.18, 0.10), (0, 0, -6), bevel=0.015)
	for k in range(8):
		q = around(0.34, k * 0.785, 0.03)
		sphere(p, "stone_dark", 1.0, q + V(0.05, -1.35, 0), scale=(0.13, 0.11, 0.10), seg=8, rings=6, bump=0.22, smooth=False, tint=rnd(0.7, 1.0))
	sphere(p, "coal", 1.0, (0.05, -1.35, 0.0), scale=(0.26, 0.26, 0.05), seg=10, rings=5, bump=0.2)
	for a in (0.4, 1.9, 3.3):
		tube(p, "charred", [V(0.05, -1.35, 0.10) + around(0.24, a, -0.05), V(0.05, -1.35, 0.13) - around(0.05, a, 0)], 0.032, n=5)
	tube(p, "iron", [(1.30, -0.52, 1.80), (1.42, -0.56, 1.76), (1.42, -0.56, 1.66)], 0.010, n=4)
	n0 = len(P(p).chunks)
	lathe(p, "verdigris", [(0.0, 0.0), (0.085, 0.0), (0.095, 0.03), (0.07, 0.05), (0.07, 0.20), (0.095, 0.22), (0.05, 0.29), (0.0, 0.31)], (1.42, -0.56, 1.36), n=10)


@mark
def snowman(p):
	"""a keeper made of snow, facing the sea. Somebody has given him a lamp, a scarf and a real cap"""
	for r, z, k in ((0.62, 0.42, 0.90), (0.45, 1.16, 0.94), (0.33, 1.74, 0.98)):
		sphere(p, "snow_ball", r, (0, 0, z), scale=(1, 0.97, k), seg=22, rings=14, bump=0.05)
	sphere(p, "snow_ball", 1.0, (0, 0, -0.04), scale=(0.92, 0.85, 0.22), seg=18, rings=8, bump=0.12)
	for x in (-0.115, 0.115):
		sphere(p, "coal", 0.042, (x, -0.30, 1.83), seg=8, rings=6, bump=0.2)
	tube(p, "carrot", [(0, -0.29, 1.735), (0.01, -0.46, 1.725), (0.03, -0.64, 1.70)], [0.052, 0.036, 0.006], n=8)
	for k in range(5):
		a = math.radians(-128 + 19 * k)
		sphere(p, "coal", 0.024, (math.cos(a) * 0.17, -0.298 + 0.02 * abs(k - 2), 1.70 + math.sin(a) * 0.12), seg=7, rings=5, bump=0.2)
	for z, y in ((1.36, -0.405), (1.16, -0.445), (0.96, -0.41)):
		sphere(p, "coal", 0.036, (0, y, z), seg=8, rings=6, bump=0.2)
	# the scarf, one end over his shoulder in the wind
	for k in range(3):
		torus(p, "scarf_teal", 0.315 + 0.012 * k, 0.062, (0, 0, 1.44 + 0.055 * k), rot=(rnd(-4, 4), rnd(-4, 4), 0), seg=26, segr=8)
	end = [V(0.24, -0.26, 1.46), V(0.44, -0.24, 1.42), V(0.68, -0.16, 1.46), V(0.95, -0.12, 1.36), V(1.12, -0.06, 1.40)]
	slab(p, "scarf_teal", end, (0, -0.25, 1), 0.20, 0.035, 0.0)
	for k in range(5):
		q = end[-1] + V(-0.01, -0.09 + 0.045 * k, 0)
		tube(p, "knit_cream", [q, q + V(0.12, 0, -0.03)], 0.011, n=4)
	# a keeper's cap
	lathe(p, "cap_cloth", [(0.31, 1.955), (0.325, 2.02), (0.355, 2.10), (0.345, 2.17), (0.18, 2.21), (0.0, 2.22)], n=20)
	torus(p, "cloth_trim", 0.318, 0.018, (0, 0, 1.985), seg=22, segr=6)
	slab(p, "cap_cloth", [(0, -0.26, 1.965), (0, -0.40, 1.95), (0, -0.50, 1.92)], (0, -0.1, 1), 0.44, 0.03, 0.0)
	sphere(p, "brass", 0.042, (0, -0.345, 2.06), scale=(1, 0.5, 1), seg=10, rings=6)
	# arms, and the lamp he holds out
	arm = [V(-0.36, -0.10, 1.26), V(-0.66, -0.24, 1.40), V(-0.92, -0.42, 1.52)]
	tube(p, "bark", arm, [0.030, 0.025, 0.018], n=6)
	for d in ((-0.14, 0.02, 0.12), (-0.18, -0.10, 0.02), (-0.03, -0.14, 0.10)):
		tube(p, "bark", [arm[-1], arm[-1] + V(*d)], [0.013, 0.006], n=4)
	arm = [V(0.36, -0.12, 1.20), V(0.62, -0.32, 1.22), V(0.84, -0.50, 1.32)]
	tube(p, "bark", arm, [0.030, 0.025, 0.018], n=6)
	kit.lantern(p, (0.80, -0.47, 0.90), 0.95)
	tube(p, "iron", [(0.80, -0.47, 1.20), (0.80, -0.47, 1.31)], 0.010, n=4)


# ------------------------------------------------------------------ small things on the sand
@mark
def pebbles(p):
	"""a handful of stones the sea has rolled smooth"""
	for k in range(9):
		a, r = k * 2.4, 0.09 * math.sqrt(k) * 1.35
		s = rnd(0.045, 0.095)
		sphere(p, ("stone", "stone_pale", "stone_dark", "slate")[k % 4], 1.0, (math.cos(a) * r, math.sin(a) * r, s * 0.28), scale=(s * rnd(1.0, 1.4), s, s * 0.62), rot=(rnd(-8, 8), rnd(-8, 8), rnd(0, 180)), seg=9, rings=6, tint=rnd(0.85, 1.15))


@mark
def shells(p):
	"""a cockle, a turret and a starfish, lying where the last wave left them"""
	for x, y, s, a in ((0.0, 0.0, 0.115, 20), (0.24, 0.13, 0.085, 140)):
		pts = [(0.0, -0.75)] + [(math.sin(t) * (1.0 if k % 2 else 0.90), math.cos(t) * (1.0 if k % 2 else 0.90) * 0.72 + 0.12) for k, t in enumerate([math.radians(-104 + 13.0 * j) for j in range(17)])]
		poly_prism(p, "shell_tip" if s > 0.1 else "coral", [(u * s, v * s) for u, v in pts], s * 0.30, (x, y, 0.004), (0, 0, a), bevel=s * 0.12, tint=1.15)
	for k in range(6):
		q = V(-0.24, 0.10, 0.030) + V(math.cos(0.7), math.sin(0.7), 0) * 0.035 * k
		sphere(p, "cream" if k % 2 else "shell_tip", 0.040 * (1 - k / 7.5), q, seg=9, rings=6, tint=1.05)
	star(p, (0.10, -0.24, 0.015), (0, 0, 1), 0.115, 0.4)


@mark
def wrack(p):
	"""the line the high tide leaves behind: dried weed, bits of cork and shell, a stick"""
	at = lambda t: V(-0.95 + 1.9 * t, 0.09 * math.sin(t * 7.0) + 0.04 * math.sin(t * 17.0), 0.010)
	for k in range(60):
		t = rnd(0.0, 1.0)
		q = at(t) + V(0, rnd(-0.10, 0.10) * math.sin(math.pi * min(1, max(0.12, t))), 0)
		a = rnd(-0.7, 0.7) + (math.pi if rnd(0, 1) < 0.5 else 0)
		d, sd = V(math.cos(a), math.sin(a), 0), V(-math.sin(a), math.cos(a), 0)
		L, c = rnd(0.16, 0.38), rnd(-0.10, 0.10)
		pts = [q + d * L * u + sd * c * math.sin(u * 3.1) + V(0, 0, rnd(0.004, 0.030) if 0 < u < 1 else 0.0) for u in (0, 0.33, 0.67, 1.0)]
		leaf(p, "wrack" if k % 6 else "kelp", pts, rnd(0.022, 0.046), sd, rnd(-0.5, 0.5), rnd(0.70, 1.9) if k % 6 else rnd(0.35, 0.60))
		if k % 5 == 0:
			sphere(p, "wrack", rnd(0.012, 0.019), pts[2] + V(0, 0, 0.008), seg=5, rings=4, tint=1.7)
	tube(p, "driftwood", [V(0.10, -0.12, 0.02), V(0.42, -0.06, 0.05), V(0.70, -0.11, 0.03)], [0.012, 0.020, 0.010], n=6)
	for x, y, m in ((-0.55, -0.10, "cream"), (0.30, 0.12, "shell_tip"), (-0.12, 0.13, "cork")):
		sphere(p, m, 1.0, (x, y, 0.018), scale=(0.040, 0.030, 0.018), rot=(0, 0, rnd(0, 180)), seg=8, rings=5, tint=1.1)


if __name__ == "__main__":
	which = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["all"]
	for k, fn in MARKS.items():
		if "all" in which or k in which:
			reset(300 + len(k))
			part(k)
			fn(k)
			build_objects()
			export(k, ao_dist=0.6, ao_k=0.45 if k == "lm_boat" else 0.8, moss_k=0.0 if k in ("lm_snowman", "lm_pebbles", "lm_shells", "lm_wrack") else 0.30)
