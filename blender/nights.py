import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import kit
import bmesh

# Things that only show up on designed nights: the fire-raiders' ship that passes on the horizon
# and the signal flare the Keeper fires from the lamp room.

kit.PAL.update({
	"charred":   ((0.10, 0.09, 0.08), 0.95, 0.0, None, 0, 0.0),
	"hull_black": ((0.13, 0.11, 0.10), 0.8, 0.0, None, 0, 0.0),
	"hull_red":  ((0.45, 0.10, 0.07), 0.7, 0.0, None, 0, 0.0),
	"sail_ash":  ((0.36, 0.31, 0.27), 0.95, 0.0, None, 0, 0.0),
	"ember":     ((0.55, 0.18, 0.07), 0.8, 0.0, (1.0, 0.35, 0.1), 0.8, 0.0),
	"fire":      ((1.0, 0.25, 0.05), 0.5, 0.0, (1.0, 0.16, 0.02), 2.0, 0.0),
	"fire_core": ((1.0, 0.55, 0.15), 0.5, 0.0, (1.0, 0.40, 0.08), 2.2, 0.0),
	"flare_red": ((0.9, 0.2, 0.15), 0.4, 0.0, (1.0, 0.25, 0.15), 2.0, 0.0),
})


def _hull(p, L, half_w, depth, sheer, mat):
	"""lofted hull along X, bow at +X; returns the deck sections"""
	secs = []
	n = 13
	for i in range(n):
		t = i / (n - 1)
		x = -L / 2 + L * t
		half = half_w * math.sin(math.pi * min(1.0, 0.1 + t * 0.95)) ** 0.6
		if t > 0.82:
			half *= (1 - t) / 0.18 * 0.9 + 0.1
		dp = depth * (0.75 + 0.25 * math.sin(math.pi * t))
		sh = sheer + 0.6 * max(0, t - 0.75) / 0.25 + 0.5 * max(0, 0.18 - t) / 0.18
		secs.append((x, half, dp, sh))
	bm = bmesh.new()
	rings = []
	prof = [(-1.0, 1.0), (-0.97, 0.5), (-0.7, 0.1), (0.0, -0.06), (0.7, 0.1), (0.97, 0.5), (1.0, 1.0)]
	for x, half, dp, sh in secs:
		ring = []
		for py, pz in prof:
			z = sh - dp + (pz + 0.06) / 1.06 * dp if pz < 1.0 else sh
			ring.append(bm.verts.new((x, py * half, z)))
		rings.append(ring)
	for i in range(len(rings) - 1):
		A, B = rings[i], rings[i + 1]
		for j in range(len(prof) - 1):
			bm.faces.new((A[j], B[j], B[j + 1], A[j + 1]))
	bm.faces.new(list(rings[0]))
	bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
	bmesh.ops.solidify(bm, geom=list(bm.faces), thickness=0.08)
	kit._put(p, bm, mat, (0, 0, 0), (0, 0, 0), 1.0, True)
	return secs


def _torn_sail(p, mat, x0, x1, z0, z1, mx, bulge, seed, burn=0.3, brace=38.0):
	"""a square sail hung across the ship from a yard at x = mx, braced round by `brace` degrees,
	with ragged holes, a burnt hem and flames licking up from it"""
	R2 = random.Random(seed)
	ca, sa = math.cos(math.radians(brace)), math.sin(math.radians(brace))
	def at(dx, y, z):
		return (mx + dx * ca - y * sa, dx * sa + y * ca, z)
	bm = bmesh.new()
	nx, nz = 9, 8
	grid = []
	for i in range(nx):
		col = []
		for j in range(nz):
			u, v = i / (nx - 1), j / (nz - 1)
			x = x0 + (x1 - x0) * u
			z = z1 - (z1 - z0) * v
			if j == nz - 1:
				z += R2.uniform(0, (z1 - z0) * burn)
			b = bulge * math.sin(math.pi * u) * math.sin(math.pi * min(1, v * 1.1))
			col.append(bm.verts.new(at(0.14 + b, x, z)))
		grid.append(col)
	edge = []
	for i in range(nx - 1):
		for j in range(nz - 1):
			if j > 1 and R2.random() < 0.12:
				continue
			bm.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]))
	kit._parts[p].chunks.append((bm, mat, 0.95))
	# glowing embers along the burnt hem, and flames climbing the cloth
	for i in range(nx):
		q = grid[i][nz - 1].co
		if R2.random() < 0.6:
			sphere(p, "ember", R2.uniform(0.05, 0.09), (q.x, q.y, q.z), seg=6, rings=4)
		if i % 3 == 1:
			hgt = R2.uniform(0.5, 0.9)
			cone(p, "fire", 0.16, hgt, (q.x - 0.05, q.y, q.z - 0.05), n=6)
			cone(p, "fire_core", 0.08, hgt * 0.6, (q.x - 0.08, q.y, q.z - 0.04), n=6)
	return at


def _brazier(p, loc, s=1.0):
	x, y, z = loc
	cyl(p, "iron", 0.05 * s, 0.6 * s, (x, y, z), n=6)
	lathe(p, "iron", [(0.05 * s, 0), (0.28 * s, 0.12 * s), (0.34 * s, 0.3 * s), (0.3 * s, 0.32 * s)], loc=(x, y, z + 0.6 * s), n=12)
	for k in range(5):
		a = k * 1.256
		cone(p, "fire", 0.13 * s, (0.5 + 0.2 * math.sin(k * 2.1)) * s, (x + math.cos(a) * 0.12 * s, y + math.sin(a) * 0.12 * s, z + 0.82 * s), n=6)
	cone(p, "fire_core", 0.12 * s, 0.55 * s, (x, y, z + 0.82 * s), n=6)
	marker("fire", (x, y, z + 1.1 * s), p)


def raider_ship():
	reset(901)
	p = "ship"
	part(p)
	L = 9.0
	secs = _hull(p, L, 1.5, 1.3, 1.2, "hull_black")
	# a red stripe and a scorched rail
	for side in (-1, 1):
		tube(p, "hull_red", [(x, side * (half + 0.03), sh - dp * 0.28) for x, half, dp, sh in secs[1:-1]], 0.07, n=5)
		tube(p, "charred", [(x, side * half, sh + 0.04) for x, half, dp, sh in secs], 0.07, n=5)
		for x, half, dp, sh in secs[2:-2:2]:
			cyl(p, "charred", 0.05, 0.35, (x, side * half, sh), n=5)
	deck = [(x, -half * 0.96) for x, half, dp, sh in secs] + [(x, half * 0.96) for x, half, dp, sh in reversed(secs)]
	poly_prism(p, "wood_dark", deck, 0.08, loc=(0, 0, 1.1))
	# a raised stern castle with a burning lantern on a pole
	box(p, "hull_black", (1.8, 1.9, 0.9), (-L / 2 + 1.5, 0, 1.6), bevel=0.05)
	box(p, "hull_red", (1.85, 1.95, 0.12), (-L / 2 + 1.5, 0, 2.05), bevel=0.02)
	for k in range(3):
		box(p, "fire", (0.22, 0.04, 0.28), (-L / 2 + 0.9 + k * 0.55, -0.97, 1.6), bevel=0.01)
	_brazier(p, (-L / 2 + 1.0, 0, 2.1), 1.1)
	_brazier(p, (L / 2 - 1.4, 0, 1.2), 0.9)
	# a bowsprit with a tattered pennant
	tube(p, "wood_dark", [(L / 2 - 0.8, 0, 1.6), (L / 2 + 1.6, 0, 2.4)], 0.07, n=6)
	# masts, yards and torn, burning sails
	for mx, h, w, seed in ((1.2, 7.0, 3.6, 11), (-1.6, 6.0, 3.0, 12)):
		cyl(p, "wood_dark", 0.13, h, (mx, 0, 1.15), r2=0.09, n=8)
		sp = "sail%d" % seed
		part(sp, p, pivot=(mx, 0, 1.15 + h * 0.88))
		at = _torn_sail(sp, "sail_ash", -w * 0.5, w * 0.5, 1.15 + h * 0.5, 1.15 + h * 0.87, mx, 0.45, seed)
		for yz, yw in ((1.15 + h * 0.88, w * 1.05), (1.15 + h * 0.49, w * 1.1)):
			tube(p, "wood_dark", [at(0.1, -yw / 2, yz), at(0.1, yw / 2, yz)], 0.06, n=6)
		_brazier(p, (mx, 0, 1.15 + h + 0.05), 0.6)
		# shrouds down to the rail
		for side in (-1, 1):
			for k in range(3):
				rope(p, [(mx, 0, 1.15 + h * 0.92), (mx + (k - 1) * 0.6, side * 1.4, 1.3)], 0.02)
	# a black flag with a red slash
	part("flag", p, pivot=(1.2, 0, 8.3))
	sheet("flag", "charred", [(0, 0), (1.0, -0.05), (0.85, -0.3), (1.05, -0.62), (0, -0.6)], loc=(1.2, 0, 8.3), rot=(0, 0, 0))
	box("flag", "hull_red", (0.6, 0.03, 0.08), (1.6, 0, 8.0), rot=(0, 30, 0), bevel=0.0)
	build_objects()
	anims({
		"sail": (32, {
			"sail11": lambda ph: (None, (S(ph) * 3.0, 0, 0), None),
			"sail12": lambda ph: (None, (S(ph, 1, 0.3) * 3.5, 0, 0), None),
			"flag": lambda ph: (None, (0, 0, S(ph, 2) * 12.0), None),
		}),
	}, n=16)
	export("raider_ship", ao_dist=0.6)


def flare():
	reset(902)
	part("f")
	cyl("f", "flare_red", 0.07, 0.32, (0, 0, -0.16), n=8)
	cone("f", "brass", 0.07, 0.1, (0, 0, 0.16), n=8)
	sphere("f", "fire_core", 0.13, (0, 0, -0.2), seg=8, rings=6)
	build_objects()
	export("flare", ao=False)


def trader_boat():
	"""Old Wen's barge: broad and slow, stacked with crates and oil barrels under a canopy,
	strung with clean lanterns so every boat on the water can see her coming"""
	reset(903)
	p = "boat"
	part(p)
	L = 6.0
	secs = _hull(p, L, 1.35, 0.8, 0.75, "teal")
	for side in (-1, 1):
		tube(p, "brass_old", [(x, side * half, sh + 0.04) for x, half, dp, sh in secs], 0.05, n=5)
		tube(p, "wood_dark", [(x, side * (half + 0.02), sh - dp * 0.4) for x, half, dp, sh in secs[1:-1]], 0.03, n=4)
	box(p, "wood", (L * 0.84, 2.2, 0.06), (0, 0, 0.7), bevel=0.02)
	# canopy on four posts
	for x in (-1.6, 0.6):
		for y in (-0.85, 0.85):
			cyl(p, "wood_dark", 0.05, 1.7, (x, y, 0.72), n=6)
	box(p, "teal_cloth", (2.9, 2.0, 0.06), (-0.5, 0, 2.44), bevel=0.02)
	for k in range(4):
		box(p, "cream", (2.9, 0.12, 0.065), (-0.5, -0.75 + k * 0.5, 2.445), bevel=0.0)
	for x in (-1.9, 0.9):
		for k in range(5):
			box(p, "cream", (0.08, 0.3, 0.12), (x, -0.8 + k * 0.4, 2.36), bevel=0.01)
	# cargo
	for (x, y, s_) in ((-1.2, -0.4, 0.55), (-1.2, 0.4, 0.5), (-0.5, 0.45, 0.45), (-1.2, 0.0, 0.4)):
		box(p, "wood", (s_, s_, s_), (x, y, 0.73 + s_ / 2 + (0.5 if s_ == 0.4 else 0.0)), bevel=0.02)
		box(p, "brass_old", (s_ + 0.02, 0.04, s_ * 0.2), (x, y - s_ / 2, 0.73 + s_ / 2 + (0.5 if s_ == 0.4 else 0.0)), bevel=0.005)
	for (x, y) in ((0.2, -0.5), (0.2, 0.0), (0.7, -0.5)):
		lathe(p, "wood", [(0.0, 0.0), (0.22, 0.0), (0.27, 0.25), (0.22, 0.5), (0.0, 0.5)], loc=(x, y, 0.73), n=14)
		for z in (0.08, 0.42):
			torus(p, "iron", 0.235, 0.015, (x, y, 0.73 + z), seg=14, segr=4)
	# a string of lanterns along the canopy edges and one on a bow pole
	for side in (-1, 1):
		for k in range(4):
			lantern(p, (-1.7 + k * 0.85, side * 0.98, 2.12), 0.7)
	tube(p, "wood_dark", [(L / 2 - 0.7, 0, 0.9), (L / 2 + 0.3, 0, 1.9)], 0.04, n=5)
	lantern(p, (L / 2 + 0.3, 0, 1.55), 1.1)
	# oars shipped along the sides
	for side in (-1, 1):
		tube(p, "wood", [(-2.2, side * 1.25, 0.85), (1.8, side * 1.3, 0.95)], 0.035, n=5)
	build_objects()
	export("trader_boat", ao_dist=0.5)


ALL = {"raider_ship": raider_ship, "flare": flare, "trader_boat": trader_boat}

if __name__ == "__main__":
	which = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["all"]
	for k, fn in ALL.items():
		if "all" in which or k in which:
			fn()
