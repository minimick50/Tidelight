"""The friendly things of chapter 3: the Prism Tower from its design sheet, the Engineer, the Helmet Crab and the Lantern Jelly, the golden tree
and the standing stones from the four islands painting, the Engineer's bench, and what goes with them. Clean light: warm, or the pale white of the prism."""
from kit import *
import kit
import critter
from critter import *
from creatures import crab_walk_spec
from people import boots, fist, goggles, lantern_big, pouch, buckle, cloth, lock, curl, walk_spec, limbs
from pets import glow_eye
from towers import beam, bolt, wave, lashing, around, star, big_flag, arch_window, rail, shells, pennant
from pieces import foliage

kit.PAL.update({
	"lens_pale":  ((0.62, 0.86, 0.78), 0.12, 0.0, (0.50, 0.92, 0.80), 0.95, 0.0),
	"lens_core":  ((1.00, 0.94, 0.72), 0.12, 0.0, (1.00, 0.84, 0.52), 1.90, 0.0),
	"skin_tan":   ((0.560, 0.350, 0.225), 0.70, 0.0, None, 0, 0.0),
	"hair_black": ((0.055, 0.045, 0.050), 0.85, 0.0, None, 0, 0.0),
	"apron":      ((0.300, 0.165, 0.085), 0.75, 0.0, None, 0, 0.0),
	"cloth_shirt": ((0.720, 0.640, 0.500), 0.92, 0.0, None, 0, 0.0),
	"sail_kite":  ((0.780, 0.360, 0.120), 0.92, 0.0, None, 0, 0.0),
	"jelly":      ((0.860, 0.620, 0.380), 0.20, 0.0, (1.00, 0.52, 0.16), 0.42, 0.0),
	"jelly_pale": ((0.900, 0.780, 0.620), 0.20, 0.0, (0.90, 0.58, 0.28), 0.22, 0.0),
	"leaf_gold":  ((0.900, 0.600, 0.070), 0.80, 0.0, None, 0, 0.0),
	"leaf_amber": ((0.740, 0.440, 0.045), 0.80, 0.0, None, 0, 0.0),
	"bark_old":   ((0.200, 0.130, 0.085), 0.92, 0.0, None, 0, 0.0),
	"glyph":      ((1.000, 0.700, 0.300), 0.40, 0.0, (1.00, 0.56, 0.16), 1.30, 0.0),
	"basin":      ((0.850, 0.520, 0.150), 0.20, 0.0, (1.00, 0.58, 0.18), 0.85, 0.0),
	"parchment":  ((0.800, 0.690, 0.480), 0.90, 0.0, None, 0, 0.0),
	"sail":       ((0.84, 0.80, 0.70), 0.95, 0.0, None, 0, 0.0),
})


def lens(p, c, r, out, warm=True):
	"""one great ringed lens facing out: a bright heart in stepped rings of pale glass"""
	c, d = V(c), V(out).normalized()
	M = d.to_track_quat('Z', 'Y').to_matrix()
	lathe(p, "lens_core" if warm else "lens_pale", [(0.0, r * 0.34), (r * 0.17, r * 0.31), (r * 0.30, r * 0.20)], c, n=18, rot=M)
	for k, (a, b) in enumerate(((0.32, 0.48), (0.50, 0.66), (0.68, 0.83), (0.85, 1.0))):
		lathe(p, "lens_pale", [(r * a, r * (0.22 - k * 0.055)), (r * (a + b) / 2, r * (0.25 - k * 0.060)), (r * b, r * (0.12 - k * 0.055))], c, n=24, rot=M)
	torus(p, "brass", r * 1.03, r * 0.055, c, rot=M, seg=26, segr=5)


# ------------------------------------------------------------------ Prism Tower
def prism(lvl):
	"""a small lighthouse with four great lenses: it splits one light between everything it can see"""
	reset(500 + lvl)
	part("base")
	b = "base"
	k = [0.90, 0.96, 1.0][lvl - 1]
	R0 = 0.84 * k
	# the flared foot: eight stone ribs with brass toes, teal panels between, a door in the front
	N = 8
	h0 = [0.62, 0.70, 0.78][lvl - 1]
	lathe(b, "stone", [(R0 * 0.98, 0.0), (R0 * 0.98, 0.09), (R0 * 0.94, 0.10)], n=N, rot=(0, 0, 22.5), smooth=False)
	lathe(b, "plank_teal", [(R0 * 0.90, 0.08), (R0 * 0.80, h0 * 0.5), (R0 * 0.68, h0)], n=N, rot=(0, 0, 22.5), smooth=False)
	for i in range(N):
		a = i * 2 * math.pi / N + math.pi / N
		n_, t_ = around(1, a, 0), around(1, a + math.pi / 2, 0)
		pts = [n_ * R0 * 0.98 + V(0, 0, 0.0), n_ * R0 * 0.90 + V(0, 0, h0 * 0.45), n_ * R0 * 0.76 + V(0, 0, h0 * 0.98)]
		slab(b, "stone_pale", [q - n_ * 0.06 for q in pts], n_, [0.25 * k, 0.21 * k, 0.17 * k], 0.13, 0.0, rnd(0.82, 1.1))
		if i % 2 == 0 or lvl == 3:
			box(b, "brass", (0.17, 0.27 * k, 0.17), n_ * (R0 * 0.99) + V(0, 0, 0.085), (0, 0, math.degrees(a)), bevel=0.028)
			bolt(b, n_ * (R0 * 0.99 + 0.10) + V(0, 0, 0.09), 0.026, "brass_old")
	arch_window(b, around(R0 * 0.93, -math.pi / 2, 0.10), 0.20, 0.32)
	for a in (math.pi * 0.0, math.pi):
		arch_window(b, around(R0 * 0.90, a, 0.14), 0.15, 0.25, rot=a + math.pi / 2, bars=False)
	# the sea's sign in a brass ring over the door
	md = around(R0 * 0.82, -math.pi / 2, h0 * 0.86)
	torus(b, "brass", 0.150 * k, 0.026, md + V(0, -0.045, 0), rot=(74, 0, 0), seg=22, segr=6)
	cyl(b, "plank_teal", 0.145 * k, 0.03, md + V(0, -0.02, 0.005), rot=(74, 0, 0), n=20)
	wave(b, md + V(0, -0.062, 0), (1, 0, 0), (0, 0.27, 0.96), 0.105 * k, "cream", 0.013)
	for q in range(4):
		a = q * math.pi / 2 + math.pi / 4
		box(b, "brass_old", (0.05, 0.05, 0.05), md + V(math.cos(a) * 0.155 * k, -0.045, math.sin(a) * 0.155 * k), (0, -math.degrees(a), 0), bevel=0.01)
	z = h0
	r1 = R0 * 0.66
	stone_ring(b, r1 + 0.075, z - 0.02, z + 0.10, "stone_pale", row=0.12, blen=0.26, depth=0.16, bevel=0.022, mortar=False)
	z += 0.10
	# the shaft, with lit slits, and at the higher levels brass-bound buttresses up its sides
	hs = [0.34, 0.50, 0.66][lvl - 1]
	r2 = r1 * 0.80
	stone_ring(b, r1, z, z + hs, "stone", r1=r2, row=0.16, blen=0.30, depth=0.16, jitter=0.014, bevel=0.022)
	for i in range(4 if lvl < 3 else 6):
		a = i * 2 * math.pi / (4 if lvl < 3 else 6) - math.pi / 2 + (0.0 if lvl > 1 else math.pi / 4)
		zc = z + hs * 0.42
		rr = r1 + (r2 - r1) * 0.5 + 0.012
		slab(b, "window", [around(rr, a, zc), around(rr - 0.012, a, zc + 0.20)], around(1, a, 0), [0.060, 0.050], 0.012, 0)
		for sg in (-1, 1):
			slab(b, "stone_pale", [around(rr, a + sg * 0.12, zc - 0.03), around(rr - 0.012, a + sg * 0.12, zc + 0.23)], around(1, a, 0), 0.045, 0.035, 0)
	if lvl >= 2:
		for i in range(4):
			a = i * math.pi / 2 + math.pi / 4
			n_ = around(1, a, 0)
			slab(b, "plank_teal", bez(n_ * (r1 + 0.13) + V(0, 0, z - 0.02), n_ * (r1 + 0.05) + V(0, 0, z + hs * 0.4), n_ * (r2 + 0.02) + V(0, 0, z + hs * 0.86), 5), n_, [0.15, 0.14, 0.13, 0.12, 0.11, 0.10], 0.06, 0.0)
			for q, s_ in ((n_ * (r2 + 0.06) + V(0, 0, z + hs * 0.86), 0.13), (n_ * (r1 + 0.16) + V(0, 0, z + 0.01), 0.17)):
				box(b, "brass", (0.10, s_, 0.09), q, (0, 0, math.degrees(a)), bevel=0.018)
			bolt(b, n_ * (r1 + 0.11) + V(0, 0, z + hs * 0.30), 0.020, "brass")
	z += hs
	lathe(b, "stone_pale", [(r2 - 0.02, 0.0), (r2 + 0.06, 0.01), (r2 + 0.08, 0.07), (r2 + 0.02, 0.10)], (0, 0, z), n=20, smooth=False)
	z += 0.09
	# the brass sill, on brackets, with a wheel to turn the lenses by
	rl = [0.44, 0.48, 0.53][lvl - 1]
	for i in range(8):
		a = i * math.pi / 4
		n_ = around(1, a, 0)
		slab(b, "brass_old", bez(n_ * (r2 + 0.02) + V(0, 0, z - 0.10), n_ * (r2 + 0.07) + V(0, 0, z + 0.0), n_ * (rl + 0.03) + V(0, 0, z + 0.05), 3), around(1, a + math.pi / 2, 0), 0.05, 0.045, 0)
	lathe(b, "brass", [(r2, 0.02), (rl + 0.07, 0.04), (rl + 0.10, 0.08), (rl + 0.10, 0.14), (rl + 0.04, 0.17), (0.0, 0.17)], (0, 0, z), n=26, smooth=False)
	if lvl == 3:
		wh = around(rl + 0.12, -math.pi / 2 + 0.55, z + 0.11)
		n_ = around(1, -math.pi / 2 + 0.55, 0)
		M = n_.to_track_quat('Z', 'Y').to_matrix()
		torus(b, "brass", 0.095, 0.026, wh, rot=M, seg=20, segr=6)
		cyl(b, "plank_teal", 0.06, 0.05, wh, rot=M, n=14)
		for q in range(9):
			a = q * 2 * math.pi / 9
			box(b, "brass", (0.036, 0.036, 0.045), wh + M @ V(math.cos(a) * 0.125, math.sin(a) * 0.125, 0), M @ Euler((0, 0, a)).to_matrix(), bevel=0.006)
	z += 0.17
	# lens room: it turns
	hl = [0.44, 0.52, 0.60][lvl - 1]
	part("turret", pivot=(0, 0, z))
	t = "turret"
	zc = z + hl * 0.5
	lathe(t, "lens_pale", [(rl * 0.62, 0.02), (rl * 0.66, hl * 0.5), (rl * 0.62, hl - 0.02)], (0, 0, z), n=16)
	cyl(t, "lens_core", rl * 0.22, hl * 0.86, (0, 0, z + hl * 0.07), n=12)
	nl = [2, 3, 4][lvl - 1]
	for i in range(nl):
		a = i * 2 * math.pi / nl - math.pi / 2
		lens(t, around(rl * 0.72, a, zc), hl * 0.44, around(1, a, 0))
	for i in range(nl * 2):
		a = (i + 0.5) * math.pi / nl - math.pi / 2
		tube(t, "brass", [around(rl * 0.95, a, z), around(rl * 0.95, a, z + hl)], 0.024, n=6)
		for zz in (0.10, 0.90):
			torus(t, "brass_old", 0.030, 0.012, around(rl * 0.95, a, z + hl * zz), seg=9, segr=4)
	marker("muzzle", around(rl * 0.95, -math.pi / 2, zc), "turret")
	z += hl
	lathe(b, "brass", [(rl * 0.60, 0.0), (rl + 0.07, 0.0), (rl + 0.10, 0.05), (rl + 0.06, 0.09), (rl * 0.92, 0.12)], (0, 0, z), n=26, smooth=False)
	z += 0.10
	if lvl >= 2:
		for i in range(10):
			a = i * math.pi / 5
			slab(b, "black", [around(rl * 0.90, a, z + 0.03), around(rl * 0.90, a, z + 0.07)], around(1, a, 0), 0.11, 0.02, 0)
		lathe(b, "brass_old", [(rl * 0.90, 0.0), (rl * 0.90, 0.10), (rl * 0.98, 0.11), (rl * 0.96, 0.15), (rl * 0.86, 0.16)], (0, 0, z), n=22, smooth=False)
		z += 0.14
	hd = [0.24, 0.27, 0.32][lvl - 1]
	rd = rl * 0.94
	prof = [(rd * math.cos(q * math.pi / 2 * 0.94), hd * math.sin(q * math.pi / 2 * 0.94)) for q in [i / 7 for i in range(8)]]
	lathe(b, "plank_teal", prof, (0, 0, z), n=20)
	for i in range(8):
		a = i * math.pi / 4 + 0.2
		slab(b, "brass", [around(q[0] + 0.004, a, z + q[1]) for q in prof], [around(math.cos(i_ / 7 * 1.45), a, math.sin(i_ / 7 * 1.45)) for i_ in range(8)], [0.055, 0.052, 0.048, 0.044, 0.038, 0.030, 0.024, 0.016], 0.022, 0)
		bolt(b, around(rd + 0.012, a, z + 0.03), 0.020, "brass_old")
	z += hd
	lathe(b, "brass", [(0.12, -0.02), (0.13, 0.02), (0.07, 0.05), (0.045, 0.08), (0.075, 0.12), (0.075, 0.16), (0.04, 0.20), (0.0, 0.21)], (0, 0, z), n=12, smooth=False)
	if lvl >= 2:
		torus(b, "brass", 0.085, 0.018, (0, 0, z + 0.14), rot=(90, 0, 25), seg=18, segr=6)
		cone(b, "brass", 0.030, 0.20, (0, 0, z + 0.20), n=8)
		star(b, (0, 0, z + 0.30), (0, -1, 0), 0.05, 0.3) if False else sphere(b, "brass", 0.030, (0, 0, z + 0.27), seg=8, rings=6)
	if lvl == 3:
		big_flag(b, around(rd * 0.86, 0.35, z - hd * 0.62), 0.52, 0.42)
	barn_patch(b, Dome((0, 0, 0.12), (R0, R0, 0.3)), (-0.75, -0.75, 0.1), 5, 0.055, 0.12)
	barn_patch(b, Dome((0, 0, 0.16), (R0, R0, 0.3)), (0.85, -0.6, 0.1), 5, 0.060, 0.12)
	for a in (-2.35, -0.72):
		leaf(b, "kelp", [around(R0 * (0.78 + 0.16 * math.sin(q * 2)), a + 0.05 * math.sin(q * 6), h0 + 0.06 - 0.46 * q) for q in [i / 7 for i in range(8)]], 0.085, around(1, a + math.pi / 2, 0), 0.6)
		leaf(b, "kelp", [around(R0 * (0.78 + 0.18 * math.sin(q * 2)), a + 0.12 + 0.05 * math.sin(q * 5), h0 + 0.06 - 0.34 * q) for q in [i / 7 for i in range(8)]], 0.075, around(1, a + math.pi / 2, 0), -0.5)
	shells(b, around(R0 * 0.92, 2.1, 0.09), around(1, 2.1, 0.2), 4, 0.038, 0.08)
	export("prism_%d" % lvl, ao_dist=0.3)


# ------------------------------------------------------------------ the Engineer
def engineer():
	"""young, quick and singed at the edges: a leather apron, burnt-black curls under goggles, and a folded kite big enough to fly"""
	reset(510)
	part("root")
	hip = 0.70
	for sd, nm in ((-1, "L"), (1, "R")):
		x = sd * 0.105
		part("leg_" + nm, "root", (x, 0, hip))
		tube("leg_" + nm, "navy", [(x, 0, hip + 0.04), (x * 1.06, -0.004, hip - 0.15), (x * 1.02, 0, 0.37)], [0.100, 0.098, 0.080], n=10, tint=1.25)
		part("shin_" + nm, "leg_" + nm, (x, 0, 0.39))
		tube("shin_" + nm, "navy", [(x, 0, 0.43), (x, 0.004, 0.32), (x, 0.012, 0.20)], [0.080, 0.086, 0.090], n=10, tint=1.15)
		for a in range(5):
			m = a * 1.256
			torus("shin_" + nm, "cloth_shirt", 0.090, 0.012, (x, 0.012, 0.205), seg=12, segr=4) if a == 0 else None
		boots("shin_" + nm, x, 1.0)
	part("body", "root", (0, 0, hip))
	b = "body"
	lathe(b, "cloth_shirt", [(0.0, 0.68), (0.195, 0.68), (0.215, 0.80), (0.205, 0.94), (0.230, 1.06), (0.240, 1.15), (0.185, 1.245), (0.105, 1.285), (0.0, 1.29)], n=22, scale=(1.0, 0.78, 1.0))
	# the apron: bib, skirt, straps crossed behind, burn marks and pockets full of tools
	cloth(b, "apron", [(0.225, 0.90), (0.255, 0.76), (0.300, 0.60), (0.330, 0.46)], -160, -20, 4, 0.018, 1.0, 0.86, nu=26, trim="lining", trim_r=0.010, back="lining")
	slab(b, "apron", [V(0, -0.182, 0.86), V(0, -0.192, 1.00), V(0, -0.198, 1.14)], (0, -1, 0), [0.30, 0.27, 0.22], 0.018, 0, 1.05)
	for sx in (-1, 1):
		tube(b, "lining", [(sx * 0.095, -0.196, 1.145), (sx * 0.125, -0.09, 1.245), (sx * 0.06, 0.13, 1.22), (-sx * 0.12, 0.175, 0.98), (-sx * 0.19, 0.08, 0.86)], [0.020] * 5, n=5)
		bolt(b, (sx * 0.095, -0.212, 1.130), 0.016, "brass")
	lathe(b, "leather", [(0.222, 0.850), (0.238, 0.855), (0.238, 0.910), (0.222, 0.915)], n=24, scale=(1.0, 0.82, 1.0))
	buckle(b, (0.0, -0.215, 0.882), 0.075, 0.070)
	pouch(b, (-0.205, -0.085, 0.800), 0.110, 0.130, 0.070, 62)
	pouch(b, (0.212, -0.060, 0.800), 0.110, 0.120, 0.070, -68)
	for i, (x, L_, m) in enumerate(((-0.085, 0.15, "steel"), (-0.045, 0.12, "brass"), (0.060, 0.16, "steel"))):
		tube(b, "wood", [(x, -0.224, 0.985), (x + 0.004, -0.226, 1.03)], 0.012, n=5)
		tube(b, m, [(x + 0.004, -0.226, 1.03), (x + 0.010, -0.226, 1.03 + L_ * 0.45)], [0.009, 0.006], n=5)
	slab(b, "lining", [V(-0.01, -0.206, 0.955), V(-0.01, -0.208, 1.025)], (0, -1, 0), 0.20, 0.014, 0, 1.2)
	# neckerchief
	cloth(b, "knit_red", [(0.115, 1.250), (0.160, 1.262), (0.175, 1.235), (0.155, 1.200)], -200, 20, 3, 0.010, 1.0, 0.92, nu=24)
	leaf(b, "knit_red", [V(0.01 * math.sin(t * 5), -0.155 - 0.045 * t, 1.215 - 0.125 * t) for t in [i / 5 for i in range(6)]], 0.060, (1, 0, 0), 0.3)
	# the kite, folded on the back: spars standing over both shoulders, orange cloth furled between
	for sx in (-1, 1):
		tube(b, "wood_pale", [(sx * 0.10, 0.215, 0.62), (sx * 0.19, 0.225, 1.12), (sx * 0.36, 0.250, 1.72)], [0.018, 0.018, 0.012], n=6)
		sphere(b, "brass", 0.024, (sx * 0.36, 0.250, 1.735), seg=7, rings=5)
		sphere(b, "brass", 0.024, (sx * 0.10, 0.215, 0.61), seg=7, rings=5)
		membraneish = [V(sx * 0.10, 0.220, 0.64), V(sx * 0.19, 0.230, 1.12), V(sx * 0.35, 0.255, 1.68)]
		for k in range(3):
			o = V(-sx * (0.035 + 0.030 * k), 0.012 * (k % 2), 0)
			slab(b, "sail_kite" if k != 1 else "sail", [membraneish[0] + o * 0.5, membraneish[1] + o * 1.6, membraneish[2] + o * 1.2 - V(0, 0, 0.10 * k)], (0, 1, 0.1), [0.05, 0.12, 0.05], 0.022, 0.03, rnd(0.9, 1.1))
	tube(b, "wood_pale", [(-0.24, 0.245, 1.30), (0.24, 0.245, 1.30)], 0.014, n=5)
	for z_ in (0.78, 1.08):
		tube(b, "leather", [V(math.cos(a) * 0.20, 0.215 + math.sin(a) * 0.055, z_) for a in [i / 14 * 2 * math.pi for i in range(15)]], 0.014, n=4)
	# head
	part("head", "body", (0, 0, 1.30))
	h = "head"
	hc = V(0, -0.018, 1.490)
	sphere(h, "skin_tan", 0.188, hc, scale=(0.95, 0.95, 1.06), seg=22, rings=15)
	sphere(h, "skin_tan", 0.092, hc + V(0, -0.066, -0.122), scale=(1.0, 1.0, 0.80), seg=12, rings=8)
	tube(h, "skin_tan", [hc + V(0, -0.174, 0.020), hc + V(0, -0.204, -0.022), hc + V(0, -0.190, -0.036)], [0.015, 0.025, 0.018], n=7, tint=0.95)
	for sx in (-1, 1):
		e = hc + V(sx * 0.066, -0.160, 0.020)
		sphere(h, "white", 0.036, e, scale=(1.0, 0.42, 1.05), rot=(0, 0, sx * 18), seg=12, rings=8)
		sphere(h, "iris", 0.024, e + V(-sx * 0.001, -0.011, 0.001), scale=(1, 0.5, 1.05), seg=10, rings=7, tint=0.7)
		sphere(h, "eye_dark", 0.014, e + V(-sx * 0.001, -0.018, 0.001), scale=(1, 0.6, 1.05), seg=8, rings=6)
		sphere(h, "white", 0.0072, e + V(0.009, -0.025, 0.012), seg=6, rings=4)
		tube(h, "hair_black", [e + V(-sx * 0.032, -0.008, 0.052), e + V(sx * 0.008, -0.014, 0.074 + 0.008 * (sx > 0)), e + V(sx * 0.044, 0.012, 0.056)], [0.011, 0.014, 0.005], n=4)
		sphere(h, "skin_tan", 0.035, hc + V(sx * 0.180, 0.005, -0.012), scale=(0.5, 0.85, 1.15), seg=8, rings=6, tint=0.92)
	tube(h, "mouth", [hc + V(-0.044, -0.176, -0.078), hc + V(0.004, -0.188, -0.092), hc + V(0.054, -0.170, -0.066)], [0.006, 0.011, 0.006], n=5)
	# a smear of soot on one cheek
	sphere(h, "coal", 1.0, hc + V(0.098, -0.146, -0.040), scale=(0.030, 0.010, 0.014), rot=(0, 24, 30), seg=8, rings=5)
	sphere(h, "hair_black", 0.202, hc + V(0, 0.026, 0.034), scale=(1.0, 0.98, 1.0), seg=18, rings=12)
	g = math.pi * (3 - math.sqrt(5))
	for k in range(44):
		zz = 1 - (k + 0.5) / 44 * 1.12
		rr = math.sqrt(max(0, 1 - zz * zz))
		d = V(math.cos(g * k) * rr, math.sin(g * k) * rr, zz)
		if d.y < -0.45 and d.z < 0.50:
			continue
		curl(h, "hair_black", hc + V(0, 0.020, 0.030) + d * 0.175, (d + V(0, 0.15, 0.25)).normalized(), 0.115 * rnd(0.75, 1.35), 0.034, 1.0, 0.034, 5, k * 1.9)
	pts = [hc + V(math.cos(a) * 0.212, math.sin(a) * 0.206 + 0.010, 0.110 + 0.040 * -math.sin(a)) for a in [i / 24 * 2 * math.pi for i in range(25)]]
	tube(h, "leather", pts, 0.017, n=5)
	goggles(h, hc + V(0, -0.200, 0.166), (0, -0.84, 0.55), 0.076, 0.95)
	# arms: sleeves rolled to the elbow, big gauntlets, a spanner in the right hand
	for sd, nm in ((-1, "L"), (1, "R")):
		sh = V(sd * 0.232, 0.0, 1.175)
		part("arm_" + nm, "body", sh)
		el = sh + V(sd * 0.075, 0.010, -0.225)
		hd = el + V(sd * 0.026, -0.035, -0.240)
		tube("arm_" + nm, "cloth_shirt", [sh + V(-sd * 0.02, 0, 0.035), sh.lerp(el, 0.5) + V(sd * 0.012, 0, 0), el.lerp(sh, 0.12)], [0.080, 0.084, 0.080], n=10)
		torus("arm_" + nm, "cloth_shirt", 0.072, 0.022, el.lerp(sh, 0.10), rot=(4, sd * 16, 0), seg=14, segr=6, tint=1.1)
		part("fore_" + nm, "arm_" + nm, el)
		tube("fore_" + nm, "skin_tan", [el + V(0, 0, 0.020), el.lerp(hd, 0.5)], [0.052, 0.046], n=9)
		tube("fore_" + nm, "leather", [el.lerp(hd, 0.36), el.lerp(hd, 0.44), el.lerp(hd, 0.92)], [0.080, 0.078, 0.050], n=10, tint=0.85)
		fist("fore_" + nm, hd + V(0, -0.004, -0.012), 1.0, "leather", None, sd)
		if sd > 0:
			q = hd + V(0, -0.02, -0.04)
			tube("fore_" + nm, "steel", [q + V(0, 0.12, 0.02), q + V(0, -0.20, -0.02)], 0.018, n=6)
			for sg in (-1, 1):
				tube("fore_" + nm, "steel", [q + V(0, -0.20, -0.02), q + V(0, -0.25, 0.035 * sg - 0.02), q + V(0, -0.31, 0.030 * sg - 0.03)], [0.022, 0.020, 0.012], n=6)
	build_objects()
	walk, idle = walk_spec(29, 40, 28, 24, 0.040, 5.0)
	work = {"arm_R": lambda ph: (None, (48 + S(ph * 2, 26), 0, -8), None), "fore_R": lambda ph: (None, (54 + S(ph * 2, 30, -0.12), 0, -8), None), "arm_L": lambda ph: (None, (30, 0, 12), None),
		"fore_L": lambda ph: (None, (62, 0, 18), None), "head": lambda ph: (None, (16 + S(ph * 2, 3), 0, S(ph, 5)), None), "body": lambda ph: ((0, 0, -abs(S(ph * 2, 0.014))), (6, 0, S(ph * 2, 2)), None)}
	cheer = {"arm_R": lambda ph: (None, (156 + S(ph * 2, 8), 0, -6), None), "fore_R": lambda ph: (None, (12, 0, 0), None), "arm_L": lambda ph: (None, (150 - S(ph * 2, 8), 0, 6), None),
		"fore_L": lambda ph: (None, (14, 0, 0), None), "head": lambda ph: (None, (-10, 0, S(ph, 8)), None), "body": lambda ph: ((0, 0, abs(S(ph * 2, 0.045))), None, None)}
	anims(limbs({"walk": (15, walk), "idle": (56, idle), "work": (26, work), "cheer": (24, cheer)}), n=14)
	export("engineer", ao_dist=0.20, ao_k=0.55)


def bench():
	"""the Engineer's bench against the workshop wall: a vice, plans, half a propeller and a wind dial that never stops"""
	reset(511)
	part("base")
	b = "base"
	for sx in (-1, 1):
		for y in (-0.26, 0.26):
			beam(b, (sx * 0.78, y, 0), (sx * 0.74, y * 0.92, 0.74), 0.10, 0.10, "timber")
		beam(b, (sx * 0.76, -0.26, 0.24), (sx * 0.76, 0.26, 0.24), 0.08, 0.08, "timber_dark")
	for k in range(5):
		slab(b, "wood" if k % 2 else "wood_pale", [V(-0.98, -0.32 + 0.16 * k, 0.74), V(0, -0.32 + 0.16 * k, 0.745), V(0.98, -0.32 + 0.16 * k, 0.74)], (0, 0, 1), 0.155, 0.055, 0.02)
	slab(b, "wood", [V(-0.70, 0, 0.26), V(0.70, 0, 0.26)], (0, 0, 1), 0.44, 0.04, 0.02)
	for x, s_ in ((-0.42, 0.24), (0.10, 0.30), (0.46, 0.20)):
		box(b, "wood_dark", (s_, s_, s_ * 0.8), (x, 0, 0.30 + s_ * 0.4), (0, 0, rnd(-14, 14)), bevel=0.015)
	# vice, plans held down by a brass weight, gears, a lantern
	box(b, "iron", (0.14, 0.20, 0.10), (-0.74, -0.24, 0.84), bevel=0.015)
	box(b, "iron", (0.12, 0.05, 0.12), (-0.74, -0.38, 0.86), bevel=0.012)
	tube(b, "steel", [(-0.74, -0.36, 0.84), (-0.74, -0.50, 0.84)], 0.018, n=6)
	tube(b, "steel", [(-0.80, -0.50, 0.80), (-0.68, -0.50, 0.88)], 0.010, n=5)
	slab(b, "parchment", [V(-0.42, -0.06, 0.802), V(-0.10, -0.08, 0.815), V(0.16, -0.10, 0.802)], (0, 0, 1), 0.36, 0.008, 0)
	for k in range(4):
		tube(b, "navy", [V(-0.34 + 0.12 * k, -0.18, 0.822), V(-0.30 + 0.12 * k, 0.04 - 0.03 * k, 0.824)], 0.004, n=3)
	torus(b, "navy", 0.075, 0.004, (-0.12, -0.08, 0.826), seg=18, segr=3)
	for q, r in ((V(0.30, -0.16, 0.825), 0.085), (V(0.42, -0.06, 0.835), 0.060)):
		gear(b, q, r, 0.03, 10, "brass", (0, 0, 0), 5)
	lantern_big(b, V(0.80, -0.14, 1.14), 0.95)
	# the frame behind, with the wind dial and its vane
	for x in (-0.55, 0.55):
		beam(b, (x, 0.34, 0.70), (x, 0.36, 1.66), 0.08, 0.08, "timber")
	beam(b, (-0.66, 0.36, 1.62), (0.66, 0.36, 1.62), 0.09, 0.09, "timber", straps=(0.1, 0.9))
	cyl(b, "cream", 0.25, 0.03, (0, 0.30, 1.28), rot=(90, 0, 0), n=24)
	torus(b, "brass", 0.26, 0.028, (0, 0.285, 1.28), rot=(90, 0, 0), seg=26, segr=6)
	for k in range(8):
		a = k * math.pi / 4
		slab(b, "navy" if k % 2 else "knit_red", [V(math.cos(a) * 0.15, 0.266, 1.28 + math.sin(a) * 0.15), V(math.cos(a) * 0.21, 0.266, 1.28 + math.sin(a) * 0.21)], (0, -1, 0), 0.020, 0.006, 0)
	part("hand", "base", (0, 0.262, 1.28))
	slab("hand", "knit_red", [V(0, 0.262, 1.20), V(0, 0.262, 1.28), V(0, 0.262, 1.47)], (0, -1, 0), [0.012, 0.040, 0.004], 0.012, 0)
	sphere("hand", "brass", 0.026, (0, 0.255, 1.28), seg=8, rings=6)
	part("prop", "base", (0.36, 0.33, 1.98))
	tube(b, "brass_old", [(0.36, 0.36, 1.64), (0.36, 0.36, 1.98)], 0.022, n=6)
	for k in range(4):
		a = k * math.pi / 2 + 0.3
		d = V(math.cos(a), 0, math.sin(a))
		slab("prop", "sail_kite" if k % 2 else "sail", [V(0.36, 0.30, 1.98) + d * 0.05, V(0.36, 0.30, 1.98) + d * 0.20, V(0.36, 0.30, 1.98) + d * 0.34], (0.5 * -d.z, -1, 0.5 * d.x), [0.04, 0.12, 0.14], 0.012, 0)
	sphere("prop", "brass", 0.045, (0.36, 0.28, 1.98), seg=10, rings=7)
	build_objects()
	anims({"idle": (48, {"prop": lambda ph: (None, (0, ph * 360, 0), None), "hand": lambda ph: (None, (0, S(ph, 24) + S(ph * 3, 9), 0), None)})}, n=16)
	export("bench", ao_dist=0.25)


# ------------------------------------------------------------------ the pets
def helmcrab():
	"""a small red crab that has moved into a diver's helmet and will not be moved out again"""
	reset(520)
	part("root")
	part("body", "root", (0, 0, 0.26))
	b = "body"
	# the helmet, tipped back a little
	n0 = len(P(b).chunks)
	lathe(b, "brass", [(0.20, -0.02), (0.215, 0.04), (0.238, 0.12), (0.242, 0.20), (0.225, 0.29), (0.180, 0.37), (0.105, 0.425), (0.0, 0.44)], n=24)
	lathe(b, "brass_old", [(0.205, -0.05), (0.275, -0.045), (0.285, -0.015), (0.270, 0.012), (0.215, 0.02)], n=24, smooth=False)
	for k in range(8):
		a = k * math.pi / 4 + 0.39
		cyl(b, "brass", 0.018, 0.035, around(0.255, a, 0.005), n=6)
	for (a, z_, r, q) in ((-math.pi / 2, 0.19, 0.115, 1), (-math.pi / 2 + 1.45, 0.20, 0.070, 0), (-math.pi / 2 - 1.45, 0.20, 0.070, 0)):
		n_ = around(1, a, 0)
		M = n_.to_track_quat('Z', 'Y').to_matrix()
		c = around(0.222, a, z_)
		torus(b, "brass", r, 0.022, c, rot=M, seg=22, segr=6)
		cyl(b, "dark_glass" if "dark_glass" in kit.PAL else "eye_dark", r * 0.95, 0.012, c - n_ * 0.012, rot=M, n=20)
		for j in range(6 if q else 4):
			t = j * 2 * math.pi / (6 if q else 4)
			bolt(b, c + M @ V(math.cos(t) * r, math.sin(t) * r, 0.020), 0.012)
		if q:
			for x in (-0.045, 0.045):
				tube(b, "brass_old", [c + M @ V(x, -r, 0.022), c + M @ V(x, r, 0.022)], 0.008, n=4)
	cyl(b, "brass_old", 0.040, 0.06, (0, 0.03, 0.42), n=10, smooth=False)
	torus(b, "brass", 0.040, 0.011, (0, 0.03, 0.505), rot=(90, 0, 0), seg=14, segr=5)
	for sx in (-1, 1):
		glow_eye(b, around(0.205, -math.pi / 2 + sx * 0.23, 0.200), (sx * 0.25, -1, 0.1), 0.032)
	tilt(b, n0, (0, 0.03, 0.27), (-12, 5, 0))
	coral_fan(b, (0.12, 0.10, 0.62), (0.4, 0.3, 1), 0.13, "coral", 5)
	weed(b, (-0.16, 0.10, 0.60), 0.32, 3, (-0.12, 0.05, 0), 0.07)
	star(b, (-0.205, -0.055, 0.52), (-0.8, -0.4, 0.4), 0.050, 0.4)
	barn_patch(b, Dome((0, 0.03, 0.46), (0.25, 0.25, 0.25)), (0.6, 0.7, 0.4), 4, 0.032, 0.07)
	sphere(b, "shell_rust", 1.0, (0, 0.0, 0.24), scale=(0.21, 0.17, 0.09), seg=16, rings=9)
	legs, claws = [], []
	for sd in (-1, 1):
		for i, (ang, reach) in enumerate(((-6, 0.34), (24, 0.36), (54, 0.33))):
			nm = "leg_%s%d" % ("L" if sd < 0 else "R", i)
			out = leg(nm, "body", (sd * 0.14, -0.03 + i * 0.065, 0.230), sd, ang, reach, 0.038, 0.10, ("shell_rust", "shell_rust"), plate=False)
			legs.append((nm, sd, out))
		cn = "claw_" + ("L" if sd < 0 else "R")
		pincer(cn, "body", (sd * 0.13, -0.10, 0.22), (sd * 0.19, -0.25, 0.15), sd, 0.21, yaw=sd * -12, tilt=-6, mats=("shell_rust", "shell_rust"), teeth=3, armour=6)
		claws.append((cn, sd))
	build_objects()
	anims(crab_walk_spec("helmcrab", legs, claws, bob=0.018, step=18, lift=20))
	export("helmcrab", ao_dist=0.12)


def jelly():
	"""a jelly with a little warm lamp for a heart"""
	reset(521)
	part("root")
	part("body", "root", (0, 0, 0.62))
	b = "body"
	prof = [(0.0, 0.200), (0.085, 0.190), (0.165, 0.150), (0.225, 0.080), (0.248, 0.0), (0.240, -0.055)]
	lathe(b, "jelly", prof, (0, 0, 0.64), n=24)
	lathe(b, "jelly_pale", [(0.240, -0.055), (0.200, -0.045), (0.120, 0.02), (0.0, 0.05)], (0, 0, 0.64), n=24)
	for k in range(12):
		a = k * math.pi / 6
		tube(b, "jelly_pale", [around(q[0] * 1.01, a, 0.64 + q[1]) for q in prof[1:]], [0.004, 0.008, 0.010, 0.010, 0.012], n=4)
		sphere(b, "flame", 0.014, around(0.244, a, 0.590), seg=6, rings=4)
	torus(b, "brass", 0.075, 0.012, (0, 0, 0.700), seg=16, segr=5)
	lathe(b, "glass", [(0.030, -0.10), (0.062, -0.05), (0.066, 0.0), (0.050, 0.05), (0.020, 0.07)], (0, 0, 0.660), n=14)
	for k in range(5):
		a = k * 1.257
		tube(b, "brass", [around(r_, a, z_) for r_, z_ in ((0.030, 0.560), (0.070, 0.625), (0.072, 0.665), (0.050, 0.720))], 0.007, n=4)
	for g_, n, L, r_, w, m in (("arms", 4, 0.42, 0.070, 0.070, "jelly_pale"), ("strings", 9, 0.52, 0.195, 0.026, "jelly")):
		part(g_, "body", (0, 0, 0.58))
		for k in range(n):
			a = k * 2 * math.pi / n + 0.3
			ph = k * 1.7
			pts = [around(r_ * (1 - 0.35 * t), a + 0.25 * math.sin(t * 4 + ph), 0.585 - L * t) + V(math.sin(t * 7 + ph) * 0.03, math.cos(t * 6 + ph) * 0.03, 0) for t in [i / 9 for i in range(10)]]
			leaf(g_, m, pts, w, around(1, a + math.pi / 2, 0), 0.9, rnd(0.9, 1.15))
	build_objects()
	pulse = lambda k: {"body": lambda ph: ((0, 0, S(ph, 0.04)), (S(ph, 3), 0, 0), (1 + S(ph, 0.07 * k), 1 + S(ph, 0.07 * k), 1 - S(ph, 0.09 * k))),
		"arms": lambda ph: (None, (S(ph, 6, 0.2), S(ph, 5, 0.4), 0), (1, 1, 1 + S(ph, 0.12, 0.25))), "strings": lambda ph: (None, (S(ph, 9, 0.3), S(ph, 7, 0.5), 0), (1, 1, 1 + S(ph, 0.16, 0.3)))}
	anims({"idle": (40, pulse(0.8)), "walk": (28, pulse(1.2)), "swim": (28, pulse(1.2)), "fly": (32, pulse(1.0))}, n=14)
	export("wild_jelly", ao_dist=0.08)


# ------------------------------------------------------------------ the golden tree and the stones
def goldtree():
	"""the old golden tree: a trunk that has been twisting for a thousand years under clouds of yellow leaves"""
	reset(530)
	part("base")
	b = "base"
	trunk = [V(0, 0, -0.6), V(0.05, 0.02, 0.0), V(0.30, -0.02, 0.8), V(0.42, 0.05, 1.6), V(0.18, 0.10, 2.3), V(-0.10, 0.05, 2.9)]
	# ropes of wood wound round each other
	for k in range(7):
		a0 = k * 2 * math.pi / 7
		pts, rs = [], []
		for i in range(15):
			t = i / 14 * 5
			j = min(4, int(t))
			c = trunk[j].lerp(trunk[j + 1], t - j)
			w = (0.62 - 0.075 * t) * (1.0 + 0.5 * math.exp(-t * 1.3))
			a = a0 + t * 0.62
			pts.append(c + V(math.cos(a) * w * 0.62, math.sin(a) * w * 0.62, 0))
			rs.append(0.36 * (1 - 0.115 * t) * (1 + 0.25 * math.exp(-t * 1.5)))
		tube(b, "bark_old", pts, rs, n=8, tint=rnd(0.75, 1.25))
	for k in range(9):
		a = k * 0.7 + rnd(-0.1, 0.1)
		L = rnd(1.0, 1.8)
		pts = [V(math.cos(a + 0.35 * math.sin(t * 3 + k)) * (0.55 + L * t), math.sin(a + 0.35 * math.sin(t * 3 + k)) * (0.55 + L * t), 0.34 * (1 - t) ** 1.6 - 0.16 * t) for t in [i / 6 for i in range(7)]]
		tube(b, "bark_old", pts, [0.24, 0.19, 0.15, 0.12, 0.09, 0.06, 0.02], n=7, tint=rnd(0.75, 1.15))
	limbs = [((-0.10, 0.05, 2.8), (-1.3, -0.3, 3.5), (-2.9, -0.5, 3.6)), ((-0.05, 0.05, 2.8), (-0.9, 0.7, 3.9), (-1.7, 1.1, 4.6)), ((0.0, 0.05, 2.8), (0.4, -0.5, 3.9), (0.5, -1.2, 4.5)),
		((0.05, 0.05, 2.7), (1.3, 0.1, 3.6), (2.9, -0.2, 3.9)), ((0.1, 0.1, 2.6), (1.0, 0.8, 3.9), (1.7, 1.2, 4.7)), ((-0.05, 0.05, 2.9), (0.0, 0.2, 4.1), (-0.2, 0.1, 5.2)), ((0.35, 0.0, 1.7), (1.3, -0.7, 2.4), (2.1, -1.1, 3.0))]
	ends = []
	for a, m, e in limbs:
		run = bez(a, m, e, 9)
		run = [q + V(rnd(-0.07, 0.07), rnd(-0.07, 0.07), rnd(-0.05, 0.05)) for q in run]
		tube(b, "bark_old", run, [0.30 * (1 - 0.88 * i / 9) for i in range(10)], n=8, tint=rnd(0.8, 1.15))
		ends += [(run[-1], 1.0), (run[6], 0.72)]
		for k in range(3):
			q = run[4 + 2 * k if 4 + 2 * k < 10 else 9]
			d = V(rnd(-1, 1), rnd(-1, 1), rnd(0.2, 0.9)).normalized()
			tw = [q, q + d * 0.45, q + d * 0.9 + V(0, 0, 0.1)]
			tube(b, "bark_old", tw, [0.075, 0.05, 0.02], n=5)
			ends.append((tw[-1], 0.6))
	for q, s in ends:
		foliage(b, "leaf_gold" if rnd(0, 1) > 0.3 else "leaf_amber", q + V(0, 0, 0.10), 1.02 * s, int(135 * s), 0.34, 0.42)
	# a little of it on the ground
	for k in range(40):
		a, r = rnd(0, 6.28), rnd(0.8, 3.4)
		foliage(b, "leaf_gold", V(math.cos(a) * r, math.sin(a) * r, 0.03), 0.10, 2, 0.22, 0.2)
	export("goldtree", ao_dist=1.2)


def stones(r=2.7):
	"""nine standing stones round a basin that has never gone dark"""
	reset(531)
	part("base")
	b = "base"
	N = 9
	for k in range(N):
		a = k * 2 * math.pi / N - math.pi / 2 + math.pi / N
		if k in (0, 8):
			h, w = 0.85, 0.42                      # low ones either side of the way in
		else:
			h, w = rnd(1.65, 2.35), rnd(0.46, 0.60)
		n_, t_ = around(1, a, 0), around(1, a + math.pi / 2, 0)
		lean = n_ * rnd(-0.05, 0.10) + t_ * rnd(-0.06, 0.06)
		base = around(r, a, -0.35)
		nz = 5
		pr = []
		for i in range(nz + 1):
			t = i / nz
			c = base + V(0, 0, (h + 0.35) * t) + lean * t
			s = 1.0 - 0.16 * t + rnd(-0.03, 0.03)
			d = w * 0.62
			pr.append([c + t_ * x * w * 0.5 * s + n_ * y * d * 0.5 * s for x, y in ((-0.8, -1), (0.8, -1), (1, -0.7), (1, 0.7), (0.75, 1), (-0.8, 1), (-1, 0.65), (-1, -0.75))])
		top = base + V(0, 0, h + 0.35 + rnd(0.05, 0.16)) + lean + t_ * rnd(-0.1, 0.1)
		bm = bmesh.new()
		el = bm.faces.layers.int.new("edge")
		vs = [[bm.verts.new(q) for q in row] for row in pr]
		for i in range(nz):
			for j in range(8):
				bm.faces.new((vs[i][j], vs[i][(j + 1) % 8], vs[i + 1][(j + 1) % 8], vs[i + 1][j]))
		tv = bm.verts.new(top)
		for j in range(8):
			f = bm.faces.new((vs[nz][j], vs[nz][(j + 1) % 8], tv))
			f[el] = 1
		bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
		kit._put(b, bm, "stone", (0, 0, 0), (0, 0, 0), rnd(0.80, 1.12), False)
		if k not in (0, 8):
			# an old mark cut in the inner face: it glows when the basin does
			c = base + V(0, 0, 0.35 + h * 0.64) + lean * 0.7 - n_ * (w * 0.31 * 0.9 + 0.012)
			kind = k % 3
			if kind == 0:
				wave(b, c, -t_, V(0, 0, 1), 0.15, "glyph", 0.016)
			elif kind == 1:
				torus(b, "glyph", 0.105, 0.014, c, rot=(-n_).to_track_quat('Z', 'Y').to_matrix(), seg=18, segr=4)
				tube(b, "glyph", [c - V(0, 0, 0.17), c + V(0, 0, 0.17)], 0.012, n=4)
			else:
				for q in range(4):
					m = q * math.pi / 4
					tube(b, "glyph", [c - (t_ * math.cos(m) + V(0, 0, math.sin(m))) * 0.12, c + (t_ * math.cos(m) + V(0, 0, math.sin(m))) * 0.12], 0.010, n=4)
	# paving laid in rings, and the basin
	flagstones(b, r + 0.55, 0.02, "cobble", 0.52, thick=0.10)
	stone_ring(b, 1.12, 0.02, 0.30, "stone_pale", row=0.26, blen=0.46, depth=0.26, bevel=0.035)
	stone_ring(b, 1.34, 0.0, 0.14, "stone", row=0.14, blen=0.52, depth=0.24, bevel=0.030, mortar=False)
	lathe(b, "basin", [(0.0, 0.22), (0.50, 0.215), (0.88, 0.20)], n=26)
	for k in range(9):
		a = k * 0.698
		sphere(b, "flame", rnd(0.035, 0.07), around(rnd(0.15, 0.72), a, 0.235), scale=(1, 1, 0.5), seg=8, rings=5)
	export("stones", ao_dist=0.6)


def awake():
	"""what stands over the basin when a relic has been woken there: a turning ring of brass with a spark in it"""
	reset(532)
	part("root")
	part("ring", "root", (0, 0, 0.0))
	torus("ring", "brass", 0.42, 0.030, (0, 0, 0), rot=(90, 0, 0), seg=30, segr=6)
	for k in range(8):
		a = k * math.pi / 4
		sphere("ring", "glyph", 0.036, V(math.cos(a) * 0.42, 0, math.sin(a) * 0.42), seg=8, rings=5)
	part("spark", "root", (0, 0, 0))
	sphere("spark", "lens_core", 0.12, (0, 0, 0), seg=12, rings=8)
	for k in range(6):
		a = k * math.pi / 3
		cone("spark", "glyph", 0.035, 0.20, V(math.cos(a) * 0.10, 0, math.sin(a) * 0.10), n=5, rot=rot_to((math.cos(a), 0, math.sin(a))))
	build_objects()
	anims({"idle": (90, {"ring": lambda ph: ((0, 0, S(ph * 2, 0.05)), (0, 0, ph * 360), None), "spark": lambda ph: ((0, 0, S(ph * 2, 0.05)), (0, S(ph, 30), -ph * 360), (1 + S(ph * 4, 0.10),) * 3)})}, n=24)
	export("awake", ao=False)


ALL = {"prism_1": lambda: prism(1), "prism_2": lambda: prism(2), "prism_3": lambda: prism(3), "engineer": engineer, "bench": bench, "helmcrab": helmcrab, "wild_jelly": jelly,
	"goldtree": goldtree, "stones": stones, "awake": awake}
if __name__ == "__main__":
	which = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["all"]
	for k, fn in ALL.items():
		if "all" in which or k in which:
			fn()
