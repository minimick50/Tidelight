"""The friendly things of chapter 4: the Tide Engine and the Singing Stone, Pell the diver, the Bell Guard, the Sea Ray and the Little Angler,
and what stands in the north: the great arch, the pillars and the crystals from the north isle painting. Clean light is warm; the sea's own crystal is clear blue."""
from kit import *
import kit
import critter
from critter import *
from creatures import crab_walk_spec
from people import boots, fist, pouch, buckle, cloth, lock, walk_spec, limbs, lantern_big
from pets import glow_eye
from towers import beam, bolt, wave, lashing, around, star, plinth, rail, pennant, foot_lantern, arch_window, hang, shells
from towers2 import anchor, wheel, swag
from north import crystal, cluster, hewn, DARK
from skin import Skin, lay, mix, step, fbm, decal
from mathutils import noise


kit.PAL.update({
	"sea_glass":  ((0.120, 0.420, 0.560), 0.08, 0.10, (0.05, 0.42, 0.70), 0.55, 0.0),
	"sea_glass_mid": ((0.230, 0.620, 0.760), 0.08, 0.10, (0.10, 0.62, 0.90), 0.80, 0.0),
	"sea_glass_hi": ((0.620, 0.920, 0.980), 0.10, 0.0, (0.40, 0.88, 1.00), 1.10, 0.0),
	"sea_glass_core": ((0.900, 1.000, 1.000), 0.20, 0.0, (0.60, 0.95, 1.00), 1.90, 0.0),
	"tidewater":  ((0.170, 0.560, 0.620), 0.05, 0.0, (0.08, 0.50, 0.62), 0.55, 0.0),
	"foam_white": ((0.900, 0.960, 0.960), 0.60, 0.0, (0.40, 0.55, 0.58), 0.25, 0.0),
	"copper":     ((0.700, 0.350, 0.200), 0.36, 0.45, None, 0, 0.0),
	"copper_old": ((0.480, 0.260, 0.170), 0.46, 0.40, None, 0, 0.0),
	"whale_teal": ((0.110, 0.330, 0.350), 0.50, 0.25, None, 0, 0.0),
	"skin_brown": ((0.330, 0.190, 0.120), 0.70, 0.0, None, 0, 0.0),
	"stubble":    ((0.640, 0.620, 0.590), 0.90, 0.0, None, 0, 0.0),
	"canvas_dress": ((0.560, 0.470, 0.330), 0.95, 0.0, None, 0, 0.10),
	"wool_red":   ((0.520, 0.120, 0.090), 0.95, 0.0, None, 0, 0.0),
	"ruin":       ((0.400, 0.385, 0.345), 0.94, 0.0, None, 0, 0.95),
	"ruin_pale":  ((0.520, 0.490, 0.425), 0.94, 0.0, None, 0, 0.80),
	"ruin_dark":  ((0.265, 0.265, 0.255), 0.94, 0.0, None, 0, 1.00),
	"ruin_moss":  ((0.330, 0.330, 0.090), 0.95, 0.0, None, 0, 1.0),
	"ray_blue":   ((0.090, 0.260, 0.340), 0.40, 0.0, None, 0, 0.0),
	"ray_pale":   ((0.640, 0.760, 0.740), 0.45, 0.0, None, 0, 0.0),
	"serp_skin":  ((0.050, 0.240, 0.250), 0.42, 0.0, None, 0, 0.0),
	"ray_spot":   ((1.000, 0.760, 0.400), 0.40, 0.0, (1.00, 0.62, 0.22), 0.70, 0.0),
	"angler":     ((0.330, 0.150, 0.110), 0.55, 0.0, None, 0, 0.0),
	"angler_pale": ((0.660, 0.420, 0.270), 0.55, 0.0, None, 0, 0.0),
	"rubber":     ((0.075, 0.070, 0.070), 0.70, 0.0, None, 0, 0.0),
	"lead":       ((0.215, 0.225, 0.240), 0.62, 0.25, None, 0, 0.0),
	"bark":       ((0.200, 0.150, 0.100), 0.92, 0.0, None, 0, 0.1),
	"leaf":       ((0.235, 0.330, 0.105), 0.85, 0.0, None, 0, 0.0),
	"leaf_olive": ((0.330, 0.380, 0.150), 0.85, 0.0, None, 0, 0.0),
	"enamel":     ((0.070, 0.250, 0.290), 0.30, 0.15, None, 0, 0.0),
})
CLEAR = ("sea_glass", "sea_glass_mid", "sea_glass_hi", "sea_glass_core")


# ------------------------------------------------------------------ Tide Engine
def tide_engine(lvl):
	"""a brass whale on a round pump house: it drinks from the sea and gives it back all at once"""
	reset(640 + lvl)
	part("base")
	b = "base"
	k = [0.92, 0.97, 1.0][lvl - 1]
	top = plinth(0.90 * k, 0.80 * k, [0.34, 0.44, 0.52][lvl - 1])
	arch_window(b, around(0.865 * k, -math.pi / 2 - 0.55, 0.06), 0.17, 0.26, rot=-0.55)
	arch_window(b, around(0.865 * k, -math.pi / 2 + 0.62, 0.06), 0.17, 0.26, rot=0.62)
	# the intake: a fat copper pipe coming up over the wall, with a sea cock on it
	pipe = [around(1.02 * k, -math.pi / 2 + 0.02, 0.02), around(1.02 * k, -math.pi / 2 + 0.02, top * 0.62), around(0.90 * k, -math.pi / 2 + 0.02, top + 0.10), around(0.66 * k, -math.pi / 2 + 0.02, top + 0.12)]
	tube(b, "copper", pipe, 0.085 * k, n=12)
	for q, d in ((pipe[0] + V(0, 0, 0.05), (0, 0, 1)), (pipe[1], (0, 0, 1)), (pipe[3], (0, 1, 0))):
		torus(b, "brass", 0.095 * k, 0.026, q, rot=rot_to(d), seg=16, segr=6)
	wh = pipe[1] + V(0, -0.13, 0.06)
	torus(b, "brass", 0.085, 0.018, wh, rot=(90, 0, 0), seg=18, segr=6)
	for i in range(4):
		a = i * math.pi / 2 + 0.4
		tube(b, "brass_old", [wh, wh + V(math.cos(a) * 0.08, 0, math.sin(a) * 0.08)], 0.011, n=4)
	tube(b, "brass_old", [wh, pipe[1] + V(0, 0, 0.06)], 0.018, n=5)
	barn_patch(b, Dome((0.34, -0.72, 0.14), (0.20, 0.20, 0.14)), (0.5, -1, 0.2), 6, 0.055, 0.14)
	star(b, around(0.90 * k, -math.pi / 2 + 1.15, 0.22), around(1, -math.pi / 2 + 1.15, 0.2), 0.085, 0.4)
	weed(b, around(0.86 * k, -math.pi / 2 - 1.1, top), 0.34, 3, (-0.05, -0.05, 0), 0.08)
	if lvl >= 2:
		rail(b, 0.77 * k, top, 12, 0.17, 1, 0.024, 0.012, gap=lambda i: i in (8, 9))
		for sx in (-1, 1):
			a = -math.pi / 2 + sx * 1.02
			foot_lantern(b, around(0.74 * k, a, top + 0.01), 0.95)
	# the engine: everything above here turns
	part("turret", pivot=(0, 0, top))
	t = "turret"
	s = [0.86, 0.96, 1.06][lvl - 1]
	n0 = len(P(t).chunks)
	cyl(t, "timber_dark", 0.52, 0.06, (0, 0, 0.0), n=20, smooth=False)
	torus(t, "brass_old", 0.52, 0.024, (0, 0, 0.05), seg=28, segr=5)
	for sx in (-1, 1):
		beam(t, (sx * 0.27, -0.26, 0.10), (sx * 0.27, 0.40, 0.10), 0.12, 0.12, "timber", straps=(0.08, 0.92))
		for y in (-0.16, 0.30):
			beam(t, (sx * 0.27, y, 0.12), (sx * 0.20, y, 0.36), 0.09, 0.09, "timber", up=(0, 1, 0))
	# the whale: a boiler for a body, brow of teal plate, a mouth like a shovel
	zc = 0.56
	body = [(0.10, 0.52), (0.20, 0.46), (0.275, 0.34), (0.315, 0.16), (0.325, -0.06), (0.315, -0.24), (0.300, -0.36)]
	lathe(t, "copper", [(0.0, 0.54)] + body, (0, 0, zc), n=26, rot=(-90, 0, 0))
	for y, r in ((0.40, 0.250), (0.18, 0.318), (-0.06, 0.330), (-0.30, 0.312)):
		torus(t, "brass", r, 0.022, (0, y, zc), rot=(90, 0, 0), seg=28, segr=5)
		for i in range(14):
			bolt(t, V(math.cos(i * 6.283 / 14) * (r + 0.020), y, zc + math.sin(i * 6.283 / 14) * (r + 0.020)), 0.013, "brass_old")
	# head
	jaw_y = -0.36
	for i in range(7):
		a = math.radians(-14 + 208 * i / 6)
		o = V(math.cos(a), 0, math.sin(a))
		pts = [V(0, -0.22, zc) + o * 0.325, V(0, jaw_y - 0.06, zc + 0.02) + V(o.x * 0.37, 0, o.z * 0.30), V(0, jaw_y - 0.26, zc - 0.02) + V(o.x * 0.44, 0, o.z * 0.22), V(0, jaw_y - 0.40, zc - 0.06) + V(o.x * 0.46, 0, o.z * 0.145)]
		slab(t, "whale_teal", pts, [o, o + V(0, -0.2, 0.1), o + V(0, -0.35, 0.25), o + V(0, -0.35, 0.25)], [0.165, 0.200, 0.205, 0.160], 0.045, 0.0, rnd(0.88, 1.12))
	tube(t, "brass", [V(0, jaw_y - 0.40, zc - 0.045) + V(math.cos(math.radians(-14 + 208 * i / 14)) * 0.465, 0, math.sin(math.radians(-14 + 208 * i / 14)) * 0.165) for i in range(15)], 0.030, n=7)
	slab(t, "copper_old", [V(0, -0.24, zc - 0.29), V(0, jaw_y - 0.10, zc - 0.27), V(0, jaw_y - 0.40, zc - 0.17)], (0, 0.1, 1), [0.46, 0.66, 0.90], 0.05, 0.0)
	tube(t, "brass", [V(-0.46, jaw_y - 0.40, zc - 0.10), V(-0.24, jaw_y - 0.43, zc - 0.155), V(0, jaw_y - 0.44, zc - 0.165), V(0.24, jaw_y - 0.43, zc - 0.155), V(0.46, jaw_y - 0.40, zc - 0.10)], 0.028, n=7)
	# the water waiting behind its teeth
	sphere(t, "tidewater", 1.0, (0, jaw_y - 0.18, zc - 0.05), scale=(0.37, 0.20, 0.13), seg=16, rings=9)
	for i in range(5):
		sphere(t, "foam_white", rnd(0.035, 0.055), (-0.24 + 0.12 * i, jaw_y - 0.345 + 0.01 * (i % 2), zc - 0.085 + 0.02 * (i % 2)), seg=8, rings=6)
	for i in range(9):
		x = (i - 4) * 0.092
		cone(t, "cream", 0.030, 0.075, (x, jaw_y - 0.40, zc + 0.095 - 0.10 * abs(x) ** 1.4), n=6, rot=(180, 0, 0), smooth=False)
	for sx in (-1, 1):
		e = V(sx * 0.325, -0.34, zc + 0.145)
		d = V(sx * 0.80, -0.50, 0.35).normalized()
		torus(t, "brass", 0.072, 0.020, e, rot=rot_to(d), seg=18, segr=6)
		sphere(t, "glass", 0.058, e, scale=(1, 1, 1), seg=12, rings=8)
		slab(t, "whale_teal", [e + V(0, 0.09, 0.06), e + V(sx * 0.03, 0, 0.095), e + V(0, -0.10, 0.055)], (sx * 0.8, -0.1, 0.7), [0.03, 0.05, 0.02], 0.025, 0.0)
		# fins that are also the handles it is trained round by
		slab(t, "whale_teal", bez(V(sx * 0.32, 0.02, zc - 0.10), V(sx * 0.58, 0.06, zc - 0.10), V(sx * 0.70, 0.26, zc - 0.22), 5), (0, -0.3, 1), [0.20, 0.22, 0.20, 0.16, 0.11, 0.04], 0.035, 0.0)
	# the blowhole: a safety valve and a gauge
	lathe(t, "brass", [(0.10, 0.0), (0.085, 0.04), (0.055, 0.07), (0.055, 0.15), (0.075, 0.17), (0.075, 0.20), (0.0, 0.215)], (0, 0.04, zc + 0.315), n=14, smooth=False)
	g = V(0.15, 0.24, zc + 0.30)
	tube(t, "copper", [V(0.10, 0.22, zc + 0.24), g], 0.022, n=6)
	cyl(t, "brass", 0.070, 0.04, g + V(0, 0.0, 0.03), rot=(60, 0, 0), n=16, bevel=0.006)
	cyl(t, "cream", 0.056, 0.008, g + V(0, -0.035, 0.05), rot=(60, 0, 0), n=16)
	tube(t, "knit_red" if "knit_red" in kit.PAL else "coral", [g + V(0, -0.040, 0.052), g + V(0.03, -0.045, 0.080)], 0.006, n=4)
	# tail: copper pipes to a pair of brass flukes
	tail = [V(0, 0.50, zc), V(0, 0.66, zc + 0.05), V(0, 0.76, zc + 0.20), V(0, 0.78, zc + 0.36)]
	tube(t, "copper", tail, [0.13, 0.10, 0.075, 0.060], n=12)
	fl = [0.8, 0.95, 1.12][lvl - 1]
	for sx in (-1, 1):
		slab(t, "brass" if lvl == 3 else "whale_teal", bez(tail[-1] - V(0, 0, 0.02), tail[-1] + V(sx * 0.20 * fl, 0.02, 0.16 * fl), tail[-1] + V(sx * 0.40 * fl, 0.06, 0.12 * fl), 5), (0, -1, 0.35), [0.10, 0.17 * fl, 0.19 * fl, 0.16 * fl, 0.10 * fl, 0.02], 0.030, 0.0)
	torus(t, "brass", 0.082, 0.018, tail[2], rot=(40, 0, 0), seg=14, segr=5)
	if lvl >= 2:
		# glass tanks at its sides, with the sea in them
		for sx in ((1,) if lvl == 2 else (-1, 1)):
			c = V(sx * 0.42, 0.26, 0.06)
			lathe(t, "tidewater", [(0.0, 0.04), (0.092, 0.04), (0.092, 0.30 + 0.08 * (lvl - 2)), (0.0, 0.32 + 0.08 * (lvl - 2))], c, n=16)
			for z_ in (0.0, 0.34 + 0.08 * (lvl - 2)):
				lathe(t, "brass", [(0.0, 0.0), (0.115, 0.0), (0.115, 0.045), (0.0, 0.055)], c + V(0, 0, z_), n=16, smooth=False)
			for i in range(4):
				a = i * math.pi / 2 + 0.78
				tube(t, "brass_old", [c + around(0.105, a, 0.03), c + around(0.105, a, 0.36 + 0.08 * (lvl - 2))], 0.010, n=4)
			tube(t, "copper", [c + V(0, 0, 0.40 + 0.08 * (lvl - 2)), c + V(-sx * 0.02, 0, 0.50 + 0.08 * (lvl - 2)), V(sx * 0.24, 0.20, zc + 0.20)], 0.030, n=8)
	# the paddle that drives it, on the left
	part("wheel", t, (-0.52 * s, 0.10 * s, top + 0.40 * s))
	w0 = len(P("wheel").chunks)
	wx = -0.52
	R = 0.30 if lvl < 3 else 0.335
	if lvl == 3:
		wx = -0.60
	c = V(wx, 0.10, 0.40)
	for dx in (-0.055, 0.055):
		torus("wheel", "timber", R, 0.026, c + V(dx, 0, 0), rot=(0, 90, 0), seg=22, segr=5)
		for i in range(8):
			a = i * math.pi / 4
			tube("wheel", "timber", [c + V(dx, 0, 0), c + V(dx, math.cos(a) * R, math.sin(a) * R)], 0.016, n=4)
	for i in range(8):
		a = i * math.pi / 4
		box("wheel", "wood_pale", (0.16, 0.13, 0.018), c + V(0, math.cos(a) * (R + 0.02), math.sin(a) * (R + 0.02)), (math.degrees(a), 0, 0), bevel=0.005)
	cyl("wheel", "brass", 0.05, 0.20, c - V(0.10, 0, 0), rot=(0, 90, 0), n=12)
	tube(t, "brass_old", [c, V(-0.24, 0.10, 0.46)], 0.028, n=6)
	_parts_ = P("wheel")
	_parts_.pivot = V(c.x * s, c.y * s, top + c.z * s)
	if lvl == 3:
		pennant(t, V(0, 0.62, zc + 0.10), 0.16, 0.46, "teal_cloth")
		for sx in (-1, 1):
			wave(t, V(sx * 0.340, 0.04, zc + 0.06), (0, 1, 0), (sx * -0.15, 0, 1), 0.105, "brass", 0.013, out=(sx, 0, 0))
	for pn, m in ((t, n0), ("wheel", w0)):
		for bm, _, _ in P(pn).chunks[m:]:
			bmesh.ops.transform(bm, matrix=Matrix.Translation(V(0, 0, top)) @ Matrix.Scale(s, 4), verts=bm.verts)
	marker("muzzle", (0, (jaw_y - 0.42) * s, top + (zc - 0.04) * s), t)
	build_objects()
	anims({"idle": (60, {"wheel": lambda ph: (None, (-360 * ph, 0, 0), None)})}, n=16)
	export("wave_%d" % lvl)


# ------------------------------------------------------------------ Singing Stone
def singing_stone(lvl):
	"""a crystal from the north held between brass arms: it hums, and everything near it keeps time"""
	reset(650 + lvl)
	part("base")
	b = "base"
	k = [0.88, 0.94, 1.0][lvl - 1]
	top = plinth(0.82 * k, 0.70 * k, [0.30, 0.38, 0.46][lvl - 1])
	# a dish of bronze with the rings of a note cut in it
	lathe(b, "bronze", [(0.62 * k, 0.0), (0.66 * k, 0.03), (0.66 * k, 0.08), (0.60 * k, 0.10), (0.56 * k, 0.085)], (0, 0, top - 0.01), n=30, smooth=False)
	lathe(b, "enamel", [(0.0, 0.010), (0.585 * k, 0.012), (0.575 * k, 0.082), (0.40 * k, 0.050), (0.0, 0.038)], (0, 0, top - 0.01), n=30)
	for r, z_ in ((0.50, 0.066), (0.24, 0.036)):
		torus(b, "brass", r * k, 0.014, (0, 0, top + z_ - 0.006), seg=30, segr=4)
	for i in range(8):
		a = i * math.pi / 4
		slab(b, "brass", [around(0.25 * k, a, top + 0.026), around((0.48 if i % 2 == 0 else 0.40) * k, a, top + 0.054)], (0, 0, 1), [0.085 if i % 2 == 0 else 0.055, 0.012], 0.014, 0.0)
	for i in range([3, 5, 7][lvl - 1]):
		a = i * 6.283 / [3, 5, 7][lvl - 1] + 0.25
		cluster(b, around(0.19 * k, a, top + 0.03), around(0.8, a, 1.0), 0.17 + 0.06 * (i % 2), 4, 0.6, CLEAR, 0.17, core=False)
	N = [3, 4, 4][lvl - 1]
	H = [0.98, 1.16, 1.36][lvl - 1]
	for i in range(N):
		a = i * 6.283 / N + (math.pi / 6 if N == 3 else math.pi / 4)
		o = around(1, a, 0)
		pts = bez(o * 0.60 * k + V(0, 0, top + 0.02), o * 0.86 * k + V(0, 0, top + H * 0.52), o * 0.20 * k + V(0, 0, top + H), 9)
		side = V(-o.y, o.x, 0)
		slab(b, "brass", pts, [(o + V(0, 0, 0.1 + 0.9 * (j / 9) ** 2)).normalized() for j in range(10)], [0.115, 0.11, 0.10, 0.092, 0.085, 0.078, 0.070, 0.060, 0.048, 0.030], 0.045, 0.0)
		slab(b, "whale_teal", [q + V(0, 0, 0.012) + o * 0.040 for q in pts[1:7]], [(o + V(0, 0, 0.1 + 0.9 * (j / 9) ** 2)).normalized() for j in range(1, 7)], 0.045, 0.014, 0.0)
		sphere(b, "brass", 0.052, pts[-1] + V(0, 0, 0.0), seg=10, rings=8)
		box(b, "stone_pale", (0.22, 0.22, 0.13), o * 0.63 * k + V(0, 0, top + 0.03), (0, 0, math.degrees(a)), bevel=0.028)
		if lvl >= 2:
			# a bell or a shell hung from each arm
			q = pts[5] + o * 0.05
			tube(b, "brass_old", [q, q + o * 0.10 + V(0, 0, 0.02)], 0.013, n=5)
			c = q + o * 0.10 - V(0, 0, 0.02)
			lathe(b, "brass", [(0.0, 0.0), (0.030, -0.012), (0.042, -0.055), (0.060, -0.095), (0.050, -0.10), (0.0, -0.06)], c, n=12)
			sphere(b, "brass_old", 0.014, c - V(0, 0, 0.11), seg=6, rings=4)
	wave(b, V(0, -0.805 * k, top * 0.52), (1, 0, 0), (0, 0.10, 1), 0.13 * k, "brass", 0.017, out=(0, -1, 0))
	for sx in (-1, 1):
		if lvl >= 2 or sx < 0:
			foot_lantern(b, around(0.74 * k, -math.pi / 2 + sx * 0.80, top - 0.02) * 1.0 + V(0, 0, 0), 0.80)
	weed(b, around(0.76 * k, math.pi * 0.95, top), 0.32, 3, (-0.05, -0.02, 0), 0.08)
	# tuning forks standing either side at the higher levels
	if lvl == 3:
		for sx in (-1, 1):
			q = V(sx * 0.72 * k, 0.02, top)
			tube(b, "steel", [q, q + V(0, 0, 0.24)], 0.026, n=7)
			for sy in (-1, 1):
				tube(b, "steel", [q + V(0, 0, 0.24), q + V(0, sy * 0.055, 0.30), q + V(0, sy * 0.062, 0.70)], 0.021, n=6)
	# the stone itself, hanging in the air between them
	zc = top + H * 0.50
	part("stone", pivot=(0, 0, zc))
	s = "stone"
	L = [0.70, 0.88, 1.06][lvl - 1]
	crystal(s, (0, 0, zc - L * 0.10), (0, 0, 1), L * 0.60, L * 0.215, CLEAR, core=False, seed=0.3)
	crystal(s, (0, 0, zc + L * 0.02), (0, 0, -1), L * 0.52, L * 0.215, CLEAR, core=False, seed=0.3 + math.pi / 6)
	sphere(s, "sea_glass_core", L * 0.10, (0, 0, zc - 0.02), seg=10, rings=7)
	for i in range([3, 4, 5][lvl - 1]):
		a = i * 6.283 / [3, 4, 5][lvl - 1] + 0.5
		o = around(1, a, 0)
		crystal(s, o * L * 0.12 + V(0, 0, zc - 0.04), o * 0.8 + V(0, 0, 0.7 if i % 2 else -0.6), L * 0.30, L * 0.085, CLEAR, core=False)
	for i, r in enumerate([0.0, 0.40, 0.46][:lvl]):
		if r == 0:
			continue
		nm = "ring%d" % i
		part(nm, pivot=(0, 0, zc))
		torus(nm, "brass", r * k, 0.019, (0, 0, zc), rot=(24 if i == 1 else -30, 0, 0), seg=34, segr=6)
		for q in range(6):
			a = q * math.pi / 3
			M = Euler((math.radians(24 if i == 1 else -30), 0, 0)).to_matrix()
			sphere(nm, "sea_glass_hi", 0.026, V(0, 0, zc) + M @ around(r * k, a, 0), seg=7, rings=5)
	marker("muzzle", (0, 0, zc), "stone")
	build_objects()
	sp = {"stone": lambda ph: ((0, 0, S(ph, 0.045)), (0, 0, 360 * ph), None), "ring1": lambda ph: (None, (0, 0, -360 * ph), None), "ring2": lambda ph: (None, (0, 0, 720 * ph), None)}
	anims({"idle": (150, {n: f for n, f in sp.items() if n in ("stone",) + tuple("ring%d" % i for i in range(1, lvl))})}, n=30)
	export("sing_%d" % lvl)


# ------------------------------------------------------------------ Pell, the diver
def diver():
	"""broad as a door, bald as a buoy, and never in a hurry: Pell has walked on the bottom of every bay on this coast"""
	reset(660)
	part("root")
	hip = 0.66
	for sd, nm in ((-1, "L"), (1, "R")):
		x = sd * 0.170
		part("leg_" + nm, "root", (x, 0, hip))
		tube("leg_" + nm, "canvas_dress", [(x, 0, hip + 0.06), (x * 1.06, -0.012, hip - 0.12), (x * 1.02, 0, 0.36)], [0.158, 0.160, 0.132], n=12)
		part("shin_" + nm, "leg_" + nm, (x, 0, 0.38))
		tube("shin_" + nm, "canvas_dress", [(x, 0, 0.41), (x, 0.004, 0.30), (x, 0.012, 0.19)], [0.132, 0.138, 0.118], n=12, tint=0.94)
		for kk in range(3):
			torus("shin_" + nm, "leather", 0.128, 0.014, (x, 0.010, 0.215 + 0.055 * kk), seg=16, segr=4)
		boots("shin_" + nm, x, 1.42, 0.0, "leather")
		sphere("shin_" + nm, "brass", 1.0, (x, -0.205, 0.095), scale=(0.135, 0.095, 0.090), seg=12, rings=8)
	part("body", "root", (0, 0, hip))
	b = "body"
	lathe(b, "canvas_dress", [(0.0, 0.58), (0.29, 0.58), (0.345, 0.68), (0.350, 0.82), (0.325, 0.92), (0.0, 0.94)], n=24, scale=(1.0, 0.82, 1.0))
	lathe(b, "wool_red", [(0.315, 0.86), (0.335, 0.96), (0.355, 1.10), (0.340, 1.22), (0.235, 1.33), (0.140, 1.365), (0.0, 1.37)], n=24, scale=(1.0, 0.80, 1.0))
	for z_ in (0.98, 1.06, 1.14, 1.22):
		torus(b, "wool_red", 0.338 - 0.02 * max(0, (z_ - 1.12) * 6), 0.012, (0, 0, z_), seg=26, segr=4, tint=0.80, )
	# the dress rolled down to the waist, arms tied in front
	torus(b, "canvas_dress", 0.320, 0.062, (0, 0, 0.900), seg=26, segr=7, tint=1.08)
	# (knotted at the hip, out of the way)
	for d in ((0.36, -0.16, 0.70), (0.42, -0.02, 0.66)):
		tube(b, "canvas_dress", [V(0.30, -0.14, 0.90), V(0.36, -0.12, 0.84), V(d)], [0.058, 0.050, 0.058], n=8, tint=0.92)
	sphere(b, "canvas_dress", 0.072, (0.315, -0.135, 0.895), seg=10, rings=7)
	torus(b, "leather", 0.330, 0.028, (0, 0, 0.78), seg=26, segr=6)
	for kk in range(5):
		a = math.radians(-160 + 35 * kk) if kk < 2 else math.radians(-160 + 35 * kk + 40)
		box(b, "lead", (0.12, 0.07, 0.11), (math.cos(a) * 0.345, math.sin(a) * 0.285, 0.775), (0, 0, math.degrees(a) + 90), bevel=0.016)
	# braces, a knife, a towel round his neck
	for sx in (-1, 1):
		slab(b, "leather", [V(sx * 0.17, -0.268, 0.92), V(sx * 0.18, -0.285, 1.08), V(sx * 0.17, -0.225, 1.26), V(sx * 0.15, -0.04, 1.365), V(sx * 0.13, 0.20, 1.24), V(sx * 0.10, 0.275, 0.95)],
			[(0, -1, 0), (0, -1, 0.1), (0, -0.7, 0.7), (0, 0, 1), (0, 0.8, 0.5), (0, 1, 0)], 0.050, 0.014, 0.0)
		box(b, "brass", (0.055, 0.018, 0.040), (sx * 0.175, -0.290, 1.02), bevel=0.006)
	tube(b, "steel", [V(0.335, -0.10, 0.74), V(0.345, -0.12, 0.60)], [0.022, 0.006], n=5)
	tube(b, "wood_dark", [V(0.332, -0.09, 0.84), V(0.335, -0.10, 0.74)], 0.020, n=6)
	for sx in (-1, 1):
		pts = [V(sx * 0.10, 0.10, 1.375), V(sx * 0.165, -0.02, 1.375), V(sx * 0.150, -0.180, 1.285), V(sx * 0.115, -0.275, 1.150), V(sx * 0.105, -0.300, 1.010 + 0.05 * (sx > 0))]
		slab(b, "cloth_shirt" if "cloth_shirt" in kit.PAL else "cream", pts, [(sx * 0.3, 0.2, 1), (sx * 0.4, 0, 1), (sx * 0.2, -0.7, 0.8), (0, -1, 0.3), (0, -1, 0.1)], [0.10, 0.115, 0.120, 0.120, 0.115], 0.026, 0.0)
	# head: bald, brown and pleased with itself
	part("head", "body", (0, 0, 1.37))
	h = "head"
	hc = V(0, -0.02, 1.575)
	tube(h, "skin_brown", [V(0, 0, 1.33), V(0, -0.005, 1.44)], [0.120, 0.112], n=12)
	sphere(h, "skin_brown", 0.195, hc, scale=(0.96, 0.98, 1.06), seg=22, rings=15)
	sphere(h, "skin_brown", 0.125, hc + V(0, -0.055, -0.115), scale=(1.10, 1.0, 0.80), seg=14, rings=9)
	sphere(h, "stubble", 0.128, hc + V(0, -0.050, -0.135), scale=(1.08, 0.98, 0.70), seg=14, rings=9, tint=0.72)
	sphere(h, "skin_brown", 1.0, hc + V(0, -0.205, -0.015), scale=(0.040, 0.044, 0.038), seg=10, rings=7, tint=1.12)
	for sx in (-1, 1):
		e = hc + V(sx * 0.068, -0.168, 0.035)
		sphere(h, "white", 0.032, e, scale=(1.0, 0.45, 0.85), rot=(0, 0, sx * 18), seg=10, rings=7)
		sphere(h, "eye_dark", 0.018, e + V(0, -0.012, 0), scale=(1, 0.6, 1.0), seg=8, rings=6)
		sphere(h, "white", 0.006, e + V(0.007, -0.022, 0.009), seg=5, rings=4)
		tube(h, "stubble", [e + V(-sx * 0.034, -0.010, 0.040), e + V(sx * 0.006, -0.016, 0.060), e + V(sx * 0.046, 0.008, 0.040)], [0.013, 0.019, 0.008], n=5)
		sphere(h, "skin_brown", 0.042, hc + V(sx * 0.190, 0.008, -0.005), scale=(0.5, 0.85, 1.15), seg=8, rings=6, tint=0.95)
		# a great white moustache
		lock(h, "stubble", bez(hc + V(sx * 0.012, -0.215, -0.062), hc + V(sx * 0.085, -0.235, -0.080), hc + V(sx * 0.165, -0.165, -0.050), 6), 0.034, 6, 1.35)
	torus(h, "brass", 0.020, 0.006, hc + V(-0.195, 0.0, -0.058), rot=(0, 20, 0), seg=10, segr=4)
	tube(h, "mouth", [hc + V(-0.050, -0.182, -0.105), hc + V(0.0, -0.196, -0.122), hc + V(0.050, -0.182, -0.105)], [0.007, 0.013, 0.007], n=5)
	lathe(h, "knit_cream", [(0.196, 0.085), (0.204, 0.110), (0.196, 0.150)], hc + V(0, 0.012, 0), n=22, smooth=True) if False else None
	# arms: sleeves pushed up, an anchor inked on one of them. The helmet rides under the left
	for sd, nm in ((-1, "L"), (1, "R")):
		sh = V(sd * 0.335, 0.0, 1.225)
		part("arm_" + nm, "body", sh)
		sphere("arm_" + nm, "wool_red", 0.118, sh + V(-sd * 0.01, 0, 0.0), seg=12, rings=8)
		el = sh + V(sd * (0.105 if sd > 0 else 0.170), 0.010, -0.255)
		tube("arm_" + nm, "wool_red", [sh, sh.lerp(el, 0.55)], [0.112, 0.102], n=11)
		torus("arm_" + nm, "wool_red", 0.096, 0.024, sh.lerp(el, 0.60), rot=(4, sd * 20, 0), seg=14, segr=6, tint=0.9)
		tube("arm_" + nm, "skin_brown", [sh.lerp(el, 0.55), el], [0.086, 0.076], n=10)
		part("fore_" + nm, "arm_" + nm, el)
		hd = el + (V(sd * 0.030, -0.040, -0.265) if sd > 0 else V(0.10, -0.210, -0.030))
		tube("fore_" + nm, "skin_brown", [el + V(0, 0, 0.02), el.lerp(hd, 0.40), el.lerp(hd, 0.9)], [0.078, 0.082, 0.056], n=11)
		fist("fore_" + nm, hd + V(0, -0.004, -0.012), 1.18, "skin_brown", None, sd)
		if sd > 0:
			anchor("fore_" + nm, el.lerp(hd, 0.42) + V(0.012, -0.082, 0), (1, 0, 0), (0, 0, 1), 0.085, "navy", 0.10)
	# the helmet
	hm = V(-0.500, -0.055, 0.985)
	n0 = len(P("fore_L").chunks)
	f = "fore_L"
	sphere(f, "copper", 1.0, (0, 0, 0.02), scale=(0.205, 0.205, 0.215), seg=22, rings=14)
	lathe(f, "brass", [(0.160, -0.20), (0.215, -0.195), (0.225, -0.165), (0.185, -0.135)], n=22, smooth=False)
	for yaw, r in ((0, 0.100), (78, 0.070), (-78, 0.070)):
		a = math.radians(-90 + yaw)
		d = V(math.cos(a), math.sin(a), 0.05).normalized()
		q = V(0, 0, 0.02) + d * 0.188
		rt = rot_to(d)
		lathe(f, "brass", [(r * 0.86, -0.02), (r * 1.18, -0.02), (r * 1.20, 0.025), (r * 0.92, 0.038)], q, n=18, rot=rt, smooth=False)
		sphere(f, "lens", 1.0, q + d * 0.006, scale=(r * 0.90, r * 0.90, 0.020), rot=rt, seg=14, rings=7)
		u = d.cross(V(0, 0, 1)).normalized()
		for m in (-0.4, 0.4):
			tube(f, "brass_old", [q + d * 0.036 + u * m * r - V(0, 0, r * 0.9), q + d * 0.044 + u * m * r, q + d * 0.036 + u * m * r + V(0, 0, r * 0.9)], 0.007, n=4)
	torus(f, "brass", 0.036, 0.011, (0, 0, 0.255), rot=(90, 0, 0), seg=12, segr=5)
	cyl(f, "brass_old", 0.034, 0.05, (0.06, 0.17, 0.09), rot=(-64, 0, 0), n=9)
	for bm, _, _ in P(f).chunks[n0:]:
		bmesh.ops.transform(bm, matrix=Matrix.Translation(hm) @ Euler((math.radians(-10), math.radians(-16), math.radians(-24))).to_matrix().to_4x4(), verts=bm.verts)
	build_objects()
	keep = lambda ph: (None, (4 + S(ph, 2), 0, 0), None)
	w, i = walk_spec(24, 32, 20, 18, 0.035, 5.5, extra_walk={"arm_L": keep, "fore_L": lambda ph: (None, (0, 0, 0), None)}, extra_idle={"arm_L": lambda ph: (None, (3 + S(ph, 1.5), 0, 0), None), "fore_L": lambda ph: (None, None, None)})
	hail = {"arm_R": lambda ph: (None, (150 + S(ph * 2, 6), 0, 14), None), "fore_R": lambda ph: (None, (18, 0, S(ph * 2, 26)), None), "head": lambda ph: (None, (-6, 0, S(ph, 6)), None), "body": lambda ph: ((0, 0, abs(S(ph * 2, 0.02))), (0, S(ph, 2), 0), None)}
	point = {"arm_R": lambda ph: (None, (84 + S(ph, 3), 0, 10), None), "fore_R": lambda ph: (None, (6, 0, 0), None), "head": lambda ph: (None, (4, 0, 14 + S(ph, 5)), None), "body": lambda ph: (None, (3, 0, 5), None)}
	anims(limbs({"walk": (18, w), "idle": (64, i), "cheer": (26, hail), "point": (40, point)}), n=14)
	export("diver", ao_dist=0.22, ao_k=0.55)


# ------------------------------------------------------------------ pets
def bellguard():
	"""a bell crab nobody ever hurt: its bell is polished, there is a lamp in it, and it takes the door very seriously"""
	reset(670)
	part("root")
	part("body", "root", (0, 0, 0.40))
	b = "body"
	n0 = len(P(b).chunks)
	bell = [(0.0, 0.62), (0.07, 0.615), (0.13, 0.585), (0.175, 0.52), (0.205, 0.40), (0.235, 0.27), (0.285, 0.15), (0.345, 0.065), (0.355, 0.03), (0.335, 0.015), (0.30, 0.03)]
	lathe(b, "brass", bell, (0, 0.02, 0.30), n=30)
	lathe(b, "bronze", [(0.30, 0.03), (0.225, 0.20), (0.17, 0.42), (0.0, 0.50)], (0, 0.02, 0.30), n=24)
	for z_, r in ((0.095, 0.333), (0.29, 0.240), (0.50, 0.192)):
		torus(b, "brass_old", r, 0.013, (0, 0.02, 0.30 + z_), seg=30, segr=5)
	for kk in range(12):
		a = kk * math.pi / 6
		sphere(b, "brass_old", 0.013, V(0, 0.02, 0.30) + around(0.350, a, 0.05), seg=6, rings=4)
	wave(b, V(0, -0.222, 0.71), (1, 0, 0), (0, 0.32, 0.95), 0.085, "teal", 0.013, out=(0, -1, 0.2))
	for sx in (-1, 1):
		wave(b, V(sx * 0.215, 0.02, 0.71), (0, sx, 0), (-sx * 0.32, 0, 0.95), 0.075, "teal", 0.011, out=(sx, 0, 0.2))
	torus(b, "brass_old", 0.062, 0.020, (0, 0.02, 0.965), rot=(90, 0, 0), seg=18, segr=6)
	# the lamp it carries on top, lit
	c = V(0, 0.02, 1.02)
	lathe(b, "brass", [(0.0, 0.0), (0.075, 0.0), (0.080, 0.02), (0.060, 0.035)], c, n=12, smooth=False)
	lathe(b, "glass", [(0.050, 0.03), (0.068, 0.06), (0.068, 0.11), (0.048, 0.145)], c, n=12)
	for kk in range(5):
		a = kk * 1.2566
		tube(b, "brass", [c + around(r_, a, z_) for r_, z_ in ((0.058, 0.03), (0.075, 0.065), (0.075, 0.11), (0.052, 0.15))], 0.007, n=4)
	lathe(b, "brass", [(0.062, 0.145), (0.070, 0.155), (0.035, 0.20), (0.0, 0.21)], c, n=12, smooth=False)
	pennant(b, V(0.17, 0.20, 0.50), 0.10, 0.24, "teal_cloth")
	tilt(b, n0, (0, 0.02, 0.02), (-7, 0, 0))
	sphere(b, "shell_rust", 1.0, (0, -0.02, 0.33), scale=(0.27, 0.23, 0.10), seg=16, rings=9)
	for sx in (-1, 1):
		tube(b, "shell_rust", [V(sx * 0.085, -0.20, 0.36), V(sx * 0.10, -0.29, 0.43)], [0.030, 0.026], n=7)
		glow_eye(b, V(sx * 0.105, -0.305, 0.455), (sx * 0.15, -1, 0.35), 0.048)
		slab(b, "shell_rust", [V(sx * 0.06, -0.325, 0.515), V(sx * 0.11, -0.335, 0.520), V(sx * 0.16, -0.305, 0.495)], (0, -0.6, 0.9), [0.018, 0.030, 0.012], 0.020, 0.0)
	legs, claws = [], []
	for sd in (-1, 1):
		for i, (ang, reach) in enumerate(((-4, 0.44), (26, 0.46), (56, 0.42))):
			nm = "leg_%s%d" % ("L" if sd < 0 else "R", i)
			out = leg(nm, "body", (sd * 0.19, -0.04 + i * 0.085, 0.30), sd, ang, reach, 0.050, 0.14, ("shell_rust", "shell_teal"), rim="brass")
			legs.append((nm, sd, out))
		cn = "claw_" + ("L" if sd < 0 else "R")
		pincer(cn, "body", (sd * 0.18, -0.16, 0.30), (sd * 0.28, -0.38, 0.20), sd, 0.32, yaw=sd * -12, tilt=-6, mats=("shell_rust", "shell_teal"), rim="brass", teeth=3, armour=8)
		claws.append((cn, sd))
	build_objects()
	sp = crab_walk_spec("bellguard", legs, claws, bob=0.020, step=18, lift=20)
	sp["guard"] = (24, {**{cn: (lambda ph, side=side: (None, (34 + S(ph * 2, 5), 0, side * -10), None)) for cn, side in claws},
		**{cn + "_f": (lambda ph: (None, (max(0, S(ph * 2, 30)), 0, 0), None)) for cn, side in claws}, "body": lambda ph: ((0, 0, 0.03 + S(ph * 2, 0.012)), (-8, S(ph * 2, 2), 0), None)})
	anims(sp)
	export("bellguard", ao_dist=0.15)


def sea_ray():
	"""an eagle ray, small and the colour of deep water, covered in pale rings, with a row of warm lights down each wing"""
	reset(671)
	part("root")
	part("body", "root", (0, 0, 0.5))
	b, Z, SPAN = "body", 0.5, 0.64
	deep, sea, rim, milk = (0.022, 0.070, 0.125), (0.045, 0.200, 0.290), (0.260, 0.480, 0.500), (0.720, 0.790, 0.760)
	def edge(v):
		"""front and back of the wing at v from the middle (0) to the tip (1)"""
		a = abs(v)
		return -0.44 + 0.62 * a ** 1.35 - 0.05 * math.sin(math.pi * min(1.0, a * 2.2)) * (a < 0.455), 0.33 - 0.13 * a ** 1.5 + 0.075 * math.sin(a * math.pi * 1.05)
	def skin_at(u, v, top=True):
		y0, y1 = edge(v)
		a = abs(v)
		thick = (0.128 if top else 0.075) * (1 - a) ** 1.25 * math.sin(math.pi * min(1.0, 0.06 + 0.94 * u ** 0.75)) ** 0.72 + 0.004
		return V(v * SPAN, y0 + (y1 - y0) * u, Z + (thick if top else -thick) + 0.050 * a * a)
	def dyed(u, v, top):
		q = skin_at(u, v, top)
		n = fbm(q, 9.0)
		a = abs(v)
		if not top:
			return tuple(x * (1.0 + 0.25 * n) for x in mix(milk, sea, step(0.70, 1.0, a) + step(0.80, 1.0, u) * 0.5))
		c = mix(sea, deep, 0.45 + 0.9 * n + 0.30 * math.cos(v * 3.0))
		return mix(c, rim, step(0.86, 1.0, u) * 0.7 + (1 - step(0.0, 0.10, u)) * 0.6 + step(0.90, 1.0, a) * 0.5)
	def sheet_(pn, v0, v1, n):
		for top in (True, False):
			grid = [[skin_at(k / 16, v0 + (v1 - v0) * m / n, top) for m in range(n + 1)] for k in range(17)]
			lay(pn, "serp_skin", grid, [[dyed(k / 16, v0 + (v1 - v0) * m / n, top) for m in range(n + 1)] for k in range(17)], out=lambda q, top=top: V(0, 0, 1 if top else -1))
	sheet_(b, -0.52, 0.52, 22)
	def ring(pn, u, v, r):
		q = skin_at(u, v)
		y0, y1 = edge(v)
		at = lambda x, y: skin_at(max(0.01, min(0.99, u + y / (y1 - y0))), max(-0.99, min(0.99, v + x / SPAN))) + V(0, 0, 0.005 + 0.002 * (abs(x) + abs(y) < 0.001))
		circle = lambda k: [(math.cos(t * math.tau / 12) * k, math.sin(t * math.tau / 12) * k) for t in range(12)]
		polys = [(circle(r), mix(milk, rim, 0.25))]
		if r > 0.026:
			polys.append((circle(r * 0.55), deep))
		for pts, c in polys:
			decal(pn, [(pts, c)], lambda x, y, h=0.0015 * len(pts) * (c == deep): at(x, y) + V(0, 0, 0.004 if c == deep else 0), mat="serp_skin", cuts=0)
	kit.R.seed(12)
	for sx in (-1, 1):
		wn = "wing_L" if sx < 0 else "wing_R"
		part(wn, "body", skin_at(0.5, sx * 0.50, True) - V(0, 0, 0.02))
		sheet_(wn, sx * 0.49, sx * 1.0, 14)
		for row, (v, us) in enumerate(((0.13, (0.52, 0.72, 0.88)), (0.24, (0.30, 0.62, 0.82)), (0.35, (0.26, 0.50, 0.90)), (0.46, (0.30, 0.76)), (0.58, (0.24, 0.52, 0.80)), (0.70, (0.34, 0.68)), (0.81, (0.40, 0.70)))):
			for k, u in enumerate(us):
				ring(wn if v > 0.5 else b, u + rnd(-0.02, 0.02), sx * (v + rnd(-0.01, 0.01)), max(0.013, 0.041 - 0.030 * v + rnd(-0.004, 0.004)))
		for kk in range(5):
			v = 0.18 + 0.155 * kk
			pn = wn if v > 0.5 else b
			sphere(pn, "ray_spot", 1.0, skin_at(0.42, sx * v) + V(0, 0, 0.003), scale=(0.024 - 0.002 * kk, 0.024 - 0.002 * kk, 0.012), seg=9, rings=5)
	# the head stands up out of the wings, with an eye on each side and a blunt snout under it
	hd = Skin([(0, -0.545, Z + 0.005, 0.040, 0.022, 0.020), (0, -0.49, Z + 0.018, 0.082, 0.050, 0.036), (0, -0.38, Z + 0.040, 0.108, 0.080, 0.060), (0, -0.22, Z + 0.050, 0.100, 0.082, 0.060), (0, 0.02, Z + 0.050, 0.060, 0.070, 0.04), (0, 0.22, Z + 0.040, 0.020, 0.030, 0.02)], fine=60)
	hd.lay(b, "serp_skin", lambda q, u, a, n: mix(milk, mix(sea, deep, 0.5 + fbm(q, 9.0)), step(-0.35, 0.10, n.z)), 16, 16, caps=True)
	for sx in (-1, 1):
		e = V(sx * 0.098, -0.415, Z + 0.062)
		sphere(b, "white", 0.031, e, seg=11, rings=8)
		sphere(b, "eye_dark", 0.024, e + V(sx * 0.010, -0.008, 0.004), seg=10, rings=7)
		sphere(b, "white", 0.008, e + V(sx * 0.026, -0.020, 0.018), seg=6, rings=4)
		slab(b, "ray_blue", [e + V(-sx * 0.02, -0.030, 0.026), e + V(0, 0, 0.036), e + V(-sx * 0.015, 0.032, 0.024)], (sx * 0.4, 0, 1), [0.02, 0.040, 0.02], 0.010, 0.0)
		# the little horns it steers food in with
		tube(b, "ray_blue", [V(sx * 0.050, -0.50, Z + 0.012), V(sx * 0.062, -0.580, Z + 0.018), V(sx * 0.044, -0.645, Z + 0.0)], [0.026, 0.020, 0.006], n=7)
	tail = [V(math.sin(t * 5) * 0.03, 0.30 + 0.95 * t, Z + 0.035 + 0.02 * math.sin(t * 6)) for t in [i / 13 for i in range(14)]]
	part("tail", "body", tail[0])
	tube("tail", "ray_blue", tail, [0.034 * (1 - i / 14.5) ** 1.4 + 0.003 for i in range(14)], n=8)
	for k in range(2, 12, 2):
		torus("tail", "ray_pale", 0.034 * (1 - k / 14.5) ** 1.4 + 0.003, 0.0035, tail[k], rot=rot_to(tail[k + 1] - tail[k]), seg=9, segr=4)
	slab("tail", "ray_blue", [tail[1] + V(0, 0, 0.02), tail[2] + V(0, 0.01, 0.075), tail[3] + V(0, 0.03, 0.055)], (1, 0, 0), [0.030, 0.050, 0.006], 0.010, 0.0)
	tusk("tail", [tail[3] + V(0, 0, 0.012), tail[4] + V(0, 0, 0.030), tail[5] + V(0, 0, 0.034)], 0.008, "ray_pale", "white", 0.5, 5)
	build_objects()
	swim = {"body": lambda ph: ((0, 0, S(ph, 0.04)), (S(ph, 4, 0.2), S(ph, 4), 0), None), "wing_L": lambda ph: (None, (0, S(ph, 26), 0), None), "wing_R": lambda ph: (None, (0, -S(ph, 26), 0), None), "tail": lambda ph: (None, (S(ph, 6, 0.3), 0, S(ph, 14, 0.2)), None)}
	anims({"walk": (26, swim), "swim": (26, swim), "idle": (40, swim)}, n=14)
	export("wild_ray", ao_dist=0.10)


def angler():
	"""it ought to be frightening. It is the size of a loaf, and its lamp is warm"""
	reset(672)
	part("root")
	part("body", "root", (0, 0, 0.5))
	b = "body"
	c = V(0, 0, 0.5)
	rust, umber, sand = (0.330, 0.105, 0.050), (0.085, 0.032, 0.030), (0.640, 0.400, 0.225)
	# (as wide at every y as an egg 0.24 by 0.30 by 0.235, and a little thinner towards the tail: the eyes, the jaw and the teeth are set for that)
	egg = lambda y: math.sqrt(max(0.004, 1 - (y / 0.306) ** 2)) * (1 - 0.16 * step(0.0, 0.28, y))
	fat = Skin([(0, y, 0.5, 0.238 * egg(y), 0.233 * egg(y), 0.230 * egg(y)) for y in (0.306, 0.285, 0.24, 0.17, 0.08, -0.02, -0.12, -0.20, -0.26, -0.29, -0.306)], fine=70,
		bump=lambda u, a, q: 0.006 * noise.noise(V(math.cos(a) * 3.0, math.sin(a) * 3.0, u * 9.0)))
	def hide(q, u, a, n):
		m = fbm(q, 7.0)
		c_ = mix(sand, rust, step(-0.45, 0.10, n.z + 0.35 * m))
		c_ = mix(c_, umber, step(0.02, 0.14, m + 0.06 * n.z) * step(-0.3, 0.3, n.z) * 0.9)
		c_ = mix(c_, (0.62, 0.30, 0.12), step(0.04, 0.16, noise.noise(q * 19.0 + V(4, 2, 9)) - 0.6 * max(0.0, m)) * step(-0.2, 0.3, n.z) * 0.7)
		# stripes down to the belly behind the gills
		return mix(c_, umber, step(0.55, 0.85, math.sin(q.y * 42 + 3 * m)) * step(-0.05, 0.10, q.y) * 0.55 * step(-0.6, 0.2, n.z))
	fat.lay(b, "serp_skin", hide, 26, 26, caps=True)
	# warts, each with a pale tip, and three gill slits
	kit.R.seed(4)
	for k in range(26):
		a_, y = rnd(0.15, math.pi - 0.15), rnd(-0.16, 0.20)
		f_ = egg(y)
		q = c + V(math.cos(a_) * 0.238 * f_, y, math.sin(a_) * 0.232 * f_)
		o = V(math.cos(a_), 0.15, math.sin(a_))
		cone(b, "angler" if k % 3 else "angler_pale", rnd(0.010, 0.019), rnd(0.014, 0.026), q - o * 0.004, n=7, rot=rot_to(o))
	for sx in (-1, 1):
		for k in range(3):
			tube(b, "mouth", [c + V(sx * 0.218, 0.03 + 0.035 * k, 0.06), c + V(sx * (0.236 - 0.008 * k), 0.045 + 0.035 * k, 0.0), c + V(sx * 0.206, 0.03 + 0.035 * k, -0.07)], [0.003, 0.007, 0.003], n=4)
	# the under-bite, all needle teeth and good intentions
	tube(b, "angler", [c + V(math.cos(a) * 0.205, math.sin(a) * 0.265 - 0.045, -0.035 - 0.020 * math.cos(a) ** 2) for a in [math.radians(-168 + 156 * i / 10) for i in range(11)]], [0.022, 0.028, 0.032, 0.034, 0.035, 0.035, 0.035, 0.034, 0.032, 0.028, 0.022], n=7, tint=1.15)
	sphere(b, "mouth", 1.0, c + V(0, -0.245, 0.005), scale=(0.150, 0.060, 0.035), seg=14, rings=7)
	for kk in range(9):
		a = math.radians(-150 + 120 * kk / 8)
		q = c + V(math.cos(a) * 0.205, math.sin(a) * 0.268 - 0.045, -0.015)
		cone(b, "white", 0.011, 0.055 + 0.015 * (kk % 2), q, n=5, rot=(rnd(-8, 8), rnd(-8, 8), 0), smooth=False)
	for sx in (-1, 1):
		e = c + V(sx * 0.125, -0.205, 0.105)
		torus(b, "angler", 0.052, 0.017, e, rot=rot_to((sx * 0.45, -0.8, 0.45)), seg=14, segr=5, tint=1.2)
		glow_eye(b, e, (sx * 0.45, -0.8, 0.45), 0.050)
		fn = "fin_L" if sx < 0 else "fin_R"
		part(fn, "body", c + V(sx * 0.22, 0.02, -0.02))
		for kk in range(5):
			tt = kk / 4
			q0 = c + V(sx * 0.21, 0.02, -0.02)
			slab(fn, "angler_pale" if kk % 2 else "angler", [q0, q0 + V(sx * 0.09, 0.05 + 0.02 * kk, 0.05 - 0.035 * kk), q0 + V(sx * 0.16, 0.10 + 0.025 * kk, 0.07 - 0.05 * kk)], (0, -0.4, 1), [0.025, 0.045, 0.02], 0.008, 0.0)
	for kk in range(6):
		q = c + V(0, -0.10 + 0.075 * kk, 0.215 - 0.012 * (kk - 2) ** 2)
		tusk(b, [q, q + V(0, 0.02, 0.05), q + V(0, 0.05, 0.085 - 0.006 * kk)], 0.014, "angler", "angler_pale", 0.4, 5)
	part("tail", "body", c + V(0, 0.26, 0))
	for kk in range(7):
		tt = (kk - 3) / 3
		q0 = c + V(0, 0.27, 0.02 * tt)
		slab("tail", "angler_pale" if kk % 2 else "angler", [q0, q0 + V(0, 0.09, 0.055 * tt), q0 + V(0, 0.19 - 0.03 * abs(tt), 0.13 * tt)], (1, 0, 0), [0.030, 0.040, 0.030], 0.010, 0.0)
	# the rod and the lamp
	part("rod", "body", c + V(0, -0.06, 0.22))
	rod = bez(c + V(0, -0.06, 0.215), c + V(0, -0.10, 0.56), c + V(0, -0.40, 0.46), 9)
	tube("rod", "angler", rod, [0.017 * (1 - i / 14) for i in range(10)], n=6)
	l = rod[-1] - V(0, 0, 0.055)
	torus("rod", "brass", 0.022, 0.006, rod[-1] - V(0, 0, 0.012), rot=(90, 0, 0), seg=10, segr=4)
	sphere("rod", "glass", 0.048, l, seg=12, rings=9)
	for kk in range(4):
		a = kk * math.pi / 2
		tube("rod", "brass", [l + around(0.014, a, 0.050), l + around(0.050, a, 0.0), l + around(0.014, a, -0.050)], 0.006, n=4)
	build_objects()
	swim = {"body": lambda ph: ((0, 0, S(ph, 0.03)), (S(ph, 3), S(ph, 4, 0.2), S(ph, 5)), None), "tail": lambda ph: (None, (0, 0, S(ph * 2, 24)), None), "fin_L": lambda ph: (None, (0, S(ph * 2, 22), 0), None), "fin_R": lambda ph: (None, (0, -S(ph * 2, 22), 0), None),
		"rod": lambda ph: (None, (S(ph, 7, 0.3), S(ph, 5), 0), None)}
	anims({"walk": (22, swim), "swim": (22, swim), "idle": (36, swim)}, n=14)
	export("wild_angler", ao_dist=0.10)


# ------------------------------------------------------------------ what stands in the north
def course(p, x0, x1, y, z0, h, d, mats=("ruin", "ruin_pale", "ruin_dark"), blen=0.8, jit=0.02):
	"""a course of big blocks from x0 to x1"""
	x = x0
	while x < x1 - 0.05:
		L = min(blen * rnd(0.75, 1.25), x1 - x)
		if x1 - x - L < 0.3:
			L = x1 - x
		box(p, mats[0] if rnd(0, 1) < 0.6 else mats[1 if rnd(0, 1) < 0.6 else 2], (L - 0.035, d * rnd(0.96, 1.03), h - 0.03), (x + L / 2, y + rnd(-jit, jit), z0 + h / 2), (0, 0, rnd(-0.8, 0.8)), bevel=0.055, tint=rnd(0.82, 1.14))
		x += L


def gate():
	"""the great arch at the top of the stair, seven metres high, with ivy over it and the sea behind"""
	reset(680)
	part("root")
	p = "root"
	R0, D = 2.35, 1.35
	for sx in (-1, 1):
		cx = sx * (R0 + 0.62)
		# stepped foot, pier, moulded cap
		for z0, w, d, h in ((-0.6, 2.1, 1.95, 0.85), (0.25, 1.75, 1.65, 0.36)):
			course(p, cx - w / 2, cx + w / 2, 0, z0, h, d, blen=0.9)
		for j in range(6):
			w = 1.34 - 0.02 * j
			course(p, cx - w / 2, cx + w / 2, 0, 0.61 + j * 0.50, 0.50, D, blen=0.72)
		for z0, w, h in ((3.61, 1.62, 0.18), (3.79, 1.80, 0.22)):
			course(p, cx - w / 2, cx + w / 2, 0, z0, h, D + (w - 1.34), blen=0.95)
		# half columns on the face of each pier, and the stub of the wall that ran on from it
		for j in range(4):
			lathe(p, "ruin_pale" if j % 2 else "ruin", [(0.0, 0.0), (0.27, 0.0), (0.27, 0.70), (0.0, 0.70)], (cx, -D / 2 - 0.06, 0.61 + 0.745 * j), n=14)
		for j, L in enumerate((2.3, 1.7, 1.2, 0.5) if sx < 0 else (1.5, 1.1, 0.4)):
			a, b_ = cx + sx * 0.72, cx + sx * (0.72 + L)
			course(p, min(a, b_), max(a, b_), 0.10, -0.15 + j * 0.52, 0.52, 0.85, blen=0.75)
	N = 15
	for ring_, (r0, r1, d) in enumerate(((R0, R0 + 0.92, D), (R0 + 0.94, R0 + 1.26, D * 0.82))):
		for k in range(N if ring_ == 0 else N + 6):
			n_ = N if ring_ == 0 else N + 6
			if ring_ == 1 and k in (4, 5, 6, 14):
				continue
			a0, a1 = math.pi * k / n_ + 0.008, math.pi * (k + 1) / n_ - 0.008
			key = ring_ == 0 and k == N // 2
			m = "ruin_pale" if key or rnd(0, 1) < 0.3 else ("ruin" if rnd(0, 1) < 0.7 else "ruin_dark")
			rr1 = r1 + (0.22 if key else 0)
			dd = d * (1.12 if key else rnd(0.97, 1.03))
			pts = []
			for a, r in ((a0, r0), (a1, r0), (a1, rr1), (a0, rr1)):
				pts.append((math.cos(a) * r, math.sin(a) * r))
			bm = bmesh.new()
			fr = [bm.verts.new(V(x, -dd / 2, z + 4.01)) for x, z in pts]
			bk = [bm.verts.new(V(x, dd / 2, z + 4.01)) for x, z in pts]
			bm.faces.new(fr)
			bm.faces.new(bk[::-1])
			for i in range(4):
				bm.faces.new((fr[i], bk[i], bk[(i + 1) % 4], fr[(i + 1) % 4]))
			bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
			kit._put(p, bm, m, (rnd(-0.01, 0.01), rnd(-0.02, 0.02), 0), (0, 0, 0), rnd(0.82, 1.14), False, bevel=0.055)
	# the sign on the keystone: a lamp with rays, older than the wave
	kz = 4.01 + R0 + 0.52
	cyl(p, "ruin_pale", 0.34, 0.12, (0, -D * 0.56 - 0.02, kz), rot=(90, 0, 0), n=18, bevel=0.02)
	lathe(p, "brass_old", [(0.0, 0.05), (0.09, 0.04), (0.11, 0.0)], (0, -D * 0.56 - 0.14, kz), n=12, rot=(90, 0, 0))
	for k in range(8):
		a = k * math.pi / 4
		slab(p, "brass_old", [V(math.cos(a) * r_, -D * 0.56 - 0.145, kz + math.sin(a) * r_) for r_ in (0.14, 0.29)], (0, -1, 0), [0.045, 0.015], 0.02, 0.0)
	# moss lying along the top and ivy hanging from it
	for k in range(26):
		a = math.radians(14 + 152 * k / 25)
		r = R0 + (1.27 if not 0.24 < k / 25 < 0.42 else 0.94)
		sphere(p, "ruin_moss", 1.0, (math.cos(a) * r, rnd(-0.35, 0.35), 4.01 + math.sin(a) * r), scale=(rnd(0.28, 0.45), rnd(0.35, 0.55), 0.10), rot=(0, 90 - math.degrees(a), 0), seg=9, rings=6, bump=0.05)
	from pieces import vine
	for k in range(17):
		a = math.radians(18 + 144 * k / 16)
		r = R0 + 0.95 + 0.25 * (k % 2)
		L = rnd(0.7, 2.1) * (1.25 if k in (3, 4, 12) else 1.0)
		vine(p, V(math.cos(a) * r, -D / 2 - 0.10, 4.01 + math.sin(a) * r * 0.98), L, (rnd(-0.1, 0.1), -0.25, 0), 0.20)
	for sx in (-1, 1):
		vine(p, V(sx * (R0 + 1.25), -D / 2 - 0.22, 3.95), 1.7, (sx * 0.05, -0.22, 0), 0.20)
	for k in range(9):
		x, y = rnd(-3.9, 3.9), rnd(-1.9, -1.1)
		box(p, "ruin" if k % 2 else "ruin_dark", (rnd(0.35, 0.8), rnd(0.3, 0.6), rnd(0.25, 0.5)), (x if abs(x) > 1.5 else x + (2.2 if x > 0 else -2.2), y, rnd(-0.05, 0.10)), (rnd(-14, 14), rnd(-14, 14), rnd(0, 90)), bevel=0.05)
	export("north_gate", ao_dist=1.2)


def pillars():
	"""what is left of the colonnade: some standing, one leaning, one down"""
	reset(681)
	part("root")
	p = "root"
	def col(x, y, h, r=0.42, lean=(0, 0), cap=False, seed=0):
		n0 = len(P(p).chunks)
		box(p, "ruin_dark", (r * 2.9, r * 2.9, 0.34), (0, 0, 0.0), (0, 0, rnd(-4, 4)), bevel=0.05)
		lathe(p, "ruin", [(0.0, 0.0), (r * 1.30, 0.0), (r * 1.34, 0.07), (r * 1.22, 0.14), (r * 1.05, 0.20), (0.0, 0.20)], (0, 0, 0.16), n=16, smooth=False)
		z = 0.34
		j = 0
		while z < h - 0.05:
			dh = min(rnd(0.62, 0.90), h - z)
			rr = r * (1 - 0.10 * z / 4.5)
			m = "ruin_pale" if j % 3 == 1 else "ruin"
			lathe(p, m, [(0.0, 0.015), (rr * 0.95, 0.015), (rr, 0.05), (rr * 0.995, dh - 0.05), (rr * 0.94, dh - 0.015), (0.0, dh - 0.015)], (rnd(-0.02, 0.02), rnd(-0.02, 0.02), z), n=14, smooth=False, tint=rnd(0.85, 1.12))
			z += dh
			j += 1
		if cap:
			lathe(p, "ruin_pale", [(0.0, 0.0), (r * 0.95, 0.0), (r * 1.25, 0.16), (r * 1.35, 0.22), (0.0, 0.24)], (0, 0, z), n=16, smooth=False)
			box(p, "ruin", (r * 2.9, r * 2.9, 0.22), (0, 0, z + 0.34), (0, 0, rnd(-5, 5)), bevel=0.05)
			z += 0.45
		sphere(p, "ruin_moss", 1.0, (0, 0, z + 0.0), scale=(r * 0.95, r * 0.95, 0.10), seg=10, rings=6, bump=0.04)
		tilt(p, n0, (x, y, 0), (lean[0], lean[1], rnd(0, 90)))
	for x, y, h, lean, cap in ((-6.6, 0.4, 3.9, (0, -2), True), (-8.4, -0.6, 2.3, (2, 0), False), (-5.0, 1.8, 4.6, (0, 1), True), (5.2, 1.7, 4.9, (-1, 0), True), (6.9, 0.9, 3.4, (0, 3), False), (8.3, -0.5, 4.3, (3, -5), True), (9.8, 0.9, 1.7, (0, 0), False)):
		col(x, y, h, 0.40 if h < 4 else 0.44, lean, cap)
	# the one that fell
	n0 = len(P(p).chunks)
	for k in range(4):
		lathe(p, "ruin" if k % 2 else "ruin_pale", [(0.0, 0.0), (0.38, 0.0), (0.40, 0.04), (0.39, 0.70), (0.36, 0.74), (0.0, 0.74)], (rnd(-0.05, 0.05), rnd(-0.12, 0.12), 0.80 * k), n=14, rot=(rnd(-4, 4), rnd(-4, 4), 0), smooth=False)
	tilt(p, n0, (-9.4, -1.5, 0.36), (0, 88, 18))
	export("north_pillars", ao_dist=0.8)


def crystals():
	"""the crystals on the east ledge, taller than a man and brighter than the moon"""
	reset(682)
	part("root")
	p = "root"
	cluster(p, (0, 0, -0.1), (0.02, -0.04, 1), 3.3, 8, 0.55, CLEAR, 0.150)
	cluster(p, (-1.25, 0.25, -0.1), (-0.35, 0.0, 1), 1.9, 6, 0.65, CLEAR, 0.160)
	cluster(p, (1.30, 0.15, -0.1), (0.35, 0.05, 1), 2.1, 6, 0.65, CLEAR, 0.160)
	cluster(p, (0.45, -0.95, -0.1), (0.15, -0.35, 1), 1.0, 5, 0.75, CLEAR, 0.170)
	cluster(p, (-0.75, -0.85, -0.1), (-0.2, -0.35, 1), 0.85, 5, 0.75, CLEAR, 0.170)
	for k in range(12):
		a = k * 0.5236 + rnd(-0.2, 0.2)
		r = rnd(1.6, 2.3)
		box(p, "ruin_dark", (rnd(0.25, 0.5), rnd(0.25, 0.45), rnd(0.2, 0.35)), (math.cos(a) * r, math.sin(a) * r * 0.75, 0.03), (rnd(-15, 15), rnd(-15, 15), rnd(0, 90)), bevel=0.05)
	export("north_crystals", ao_dist=0.5)


def bud():
	"""a small cluster the girl can break a piece from"""
	reset(683)
	part("root")
	cluster("root", (0, 0, -0.05), (0.05, -0.05, 1), 0.85, 6, 0.70, CLEAR, 0.170)
	export("crystal_bud", ao_dist=0.2)


def dark_shard():
	"""dark crystal that comes up beside the road at night"""
	reset(684)
	part("root")
	cluster("root", (0, 0, -0.08), (0.04, -0.06, 1), 1.55, 7, 0.60, DARK, 0.165)
	cluster("root", (0.42, 0.12, -0.05), (0.5, 0.1, 1), 0.85, 5, 0.7, DARK, 0.170)
	cluster("root", (-0.40, -0.10, -0.05), (-0.5, -0.1, 1), 0.75, 5, 0.7, DARK, 0.170)
	export("dark_shard", ao_dist=0.3)


def ware_grease():
	"""a tub of pump grease with the paddle in it, and the brass gun that puts it where it is wanted"""
	reset(720)
	p = "base"
	part(p)
	lathe(p, "enamel", [(0.0, 0.0), (0.27, 0.0), (0.30, 0.03), (0.32, 0.34), (0.335, 0.36), (0.30, 0.37), (0.285, 0.30), (0.0, 0.30)], (-0.14, 0.06, 0.0), n=26)
	for z_ in (0.08, 0.28):
		torus(p, "brass", 0.305 + z_ * 0.05, 0.014, (-0.14, 0.06, z_), seg=28, segr=5)
	lathe(p, "yellow_pale", [(0.285, 0.0), (0.24, 0.05), (0.14, 0.09), (0.05, 0.075), (0.0, 0.10)], (-0.14, 0.06, 0.30), n=18)
	slab(p, "wood", [V(-0.12, 0.02, 0.32), V(-0.02, -0.02, 0.56), V(0.05, -0.05, 0.72)], (0.3, -1, 0.2), [0.12, 0.05, 0.055], 0.03, 0.0)
	a, b = V(0.10, -0.32, 0.085), V(0.52, -0.10, 0.085)
	tube(p, "brass", [a, b], 0.075, n=14)
	for f in (0.0, 0.32, 1.0):
		q = a.lerp(b, f)
		tube(p, "brass_old", [q - (b - a).normalized() * 0.02, q + (b - a).normalized() * 0.02], 0.088, n=14)
	tube(p, "brass", [b, b + (b - a).normalized() * 0.10, b + (b - a).normalized() * 0.22 + V(0, 0, 0.03)], 0.022, n=7)
	tube(p, "iron", [a, a - (b - a).normalized() * 0.16], 0.018, n=6)
	tube(p, "wood_dark", [a - (b - a).normalized() * 0.16 + V(-0.05, 0.09, 0), a - (b - a).normalized() * 0.16 - V(-0.05, 0.09, 0)], 0.032, n=8)
	export("ware_grease")


def ware_muffle():
	"""a tea cosy for a bell: quilted canvas, stuffed with wool, with a drawstring"""
	reset(721)
	p = "base"
	part(p)
	prof = [(0.0, 0.86), (0.10, 0.855), (0.21, 0.79), (0.275, 0.64), (0.31, 0.44), (0.37, 0.24), (0.45, 0.10), (0.46, 0.05), (0.40, 0.03), (0.0, 0.10)]
	lathe(p, "canvas_teal", prof, n=30)
	n = 9
	for k in range(n):
		a = k * 6.283 / n
		tube(p, "brass", [around(r + 0.012, a, z) for r, z in prof[1:8]], 0.012, n=5)
		for j, (r, z) in enumerate(((0.245, 0.72), (0.300, 0.52), (0.345, 0.32), (0.42, 0.155))):
			sphere(p, "canvas_teal", 1.0, around(r - 0.035, a + 6.283 / n / 2, z), scale=(0.115 + j * 0.02, 0.115 + j * 0.02, 0.10), seg=9, rings=6)
	torus(p, "rope", 0.455, 0.026, (0, 0, 0.055), seg=34, segr=6)
	for sx in (-1, 1):
		tube(p, "rope", [V(sx * 0.06, -0.47, 0.06), V(sx * 0.14, -0.56, 0.03), V(sx * 0.27, -0.60, 0.02), V(sx * 0.36, -0.53, 0.02)], 0.022, n=6)
		sphere(p, "rope", 0.036, (sx * 0.38, -0.52, 0.03), seg=7, rings=5)
	torus(p, "rope", 0.09, 0.026, (0, 0, 0.93), rot=(90, 0, 24), seg=18, segr=6)
	sphere(p, "brass", 0.05, (0, 0, 0.865), seg=10, rings=7)
	export("ware_muffle")


ALL = {"ware_grease": ware_grease, "ware_muffle": ware_muffle, "wave_1": lambda: tide_engine(1), "wave_2": lambda: tide_engine(2), "wave_3": lambda: tide_engine(3), "sing_1": lambda: singing_stone(1), "sing_2": lambda: singing_stone(2), "sing_3": lambda: singing_stone(3),
	"diver": diver, "bellguard": bellguard, "wild_ray": sea_ray, "wild_angler": angler, "north_gate": gate, "north_pillars": pillars, "north_crystals": crystals, "crystal_bud": bud, "dark_shard": dark_shard}
if __name__ == "__main__":
	which = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["all"]
	for k, fn in ALL.items():
		if "all" in which or k in which:
			fn()
