"""The defences that came after the design sheets, in the same hand as the ones on them: stone below, oak and brass above, teal cloth, amber lamps.
Three levels each, and what they throw. Front = -Y. The part "turret" turns to the enemy; "fire" is played when it goes off."""
from towers import *
import kit
from kit import rnd
from critter import barn_patch, weed, Dome, tilt, bez, chain
from buildings import coil, barrel_on, tile_roof
from towers2 import anchor, wheel, rope_rail, swag, hanging_flag
from north2 import cluster, crystal, CLEAR

kit.PAL.update({
	"copper":     ((0.700, 0.350, 0.200), 0.36, 0.45, None, 0, 0.0),
	"copper_old": ((0.480, 0.260, 0.170), 0.46, 0.40, None, 0, 0.0),
	"lens_pale":  ((0.62, 0.86, 0.78), 0.12, 0.0, (0.50, 0.92, 0.80), 0.95, 0.0),
	"lens_core":  ((1.00, 0.94, 0.72), 0.12, 0.0, (1.00, 0.84, 0.52), 1.90, 0.0),
	"band":       ((0.150, 0.095, 0.070), 0.7, 0.0, None, 0, 0.0),
	"pebble_a":   ((0.700, 0.690, 0.660), 0.8, 0.0, None, 0, 0.0),
	"pebble_b":   ((0.420, 0.480, 0.500), 0.8, 0.0, None, 0, 0.0),
	"pebble_c":   ((0.660, 0.500, 0.400), 0.8, 0.0, None, 0, 0.0),
	"wicker":     ((0.560, 0.400, 0.220), 1.0, 0.0, None, 0, 0.0),
	"wicker_dark": ((0.400, 0.270, 0.150), 1.0, 0.0, None, 0, 0.0),
	"kelp_wet":   ((0.270, 0.310, 0.080), 0.6, 0.0, None, 0, 0.0),
	"kelp_red":   ((0.400, 0.260, 0.090), 0.6, 0.0, None, 0, 0.0),
})
PEB = ("pebble_a", "pebble_b", "pebble_c")


def shift(p, n0, loc=(0, 0, 0), rot=(0, 0, 0), s=1.0, about=(0, 0, 0)):
	"""move, turn and size everything put into p since n0"""
	about = V(about)
	M = Matrix.Translation(V(loc) + about) @ Euler([math.radians(q) for q in rot]).to_matrix().to_4x4() @ Matrix.Scale(s, 4) @ Matrix.Translation(-about)
	for bm, _, _ in P(p).chunks[n0:]:
		bmesh.ops.transform(bm, matrix=M, verts=bm.verts)


def ease(x):
	x = max(0.0, min(1.0, x))
	return x * x * (3 - 2 * x)


def turntable(p, r, z=0.0):
	"""the disc a defence turns on: planks bound with brass"""
	cyl(p, "timber_dark", r, 0.055, (0, 0, z), n=22, smooth=False)
	torus(p, "brass_old", r, 0.022, (0, 0, z + 0.05), seg=28, segr=5)
	m = int(r * 2 / 0.12)
	for k in range(m):
		x = -r + (k + 0.5) * 2 * r / m
		half = math.sqrt(max(0.0, (r * 0.95) ** 2 - x * x))
		box(p, "timber", (2 * r / m * 0.92, half * 2, 0.022), (x, 0, z + 0.062), bevel=0.006, tint=rnd(0.8, 1.2))
	return z + 0.074


def basket(p, c, r, h, fill=None, mat="wicker"):
	"""a woven basket, with something in it"""
	c = V(c)
	lathe(p, "wicker_dark", [(0.0, 0.0), (r * 0.78, 0.0), (r * 0.95, h * 0.96), (r * 0.80, h * 0.86), (0.0, h * 0.70)], c, n=16)
	for k in range(int(h / 0.040)):
		z = 0.020 + k * 0.040
		torus(p, mat, r * (0.80 + 0.19 * z / h), 0.024, c + V(0, 0, z), seg=18, segr=5, tint=rnd(0.82, 1.16))
	torus(p, mat, r * 1.0, 0.030, c + V(0, 0, h), seg=20, segr=6, tint=1.12)
	if fill:
		fill(c + V(0, 0, h * 0.86), r * 0.86)


def pebbles(p, c, r, n=16, s=0.062):
	"""a heap of sea-smooth stones"""
	c = V(c)
	g = math.pi * (3 - math.sqrt(5))
	for i in range(n):
		q = r * math.sqrt((i + 0.5) / n) * 0.92
		z = 0.10 * (1 - (q / r) ** 2) + rnd(-0.01, 0.015)
		sphere(p, PEB[i % 3], s * rnd(0.85, 1.3), c + V(math.cos(g * i) * q, math.sin(g * i) * q, z), scale=(1.15, 0.95, 0.74), rot=(rnd(-20, 20), rnd(-20, 20), rnd(0, 180)), seg=9, rings=6, tint=rnd(0.85, 1.18))


def kelp_heap(p, c, r, n=10, L=0.34):
	"""a slippery pile of weed with some of it hanging over the edge"""
	c = V(c)
	sphere(p, "kelp_wet", 1.0, c, scale=(r * 0.92, r * 0.92, r * 0.36), seg=16, rings=8, bump=0.35)
	for i in range(n):
		a = i * 2 * math.pi / n + rnd(-0.2, 0.2)
		q = c + around(r * 0.45, a, r * 0.24)
		o = around(1, a, 0)
		pts = [q, q + o * r * 0.38 + V(0, 0, 0.05), q + o * r * 0.72 + V(0, 0, -0.03), q + o * r * 0.86 + V(rnd(-0.03, 0.03), rnd(-0.03, 0.03), -L * 0.5), q + o * r * 0.84 + V(rnd(-0.05, 0.05), rnd(-0.05, 0.05), -L)]
		leaf(p, ["kelp", "kelp_wet", "kelp_red"][[1, 2, 1, 0][i % 4]], pts, r * rnd(0.30, 0.46), V(-o.y, o.x, 0), rnd(-0.4, 0.4), rnd(0.8, 1.25))
	for i in range(5):
		a = rnd(0, 6.28)
		sphere(p, "kelp_gold", 0.030, c + around(r * rnd(0.1, 0.6), a, r * 0.32), seg=7, rings=5)


def cloth_banner(p, a, u, w, h, mat="teal_cloth", sign=True):
	"""a cloth hanging flat against a face: a is the middle of its top edge, u runs along it"""
	a, u = V(a), V(u).normalized()
	n = u.cross(V(0, 0, 1)).normalized()
	bm = bmesh.new()
	rows = []
	for j in range(6):
		t = j / 5
		rows.append([bm.verts.new(a + u * (i / 4 - 0.5) * w + V(0, 0, -h * t + (0.10 * h * abs(i - 2) / 2 if j == 5 else 0) - (0.0 if j < 5 else 0.05 * h)) + n * (0.012 + 0.016 * math.sin(i * 1.7 + t * 4))) for i in range(5)])
	for j in range(5):
		for i in range(4):
			bm.faces.new((rows[j][i], rows[j + 1][i], rows[j + 1][i + 1], rows[j][i + 1]))
	bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
	bm.normal_update()
	if sum(f.normal.dot(n) for f in bm.faces) < 0:
		bmesh.ops.reverse_faces(bm, faces=list(bm.faces))
	kit._put(p, bm, mat, (0, 0, 0), (0, 0, 0), 1.0, True)
	tube(p, "brass", [a - u * w * 0.56 + n * 0.02, a + u * w * 0.56 + n * 0.02], 0.017, n=6)
	for sg in (-1, 1):
		sphere(p, "brass", 0.026, a + u * w * 0.57 * sg + n * 0.02, seg=7, rings=5)
	if sign:
		wave(p, a + V(0, 0, -h * 0.50) + n * 0.040, u, (0, 0, 1), w * 0.33, "cream", 0.013, out=n)


def dressing(lvl, r, top, seed=0):
	"""what the sea leaves on the foot of a defence, and the lamps that stand on it"""
	b = "base"
	a0 = -math.pi / 2
	barn_patch(b, Dome((math.cos(a0 - 0.75) * r * 0.86, math.sin(a0 - 0.75) * r * 0.86, 0.10), (0.16, 0.16, 0.10)), (math.cos(a0 - 0.75), math.sin(a0 - 0.75), 0.25), 5, 0.050, 0.35)
	star(b, around(r * 0.99, a0 + 0.72, top * 0.42), around(1, a0 + 0.72, 0.25), 0.082, 0.5 + seed)
	weed(b, around(r * 0.93, a0 - 1.35, top), 0.30, 3, (-0.05, -0.04, 0), 0.08)


# ------------------------------------------------------------------ Pebble Sling
def sling(lvl):
	"""a forked branch as thick as a leg, two strips of old boot, and all the pebbles on the beach"""
	reset(800 + lvl)
	part("base")
	b = "base"
	k = [0.88, 0.94, 1.0][lvl - 1]
	top = plinth(0.80 * k, 0.70 * k, [0.24, 0.32, 0.42][lvl - 1])
	dressing(lvl, 0.80 * k, top)
	if lvl >= 2:
		cloth_banner(b, V(0, -0.885 * k, top - 0.02), (1, 0, 0), 0.32, 0.27)
	# baskets of what it throws
	for i, (x, y, r) in enumerate([(0.50, 0.42, 0.165), (-0.54, 0.36, 0.150), (0.60, 0.05, 0.130)][:lvl]):
		basket(b, (x * k, y * k, top), r, 0.17, lambda c, rr: pebbles(b, c, rr, 14, 0.050))
	for i in range(4 + lvl * 2):
		a = rnd(-2.9, -0.2)
		sphere(b, PEB[i % 3], rnd(0.030, 0.050), around(rnd(0.50, 0.62) * k, a, top + 0.022), scale=(1.2, 0.9, 0.7), rot=(0, 0, rnd(0, 180)), seg=8, rings=5)
	if lvl == 1:
		foot_lantern(b, around(0.60 * k, -2.35, top), 0.95)
	else:
		for a in (-2.45, -0.70):
			foot_lantern(b, around(0.62 * k, a, top), 0.95)
	part("turret", pivot=(0, 0, top))
	t = "turret"
	n0 = len(P(t).chunks)
	s = [0.92, 1.04, 1.16][lvl - 1]
	z = turntable(t, 0.40)
	# the branch
	tube(t, "timber", [(0, 0.03, z - 0.02), (0.01, 0.02, 0.18), (-0.01, 0.0, 0.34), (0, 0, 0.46)], [0.135, 0.105, 0.100, 0.115], n=9)
	for i in range(5):
		a = i * 1.2566 + 0.3
		tube(t, "timber_dark", [around(0.115, a, 0.14), around(0.200, a, 0.075), around(0.265, a, z - 0.01)], [0.045, 0.036, 0.014], n=6)
	tips = []
	for sx in (-1, 1):
		pts = bez(V(sx * 0.02, 0, 0.42), V(sx * 0.33, 0.01, 0.52), V(sx * 0.36, -0.01, 1.02), 8)
		tube(t, "timber", pts, [0.098, 0.096, 0.092, 0.087, 0.082, 0.077, 0.072, 0.068, 0.066], n=9)
		tips.append(pts[-1])
		# a knot, a twig cut short, rope where the strips are tied on
		sphere(t, "timber_dark", 0.035, pts[4] + V(sx * 0.070, -0.02, 0), scale=(0.7, 1, 1), seg=8, rings=5)
		tube(t, "timber", [pts[3], pts[3] + V(sx * 0.13, 0.03, 0.05)], [0.040, 0.026], n=6)
		lashing(t, pts[7], pts[8] - pts[6], 0.074, 4 if lvl == 1 else 3, 0.017)
		if lvl >= 2:
			lathe(t, "brass", [(0.074, -0.03), (0.088, -0.02), (0.088, 0.04), (0.060, 0.075), (0.0, 0.085)], pts[-1] + V(0, 0, 0.0), n=12, smooth=False)
			lathe(t, "brass_old", [(0.098, -0.03), (0.108, -0.02), (0.108, 0.02), (0.098, 0.03)], pts[2], n=12, rot=rot_to(pts[3] - pts[1]), smooth=False)
		if lvl == 3:
			sphere(t, "brass", 0.055, pts[-1] + V(0, 0, 0.115), seg=10, rings=8)
			pennant(t, pts[5] + V(sx * 0.10, -0.03, -0.03), 0.13, 0.30, "teal_cloth", 0.02, False)
	lashing(t, (0, 0, 0.40), (0, 0, 1), 0.112, 5, 0.020)
	cross_lash(t, (0, -0.10, 0.47), (1, 0, 0), (0, 0, 1), 0.095, (0, -1, 0), 0.018)
	# the trough it is drawn back along, and the winch that draws it
	for sx in (-1, 1):
		beam(t, (sx * 0.075, 0.02, 0.30), (sx * 0.075, 0.56, 0.40), 0.05, 0.06, "timber", straps=(0.94,) if lvl == 1 else (0.5, 0.94))
	beam(t, (0, 0.36, z), (0, 0.48, 0.36), 0.09, 0.09, "timber_dark", up=(1, 0, 0))
	cyl(t, "brass_old", 0.045, 0.24, (-0.12, 0.56, 0.44), rot=(0, 90, 0), n=10)
	for q in range(3):
		torus(t, "rope", 0.050, 0.014, (-0.03 + 0.03 * q, 0.56, 0.44), rot=(0, 90, 0), seg=12, segr=4)
	gear(t, (0.16, 0.56, 0.44), 0.10 + 0.02 * lvl, 0.035, 10 + 2 * lvl, "brass", (0, 90, 0), 5)
	tube(t, "iron", [(-0.12, 0.56, 0.44), (-0.18, 0.56, 0.44), (-0.18, 0.60, 0.34), (-0.24, 0.60, 0.34)], 0.014, n=5)
	if lvl == 3:
		hang(t, (-0.10, 0.10, 0.42), (-1, 0.2, 0), 0.20, 0.72, 0.04)
	shift(t, n0, (0, 0, top), (0, 0, 0), s)
	# the strips, the pouch and what is in it: drawn back in y from the fork
	part("pouch", t, (0, 0, top + 0.90 * s))
	q = "pouch"
	n1 = len(P(q).chunks)
	pz, py = 0.76, 0.52
	for sx in (-1, 1):
		A = V(sx * 0.34, 0.03, 0.93)
		for dz in (-0.018, 0.018):
			slab(q, "band", [A + V(0, 0, dz), A.lerp(V(sx * 0.075, py - 0.04, pz), 0.5) + V(0, 0, dz - 0.015), V(sx * 0.075, py - 0.04, pz + dz)], (0, 0.45, 1), [0.045, 0.036, 0.046], 0.014, 0.0)
	slab(q, "leather", bez(V(-0.105, py - 0.05, pz), V(0, py + 0.115, pz), V(0.105, py - 0.05, pz), 8), [(0.7, -0.7, 0), (0.6, -0.8, 0), (0.4, -0.9, 0), (0.2, -1, 0), (0, -1, 0), (-0.2, -1, 0), (-0.4, -0.9, 0), (-0.6, -0.8, 0), (-0.7, -0.7, 0)], [0.06, 0.12, 0.15, 0.16, 0.165, 0.16, 0.15, 0.12, 0.06], 0.020, 0.0)
	sphere(q, "pebble_a", 0.086, (0, py - 0.035, pz), scale=(1.05, 1.0, 0.95), seg=12, rings=8)
	shift(q, n1, (0, 0, top), (0, 0, 0), s)
	marker("muzzle", (0, -0.05, top + 0.88 * s), t)
	build_objects()
	def shot(ph):
		y = 1.0 - 1.45 * ease(ph / 0.10) if ph < 0.10 else (-0.45 + 0.75 * ease((ph - 0.10) / 0.14) if ph < 0.24 else (0.30 - 0.22 * ease((ph - 0.24) / 0.12) if ph < 0.36 else 0.08 + 0.92 * ease((ph - 0.40) / 0.60)))
		return (None, None, (1, y, 1))
	anims({"fire": (15, {"pouch": shot}), "idle": (10, {"pouch": lambda ph: (None, None, None)})}, n=15)
	export("sling_%d" % lvl)


# ------------------------------------------------------------------ Kelp Slinger
def tub(p, c, r, h, mat="wood", hoops=3, brass="brass_old"):
	"""half a barrel: staves and hoops"""
	c = V(c)
	n = max(10, int(r * 2 * math.pi / 0.13))
	for k in range(n):
		a = k * 2 * math.pi / n
		slab(p, mat if k % 3 else "timber", [c + around(r * w, a, z) for w, z in ((0.86, 0.0), (0.95, h * 0.5), (1.0, h))], (math.cos(a), math.sin(a), 0), 2 * math.pi * r / n * 0.98, 0.030, 0.006, rnd(0.8, 1.18))
	for i in range(hoops):
		z = h * (0.14 + 0.72 * i / max(1, hoops - 1))
		w = r * (0.875 + 0.115 * z / h) + 0.018
		lathe(p, brass, [(w - 0.004, z - 0.024), (w + 0.010, z - 0.018), (w + 0.012, z + 0.018), (w - 0.002, z + 0.024)], c, n=22, smooth=False)
	return h


def kelp(lvl):
	"""a ladle as long as an oar, and a tub of the slipperiest thing in the sea"""
	reset(810 + lvl)
	part("base")
	b = "base"
	k = [0.90, 0.95, 1.0][lvl - 1]
	hs = [0.12, 0.18, 0.26][lvl - 1]
	stone_ring(b, 0.80 * k, 0, hs, "stone", r1=0.76 * k, row=0.16, blen=0.36, depth=0.26, jitter=0.03, bevel=0.035, top_cap=True)
	top = deck(b, 0.84 * k, hs - 0.01, 8)
	barn_patch(b, Dome((-0.52, -0.62, 0.08), (0.16, 0.16, 0.08)), (-0.6, -0.8, 0.25), 5, 0.050, 0.35)
	star(b, around(0.86 * k, -0.95, hs * 0.5), around(1, -0.95, 0.25), 0.080, 0.7)
	if lvl >= 2:
		rope_rail(b, [around(0.76 * k, math.radians(a), top) for a in (-20, 20, 62, 118, 160, 200)][: 6], 0.17)
	# the big tub it is ladled out of, at the back, with weed over the side
	R = [0.31, 0.34, 0.37][lvl - 1]
	tub(b, (0, 0.40 * k, top), R, 0.30, "wood", 3, "brass_old" if lvl < 3 else "brass")
	kelp_heap(b, (0, 0.40 * k, top + 0.30), R * 0.98, 12, 0.30)
	if lvl >= 2:
		# more of it hung up to drip on a rack each side
		for sx in ((1,) if lvl == 2 else (-1, 1)):
			x = sx * 0.66 * k
			for y in (-0.22, 0.26):
				tube(b, "timber", [(x, y * k, top - 0.02), (x + sx * 0.01, y * k, top + 0.78)], [0.036, 0.030], n=7)
				sphere(b, "brass", 0.036, (x + sx * 0.01, y * k, top + 0.80), seg=8, rings=6)
			beam(b, (x, -0.27 * k, top + 0.70), (x, 0.31 * k, top + 0.70), 0.045, 0.045, "timber", up=(0, 0, 1))
			for i in range(5):
				y = (-0.17 + 0.095 * i) * k
				L = rnd(0.34, 0.52)
				leaf(b, ["kelp", "kelp_wet", "kelp_red", "kelp", "kelp_wet"][i], [(x, y, top + 0.73), (x + sx * 0.045, y, top + 0.70), (x + sx * 0.050, y + 0.02, top + 0.70 - L * 0.5), (x + sx * 0.035, y - 0.01, top + 0.70 - L)], 0.12, (0, 1, 0), rnd(-0.3, 0.3), rnd(0.85, 1.25))
				leaf(b, ["kelp_wet", "kelp"][i % 2], [(x, y, top + 0.73), (x - sx * 0.045, y, top + 0.70), (x - sx * 0.040, y, top + 0.70 - L * 0.4), (x - sx * 0.05, y + 0.02, top + 0.70 - L * 0.8)], 0.11, (0, 1, 0), 0.2, rnd(0.85, 1.2))
	if lvl == 3:
		cloth_banner(b, V(0, -0.835 * k, top - 0.03), (1, 0, 0), 0.36, 0.28)
	else:
		ring_pull(b, V(0.0, -0.80 * k, top - 0.16), 0.065)
	for sx in ((-1,) if lvl == 1 else (-1, 1)):
		foot_lantern(b, around(0.62 * k, -math.pi / 2 + sx * 0.62, top), 0.95)
	part("turret", pivot=(0, 0, top))
	t = "turret"
	n0 = len(P(t).chunks)
	s = [0.92, 1.0, 1.08][lvl - 1]
	z = turntable(t, 0.36)
	for sx in (-1, 1):
		beam(t, (sx * 0.20, -0.26, z), (sx * 0.15, 0.0, 0.64), 0.085, 0.085, "timber", up=(1, 0, 0), straps=(0.12, 0.9))
		beam(t, (sx * 0.20, 0.24, z), (sx * 0.15, 0.0, 0.64), 0.085, 0.085, "timber", up=(1, 0, 0), straps=(0.12,))
		torus(t, "brass", 0.062, 0.026, (sx * 0.155, 0, 0.66), rot=(0, 90, 0), seg=14, segr=6)
		beam(t, (sx * 0.20, -0.30, z + 0.04), (sx * 0.20, 0.30, z + 0.04), 0.075, 0.075, "timber_dark")
	beam(t, (-0.18, -0.13, 0.36), (0.18, -0.13, 0.36), 0.06, 0.06, "timber_dark")
	lashing(t, (0, -0.13, 0.36), (1, 0, 0), 0.050, 5, 0.016)
	cyl(t, "brass_old", 0.038, 0.44, (-0.22, 0, 0.66), rot=(0, 90, 0), n=10)
	if lvl >= 2:
		gear(t, (0.25, 0, 0.66), 0.125, 0.04, 14, "brass", (0, 90, 0), 6)
	shift(t, n0, (0, 0, top), (0, 0, 0), s)
	part("arm", t, (0, 0, top + 0.66 * s))
	q = "arm"
	n1 = len(P(q).chunks)
	# at rest the bowl of it lies back over the tub
	E = V(0, 0.60, 0.50)
	F = V(0, -0.34, 0.76)
	tube(q, "timber", [F, V(0, -0.05, 0.68), V(0, 0.20, 0.62), E], [0.050, 0.056, 0.048, 0.040], n=8)
	for y_, r_ in ((0.12, 0.058), (0.36, 0.050)):
		c = V(0, y_, 0.64 - 0.17 * (y_ - 0.05))
		torus(q, "brass_old", r_, 0.014, c, rot=rot_to(E - F), seg=12, segr=5)
	# the bowl
	bowl = "copper" if lvl > 1 else "timber"
	c = E + V(0, 0.13, 0.03)
	lathe(q, bowl, [(0.0, -0.105), (0.09, -0.095), (0.155, -0.045), (0.178, 0.030), (0.158, 0.030), (0.135, -0.035), (0.075, -0.070), (0.0, -0.078)], c, n=20)
	torus(q, "brass", 0.170, 0.017, c + V(0, 0, 0.030), seg=22, segr=6)
	kelp_heap(q, c + V(0, 0, 0.010), 0.175, 8, 0.16)
	# a stone in a net on the other end
	w = F + V(0, -0.02, -0.13)
	sphere(q, "stone_dark", 0.105 + 0.012 * lvl, w, scale=(1, 0.95, 1.0), seg=12, rings=8, bump=0.18)
	for i in range(3):
		torus(q, "rope", 0.112 + 0.012 * lvl, 0.011, w, rot=(90, 0, i * 60), seg=16, segr=4)
	rope(q, [F, w + V(0, 0, 0.10)], 0.018)
	shift(q, n1, (0, 0, top), (0, 0, 0), s)
	marker("muzzle", (0, -0.25, top + 1.25 * s), t)
	build_objects()
	def throw(ph):
		a = -112 * ease(ph / 0.13) if ph < 0.13 else (-112 + 14 * ease((ph - 0.13) / 0.10) if ph < 0.23 else -98 * (1 - ease((ph - 0.32) / 0.68)))
		return (None, (-a, 0, 0), None)
	anims({"fire": (26, {"arm": throw}), "idle": (10, {"arm": lambda ph: (None, None, None)})}, n=20)
	export("kelp_%d" % lvl)


# ------------------------------------------------------------------ The Big Kettle
def kettle(lvl):
	"""forty gallons, always on. Everything near it gets it at once"""
	reset(820 + lvl)
	part("base")
	b = "base"
	k = [0.88, 0.94, 1.0][lvl - 1]
	h = [0.34, 0.44, 0.54][lvl - 1]
	top = plinth(0.84 * k, 0.74 * k, h, cap=True)
	# lit from inside, like a kitchen
	arch_window(b, (0, -0.900 * k, 0.03), 0.27 * k, h * 0.86, 0.0)
	for sx in (-1, 1):
		a = -math.pi / 2 + sx * 1.02
		arch_window(b, around(0.895 * k, a, 0.06), 0.16, h * 0.62, sx * 1.02)
	dressing(lvl, 0.84 * k, top, 2)
	torus(b, "iron", 0.50 * k, 0.034, (0, 0, top + 0.03), seg=28, segr=6)
	for i in range(8):
		a = i * math.pi / 4 + 0.39
		tube(b, "iron", [around(0.10, a, top + 0.03), around(0.52 * k, a, top + 0.03)], 0.020, n=5)
	cyl(b, "window", 0.30 * k, 0.012, (0, 0, top + 0.004), n=18)
	# the chimney the smoke goes up, and a shelf of mugs
	p0 = around(0.60 * k, 0.90, top)
	hh = [0.72, 0.86, 1.02][lvl - 1]
	cyl(b, "iron", 0.070, hh, p0, n=12)
	for z in (0.0, hh * 0.5, hh - 0.03):
		torus(b, "brass_old", 0.076, 0.016, p0 + V(0, 0, z + 0.01), seg=14, segr=5)
	lathe(b, "iron", [(0.12, 0.05), (0.075, 0.12), (0.0, 0.15)], p0 + V(0, 0, hh), n=12, smooth=False)
	for i in range(3):
		tube(b, "iron", [p0 + around(0.06, i * 2.09, hh - 0.02), p0 + around(0.09, i * 2.09, hh + 0.06)], 0.010, n=4)
	for i in range(1 + lvl):
		a = -2.62 + i * 0.27
		c = around(0.64 * k, a, top)
		lathe(b, ["cream", "teal", "coral", "cream"][i], [(0.0, 0.0), (0.042, 0.0), (0.045, 0.085), (0.037, 0.085), (0.035, 0.02), (0.0, 0.015)], c, n=12)
		torus(b, ["cream", "teal", "coral", "cream"][i], 0.026, 0.008, c + around(0.052, a - 0.5, 0.045), rot=(90, 0, math.degrees(a - 0.5)), seg=10, segr=4)
	if lvl >= 2:
		foot_lantern(b, around(0.64 * k, -0.62, top), 0.95)
	# the kettle
	z0 = top + 0.07
	s = [0.86, 0.98, 1.08][lvl - 1]
	n0 = len(P(b).chunks)
	lathe(b, "copper", [(0.0, 0.0), (0.38, 0.005), (0.465, 0.055), (0.515, 0.15), (0.510, 0.26), (0.455, 0.37), (0.350, 0.455), (0.270, 0.490)], (0, 0, 0), n=34)
	lathe(b, "brass", [(0.262, 0.480), (0.300, 0.480), (0.306, 0.505), (0.285, 0.525), (0.258, 0.520)], (0, 0, 0), n=30, smooth=False)
	for z_, r_ in ((0.065, 0.480), (0.225, 0.522)):
		torus(b, "brass_old" if z_ < 0.1 else "brass", r_, 0.015, (0, 0, z_), seg=34, segr=5)
	for i in range(18):
		a = i * math.pi / 9
		sphere(b, "brass", 0.014, around(0.522, a, 0.262), seg=6, rings=4)
	if lvl == 3:
		lathe(b, "teal", [(0.512, 0.272), (0.516, 0.275), (0.470, 0.362), (0.462, 0.362)], (0, 0, 0), n=34)
		for i in range(6):
			a = -math.pi / 2 + (i - 2.5) * 0.52 + (0.26 if False else 0)
			if abs(i - 2.5) > 0.6:
				o = around(1, a, 0.45).normalized()
				wave(b, around(0.500, a, 0.318), (-math.sin(a), math.cos(a), 0), (-math.cos(a) * 0.45, -math.sin(a) * 0.45, 0.9), 0.060, "brass", 0.010, out=o)
	spouts = [(-math.pi / 2, 1.0)] + ([(-math.pi / 2 + 2.05, 0.82), (-math.pi / 2 - 2.05, 0.82)] if lvl == 3 else [])
	for a, w in spouts:
		o = around(1, a, 0)
		pts = bez(o * 0.44 + V(0, 0, 0.17), o * 0.70 * (0.85 + 0.15 * w) + V(0, 0, 0.17), o * (0.60 + 0.16 * w) + V(0, 0, 0.56 * (0.8 + 0.2 * w)), 8)
		tube(b, "copper", pts, [0.130 * w, 0.120 * w, 0.106 * w, 0.092 * w, 0.080 * w, 0.071 * w, 0.064 * w, 0.060 * w, 0.058 * w], n=14)
		torus(b, "brass", 0.066 * w, 0.017, pts[-1], rot=rot_to(pts[-1] - pts[-2]), seg=16, segr=6)
		torus(b, "brass_old", 0.130 * w, 0.020, pts[0] + o * 0.03, rot=rot_to(o), seg=18, segr=6)
		sphere(b, "coal", 0.050 * w, pts[-1], seg=9, rings=6)
	# the handle, with a wooden grip
	for sy in (-1, 1):
		box(b, "brass_old", (0.07, 0.05, 0.09), (sy * 0.33, 0, 0.455), (0, sy * 30, 0), bevel=0.012)
	arch = [V(math.cos(math.pi * i / 12) * 0.345, 0, 0.47 + math.sin(math.pi * i / 12) * 0.40) for i in range(13)]
	tube(b, "brass", arch, 0.024, n=8)
	tube(b, "timber", arch[4:9], 0.042, n=9)
	for q in (4, 8):
		torus(b, "brass_old", 0.043, 0.012, arch[q], rot=rot_to(arch[q + 1] - arch[q - 1]), seg=12, segr=5)
	# a gauge on its shoulder
	g = V(0.27, -0.30, 0.385)
	d = V(0.55, -0.62, 0.55).normalized()
	tube(b, "brass_old", [g, g + d * 0.07], 0.022, n=6)
	cyl(b, "brass", 0.074, 0.030, g + d * 0.065, rot=rot_to(d), n=18, bevel=0.006)
	cyl(b, "cream", 0.060, 0.008, g + d * 0.092, rot=rot_to(d), n=18)
	tube(b, "coral", [g + d * 0.102, g + d * 0.102 + V(0.030, 0.0, 0.030)], 0.006, n=4)
	shift(b, n0, (0, 0, z0), (0, 0, 0), s)
	part("lid", "base", (0, 0, z0 + 0.51 * s))
	q = "lid"
	n1 = len(P(q).chunks)
	lathe(q, "copper", [(0.268, 0.515), (0.262, 0.535), (0.190, 0.585), (0.100, 0.612), (0.0, 0.618)], (0, 0, 0), n=28)
	torus(q, "brass", 0.262, 0.013, (0, 0, 0.530), seg=28, segr=5)
	lathe(q, "brass", [(0.030, 0.610), (0.026, 0.635), (0.050, 0.655), (0.050, 0.685), (0.0, 0.705)], (0, 0, 0), n=14)
	if lvl >= 2:
		# the whistle
		c = V(-0.13, -0.05, 0.590)
		tube(q, "brass", [c, c + V(-0.02, -0.01, 0.10)], [0.022, 0.018], n=7)
		lathe(q, "brass", [(0.0, 0.0), (0.040, 0.0), (0.044, 0.02), (0.044, 0.09), (0.030, 0.115), (0.0, 0.12)], c + V(-0.02, -0.01, 0.10), n=12, smooth=False)
	shift(q, n1, (0, 0, z0), (0, 0, 0), s)
	marker("muzzle", V(0, -0.76 * s, z0 + 0.58 * s), "base")
	build_objects()
	def rattle(ph):
		return ((0, 0, 0.012 * abs(S(ph, 1.0, 0.1)) + 0.008 * abs(S(ph * 3, 1.0))), (S(ph * 3, 2.2), S(ph * 2, 1.8), 0), None)
	def jump(ph):
		return ((0, 0, 0.17 * math.sin(math.pi * min(1.0, ph * 1.3)) ** 0.8 if ph < 0.77 else 0.02 * math.sin(math.pi * (ph - 0.77) / 0.23)), (14 * math.sin(ph * 9), 10 * math.sin(ph * 7), 40 * ph), None)
	anims({"fire": (18, {"lid": jump}), "idle": (40, {"lid": rattle})}, n=20)
	export("kettle_%d" % lvl)


# ------------------------------------------------------------------ Salvage Crane
def crane(lvl):
	"""a harbour crane with a long arm and light fingers"""
	reset(830 + lvl)
	part("base")
	b = "base"
	w = [1.22, 1.30, 1.38][lvl - 1]
	h = [0.24, 0.32, 0.42][lvl - 1]
	stone_base(b, w + 0.16, w + 0.10, 0.10, "stone", (0, 0, 0), row=0.10, blen=0.34)
	stone_base(b, w, w - 0.06, h, "stone", (0, 0, 0.07), row=h / 2 if lvl < 3 else h / 3, blen=0.32)
	top = 0.07 + h
	box(b, "stone_dark", (w - 0.12, w - 0.18, 0.03), (0, 0, top), bevel=0.01)
	top += 0.02
	f = -(w - 0.06) / 2
	barn_patch(b, Dome((-w * 0.30, f - 0.02, 0.12), (0.14, 0.06, 0.08)), (0, -0.6, 0.6), 5, 0.050, 0.4)
	star(b, (w * 0.34, f - 0.045, 0.22), (0, -1, 0.2), 0.080, 0.3)
	# what it has picked up so far
	for i, (x, y, sz, r) in enumerate([(0.42, -0.36, 0.25, 12), (0.45, 0.02, 0.21, -20), (0.42, -0.36, 0.18, 40)][:lvl]):
		z = top + (0.25 if i == 2 else 0.0)
		crate_(b, (x, y, z), sz, r)
	coil(b, (-0.46, -0.38, top), 0.135, 3, 0.030)
	if lvl >= 2:
		barrel_on(b, (-0.46, 0.40, top), 0.52)
		anchor(b, (-0.47, -0.06, top + 0.18), (0, 1, 0), (0.25, 0, 1), 0.38, "iron", 0.060)
	if lvl == 3:
		# a chest, open, and not empty
		c = V(0.40, 0.42, top)
		box(b, "timber", (0.30, 0.20, 0.13), c + V(0, 0, 0.065), bevel=0.014)
		for sx in (-1, 0, 1):
			box(b, "brass_old", (0.028, 0.212, 0.140), c + V(sx * 0.125, 0, 0.066), bevel=0.006)
		for i in range(16):
			cyl(b, "brass", 0.026, 0.009, c + V(rnd(-0.11, 0.11), rnd(-0.065, 0.065), 0.128 + rnd(0, 0.022)), rot=(rnd(-30, 30), rnd(-30, 30), 0), n=9)
		lathe(b, "timber", [(0.10, -0.15), (0.10, 0.15)], c + V(0, 0.12, 0.17), n=12, rot=(0, 90, 0), scale=(1, 0.5, 1))
	foot_lantern(b, (-0.50, -0.06 if lvl == 1 else -0.52 + 0.0, top), 0.0001 if lvl > 1 else 1.0)
	if lvl >= 2:
		foot_lantern(b, (0.10, f + 0.13, top), 0.95)
	part("turret", pivot=(0, 0, top))
	t = "turret"
	n0 = len(P(t).chunks)
	z = turntable(t, 0.40)
	H = [1.18, 1.34, 1.52][lvl - 1]
	# the post and its two braces
	beam(t, (0, 0.06, z - 0.02), (0, 0.06, H), 0.13, 0.13, "timber", up=(0, 1, 0), straps=(0.06, 0.5, 0.94))
	for sx in (-1, 1):
		beam(t, (sx * 0.28, 0.16, z), (sx * 0.05, 0.08, H * 0.60), 0.065, 0.065, "timber_dark", up=(0, 1, 0))
	# the arm: two beams running to a wheel at the end
	A = V(0, -0.02, 0.44)
	T = V(0, [-0.80, -0.88, -0.96][lvl - 1], [1.36, 1.58, 1.80][lvl - 1])
	for sx in (-1, 1):
		beam(t, A + V(sx * 0.090, 0, 0), T + V(sx * 0.050, 0, 0), 0.052, 0.085, "timber", straps=(0.04, 0.38, 0.72, 0.97))
	for i in range(5):
		c = A.lerp(T, 0.16 + 0.17 * i)
		beam(t, c + V(-0.10 + 0.007 * i, 0, 0), c + V(0.10 - 0.007 * i, 0, 0), 0.035, 0.035, "timber_dark")
	cyl(t, "brass", 0.095, 0.050, T + V(-0.025, 0, 0.0), rot=(0, 90, 0), n=18, bevel=0.012)
	torus(t, "brass_old", 0.090, 0.018, T, rot=(0, 90, 0), seg=18, segr=5)
	# stays back to the post, and the drum
	pk = V(0, 0.06, H + 0.02)
	for sx in (-1, 1):
		rope(t, sag(pk + V(sx * 0.05, 0, 0), A.lerp(T, 0.93) + V(sx * 0.07, 0, 0.04), 0.02, 4), 0.014)
	back = V(0, 0.60, 0.30)
	rope(t, sag(pk, back + V(0, 0, 0.16), 0.02, 4), 0.018)
	beam(t, (0, 0.06, z + 0.07), back + V(0, 0.05, -0.16), 0.13, 0.09, "timber", straps=(0.5,))
	box(t, "stone_dark", (0.30, 0.20, 0.24), back + V(0, 0, 0.02), bevel=0.03)
	for sx in (-1, 1):
		box(t, "brass_old", (0.036, 0.215, 0.255), back + V(sx * 0.085, 0, 0.02), bevel=0.008)
	ring_c = back + V(0, 0, 0.17)
	torus(t, "brass", 0.040, 0.012, ring_c, rot=(0, 90, 0), seg=12, segr=5)
	dr = V(0, 0.24, 0.36)
	cyl(t, "rope", 0.082, 0.24, dr + V(-0.12, 0, 0), rot=(0, 90, 0), n=14)
	for i in range(6):
		torus(t, "rope", 0.086, 0.019, dr + V(-0.10 + 0.04 * i, 0, 0), rot=(0, 90, 0), seg=14, segr=5, tint=rnd(0.85, 1.15))
	for sx in (-1, 1):
		cyl(t, "brass_old", 0.120, 0.024, dr + V(sx * 0.135 - 0.012, 0, 0), rot=(0, 90, 0), n=18, bevel=0.005)
		beam(t, (sx * 0.19, 0.24, z), (sx * 0.19, 0.24, 0.42), 0.05, 0.07, "timber_dark", up=(0, 1, 0))
	big_gear(t, dr + V(0.235, 0, 0.0), 0.135 + 0.018 * lvl, 12 + 2 * lvl, 0.045)
	tube(t, "iron", [dr + V(-0.18, 0, 0), dr + V(-0.27, 0, 0), dr + V(-0.27, 0.06, 0.10), dr + V(-0.35, 0.06, 0.10)], 0.015, n=5)
	rope(t, [dr + V(0, -0.06, 0.07), A.lerp(T, 0.5) + V(0, 0, 0.10), T + V(0, 0.0, 0.10)], 0.013)
	if lvl >= 2:
		big_flag(t, pk, 0.34, 0.36)
		hang(t, (0.05, 0.0, H * 0.80), (1, -0.3, 0), 0.20, 0.80, 0.05)
	else:
		sphere(t, "brass", 0.055, pk + V(0, 0, 0.05), seg=10, rings=8)
	if lvl == 3:
		# a little roof for whoever works it
		for sx in (-1, 1):
			tube(t, "timber", [(sx * 0.24, 0.50, 0.40), (sx * 0.24, 0.50, 0.98)], 0.024, n=6)
			tile_roof(t, V(sx * 0.0, 0.62, 1.12), V(0, -1, 0) , V(sx * 0.32, 0, -0.17).normalized() * -1 if False else V(-sx * 0.32, 0, 0.17).normalized(), V(sx * 0.17, 0, 0.32).normalized(), 0.40, 0.36, "roof_tile", rows=4, w=0.12, th=0.022) if False else None
		for sx in (-1, 1):
			slab(t, "plank_teal", [V(0, 0.46, 1.13), V(sx * 0.18, 0.46, 1.06), V(sx * 0.35, 0.46, 0.95)], (sx * 0.45, 0, 1), 0.42, 0.030, 0.0)
		tube(t, "brass", [(0, 0.24, 1.145), (0, 0.68, 1.145)], 0.020, n=6)
	n0b = n0
	shift(t, n0b, (0, 0, top), (0, 0, 0), 1.0)
	part("hook", t, tuple(T + V(0, -0.095, top)))
	q = "hook"
	n1 = len(P(q).chunks)
	L = [0.40, 0.48, 0.56][lvl - 1]
	c = T + V(0, -0.095, 0)
	rope(q, [c, c - V(0, 0, L)], 0.013)
	e = c - V(0, 0, L)
	box(q, "timber", (0.085, 0.060, 0.115), e, bevel=0.016)
	for sx in (-1, 1):
		box(q, "brass_old", (0.016, 0.070, 0.125), e + V(sx * 0.045, 0, 0), bevel=0.005)
	cyl(q, "brass", 0.030, 0.11, e + V(-0.055, 0, 0), rot=(0, 90, 0), n=10)
	hk = [e - V(0, 0, 0.05), e - V(0, 0, 0.10), e + V(0.045, 0, -0.14), e + V(0.058, 0, -0.20), e + V(0.020, 0, -0.245), e + V(-0.040, 0, -0.225), e + V(-0.055, 0, -0.175)]
	tube(q, "brass", hk, [0.018, 0.020, 0.024, 0.026, 0.024, 0.017, 0.006], n=8)
	shift(q, n1, (0, 0, top))
	marker("muzzle", T + V(0, -0.095, top), t)
	build_objects()
	anims({"idle": (90, {"hook": lambda ph: (None, (S(ph, 5.0), S(ph, 3.5, 0.25), 0), None)})}, n=16)
	export("crane_%d" % lvl)


def crate_(p, c, s=0.24, rot=0):
	"""a packing case with a stencil on it"""
	c = V(c)
	n0 = len(P(p).chunks)
	box(p, "timber", (s * 0.94, s * 0.94, s * 0.94), (0, 0, s / 2), bevel=0.010)
	for i in range(4):
		for sg in (-1, 1):
			box(p, "wood", (s * 0.225, 0.012, s * 0.86), ((i - 1.5) * s * 0.235, sg * s * 0.475, s / 2), bevel=0.004, tint=rnd(0.8, 1.2))
			box(p, "wood", (0.012, s * 0.225, s * 0.86), (sg * s * 0.475, (i - 1.5) * s * 0.235, s / 2), bevel=0.004, tint=rnd(0.8, 1.2))
		box(p, "wood", (s * 0.225, s * 0.90, 0.012), ((i - 1.5) * s * 0.235, 0, s * 0.975), bevel=0.004, tint=rnd(0.8, 1.2))
	for sx in (-1, 1):
		for sy in (-1, 1):
			box(p, "timber_dark", (s * 0.13, s * 0.13, s), (sx * s * 0.46, sy * s * 0.46, s / 2), bevel=0.008)
	for z in (0.06, 0.94):
		for sg in (-1, 1):
			box(p, "timber_dark", (s, s * 0.05, s * 0.12), (0, sg * s * 0.50, s * z), bevel=0.006)
			box(p, "timber_dark", (s * 0.05, s, s * 0.12), (sg * s * 0.50, 0, s * z), bevel=0.006)
	shift(p, n0, tuple(c), (0, 0, rot))


# ------------------------------------------------------------------ Lobster Pots
def lobster_pot(p, c, s=1.0, yaw=0.0, floor=True, tag=None):
	"""a half-round pot of bent wands and netting, with a door that only opens inwards"""
	c = V(c)
	n0 = len(P(p).chunks)
	L, r = 0.30, 0.20
	for y in (-L, -L * 0.33, L * 0.33, L):
		tube(p, "timber", [V(math.cos(math.pi * i / 10) * r, y, math.sin(math.pi * i / 10) * r * 1.15 + 0.03) for i in range(11)], 0.017, n=6)
		tube(p, "timber", [(-r, y, 0.03), (r, y, 0.03)], 0.017, n=5)
	for k in range(7):
		a = math.pi * k / 6
		tube(p, "wicker", [(math.cos(a) * r, -L, math.sin(a) * r * 1.15 + 0.03), (math.cos(a) * r, L, math.sin(a) * r * 1.15 + 0.03)], 0.010, n=4)
	# netting: strings slanting both ways over the frame
	for k in range(9):
		y = -L + (k + 0.5) * 2 * L / 9
		for sg in (-1, 1):
			tube(p, "rope", [V(math.cos(math.pi * i / 6) * (r + 0.006), max(-L, min(L, y + sg * (i - 3) * 0.060)), math.sin(math.pi * i / 6) * (r + 0.006) * 1.15 + 0.03) for i in range(7)], 0.0075, n=3, caps=False)
	for i in range(4):
		box(p, "timber", (0.085, 2 * L + 0.05, 0.020), (-0.15 + 0.10 * i, 0, 0.012), bevel=0.005)
	# the mouth at one end: a funnel of net
	torus(p, "brass_old", 0.085, 0.013, (0, -L - 0.005, 0.135), rot=(90, 0, 0), seg=16, segr=5)
	lathe(p, "band", [(0.085, 0.0), (0.050, -0.13), (0.0, -0.13)], (0, -L - 0.004, 0.135), n=12, rot=(90, 0, 0))
	if tag:
		sphere(p, tag, 0.066, (0.12, 0.10, 0.30), seg=12, rings=8)
		torus(p, "rope", 0.030, 0.010, (0.12, 0.10, 0.365), rot=(90, 0, 0), seg=10, segr=4)
	shift(p, n0, tuple(c), (0, 0, yaw), s)


def pots(lvl):
	"""a jetty's worth of lobster pots, and a little derrick that swings them out onto the road"""
	reset(840 + lvl)
	part("base")
	b = "base"
	k = [0.92, 0.96, 1.0][lvl - 1]
	# short piles in a stone foot, a planked jetty on top
	hs = [0.14, 0.20, 0.28][lvl - 1]
	stone_ring(b, 0.70 * k, 0, hs, "stone", r1=0.64 * k, row=0.16, blen=0.34, depth=0.24, jitter=0.03, bevel=0.035, top_cap=True)
	W, D = 1.44 * k, 1.36 * k
	z0 = hs + 0.10
	for sx in (-1, 1):
		for y in (-0.5, 0.0, 0.5):
			x = sx * (W / 2 - 0.05)
			cyl(b, "timber_dark", 0.062, z0 + 0.13 + (0.10 if y == -0.5 else 0.0), (x, y * (D - 0.10), 0), n=9)
			torus(b, "rope", 0.066, 0.016, (x, y * (D - 0.10), z0 - 0.09), seg=12, segr=4)
			torus(b, "rope", 0.066, 0.016, (x, y * (D - 0.10), z0 - 0.055), seg=12, segr=4)
		beam(b, (sx * (W / 2 - 0.05), -D / 2, z0), (sx * (W / 2 - 0.05), D / 2, z0), 0.085, 0.085, "timber")
	n = 11
	for i in range(n):
		y = -D / 2 + (i + 0.5) * D / n
		box(b, "timber", (W + rnd(-0.03, 0.05), D / n * 0.92, 0.045), (rnd(-0.015, 0.015), y, z0 + 0.062), (0, 0, rnd(-0.8, 0.8)), bevel=0.010, tint=rnd(0.78, 1.18))
	top = z0 + 0.085
	barn_patch(b, Dome((-0.45, -0.60, 0.07), (0.14, 0.12, 0.08)), (-0.4, -0.9, 0.3), 5, 0.045, 0.35)
	# the stack
	stack = [(0.45, 0.30, 0.0, 2, None), (0.09, 0.32, 0.0, -3, "float_red"), (-0.27, 0.31, 0.0, 3, None), (0.27, 0.31, 0.225, -2, "sail_amber"), (-0.09, 0.32, 0.225, 4, "float_red"), (0.09, 0.32, 0.450, 0, "float_red")]
	stack = [stack[i] for i in [(0, 1), (0, 1, 2, 3), (0, 1, 2, 3, 4, 5)][lvl - 1]]
	for x, y, dz, yaw, tag in stack:
		lobster_pot(b, (x * k, y * k, top + dz), 0.86, yaw, tag=tag)
	# floats on a line along the front, a bait bucket, a lamp
	line = [V(-W / 2 + 0.05, -D / 2 + 0.05, top + 0.16), V(0, -D / 2 - 0.02, top - 0.02), V(W / 2 - 0.05, -D / 2 + 0.05, top + 0.16)]
	pts = sag(line[0], line[2], 0.17, 10)
	rope(b, pts, 0.013)
	for i in range(1, 10):
		sphere(b, ["float_red", "cream", "teal"][i % 3], 0.046, pts[i] - V(0, 0.010, 0.040), scale=(0.85, 0.85, 1.12), seg=10, rings=7)
	c = V(-0.52 * k, -0.30 * k, top)
	lathe(b, "copper_old", [(0.0, 0.0), (0.085, 0.0), (0.108, 0.16), (0.095, 0.16), (0.080, 0.03), (0.0, 0.03)], c, n=16)
	for i in range(5):
		a = i * 1.25
		o = around(0.045, a, 0.13)
		slab(b, "silver", [c + o, c + o + V(math.cos(a) * 0.03, math.sin(a) * 0.03, 0.07), c + o + V(math.cos(a) * 0.05, math.sin(a) * 0.05, 0.11)], (math.sin(a), -math.cos(a), 0), [0.05, 0.030, 0.055], 0.018, 0.0)
	foot_lantern(b, (W / 2 - 0.13, -D / 2 + 0.17, top), 1.0)
	if lvl >= 2:
		foot_lantern(b, (-W / 2 + 0.13, -D / 2 + 0.17, top), 1.0)
		coil(b, (0.50 * k, -0.16 * k, top), 0.105, 3, 0.024)
	if lvl == 3:
		cloth_banner(b, V(0, -D / 2 - 0.045, z0 + 0.03), (1, 0, 0), 0.32, 0.26)
		tub(b, (-0.52 * k, 0.05 * k, top), 0.13, 0.17, "wood", 2, "brass")
	# the derrick
	part("turret", pivot=(-0.02, -0.06, top))
	t = "turret"
	n0 = len(P(t).chunks)
	H = [0.92, 1.05, 1.20][lvl - 1]
	cyl(t, "timber_dark", 0.19, 0.06, (0, 0, 0), n=14, smooth=False)
	torus(t, "brass_old", 0.19, 0.018, (0, 0, 0.05), seg=18, segr=5)
	tube(t, "timber", [(0, 0, 0.0), (0, 0, H)], [0.062, 0.048], n=9)
	lathe(t, "brass", [(0.062, 0.0), (0.075, 0.02), (0.066, 0.07), (0.0, 0.10)], (0, 0, H), n=12, smooth=False)
	T = V(0, -0.72 - 0.05 * lvl, H * 0.96)
	tube(t, "timber", [(0, -0.05, 0.30), T], [0.044, 0.032], n=8)
	torus(t, "brass_old", 0.052, 0.014, V(0, -0.05, 0.30).lerp(T, 0.06), rot=rot_to(T - V(0, -0.05, 0.30)), seg=12, segr=5)
	torus(t, "brass", 0.042, 0.014, T, rot=(0, 90, 0), seg=12, segr=5)
	rope(t, sag((0, 0, H + 0.02), T + V(0, 0, 0.03), 0.03, 5), 0.012)
	rope(t, sag((0, 0, H + 0.02), (0, 0.16, 0.10), 0.0, 3), 0.012)
	wh = V(0.10, 0.02, 0.46)
	torus(t, "brass", 0.085, 0.015, wh, rot=(0, 90, 0), seg=18, segr=5)
	for i in range(3):
		a = i * math.pi / 3
		tube(t, "brass_old", [wh + V(0, math.cos(a) * 0.082, math.sin(a) * 0.082), wh - V(0, math.cos(a) * 0.082, math.sin(a) * 0.082)], 0.009, n=4)
	cyl(t, "brass_old", 0.022, 0.12, (0.0, 0.02, 0.46), rot=(0, 90, 0), n=8)
	if lvl == 3:
		pennant(t, V(0, 0.02, H + 0.05), 0.13, 0.30, "teal_cloth", 0.02, False)
	shift(t, n0, (-0.02, -0.06, top))
	part("pot", t, (-0.02 + T.x, -0.06 + T.y, top + T.z))
	q = "pot"
	n1 = len(P(q).chunks)
	rope(q, [T - V(0, 0, 0.03), T - V(0, 0, 0.17)], 0.011)
	lobster_pot(q, T - V(0, 0, 0.45), 0.80, 90, tag=None)
	shift(q, n1, (-0.02, -0.06, top))
	marker("muzzle", V(-0.02, -0.06, top) + T - V(0, 0, 0.30), t)
	build_objects()
	def gone(ph):
		u = 0.02 if ph < 0.42 else 0.02 + 0.98 * ease((ph - 0.42) / 0.5)
		return (None, (0, 0, 40 * math.sin(ph * 12) * (1 - ph)), (u, u, u)) if ph > 0.03 else (None, None, (1, 1, 1))
	anims({"fire": (34, {"pot": gone}), "idle": (80, {"pot": lambda ph: (None, (S(ph, 5.0), S(ph, 3.0, 0.3), S(ph, 14.0, 0.1)), None)})}, n=20)
	export("pots_%d" % lvl)


# ------------------------------------------------------------------ Barrel Run
def barrel_side(p, c, s=1.0, yaw=0.0, mat=None):
	"""a barrel lying on its side, its length along X"""
	n0 = len(P(p).chunks)
	barrel_on(p, (0, 0, -0.36), 1.0)
	shift(p, n0, tuple(V(c)), (0, 90, yaw), s)


def barrel_run(lvl):
	"""a cradle of empty herring barrels at the top of a ramp, and a gate with a rope on it"""
	reset(850 + lvl)
	part("base")
	b = "base"
	w = [1.36, 1.42, 1.48][lvl - 1]
	h = [0.24, 0.32, 0.42][lvl - 1]
	stone_base(b, w + 0.14, w + 0.08, 0.10, "stone", (0, 0, 0), row=0.10, blen=0.34)
	stone_base(b, w, w - 0.06, h, "stone", (0, 0, 0.07), row=h / 2 if lvl < 3 else h / 3, blen=0.34)
	top = 0.07 + h
	box(b, "stone_dark", (w - 0.12, w - 0.18, 0.03), (0, 0, top), bevel=0.01)
	top += 0.02
	f = -(w - 0.06) / 2
	barn_patch(b, Dome((w * 0.30, f - 0.02, 0.12), (0.14, 0.06, 0.08)), (0, -0.6, 0.6), 5, 0.050, 0.4)
	star(b, (-w * 0.33, f - 0.045, 0.20), (0, -1, 0.2), 0.080, 0.9)
	for sx in (-1, 1):
		if lvl >= 2 or sx < 0:
			foot_lantern(b, (sx * (w / 2 - 0.13), f + 0.13, top), 0.98)
	if lvl == 3:
		cloth_banner(b, V(0, f - 0.045, top - 0.03), (1, 0, 0), 0.36, 0.30)
	# spare ones standing by
	barrel_on(b, (w / 2 - 0.22, w / 2 - 0.26, top), 0.56)
	if lvl >= 2:
		barrel_on(b, (-w / 2 + 0.22, w / 2 - 0.26, top), 0.56)
	part("turret", pivot=(0, 0, top))
	t = "turret"
	n0 = len(P(t).chunks)
	s = [0.90, 0.98, 1.06][lvl - 1]
	z = turntable(t, 0.50)
	# two rails coming down from the back to a lip at the front
	A, B, C = (0.56, 0.86), (-0.42, 0.40), (-0.74, 0.30)
	for sx in (-1, 1):
		x = sx * 0.265
		beam(t, (x, A[0], A[1]), (x, B[0], B[1]), 0.070, 0.085, "timber", straps=(0.05, 0.5, 0.95))
		beam(t, (x, B[0] + 0.02, B[1] + 0.004), (x, C[0], C[1]), 0.070, 0.080, "timber", straps=(0.85,))
		for y, zz in ((0.46, 0.80), (0.06, 0.62), (-0.36, 0.42)):
			beam(t, (x, y, z - 0.01), (x, y, zz - 0.01), 0.070, 0.070, "timber_dark", up=(0, 1, 0))
		beam(t, (x, 0.46, z + 0.06), (x, 0.06, 0.58), 0.045, 0.055, "timber_dark", up=(1, 0, 0))
		# side boards, so they stay on
		beam(t, (sx * 0.330, A[0], A[1] + 0.12), (sx * 0.330, B[0], B[1] + 0.12), 0.030, 0.060, "timber")
		for q in (0.05, 0.5, 0.95):
			c = V(sx * 0.330, A[0] + (B[0] - A[0]) * q, A[1] + (B[1] - A[1]) * q)
			box(t, "brass_old", (0.036, 0.05, 0.24), c + V(sx * 0.006, 0, 0.045), bevel=0.006)
	for y, zz in ((0.48, 0.76), (0.0, 0.55), (-0.40, 0.36)):
		beam(t, (-0.29, y, zz), (0.29, y, zz), 0.05, 0.05, "timber_dark")
	# the ones waiting their turn
	d = V(0, B[0] - A[0], B[1] - A[1]).normalized()
	up = V(0, -d.z, d.y) * (1 if d.y > 0 else -1)
	up = V(0, 0.42, 0.90).normalized() if up.z < 0 else up
	R = 0.200
	for i in range([1, 2, 2][lvl - 1]):
		c = V(0, A[0], A[1]) + d * (0.10 + 0.42 * i) + up * (R + 0.04)
		barrel_side(t, c, 0.68)
	# the gate: a bar on two brass arms, and the rope that lifts it
	gy = -0.33 if lvl == 1 else -0.36
	if lvl >= 2:
		for sx in (-1, 1):
			beam(t, (sx * 0.36, 0.52, 0.80), (sx * 0.36, 0.52, 1.36), 0.055, 0.055, "timber", up=(0, 1, 0), straps=(0.95,))
		beam(t, (-0.42, 0.52, 1.36), (0.42, 0.52, 1.36), 0.075, 0.075, "timber", straps=(0.06, 0.94))
		hang(t, (0.40, 0.50, 1.34), (1, -0.4, 0), 0.13, 0.75, 0.03)
		wheel_r = 0.11
		torus(t, "brass", wheel_r, 0.018, (0, 0.52, 1.36), rot=(0, 90, 0), seg=18, segr=5)
		rope(t, sag((0, 0.42, 1.40), (0.22, -0.34, 0.66), 0.03, 6), 0.012)
	if lvl == 3:
		for sx in (-1, 1):
			pennant(t, V(sx * 0.36, 0.52, 1.44), 0.12, 0.28, "teal_cloth", 0.02, False)
	shift(t, n0, (0, 0, top), (0, 0, 0), s)
	part("gate", t, tuple(V(0, -0.24 * s, top + 0.72 * s)))
	q = "gate"
	n1 = len(P(q).chunks)
	for sx in (-1, 1):
		beam(q, (sx * 0.375, -0.24, 0.74), (sx * 0.375, -0.44, 0.50), 0.030, 0.050, "brass_old", up=(1, 0, 0))
		sphere(q, "brass", 0.038, (sx * 0.385, -0.24, 0.74), seg=9, rings=7)
	cyl(q, "timber", 0.035, 0.80, (-0.40, -0.44, 0.50), rot=(0, 90, 0), n=9)
	for sx in (-1, 1):
		torus(q, "brass", 0.038, 0.013, (sx * 0.30, -0.44, 0.50), rot=(0, 90, 0), seg=12, segr=5)
	shift(q, n1, (0, 0, top), (0, 0, 0), s)
	part("next", t, tuple(V(0, -0.20 * s, top + 0.70 * s)))
	q = "next"
	n1 = len(P(q).chunks)
	c = V(0, B[0], B[1]) - d * 0.10 + up * (R + 0.035)
	barrel_side(q, c, 0.68)
	shift(q, n1, (0, 0, top), (0, 0, 0), s)
	marker("muzzle", V(0, -0.78 * s, top + 0.42 * s), t)
	build_objects()
	go = V(0, C[0] - c.y - 0.12, C[1] - c.z + R) * s
	def lift(ph):
		return (None, (-62 * (ease(ph / 0.08) if ph < 0.08 else (1.0 if ph < 0.35 else 1 - ease((ph - 0.35) / 0.12))), 0, 0), None)
	def roll(ph):
		if ph < 0.22:
			u = (ph / 0.22) ** 1.6
			return (tuple(go * u), (170 * u, 0, 0), None)
		if ph < 0.50:
			return (tuple(-V(0, d.y, d.z) * 0.36 * s), None, (0.02, 0.02, 0.02))
		u = ease((ph - 0.50) / 0.40)
		return (tuple(-V(0, d.y, d.z) * 0.36 * s * (1 - u)), (-130 * (1 - u), 0, 0), (1, 1, 1))
	anims({"fire": (36, {"gate": lift, "next": roll}), "idle": (10, {"gate": lambda ph: (None, None, None), "next": lambda ph: (None, None, None)})}, n=30)
	export("barrel_%d" % lvl)


# ------------------------------------------------------------------ Fixing Post
def fixer(lvl):
	"""a tin man on a bench of tools, who cannot see a thing broken without putting it right"""
	reset(860 + lvl)
	part("base")
	b = "base"
	k = [0.90, 0.95, 1.0][lvl - 1]
	top = plinth(0.80 * k, 0.72 * k, [0.24, 0.32, 0.42][lvl - 1])
	dressing(lvl, 0.80 * k, top, 3)
	# a workbench round the back: vice, hammer, saw, jars of nails
	for sx in (-1, 1):
		beam(b, (sx * 0.44, 0.44 * k, top - 0.02), (sx * 0.44, 0.44 * k, top + 0.36), 0.075, 0.075, "timber_dark", up=(0, 1, 0))
	for i in range(3):
		box(b, "timber", (1.06, 0.105, 0.045), (0, 0.34 * k + 0.11 * i, top + 0.38), bevel=0.010, tint=rnd(0.85, 1.15))
	bz = top + 0.405
	box(b, "iron", (0.12, 0.10, 0.10), (-0.40, 0.36 * k, bz + 0.05), bevel=0.014)
	box(b, "steel", (0.035, 0.12, 0.13), (-0.475, 0.36 * k, bz + 0.075), bevel=0.008)
	cyl(b, "steel", 0.014, 0.18, (-0.60, 0.36 * k, bz + 0.055), rot=(0, 90, 0), n=7)
	for i in range(3):
		c = V(0.30 + 0.105 * i, 0.50 * k, bz)
		cyl(b, ["sea_glass_mid" if False else "lens", "glass", "lens"][i], 0.042, 0.11, c, n=12)
		cyl(b, "brass", 0.045, 0.022, c + V(0, 0, 0.11), n=12)
	tube(b, "timber", [(0.12, 0.30 * k, bz + 0.02), (0.30, 0.36 * k, bz + 0.02)], 0.016, n=6)
	box(b, "steel", (0.055, 0.12, 0.055), (0.31, 0.365 * k, bz + 0.028), (0, 0, 18), bevel=0.010)
	# buckets with the wave on, full
	for i, (x, y) in enumerate([(-0.55, -0.20), (0.56, -0.18), (0.50, 0.06)][: lvl]):
		c = V(x * k, y * k, top)
		lathe(b, "teal", [(0.0, 0.0), (0.085, 0.0), (0.115, 0.17), (0.102, 0.17), (0.095, 0.135), (0.0, 0.135)], c, n=18)
		lathe(b, "tidewater", [(0.0, 0.14), (0.096, 0.138)], c, n=18)
		for z in (0.025, 0.150):
			torus(b, "brass", 0.090 + 0.022 * (z > 0.1), 0.010, c + V(0, 0, z), seg=18, segr=5)
		tube(b, "brass_old", [c + V(math.cos(math.pi * j / 8) * 0.112, 0.02 - 0.10 * math.sin(math.pi * j / 8), 0.165 - 0.055 * math.sin(math.pi * j / 8)) for j in range(9)], 0.009, n=5)
	for sx in ((-1,) if lvl == 1 else (-1, 1)):
		foot_lantern(b, around(0.60 * k, -math.pi / 2 + sx * 0.55, top), 0.95)
	if lvl == 3:
		cloth_banner(b, V(0, -0.885 * k, top - 0.02), (1, 0, 0), 0.32, 0.27)
	if lvl >= 2:
		# tools on a board over the bench
		for sx in (-1, 1):
			beam(b, (sx * 0.50, 0.60 * k, top), (sx * 0.50, 0.60 * k, top + 1.02), 0.055, 0.055, "timber", up=(0, 1, 0), straps=(0.96,))
		for i in range(3):
			box(b, "plank_teal", (1.00, 0.030, 0.150), (0, 0.60 * k, top + 0.62 + 0.155 * i), bevel=0.008, tint=rnd(0.85, 1.15))
		y = 0.60 * k - 0.030
		for i, x in enumerate((-0.38, -0.24, -0.08, 0.12, 0.32)):
			if i in (0, 1, 2):
				tube(b, "timber", [(x, y, top + 0.88), (x, y, top + 0.66 - 0.02 * i)], 0.012, n=5)
				box(b, "steel", (0.10 - 0.02 * i, 0.030, 0.045), (x, y, top + 0.895), bevel=0.008)
			elif i == 3:
				torus(b, "steel", 0.065, 0.014, (x, y, top + 0.83), rot=(90, 0, 0), seg=14, segr=5)
				tube(b, "steel", [(x, y, top + 0.77), (x, y, top + 0.60)], 0.014, n=5)
			else:
				poly_prism(b, "steel", [(-0.02, 0.10), (0.03, 0.10), (0.05, -0.16), (-0.05, -0.16)], 0.010, (x, y, top + 0.76), (90, 0, 0))
				box(b, "timber", (0.07, 0.030, 0.08), (x, y, top + 0.88), bevel=0.012)
	# the tin man
	part("turret", pivot=(0, -0.04, top))
	t = "turret"
	n0 = len(P(t).chunks)
	s = [0.92, 1.02, 1.12][lvl - 1]
	turntable(t, 0.30)
	lathe(t, "brass_old", [(0.0, 0.07), (0.17, 0.07), (0.19, 0.10), (0.12, 0.15), (0.075, 0.20), (0.070, 0.30), (0.0, 0.30)], (0, 0, 0), n=20)
	# body like a boiler
	lathe(t, "copper", [(0.0, 0.29), (0.10, 0.29), (0.165, 0.34), (0.195, 0.44), (0.200, 0.58), (0.175, 0.68), (0.105, 0.735), (0.0, 0.745)], (0, 0, 0), n=26)
	for z_ in (0.39, 0.635):
		torus(t, "brass", 0.190, 0.014, (0, 0, z_), seg=26, segr=5)
	for i in range(12):
		sphere(t, "brass_old", 0.011, around(0.202, i * math.pi / 6, 0.42), seg=5, rings=4)
	# a lit grille for a heart, an apron
	box(t, "window", (0.13, 0.02, 0.10), (0, -0.190, 0.545), bevel=0.004)
	for i in range(4):
		box(t, "brass", (0.012, 0.030, 0.115), (-0.054 + 0.036 * i, -0.196, 0.545), bevel=0.003)
	for z_ in (0.49, 0.60):
		box(t, "brass", (0.155, 0.032, 0.014), (0, -0.196, z_), bevel=0.003)
	slab(t, "leather", [V(0, -0.215, 0.475), V(0, -0.222, 0.38), V(0, -0.205, 0.26)], (0, -1, 0.1), [0.20, 0.25, 0.24], 0.014, 0.0)
	# head: a lantern with spectacles, and the Keeper's old cap
	h = V(0, -0.01, 0.76)
	cyl(t, "brass_old", 0.055, 0.06, h - V(0, 0, 0.03), n=12)
	lathe(t, "copper", [(0.0, 0.02), (0.105, 0.025), (0.128, 0.07), (0.130, 0.16), (0.110, 0.215), (0.0, 0.235)], h, n=22)
	for sx in (-1, 1):
		e = h + V(sx * 0.055, -0.118, 0.125)
		torus(t, "brass", 0.042, 0.011, e, rot=(90, 0, 0), seg=16, segr=5)
		sphere(t, "glass", 0.036, e + V(0, 0.006, 0), scale=(1, 0.5, 1), seg=12, rings=8)
	tube(t, "brass", [h + V(-0.016, -0.128, 0.13), h + V(0.016, -0.128, 0.13)], 0.008, n=4)
	slab(t, "brass_old", [h + V(-0.045, -0.126, 0.062), h + V(0, -0.136, 0.054), h + V(0.045, -0.126, 0.062)], (0, -1, 0), 0.014, 0.010, 0.0)
	lathe(t, "cap_cloth", [(0.128, 0.0), (0.136, 0.025), (0.160, 0.065), (0.130, 0.095), (0.0, 0.110)], h + V(0, 0.005, 0.175), n=22)
	slab(t, "band", [h + V(-0.10, -0.115, 0.190), h + V(0, -0.195, 0.178), h + V(0.10, -0.115, 0.190)], (0, -0.25, 1), [0.03, 0.085, 0.03], 0.014, 0.0)
	torus(t, "brass", 0.132, 0.008, h + V(0, 0.005, 0.190), seg=22, segr=4)
	if lvl == 3:
		tube(t, "brass", [h + V(0.07, 0.05, 0.26), h + V(0.07, 0.05, 0.36)], 0.012, n=6)
		sphere(t, "glass", 0.030, h + V(0.07, 0.05, 0.385), seg=9, rings=7)
	shift(t, n0, (0, -0.04, top), (0, 0, 0), s)
	# arms: a hammer in one hand, a bucket or a second hammer in the other
	for sx, nm in ((-1, "armL"), (1, "armR")):
		part(nm, t, (sx * 0.205 * s, -0.04, top + 0.62 * s))
		n1 = len(P(nm).chunks)
		sh = V(sx * 0.205, 0, 0.62)
		el = V(sx * 0.350, -0.08, 0.50)
		ha = V(sx * 0.310, -0.27, 0.60)
		sphere(nm, "brass", 0.056, sh, seg=11, rings=8)
		tube(nm, "copper_old", [sh, el], [0.034, 0.030], n=8)
		sphere(nm, "brass_old", 0.042, el, seg=10, rings=7)
		tube(nm, "copper", [el, ha], [0.032, 0.036], n=8)
		sphere(nm, "brass", 0.045, ha, seg=10, rings=7)
		if sx > 0 or lvl == 3:
			tube(nm, "timber", [ha + V(0, 0.03, -0.07), ha + V(0, -0.02, 0.20)], 0.016, n=6)
			box(nm, "steel", (0.065, 0.165, 0.075), ha + V(0, -0.03, 0.225), (8, 0, 0), bevel=0.014)
			box(nm, "brass", (0.072, 0.030, 0.082), ha + V(0, -0.03, 0.225), (8, 0, 0), bevel=0.006)
		else:
			c = ha - V(0, 0, 0.21)
			lathe(nm, "teal", [(0.0, 0.0), (0.060, 0.0), (0.082, 0.12), (0.072, 0.12), (0.066, 0.095), (0.0, 0.095)], c, n=14)
			lathe(nm, "tidewater", [(0.0, 0.098), (0.068, 0.097)], c, n=14)
			tube(nm, "brass_old", [c + V(math.cos(math.pi * j / 6) * 0.078, 0, 0.115 + 0.095 * math.sin(math.pi * j / 6)) for j in range(7)], 0.007, n=5)
		shift(nm, n1, (0, -0.04, top), (0, 0, 0), s)
	marker("muzzle", V(0.31 * s, -0.33 * s, top + 0.80 * s), t)
	build_objects()
	def bang(ph):
		return (None, (-58 * abs(S(ph * 1.5, 1.0)), 0, 0), None)
	def other(ph):
		return (None, (-34 * abs(S(ph * 1.5, 1.0, 0.16)), 0, 0), None)
	anims({"fire": (30, {"armR": bang, "armL": other}), "idle": (70, {"armR": lambda ph: (None, (S(ph, 6.0), 0, 0), None), "armL": lambda ph: (None, (S(ph, 5.0, 0.4), 0, 0), None)})}, n=20)
	export("fixer_%d" % lvl)


# ------------------------------------------------------------------ Storm Rod
def rod(lvl):
	"""a mast of copper and glass that brings the weather down where it is wanted"""
	reset(870 + lvl)
	part("base")
	b = "base"
	k = [0.88, 0.93, 0.98][lvl - 1]
	top = plinth(0.84 * k, 0.66 * k, [0.36, 0.46, 0.58][lvl - 1])
	dressing(lvl, 0.84 * k, top, 4)
	arch_window(b, (0, -0.880 * k, 0.05), 0.20, 0.30, 0.0)
	# jars it is kept in
	n = [3, 4, 6][lvl - 1]
	for i in range(n):
		a = -math.pi / 2 + (i - (n - 1) / 2) * (2 * math.pi / (n + (1.6 if lvl < 3 else 0)))
		c = around(0.46 * k, a, top)
		lathe(b, "lens", [(0.0, 0.02), (0.082, 0.02), (0.088, 0.05), (0.088, 0.20), (0.050, 0.245), (0.042, 0.28)], c, n=16)
		lathe(b, "copper", [(0.0, 0.0), (0.095, 0.0), (0.095, 0.10), (0.090, 0.11)], c, n=16)
		cyl(b, "timber", 0.048, 0.035, c + V(0, 0, 0.27), n=12)
		sphere(b, "brass", 0.032, c + V(0, 0, 0.335), seg=9, rings=7)
		tube(b, "copper", [c + V(0, 0, 0.33), c * 0.72 + V(0, 0, top * 0.28 + 0.40), V(c.x * 0.30, c.y * 0.30, top + 0.36)], 0.011, n=5)
	for sx in ((-1,) if lvl == 1 else (-1, 1)):
		foot_lantern(b, around(0.60 * k, -math.pi / 2 + sx * 1.18, top), 0.90)
	# the mast: glass insulators threaded on copper, four stays with brass turnbuckles
	H = [1.55, 1.85, 2.15][lvl - 1]
	lathe(b, "bronze", [(0.24, 0.0), (0.25, 0.04), (0.15, 0.10), (0.11, 0.24), (0.085, 0.30)], (0, 0, top), n=20)
	tube(b, "copper", [(0, 0, top + 0.05), (0, 0, top + H)], [0.055, 0.030], n=10)
	for i in range([4, 5, 6][lvl - 1]):
		z = top + 0.40 + i * (0.155 if lvl < 3 else 0.150)
		w = 0.150 - 0.012 * i
		lathe(b, "teal" if i % 2 else "cream", [(0.045, -0.05), (w * 0.75, -0.045), (w, -0.010), (w * 0.92, 0.012), (w * 0.55, 0.030), (0.045, 0.055)], (0, 0, z), n=20)
	# coils wound round it above
	zc = top + H * 0.70
	turns = [5, 7, 9][lvl - 1]
	tube(b, "copper", [around(0.105 + 0.010 * math.sin(i * 0.4), i * math.pi / 6, zc - 0.02 + i * 0.0052) for i in range(turns * 12 + 1)], 0.014, n=5)
	for z in (zc - 0.045, zc + turns * 0.0624 + 0.005):
		cyl(b, "timber", 0.130, 0.030, (0, 0, z), n=16)
		torus(b, "brass", 0.130, 0.010, (0, 0, z + 0.015), seg=18, segr=4)
	zt = top + H
	R = [0.150, 0.180, 0.215][lvl - 1]
	sphere(b, "brass", R, (0, 0, zt + R * 0.8), seg=22, rings=14)
	torus(b, "copper", R * 1.02, 0.018, (0, 0, zt + R * 0.8), seg=24, segr=6)
	for i in range(3 + lvl):
		a = i * 2 * math.pi / (3 + lvl) + 0.3
		o = around(1, a, 0)
		pts = [V(0, 0, zt + R * 0.8) + o * R * 0.9, V(0, 0, zt + R * 0.95) + o * R * 1.55, V(0, 0, zt + R * 1.6) + o * R * 2.0]
		tube(b, "brass_old", pts, [0.020, 0.015, 0.004], n=6)
	tube(b, "brass", [(0, 0, zt + R * 1.7), (0, 0, zt + R * 1.7 + 0.30)], [0.022, 0.003], n=7)
	for i in range(4):
		a = i * math.pi / 2 + math.pi / 4
		o = around(1, a, 0)
		q = o * 0.60 * k + V(0, 0, top)
		cyl(b, "brass_old", 0.030, 0.07, q, n=8)
		p1 = V(0, 0, top + H * 0.66) + o * 0.04
		rope(b, [q + V(0, 0, 0.07), q.lerp(p1, 0.18) + V(0, 0, 0.05)], 0.012)
		tube(b, "brass", [q.lerp(p1, 0.18) + V(0, 0, 0.05), q.lerp(p1, 0.26) + V(0, 0, 0.045)], 0.020, n=6)
		rope(b, [q.lerp(p1, 0.26) + V(0, 0, 0.045), p1], 0.010)
	if lvl >= 2:
		# a weathercock's cross arms lower down, with glass on their ends
		z = top + H * 0.60
		for i in range(4):
			o = around(1, i * math.pi / 2, 0)
			tube(b, "brass", [V(0, 0, z) + o * 0.05, V(0, 0, z + 0.02) + o * 0.30], 0.014, n=6)
			sphere(b, "sea_glass_mid" if lvl == 3 else "glass", 0.040, V(0, 0, z + 0.03) + o * 0.32, seg=10, rings=7)
	if lvl == 3:
		cloth_banner(b, V(0.0, -0.70 * k, top + 0.02), (1, 0, 0), 0.0001, 0.0001) if False else None
		for sx in (-1, 1):
			a = -math.pi / 2 + sx * 0.80
			arch_window(b, around(0.880 * k, a, 0.07), 0.15, 0.28, sx * 0.80)
	part("spin", "base", (0, 0, zt + R * 0.8))
	torus("spin", "brass", R * 1.45, 0.014, (0, 0, zt + R * 0.8), rot=(24, 0, 0), seg=30, segr=5)
	if lvl == 3:
		torus("spin", "brass", R * 1.70, 0.012, (0, 0, zt + R * 0.8), rot=(-30, 12, 0), seg=32, segr=5)
	marker("muzzle", (0, 0, zt + R * 1.2), "base")
	build_objects()
	anims({"fire": (14, {"spin": lambda ph: (None, (0, 0, 360 * ph), (1 + 0.25 * math.sin(math.pi * ph),) * 3)}), "idle": (120, {"spin": lambda ph: (None, (0, 0, 360 * ph), None)})}, n=16)
	export("rod_%d" % lvl)


# ------------------------------------------------------------------ Fighting Kites
def diamond(p, c, u, v, s, mats, cross="timber"):
	"""a diamond kite lying in the plane of u (across) and v (up): four panels of two colours, sticks behind"""
	c, u, v = V(c), V(u).normalized(), V(v).normalized()
	n = u.cross(v).normalized()
	T_, B_, L_, R_ = c + v * 0.42 * s, c - v * 0.62 * s, c - u * 0.40 * s, c + u * 0.40 * s
	for (a, b), m in zip(((T_, L_), (T_, R_), (B_, L_), (B_, R_)), (mats[0], mats[1], mats[1], mats[0])):
		bm = bmesh.new()
		vs = [c + n * 0.035 * s, a, b]
		f = bm.faces.new([bm.verts.new(q) for q in vs])
		g = bm.faces.new([bm.verts.new(q - n * 0.006) for q in reversed(vs)])
		kit._put(p, bm, m, (0, 0, 0), (0, 0, 0), rnd(0.9, 1.12), False)
	tube(p, cross, [T_ - n * 0.012 * s, B_ - n * 0.012 * s], 0.014 * s, n=5)
	tube(p, cross, [L_ - n * 0.012 * s, c + n * 0.012 * s, R_ - n * 0.012 * s], 0.012 * s, n=5)
	for a, b in ((T_, L_), (L_, B_), (B_, R_), (R_, T_)):
		tube(p, "cream", [a, b], 0.009 * s, n=4)
	return B_, n


def kites(lvl):
	"""a windy platform with reels of line on it, and kites that have been taught to bite"""
	reset(900 + lvl)
	part("base")
	b = "base"
	k = [0.90, 0.95, 1.0][lvl - 1]
	hs = [0.20, 0.26, 0.34][lvl - 1]
	top = plinth(0.80 * k, 0.72 * k, hs)
	dressing(lvl, 0.80 * k, top, 5)
	H = [0.62, 0.74, 0.88][lvl - 1]
	# a frame on four splayed legs, crossed with braces
	N = 4
	R0, R1 = 0.58 * k, 0.44 * k
	for i in range(N):
		a = i * math.pi / 2 + math.pi / 4
		beam(b, around(R0, a, top - 0.03), around(R1, a, top + H), 0.085, 0.085, "timber", up=(math.cos(a), math.sin(a), 0.2), straps=(0.06, 0.94))
		a1 = a + math.pi / 2
		beam(b, around(R0 * 0.97, a, top + 0.06), around(R1 * 1.03, a1, top + H * 0.92), 0.040, 0.055, "timber_dark", up=(math.cos(a + 0.78), math.sin(a + 0.78), 0))
		beam(b, around(R0 * 0.97, a1, top + 0.06), around(R1 * 1.03, a, top + H * 0.92), 0.040, 0.055, "timber_dark", up=(math.cos(a + 0.78), math.sin(a + 0.78), 0))
	z = deck(b, 0.66 * k, top + H, 8, 0.08)
	rail(b, 0.63 * k, z, 8, 0.20, 2, 0.026, 0.013, gap=(lambda i: i == 5))
	# a ladder up the front
	for sx in (-1, 1):
		beam(b, (sx * 0.095, -0.86 * k, top * 0.7), (sx * 0.085, -0.60 * k, z + 0.10), 0.035, 0.045, "timber", up=(1, 0, 0))
	for i in range(5 + lvl):
		q = V(0, -0.86 * k, top * 0.7).lerp(V(0, -0.60 * k, z + 0.06), (i + 0.7) / (5.4 + lvl))
		tube(b, "timber_dark", [q - V(0.09, 0, 0), q + V(0.09, 0, 0)], 0.014, n=5)
	# kites waiting under the deck and against the rail
	CO = [("sail_amber", "cream"), ("teal_cloth", "cream"), ("petal_red", "sail_amber"), ("teal_cloth", "sail_amber")]
	for i in range(1 + lvl):
		a = [0.0, math.pi, -0.75, math.pi + 0.75][i]
		o = around(1, a, 0)
		diamond(b, o * (0.67 * k if i < 2 else 0.61 * k) + V(0, 0, top + H * 0.62), V(-o.y, o.x, 0), (o * -0.14 + V(0, 0, 1)), 0.46, CO[i])
	# the reels: a drum of line for every kite that is up
	reels = lvl + 1
	for i in range(reels):
		a = -math.pi / 2 + (i - (reels - 1) / 2) * 0.95 + (math.pi if False else 0)
		c = around(0.36 * k, a, z)
		for sx in (-1, 1):
			t_ = V(-math.sin(a), math.cos(a), 0) * sx * 0.085
			beam(b, c + t_, c + t_ + V(0, 0, 0.20), 0.028, 0.055, "timber", up=(math.cos(a), math.sin(a), 0))
		ax = V(-math.sin(a), math.cos(a), 0)
		cyl(b, "rope", 0.058, 0.13, c + V(0, 0, 0.19) - ax * 0.065, rot=rot_to(ax), n=12)
		for sg in (-1, 1):
			cyl(b, "brass", 0.090, 0.014, c + V(0, 0, 0.19) + ax * (0.066 * sg - 0.007), rot=rot_to(ax), n=16)
		tube(b, "iron", [c + V(0, 0, 0.19) + ax * 0.08, c + V(0, 0, 0.19) + ax * 0.12, c + V(0, 0, 0.27) + ax * 0.12, c + V(0, 0, 0.27) + ax * 0.17], 0.010, n=5)
	# a pole with a windsock, and the ring the lines run through
	P0 = V(0, 0.20 * k, z)
	hp = [0.78, 0.92, 1.08][lvl - 1]
	tube(b, "timber", [P0, P0 + V(0, 0, hp)], [0.040, 0.028], n=8)
	sphere(b, "brass", 0.050, P0 + V(0, 0, hp + 0.03), seg=10, rings=8)
	torus(b, "brass", 0.115, 0.016, P0 + V(0, -0.12, hp * 0.86), seg=20, segr=6)
	tube(b, "brass_old", [P0 + V(0, 0, hp * 0.86), P0 + V(0, -0.02, hp * 0.86)], 0.020, n=6)
	part("sock", "base", tuple(P0 + V(0, 0, hp * 0.98)))
	q = P0 + V(0.03, 0, hp * 0.98)
	for i in range(4):
		x0, x1 = 0.05 + i * 0.11, 0.05 + (i + 1) * 0.11
		r0, r1 = 0.075 - 0.011 * i, 0.075 - 0.011 * (i + 1)
		lathe("sock", ["float_red", "cream"][i % 2], [(r0, x0), (r1, x1), (r1 - 0.008, x1), (r0 - 0.008, x0)], q + V(0, 0, -0.03), n=14, rot=(0, 98, 0))
	torus("sock", "brass", 0.077, 0.008, q + V(0.05, 0, -0.036), rot=(0, 98, 0), seg=16, segr=4)
	for sx in ((-1,) if lvl == 1 else (-1, 1)):
		foot_lantern(b, around(0.62 * k, -math.pi / 2 + sx * 0.80, top), 0.90)
	if lvl == 3:
		cloth_banner(b, around(0.68 * k, -math.pi / 2 + 0.0, z - 0.02) + V(0.30, 0.05, 0), (1, 0.42, 0), 0.24, 0.24)
		cloth_banner(b, around(0.68 * k, -math.pi / 2 + 0.0, z - 0.02) + V(-0.30, 0.05, 0), (1, -0.42, 0), 0.24, 0.24)
	marker("muzzle", tuple(P0 + V(0, -0.12, hp * 0.88)), "base")
	build_objects()
	anims({"idle": (70, {"sock": lambda ph: (None, (0, S(ph, 5.0), S(ph, 26.0, 0.2)), None)})}, n=16)
	export("kites_%d" % lvl)


# ------------------------------------------------------------------ Foghorn
def foghorn(lvl):
	"""a brass throat wide enough to stand up in, and the lungs of a small ship behind it"""
	reset(910 + lvl)
	part("base")
	b = "base"
	k = [0.90, 0.95, 1.0][lvl - 1]
	top = plinth(0.86 * k, 0.76 * k, [0.26, 0.36, 0.46][lvl - 1])
	dressing(lvl, 0.86 * k, top, 6)
	if lvl == 3:
		for sx in (-1, 1):
			arch_window(b, around(0.900 * k, -math.pi / 2 + sx * 0.62, 0.06), 0.16, 0.28, sx * 0.62)
		cloth_banner(b, V(0, -0.945 * k, top - 0.02), (1, 0, 0), 0.30, 0.30)
	else:
		ring_pull(b, V(0, -0.905 * k, top - 0.16), 0.070)
	for sx in ((-1,) if lvl == 1 else (-1, 1)):
		foot_lantern(b, around(0.64 * k, -math.pi / 2 + sx * 0.85, top), 0.95)
	part("turret", pivot=(0, 0, top))
	t = "turret"
	n0 = len(P(t).chunks)
	s = [0.88, 0.98, 1.08][lvl - 1]
	z = turntable(t, 0.54)
	for sx in (-1, 1):
		beam(t, (sx * 0.24, -0.36, z + 0.03), (sx * 0.24, 0.46, z + 0.03), 0.10, 0.10, "timber", straps=(0.08, 0.92))
		for y in (-0.22, 0.24):
			beam(t, (sx * 0.24, y, z + 0.06), (sx * 0.15, y, 0.44), 0.075, 0.075, "timber_dark", up=(0, 1, 0))
	# the tank of air, banded, with a gauge on top
	lathe(t, "enamel", [(0.0, 0.62), (0.12, 0.60), (0.205, 0.53), (0.235, 0.42), (0.235, 0.02), (0.205, -0.07), (0.0, -0.10)], (0, 0, 0.56), n=26, rot=(-90, 0, 0))
	for y in (0.04, 0.24, 0.44):
		torus(t, "brass", 0.238, 0.018, (0, y, 0.56), rot=(90, 0, 0), seg=26, segr=5)
	for i in range(10):
		sphere(t, "brass_old", 0.013, V(math.cos(i * 0.628) * 0.250, 0.24, 0.56 + math.sin(i * 0.628) * 0.250), seg=5, rings=4)
	g = V(0.07, 0.34, 0.80)
	tube(t, "brass_old", [g, g + V(0, -0.02, 0.07)], 0.020, n=6)
	cyl(t, "brass", 0.070, 0.030, g + V(0, -0.005, 0.09), rot=(62, 0, 0), n=16, bevel=0.006)
	cyl(t, "cream", 0.056, 0.008, g + V(0, -0.032, 0.104), rot=(62, 0, 0), n=16)
	tube(t, "coral", [g + V(0, -0.040, 0.108), g + V(-0.025, -0.052, 0.128)], 0.006, n=4)
	# a pump handle to fill it with
	beam(t, (-0.30, 0.30, z), (-0.30, 0.30, 0.66), 0.055, 0.055, "timber", up=(0, 1, 0), straps=(0.95,))
	tube(t, "brass", [(-0.30, 0.06, 0.74), (-0.30, 0.30, 0.68), (-0.30, 0.52, 0.56)], 0.018, n=6)
	tube(t, "timber", [(-0.36, 0.06, 0.74), (-0.24, 0.06, 0.74)], 0.022, n=7)
	tube(t, "copper", [(-0.30, 0.44, 0.60), (-0.30, 0.44, 0.40), (-0.22, 0.42, 0.40)], 0.022, n=7)
	# the horns
	def trumpet(c, w, L, mat="brass"):
		prof = []
		for i in range(15):
			u = i / 14
			r_ = 0.055 + 0.085 * u + 0.29 * max(0.0, (u - 0.45) / 0.55) ** 2.4
			prof.append((r_ * w, u * L))
		lathe(t, mat, prof + [((0.43) * w * 1.03, L + 0.012), (prof[-1][0] * 0.96, L + 0.004)] + [(r_ - 0.020 * w, y_) for r_, y_ in reversed(prof[5:])] + [(0.0, L * 0.35)], c, n=34, rot=(90, 0, 0))
		torus(t, "brass_old", prof[-1][0] * 1.01, 0.024 * w, c + V(0, -L, 0), rot=(90, 0, 0), seg=34, segr=6)
		for u in (0.12, 0.42):
			torus(t, "brass_old", (0.055 + 0.085 * u + 0.012) * w, 0.016 * w, c + V(0, -L * u, 0), rot=(90, 0, 0), seg=18, segr=5)
		cyl(t, "coal", 0.125 * w, 0.01, c + V(0, -L * 0.42, 0), n=16, rot=(90, 0, 0))
	if lvl < 3:
		trumpet(V(0, 0.04, 0.60), [1.0, 1.10][lvl - 1], 0.86)
		if lvl == 2:
			trumpet(V(0.0, 0.10, 0.94), 0.56, 0.66, "copper")
			tube(t, "copper", [(0.0, 0.10, 0.94), (0, 0.24, 0.94), (0, 0.30, 0.82)], 0.040, n=9)
	else:
		trumpet(V(0, 0.04, 0.60), 1.16, 0.90)
		for sx in (-1, 1):
			trumpet(V(sx * 0.21, 0.10, 0.98), 0.60, 0.70, "copper")
			tube(t, "copper", [(sx * 0.21, 0.10, 0.98), (sx * 0.20, 0.26, 0.98), (sx * 0.12, 0.32, 0.82)], 0.042, n=9)
		beam(t, (-0.26, -0.06, 0.86), (0.26, -0.06, 0.86), 0.05, 0.05, "timber", up=(0, 1, 0))
		pennant(t, V(0, 0.36, 0.98), 0.14, 0.30, "teal_cloth", 0.02, False)
		tube(t, "timber", [(0, 0.38, 0.78), (0, 0.38, 1.02)], 0.020, n=6)
	beam(t, (-0.17, -0.22, 0.44), (0.17, -0.22, 0.44), 0.07, 0.07, "timber")
	for bm, _, _ in P(t).chunks[n0:]:
		pass
	shift(t, n0, (0, 0, top), (0, 0, 0), s)
	marker("muzzle", V(0, -0.84 * s, top + 0.62 * s), t)
	# the bellows on its side, which go in when it sounds
	part("lung", t, (0.31 * s, 0.22 * s, top + 0.20 * s))
	q = "lung"
	n1 = len(P(q).chunks)
	for i in range(6):
		z_ = 0.17 + i * 0.062
		lathe(q, "leather", [(0.10, -0.031), (0.135, 0.0), (0.10, 0.031)], (0.34, 0.22, z_), n=14, tint=rnd(0.9, 1.15))
	for z_ in (0.13, 0.52):
		cyl(q, "timber", 0.135, 0.030, (0.34, 0.22, z_ - 0.015), n=14)
	sphere(q, "brass", 0.030, (0.34, 0.22, 0.56), seg=8, rings=6)
	shift(q, n1, (0, 0, top), (0, 0, 0), s)
	build_objects()
	def squeeze(ph):
		u = 0.35 + 0.65 * (1 - math.sin(math.pi * min(1.0, ph * 1.25)) ** 0.6) if ph < 0.8 else 1.0
		return (None, None, (1, 1, u))
	anims({"fire": (34, {"lung": squeeze}), "idle": (90, {"lung": lambda ph: (None, None, (1, 1, 0.93 + 0.07 * C(ph)))})}, n=18)
	export("horn_%d" % lvl)


# ------------------------------------------------------------------ Ice House
def ice_lump(p, c, s=0.16, rot=(0, 0, 0)):
	"""a sawn block of clear northern ice"""
	box(p, "sea_glass_mid", (s, s * 0.86, s * 0.80), c, rot, bevel=s * 0.12)
	n = V(0, 0, 1)
	box(p, "sea_glass_hi", (s * 0.72, s * 0.60, 0.006), V(c) + Euler([math.radians(q) for q in rot]).to_matrix() @ V(0, 0, s * 0.402), rot, bevel=0)


def ice_house(lvl):
	"""a round stone larder of northern ice, and a hopper that throws it"""
	reset(920 + lvl)
	part("base")
	b = "base"
	k = [0.90, 0.95, 1.0][lvl - 1]
	h = [0.46, 0.56, 0.66][lvl - 1]
	# the house: pale blocks going up into half a dome
	stone_ring(b, 0.88 * k, 0, h * 0.55, "stone", r1=0.82 * k, row=0.17, blen=0.36, depth=0.26, jitter=0.02, bevel=0.035, top_cap=True)
	stone_ring(b, 0.82 * k, h * 0.55, h, "stone_pale", r1=0.66 * k, row=0.15, blen=0.32, depth=0.26, jitter=0.015, bevel=0.030, top_cap=True)
	cyl(b, "mortar", 0.64 * k, 0.03, (0, 0, h - 0.03), n=22)
	cyl(b, "stone_dark", 0.60 * k, 0.04, (0, 0, h - 0.005), n=22, smooth=False)
	top = h + 0.03
	# the door is open, and it is blue inside
	c = V(0, -0.900 * k, 0.0)
	dw, dh = 0.32, h * 0.78
	box(b, "sea_glass", (dw, 0.03, dh * 0.70), c + V(0, 0.035, dh * 0.35), bevel=0.005)
	cyl(b, "sea_glass", dw / 2, 0.03, c + V(0, 0.05, dh * 0.70), rot=(90, 0, 0), n=18)
	for i in range(3):
		ice_lump(b, c + V(-0.09 + 0.09 * i, 0.0, 0.065 + 0.0 * i), 0.10, (0, 0, rnd(-10, 10)))
	ice_lump(b, c + V(-0.03, 0.0, 0.150), 0.10, (0, 0, 8))
	for sx in (-1, 1):
		for i in range(3):
			box(b, "stone_pale", (0.085, 0.11, dh * 0.245), c + V(sx * (dw / 2 + 0.030), 0.0, dh * (0.115 + 0.25 * i)), bevel=0.016)
	for i in range(7):
		a = math.pi * (i + 0.5) / 7
		box(b, "stone_pale", (0.090, 0.12, 0.085), c + V(math.cos(a) * (dw / 2 + 0.030), 0.0, dh * 0.70 + math.sin(a) * (dw / 2 + 0.030)), (0, 90 - math.degrees(a), 0), bevel=0.016)
	# icicles and rime along the shoulder of it
	for i in range(8 + 5 * lvl):
		a = i * 2 * math.pi / (8 + 5 * lvl) + rnd(-0.1, 0.1)
		if abs(math.sin(a) + 1) < 0.10:
			continue
		q = around(0.850 * k, a, h * 0.56)
		L = rnd(0.08, 0.19)
		cone(b, "sea_glass_hi" if i % 3 else "sea_glass_mid", 0.026, L, q, n=6, rot=(180, 0, 0), smooth=False)
	for i in range(3 + 2 * lvl):
		a = i * 2.4 + 0.4
		cluster(b, around(0.76 * k, a, h * 0.60 if i % 2 else 0.02) if abs(math.sin(a) + 1) > 0.15 else around(0.76 * k, a + 0.8, h * 0.60), around(1, a, 0.9), rnd(0.16, 0.24) + 0.02 * lvl, 4, 0.6, CLEAR, 0.17, core=False)
	for sx in ((1,) if lvl == 1 else (-1, 1)):
		a = -math.pi / 2 + sx * 0.60
		hang(b, around(0.86 * k, a, h * 0.72), around(1, a, 0), 0.13, 0.85, 0.05)
	part("turret", pivot=(0, 0, top))
	t = "turret"
	n0 = len(P(t).chunks)
	s = [0.90, 1.0, 1.10][lvl - 1]
	z = turntable(t, 0.40)
	for sx in (-1, 1):
		beam(t, (sx * 0.18, 0.26, z), (sx * 0.16, 0.10, 0.46), 0.07, 0.07, "timber", up=(1, 0, 0), straps=(0.9,))
		beam(t, (sx * 0.18, -0.20, z), (sx * 0.16, 0.02, 0.46), 0.07, 0.07, "timber", up=(1, 0, 0), straps=(0.9,))
	# a wide brass-bound chute, a hopper over it, and a paddle wheel that does the throwing
	n2 = len(P(t).chunks)
	lathe(t, "steel", [(0.170, 0.30), (0.150, 0.0), (0.135, -0.30), (0.150, -0.44), (0.132, -0.44), (0.115, -0.28), (0.0, -0.20)], (0, 0, 0), n=22, rot=(-90, 0, 0))
	for y, r_ in ((0.28, 0.172), (0.0, 0.156), (-0.30, 0.142), (-0.43, 0.154)):
		torus(t, "brass", r_, 0.016, (0, y, 0), rot=(90, 0, 0), seg=22, segr=5)
	sphere(t, "sea_glass_core", 0.105, (0, -0.30, 0), seg=12, rings=8)
	for i in range(9):
		a = i * 0.698
		cone(t, "sea_glass_hi", 0.016, rnd(0.07, 0.13), V(math.cos(a) * 0.150, -0.43, math.sin(a) * 0.150), n=5, rot=(105, 0, 0), smooth=False)
	shift(t, n2, (0, 0.02, 0.50), (-14, 0, 0))
	hopz = 0.66
	for i in range(4):
		a = i * math.pi / 2
		o = around(1, a, 0)
		u = V(-o.y, o.x, 0)
		slab(t, "timber" if i % 2 else "wood", [V(0, 0.16, hopz) + o * 0.10, V(0, 0.16, hopz + 0.24) + o * 0.225], (o.x, o.y, 0.55), [0.21, 0.46], 0.026, 0.0, rnd(0.9, 1.1))
	for zz, w in ((hopz + 0.235, 0.230),):
		for i in range(4):
			a = i * math.pi / 2
			o, u = around(1, a, 0), V(-math.sin(a), math.cos(a), 0)
			beam(t, V(0, 0.16, zz) + o * w - u * w, V(0, 0.16, zz) + o * w + u * w, 0.032, 0.040, "brass_old")
	for i, (x, y, dz, r_) in enumerate([(-0.09, 0.08, 0.20, 12), (0.09, 0.22, 0.20, -20), (0.08, 0.05, 0.22, 40), (-0.08, 0.24, 0.22, 65), (0.0, 0.15, 0.31, 28), (0.02, 0.16, 0.41, 8)][: 3 + lvl]):
		ice_lump(t, V(x, y, hopz + dz), 0.155, (rnd(-12, 12), rnd(-12, 12), r_))
	gear(t, (0.215, 0.05, 0.50), 0.11 + 0.012 * lvl, 0.035, 12 + lvl, "brass", (0, 90, 0), 5)
	if lvl >= 2:
		tube(t, "iron", [(0.23, 0.05, 0.50), (0.29, 0.05, 0.50), (0.29, 0.13, 0.42), (0.35, 0.13, 0.42)], 0.013, n=5)
	if lvl == 3:
		for sx in (-1, 1):
			crystal(t, (sx * 0.20, 0.30, z), (sx * 0.35, 0.15, 1), 0.44, 0.062, CLEAR, core=False)
		pennant(t, V(-0.235, 0.16, hopz + 0.18), 0.12, 0.26, "teal_cloth", 0.02, False)
	shift(t, n0, (0, 0, top), (0, 0, 0), s)
	marker("muzzle", V(0, -0.44 * s, top + 0.61 * s), t)
	export("ice_%d" % lvl)


# ------------------------------------------------------------------ Crystal Lance
def lance(lvl):
	"""the longest crystal anybody has carried down from the north, in a brass cradle, looking for something to go through"""
	reset(930 + lvl)
	part("base")
	b = "base"
	k = [0.88, 0.94, 1.0][lvl - 1]
	top = plinth(0.86 * k, 0.70 * k, [0.34, 0.44, 0.56][lvl - 1])
	dressing(lvl, 0.86 * k, top, 7)
	# an inlaid compass on its floor
	lathe(b, "enamel", [(0.0, 0.012), (0.60 * k, 0.012), (0.60 * k, 0.0)], (0, 0, top - 0.004), n=30)
	torus(b, "brass", 0.58 * k, 0.014, (0, 0, top + 0.008), seg=32, segr=4)
	for i in range(8):
		a = i * math.pi / 4
		slab(b, "brass", [around(0.24, a, top + 0.012), around((0.55 if i % 2 == 0 else 0.44) * k, a, top + 0.012)], (0, 0, 1), [0.085, 0.010], 0.010, 0.0)
	for i in range(2 + lvl):
		a = -math.pi / 2 + (i - (1 + lvl) / 2) * (0.95 if lvl > 1 else 1.2) + math.pi
		cluster(b, around(0.80 * k, a, 0.02), around(1, a, 1.0), 0.26 + 0.05 * lvl, 5, 0.55, CLEAR, 0.17, core=False)
	if lvl == 3:
		arch_window(b, (0, -0.905 * k, 0.06), 0.20, 0.32, 0.0)
	for sx in ((-1,) if lvl == 1 else (-1, 1)):
		foot_lantern(b, around(0.64 * k, -math.pi / 2 + sx * 0.75, top), 0.90)
	part("turret", pivot=(0, 0, top))
	t = "turret"
	n0 = len(P(t).chunks)
	s = [0.88, 1.0, 1.12][lvl - 1]
	lathe(t, "bronze", [(0.0, 0.0), (0.30, 0.0), (0.31, 0.04), (0.20, 0.09), (0.13, 0.18), (0.12, 0.26), (0.17, 0.32), (0.0, 0.33)], (0, 0, 0.0), n=24)
	# a fork that holds the cradle
	for sx in (-1, 1):
		pts = bez(V(sx * 0.06, 0, 0.28), V(sx * 0.32, 0, 0.32), V(sx * 0.27, 0, 0.66), 7)
		slab(t, "brass", pts, [(sx, 0, -0.6 + 0.2 * i) for i in range(8)], [0.13, 0.125, 0.12, 0.11, 0.10, 0.095, 0.09, 0.085], 0.045, 0.0)
		cyl(t, "brass_old", 0.062, 0.06, (sx * 0.27 - 0.03, 0, 0.66), rot=(0, 90, 0), n=14, bevel=0.008)
	n2 = len(P(t).chunks)
	# the cradle: rings round the crystal, joined by three long rods
	L = [0.92, 1.06, 1.22][lvl - 1]
	rings = [(0.44, 0.200), (0.10, 0.215), (-0.24, 0.180), (-0.50, 0.135)]
	for y, r_ in rings:
		torus(t, "brass", r_, 0.026, (0, y, 0), rot=(90, 0, 0), seg=26, segr=6)
		for i in range(3):
			a = i * 2.0944 + math.pi / 2
			tube(t, "brass_old", [V(math.cos(a) * r_, y, math.sin(a) * r_), V(math.cos(a) * 0.085, y - 0.02, math.sin(a) * 0.085)], 0.013, n=5)
	for i in range(3):
		a = i * 2.0944 + math.pi / 2 + 1.047
		tube(t, "brass", [V(math.cos(a) * r_, y, math.sin(a) * r_) for y, r_ in rings], 0.016, n=6)
	crystal(t, (0, 0.34, 0), (0, -1, 0), L * 1.02, 0.108, CLEAR, core=False, seed=0.4)
	crystal(t, (0, 0.30, 0), (0, 1, 0), 0.30, 0.108, CLEAR, core=False, seed=0.4)
	# the lamp at the back of it, that everything starts from
	lathe(t, "brass", [(0.0, 0.34), (0.10, 0.33), (0.185, 0.27), (0.205, 0.16), (0.200, 0.02)], (0, 0.44, 0), n=24, rot=(-90, 0, 0))
	torus(t, "brass_old", 0.205, 0.018, (0, 0.52, 0), rot=(90, 0, 0), seg=24, segr=5)
	cyl(t, "lens_hot", 0.185, 0.012, (0, 0.455, 0), rot=(90, 0, 0), n=22)
	for i in range(6):
		a = i * math.pi / 3 + 0.3
		sphere(t, "glass", 0.026, V(math.cos(a) * 0.200, 0.60, math.sin(a) * 0.200), seg=8, rings=6)
	if lvl >= 2:
		# finer crystals set round it like teeth
		for i in range(3 * (lvl - 1)):
			a = i * 2 * math.pi / (3 * (lvl - 1)) + math.pi / 2
			o = V(math.cos(a), 0, math.sin(a))
			crystal(t, o * 0.235 + V(0, 0.12, 0), o * 0.22 + V(0, -1, 0), 0.42, 0.034, CLEAR, core=False)
	if lvl == 3:
		for sx in (-1, 1):
			slab(t, "brass", bez(V(sx * 0.19, 0.56, 0.04), V(sx * 0.42, 0.70, 0.16), V(sx * 0.40, 0.92, 0.34), 6), (sx * 0.2, -0.3, 1), [0.10, 0.13, 0.13, 0.11, 0.08, 0.05, 0.015], 0.020, 0.0)
	tube(t, "brass_old", [(0.0, 0.66, -0.12), (0.0, 0.80, -0.20), (0.0, 0.86, -0.20)], 0.020, n=6)
	sphere(t, "timber", 0.045, (0, 0.88, -0.20), seg=9, rings=7)
	# a sight along the top
	tube(t, "brass", [(0, 0.40, 0.27), (0, -0.06, 0.27)], 0.026, n=8)
	for y in (0.40, 0.10):
		tube(t, "brass_old", [(0, y - 0.02, 0.19), (0, y - 0.02, 0.27)], 0.014, n=5)
	shift(t, n2, (0, -0.04, 0.68), (-9, 0, 0))
	shift(t, n0, (0, 0, top), (0, 0, 0), s)
	marker("muzzle", V(0, (-0.04 - 0.68 * (L / 0.92)) * s, top + 0.80 * s), t)
	export("lance_%d" % lvl)


# ------------------------------------------------------------------ Tin Crab Works
def tin_crab(p, c, s=1.0, yaw=0.0, legs=True):
	"""a clockwork crab of painted tin, for the shelves (the one that walks is made of parts)"""
	n0 = len(P(p).chunks)
	lathe(p, "copper", [(0.0, 0.10), (0.17, 0.10), (0.21, 0.14), (0.19, 0.20), (0.10, 0.255), (0.0, 0.27)], (0, 0, 0), n=20, scale=(1.18, 0.92, 1))
	torus(p, "brass", 0.205, 0.013, (0, 0, 0.14), seg=22, segr=5)
	lathe(p, "teal", [(0.0, 0.272), (0.075, 0.268), (0.082, 0.252), (0.0, 0.24)], (0, 0, 0), n=16)
	for sx in (-1, 1):
		tube(p, "brass_old", [(sx * 0.07, -0.15, 0.20), (sx * 0.08, -0.17, 0.28)], 0.012, n=5)
		sphere(p, "glass", 0.030, (sx * 0.08, -0.175, 0.30), seg=9, rings=7)
		if legs:
			for y in (-0.08, 0.02, 0.12):
				tube(p, "brass_old", [(sx * 0.19, y, 0.13), (sx * 0.30, y * 1.2, 0.17), (sx * 0.34, y * 1.3, 0.0)], [0.016, 0.014, 0.010], n=5)
		cl = V(sx * 0.27, -0.20, 0.15)
		tube(p, "brass_old", [(sx * 0.17, -0.10, 0.15), cl], 0.018, n=6)
		sphere(p, "copper", 0.062, cl + V(0, -0.03, 0), scale=(0.9, 1.2, 0.75), seg=11, rings=8)
		for dz, m in ((0.024, "brass"), (-0.022, "brass")):
			slab(p, m, [cl + V(0, -0.07, dz), cl + V(-sx * 0.015, -0.13, dz * 1.6), cl + V(-sx * 0.045, -0.175, dz * 0.4)], (0, 0, 1), [0.050, 0.040, 0.012], 0.018, 0.0)
	# the key
	tube(p, "brass", [(0, 0.16, 0.18), (0, 0.27, 0.20)], 0.014, n=6)
	for sx in (-1, 1):
		torus(p, "brass", 0.040, 0.012, (sx * 0.036, 0.285, 0.203), rot=(80, 0, 0), seg=12, segr=5)
	shift(p, n0, tuple(V(c)), (0, 0, yaw), s)


def tin(lvl):
	"""a toymaker's shed. The toys come out by themselves"""
	reset(940 + lvl)
	part("base")
	b = "base"
	w = [1.38, 1.44, 1.50][lvl - 1]
	h = [0.18, 0.24, 0.32][lvl - 1]
	stone_base(b, w + 0.12, w + 0.04, 0.10, "stone", (0, 0, 0), row=0.10, blen=0.34)
	stone_base(b, w, w - 0.08, h, "stone", (0, 0, 0.07), row=h / 2, blen=0.34)
	top = 0.07 + h
	box(b, "stone_dark", (w - 0.10, w - 0.18, 0.03), (0, 0, top), bevel=0.01)
	top += 0.02
	f = -(w - 0.08) / 2
	barn_patch(b, Dome((w * 0.36, f - 0.02, 0.12), (0.12, 0.06, 0.08)), (0, -0.6, 0.6), 4, 0.050, 0.4)
	# the shed: plank walls, a round-topped door with light behind it, a tiled roof
	sw, sd, sh = 1.00, 0.66, [0.52, 0.58, 0.64][lvl - 1]
	y0 = 0.10
	yf = y0 - sd / 2
	for i in range(9):
		x = -sw / 2 + (i + 0.5) * sw / 9
		if abs(x) > 0.24:
			box(b, "timber", (sw / 9 * 0.95, 0.045, sh), (x, yf, top + sh / 2), bevel=0.008, tint=rnd(0.8, 1.18))
		else:
			box(b, "timber", (sw / 9 * 0.95, 0.045, sh * 0.28), (x, yf, top + sh * 0.88), bevel=0.008, tint=rnd(0.8, 1.18))
	for sx in (-1, 1):
		for i in range(6):
			y = yf + (i + 0.5) * sd / 6
			box(b, "timber", (0.045, sd / 6 * 0.95, sh), (sx * sw / 2, y, top + sh / 2), bevel=0.008, tint=rnd(0.8, 1.18))
		for yy in (yf, yf + sd):
			beam(b, (sx * sw / 2, yy, top - 0.01), (sx * sw / 2, yy, top + sh + 0.02), 0.075, 0.075, "timber_dark", up=(0, 1, 0), straps=(0.05, 0.95))
		win = V(sx * (sw / 2 + 0.024), y0 + 0.02, top + sh * 0.56)
		box(b, "window", (0.012, 0.20, 0.19), win, bevel=0.003)
		for q in (-1, 0, 1):
			box(b, "timber_dark", (0.028, 0.018, 0.21), win + V(sx * 0.006, q * 0.10, 0), bevel=0.003)
			box(b, "timber_dark", (0.028, 0.22, 0.018), win + V(sx * 0.006, 0, q * 0.10), bevel=0.003)
	box(b, "window", (0.46, 0.02, sh * 0.72), (0, yf + 0.05, top + sh * 0.36), bevel=0.003)
	# two halves of a door, folded back, and somebody just coming out
	for sx in (-1, 1):
		for i in range(2):
			box(b, "plank_teal", (0.085, 0.030, sh * (0.60 if i else 0.52)), (sx * (0.27 + 0.085 * i), yf - 0.045 - 0.02 * (1 - i), top + sh * (0.30 if i else 0.26)), (0, 0, sx * 14), bevel=0.008, tint=rnd(0.9, 1.15))
	tin_crab(b, (0.0, yf - 0.02, top + 0.012), 0.62, -6)
	tube(b, "brass", [(-0.235, yf - 0.030, top), (-0.235, yf - 0.030, top + sh * 0.44)] + [V(-math.cos(math.pi * i / 10) * 0.235, yf - 0.030, top + sh * 0.44 + math.sin(math.pi * i / 10) * sh * 0.30) for i in range(1, 10)] + [(0.235, yf - 0.030, top + sh * 0.44), (0.235, yf - 0.030, top)], 0.022, n=7)
	# the roof
	rz = top + sh
	pk = [0.32, 0.36, 0.40][lvl - 1]
	for sg in (-1, 1):
		up = V(0, -sg * (sd / 2 + 0.10), pk).normalized()
		L_ = math.hypot(sd / 2 + 0.10, pk)
		tile_roof(b, V(-sw / 2 - 0.08, y0 + sg * (sd / 2 + 0.10), rz - 0.03), V(1, 0, 0), up, V(0, sg * pk, sd / 2 + 0.10).normalized(), sw + 0.16, L_, "roof_tile", rows=5, w=0.15, th=0.028)
	tube(b, "brass_old", [(-sw / 2 - 0.10, y0, rz + pk + 0.0), (sw / 2 + 0.10, y0, rz + pk + 0.0)], 0.030, n=7)
	for sx in (-1, 1):
		sphere(b, "brass", 0.045, (sx * (sw / 2 + 0.11), y0, rz + pk), seg=9, rings=7)
		poly_prism(b, "timber_dark", [(-sd / 2, 0), (sd / 2, 0), (0, pk - 0.03)], 0.030, (sx * sw / 2 - 0.015, y0, rz - 0.01), (90, 0, 90))
	# the ramp they come down
	n = 5
	for i in range(n):
		u = (i + 0.5) / n
		box(b, "timber", (0.42, 0.105, 0.030), (0, yf - 0.03 - u * 0.44, top + 0.02 - u * (top * 0.55)), (math.degrees(math.atan2(top * 0.55, 0.44)), 0, 0), bevel=0.007, tint=rnd(0.85, 1.15))
	for sx in (-1, 1):
		beam(b, (sx * 0.225, yf - 0.02, top + 0.015), (sx * 0.225, yf - 0.48, top * 0.45), 0.030, 0.050, "brass_old")
	# more of them waiting, one on the step and some on a shelf
	tin_crab(b, (-0.44, f + 0.17, top), 0.70, 24)
	if lvl >= 2:
		tin_crab(b, (0.45, f + 0.18, top), 0.66, -30)
		foot_lantern(b, (-0.62, f + 0.13, top), 0.90)
	foot_lantern(b, (0.62, f + 0.13, top), 0.90)
	if lvl == 3:
		tin_crab(b, (0.0, y0 - 0.06, rz + pk + 0.02), 0.62, 8)
		cloth_banner(b, V(0.36, yf - 0.026, top + sh * 0.98), (1, 0, 0), 0.20, 0.30)
		cloth_banner(b, V(-0.36, yf - 0.026, top + sh * 0.98), (1, 0, 0), 0.20, 0.30)
	# the chimney
	c = V(-0.30, y0 + 0.17, rz + pk * 0.25)
	cyl(b, "copper_old", 0.060, 0.42, c, n=12)
	torus(b, "brass", 0.064, 0.012, c + V(0, 0, 0.40), seg=14, segr=5)
	lathe(b, "copper_old", [(0.10, 0.05), (0.060, 0.11), (0.0, 0.13)], c + V(0, 0, 0.42), n=12, smooth=False)
	# the mainspring: a great key in the side of the shed, turning
	kx = sw / 2 + 0.02
	part("key", "base", (kx, y0 - 0.02, top + sh * 0.62)) if False else part("key", "base", (0, y0 - sd / 2 - 0.02, rz + 0.12))
	q = "key"
	kc = V(0, yf - 0.08, rz + 0.13)
	big_gear(q, kc + V(0, 0, 0), [0.17, 0.20, 0.235][lvl - 1], 14, 0.05) if False else None
	n1 = len(P(q).chunks)
	gear(q, kc, [0.165, 0.190, 0.220][lvl - 1], 0.045, 12 + 2 * lvl, "brass", (90, 0, 0), 6)
	cyl(q, "brass_old", 0.040, 0.12, kc + V(0, 0.04, 0), rot=(90, 0, 0), n=12)
	for sx in (-1, 1):
		torus(q, "brass", 0.058, 0.017, kc + V(sx * 0.055, -0.095, 0), rot=(90, 0, 0), seg=16, segr=6)
	gear(b, kc + V([0.265, 0.30, 0.34][lvl - 1], 0.015, -0.05), 0.10, 0.035, 10, "brass_old", (90, 0, 0), 5)
	_parts_pivot(q, kc)
	marker("muzzle", (0, yf - 0.46, top * 0.5 + 0.10), "base")
	build_objects()
	anims({"fire": (24, {"key": lambda ph: (None, (0, 360 * ease(ph), 0), None)}), "idle": (120, {"key": lambda ph: (None, (0, 360 * ph, 0), None)})}, n=16)
	export("tin_%d" % lvl)


def _parts_pivot(p, c):
	P(p).pivot = Vector(c)


# ------------------------------------------------------------------ Firefly House
def firefly(lvl):
	"""a glass house for fireflies, with moss on the floor and a door they can open themselves"""
	reset(950 + lvl)
	part("base")
	b = "base"
	k = [0.88, 0.94, 1.0][lvl - 1]
	hs = [0.26, 0.34, 0.44][lvl - 1]
	top = plinth(0.80 * k, 0.70 * k, hs)
	dressing(lvl, 0.80 * k, top, 8)
	# grasses and reeds growing round the foot of it
	for i in range(14 + 6 * lvl):
		a = rnd(0, 6.28)
		if abs(math.sin(a) + 1) < 0.10:
			continue
		q = around(rnd(0.56, 0.66) * k, a, top - 0.01)
		L = rnd(0.16, 0.34)
		o = around(rnd(0.02, 0.09), a, 0)
		leaf(b, "leaf_green", [q, q + o * 0.4 + V(0, 0, L * 0.5), q + o + V(0, 0, L)], 0.035, V(-math.sin(a), math.cos(a), 0), 0.2, rnd(0.8, 1.35))
		if i % 5 == 0:
			tube(b, "timber_dark", [q + o * 0.7 + V(0, 0, L * 0.9), q + o + V(0, 0, L * 1.05), q + o * 1.1 + V(0, 0, L * 1.30)], [0.006, 0.018, 0.016], n=6)
	# the jar
	s = [0.86, 0.98, 1.12][lvl - 1]
	z0 = top + 0.01
	n0 = len(P(b).chunks)
	lathe(b, "timber_dark", [(0.0, 0.0), (0.42, 0.0), (0.43, 0.04), (0.38, 0.075), (0.0, 0.08)], (0, 0, 0), n=24)
	torus(b, "brass", 0.425, 0.016, (0, 0, 0.03), seg=28, segr=5)
	sphere(b, "leaf_green", 1.0, (0, 0, 0.075), scale=(0.335, 0.335, 0.075), seg=18, rings=7, bump=0.25, tint=0.8)
	for i in range(9):
		a, r_ = i * 2.4, 0.26 * math.sqrt((i + 0.3) / 9)
		q = around(r_, a, 0.10)
		L = rnd(0.22, 0.44)
		leaf(b, "leaf_green", [q, q + V(rnd(-0.05, 0.05), rnd(-0.05, 0.05), L * 0.5), q + V(rnd(-0.10, 0.10), rnd(-0.10, 0.10), L)], 0.045, V(math.cos(a), math.sin(a), 0), 0.3, rnd(0.8, 1.3))
	# the light of them, thickest in the middle: a pale warm heart, and hundreds of sparks
	sphere(b, "lamp_glass", 0.075, (0, 0, 0.40), scale=(1, 1, 1.2), seg=12, rings=9)
	g = math.pi * (3 - math.sqrt(5))
	for i in range(34 + 14 * lvl):
		u = (i + 0.5) / (34 + 14 * lvl)
		z = 0.16 + 0.58 * u
		r_ = 0.30 * math.sqrt(max(0.06, 1 - ((z - 0.44) / 0.42) ** 2)) * rnd(0.55, 1.0)
		sphere(b, "lamp_glass" if i % 3 else "lens_core", rnd(0.010, 0.019), around(r_, g * i, z), seg=6, rings=4)
	# ribs of brass where the panes meet, hoops round it
	N = 8
	prof = [(0.365, 0.08), (0.385, 0.22), (0.385, 0.48), (0.350, 0.66), (0.250, 0.80), (0.150, 0.86)]
	for i in range(N):
		a = i * 2 * math.pi / N + math.pi / 8
		tube(b, "brass", [around(r_, a, z) for r_, z in prof], [0.017, 0.015, 0.015, 0.014, 0.013, 0.013], n=6)
	for r_, z in ((0.386, 0.22), (0.386, 0.48), (0.350, 0.66)):
		torus(b, "brass_old", r_, 0.012, (0, 0, z), seg=28, segr=5)
	# little doors standing open, some with a sill to take off from
	for i in range([2, 3, 4][lvl - 1]):
		a = -math.pi / 2 + (i - ([2, 3, 4][lvl - 1] - 1) / 2) * 2 * math.pi / 8 * (2 if lvl < 3 else 2)
		o, u = around(1, a, 0), V(-math.sin(a), math.cos(a), 0)
		c = o * 0.385 + V(0, 0, 0.35)
		slab(b, "copper", [c + u * 0.12 + V(0, 0, 0), c + u * 0.12 + o * 0.13 + u * 0.05], (-u.x, -u.y, 0), [0.24, 0.24], 0.012, 0.0)
		box(b, "timber", (0.10, 0.20, 0.018), c + o * 0.04 - V(0, 0, 0.13), (0, 0, math.degrees(a)), bevel=0.005)
	# the lid: copper, pierced with stars, a ring to lift it by
	lathe(b, "copper", [(0.170, 0.84), (0.215, 0.85), (0.225, 0.88), (0.180, 0.945), (0.095, 0.99), (0.040, 1.00), (0.0, 1.00)], (0, 0, 0), n=26)
	torus(b, "brass", 0.220, 0.014, (0, 0, 0.862), seg=26, segr=5)
	for i in range(8):
		a = i * math.pi / 4
		sphere(b, "glass", 0.018, around(0.150, a, 0.965), seg=6, rings=4)
	tube(b, "brass", [(0, 0, 0.99), (0, 0, 1.05)], 0.024, n=8)
	torus(b, "brass", 0.060, 0.015, (0, 0, 1.105), rot=(90, 0, 0), seg=18, segr=6)
	shift(b, n0, (0, 0, z0), (0, 0, 0), s)
	# smaller jars hung at its sides
	if lvl >= 2:
		for sx in (-1, 1):
			p0 = V(sx * 0.52 * k, 0.18, top - 0.02)
			tube(b, "timber", [p0, p0 + V(sx * 0.02, 0, 0.66), p0 + V(sx * 0.10, -0.03, 0.80), p0 + V(sx * 0.20, -0.05, 0.78)], [0.036, 0.030, 0.024, 0.018], n=7)
			j = p0 + V(sx * 0.20, -0.05, 0.50)
			tube(b, "rope", [p0 + V(sx * 0.20, -0.05, 0.78), j + V(0, 0, 0.21)], 0.007, n=4)
			lathe(b, "copper", [(0.045, 0.165), (0.060, 0.170), (0.056, 0.200), (0.0, 0.215)], j, n=12)
			for i in range(4):
				a = i * math.pi / 2 + 0.4
				tube(b, "brass", [j + around(0.066, a, 0.0), j + around(0.072, a, 0.09), j + around(0.050, a, 0.17)], 0.007, n=4)
			lathe(b, "brass_old", [(0.0, -0.012), (0.066, -0.010), (0.066, 0.012), (0.0, 0.015)], j, n=12)
			sphere(b, "lens_core", 0.030, j + V(0, 0, 0.08), seg=8, rings=6)
			for i in range(8):
				sphere(b, "lamp_glass", 0.010, j + V(rnd(-0.045, 0.045), rnd(-0.045, 0.045), rnd(0.03, 0.14)), seg=5, rings=4)
	if lvl == 3:
		cloth_banner(b, V(0, -0.885 * k, top - 0.02), (1, 0, 0), 0.32, 0.28)
	marker("muzzle", (0, -0.42 * s, z0 + 0.45 * s), "base")
	export("firefly_%d" % lvl)


# ------------------------------------------------------------------ Burning Glass
def great_lens(p, c, r, out, warm=True, th=0.16):
	"""a magnifying glass big enough to be a door: pale rings round a bright heart, in a brass hoop"""
	c, d = V(c), V(out).normalized()
	M = d.to_track_quat('Z', 'Y').to_matrix()
	for sg in (1, -1):
		Q = (d * sg).to_track_quat('Z', 'Y').to_matrix()
		lathe(p, "lens_core" if warm else "lens_pale", [(0.0, r * th * 1.10), (r * 0.14, r * th * 1.05), (r * 0.24, r * th * 0.74)], c, n=22, rot=Q)
		for i, (a_, b_) in enumerate(((0.24, 0.40), (0.42, 0.57), (0.59, 0.73), (0.75, 0.87), (0.89, 0.97))):
			z0, z1 = r * th * math.sqrt(1 - (a_ * 0.99) ** 2), r * th * math.sqrt(max(0.0, 1 - (b_ * 1.02) ** 2)) if b_ < 0.97 else 0.0
			lathe(p, "lens_pale" if i % 2 else "glass_sea", [(r * a_, z0 * 0.72), (r * (a_ * 0.7 + b_ * 0.3), z0 * 1.02), (r * b_, z1 * 0.78)], c, n=30, rot=Q, tint=1.0 + 0.10 * (i % 2))
	torus(p, "brass", r, r * 0.060, c, rot=M, seg=36, segr=7)
	torus(p, "brass_old", r * 1.055, r * 0.026, c, rot=M, seg=36, segr=5)
	a, b_ = M @ V(1, 0, 0), M @ V(0, 1, 0)
	for i in range(12):
		q = i * math.pi / 6
		sphere(p, "brass_old", r * 0.030, c + (a * math.cos(q) + b_ * math.sin(q)) * r * 1.02 + d * r * 0.055, seg=6, rings=4)
	return a, b_


def burnglass(lvl):
	"""somebody very large has lost their reading glass"""
	reset(960 + lvl)
	part("base")
	b = "base"
	k = [0.88, 0.94, 1.0][lvl - 1]
	top = plinth(0.84 * k, 0.70 * k, [0.32, 0.42, 0.54][lvl - 1])
	dressing(lvl, 0.84 * k, top, 9)
	arch_window(b, (0, -0.880 * k, 0.05), 0.20, 0.30, 0.0)
	# a brass sun let into the floor
	torus(b, "brass", 0.52 * k, 0.016, (0, 0, top + 0.004), seg=30, segr=5)
	for i in range(12):
		a = i * math.pi / 6
		slab(b, "brass", [around(0.36 * k, a, top + 0.006), around(0.50 * k, a, top + 0.006)], (0, 0, 1), [0.055, 0.008], 0.010, 0.0)
	for sx in ((-1,) if lvl == 1 else (-1, 1)):
		foot_lantern(b, around(0.62 * k, -math.pi / 2 + sx * 0.80, top), 0.90)
	part("turret", pivot=(0, 0, top))
	t = "turret"
	n0 = len(P(t).chunks)
	s = [0.86, 0.98, 1.10][lvl - 1]
	lathe(t, "bronze", [(0.0, 0.0), (0.28, 0.0), (0.29, 0.04), (0.19, 0.09), (0.10, 0.15), (0.085, 0.22), (0.13, 0.27), (0.0, 0.28)], (0, 0, 0), n=22)
	R = 0.44
	zc = 0.80
	# a yoke either side of the glass
	for sx in (-1, 1):
		pts = bez(V(sx * 0.04, 0, 0.24), V(sx * 0.62, 0, 0.26), V(sx * 0.545, 0, zc), 9)
		slab(t, "brass", pts, [(sx * (0.2 + i * 0.09), 0, -1 + i * 0.11) for i in range(10)], [0.13, 0.125, 0.12, 0.115, 0.11, 0.105, 0.10, 0.095, 0.09, 0.085], 0.042, 0.0)
		cyl(t, "brass_old", 0.070, 0.055, (sx * 0.545 - 0.0275, 0, zc), rot=(0, 90, 0), n=16, bevel=0.008)
		sphere(t, "brass", 0.040, (sx * 0.585, 0, zc), seg=9, rings=7)
	great_lens(t, (0, 0, zc), R, (0, -1, 0.30))
	# the handle it was held by once
	d = V(0, -1, 0.30).normalized()
	dn = V(0, -0.30, -1).normalized()
	h0 = V(0, 0, zc) + V(0, 0.30, 1).normalized() * (R * 1.06)
	up = V(0, 0.30, 1).normalized()
	tube(t, "brass", [h0, h0 + up * 0.10], 0.034, n=10)
	tube(t, "timber", [h0 + up * 0.10, h0 + up * 0.18, h0 + up * 0.34], [0.040, 0.050, 0.038], n=10)
	sphere(t, "brass", 0.046, h0 + up * 0.36, seg=10, rings=8)
	# a lamp behind it with a mirror at its back
	lp = V(0, 0.42, zc - 0.10)
	beam(t, (0, 0.06, 0.16), (0, 0.40, 0.42), 0.07, 0.07, "timber", up=(1, 0, 0), straps=(0.9,))
	lathe(t, "brass", [(0.0, 0.17), (0.12, 0.155), (0.200, 0.10), (0.235, 0.02), (0.222, 0.02), (0.185, 0.085), (0.0, 0.14)], lp, n=24, rot=rot_to(V(0, 1, -0.22)))
	sphere(t, "lens_hot", 0.090, lp + V(0, -0.02, 0), seg=14, rings=10)
	tube(t, "brass_old", [(0, 0.40, 0.42), lp - V(0, -0.03, 0.10)], 0.026, n=7)
	if lvl >= 2:
		# a smaller glass on an arm in front, to bring it to a point
		c2 = V(0, -0.46, zc + 0.10)
		great_lens(t, c2, 0.175, (0, -1, 0.24), True, 0.20)
		for sx in (-1, 1):
			tube(t, "brass_old", bez(V(sx * 0.50, -0.02, zc - 0.10), V(sx * 0.42, -0.46, zc - 0.16), c2 + V(sx * 0.18, 0, 0), 7), 0.016, n=6)
	if lvl == 3:
		# dark panes on a wheel, so whoever works it can look
		w = V(0.50, 0.18, zc + 0.36)
		tube(t, "brass_old", [(0.52, 0.02, zc + 0.06), w], 0.015, n=6)
		torus(t, "brass", 0.115, 0.013, w, rot=(76, 0, 0), seg=20, segr=5)
		for i, m in enumerate(("sea_glass", "glass", "petal_red", "teal")):
			a = i * math.pi / 2 + 0.4
			cyl(t, m, 0.040, 0.010, w + V(math.cos(a) * 0.062, 0, math.sin(a) * 0.062), rot=(76, 0, 0), n=12)
		for i in range(7):
			a = math.radians(20 + 23.3 * i)
			o = V(math.cos(a), 0, 0) + up * math.sin(a)
			cone(t, "brass", 0.030, 0.15, V(0, 0, zc) + o * R * 1.06, n=6, rot=rot_to(o), smooth=False) if abs(i - 3) > 0 else None
		pennant(t, V(-0.60, 0.03, zc - 0.05), 0.12, 0.28, "teal_cloth", 0.02, False)
	shift(t, n0, (0, 0, top), (0, 0, 0), s)
	marker("muzzle", V(0, (-0.10 if lvl == 1 else -0.52) * s, top + (zc + (0.03 if lvl == 1 else 0.11)) * s), t)
	export("burnglass_%d" % lvl)


# ------------------------------------------------------------------ The Slow Clock
def clock(lvl):
	"""a station clock that has never been right, and has decided it does not matter"""
	reset(970 + lvl)
	part("base")
	b = "base"
	k = [0.88, 0.94, 1.0][lvl - 1]
	top = plinth(0.80 * k, 0.70 * k, [0.28, 0.36, 0.46][lvl - 1])
	dressing(lvl, 0.80 * k, top, 10)
	for sx in ((-1,) if lvl == 1 else (-1, 1)):
		foot_lantern(b, around(0.60 * k, -math.pi / 2 + sx * 0.90, top), 0.92)
	if lvl == 3:
		cloth_banner(b, V(0, -0.885 * k, top - 0.02), (1, 0, 0), 0.32, 0.28)
	s = [0.90, 1.0, 1.12][lvl - 1]
	n0 = len(P(b).chunks)
	W, D = 0.52, 0.34
	# foot, trunk with a window for the pendulum, hood
	for i, (w, d, h, z) in enumerate([(0.70, 0.50, 0.07, 0.0), (0.62, 0.43, 0.07, 0.065), (W, D, 0.08, 0.13)]):
		box(b, "timber_dark", (w, d, h), (0, 0, z + h / 2), bevel=0.018)
	z1, z2 = 0.20, 0.82
	for sx in (-1, 1):
		beam(b, (sx * (W / 2 - 0.045), -D / 2 + 0.03, z1), (sx * (W / 2 - 0.045), -D / 2 + 0.03, z2), 0.085, 0.06, "timber", up=(0, 1, 0))
		box(b, "timber", (0.05, D, z2 - z1), (sx * (W / 2 - 0.025), 0, (z1 + z2) / 2), bevel=0.010)
		tube(b, "brass", [(sx * (W / 2 - 0.010), -D / 2 - 0.012, z1 + 0.03), (sx * (W / 2 - 0.010), -D / 2 - 0.012, z2 - 0.03)], 0.016, n=6)
	box(b, "timber", (W, 0.04, z2 - z1), (0, D / 2 - 0.02, (z1 + z2) / 2), bevel=0.010)
	box(b, "window", (W - 0.14, 0.02, z2 - z1 - 0.04), (0, 0.06, (z1 + z2) / 2), bevel=0.003)
	box(b, "timber", (W, D, 0.06), (0, 0, z2 + 0.02), bevel=0.014)
	# hood with the great face in it
	zf = z2 + 0.40
	R = 0.33
	lathe(b, "timber", [(0.0, -0.19), (R + 0.075, -0.19), (R + 0.085, -0.13), (R + 0.085, 0.13), (R + 0.060, 0.17), (0.0, 0.17)], (0, 0, zf), n=30, rot=(-90, 0, 0), smooth=False)
	torus(b, "brass", R + 0.045, 0.034, (0, -0.185, zf), rot=(90, 0, 0), seg=36, segr=7)
	cyl(b, "cream", R + 0.02, 0.012, (0, -0.184, zf), rot=(90, 0, 0), n=34, smooth=False)
	cyl(b, "lh_cream", R * 0.70, 0.004, (0, -0.193, zf), rot=(90, 0, 0), n=30, smooth=False, tint=1.3)
	torus(b, "brass_old", R * 0.70, 0.007, (0, -0.196, zf), rot=(90, 0, 0), seg=30, segr=4)
	for i in range(12):
		a = i * math.pi / 6
		o = V(math.sin(a), 0, math.cos(a))
		if i % 3 == 0:
			slab(b, "band", [V(0, -0.198, zf) + o * R * 0.76, V(0, -0.198, zf) + o * R * 0.97], (0, -1, 0), [0.046, 0.034], 0.010, 0.0)
		else:
			slab(b, "band", [V(0, -0.198, zf) + o * R * 0.83, V(0, -0.198, zf) + o * R * 0.96], (0, -1, 0), 0.020, 0.010, 0.0)
	# a little window in the face with the moon going by
	mc = V(0, -0.199, zf - R * 0.36)
	cyl(b, "coat_navy", 0.072, 0.006, mc + V(0, 0.003, 0), rot=(90, 0, 0), n=20)
	sphere(b, "lens_core", 1.0, mc + V(-0.018, -0.002, 0.004), scale=(0.040, 0.006, 0.040), seg=14, rings=8)
	torus(b, "brass", 0.074, 0.008, mc + V(0, -0.003, 0), rot=(90, 0, 0), seg=20, segr=5)
	# what stands on top: a whale at first, then bells, then wings as well
	zt = zf + R + 0.075
	for sx in (-1, 1):
		slab(b, "timber_dark", bez(V(sx * 0.36, -0.02, zf + 0.20), V(sx * 0.24, -0.02, zt + 0.02), V(sx * 0.02, -0.02, zt + 0.075), 6), [(sx * (1 - i / 6), 0, 0.3 + i / 6) for i in range(7)], 0.22, 0.045, 0.0)
	if lvl == 1:
		sphere(b, "brass", 0.060, (0, -0.02, zt + 0.12), seg=12, rings=9)
		tube(b, "brass", [(0, -0.02, zt + 0.16), (0, -0.02, zt + 0.26)], [0.018, 0.004], n=6)
	else:
		for sx in (-1, 1):
			c = V(sx * 0.115, -0.02, zt + 0.10)
			lathe(b, "bell_green", [(0.0, 0.125), (0.030, 0.12), (0.056, 0.085), (0.066, 0.035), (0.092, 0.0), (0.078, 0.0), (0.0, 0.05)], c, n=16)
			torus(b, "brass", 0.088, 0.008, c + V(0, 0, 0.004), seg=18, segr=4)
			sphere(b, "brass_old", 0.020, c + V(0, 0, -0.012), seg=7, rings=5)
		beam(b, (-0.20, -0.02, zt + 0.245), (0.20, -0.02, zt + 0.245), 0.036, 0.036, "brass_old")
		for sx in (-1, 1):
			tube(b, "brass_old", [(sx * 0.19, -0.02, zt + 0.0), (sx * 0.19, -0.02, zt + 0.25)], 0.016, n=6)
		tube(b, "brass", [(0, -0.02, zt + 0.25), (0, -0.02, zt + 0.38)], [0.018, 0.004], n=6)
		sphere(b, "brass", 0.034, (0, -0.02, zt + 0.275), seg=9, rings=7)
	if lvl == 3:
		for sx in (-1, 1):
			for i in range(4):
				a = math.radians(12 + 22 * i)
				o = V(sx * math.cos(a), 0, math.sin(a))
				c = V(sx * 0.40, 0.0, zf + 0.03)
				slab(b, "brass", [c + o * 0.02, c + o * 0.16, c + o * (0.33 - 0.035 * i), c + o * (0.40 - 0.045 * i)], (0, -1, 0.1), [0.055, 0.082, 0.066, 0.012], 0.020, 0.0, 1.0 - 0.06 * i)
	shift(b, n0, (0, 0.02, top), (0, 0, 0), s)
	part("pendulum", "base", (0, 0.02, top + 0.84 * s))
	q = "pendulum"
	n1 = len(P(q).chunks)
	tube(q, "brass", [(0, -0.06, 0.84), (0, -0.06, 0.40)], 0.012, n=6)
	lathe(q, "brass", [(0.0, 0.022), (0.060, 0.018), (0.090, 0.0), (0.060, -0.018), (0.0, -0.022)], (0, -0.06, 0.36), n=22, rot=(90, 0, 0))
	torus(q, "brass_old", 0.066, 0.007, (0, -0.080, 0.36), rot=(90, 0, 0), seg=20, segr=4)
	shift(q, n1, (0, 0.02, top), (0, 0, 0), s)
	for nm, L, w in (("hour", 0.17, 0.034), ("minute", 0.27, 0.024)):
		part(nm, "base", (0, 0.02 - 0.21 * s, top + zf * s))
		n1 = len(P(nm).chunks)
		y = -0.212 if nm == "hour" else -0.222
		slab(nm, "band", [(0, y, zf - 0.05), (0, y, zf), (0, y, zf + L * 0.62), (0, y, zf + L)], (0, -1, 0), [w * 0.8, w * 0.7, w * 1.5, 0.006], 0.009, 0.0)
		cyl(nm, "brass", 0.030 if nm == "hour" else 0.020, 0.012, (0, y - 0.001, zf), rot=(90, 0, 0), n=14)
		shift(nm, n1, (0, 0.02, top), (0, 0, 0), s)
	marker("muzzle", (0, -0.26 * s, top + zf * s), "base")
	build_objects()
	# the hands go the wrong way, always
	idle = {"pendulum": lambda ph: (None, (0, S(ph * 4, 13.0), 0), None), "hour": lambda ph: (None, (0, -360 * ph, 0), None), "minute": lambda ph: (None, (0, -720 * ph, 0), None)}
	fire = {"pendulum": lambda ph: (None, (0, S(ph * 2, 24.0), 0), None), "hour": lambda ph: (None, (0, -360 * ease(ph), 0), None), "minute": lambda ph: (None, (0, -1080 * ease(ph), 0), None)}
	anims({"fire": (30, fire), "idle": (240, idle)}, n=48)
	export("clock_%d" % lvl)


# ------------------------------------------------------------------ Old Thunderer
def thunder(lvl):
	"""it took eleven men to bring it here, and it has only ever been fired twice"""
	reset(980 + lvl)
	part("base")
	b = "base"
	k = [0.94, 0.98, 1.0][lvl - 1]
	h = [0.22, 0.30, 0.38][lvl - 1]
	stone_ring(b, 0.98 * k, 0, h, "stone", r1=0.94 * k, row=0.19, blen=0.42, depth=0.28, jitter=0.02, bevel=0.040, top_cap=True)
	cyl(b, "stone_dark", 0.92 * k, 0.03, (0, 0, h - 0.02), n=24, smooth=False)
	top = h + 0.012
	torus(b, "iron", 0.72 * k, 0.030, (0, 0, top + 0.01), seg=36, segr=5)
	barn_patch(b, Dome((-0.64, -0.70, 0.10), (0.16, 0.16, 0.10)), (-0.6, -0.8, 0.25), 6, 0.055, 0.35)
	star(b, around(1.0 * k, -0.90, h * 0.5), around(1, -0.90, 0.25), 0.090, 0.4)
	for i in range([4, 6, 8][lvl - 1]):
		a = -math.pi / 2 + (i - ([4, 6, 8][lvl - 1] - 1) / 2) * 0.62
		box(b, "brass_old", (0.13, 0.06, h * 0.72), around(0.995 * k, a, h * 0.5), (0, 0, math.degrees(a) + 90), bevel=0.014)
		sphere(b, "brass", 0.026, around(1.035 * k, a, h * 0.66), seg=7, rings=5)
	# shot, stacked
	for (x, y) in [(0.70, -0.42), (-0.72, -0.40)][: 1 if lvl == 1 else 2]:
		for dx, dy, dz in ((-0.075, -0.045, 0), (0.075, -0.045, 0), (0, 0.085, 0), (0, 0, 0.12)):
			sphere(b, "iron", 0.078, (x * k + dx, y * k + dy, top + 0.075 + dz), seg=12, rings=8)
	foot_lantern(b, around(0.80 * k, -math.pi / 2 - 0.42 if lvl == 1 else -math.pi / 2, top), 0.95)
	part("turret", pivot=(0, 0, top))
	t = "turret"
	n0 = len(P(t).chunks)
	s = [1.02, 1.12, 1.22][lvl - 1]
	# the carriage: two great cheeks of oak on iron wheels
	for sx in (-1, 1):
		x = sx * 0.36
		poly_prism(t, "timber", [(-0.42, 0.10), (0.66, 0.10), (0.70, 0.24), (0.42, 0.36), (0.36, 0.48), (0.12, 0.54), (0.06, 0.66), (-0.14, 0.72), (-0.32, 0.66), (-0.42, 0.40)], 0.11, (x - 0.055, 0, 0), (90, 0, 90), bevel=0.016)
		for y, z_ in ((-0.30, 0.18), (0.46, 0.18)):
			cyl(t, "timber_dark", 0.150, 0.075, (x + sx * 0.055 + (0 if sx > 0 else -0.075), y, z_ - 0.03), rot=(0, 90, 0), n=18, bevel=0.010)
			torus(t, "iron", 0.150, 0.022, (x + sx * 0.093, y, z_ - 0.03), rot=(0, 90, 0), seg=20, segr=5)
			sphere(t, "brass", 0.050, (x + sx * 0.135, y, z_ - 0.03), seg=9, rings=7)
		for y, z_ in ((-0.34, 0.56), (0.02, 0.62), (0.34, 0.42), (0.60, 0.20)):
			sphere(t, "brass_old", 0.026, (x + sx * 0.060, y, z_), seg=7, rings=5)
		slab(t, "brass", [(x + sx * 0.058, -0.24, 0.70), (x + sx * 0.058, -0.08, 0.735), (x + sx * 0.058, 0.06, 0.66)], (sx, 0, 0), 0.050, 0.014, 0.0)
	for y, z_ in ((-0.34, 0.20), (0.10, 0.22), (0.58, 0.18)):
		beam(t, (-0.34, y, z_), (0.34, y, z_), 0.11, 0.10, "timber_dark")
	# wedges and a screw under the breech
	poly_prism(t, "wood", [(0.0, 0.0), (0.34, 0.0), (0.34, 0.13)], 0.22, (-0.11, 0.24, 0.30), (90, 0, 90))
	tube(t, "brass", [(0, 0.50, 0.24), (0, 0.50, 0.46)], 0.032, n=8)
	torus(t, "brass", 0.080, 0.014, (0, 0.50, 0.30), seg=16, segr=5)
	n2 = len(P(t).chunks)
	# the barrel: bronze, as big as a rowing boat, with a whale's face round the mouth
	lathe(t, "bronze", [(0.0, -0.74), (0.045, -0.73), (0.075, -0.68), (0.045, -0.63), (0.10, -0.60), (0.215, -0.565), (0.270, -0.50), (0.275, -0.30), (0.262, -0.28), (0.258, 0.02), (0.240, 0.05), (0.222, 0.44), (0.225, 0.52), (0.262, 0.60), (0.290, 0.68), (0.292, 0.76), (0.262, 0.80), (0.190, 0.80), (0.168, 0.74), (0.160, 0.20), (0.0, 0.18)], (0, 0, 0), n=36)
	for z_, r_ in ((-0.50, 0.276), (-0.29, 0.274), (0.035, 0.255), (0.48, 0.228), (0.70, 0.297)):
		torus(t, "brass", r_, 0.020, (0, 0, z_), seg=36, segr=6)
	sphere(t, "brass", 0.075, (0, 0, -0.72), seg=12, rings=8)
	cyl(t, "brass", 0.075, 0.90, (-0.45, 0, -0.08), rot=(0, 90, 0), n=16, bevel=0.012)
	# eyes, brow and a wave along each side
	for sx in (-1, 1):
		e = V(sx * 0.215, 0.165, 0.56)
		o = V(sx * 0.79, 0.61, 0.05).normalized()
		torus(t, "brass", 0.048, 0.014, e, rot=rot_to(o), seg=16, segr=5)
		sphere(t, "glass", 0.038, e, seg=10, rings=7)
		slab(t, "brass_old", [e + V(-sx * 0.02, 0.055, 0.08), e + V(-sx * 0.005, 0.068, 0.0), e + V(sx * 0.02, 0.040, -0.075)], o, [0.02, 0.040, 0.015], 0.022, 0.0)
		wave(t, V(sx * 0.262, 0.0, -0.13), (0, 0, 1), (0, 1, 0), 0.15, "brass", 0.016, out=(sx, 0, 0))
	# two dolphins for handles
	for sx in (-1, 1):
		tube(t, "brass", bez(V(sx * 0.09, 0.225, -0.10), V(sx * 0.10, 0.40, 0.03), V(sx * 0.09, 0.215, 0.18), 7), [0.022, 0.030, 0.036, 0.036, 0.034, 0.028, 0.022, 0.014], n=8)
	if lvl >= 2:
		for i in range(10):
			a = i * math.pi / 5
			sphere(t, "brass", 0.018, V(math.cos(a) * 0.292, math.sin(a) * 0.292, 0.75), seg=6, rings=4)
		tube(t, "band", [(0, 0.262, -0.43), (0.02, 0.33, -0.46), (0.05, 0.30, -0.56), (0.03, 0.24, -0.66)], 0.010, n=5)
		sphere(t, "glass", 0.020, (0.03, 0.235, -0.67), seg=6, rings=5)
	if lvl == 3:
		for z_ in (0.18, 0.32):
			lathe(t, "enamel", [(0.236, -0.030), (0.246, -0.022), (0.244, 0.022), (0.232, 0.030)], (0, 0, z_), n=36)
	# laid back on its carriage, looking up
	E = Matrix.Translation(V(0, -0.10, 0.74)) @ Euler((math.radians(66), 0, 0)).to_matrix().to_4x4()
	for bm, _, _ in P(t).chunks[n2:]:
		bmesh.ops.transform(bm, matrix=E, verts=bm.verts)
	# ropes to run it out with, a flag, a rammer leaning on the side
	for sx in (-1, 1):
		rope(t, sag((sx * 0.43, 0.44, 0.34), (sx * 0.50, -0.42, 0.10), 0.07, 7), 0.016)
	tube(t, "timber", [(0.52, 0.62, 0.10), (0.44, -0.10, 0.78)], 0.018, n=6)
	cyl(t, "wicker", 0.052, 0.10, V(0.44, -0.10, 0.78), rot=rot_to(V(-0.08, -0.72, 0.68)), n=10)
	if lvl >= 2:
		big_flag(t, V(-0.34, 0.60, 0.16), 1.05, 0.44)
	if lvl == 3:
		hang(t, V(0.40, 0.52, 0.42), (1, 0.3, 0), 0.14, 0.85, 0.06)
		for sx in (-1, 1):
			cloth_banner(t, V(sx * 0.425, 0.10, 0.52), (0, sx, 0), 0.26, 0.26)
	shift(t, n0, (0, 0, top), (0, 0, 0), s)
	marker("muzzle", V(0, (-0.10 - 0.80 * math.sin(math.radians(66))) * s, top + (0.74 + 0.80 * math.cos(math.radians(66))) * s), t)
	export("thunder_%d" % lvl)


# ------------------------------------------------------------------ what they throw and leave behind
def pebble():
	reset(890)
	part("root")
	sphere("root", "pebble_a", 0.10, (0, 0, 0), scale=(1.12, 0.95, 0.82), seg=12, rings=8)
	export("pebble", ao=False)


def kelp_ball():
	reset(891)
	part("root")
	sphere("root", "kelp_wet", 0.16, (0, 0, 0), seg=12, rings=8, bump=0.4)
	for i in range(9):
		a, e = rnd(0, 6.28), rnd(-1.2, 1.2)
		d = V(math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))
		leaf("root", ["kelp", "kelp_wet", "kelp_red"][i % 3], [d * 0.11, d * 0.20 + V(0, 0, 0.02), d * 0.29 + V(rnd(-0.05, 0.05), rnd(-0.05, 0.05), -0.03), d * 0.36 + V(rnd(-0.08, 0.08), rnd(-0.08, 0.08), -0.10)], 0.11, d.cross(V(0.3, 0.2, 1)), rnd(-1, 1), rnd(0.8, 1.25))
	export("kelp_ball", ao=False)


def kelp_patch():
	"""a slick of weed, one metre across from the middle, lying flat on a road"""
	reset(892)
	part("root")
	p = "root"
	n = 46
	g = math.pi * (3 - math.sqrt(5))
	for i in range(n):
		q = 0.86 * math.sqrt((i + 0.3) / n)
		a = g * i
		o = around(q, a, 0.0)
		th = a + rnd(-1.3, 1.3)
		d = V(math.cos(th), math.sin(th), 0)
		sd = V(-d.y, d.x, 0)
		L = rnd(0.24, 0.40)
		wob = rnd(-0.10, 0.10)
		zz = 0.030 + 0.016 * (i % 4)
		pts = [o - d * L * 0.5 + V(0, 0, 0.012), o - d * L * 0.2 + sd * wob * 0.5 + V(0, 0, zz), o + d * L * 0.15 - sd * wob * 0.4 + V(0, 0, zz + 0.012), o + d * L * 0.5 + sd * wob * 0.5 + V(0, 0, 0.012)]
		leaf(p, ["kelp", "kelp_wet", "kelp_wet", "kelp_red"][i % 4 if i % 3 else 1], pts, rnd(0.12, 0.19), sd, 0.0, rnd(0.75, 1.3))
	for i in range(12):
		sphere(p, "kelp_gold", rnd(0.022, 0.036), around(rnd(0.1, 0.8), rnd(0, 6.28), 0.055), scale=(1, 1, 0.75), seg=7, rings=5)
	export("kelp_patch", ao_dist=0.1)


ALL = {"sling": (sling, 3), "kelp": (kelp, 3), "kettle": (kettle, 3), "crane": (crane, 3), "pots": (pots, 3), "barrel": (barrel_run, 3), "fixer": (fixer, 3), "rod": (rod, 3), "kites": (kites, 3), "horn": (foghorn, 3), "ice": (ice_house, 3), "lance": (lance, 3), "tin": (tin, 3), "firefly": (firefly, 3), "burnglass": (burnglass, 3), "clock": (clock, 3), "thunder": (thunder, 3)}


def one_pot():
	reset(893)
	part("root")
	lobster_pot("root", (0, 0, 0), 1.0, 0, tag="float_red")
	export("lobster_pot", ao_dist=0.15)


def rolling_barrel():
	"""lying along X, so it rolls round its own middle"""
	reset(894)
	part("root")
	barrel_side("root", (0, 0, 0), 0.80)
	export("rolling_barrel", ao_dist=0.15)


def herring():
	"""a barrel's worth of oil and fish all over the road"""
	reset(895)
	part("root")
	p = "root"
	for i in range(9):
		a = i * 2.4
		q = 0.55 * math.sqrt(i / 9)
		sphere(p, "still", 1.0, around(q, a, 0.004), scale=(rnd(0.26, 0.40), rnd(0.20, 0.32), 0.012), rot=(0, 0, rnd(0, 180)), seg=14, rings=5)
	g = math.pi * (3 - math.sqrt(5))
	for i in range(26):
		q = 0.88 * math.sqrt((i + 0.4) / 26)
		c = around(q, g * i, 0.035)
		th = rnd(0, 6.28)
		d = V(math.cos(th), math.sin(th), 0)
		up = V(rnd(-0.4, 0.4), rnd(-0.4, 0.4), 1)
		slab(p, "silver" if i % 3 else "steel", [c - d * 0.10, c - d * 0.035, c + d * 0.045, c + d * 0.085, c + d * 0.125], up, [0.016, 0.055, 0.050, 0.018, 0.062], 0.026, 0.0, rnd(0.8, 1.15))
	export("herring_patch", ao_dist=0.08)


def fight_kite(name, mats):
	"""seen from below and in front: nose to -Y, a tail of ribbons, two brass teeth"""
	reset(896)
	part("root")
	p = "root"
	B_, n = diamond(p, (0, 0, 0), (1, 0, 0), (0, -1, 0.35), 1.0, mats)
	c = V(0, -0.40, 0.14)
	for sx in (-1, 1):
		cone(p, "brass", 0.035, 0.16, c + V(sx * 0.05, 0.0, -0.02), n=6, rot=(80, 0, sx * -14), smooth=False)
		torus(p, "brass", 0.045, 0.012, V(sx * 0.10, -0.12, 0.085), rot=(20, 0, 0), seg=12, segr=5)
		sphere(p, "glass", 0.032, V(sx * 0.10, -0.12, 0.085), seg=8, rings=6)
	part("tail", "root", tuple(B_))
	t = "tail"
	pts = [B_ + V(math.sin(i * 1.1) * 0.05, 0.10 * i, -0.030 * i) for i in range(9)]
	tube(t, "rope", pts, 0.010, n=4)
	for i in range(1, 9):
		for sg in (-1, 1):
			slab(t, ["cream", "float_red", "sail_amber"][i % 3], [pts[i], pts[i] + V(sg * 0.06, 0.01, 0.02), pts[i] + V(sg * 0.11, 0.025, 0.0)], (0, -0.3, 1), [0.014, 0.050, 0.058], 0.007, 0.0)
	build_objects()
	anims({"fly": (22, {"tail": lambda ph: (None, (S(ph, 9.0, 0.2), 0, S(ph, 22.0)), None)})}, n=12)
	export(name, ao=False)


def walking_tin_crab():
	"""what comes out of the Tin Crab Works"""
	reset(897)
	part("root")
	part("body", "root", (0, 0, 0.14))
	tin_crab("body", (0, 0, 0), 1.0, 0, legs=False)
	n = 0
	spec = {}
	for sx in (-1, 1):
		for j, y in enumerate((-0.08, 0.02, 0.12)):
			nm = "leg%d" % n
			part(nm, "body", (sx * 0.19, y, 0.14))
			tube(nm, "brass_old", [(sx * 0.18, y, 0.13), (sx * 0.31, y * 1.2, 0.18), (sx * 0.36, y * 1.3, 0.0)], [0.018, 0.016, 0.011], n=6)
			sphere(nm, "brass", 0.022, (sx * 0.31, y * 1.2, 0.18), seg=7, rings=5)
			off = (j * 0.33 + (0.5 if sx > 0 else 0)) % 1.0
			spec[nm] = (lambda o_, sx_: lambda ph: (None, (S(ph, 20.0, o_), -sx_ * max(0.0, C(ph, 16.0, o_)), S(ph, 14.0, o_)), None))(off, sx)
			n += 1
	build_objects()
	walk = dict(spec)
	walk["body"] = lambda ph: ((0, 0, 0.012 * abs(S(ph * 2, 1.0))), (0, S(ph, 4.0), 0), None)
	anims({"walk": (12, walk), "fight": (12, {"body": lambda ph: ((0, -0.05 * max(0.0, S(ph, 1.0)), 0.02 * abs(S(ph, 1.0))), (S(ph, 9.0), 0, S(ph, 8.0, 0.25)), None)}),
		"idle": (50, {"body": lambda ph: ((0, 0, 0.006 * S(ph, 1.0)), None, None)})}, n=12)
	export("tincrab", ao_dist=0.12)


def ice_chip():
	reset(898)
	part("root")
	crystal("root", (0, 0.10, 0), (0, -1, 0), 0.30, 0.055, CLEAR, core=False, seed=0.2)
	crystal("root", (0, 0.02, 0), (0, 1, 0.1), 0.14, 0.050, CLEAR, core=False, seed=0.2)
	export("ice_chip", ao=False)


def ice_block():
	"""what a frozen thing is standing in: spikes and slabs of ice round an empty middle, a metre across"""
	reset(899)
	part("root")
	p = "root"
	for i in range(9):
		a = i * 2 * math.pi / 9 + rnd(-0.15, 0.15)
		o = around(1, a, 0)
		crystal(p, o * rnd(0.36, 0.44) + V(0, 0, -0.02), o * rnd(0.10, 0.34) + V(0, 0, 1), rnd(0.55, 1.0), rnd(0.105, 0.150), CLEAR, core=False)
	for i in range(8):
		a = i * 2 * math.pi / 8 + 0.3
		o = around(1, a, 0)
		crystal(p, o * 0.52, o * rnd(0.6, 1.0) + V(0, 0, 1), rnd(0.22, 0.38), rnd(0.055, 0.085), CLEAR, core=False)
	export("ice_block", ao=False)


def great_ball():
	reset(888)
	part("root")
	sphere("root", "iron", 0.26, (0, 0, 0), seg=18, rings=12)
	torus("root", "brass_old", 0.262, 0.016, (0, 0, 0), rot=(30, 20, 0), seg=24, segr=5)
	export("great_ball", ao=False)


ONE = {"fight_kite_a": lambda: fight_kite("fight_kite_a", ("sail_amber", "cream")), "fight_kite_b": lambda: fight_kite("fight_kite_b", ("teal_cloth", "cream")), "fight_kite_c": lambda: fight_kite("fight_kite_c", ("petal_red", "sail_amber")),
	"tincrab": walking_tin_crab, "ice_chip": ice_chip, "ice_block": ice_block, "great_ball": great_ball, "lobster_pot": one_pot, "rolling_barrel": rolling_barrel, "herring_patch": herring, "pebble": pebble, "kelp_ball": kelp_ball, "kelp_patch": kelp_patch}


def main():
	which = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["all"]
	for name, (fn, lv) in ALL.items():
		for l in range(1, lv + 1):
			if "all" in which or name in which or "%s_%d" % (name, l) in which:
				fn(l)
	for name, fn in ONE.items():
		if "all" in which or name in which:
			fn()


if __name__ == "__main__":
	main()
