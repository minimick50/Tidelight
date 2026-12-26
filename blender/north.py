"""The creatures of chapter 4, out of the drowned town in the north: the Ramhead, the Glassback and its Splinters, the Empty Suit, the Shard Tern,
the Kelpwife, the Arch Strider, and the First Keeper himself. No lamp on any of them is lit: what glows is what is wrong with them.
Front = -Y, feet on the ground; flyers hang at the height they are modelled at."""
from kit import *
import kit
import critter
from critter import *
from creatures import crab_walk_spec, feet
from towers import beam, bolt, wave, lashing, around, star
from towers2 import anchor
from deep import dead_lantern, ribbons, stalk
from storm import membrane, shard, band, wisps, billow, bone
from people import boots, cloth, walk_spec, limbs
from skin import Skin, mix, step, dye

kit.PAL.update({
	"cloth_skin": ((0.40, 0.40, 0.42), 0.90, 0.0, None, 0, 0.0),
	"scarf_blood": ((0.42, 0.055, 0.045), 0.85, 0.0, None, 0, 0.0),
	"crystal_dark": ((0.070, 0.055, 0.150), 0.12, 0.30, (0.16, 0.06, 0.44), 0.22, 0.0),
	"crystal_mid": ((0.160, 0.115, 0.330), 0.12, 0.25, (0.28, 0.11, 0.74), 0.40, 0.0),
	"crystal_edge": ((0.370, 0.270, 0.640), 0.14, 0.15, (0.46, 0.22, 1.00), 0.80, 0.0),
	"crystal_core": ((0.560, 0.330, 0.960), 0.30, 0.0, (0.56, 0.22, 1.00), 1.70, 0.0),
	"fissure":    ((0.330, 0.170, 0.600), 0.40, 0.0, (0.48, 0.16, 0.98), 0.95, 0.0),
	"kelp":       ((0.185, 0.245, 0.075), 0.80, 0.0, None, 0, 0.0),
	"statue":     ((0.355, 0.375, 0.345), 0.94, 0.0, None, 0, 0.85),
	"statue_pale": ((0.560, 0.535, 0.470), 0.94, 0.0, None, 0, 0.60),
	"statue_moss": ((0.330, 0.330, 0.090), 0.95, 0.0, None, 0, 1.0),
	"statue_dark": ((0.195, 0.222, 0.225), 0.94, 0.0, None, 0, 0.90),
	"wood_cream": ((0.640, 0.575, 0.440), 0.88, 0.0, None, 0, 0.0),
	"wood_blue":  ((0.095, 0.205, 0.270), 0.88, 0.0, None, 0, 0.0),
	"canvas_old": ((0.420, 0.375, 0.285), 0.95, 0.0, None, 0, 0.15),
	"canvas_patch": ((0.300, 0.285, 0.240), 0.95, 0.0, None, 0, 0.10),
	"lead":       ((0.215, 0.225, 0.240), 0.62, 0.25, None, 0, 0.0),
	"rubber":     ((0.075, 0.070, 0.070), 0.70, 0.0, None, 0, 0.0),
	"gloom":      ((0.130, 0.060, 0.260), 0.10, 0.0, (0.34, 0.12, 0.90), 1.00, 0.0),
	"kelp_deep":  ((0.082, 0.130, 0.072), 0.70, 0.0, None, 0, 0.0),
	"kelp_wine":  ((0.170, 0.075, 0.125), 0.70, 0.0, None, 0, 0.0),
	"mask":       ((0.860, 0.790, 0.680), 0.50, 0.0, (0.40, 0.36, 0.34), 0.16, 0.0),
	"mask_lip":   ((0.460, 0.165, 0.150), 0.60, 0.0, None, 0, 0.0),
})
DARK = ("crystal_dark", "crystal_mid", "crystal_edge", "crystal_core")


def crystal(p, a, d, L, r, mats=DARK, n=6, core=True, seed=None):
	"""one hexagonal crystal growing from a along d, with a slanting point. Its sides catch the light differently, and something shines at its foot"""
	a, d = V(a), V(d).normalized()
	s = d.cross(V(0, 0, 1) if abs(d.z) < 0.9 else V(1, 0, 0)).normalized()
	t = d.cross(s)
	turn = rnd(0, 6.28) if seed is None else seed
	k = [rnd(0.82, 1.18) for _ in range(n)]
	lean = (rnd(-0.35, 0.35), rnd(-0.35, 0.35))
	hi, wi = rnd(0.62, 0.74), rnd(0.86, 0.98)
	rows = []
	for q, w in ((-0.12, 0.72), (0.18, 1.0), (hi, wi)):
		rows.append([a + d * (L * q + (r * 0.5 * (math.cos(turn + i * 6.283 / n) * lean[0] + math.sin(turn + i * 6.283 / n) * lean[1]) if q > 0.5 else 0))
			+ (s * math.cos(turn + i * 6.283 / n) + t * math.sin(turn + i * 6.283 / n)) * r * w * k[i] for i in range(n)])
	tip = a + d * L + (s * lean[0] + t * lean[1]) * r * 0.7
	shade = [[0, 1, 0, 0, 2, 1][i % 6] for i in range(n)]
	for m in range(3):
		bm = bmesh.new()
		for i in range(n):
			i1 = (i + 1) % n
			if shade[i] == m:
				for w in range(2):
					bm.faces.new([bm.verts.new(q) for q in (rows[w][i], rows[w][i1], rows[w + 1][i1], rows[w + 1][i])])
			if (shade[i] + 1) % 3 == m:
				bm.faces.new([bm.verts.new(q) for q in (rows[2][i], rows[2][i1], tip)])
		if not bm.faces:
			bm.free()
			continue
		mid = a + d * L * 0.45
		for f in list(bm.faces):
			c = f.calc_center_median()
			f.normal_update()
			if f.normal.dot(c - (a + d * (c - a).dot(d))) < 0:
				f.normal_flip()
		kit._put(p, bm, mats[m], (0, 0, 0), (0, 0, 0), rnd(0.8, 1.25), False)
	# a bright edge up two of its corners
	for i in (1, 1 + n // 2):
		tube(p, mats[2], [rows[0][i % n], rows[1][i % n], rows[2][i % n], rows[2][i % n].lerp(tip, 0.9)], [r * 0.05, r * 0.05, r * 0.05, r * 0.012], n=4)
	if core:
		sphere(p, mats[3], r * 0.62, a + d * r * 0.10, scale=(1, 1, 0.8), seg=8, rings=5)


def cluster(p, c, d, s, n=6, spread=0.75, mats=DARK, r=0.17, core=True):
	"""a tall one in the middle and shorter ones leaning away from it"""
	c, d = V(c), V(d).normalized()
	u = d.cross(V(0, 0, 1) if abs(d.z) < 0.9 else V(1, 0, 0)).normalized()
	v = d.cross(u)
	crystal(p, c, d + u * rnd(-0.08, 0.08), s, s * r, mats, core=core)
	for k in range(n - 1):
		a = k * 6.283 / (n - 1) + rnd(-0.3, 0.3)
		o = u * math.cos(a) + v * math.sin(a)
		L = s * rnd(0.42, 0.78)
		crystal(p, c + o * s * rnd(0.10, 0.20), d + o * spread * rnd(0.6, 1.25), L, L * r * rnd(0.95, 1.3), mats, core=False)


def spiral(c, out, r0, r1, turns, wide, n=26, start=0.0):
	"""the curl of a ram's horn: points winding in towards c while they move out along out"""
	c, out = V(c), V(out).normalized()
	u = V(0, 1, 0)
	w = out.cross(u).normalized()
	if w.z < 0:
		w = -w
	pts = []
	for i in range(n + 1):
		t = i / n
		a = start + t * turns * 6.283
		r = r0 + (r1 - r0) * t ** 0.85
		pts.append(c + (u * math.cos(a) + w * math.sin(a)) * r + out * wide * t)
	return pts


# ------------------------------------------------------------------ Ramhead
def ramhead():
	"""a crab that wears the bow of a ship, with a carved ram at the stem: it lowers its head and runs at whatever is shooting at it"""
	reset(600)
	part("root")
	part("body", "root", (0, 0.10, 0.80))
	b = "body"
	c = V(0, 0.34, 0.80)
	sphere(b, "shell_dark", 1.0, c, scale=(0.72, 0.78, 0.36), seg=20, rings=11)
	cracked(b, Dome(c, (0.78, 0.84, 0.44)), 20, [("shell_red", 3), ("shell_orange", 1.2), ("shell_dark", 0.8)], thick=0.09, gap=0.016, sub=3, rough=0.024)
	barn_patch(b, Dome(c, (0.80, 0.86, 0.48)), (0.5, 0.7, 0.8), 8, 0.095, 0.24)
	barn_patch(b, Dome(c, (0.80, 0.86, 0.48)), (-0.6, 0.4, 0.8), 6, 0.085, 0.22)
	# the bow: strakes each side sweeping in to the stem, taller at the front
	part("bow", "body", (0, -0.05, 0.95))
	h = "bow"
	rows = 7
	def at(t, j, sx, lift=0.0):
		"""t from the back (0) to the stem (1), j from the keel (0) up to the rail"""
		f = j / rows
		t = min(1.0, t)
		w = (0.34 + 0.66 * f ** 0.6) * (1 - max(0.0, t) ** 2.2) ** 0.62
		x = sx * (0.98 * w + 0.035)
		y = 0.42 - t * (1.42 + 0.34 * f)
		z = 0.26 + 1.12 * f + 0.30 * t ** 2 * f - 0.05 * (1 - t)
		return V(x + sx * lift * (1 - t * 0.5), y - lift * t, z)
	mats = ["wood_blue", "wood_blue", "plank_teal", "wood_blue", "wood_cream", "wood_blue", "timber_dark"]
	for sx in (-1, 1):
		for j in range(rows):
			t0 = [0.12, 0.0, 0.05, -0.02, 0.10, 0.0, 0.04][j] + rnd(-0.03, 0.05)
			n_ = 9
			pts = [at(t0 + (1 - t0) * i / n_, j + 0.5, sx) for i in range(n_ + 1)]
			nr = []
			for i in range(n_ + 1):
				t = t0 + (1 - t0) * i / n_
				e = (at(min(1, t + 0.02), j + 0.5, sx) - at(max(0, t - 0.02), j + 0.5, sx)).normalized()
				up = V(0, 0, 1)
				o = e.cross(up) * (1 if sx < 0 else -1)
				nr.append((o + V(0, 0, -0.25)).normalized() if o.length > 0.01 else V(0, -1, 0))
			slab(h, mats[j], pts, nr, 0.200, 0.055, 0.05, rnd(0.82, 1.15))
		# ribs showing where planks are gone, a wale, and rail posts
		for t in (0.10, 0.34, 0.58):
			slab(h, "timber", [at(t, q, sx, -0.045) for q in (0.2, 2.5, 5.0, 7.3)], (sx, -0.3, 0), 0.10, 0.05, 0.02)
			beam(h, at(t, 6.9, sx), at(t, 6.9, sx) + V(0, 0, 0.24), 0.075, 0.075, "timber")
		slab(h, "timber", [at(t, 7.0, sx) + V(0, 0, 0.24) for t in (0.02, 0.2, 0.4, 0.62)], (0, 0, 1), 0.11, 0.055, 0.05)
		slab(h, "brass_dull", [at(i / 9, 3.95, sx, 0.052) for i in range(1, 10)], [V(sx, -0.4 - i * 0.05, 0) for i in range(9)], 0.060, 0.030)
		for i in range(1, 8):
			sphere(h, "brass", 0.022, at(i / 8.5, 3.95, sx, 0.092), seg=5, rings=4)
		# an eye-shaped hawse hole with a chain out of it
		q = at(0.70, 5.0, sx, 0.062)
		d = V(sx * 0.80, -0.60, 0)
		torus(h, "brass_dull", 0.105, 0.034, q, rot=rot_to(d), seg=16, segr=6)
		cyl(h, "black", 0.10, 0.02, q - d * 0.005, rot=rot_to(d), n=14)
		chain(h, [q + d * 0.04, q + d * 0.10 + V(0, 0, -0.22), at(0.40, 3.4, sx, 0.14), at(0.12, 4.6, sx, 0.10)], 0.050, 0.016, "bronze")
		weed(h, at(0.25, 6.9, sx, 0.05), 0.75, 4, (sx * 0.12, 0, 0), 0.14)
	sphere(h, "fissure", 1.0, (0, -0.02, 1.02), scale=(0.62, 0.60, 0.16), seg=16, rings=8)
	for k in range(9):
		x = (k - 4) * 0.195
		y1 = min(0.40, 0.40)
		y0 = -1.00 * math.sqrt(max(0.02, 1 - (abs(x) / 0.98) ** 2)) - 0.04
		zz = lambda y: 1.31 + 0.12 * max(0.0, -y) ** 2 - 0.05 * abs(x)
		cut = {3: (-0.42, 0.02), 4: (-0.52, 0.10), 5: (-0.30, -0.02), 1: (0.10, 0.40)}.get(k)
		runs = [(y0, y1)] if cut is None else [(y0, cut[0]), (cut[1], y1)]
		for a_, b_ in runs:
			if b_ - a_ > 0.12:
				slab(h, ["wood", "driftwood", "timber"][k % 3], [V(x, a_ + (b_ - a_) * q, zz(a_ + (b_ - a_) * q)) for q in (0, 0.33, 0.66, 1)], (0, 0, 1), 0.182, 0.045, 0.05, rnd(0.80, 1.12))
	for sx in (-1, 1):
		slab(h, "timber_dark", [V(sx * 0.86, 0.34, 1.33), V(sx * 0.40, 0.40, 1.36), V(0, 0.42, 1.36)], (0, 0.2, 1), 0.10, 0.09, 0.04)
	lathe(h, "timber", [(0.13, 0.0), (0.12, 0.07), (0.085, 0.13), (0.085, 0.26), (0.13, 0.30), (0.14, 0.37), (0.0, 0.39)], (0.46, 0.12, 1.33), n=10, smooth=False)
	for k in range(4):
		a = k * math.pi / 2 + 0.4
		tube(h, "wood_dark", [V(0.46, 0.12, 1.665), V(0.46 + math.cos(a) * 0.30, 0.12 + math.sin(a) * 0.30, 1.675)], 0.022, n=5)
	for k in range(3):
		torus(h, "rope", 0.155 - 0.018 * k, 0.030, (-0.50, 0.10, 1.35 + 0.045 * k), seg=18, segr=5)
	barn_patch(h, Dome((0, -0.2, 1.1), (0.9, 1.0, 0.30)), (-0.45, -0.25, 1), 6, 0.075, 0.20)
	tusk(h, [V(0, -0.62, 1.42), V(0.03, -0.80, 1.78), V(0.05, -0.92, 2.06)], 0.085, "timber", "timber_dark", 0.5, 7)
	# the stem post and, low down, the iron it hits things with
	stem = [V(0, -1.00, 0.22), V(0, -1.16, 0.62), V(0, -1.30, 1.10), V(0, -1.40, 1.55)]
	slab(h, "timber", stem, (0, -1, 0.1), [0.17, 0.18, 0.18, 0.20], 0.15, 0.02)
	lathe(h, "iron", [(0.0, 0.62), (0.055, 0.56), (0.085, 0.40), (0.15, 0.16), (0.19, 0.02), (0.19, -0.16), (0.0, -0.18)], (0, -1.18, 0.56), n=8, rot=(97, 0, 0), smooth=False)
	for sg in (-1, 1):
		slab(h, "iron", [V(sg * 0.10, -1.14, 0.56), V(sg * 0.13, -1.42, 0.56), V(sg * 0.02, -1.72, 0.52)], (0, 0, 1), [0.14, 0.13, 0.03], 0.08, 0.0)
		slab(h, "iron", [V(sg * 0.13, -1.05, 0.56), V(sg * 0.46, -0.72, 0.58), V(sg * 0.68, -0.34, 0.60)], (sg * 0.7, -0.6, 0), 0.13, 0.05, 0.02)
		for t in (0.2, 0.55, 0.9):
			sphere(h, "steel", 0.026, V(sg * 0.13, -1.05, 0.56).lerp(V(sg * 0.68, -0.34, 0.60), t) + V(sg * 0.045, -0.04, 0), seg=6, rings=4)
	torus(h, "brass_dull", 0.20, 0.035, (0, -1.22, 0.555), rot=(97, 0, 0), seg=16, segr=6)
	# the ram: a carved head on the stem with great gilded horns that curl out to the sides
	hd = V(0, -1.40, 1.80)
	neck = [hd + V(0, 0.34, -0.22), hd + V(0, 0.16, 0.02), hd + V(0, -0.02, 0.09), hd + V(0, -0.22, 0.03), hd + V(0, -0.42, -0.12), hd + V(0, -0.58, -0.26), hd + V(0, -0.66, -0.34)]
	tube(h, "timber", neck, [0.20, 0.235, 0.235, 0.205, 0.155, 0.130, 0.075], n=12)
	slab(h, "wood_cream", [hd + V(0, -0.02, 0.310), hd + V(0, -0.24, 0.225), hd + V(0, -0.44, 0.035), hd + V(0, -0.60, -0.120)], (0, -0.55, 1), [0.15, 0.13, 0.09, 0.10], 0.035, 0.0)
	tube(h, "timber_dark", [hd + V(0, -0.14, -0.17), hd + V(0, -0.36, -0.29), hd + V(0, -0.54, -0.40)], [0.12, 0.095, 0.055], n=9)
	tuft = [(0.0, 0.10), (0.10, 0.06), (-0.10, 0.06), (0.05, -0.02), (-0.05, -0.02)]
	for tx, ty in tuft:
		sphere(h, "timber_dark", 0.075, hd + V(tx, 0.10 + ty, 0.285), seg=8, rings=6)
	for sx in (-1, 1):
		d = V(sx * 0.62, -0.62, 0.55).normalized()
		e = hd + V(sx * 0.155, -0.205, 0.100)
		sphere(h, "timber_dark", 1.0, e, scale=(0.080, 0.095, 0.075), seg=10, rings=7)
		sphere(h, "eye", 1.0, e + d * 0.045, scale=(0.046, 0.062, 0.046), seg=10, rings=7)
		slab(h, "timber_dark", [hd + V(sx * 0.06, -0.10, 0.23), hd + V(sx * 0.17, -0.20, 0.20), hd + V(sx * 0.17, -0.32, 0.08)], (sx * 0.5, -0.2, 1), [0.05, 0.075, 0.03], 0.045, 0.0)
		sphere(h, "black", 0.028, hd + V(sx * 0.060, -0.690, -0.270), seg=6, rings=4)
		# the horn starts at the crown, sweeps back and out, then round and forward again
		ax = V(sx * 0.70, -0.30, 0.65).normalized()
		u = V(sx * -0.45, 0.35, 0.65)
		u = (u - ax * u.dot(ax)).normalized()
		w = ax.cross(u) * (1 if sx < 0 else -1)
		cc = hd + V(sx * 0.42, 0.12, 0.02)
		hp, rs = [], []
		for i in range(33):
			t = i / 32
			m = -0.55 + t * 1.42 * 6.283
			r_ = 0.40 * (1 - 0.70 * t ** 0.9)
			hp.append(cc + (u * math.cos(m) + w * math.sin(m)) * r_ + ax * 0.26 * t)
			rs.append(0.140 * (1 - 0.86 * t ** 1.2))
		tube(h, "brass_dull", hp, rs, n=10)
		tube(h, "brass_dull", [hd + V(sx * 0.10, 0.02, 0.20), hp[0].lerp(hd + V(sx * 0.10, 0.02, 0.20), 0.5), hp[0]], [0.13, 0.14, 0.14], n=10)
		for i in range(1, 29, 2):
			dd = (hp[i + 1] - hp[i - 1]).normalized()
			torus(h, "brass_old" if i % 4 == 1 else "brass", rs[i] * 0.99, rs[i] * 0.16, hp[i], rot=rot_to(dd), seg=14, segr=4)
		slab(h, "timber", [hd + V(sx * 0.17, -0.02, 0.02), hd + V(sx * 0.36, -0.10, -0.06), hd + V(sx * 0.48, -0.16, -0.16)], (0, -0.6, 0.8), [0.09, 0.12, 0.03], 0.035, 0.0)
	# gilding on the collar where it meets the stem, a scroll down each side
	for k in range(7):
		a = math.radians(-90 + (k - 3) * 34)
		slab(h, "brass" if k % 2 else "wood_cream", [hd + V(math.cos(a) * 0.23, 0.10 + math.sin(a) * 0.14, -0.20), hd + V(math.cos(a) * 0.28, 0.12 + math.sin(a) * 0.18, -0.46)], (math.cos(a), math.sin(a), 0.1), [0.11, 0.04], 0.035, 0.0)
	# a dead lantern slung from the rail and the violet it leaks
	chain(h, [at(0.30, 6.9, -1) + V(-0.02, 0, 0.22), at(0.30, 6.9, -1) + V(-0.13, 0, 0.02)], 0.035, 0.011, "bronze")
	dead_lantern(h, at(0.30, 6.9, -1) + V(-0.13, 0, 0.06), 1.15, "glass_dead")
	barn_patch(h, Dome((0, -0.35, 0.60), (0.90, 1.0, 0.60)), (0.9, -0.35, 0.10), 8, 0.085, 0.26)
	barn_patch(h, Dome((0, -0.35, 0.60), (0.90, 1.0, 0.60)), (-0.9, -0.55, -0.1), 7, 0.080, 0.24)
	coral_fan(h, at(0.52, 1.6, 1, 0.05), (0.8, -0.5, 0.3), 0.26, "coral_violet", 5)
	for sx in (-1, 1):
		wisps(b, (sx * 0.4, 1.0, 0.85), 3, 0.7, (sx * 0.15, 1, 0.1), 0.05, spread=0.2)
	legs = []
	for side in (-1, 1):
		for i, (ang, reach, r) in enumerate(((4, 1.05, 0.140), (32, 1.08, 0.138), (60, 1.02, 0.128))):
			nm = "leg_%s%d" % ("L" if side < 0 else "R", i)
			out = leg(nm, "body", (side * 0.56, 0.18 + i * 0.26, 0.76), side, ang, reach, r, 0.40, mats=("shell_red", "shell_teal"), rim="shell_gold")
			legs.append((nm, side, out))
	build_objects()
	sp = crab_walk_spec("ramhead", legs, [], bob=0.05, step=16, lift=16)
	for nm in ("walk", "idle"):
		sp[nm][1]["bow"] = lambda ph: (None, (S(ph, 2.0, 0.1), S(ph, 1.6), 0), None)
	run = dict(sp["walk"][1])
	run["body"] = lambda ph: ((0, 0, abs(S(ph * 2, 0.07))), (7 + S(ph * 2, 3), S(ph, 4), 0), None)
	run.update(feet(legs, run["body"], 22, 24))
	run["bow"] = lambda ph: (None, (15 + S(ph * 2, 2), 0, 0), None)
	rear = {nm: (lambda ph: (None, None, None)) for nm, _, _ in legs}
	rear["body"] = lambda ph: ((0, 0.10, 0.10), (-15 + S(ph * 2, 2.5), S(ph * 3, 2), 0), None)
	rear["bow"] = lambda ph: (None, (-11 + S(ph * 2, 3), 0, 0), None)
	for i, (nm, side, out) in enumerate(legs):
		if i % 3 == 0:
			rear[nm] = lambda ph, side=side: (None, (0, side * (-26 + S(ph * 2, 8)), side * -8), None)
	sp["charge"] = (9, run)
	sp["rear"] = (20, rear)
	anims(sp)
	export("ramhead", ao_dist=0.45)


# ------------------------------------------------------------------ Glassback and its Splinters
def glassback():
	"""a hermit crab whose shell has turned to dark crystal. Light runs off it; when it breaks, the pieces get up and go on"""
	reset(601)
	part("root")
	part("body", "root", (0, 0, 0.62))
	b = "body"
	c = V(0, 0.18, 0.72)
	sphere(b, "fissure", 1.0, c, scale=(0.55, 0.57, 0.40), seg=18, rings=11)
	cracked(b, Dome(c, (0.62, 0.64, 0.46)), 17, [("crystal_mid", 2), ("crystal_dark", 2), ("shell_salt", 1.6)], thick=0.10, gap=0.020, sub=3, rough=0.03, warp=0.5, smooth=False)
	# what grows on it: a great leaning cluster and smaller ones round the back
	cluster(b, c + V(0.02, 0.10, 0.34), (0.10, 0.34, 1), 1.18, 7, 0.75, r=0.165)
	for d, s in (((-0.85, 0.20, 0.75), 0.62), ((0.90, 0.15, 0.70), 0.56), ((-0.45, 0.95, 0.60), 0.66), ((0.55, 0.90, 0.55), 0.58), ((-0.40, -0.55, 0.95), 0.40), ((0.45, -0.50, 0.95), 0.44)):
		q = Dome(c, (0.60, 0.62, 0.44)).u(d, 0.95)
		cluster(b, q, d, s, 4, 0.55, r=0.17, core=False)
	# rags of the old life: a rope that held something, barnacles, weed
	rope(b, [Dome(c, (0.70, 0.72, 0.52)).u((math.cos(a), math.sin(a) * 0.9, 0.10 + 0.16 * math.sin(a * 2)), 1.0) for a in [i * 6.283 / 18 for i in range(19)]], 0.030)
	barn_patch(b, Dome(c, (0.66, 0.68, 0.50)), (0.7, -0.6, 0.25), 6, 0.075, 0.18)
	barn_patch(b, Dome(c, (0.66, 0.68, 0.50)), (-0.8, -0.4, 0.1), 5, 0.070, 0.16)
	for sx in (-1, 1):
		weed(b, (sx * 0.55, 0.10, 0.66), 0.48, 3, (sx * 0.12, 0, 0), 0.11)
	# head and eyes, out from under the front
	sphere(b, "shell_dark", 1.0, (0, -0.42, 0.52), scale=(0.34, 0.30, 0.20), seg=14, rings=9)
	slab(b, "shell_plum", [V(0, -0.20, 0.76), V(0, -0.48, 0.70), V(0, -0.72, 0.54)], (0, -0.5, 1), [0.46, 0.44, 0.16], 0.07, 0.02)
	for sx in (-1, 1):
		tube(b, "shell_plum", [V(sx * 0.13, -0.56, 0.64), V(sx * 0.17, -0.72, 0.80)], [0.050, 0.044], n=7)
		sphere(b, "eye", 0.088, (sx * 0.175, -0.755, 0.86), seg=12, rings=8)
		tube(b, "shell_plum", bez(V(sx * 0.08, -0.66, 0.56), V(sx * 0.22, -1.02, 0.72), V(sx * 0.44, -1.24, 0.46), 7), [0.022 * (1 - i / 9) for i in range(8)], n=4)
	legs = []
	for side in (-1, 1):
		for i, (ang, reach, r) in enumerate(((-6, 0.82, 0.100), (24, 0.86, 0.098), (52, 0.80, 0.090))):
			nm = "leg_%s%d" % ("L" if side < 0 else "R", i)
			out = leg(nm, "body", (side * 0.36, -0.20 + i * 0.18, 0.50), side, ang, reach, r, 0.28, mats=("shell_plum", "shell_salt"), rim="shell_bone")
			legs.append((nm, side, out))
			if i < 2:
				crystal(nm, V(side * 0.36, -0.20 + i * 0.18, 0.50) + out * reach * 0.52 + V(0, 0, 0.36), V(out.x * 0.5, out.y * 0.5, 1), 0.26, 0.055, core=False)
	claws = []
	for side, s in ((-1, 0.74), (1, 0.54)):
		cn = "claw_" + ("L" if side < 0 else "R")
		pincer(cn, "body", (side * 0.32, -0.46, 0.52), (side * 0.52, -0.86, 0.36), side, s, yaw=side * -8, tilt=-5, mats=("shell_plum", "crystal_dark"), rim="shell_bone", teeth=4, armour=12, seg=9, core="fissure")
		claws.append((cn, side))
	build_objects()
	anims(crab_walk_spec("glassback", legs, claws, bob=0.035, step=16, lift=18), n=16)
	export("glassback", ao_dist=0.35)


def splinter():
	"""a piece of it that got up again"""
	reset(602)
	part("root")
	part("body", "root", (0, 0, 0.42))
	b = "body"
	crystal(b, (0, 0.04, 0.36), (0.10, 0.26, 1), 0.86, 0.185)
	crystal(b, (0.13, 0.0, 0.38), (0.75, 0.0, 1), 0.44, 0.095, core=False)
	crystal(b, (-0.13, 0.10, 0.38), (-0.70, 0.45, 1), 0.50, 0.100, core=False)
	crystal(b, (0.0, -0.12, 0.40), (0.0, -0.85, 0.8), 0.30, 0.080, core=False)
	sphere(b, "shell_dark", 1.0, (0, 0.02, 0.38), scale=(0.22, 0.20, 0.15), seg=12, rings=8)
	sphere(b, "eye", 0.070, (0.0, -0.185, 0.42), seg=12, rings=8)
	torus(b, "shell_plum", 0.080, 0.026, (0, -0.175, 0.42), rot=(80, 0, 0), seg=14, segr=5)
	legs = []
	for side in (-1, 1):
		for i, (ang, reach, r) in enumerate(((-24, 0.42, 0.046), (40, 0.42, 0.044))):
			nm = "leg_%s%d" % ("L" if side < 0 else "R", i)
			out = leg(nm, "body", (side * 0.12, -0.04 + i * 0.12, 0.34), side, ang, reach, r, 0.20, mats=("shell_plum", "crystal_dark"), plate=False)
			legs.append((nm, side, out))
	build_objects()
	anims(crab_walk_spec("splinter", legs, [], bob=0.05, step=24, lift=26), n=16)
	export("splinter", ao_dist=0.2)


# ------------------------------------------------------------------ the Empty Suit
def suit():
	"""a diver's dress with nobody in it: the sea walks about in it instead. It falls down, and unless a light finds it, it gets up again"""
	reset(603)
	part("root")
	hip = 0.72
	for sd, nm in ((-1, "L"), (1, "R")):
		x = sd * 0.185
		ln, sn = "leg_" + nm, "shin_" + nm
		part(ln, "root", (x, 0, hip))
		tube(ln, "canvas_old", [(x, 0, hip + 0.06), (x * 1.08, -0.02, hip - 0.12), (x * 1.04, 0, 0.38)], [0.170, 0.182, 0.150], n=11)
		for k in range(3):
			torus(ln, "canvas_old", 0.165 - 0.006 * k, 0.026, (x * 1.06, -0.01, hip - 0.06 - 0.09 * k), rot=(rnd(-10, 10), rnd(-10, 10), 0), seg=13, segr=5, tint=0.82)
		part(sn, ln, (x, 0, 0.40))
		tube(sn, "canvas_old", [(x, 0, 0.42), (x, 0.01, 0.30), (x, 0.015, 0.20)], [0.150, 0.158, 0.128], n=11, tint=0.9)
		box(sn, "canvas_patch", (0.15, 0.05, 0.13), (x, -0.135, 0.33), (6, 0, rnd(-12, 12)), bevel=0.01)
		for k in range(2):
			torus(sn, "leather", 0.142, 0.020, (x, 0.01, 0.215 + 0.06 * k), seg=14, segr=5)
		# lead boots with brass toes
		boots(sn, x, 1.55, 0.0, "leather")
		box(sn, "lead", (0.33, 0.56, 0.075), (x, -0.045, 0.0), bevel=0.02, base=True)
		sphere(sn, "brass_dull", 1.0, (x, -0.235, 0.10), scale=(0.155, 0.105, 0.105), seg=12, rings=8)
		barn_patch(sn, Dome((x, 0, 0.14), (0.17, 0.24, 0.12)), (sd, 0.2, 0.4), 4, 0.045, 0.10)
	part("body", "root", (0, 0, hip))
	b = "body"
	lathe(b, "canvas_old", [(0.0, 0.62), (0.30, 0.62), (0.375, 0.72), (0.385, 0.86), (0.360, 1.00), (0.385, 1.14), (0.400, 1.28), (0.330, 1.40), (0.0, 1.42)], n=22, scale=(1.0, 0.82, 1.0))
	for k in range(5):
		z = 0.80 + 0.10 * k
		pts = [V(math.cos(a) * 0.385, math.sin(a) * 0.318, z + 0.025 * math.sin(a * 3 + k * 2)) for a in [math.radians(-160 + 140 * i / 10) for i in range(11)]]
		tube(b, "canvas_old", pts, [0.005 + 0.020 * math.sin(math.pi * i / 10) for i in range(11)], n=4, tint=0.8)
	for q, w, h_, rz in ((V(0.23, -0.285, 0.92), 0.17, 0.15, -22), (V(-0.27, -0.255, 1.12), 0.14, 0.17, 26), (V(0.10, 0.31, 1.0), 0.2, 0.2, 170)):
		box(b, "canvas_patch", (w, 0.04, h_), q, (0, rnd(-10, 10), rz), bevel=0.008)
	# the torn place, and what is inside
	slab(b, "gloom", [V(-0.10, -0.318, 0.86), V(-0.04, -0.330, 0.98), V(-0.09, -0.322, 1.10)], (0, -1, 0), [0.02, 0.075, 0.015], 0.012, 0.01)
	# belt of lead weights with a knife in it
	torus(b, "leather", 0.365, 0.036, (0, 0, 0.74), seg=26, segr=6)
	for k in range(9):
		a = k * 6.283 / 9 + 0.35
		box(b, "lead", (0.15, 0.085, 0.13), (math.cos(a) * 0.385, math.sin(a) * 0.325, 0.735), (0, 0, math.degrees(a) + 90), bevel=0.018)
	# corselet: the brass collar with its bolts, a lead heart on the chest
	lathe(b, "brass_dull", [(0.405, 1.22), (0.420, 1.26), (0.385, 1.36), (0.285, 1.45), (0.235, 1.47), (0.235, 1.52)], n=26, scale=(1.05, 0.86, 1.0))
	for k in range(12):
		a = k * 6.283 / 12 + 0.26
		cyl(b, "brass", 0.028, 0.05, (math.cos(a) * 0.410, math.sin(a) * 0.336, 1.285), rot=(0, 0, 0), n=6)
	poly_prism(b, "lead", [(0, -0.15), (0.115, -0.02), (0.13, 0.08), (0.065, 0.125), (0, 0.085), (-0.065, 0.125), (-0.13, 0.08), (-0.115, -0.02)], 0.06, (0, -0.345, 1.08), rot=(82, 0, 0), bevel=0.014)
	tube(b, "leather", [V(-0.13, -0.33, 1.15), V(-0.20, -0.30, 1.30), V(-0.24, -0.20, 1.42)], 0.018, n=5)
	tube(b, "leather", [V(0.13, -0.33, 1.15), V(0.20, -0.30, 1.30), V(0.24, -0.20, 1.42)], 0.018, n=5)
	# the helmet
	part("head", "body", (0, 0, 1.50))
	hd = "head"
	hc = V(0, -0.01, 1.76)
	sphere(hd, "brass_dull", 1.0, hc, scale=(0.315, 0.315, 0.325), seg=26, rings=16)
	cracked(hd, Dome(hc, (0.318, 0.318, 0.328)), 9, [("shell_teal", 1)], thick=0.018, gap=0.09, sub=3, rough=0.02, keep=lambda d: d.z > 0.15 and (d.y > -0.5))
	lathe(hd, "brass", [(0.245, 0.0), (0.270, 0.01), (0.275, 0.05), (0.245, 0.075)], (0, 0, 1.49), n=24, smooth=False)
	for yaw, r in ((0, 0.150), (72, 0.105), (-72, 0.105), (180, 0.0)):
		if r == 0:
			continue
		a = math.radians(-90 + yaw)
		d = V(math.cos(a), math.sin(a), 0.10 if yaw == 0 else 0.05).normalized()
		q = hc + d * 0.285
		rt = rot_to(d)
		lathe(hd, "brass", [(r * 0.86, -0.02), (r * 1.18, -0.02), (r * 1.20, 0.035), (r * 1.02, 0.060), (r * 0.86, 0.045)], q, n=20, rot=rt, smooth=False)
		sphere(hd, "gloom", 1.0, q + d * 0.012, scale=(r * 0.90, r * 0.90, 0.035), rot=rt, seg=16, rings=8)
		u = d.cross(V(0, 0, 1)).normalized()
		w = u.cross(d)
		for k in (-1, 0, 1):
			for g, h_ in ((u, w), (w, u)):
				L = math.sqrt(max(0.05, 1 - (k * 0.52) ** 2)) * r * 0.95
				tube(hd, "brass_old", [q + d * 0.062 + g * k * r * 0.5 - h_ * L, q + d * 0.075 + g * k * r * 0.5, q + d * 0.062 + g * k * r * 0.5 + h_ * L], 0.0105, n=4)
		for k in range(8 if yaw == 0 else 6):
			m = k * 6.283 / (8 if yaw == 0 else 6)
			sphere(hd, "brass", 0.017, q + d * 0.040 + (u * math.cos(m) + w * math.sin(m)) * r * 1.10, seg=5, rings=4)
	# two cold lights where eyes would be, close behind the glass
	for sx in (-1, 1):
		sphere(hd, "eye", 1.0, hc + V(sx * 0.055, -0.315, 0.045), scale=(0.027, 0.014, 0.034), seg=8, rings=6)
	torus(hd, "brass", 0.055, 0.016, hc + V(0, 0, 0.355), rot=(90, 0, 0), seg=14, segr=5)
	cyl(hd, "brass_old", 0.055, 0.06, hc + V(-0.13, 0.24, 0.12), rot=(-60, -25, 0), n=10)
	# the air hose, broken off
	hose = [hc + V(-0.13, 0.26, 0.14) + V(-0.10 * t - 0.12 * math.sin(t * 4), 0.35 * t + 0.10 * math.sin(t * 5), 0.24 * math.sin(t * 3.0) - 0.95 * t * t) for t in [i / 12 for i in range(13)]]
	tube(hd, "rubber", hose, 0.034, n=7)
	for i in range(1, 12):
		torus(hd, "rubber", 0.036, 0.010, hose[i], rot=rot_to(hose[i + 1] - hose[i - 1]), seg=9, segr=4, tint=1.7)
	wisps(hd, hose[-1], 2, 0.35, (0, 0.6, -0.5), 0.035, spread=0.04)
	barn_patch(hd, Dome(hc, (0.325, 0.325, 0.33)), (0.6, 0.1, 0.8), 6, 0.055, 0.16)
	barn_patch(hd, Dome(hc, (0.325, 0.325, 0.33)), (-0.7, -0.3, -0.3), 4, 0.050, 0.12)
	weed(hd, hc + V(0.05, 0.05, 0.33), 0.55, 4, (0.18, 0.05, 0), 0.10)
	weed(b, (-0.30, 0.10, 1.38), 0.60, 4, (-0.12, 0.05, 0), 0.11)
	# arms: canvas, brass cuffs, three-fingered mitts. A boat hook in one, a dead lamp in the other
	for sd, nm in ((-1, "L"), (1, "R")):
		sh = V(sd * 0.39, 0, 1.26)
		an, fn = "arm_" + nm, "fore_" + nm
		part(an, "body", sh)
		el = sh + V(sd * 0.13, 0.01, -0.30)
		tube(an, "canvas_old", [sh + V(-sd * 0.06, 0, 0.04), sh + V(sd * 0.06, 0, -0.08), el], [0.128, 0.138, 0.112], n=10)
		for k in range(2):
			torus(an, "canvas_old", 0.124, 0.024, sh.lerp(el, 0.35 + 0.3 * k), rot=(0, sd * 22, 0), seg=12, segr=5, tint=0.8)
		part(fn, an, el)
		wr = el + V(sd * 0.02, -0.05, -0.28)
		tube(fn, "canvas_old", [el + V(0, 0, 0.04), el.lerp(wr, 0.5), wr], [0.112, 0.118, 0.092], n=10, tint=0.92)
		lathe(fn, "brass_dull", [(0.092, -0.03), (0.110, -0.02), (0.110, 0.03), (0.092, 0.04)], wr + V(0, 0, 0.02), n=14, smooth=False)
		hnd = wr + V(0, -0.02, -0.10)
		sphere(fn, "rubber", 1.0, hnd, scale=(0.080, 0.090, 0.095), seg=10, rings=8, tint=1.6)
		for k in range(3):
			f0 = hnd + V(sd * 0.03, (k - 1) * 0.058, -0.05)
			tube(fn, "rubber", [f0, f0 + V(sd * 0.01, -0.02, -0.075), f0 + V(-sd * 0.05, -0.03, -0.10)], [0.036, 0.033, 0.026], n=6, tint=1.6)
	hn = V(0.54, -0.09, 0.56)
	n0 = len(P("fore_R").chunks)
	tube("fore_R", "timber", [hn + V(0, 0.10, -0.52), hn + V(0, 0.0, 0.0), hn + V(0, -0.06, 1.36)], [0.032, 0.034, 0.028], n=7)
	tip = hn + V(0, -0.06, 1.36)
	tusk("fore_R", [tip + V(0, 0, -0.10), tip + V(0, 0, 0.12), tip + V(0, 0, 0.34)], 0.048, "iron", "steel", 0.4, 6)
	tube("fore_R", "iron", bez(tip + V(0, 0, 0.02), tip + V(0, -0.24, 0.12), tip + V(0, -0.20, -0.12), 7), [0.032, 0.032, 0.030, 0.027, 0.023, 0.017, 0.011, 0.004], n=6)
	for k in range(4):
		torus("fore_R", "rope", 0.040, 0.012, tip + V(0, 0.0, -0.16 - 0.03 * k), seg=10, segr=4)
	hl = V(-0.54, -0.09, 0.50)
	chain("fore_L", [hl + V(0, 0, -0.02), hl + V(0, 0, -0.14)], 0.032, 0.010, "bronze")
	dead_lantern("fore_L", hl + V(0, 0, -0.10), 1.0, "glass_dead")
	build_objects()
	w, i = walk_spec(step=30, knee=38, swing=10, elbow=22, bob=0.03, sway=6.0,
		extra_walk={"arm_R": lambda ph: (None, (6 + S(ph, 5), 0, 0), None), "fore_R": lambda ph: (None, (10, 0, 0), None), "head": lambda ph: (None, (8 + S(ph * 2, 3), S(ph, 5), 0), None)},
		extra_idle={"head": lambda ph: (None, (8, S(ph, 7), S(ph, 10, 0.2)), None)})
	# in a heap: knees gone, helmet forward on the ground
	down = {"body": lambda ph: ((0, -0.05, -0.50), (62, S(ph, 1.0), 6), None), "head": lambda ph: (None, (24, 8, 14), None),
		"leg_L": lambda ph: ((0, 0.10, -0.40), (62, 0, 8), None), "shin_L": lambda ph: (None, (-96, 0, 0), None), "leg_R": lambda ph: ((0, 0.14, -0.40), (48, 0, -10), None), "shin_R": lambda ph: (None, (-88, 0, 0), None),
		"arm_L": lambda ph: (None, (48, 0, 20), None), "fore_L": lambda ph: (None, (14, 0, 0), None), "arm_R": lambda ph: (None, (30, 0, -24), None), "fore_R": lambda ph: (None, (-30, 0, 0), None)}
	anims(limbs({"walk": (30, w), "idle": (56, i), "down": (30, down)}))
	export("suit", ao_dist=0.3)


# ------------------------------------------------------------------ Shard Tern
def tern():
	"""a sea bird with splinters of the dark crystal grown through its back: a black cap, a red bill, one eye gone cold. They come in flocks"""
	reset(604)
	part("root")
	part("body", "root", (0, 0, 0.5))
	b, z = "body", 0.5
	pale, grey, cap = (0.66, 0.65, 0.62), (0.30, 0.33, 0.37), (0.028, 0.026, 0.036)
	line = Skin([(0, 0.50, z + 0.045, 0.020, 0.020, 0.020), (0, 0.34, z + 0.035, 0.070, 0.052, 0.060), (0, 0.12, z + 0.015, 0.118, 0.092, 0.104), (0, -0.12, z + 0.010, 0.122, 0.096, 0.110),
		(0, -0.30, z + 0.045, 0.088, 0.076, 0.086), (0, -0.40, z + 0.075, 0.084, 0.078, 0.078), (0, -0.50, z + 0.075, 0.068, 0.060, 0.058), (0, -0.575, z + 0.062, 0.026, 0.024, 0.024)], fine=80)
	def coat(q, u, a, n):
		c = mix(pale, grey, step(-0.15, 0.55, n.z) * 0.95)
		if q.y < -0.28:
			c = mix(c, cap, step(z + 0.060, z + 0.080, q.z + 0.10 * min(0.0, q.y + 0.42)))
		return tuple(x * (1.0 + 0.45 * noise.noise(V(q.x * 22, q.y * 12, q.z * 22))) for x in c)
	line.lay(b, "cloth_skin", coat, 22, 16, caps=True)
	h = V(0, -0.555, z + 0.062)
	tusk(b, [h, h + V(0, -0.13, -0.006), h + V(0, -0.27, -0.055)], 0.032, "scarf_blood", "coal", 0.72, 7)
	slab(b, "scarf_blood", [h + V(0, 0.02, -0.022), h + V(0, -0.10, -0.034), h + V(0, -0.20, -0.052)], (0, 0, -1), [0.038, 0.030, 0.008], 0.014)
	for sx in (-1, 1):
		sphere(b, "eye", 0.025, (sx * 0.066, -0.475, z + 0.088), seg=9, rings=6)
		torus(b, "crystal_dark", 0.027, 0.007, (sx * 0.068, -0.475, z + 0.088), rot=(0, 90, 0), seg=10, segr=4)
		# feet tucked up under the tail
		tube(b, "scarf_blood", [(sx * 0.045, 0.14, z - 0.08), (sx * 0.05, 0.28, z - 0.075), (sx * 0.05, 0.38, z - 0.05)], [0.014, 0.011, 0.005], n=5)
		# a long forked tail, one side of it broken short
		for k, (x, L) in enumerate(((0.035, 0.34), (0.075, 0.50), (0.115, 0.74 if sx > 0 else 0.44))):
			q = V(sx * x * 0.5, 0.42, z + 0.045 - 0.004 * k)
			e = q + V(sx * (x * 1.3 + 0.03), L, 0.015)
			dye(slab(b, "cloth_skin", [q, q.lerp(e, 0.45), q.lerp(e, 0.8), e], (0, 0, 1), [0.050, 0.060, 0.042, 0.006], 0.010, 0.0), mix(pale, grey, 0.25 + 0.3 * k))
	# what has grown through it
	for q, d, L, r in (((0.0, 0.06, 0.085), (0.10, 0.55, 1.0), 0.40, 0.056), ((0.060, -0.05, 0.075), (0.85, 0.35, 0.95), 0.24, 0.038), ((-0.055, 0.12, 0.080), (-0.75, 0.80, 0.90), 0.28, 0.040), ((-0.03, -0.14, 0.085), (-0.25, 0.10, 1.0), 0.20, 0.032), ((0.02, 0.26, 0.070), (0.20, 1.0, 0.60), 0.22, 0.032)):
		crystal(b, V(*q) + V(0, 0, z), V(*d), L, r, core=False)
	for pts in (((0.02, 0.02, 0.105), (0.075, -0.10, 0.085), (0.105, -0.16, 0.030)), ((-0.03, 0.10, 0.100), (-0.095, 0.02, 0.060), (-0.115, -0.08, 0.010)), ((0.0, 0.16, 0.100), (0.065, 0.24, 0.055), (0.060, 0.33, 0.025))):
		tube(b, "fissure", [V(*q) + V(0, 0, z) for q in pts], [0.012, 0.009, 0.003], n=5)
	wisps(b, (0, 0.40, z + 0.05), 2, 0.55, (0, 1, 0.05), 0.030, spread=0.06)
	for side in (-1, 1):
		wn, hn = ("wing_L", "hand_L") if side < 0 else ("wing_R", "hand_R")
		sh = V(side * 0.085, -0.13, z + 0.065)
		el, tip = sh + V(side * 0.44, -0.13, 0.05), sh + V(side * 1.10, 0.20, 0.02)
		part(wn, "body", sh)
		part(hn, wn, el)
		tube(wn, "bone_grey", [sh, sh.lerp(el, 0.5) + V(0, -0.02, 0.015), el], [0.034, 0.028, 0.024], n=7)
		tube(hn, "bone_grey", [el, el.lerp(tip, 0.35) + V(0, -0.05, 0.01), el.lerp(tip, 0.7)], [0.024, 0.018, 0.008], n=6)
		def feather(p, a, e, w, k, dark):
			"""lying back from the arm, the outer ones dark at the end"""
			f_ = rnd(0.84, 1.16)
			c = tuple(x * f_ for x in mix(pale, grey, k))
			m = a.lerp(e, 0.62)
			dye(slab(p, "cloth_skin", [a, a.lerp(e, 0.32), m], (0, 0, 1), [w * 0.6, w, w * 0.92], 0.011, 0.0), c)
			dye(slab(p, "cloth_skin", [m, a.lerp(e, 0.84), e], (0, 0, 1), [w * 0.92, w * 0.66, w * 0.10], 0.010, 0.0), mix(c, cap, dark))
		for k in range(7):
			a = sh.lerp(el, (k + 0.3) / 7)
			feather(wn, a, a + V(side * 0.05, 0.36 - 0.012 * k, -0.02 - 0.004 * (k % 2)), 0.092, 0.30, 0.15)
			feather(wn, a + V(0, -0.015, 0.014), a + V(side * 0.03, 0.17, 0.008), 0.086, 0.62, 0.0)
		for k in range(8):
			t = (k + 0.2) / 8
			a = el.lerp(tip, t * 0.62) + V(0, -0.045 * math.sin(math.pi * min(1, t * 1.4)), 0)
			d = V(side * (0.10 + 0.52 * t), 0.36 - 0.17 * t, -0.012 * (k % 2))
			if (side, k) == (-1, 4):
				d = d * 0.55
			feather(hn, a, a + d, 0.078 - 0.003 * k, 0.24, 0.55 + 0.05 * k)
			if k < 6:
				feather(hn, a + V(0, -0.012, 0.013), a + d * 0.45 + V(0, 0, 0.012), 0.074, 0.60, 0.1)
		# splinters through the joint
		crystal(wn, el + V(-side * 0.02, 0.0, 0.01), V(side * 0.25, 0.5, 1.0), 0.17, 0.026, core=False)
		crystal(hn, el + V(side * 0.10, -0.02, 0.01), V(side * 0.6, 0.3, 0.9), 0.12, 0.020, core=False)
	build_objects()
	fly = {"body": lambda ph: ((0, 0, C(ph, 0.05)), (S(ph, 5), 0, 0), None)}
	for wn, hn, s_ in (("wing_L", "hand_L", 1), ("wing_R", "hand_R", -1)):
		fly[wn] = lambda ph, s_=s_: (None, (S(ph, 5, 0.2), s_ * (S(ph, 30) - 6), 0), None)
		fly[hn] = lambda ph, s_=s_: (None, (0, s_ * (S(ph, 26, -0.16) + 4), -s_ * (4 + S(ph, 8, 0.1))), None)
	anims({"fly": (12, fly), "walk": (12, fly), "idle": (16, fly)}, n=12)
	export("tern", ao_dist=0.12)


# ------------------------------------------------------------------ Kelpwife
def kelpwife():
	"""she wears the face off a ship's bow and a gown of weed, and she mends what the defences break"""
	reset(605)
	part("root")
	part("skirt", "root", (0, 0.05, 1.0))
	s = "skirt"
	# the gown: three tiers of weed over a frame of rope and driftwood, trailing behind
	lathe(s, "ink", [(0.0, 0.04), (0.50, 0.05), (0.46, 0.35), (0.34, 0.75), (0.26, 1.10), (0.0, 1.12)], (0, 0.05, 0), n=16)
	for tier, (z0, r0, L, n_, w) in enumerate(((0.62, 0.40, 0.66, 22, 0.20), (0.92, 0.33, 0.72, 18, 0.19), (1.20, 0.24, 0.66, 15, 0.17))):
		for k in range(n_):
			a = k * 6.283 / n_ + tier * 0.13 + rnd(-0.05, 0.05)
			o = V(math.cos(a), math.sin(a), 0)
			back = max(0.0, o.y)
			LL = L * rnd(0.85, 1.2) * (1 + 0.35 * back)
			pts = [V(0, 0.05, z0) + o * (r0 + 0.10 * math.sin(t * 2.2) + (0.24 + 0.34 * back) * t * t) + V(math.sin(t * 6 + k) * 0.03, 0, -LL * t + 0.10 * back * t * t) for t in [i / 7 for i in range(8)]]
			for q in pts:
				q.z = max(q.z, 0.02)
			leaf(s, ["kelp_deep", "kelp", "kelp_deep", "kelp_wine", "kelp_deep"][(k * 2 + tier) % 5], pts, w * rnd(0.8, 1.2), V(-o.y, o.x, 0.15), rnd(-0.6, 0.6), rnd(0.75, 1.25))
	for k in range(5):
		a = 0.9 + k * 1.15
		o = V(math.cos(a), math.sin(a), 0)
		rope(s, [V(0, 0.05, 1.10) + o * 0.27, V(0, 0.05, 0.75) + o * 0.45, V(0, 0.05, 0.34) + o * 0.60, V(0, 0.05, 0.10) + o * 0.72], 0.022)
		star(s, V(0, 0.05, 0.60) + o * 0.56, o, 0.085, k)
	part("body", "root", (0, 0.05, 1.12))
	b = "body"
	n0 = len(P(b).chunks)
	# hunched back under more weed and a net
	sphere(b, "ink", 1.0, (0, 0.14, 1.42), scale=(0.34, 0.36, 0.38), seg=16, rings=11)
	for k in range(16):
		a = math.radians(-20 + 220 * k / 15)
		o = V(math.cos(a), math.sin(a) * 0.9, 0)
		p0 = V(0, 0.12, 1.74) + o * 0.06
		pts = [p0 + o * (0.44 * math.sin(min(1, t * 1.5) * 1.5)) + V(0, 0, 0.10 * math.sin(t * 3) - 0.86 * t * t) for t in [i / 7 for i in range(8)]]
		leaf(b, ["kelp_deep", "kelp_wine", "kelp"][k % 3], pts, 0.19 * rnd(0.8, 1.2), V(-o.y, o.x, 0.2), rnd(-0.5, 0.5), rnd(0.75, 1.2))
	for k in range(7):
		a = math.radians(10 + 160 * k / 6)
		tube(b, "rope", [V(math.cos(a) * 0.40 * math.cos(m), 0.14 + math.sin(a) * 0.42 * math.cos(m), 1.46 + 0.36 * math.sin(m)) for m in [i * 0.25 for i in range(6)]], 0.011, n=4)
	for z_ in (1.52, 1.66):
		tube(b, "rope", [V(math.cos(a) * 0.40, 0.14 + math.sin(a) * 0.41, z_) for a in [math.radians(180 * i / 10) for i in range(11)]], 0.011, n=4)
	for q, m in ((V(-0.30, 0.36, 1.60), "float_red"), (V(0.26, 0.42, 1.48), "brass_dull"), (V(0.05, 0.52, 1.62), "glass_dead")):
		sphere(b, m, 0.085, q, seg=12, rings=8)
	barn_patch(b, Dome((0, 0.14, 1.42), (0.42, 0.44, 0.44)), (0.7, 0.5, 0.5), 5, 0.065, 0.15)
	# the head: a carved face, painted once, in a hood of weed under a crown of broken spars
	part("head", "body", (0, -0.12, 1.62))
	hd = "head"
	f = V(0, -0.36, 1.66)
	h0 = len(P(hd).chunks)
	sphere(hd, "ink", 1.0, f + V(0, 0.14, 0.02), scale=(0.22, 0.24, 0.27), seg=14, rings=10)
	sphere(hd, "mask", 1.0, f, scale=(0.155, 0.100, 0.215), seg=18, rings=12)
	sphere(hd, "mask", 1.0, f + V(0, -0.095, -0.015), scale=(0.026, 0.038, 0.060), seg=8, rings=6)
	sphere(hd, "mask", 1.0, f + V(0, -0.030, -0.165), scale=(0.075, 0.075, 0.055), seg=10, rings=7)
	for sx in (-1, 1):
		sphere(hd, "black", 1.0, f + V(sx * 0.062, -0.074, 0.045), scale=(0.040, 0.022, 0.028), seg=10, rings=7)
		sphere(hd, "eye", 1.0, f + V(sx * 0.062, -0.092, 0.045), scale=(0.020, 0.010, 0.016), seg=8, rings=5)
		slab(hd, "mask", [f + V(sx * 0.020, -0.092, 0.085), f + V(sx * 0.070, -0.090, 0.098), f + V(sx * 0.118, -0.064, 0.078)], (0, -1, 0.4), [0.016, 0.024, 0.010], 0.016, 0.0)
		# painted cheeks, half worn away, and one tear of violet
		sphere(hd, "mask_lip", 1.0, f + V(sx * 0.088, -0.068, -0.045), scale=(0.030, 0.014, 0.022), seg=8, rings=5, tint=1.3)
	tube(hd, "crystal_core", [f + V(0.066, -0.094, 0.018), f + V(0.074, -0.090, -0.050), f + V(0.070, -0.076, -0.120)], [0.004, 0.0075, 0.003], n=4)
	slab(hd, "mask_lip", [f + V(-0.042, -0.092, -0.092), f + V(0, -0.108, -0.086), f + V(0.042, -0.092, -0.092)], (0, -1, 0), [0.010, 0.026, 0.010], 0.012, 0.0)
	# cracks across it
	for pts in ([(-0.12, -0.055, 0.10), (-0.05, -0.098, 0.12), (-0.02, -0.092, 0.17)], [(0.13, -0.045, -0.02), (0.08, -0.085, -0.07), (0.03, -0.096, -0.13)]):
		tube(hd, "black", [f + V(q) for q in pts], 0.0055, n=4)
	for k in range(13):
		a = math.radians(-30 + 240 * k / 12)
		p0 = f + V(math.cos(a) * 0.12, 0.08, 0.10 + math.sin(a) * 0.14)
		side_ = V(math.cos(a), 0.15, 0)
		pts = [p0 + side_ * 0.13 * math.sin(t * 2.6) + V(0, 0.10 * t, 0.06 * math.sin(t * 3.1) - (0.55 + 0.1 * (k % 3)) * t * t) for t in [i / 6 for i in range(7)]]
		leaf(hd, "kelp_deep" if k % 2 else "kelp_wine", pts, 0.115, V(0, 1, 0.2) if abs(math.cos(a)) > 0.5 else V(1, 0, 0.2), rnd(-0.4, 0.4), rnd(0.8, 1.3))
	for k in range(7):
		x = (k - 3)
		a0 = f + V(x * 0.050, 0.06, 0.21 - 0.012 * abs(x))
		shard(hd, a0, a0 + V(x * 0.075, 0.03 + 0.05 * (k % 2), 0.40 - 0.055 * abs(x) + 0.07 * (k % 2)), 0.060, 0.032, "driftwood_grey" if k % 2 else "timber", (0, -1, 0.1), 0.03, 0.10)
	tube(hd, "brass_dull", [f + V(math.cos(a) * 0.185, 0.06 + math.sin(a) * 0.10, 0.235 + 0.02 * math.sin(a)) for a in [math.radians(-170 + 160 * i / 10) for i in range(11)]], 0.020, n=5)
	dead_lantern(hd, f + V(0.20, 0.06, 0.24), 0.70, "glass_dead")
	# bigger than a face ought to be, and looking up
	X = Matrix.Translation(f + V(0, -0.02, 0.05)) @ Euler((math.radians(-34), 0, 0)).to_matrix().to_4x4() @ Matrix.Scale(1.34, 4) @ Matrix.Translation(-f)
	for bm, _, _ in P(hd).chunks[h0:]:
		bmesh.ops.transform(bm, matrix=X, verts=bm.verts)
	# long driftwood arms; the right one holds a crook with a dead lamp in it
	for sd, nm in ((-1, "L"), (1, "R")):
		sh = V(sd * 0.27, 0.0, 1.52)
		an, fn = "arm_" + nm, "fore_" + nm
		part(an, "body", sh)
		el = sh + V(sd * (0.20 if sd < 0 else 0.30), -0.14, -0.30)
		bone(an, [sh, sh.lerp(el, 0.5) + V(sd * 0.03, 0, 0.02), el, el + V(sd * 0.01, -0.02, -0.04)], 0.065, "driftwood_grey", False)
		for k in range(4):
			q = sh.lerp(el, 0.12 + 0.24 * k)
			leaf(an, "kelp_deep" if k % 2 else "kelp", [q + V(sd * 0.05 * t, 0.10 * t, -0.42 * t) for t in [i / 5 for i in range(6)]], 0.13, (1, 0, 0.1), rnd(-0.5, 0.5))
		part(fn, an, el)
		wr = el + V(sd * 0.02, -0.34, 0.06)
		bone(fn, [el, el.lerp(wr, 0.5) + V(0, 0, 0.03), wr, wr + V(0, -0.03, 0)], 0.052, "driftwood_grey", False)
		for k in range(4):
			a = (k - 1.5) * 0.28
			f0 = wr + V(sd * 0.0 + a * 0.10, -0.02, 0)
			tube(fn, "driftwood_grey", [f0, f0 + V(a * 0.20, -0.12, 0.03), f0 + V(a * 0.26, -0.24, -0.05)], [0.020, 0.016, 0.004], n=5)
		leaf(fn, "kelp_wine", [wr.lerp(el, 0.4) + V(0, 0.04 * t, -0.40 * t) for t in [i / 5 for i in range(6)]], 0.12, (1, 0, 0), 0.3)
	hn = V(0.62, -0.50, 1.28)
	crook = [hn + V(-0.02, 0.06, -1.24), hn + V(0, 0.02, -0.5), hn, hn + V(0.03, 0.0, 0.55), hn + V(0.05, 0.02, 0.88), hn + V(0.16, 0.02, 1.08), hn + V(0.34, 0.0, 1.10), hn + V(0.42, -0.02, 0.96)]
	tube("fore_R", "timber", crook, [0.030, 0.034, 0.036, 0.034, 0.032, 0.030, 0.027, 0.018], n=7)
	for k in range(4):
		torus("fore_R", "rope", 0.042, 0.012, hn + V(0, -0.03, 0.46 + 0.03 * k), seg=10, segr=4)
	chain("fore_R", [crook[-1], crook[-1] - V(0, 0, 0.12)], 0.032, 0.010, "bronze")
	dead_lantern("fore_R", crook[-1] - V(0, 0, 0.08), 1.15, "glass_dead")
	marker("mend", crook[-1] - V(0, 0, 0.35), "fore_R")
	wisps("fore_R", crook[-1] - V(0, 0, 0.32), 3, 0.40, (0.1, 0.8, 0.3), 0.035, spread=0.05)
	build_objects()
	def glide(k, arms):
		return {"skirt": lambda ph: ((0, 0, 0), (S(ph, 3 * k), S(ph, 4 * k, 0.25), S(ph, 3)), (1 + S(ph, 0.02), 1 + S(ph, 0.03, 0.3), 1)),
			"body": lambda ph: ((0, 0, S(ph, 0.03)), (6 + S(ph, 2.5), S(ph, 3, 0.1), S(ph, 3)), None),
			"head": lambda ph: (None, (S(ph, 4, 0.3), S(ph, 6, 0.1), S(ph, 7, 0.45)), None),
			"arm_L": lambda ph: (None, (arms + S(ph, 6), 0, S(ph, 4)), None), "fore_L": lambda ph: (None, (arms * 0.7 + S(ph, 8, 0.2), 0, 0), None),
			"arm_R": lambda ph: (None, (arms * 0.4 + S(ph, 4, 0.4), 0, 0), None), "fore_R": lambda ph: (None, (-arms * 0.4 + S(ph, 3, 0.4), 0, 0), None)}
	anims({"walk": (34, glide(1.0, 4)), "idle": (50, glide(0.6, 0)), "mend": (28, glide(1.4, 46))}, n=12)
	export("kelpwife", ao_dist=0.3)


# ------------------------------------------------------------------ Arch Strider
def strider():
	"""a spider crab as tall as a house, with a gate of the drowned town still standing on its back and a net full of crabs under it"""
	reset(606)
	part("root")
	Z = 3.55
	part("body", "root", (0, 0, Z))
	b = "body"
	c = V(0, 0.05, Z)
	shape = Dome(c, (0.98, 1.16, 0.52))
	sphere(b, "fissure", 1.0, c, scale=(0.88, 1.05, 0.42), seg=22, rings=12)
	cracked(b, shape, 24, [("shell_salt", 2.4), ("shell_teal", 1.4), ("shell_plum", 1.0)], thick=0.12, gap=0.026, sub=3, rough=0.035, warp=0.4)
	for k in range(11):
		a = k * 6.283 / 11 + 0.28
		if -2.1 < math.atan2(math.sin(a), math.cos(a)) < -1.0:
			continue
		q = shape.u((math.cos(a), math.sin(a), 0.25), 1.0)
		horn(b, q, (math.cos(a), math.sin(a), 0.55), rnd(0.26, 0.42), 0.085)
	# face: a long snout, stalk eyes, small feeding claws
	slab(b, "shell_teal", [V(0, -0.70, Z + 0.40), V(0, -1.10, Z + 0.22), V(0, -1.52, Z - 0.02)], (0, -0.5, 1), [0.62, 0.48, 0.10], 0.13, 0.03)
	for sx in (-1, 1):
		tusk(b, [V(sx * 0.10, -1.34, Z + 0.08), V(sx * 0.17, -1.66, Z + 0.06), V(sx * 0.12, -1.92, Z - 0.10)], 0.075, "shell_teal", "shell_bone", 0.5, 6)
		tube(b, "shell_plum", [V(sx * 0.24, -0.98, Z + 0.20), V(sx * 0.40, -1.20, Z + 0.34)], [0.085, 0.070], n=8)
		sphere(b, "eye", 0.125, (sx * 0.42, -1.25, Z + 0.40), seg=14, rings=9)
		torus(b, "shell_bone", 0.115, 0.034, (sx * 0.41, -1.215, Z + 0.375), rot=(50, sx * 24, 0), seg=14, segr=5)
	# the gate: two piers of old stone, the ring of the arch between them, a broken wall either side and a bell nobody rings
	part("gate", "body", (0, 0.10, Z + 0.42))
	g = "gate"
	gz = Z + 0.40
	for sx in (-1, 1):
		x = sx * 0.74
		for j in range(5):
			w = 0.40 - 0.010 * j
			box(g, "stone_dark" if j % 2 else "stone", (w, 0.44, 0.235), (x + rnd(-0.015, 0.015), 0.12 + rnd(-0.015, 0.015), gz + 0.12 + j * 0.24), (0, 0, rnd(-4, 4)), bevel=0.030)
		box(g, "stone_pale", (0.50, 0.54, 0.12), (x, 0.12, gz + 1.27), (0, 0, rnd(-2, 2)), bevel=0.030)
		for j, (dx, h_) in enumerate(((0.36, 3), (0.68, 2), (0.96, 1))):
			if sx > 0 and j == 2:
				continue
			for q in range(h_):
				box(g, "stone" if (j + q) % 2 else "stone_dark", (0.33, 0.36, 0.22), (x + sx * dx + rnd(-0.02, 0.02), 0.14, gz + 0.06 - 0.10 * j + q * 0.225), (0, 0, rnd(-6, 6)), bevel=0.03)
	N = 11
	for k in range(N):
		if k == 7:
			continue
		a = math.pi * (k + 0.5) / N
		q = V(math.cos(a) * 0.80, 0.12, gz + 1.33 + math.sin(a) * 0.80)
		box(g, "stone_pale" if k == N // 2 else ("stone" if k % 2 else "stone_dark"), (0.34 if k != N // 2 else 0.42, 0.42 if k != N // 2 else 0.50, 0.245), q, (0, -math.degrees(a), 0), bevel=0.028)
	for k in range(6):
		a = math.pi * (k + 1) / 7
		q = V(math.cos(a) * 0.99, 0.12, gz + 1.33 + math.sin(a) * 0.99)
		if k != 4:
			vine_ = [q + V(0.05 * math.sin(t * 5 + k), -0.24, -0.50 * t) for t in [i / 6 for i in range(7)]]
			leaf(g, "kelp" if k % 2 else "kelp_deep", vine_, 0.17, (1, 0, 0), 0.6, rnd(0.8, 1.2))
	beam(g, (-0.60, 0.12, gz + 1.36), (0.60, 0.12, gz + 1.36), 0.10, 0.12, "timber", straps=(0.2, 0.8))
	part("bell", "gate", (0, 0.12, gz + 1.32))
	lathe("bell", "shell_teal", [(0.05, 0.0), (0.13, -0.03), (0.17, -0.12), (0.195, -0.28), (0.24, -0.40), (0.275, -0.44), (0.24, -0.45), (0.17, -0.30), (0.0, -0.10)], (0, 0.12, gz + 1.27), n=20)
	torus("bell", "brass_dull", 0.205, 0.016, (0, 0.12, gz + 0.98), seg=20, segr=5)
	torus("bell", "bronze", 0.05, 0.016, (0, 0.12, gz + 1.30), rot=(90, 0, 0), seg=12, segr=5)
	sphere("bell", "crystal_core", 0.070, (0, 0.12, gz + 0.86), seg=10, rings=7)
	# growths over the shell: barnacles, coral, crystals coming up through it
	for d, s_, n_ in (((-0.75, -0.55, 0.7), 0.13, 9), ((0.80, 0.55, 0.6), 0.12, 8), ((0.35, -0.75, 0.7), 0.10, 6), ((-0.6, 0.8, 0.6), 0.11, 7)):
		barn_patch(b, Dome(c, (1.02, 1.20, 0.58)), d, n_, s_, 0.30)
	cluster(b, shape.u((0.72, 0.62, 0.55), 0.98), (0.75, 0.65, 0.9), 0.62, 5, 0.6, core=False)
	cluster(b, shape.u((-0.78, -0.10, 0.60), 0.98), (-0.9, -0.1, 0.8), 0.50, 4, 0.6, core=False)
	coral_fan(b, shape.u((-0.35, 0.9, 0.7), 1.05), (-0.3, 0.7, 0.8), 0.45, "coral_violet", 6)
	# under it: a net with its catch, curtains of weed and rope
	part("net", "body", (0, 0.1, Z - 0.40))
	nt = "net"
	nc = V(0, 0.12, Z - 1.02)
	for k in range(12):
		a = k * 6.283 / 12
		pts = [V(math.cos(a) * r_, 0.12 + math.sin(a) * r_ * 1.05, z_) for r_, z_ in ((0.62, Z - 0.34), (0.70, Z - 0.70), (0.66, Z - 1.10), (0.42, Z - 1.42), (0.06, Z - 1.54))]
		tube(nt, "rope", pts, 0.024, n=4)
	for r_, z_ in ((0.68, Z - 0.56), (0.71, Z - 0.80), (0.69, Z - 1.02), (0.58, Z - 1.24), (0.36, Z - 1.45)):
		tube(nt, "rope", [V(math.cos(a) * r_, 0.12 + math.sin(a) * r_ * 1.05, z_ + 0.03 * math.sin(a * 6)) for a in [i * 6.283 / 20 for i in range(21)]], 0.022, n=4)
	for q, r_, m in ((V(0.22, -0.20, -0.10), 0.34, "shell_red"), (V(-0.26, 0.10, -0.16), 0.33, "shell_orange"), (V(0.16, 0.34, -0.04), 0.31, "shell_red"), (V(-0.08, -0.12, 0.24), 0.30, "shell_rust")):
		sphere(nt, "shell_dark", r_ * 0.92, nc + q, scale=(1, 1, 0.72), seg=12, rings=8)
		cracked(nt, Dome(nc + q, (r_, r_, r_ * 0.76)), 8, [(m, 3), ("driftwood", 1)], thick=0.05, gap=0.02, sub=2, rough=0.02)
		for sx in (-1, 1):
			sphere(nt, "eye", 0.036, nc + q + V(sx * r_ * 0.35, -r_ * 0.92, 0.04), seg=7, rings=5)
			tusk(nt, bez(nc + q + V(sx * r_ * 0.8, -r_ * 0.3, -0.05), nc + q + V(sx * r_ * 1.35, -r_ * 0.6, -0.02), nc + q + V(sx * r_ * 1.10, -r_ * 1.0, -0.22), 5), 0.055, m, "shell_tip", 0.4, 5)
	for k in range(12):
		a = k * 6.283 / 12 + 0.2
		q = shape.u((math.cos(a), math.sin(a), -0.35), 0.98)
		weed(b, q, rnd(0.7, 1.25), 3, (math.cos(a) * 0.10, math.sin(a) * 0.10, 0), 0.16)
	for sx in (-1, 1):
		q = shape.u((sx * 0.9, -0.5, -0.2), 1.0)
		chain(b, [q, q - V(0, 0, 0.55)], 0.055, 0.018, "bronze")
		dead_lantern(b, q - V(0, 0, 0.48), 1.5, "glass_dead")
	# the legs: up to a knee higher than its back and a long way down
	legs = []
	for side in (-1, 1):
		for i, (ang, reach, kz) in enumerate(((-34, 2.55, 0.95), (4, 2.75, 1.15), (40, 2.60, 1.00))):
			nm, sn = "leg_%s%d" % ("L" if side < 0 else "R", i), "shin_%s%d" % ("L" if side < 0 else "R", i)
			a = math.radians(ang)
			o = V(side * math.cos(a), math.sin(a), 0)
			hip = c + V(o.x * 0.80, o.y * 0.92 + 0.02, -0.08)
			knee = hip + o * reach * 0.50 + V(0, 0, kz)
			foot = V(hip.x + o.x * reach, hip.y + o.y * reach, 0)
			mid = knee.lerp(foot, 0.46) + o * 0.20 + V(0, 0, 0.12)
			part(nm, "body", hip)
			cuff(nm, "flesh_red", hip - o * 0.1, hip.lerp(knee, 0.18), 0.15, 0.15, tint=0.7)
			cuff(nm, "shell_plum", hip.lerp(knee, 0.08), hip.lerp(knee, 0.55), 0.175, 0.165)
			cuff(nm, "shell_teal", hip.lerp(knee, 0.50), knee, 0.170, 0.195)
			tube(nm, "shell_bone", [hip.lerp(knee, t) + V(0, 0, 0.17) for t in (0.15, 0.4, 0.7, 0.95)], 0.028, n=5)
			for t in (0.35, 0.72):
				tusk(nm, [hip.lerp(knee, t) + V(0, 0, 0.12), hip.lerp(knee, t) + V(0, 0, 0.27) - o * 0.03, hip.lerp(knee, t) + V(0, 0, 0.40) + o * 0.02], 0.055, "shell_plum", "shell_bone", 0.5, 5)
			band(nm, hip.lerp(knee, 0.52), knee - hip, 0.175, w=0.05)
			part(sn, nm, knee)
			sphere(sn, "brass_old", 0.165, knee, scale=(1.1, 1.1, 1.0), seg=12, rings=8)
			cuff(sn, "shell_plum", knee, mid, 0.180, 0.135)
			tusk(sn, bez(mid + V(0, 0, 0.12), mid.lerp(foot, 0.55) + o * 0.05, foot, 7), 0.140, "shell_teal", "shell_bone", 0.55, 9)
			slab(sn, "shell_teal", [knee.lerp(mid, t) + o * 0.13 + V(0, 0, 0.05) for t in (0.05, 0.4, 0.75, 1.0)], o + V(0, 0, 0.35), [0.16, 0.26, 0.22, 0.08], 0.05)
			barn_patch(sn, Dome(mid, (0.16, 0.16, 0.30)), o + V(0, -0.4, 0.2), 5, 0.070, 0.18)
			weed(sn, knee.lerp(mid, 0.3) + o * 0.05, 0.8, 3, (o.x * 0.05, o.y * 0.05, 0), 0.13)
			legs.append((nm, sn, side, i, o))
	build_objects()
	def go(step, lift, sway):
		d = {"body": lambda ph: ((0, 0, S(ph * 2, 0.06)), (S(ph * 2, 1.5), S(ph, sway), 0), None), "gate": lambda ph: (None, (S(ph * 2, 1.0, 0.1), S(ph, 1.4, 0.15), 0), None),
			"net": lambda ph: (None, (S(ph * 2, 5, 0.2), S(ph, 6, 0.2), 0), None), "bell": lambda ph: (None, (S(ph * 2, 12, 0.3), S(ph, 6), 0), None)}
		for nm, sn, side, i, o in legs:
			ph0 = 0.5 * ((i + (1 if side > 0 else 0)) % 2)
			ax = V(-o.y, o.x, 0)
			d[nm] = lambda ph, ph0=ph0, ax=ax: (None, (-ax.x * max(0.0, S(ph, 1.0, ph0)) * lift, -ax.y * max(0.0, S(ph, 1.0, ph0)) * lift, C(ph, step, ph0) * (1 if ax.y > 0 else -1)), None)
			d[sn] = lambda ph, ph0=ph0, ax=ax: (None, (ax.x * max(0.0, S(ph, 1.0, ph0)) * lift * 1.1, ax.y * max(0.0, S(ph, 1.0, ph0)) * lift * 1.1, 0), None)
		return d
	anims({"walk": (40, go(9, 14, 2.0)), "idle": (60, go(1.5, 2, 1.5))}, n=16)
	export("strider", ao_dist=0.6)


# ------------------------------------------------------------------ the First Keeper
def hewn(p, a, b, r0, r1, rows, n, mats=("statue", "statue_pale", "statue_dark"), core="fissure", depth=0.11, gap=0.05, sx=1.0, skip=(), jit=0.012, face=None):
	"""a limb of cut stone from a to b: courses of blocks that do not quite meet, with something shining behind the joints"""
	a, b = V(a), V(b)
	d = (b - a).normalized()
	u = d.cross(V(0, 1, 0) if abs(d.y) < 0.9 else V(1, 0, 0)).normalized()
	w = d.cross(u)
	if core:
		tube(p, core, [a.lerp(b, i / 4) for i in range(5)], [(r0 + (r1 - r0) * i / 4) * 0.84 for i in range(5)], n=12)
	for j in range(rows):
		f0, f1 = j / rows, (j + 1) / rows
		ra, rb = r0 + (r1 - r0) * f0, r0 + (r1 - r0) * f1
		for k in range(n):
			if (j, k) in skip:
				continue
			m = (k + 0.5 * (j % 2)) * 6.283 / n
			o = u * math.cos(m) * sx + w * math.sin(m)
			dep = depth * rnd(0.9, 1.1)
			q0 = a.lerp(b, f0 + 0.10 / rows) + o * (ra - dep + rnd(-jit, jit))
			q1 = a.lerp(b, f1 - 0.10 / rows) + o * (rb - dep + rnd(-jit, jit))
			wd = 2 * math.sin(math.pi / n) * (1 - gap)
			slab(p, mats[0] if rnd(0, 1) < 0.62 else mats[1 if rnd(0, 1) < 0.5 else 2], [q0, q0.lerp(q1, 0.5) + o * dep * 0.10, q1], o, [wd * ra, wd * (ra + rb) / 2 * 1.02, wd * rb], dep, 0.004, rnd(0.82, 1.14))


def firstkeeper():
	"""the statue that stood in the square of the drowned town: a keeper in his coat with a lamp in his hand. The lamp has been out for a very long time"""
	reset(620)
	part("root")
	hip = 1.55
	S3 = ("statue", "statue_pale", "statue_dark")
	# legs like piers, under the skirts of the coat
	for sd, nm in ((-1, "L"), (1, "R")):
		x = sd * 0.42
		ln, sn = "leg_" + nm, "shin_" + nm
		part(ln, "root", (x, 0, hip))
		hewn(ln, (x, 0, hip + 0.08), (x * 1.04, 0, 0.92), 0.40, 0.35, 2, 7)
		part(sn, ln, (x, 0, 0.92))
		hewn(sn, (x * 1.04, 0, 0.98), (x * 1.04, 0.02, 0.24), 0.36, 0.34, 2, 7)
		box(sn, "statue_dark", (0.70, 1.02, 0.30), (x * 1.04, -0.12, 0.0), bevel=0.06, base=True)
		sphere(sn, "statue", 1.0, (x * 1.04, -0.36, 0.26), scale=(0.33, 0.34, 0.22), seg=12, rings=8)
		torus(sn, "statue_pale", 0.36, 0.055, (x * 1.04, 0.02, 0.62), seg=18, segr=6)
		sphere(sn, "statue", 1.0, (x * 1.02, -0.02, 0.94), scale=(0.345, 0.345, 0.20), seg=14, rings=8)
		barn_patch(sn, Dome((x * 1.04, 0, 0.3), (0.40, 0.55, 0.40)), (sd, -0.4, 0.3), 9, 0.12, 0.34)
		weed(sn, (x * 1.04 + sd * 0.30, -0.1, 0.75), 0.70, 4, (sd * 0.10, 0, 0), 0.16)
	part("body", "root", (0, 0, hip))
	b = "body"
	# the coat: long carved folds, open in front, broken away in places
	for k in range(17):
		a = math.radians(-62 + 304 * k / 16)
		o = V(math.cos(a), math.sin(a) * 0.80, 0)
		if k in (5, 13):
			L_ = 0.62
		else:
			L_ = 1.18 + 0.10 * math.sin(k * 1.9)
		f = 1.0 if k % 2 else 0.93
		pts = [o * 0.60 * f + V(0, 0, hip + 0.44), o * 0.71 * f + V(0, 0, hip + 0.44 - L_ * 0.5), o * 0.86 * f + V(0, 0, hip + 0.44 - L_)]
		slab(b, S3[(k * 2) % 3] if k % 4 else "statue_pale", pts, o + V(0, 0, 0.12), [0.20, 0.245, 0.30], 0.13, 0.05 if k in (5, 13) else 0.02, rnd(0.86, 1.1))
	lathe(b, "statue_dark", [(0.0, 0.0), (0.50, 0.0), (0.52, 0.5), (0.0, 0.5)], (0, 0, hip - 0.15), n=14, scale=(1, 0.8, 1))
	# belt with a great buckle, and keys that have rusted into one lump
	for k in range(15):
		a = k * 6.283 / 15
		box(b, "statue_dark", (0.28, 0.12, 0.17), (math.cos(a) * 0.645, math.sin(a) * 0.52, hip + 0.45), (0, 0, math.degrees(math.atan2(math.sin(a) * 0.8, math.cos(a))) + 90), bevel=0.022)
	torus(b, "brass_dull", 0.165, 0.042, (0, -0.585, hip + 0.46), rot=(90, 0, 0), seg=4, segr=6, smooth=False)
	for k in range(4):
		tube(b, "bronze", [V(0.46 + 0.03 * k, -0.42, hip + 0.38), V(0.47 + 0.035 * k, -0.47, hip + 0.10 - 0.05 * (k % 2))], 0.026, n=5)
	torus(b, "bronze", 0.10, 0.022, (0.50, -0.44, hip + 0.36), rot=(80, 0, 20), seg=16, segr=5)
	# the trunk: two courses for the waist, plates over a glow for the chest
	chest = V(0, 0.02, hip + 1.18)
	hewn(b, (0, 0.01, hip + 0.50), (0, 0.01, hip + 0.84), 0.58, 0.64, 1, 11, sx=1.0, depth=0.14)
	sphere(b, "fissure", 1.0, chest, scale=(0.72, 0.52, 0.56), seg=22, rings=13)
	cracked(b, Dome(chest, (0.82, 0.60, 0.62)), 21, [("statue", 3), ("statue_pale", 1.2), ("statue_dark", 1)], thick=0.13, gap=0.024, sub=3, rough=0.022, warp=0.30)
	# lapels and buttons, carved
	for sx in (-1, 1):
		slab(b, "statue_pale", [V(sx * 0.11, -0.56, hip + 0.60), V(sx * 0.15, -0.63, hip + 1.05), V(sx * 0.34, -0.55, hip + 1.52)], (sx * 0.3, -1, 0.15), [0.15, 0.24, 0.16], 0.09, 0.01)
		for k in range(4):
			cyl(b, "statue_dark", 0.050, 0.05, (sx * (0.27 + 0.02 * k), -0.565 - 0.025 * math.sin(k), hip + 0.66 + 0.19 * k), rot=(90, 0, sx * -14), n=10)
	# the collar and a cape of slabs over the shoulders
	for k in range(15):
		a = math.radians(-40 + 260 * k / 14)
		o = V(math.cos(a), math.sin(a) * 0.80, 0)
		pts = [o * 0.42 + V(0, 0.02, hip + 1.82), o * 0.74 + V(0, 0.02, hip + 1.72), o * 0.98 + V(0, 0.02, hip + 1.36 - 0.10 * (k % 2))]
		slab(b, S3[k % 3], pts, o * 0.55 + V(0, 0, 1), [0.19, 0.28, 0.32], 0.12, 0.03, rnd(0.86, 1.12))
	hewn(b, (0, 0.02, hip + 1.72), (0, 0.00, hip + 2.04), 0.36, 0.33, 1, 9, core="fissure", depth=0.10)
	barn_patch(b, Dome(chest, (0.92, 0.72, 0.72)), (-0.75, -0.55, 0.25), 10, 0.12, 0.34)
	barn_patch(b, Dome(chest, (0.92, 0.72, 0.72)), (0.6, 0.75, -0.2), 9, 0.11, 0.32)
	for sx, y, z_ in ((-0.72, -0.20, 1.50), (0.80, 0.10, 1.46), (-0.30, 0.66, 1.60), (0.45, -0.52, 0.42), (-0.55, -0.42, 0.40)):
		weed(b, (sx, y, hip + z_), rnd(0.8, 1.25), 5, (sx * 0.12, y * 0.12, 0), 0.20)
	for k in range(15):
		a = math.radians(-40 + 260 * k / 14)
		o = V(math.cos(a), math.sin(a) * 0.80, 0)
		if k % 3 != 1:
			sphere(b, "statue_moss", 1.0, o * rnd(0.66, 0.80) + V(0, 0.02, hip + 1.79), scale=(rnd(0.10, 0.17), rnd(0.10, 0.16), 0.055), rot=(0, 0, rnd(0, 180)), seg=9, rings=6, bump=0.02)
	rope(b, [V(-0.86, -0.10, hip + 1.66), V(-0.40, -0.64, hip + 1.30), V(0.20, -0.68, hip + 0.84), V(0.62, -0.38, hip + 0.52)], 0.050)
	anchor(b, V(0.22, -0.74, hip + 0.80), (1, 0.1, 0), (0.05, 0, 1), 0.42, "bronze", 0.036)
	# the head: cap, brow, eyes that opened, and a beard like a waterfall
	part("head", "body", (0, 0.0, hip + 2.0))
	hd = "head"
	hc = V(0, -0.10, hip + 2.36)
	h0 = len(P(hd).chunks)
	sphere(hd, "fissure", 1.0, hc, scale=(0.33, 0.35, 0.38), seg=16, rings=11)
	cracked(hd, Dome(hc, (0.385, 0.405, 0.43)), 12, [("statue_pale", 2), ("statue", 2)], thick=0.10, gap=0.018, sub=3, rough=0.014, warp=0.25)
	slab(hd, "statue_pale", [hc + V(0, -0.40, 0.16), hc + V(0, -0.52, -0.02), hc + V(0, -0.50, -0.10)], (0, -1, 0.3), [0.10, 0.15, 0.12], 0.09, 0.0)
	for sx in (-1, 1):
		sphere(hd, "black", 1.0, hc + V(sx * 0.155, -0.355, 0.075), scale=(0.095, 0.060, 0.062), seg=12, rings=8)
		sphere(hd, "crystal_core", 1.0, hc + V(sx * 0.155, -0.400, 0.066), scale=(0.070, 0.030, 0.042), seg=10, rings=7)
		slab(hd, "statue", [hc + V(sx * 0.04, -0.44, 0.13), hc + V(sx * 0.17, -0.455, 0.165), hc + V(sx * 0.31, -0.35, 0.10)], (0, -0.8, 0.5), [0.09, 0.12, 0.07], 0.09, 0.0)
		slab(hd, "statue_pale", bez(hc + V(sx * 0.03, -0.49, -0.12), hc + V(sx * 0.22, -0.54, -0.12), hc + V(sx * 0.35, -0.42, -0.30), 5), (0, -1, 0.2), [0.10, 0.14, 0.14, 0.12, 0.09, 0.03], 0.08, 0.0)
		sphere(hd, "statue", 1.0, hc + V(sx * 0.39, 0.0, 0.0), scale=(0.055, 0.10, 0.12), seg=9, rings=7)
	for row, (y, z_, n_, L_, w_) in enumerate(((-0.34, -0.22, 9, 0.98, 0.17), (-0.43, -0.20, 7, 0.80, 0.17), (-0.50, -0.18, 5, 0.58, 0.16))):
		for k in range(n_):
			x = (k - (n_ - 1) / 2) / ((n_ - 1) / 2)
			q0 = hc + V(x * 0.34, y + 0.18 * x * x, z_ + 0.10 * abs(x))
			LL = L_ * (1 - 0.36 * x * x) * rnd(0.9, 1.08)
			slab(hd, "statue_pale" if (k + row) % 2 else "statue", [q0, q0 + V(x * 0.05, -0.10, -LL * 0.45), q0 + V(x * 0.02 + 0.04 * math.sin(k * 2.0 + row), -0.06, -LL)], (x * 0.4, -1, 0.1), [w_, w_ * 0.95, w_ * 0.35], 0.09, 0.02, rnd(0.88, 1.12))
	for k in range(9):
		a = math.radians(20 + 140 * k / 8)
		o = V(math.cos(a), math.sin(a), 0)
		slab(hd, "statue_pale", [hc + o * 0.36 + V(0, 0, 0.16), hc + o * 0.44 + V(0, 0, -0.10), hc + o * 0.42 + V(0, 0, -0.38)], o, [0.13, 0.15, 0.08], 0.07, 0.02)
	c0 = len(P(hd).chunks)
	lathe(hd, "statue_dark", [(0.40, 0.18), (0.455, 0.20), (0.465, 0.36), (0.42, 0.38)], hc, n=18, scale=(1, 1.06, 1), smooth=False)
	lathe(hd, "statue", [(0.42, 0.36), (0.55, 0.45), (0.56, 0.52), (0.44, 0.60), (0.20, 0.645), (0.0, 0.65)], hc, n=18, scale=(1, 1.05, 1), smooth=False)
	slab(hd, "statue_dark", [hc + V(0, -0.42, 0.24), hc + V(0, -0.54, 0.22), hc + V(0, -0.62, 0.18)], (0, -0.3, 1), [0.62, 0.54, 0.36], 0.06, 0.0)
	anchor(hd, hc + V(0, -0.515, 0.29), (1, 0, 0), (0, -0.1, 1), 0.15, "brass_dull", 0.018)
	barn_patch(hd, Dome(hc + V(0, 0, 0.42), (0.55, 0.57, 0.24)), (-0.6, 0.3, 0.8), 6, 0.09, 0.22)
	weed(hd, hc + V(0.42, 0.05, 0.45), 0.7, 4, (0.12, 0, 0), 0.16)
	# the cap sits well back on his head
	X = Matrix.Translation(hc + V(0, 0.10, 0.06)) @ Euler((math.radians(-17), 0, 0)).to_matrix().to_4x4() @ Matrix.Translation(-hc)
	for bm, _, _ in P(hd).chunks[c0:]:
		bmesh.ops.transform(bm, matrix=X, verts=bm.verts)
	X = Matrix.Translation(hc + V(0, -0.05, 0.02)) @ Euler((math.radians(-27), 0, 0)).to_matrix().to_4x4() @ Matrix.Scale(1.30, 4) @ Matrix.Translation(-hc)
	for bm, _, _ in P(hd).chunks[h0:]:
		bmesh.ops.transform(bm, matrix=X, verts=bm.verts)
	# his eyes, once somebody has lit his lamp
	part("eyelight", "head", (0, 0, hip + 2.36))
	for sx in (-1, 1):
		sphere("eyelight", "window", 1.0, hc + V(sx * 0.155, -0.404, 0.066), scale=(0.074, 0.036, 0.046), seg=10, rings=7)
	for bm, _, _ in P("eyelight").chunks:
		bmesh.ops.transform(bm, matrix=X, verts=bm.verts)
	# arms. The left is a fist; the right holds the lamp out in front of him
	for sd, nm in ((-1, "L"), (1, "R")):
		sh = V(sd * 0.90, 0.02, hip + 1.46)
		an, fn = "arm_" + nm, "fore_" + nm
		part(an, "body", sh)
		sphere(an, "fissure", 0.30, sh, seg=12, rings=8)
		cracked(an, Dome(sh, (0.37, 0.37, 0.37)), 9, [("statue", 2), ("statue_dark", 1)], thick=0.10, gap=0.02, sub=2, rough=0.015)
		el = sh + V(sd * 0.20, 0.0, -0.78)
		hewn(an, sh + V(sd * 0.05, 0, -0.18), el, 0.29, 0.26, 2, 7, depth=0.10)
		part(fn, an, el)
		wr = el + V(sd * 0.02, -0.06, -0.66)
		hewn(fn, el + V(0, 0, 0.06), wr, 0.28, 0.24, 2, 7, depth=0.10)
		for k in range(8):
			a = k * 6.283 / 8
			box(fn, "statue_pale", (0.235, 0.10, 0.20), wr + V(math.cos(a) * 0.27, math.sin(a) * 0.27, 0.06), (0, 0, math.degrees(a) + 90), bevel=0.024)
		hn = wr + V(0, -0.02, -0.24)
		box(fn, "statue", (0.36, 0.42, 0.34), hn, (0, 0, 0), bevel=0.07)
		for k in range(4):
			y = (k - 1.5) * 0.10
			box(fn, "statue_pale", (0.24, 0.094, 0.15), hn + V(sd * 0.05, y, -0.20), (0, 0, 0), bevel=0.03)
			box(fn, "statue_pale", (0.10, 0.092, 0.20), hn + V(-sd * 0.16, y, -0.13), (0, 0, 0), bevel=0.03)
		box(fn, "statue", (0.11, 0.24, 0.12), hn + V(-sd * 0.16, -0.18, 0.02), (24, 0, 0), bevel=0.035)
	# the lamp: as big as a cottage window, brass gone green, the glass cracked and dark
	lh = V(1.12, -0.10, hip + 1.46 - 0.78 - 0.66 - 0.40)
	part("lamp", "fore_R", lh)
	lp = "lamp"
	torus(lp, "bronze", 0.17, 0.040, lh + V(0, 0, -0.02), rot=(90, 0, 90), seg=22, segr=7)
	z0 = lh.z - 1.16
	lathe(lp, "shell_teal", [(0.0, 0.0), (0.26, 0.0), (0.31, 0.04), (0.31, 0.11), (0.24, 0.16), (0.0, 0.17)], (lh.x, lh.y, z0), n=8, smooth=False)
	for k in range(8):
		a = k * 6.283 / 8 + 0.39
		tube(lp, "brass_dull", [V(lh.x, lh.y, z0) + V(math.cos(a) * r_, math.sin(a) * r_, z_) for r_, z_ in ((0.235, 0.14), (0.265, 0.40), (0.225, 0.72))], 0.026, n=5)
		if k in (1, 6):
			continue
		a1 = a + 6.283 / 8
		for r0_, z0_, r1_, z1_ in ((0.225, 0.15, 0.255, 0.42), (0.255, 0.42, 0.215, 0.70)):
			bm = bmesh.new()
			vs = [bm.verts.new(V(lh.x + math.cos(m) * r_, lh.y + math.sin(m) * r_, z0 + z_)) for m, r_, z_ in ((a, r0_, z0_), (a1, r0_, z0_), (a1, r1_, z1_), (a, r1_, z1_))]
			bm.faces.new(vs)
			kit._put(lp, bm, "glass_dead", (0, 0, 0), (0, 0, 0), rnd(0.8, 1.2), False)
	lathe(lp, "shell_teal", [(0.27, 0.70), (0.33, 0.73), (0.30, 0.80), (0.18, 0.92), (0.09, 0.98), (0.075, 1.06), (0.0, 1.07)], (lh.x, lh.y, z0), n=8, smooth=False)
	torus(lp, "brass", 0.272, 0.020, (lh.x, lh.y, z0 + 0.41), seg=24, segr=5)
	weed(lp, (lh.x + 0.2, lh.y, z0 + 0.06), 0.55, 4, (0.05, 0, 0), 0.13)
	barn_patch(lp, Dome((lh.x, lh.y, z0 + 0.4), (0.30, 0.30, 0.42)), (0.8, -0.3, -0.5), 5, 0.065, 0.16)
	marker("lamp_at", (lh.x, lh.y, z0 + 0.42), "lamp")
	# the flame somebody lights in it at the end
	part("flame", "lamp", (lh.x, lh.y, z0 + 0.20))
	lathe("flame", "glass_hot" if "glass_hot" in kit.PAL else "glass", [(0.0, 0.0), (0.10, 0.06), (0.125, 0.16), (0.085, 0.30), (0.030, 0.42), (0.0, 0.47)], (lh.x, lh.y, z0 + 0.18), n=12)
	for k in range(8):
		a, a1 = k * 6.283 / 8 + 0.39 + 0.03, (k + 1) * 6.283 / 8 + 0.39 - 0.03
		for r0_, z0_, r1_, z1_ in ((0.232, 0.15, 0.262, 0.42), (0.262, 0.42, 0.222, 0.70)):
			bm = bmesh.new()
			bm.faces.new([bm.verts.new(V(lh.x + math.cos(m) * r_, lh.y + math.sin(m) * r_, z0 + z_)) for m, r_, z_ in ((a, r0_, z0_), (a1, r0_, z0_), (a1, r1_, z1_), (a, r1_, z1_))])
			kit._put("flame", bm, "window", (0, 0, 0), (0, 0, 0), 1.0, False)
	# the crust: three growths of dark crystal the defences have to break off him, each a part of its own
	part("crust1", "body", (0, 0.3, hip + 1.6))
	k1 = "crust1"
	for q, d, s_, n_ in ((V(-0.62, 0.30, hip + 1.62), (-0.55, 0.45, 1), 1.25, 7), (V(0.55, 0.38, hip + 1.66), (0.50, 0.50, 1), 1.05, 6), (V(0.0, 0.62, hip + 1.45), (0, 1.0, 0.8), 1.10, 7), (V(-0.95, 0.0, hip + 1.52), (-1, 0.0, 0.8), 0.62, 5), (V(0.98, 0.10, hip + 1.50), (1, 0.1, 0.9), 0.55, 5)):
		cluster(k1, q, d, s_, n_, 0.55)
	part("crust2", "body", (0, -0.5, hip + 1.1))
	k2 = "crust2"
	for q, d, s_, n_ in ((V(-0.34, -0.58, hip + 1.20), (-0.4, -1, 0.35), 0.66, 6), (V(0.36, -0.58, hip + 1.02), (0.45, -1, 0.10), 0.56, 6), (V(-0.60, -0.36, hip + 0.62), (-0.9, -0.7, -0.1), 0.50, 5), (V(0.02, -0.60, hip + 1.45), (0.05, -1, 0.6), 0.46, 5), (V(0.66, -0.20, hip + 0.60), (1, -0.4, 0.0), 0.46, 4)):
		cluster(k2, q, d, s_, n_, 0.75)
	part("crust3", "head", (0, 0, hip + 2.8))
	k3 = "crust3"
	# half a crown, growing up out of the back of his cap and down one side of his face
	for k in range(7):
		a = math.radians(-10 + 200 * k / 6)
		o = V(math.cos(a), math.sin(a), 0)
		crystal(k3, hc + V(o.x * 0.50, 0.12 + o.y * 0.46, 0.50), o * 0.55 + V(0, 0.10, 1), 0.98 if k % 2 else 0.66, 0.145 if k % 2 else 0.120)
	cluster(k3, hc + V(0.46, -0.16, 0.14), (1.0, -0.35, 0.5), 0.46, 5, 0.6)
	build_objects()
	w, i = walk_spec(step=17, knee=20, swing=7, elbow=8, bob=0.05, sway=3.0,
		extra_walk={"arm_R": lambda ph: (None, (30 + S(ph, 4), 0, 0), None), "fore_R": lambda ph: (None, (42 + S(ph, 3, 0.2), 0, 0), None), "head": lambda ph: (None, (5 + S(ph * 2, 1.5), 0, S(ph, 5, 0.3)), None)},
		extra_idle={"arm_R": lambda ph: (None, (30 + S(ph, 2), 0, 0), None), "fore_R": lambda ph: (None, (42, 0, 0), None)})
	# the lamp always hangs straight down, whatever the arm does
	w["lamp"] = lambda ph: (None, (-(72 + S(ph, 4) + S(ph, 3, 0.2)) * -1.0 + S(ph * 2, 4), S(ph, 6), 0), None)
	i["lamp"] = lambda ph: (None, (72 + S(ph, 3), S(ph, 3), 0), None)
	def ease(x):
		x = max(0.0, min(1.0, x))
		return x * x * (3 - 2 * x)
	up = lambda ph: ease(ph / 0.45) * (1 - ease((ph - 0.50) / 0.14)) if ph < 0.98 else 0.0
	hit = lambda ph: ease((ph - 0.50) / 0.14) * (1 - ease((ph - 0.72) / 0.28))
	slam = {"arm_L": lambda ph: (None, (150 * up(ph) + 34 * hit(ph), 0, 0), None), "fore_L": lambda ph: (None, (34 * up(ph) + 10 * hit(ph), 0, 0), None),
		"body": lambda ph: ((0, 0, -0.22 * hit(ph)), (-9 * up(ph) + 24 * hit(ph), 0, 14 * up(ph) - 12 * hit(ph)), None), "head": lambda ph: (None, (10 * up(ph) - 8 * hit(ph), 0, 0), None),
		"arm_R": lambda ph: (None, (30, 0, 0), None), "fore_R": lambda ph: (None, (42, 0, 0), None), "lamp": lambda ph: (None, (72 - 20 * hit(ph), 0, 0), None),
		"leg_L": lambda ph: (None, (10 * hit(ph), 0, 0), None), "shin_L": lambda ph: (None, (-16 * hit(ph), 0, 0), None), "leg_R": lambda ph: (None, (6 * hit(ph), 0, 0), None), "shin_R": lambda ph: (None, (-10 * hit(ph), 0, 0), None)}
	look = {"arm_R": lambda ph: (None, (96 + S(ph, 3), 0, 0), None), "fore_R": lambda ph: (None, (26, 0, 0), None), "lamp": lambda ph: (None, (122 + S(ph, 8), S(ph, 6, 0.2), 0), None), "body": lambda ph: (None, (-5, 0, S(ph, 7)), None),
		"head": lambda ph: (None, (-6, 0, S(ph, 10)), None), "arm_L": lambda ph: (None, (-10, 0, 0), None), "fore_L": lambda ph: (None, (12, 0, 0), None)}
	kneel = {"body": lambda ph: ((0, 0.06, -0.86), (13 + S(ph, 0.6), 0, 0), None), "head": lambda ph: (None, (16 + S(ph, 0.8), 0, 0), None),
		"leg_L": lambda ph: ((0, 0, -0.86), (86, 0, 0), None), "shin_L": lambda ph: (None, (-86, 0, 0), None), "leg_R": lambda ph: ((0, 0.05, -0.86), (-6, 0, 0), None), "shin_R": lambda ph: (None, (-84, 0, 0), None),
		"arm_L": lambda ph: (None, (30, 0, 0), None), "fore_L": lambda ph: (None, (40, 0, 0), None), "arm_R": lambda ph: (None, (52, 0, 0), None), "fore_R": lambda ph: (None, (52, 0, 0), None), "lamp": lambda ph: (None, (117 + S(ph, 1.5), 0, 0), None)}
	anims(limbs({"walk": (64, w), "idle": (90, i), "slam": (44, slam), "look": (70, look), "kneel": (80, kneel)}), n=16)
	export("firstkeeper", ao_dist=0.6)


ALL = {"ramhead": ramhead, "glassback": glassback, "splinter": splinter, "suit": suit, "tern": tern, "kelpwife": kelpwife, "strider": strider, "firstkeeper": firstkeeper}
if __name__ == "__main__":
	which = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["all"]
	for k, fn in ALL.items():
		if "all" in which or k in which:
			fn()
