import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import kit
from critter import *
from creatures import crab_walk_spec, feet
from people import lantern_big, pouch, goggles
from towers import star, wave

# Pets and small wild creatures, from the design sheets. Front = -Y, feet on the ground.


def feather(p, mat, a, b, w, up=(0, 0, 1), th=0.012, tint=None):
	"""one driftwood feather: a thin tapering board with a broken end"""
	a, b = V(a), V(b)
	slab(p, mat, [a, a.lerp(b, 0.45), a.lerp(b, 0.85), b], up, [w * 0.6, w, w * 0.85, w * 0.35], th, w * 0.25, rnd(0.78, 1.2) if tint is None else tint)


def glow_eye(p, c, look, r, mat="eye", rim="brass"):
	c, d = V(c), V(look).normalized()
	sphere(p, mat, r, c, seg=12, rings=8)
	sphere(p, "white", r * 0.22, c + d * r * 0.85 + V(-r * 0.25, 0, r * 0.35), seg=6, rings=4)
	if rim:
		torus(p, rim, r * 1.08, r * 0.24, c + d * r * 0.15, rot=rot_to(d), seg=14, segr=5)


# ------------------------------------------------------------------ driftwood gull
def gull():
	reset(430)
	part("root")
	part("body", "root", (0, 0, 0.40))
	b = "body"
	mats = ["wood_teal", "driftwood", "wood_teal", "wood_orange", "driftwood"]
	bd = Dome((0, 0.02, 0.42), (0.125, 0.25, 0.125))
	sphere(b, "wood_grey", 1.0, bd.c, scale=(0.105, 0.23, 0.105), seg=12, rings=8)
	for i in range(5):
		for k in range(8):
			a = k * math.pi / 4 + (i % 2) * math.pi / 8
			y = -0.20 + i * 0.085
			q = math.sqrt(max(0.05, 1 - (y / 0.27) ** 2))
			n = V(math.cos(a), 0.0, math.sin(a))
			s = bd.c + V(n.x * 0.110 * q, y, n.z * 0.110 * q)
			feather(b, mats[(i + k) % 5], s, s + V(n.x * 0.03, 0.150, n.z * 0.03), 0.070, n, 0.012)
	# neck, crested head, great hooked beak
	tube(b, "driftwood", [(0, -0.16, 0.45), (0, -0.235, 0.52), (0, -0.265, 0.585)], [0.085, 0.072, 0.075], n=9)
	h = V(0, -0.285, 0.615)
	sphere(b, "driftwood", 0.088, h, scale=(0.92, 1.1, 0.95), seg=12, rings=8)
	tube(b, "shell_tip", [h + V(0, -0.075, 0.005), h + V(0, -0.155, 0.0), h + V(0, -0.205, -0.045), h + V(0, -0.205, -0.090)], [0.048, 0.036, 0.022, 0.004], n=8)
	tube(b, "shell_tip", [h + V(0, -0.07, -0.028), h + V(0, -0.150, -0.045)], [0.030, 0.008], n=6, tint=0.8)
	for sx in (-1, 1):
		glow_eye(b, h + V(sx * 0.070, -0.045, 0.026), (sx, -0.45, 0.25), 0.031, "fire_eye")
	for k in range(5):
		feather(b, mats[k], h + V((k - 2) * 0.026, 0.0, 0.065), h + V((k - 2) * 0.045, 0.125, 0.150 + 0.02 * (k % 2)), 0.042, (0, -0.6, 0.8))
	coral_fan(b, h + V(0.02, 0.03, 0.075), (0.1, 0.1, 1), 0.105, "coral", 4)
	star(b, (0.085, -0.085, 0.475), (0.75, -0.3, 0.6), 0.042, 0.4)
	for k in range(7):
		u = (k - 3) / 3
		feather(b, mats[(k * 2) % 5], (u * 0.05, 0.20, 0.42), (u * 0.19, 0.52 - 0.05 * abs(u), 0.385), 0.070, (0, 0.1, 1))
	leaf(b, "teal_cloth", [V(-0.05 - 0.02 * t, 0.02 + 0.55 * t, 0.53 + 0.05 * math.sin(t * 7)) for t in [i / 8 for i in range(9)]], 0.055, (1, 0, 0.3), 0.8)
	for sx in (-1, 1):
		tube(b, "brass_dull", [(sx * 0.055, 0.02, 0.33), (sx * 0.060, 0.05, 0.19), (sx * 0.060, 0.0, 0.025)], [0.030, 0.018, 0.014], n=6)
		for a in (-0.6, 0, 0.6, math.pi):
			tusk(b, bez((sx * 0.060, 0.0, 0.03), (sx * 0.060 + math.sin(a) * 0.05, -math.cos(a) * 0.05, 0.05), (sx * 0.060 + math.sin(a) * 0.085, -math.cos(a) * 0.085, 0.0), 3), 0.014, "brass_dull", "shell_tip", 0.5, 5)
	for side in (-1, 1):
		wn = "wing_" + ("L" if side < 0 else "R")
		hg = V(side * 0.085, -0.065, 0.490)
		part(wn, "body", hg)
		el, wr = hg + V(side * 0.27, -0.09, 0.055), hg + V(side * 0.58, -0.02, 0.02)
		slab(wn, "driftwood", [hg, el, wr], (0, -0.2, 1), [0.085, 0.070, 0.045], 0.045, 0.02, 1.1)
		for k in range(11):
			t = k / 10
			a = hg.lerp(el, t * 2) if t < 0.5 else el.lerp(wr, t * 2 - 1)
			out = V(side * (0.05 + 0.55 * t ** 2), 1.0 - 0.45 * t, -0.05).normalized()
			L = 0.25 + 0.17 * math.sin(t * math.pi * 0.62)
			feather(wn, mats[(k * 2 + (side > 0)) % 5], a + V(0, 0, 0.005 * (k % 2)), a + out * L, 0.082, (0, 0, 1))
			feather(wn, mats[(k + 2) % 5], a + V(0, 0, 0.022), a + out * L * 0.52 + V(0, 0, 0.012), 0.070, (0, 0, 1))
		lash = [hg + V(side * 0.03, 0.02, 0.06), hg.lerp(el, 0.6) + V(0, 0.09, 0.03), el + V(0, 0, 0.055), el.lerp(wr, 0.5) + V(0, 0.09, 0.03), wr + V(0, 0.0, 0.05)]
		rope(wn, lash, 0.011)
		for q in (hg.lerp(el, 0.08), el, wr):
			for j in range(3):
				torus(wn, "rope", 0.048, 0.011, q + V(side * 0.018 * (j - 1), 0, 0.02), rot=(0, 90, 0), seg=10, segr=4)
	build_objects()
	fly = {"wing_L": lambda ph: (None, (0, S(ph, 34) - 6, S(ph, 8, 0.25)), None), "wing_R": lambda ph: (None, (0, -S(ph, 34) + 6, -S(ph, 8, 0.25)), None),
		"body": lambda ph: ((0, 0, C(ph, 0.045)), (S(ph, 4), 0, 0), None)}
	fold = lambda s: (lambda ph: (None, (0, s * (18 + S(ph, 2)), s * -58), (0.80, 0.9, 1)))
	idle = {"wing_L": fold(1), "wing_R": fold(-1), "body": lambda ph: (None, (S(ph * 2, 4), 0, S(ph, 12, 0.2)), None)}
	anims({"fly": (14, fly), "idle": (50, idle), "walk": (14, fly)}, n=14)
	export("gull", ao_dist=0.12)


# ------------------------------------------------------------------ lantern hermit
def hermit():
	reset(440)
	part("root")
	part("body", "root", (0, 0, 0.0))
	part("lamp", "body", (0, 0.10, 0.10))
	l = "lamp"
	X = Matrix.Translation((0, 0.005, 0.205)) @ Euler((math.radians(-36), 0, 0)).to_matrix().to_4x4()
	def put(bm):
		bmesh.ops.transform(bm, matrix=X, verts=bm.verts)
	def bp(r_, z, a):
		return X @ V(math.cos(a) * r_, math.sin(a) * r_, z)
	put(lathe(l, "brass_dull", [(0.20, -0.02), (0.29, -0.03), (0.31, 0.0), (0.30, 0.04), (0.245, 0.06)], n=24, smooth=False))
	put(lathe(l, "glass", [(0.235, 0.05), (0.245, 0.13), (0.235, 0.23), (0.20, 0.33)], n=18))
	put(lathe(l, "bell_in", [(0.0, 0.10), (0.20, 0.04), (0.22, -0.02)], n=18))
	for k in range(9):
		a = k * 2 * math.pi / 9
		slab(l, "bronze", [bp(r_, z, a) for r_, z in ((0.245, 0.04), (0.252, 0.13), (0.242, 0.23), (0.205, 0.335))], bp(1, 0.1, a) - bp(0, 0.1, a), 0.034, 0.016, 0, 1.0)
		sphere(l, "brass", 0.014, bp(0.262, 0.05, a), seg=6, rings=4)
	put(lathe(l, "bronze", [(0.215, 0.325), (0.235, 0.335), (0.235, 0.36), (0.18, 0.42), (0.10, 0.46), (0.085, 0.50), (0.10, 0.515), (0.05, 0.545), (0.0, 0.55)], n=20, tint=1.3))
	torus(l, "brass", 0.085, 0.020, bp(0, 0.615, 0), rot=(58, 0, 0), seg=16, segr=6)
	coral_fan(l, bp(0.20, 0.36, 0.2), (0.6, 0.1, 0.8), 0.15, "coral", 4)
	coral_fan(l, bp(0.27, 0.05, math.pi * 1.05), (-0.8, 0, 0.5), 0.14, "coral", 4)
	for k in range(4):
		barn(l, bp(0.29, 0.05, math.pi * 0.9 + k * 0.16), (-0.8, 0.2, 0.5), 0.035)
	weed(l, bp(0.10, 0.50, math.pi * 0.9), 0.42, 4, (-0.20, 0.0, 0), 0.085)
	for a in (4.0, 5.2):
		weed(l, bp(0.30, 0.02, a), 0.14, 2, (0, -0.02, 0), 0.05)
	marker("glow", tuple(bp(0, 0.2, 0)), "lamp")
	b = "body"
	sphere(b, "shell_rust", 1.0, (0, -0.185, 0.115), scale=(0.135, 0.115, 0.085), seg=12, rings=8, tint=1.2)
	for sx in (-1, 1):
		tube(b, "shell_rust", [(sx * 0.045, -0.25, 0.165), (sx * 0.062, -0.30, 0.235)], [0.017, 0.014], n=6)
		glow_eye(b, (sx * 0.064, -0.315, 0.258), (sx * 0.2, -1, 0.4), 0.036)
	legs, claws = [], []
	for sd in (-1, 1):
		for i, (ang, reach) in enumerate(((-28, 0.27), (2, 0.29))):
			nm = "leg_%s%d" % ("L" if sd < 0 else "R", i)
			out = leg(nm, "body", (sd * 0.10, -0.17 + i * 0.055, 0.11), sd, ang, reach, 0.030, 0.085, ("shell_rust", "shell_tip"), plate=False)
			legs.append((nm, sd, out))
		cn = "claw_" + ("L" if sd < 0 else "R")
		pincer(cn, "body", (sd * 0.075, -0.25, 0.105), (sd * 0.115, -0.36, 0.075), sd, 0.165, yaw=sd * -14, teeth=2, armour=5, seg=7, mats=("shell_rust", "shell_rust"))
		claws.append((cn, sd))
	build_objects()
	sway = {"lamp": lambda ph: (None, (S(ph, 3), S(ph, 4, 0.25), 0), None)}
	spec = crab_walk_spec("wild_hermit", legs, claws, bob=0.012, step=18, lift=20)
	for k in spec:
		spec[k][1].update(sway)
	anims(spec)
	export("wild_hermit", ao_dist=0.12)


# ------------------------------------------------------------------ wave crab and spear crab
def wavecrab():
	reset(450)
	part("root")
	part("body", "root", (0, 0, 0.30))
	b = "body"
	c = V(0, 0.01, 0.31)
	dm = Dome(c, (0.245, 0.200, 0.120))
	sphere(b, "shell_dark", 1.0, c, scale=(0.21, 0.17, 0.09), seg=14, rings=8)
	for q0, q1, lift, n, a0 in ((0.50, 1.03, 0.022, 7, 0), (0.0, 0.62, 0.012, 5, 20)):
		for k in range(n):
			w = 360 / n
			scale_plate(b, dm, a0 + k * w - w * 0.54, a0 + k * w + w * 0.54, q0, q1, lift, "shell_teal", "brass", 0.0085, 0.05, nu=5, nv=3, th=0.014)
	sphere(b, "shell_rust", 1.0, (0, -0.13, 0.275), scale=(0.12, 0.08, 0.055), seg=12, rings=8)
	# a snail shell riding on top
	s0 = V(-0.055, 0.02, 0.43)
	for i in range(16):
		t = i / 15
		a = t * 3.4 * math.pi
		r_ = 0.066 * (1 - t) + 0.006
		q = s0 + V(-0.10 * t, math.cos(a) * r_ * 0.8, 0.028 + math.sin(a) * r_ * 0.8)
		sphere(b, "shell_tip" if i % 2 else "coral_pink", r_ * 0.78, q, seg=8, rings=6)
	for sx in (-1, 1):
		tube(b, "brass", [(sx * 0.06, -0.165, 0.33), (sx * 0.095, -0.215, 0.385), (sx * 0.105, -0.225, 0.43)], [0.015, 0.012, 0.012], n=6)
		glow_eye(b, (sx * 0.107, -0.235, 0.455), (sx * 0.3, -1, 0.3), 0.036)
	tube(b, "brass", [(0.20, -0.02, 0.33), (0.285, -0.05, 0.355), (0.30, -0.06, 0.33)], 0.010, n=5)
	lantern_big(b, V(0.30, -0.06, 0.335), 0.52)
	weed(b, (0.12, 0.14, 0.36), 0.32, 3, (0.10, 0.10, 0), 0.075)
	weed(b, (-0.20, 0.05, 0.33), 0.24, 2, (-0.08, 0.04, 0), 0.06)
	legs, claws = [], []
	for sd in (-1, 1):
		for i, (ang, reach) in enumerate(((-24, 0.42), (8, 0.46), (42, 0.42))):
			nm = "leg_%s%d" % ("L" if sd < 0 else "R", i)
			out = leg(nm, "body", (sd * 0.14, -0.06 + i * 0.065, 0.275), sd, ang, reach, 0.030, 0.13, ("brass_dull", "shell_rust"), plate=False)
			legs.append((nm, sd, out))
	build_objects()
	anims(crab_walk_spec("wavecrab", legs, claws, bob=0.020, step=18, lift=20))
	export("wavecrab", ao_dist=0.12)


def spearcrab():
	reset(455)
	part("root")
	part("body", "root", (0, 0, 0.16))
	b = "body"
	c = V(0, 0.0, 0.13)
	dm = Dome(c, (0.31, 0.27, 0.185))
	sphere(b, "shell_dark", 1.0, c, scale=(0.27, 0.23, 0.15), seg=16, rings=9)
	for k in range(9):
		scale_plate(b, dm, k * 40 - 21, k * 40 + 21, 0.46, 1.04, 0.022, "shell_teal" if k % 3 else "shell_rust", "brass_dull", 0.010, 0.05, nu=5, nv=3, th=0.016)
	for k in range(5):
		scale_plate(b, dm, k * 72 - 38, k * 72 + 38, 0.0, 0.58, 0.014, "shell_teal" if k % 2 else "shell_rust", "brass_dull", 0.010, 0.05, nu=5, nv=3, th=0.016)
	for a in (0.4, 1.35, 2.3):
		d = V(math.cos(a), math.sin(a), 0)
		slab(b, "shell_rust", [dm.u(V(d.x * math.sin(q), d.y * math.sin(q), math.cos(q)), 1.10) for q in [(-0.85 + 1.7 * i / 8) for i in range(9)]], [V(d.x * math.sin(q), d.y * math.sin(q), math.cos(q)) for q in [(-0.85 + 1.7 * i / 8) for i in range(9)]], 0.030, 0.014, 0, 1.0)
	for k in range(10):
		a = k * math.pi / 5
		q = dm.u(V(math.cos(a), math.sin(a), 0.42), 1.10)
		cone(b, "shell_rust", 0.020, 0.045, q, n=5, rot=rot_to(dm.n(q)), smooth=False)
	# the broken harpoon it carries
	a, e = V(0.05, 0.16, 0.30), V(0.12, 0.66, 0.46)
	tube(b, "bronze", [a - (e - a) * 0.15, a.lerp(e, 0.4)], [0.034, 0.028], n=8)
	tube(b, "steel", [a.lerp(e, 0.4), e], [0.020, 0.012], n=7)
	cone(b, "steel", 0.034, 0.12, e, n=4, rot=rot_to(e - a), smooth=False)
	for t in (0.05, 0.22, 0.38):
		torus(b, "brass", 0.036, 0.010, a.lerp(e, t), rot=rot_to(e - a), seg=10, segr=4)
	coral_fan(b, dm.u(V(-0.7, 0.1, 0.7), 1.05), (-0.5, 0, 1), 0.105, "coral", 4)
	star(b, dm.u(V(0.45, -0.45, 0.75), 1.11), (0.45, -0.45, 0.75), 0.055, 0.3)
	barn_patch(b, Dome(c, (0.33, 0.29, 0.205)), (0.65, -0.05, 0.75), 4, 0.034, 0.16)
	for sx in (-1, 1):
		glow_eye(b, (sx * 0.075, -0.262, 0.115), (sx * 0.2, -1, 0.4), 0.032, "eye", "bronze")
	legs, claws = [], []
	for sd in (-1, 1):
		for i, (ang, reach) in enumerate(((-30, 0.23), (4, 0.24), (38, 0.22))):
			nm = "leg_%s%d" % ("L" if sd < 0 else "R", i)
			out = leg(nm, "body", (sd * 0.20, -0.09 + i * 0.09, 0.105), sd, ang, reach, 0.030, 0.045, ("shell_rust", "shell_tip"), plate=False)
			legs.append((nm, sd, out))
	build_objects()
	anims(crab_walk_spec("wild_spearcrab", legs, claws, bob=0.012, step=18, lift=20))
	export("wild_spearcrab", ao_dist=0.12)


# ------------------------------------------------------------------ old grey heron
def heron():
	reset(460)
	part("root")
	part("body", "root", (0, 0, 0.62))
	b = "body"
	bd = Dome((0, 0.05, 0.76), (0.150, 0.27, 0.155))
	sphere(b, "wood_grey", 1.0, bd.c, scale=(0.13, 0.25, 0.135), seg=12, rings=8)
	mats = ["wood_grey", "driftwood", "wood_teal", "wood_grey"]
	for i in range(5):
		for k in range(9):
			a = k * 2 * math.pi / 9 + (i % 2) * 0.35
			y = -0.22 + i * 0.095
			q = math.sqrt(max(0.05, 1 - (y / 0.29) ** 2))
			n = V(math.cos(a), 0, math.sin(a))
			s = bd.c + V(n.x * 0.140 * q, y, n.z * 0.145 * q)
			feather(b, mats[(i * 2 + k) % 4], s, s + V(n.x * 0.035, 0.160, n.z * 0.035), 0.080, n, 0.014)
	for k in range(6):
		u = (k - 2.5) / 2.5
		feather(b, mats[k % 4], (u * 0.05, 0.25, 0.74), (u * 0.13, 0.58 - 0.05 * abs(u), 0.62), 0.075, (0, 0.2, 1))
	part("neck", "body", (0, -0.17, 0.82))
	h = "neck"
	nk = [V(0, -0.15, 0.80), V(0, -0.255, 0.90), V(0, -0.245, 1.02), V(0, -0.215, 1.13), V(0, -0.255, 1.225)]
	tube(h, "wood_grey", nk, [0.085, 0.062, 0.050, 0.048, 0.055], n=9)
	for i in range(1, 4):
		for k in range(5):
			a = k * 2 * math.pi / 5 + i
			n = V(math.cos(a), math.sin(a), 0)
			feather(h, mats[(i + k) % 4], nk[i] + n * 0.045 + V(0, 0, 0.05), nk[i] + n * 0.062 - V(0, 0, 0.075), 0.055, n, 0.010)
	hd = V(0, -0.285, 1.265)
	sphere(h, "wood_grey", 0.072, hd, scale=(0.85, 1.25, 0.9), seg=12, rings=8, tint=1.15)
	tube(h, "shell_tip", [hd + V(0, -0.07, 0), hd + V(0, -0.22, -0.012), hd + V(0, -0.37, -0.052)], [0.034, 0.022, 0.004], n=7, tint=0.85)
	for sx in (-1, 1):
		glow_eye(h, hd + V(sx * 0.054, -0.035, 0.018), (sx, -0.35, 0.3), 0.024)
	for k in range(3):
		feather(h, mats[k], hd + V((k - 1) * 0.02, 0.03, 0.045), hd + V((k - 1) * 0.04, 0.22 + 0.03 * k, 0.075), 0.036, (0, 0, 1), 0.010)
	weed(h, (0.02, -0.21, 1.10), 0.24, 2, (0.05, 0.05, 0), 0.05)
	weed(b, (-0.10, 0.12, 0.86), 0.34, 3, (-0.06, 0.05, 0), 0.07)
	for sx, nm in ((-1, "leg_L"), (1, "leg_R")):
		part(nm, "root", (sx * 0.07, 0.04, 0.64))
		tube(nm, "wood_grey", [(sx * 0.07, 0.04, 0.68), (sx * 0.075, 0.03, 0.55)], [0.045, 0.026], n=7)
		tube(nm, "brass_dull", [(sx * 0.075, 0.03, 0.56), (sx * 0.075, 0.075, 0.33), (sx * 0.075, 0.03, 0.03)], [0.018, 0.017, 0.015], n=6)
		sphere(nm, "brass", 0.032, (sx * 0.075, 0.075, 0.33), seg=8, rings=6)
		for a in (-0.55, 0, 0.55, math.pi):
			L = 0.13 if a != math.pi else 0.08
			tusk(nm, bez((sx * 0.075, 0.03, 0.035), (sx * 0.075 + math.sin(a) * L * 0.5, 0.03 - math.cos(a) * L * 0.5, 0.05), (sx * 0.075 + math.sin(a) * L, 0.03 - math.cos(a) * L, 0.0), 3), 0.014, "brass_dull", "shell_tip", 0.6, 5)
	for sx, wn in ((-1, "wing_L"), (1, "wing_R")):
		hg = V(sx * 0.125, -0.10, 0.84)
		part(wn, "body", hg)
		slab(wn, "wood_grey", [hg, hg + V(sx * 0.030, 0.22, 0.0), hg + V(sx * 0.02, 0.36, -0.05)], (sx, 0, 0.35), [0.11, 0.10, 0.05], 0.022, 0.02, 1.1)
		for k in range(7):
			a = hg + V(sx * 0.03, 0.03 + 0.045 * k, -0.02)
			feather(wn, mats[(k + (sx > 0)) % 4], a, a + V(sx * 0.015, 0.30 - 0.012 * k, -0.17 + 0.012 * k), 0.070, (sx, 0, 0.3), 0.012)
		lathe(wn, "brass", [(0.0, 0.03), (0.022, 0.03), (0.040, 0.015), (0.044, 0.0), (0.0, 0.0)], hg + V(sx * 0.03, 0.03, 0.0), n=12, rot=(0, 90 * sx, 0), smooth=False)
	build_objects()
	idle = {"neck": lambda ph: (None, (S(ph, 7, 0.1), 0, S(ph, 16)), None), "body": lambda ph: ((0, 0, S(ph, 0.008)), None, None), "wing_L": lambda ph: (None, (0, max(0, S(ph, 6)), 0), None), "wing_R": lambda ph: (None, (0, -max(0, S(ph, 6)), 0), None)}
	walk = {"neck": lambda ph: ((0, S(ph * 2, 0.02), 0), (S(ph * 2, 9), 0, 0), None),
		"body": lambda ph: ((0, 0, abs(S(ph, 0.02))), (S(ph * 2, 2), 0, 0), None)}
	walk.update(feet(["leg_L", "leg_R"], walk["body"], 45, 50))
	anims({"idle": (80, idle), "walk": (24, walk)}, n=14)
	export("wild_heron", ao_dist=0.14)


# ------------------------------------------------------------------ kelp eel
def kelpeel():
	reset(470)
	part("root")
	N, SEG = 6, 5
	def at(t):
		return V(math.sin(t * 5.6 + 0.4) * 0.17 * (0.45 + 0.55 * t), -0.52 + t * 1.10, 0.27 + math.sin(t * 4.2 + 0.6) * 0.07)
	def rad(t):
		return 0.092 * (0.80 + 0.35 * math.sin(min(1, t * 2.2) * math.pi * 0.5)) * (1 - t) ** 0.55 + 0.006
	prev = "root"
	names = []
	for i in range(N):
		t0, t1 = i / N, (i + 1) / N
		nm = "seg%d" % i if i else "body"
		part(nm, prev, at(t0))
		pts = [at(t0 + (t1 - t0) * k / SEG) for k in range(SEG + 1)]
		tube(nm, "eel", pts, [rad(t0 + (t1 - t0) * k / SEG) for k in range(SEG + 1)], n=12, tint=1.0 + 0.10 * i)
		up = V(0, 0, 1)
		tube(nm, "eel_glow", [q + up * rad(t0 + (t1 - t0) * k / SEG) * 0.93 for k, q in enumerate(pts)], [0.010] * (SEG + 1), n=4)
		for sx in (-1, 1):
			d = (pts[-1] - pts[0]).normalized()
			sd = V(-d.y, d.x, 0) * sx
			for k in (1, 3):
				q = pts[k]
				sphere(nm, "eel_glow", 0.011, q + sd * rad(t0) * 0.92 + up * 0.02, seg=6, rings=4)
			if i:
				a = pts[1] + sd * rad(t0) * 0.7 + up * 0.02
				leaf(nm, "kelp_gold" if (i + (sx > 0)) % 2 else "kelp", [a + sd * (0.17 * math.sin(u * 2.4)) + d * 0.34 * u + up * (0.05 * math.sin(u * 7 + i) + 0.05 * u) for u in [j / 7 for j in range(8)]], 0.095, up + sd * 0.3, sx * 0.7)
		prev = nm
		names.append(nm)
	h = "body"
	hd = at(0) + V(0, -0.02, 0.012)
	sphere(h, "eel_glow", 1.0, hd, scale=(0.092, 0.150, 0.072), seg=16, rings=10)
	sphere(h, "eel_glow", 1.0, hd + V(0, -0.115, -0.012), scale=(0.062, 0.078, 0.044), seg=12, rings=8, tint=1.1)
	tube(h, "eel", [hd + V(-0.058, -0.130, -0.022), hd + V(0, -0.194, -0.020), hd + V(0.058, -0.130, -0.022)], 0.006, n=4)
	for sx in (-1, 1):
		glow_eye(h, hd + V(sx * 0.066, -0.055, 0.036), (sx, -0.5, 0.5), 0.024, "eye", None)
		leaf(h, "kelp_gold", [hd + V(sx * (0.05 + 0.16 * u), 0.05 + 0.17 * u, 0.045 + 0.09 * math.sin(u * 2.6)) for u in [j / 6 for j in range(7)]], 0.065, (0, 0.3, 1), sx * 0.8)
	build_objects()
	def go(amp, up_):
		s = {"body": lambda ph: ((S(ph, 0.03), 0, S(ph, up_)), (0, 0, S(ph, amp * 0.6)), None)}
		for i, nm in enumerate(names[1:]):
			s[nm] = lambda ph, i=i: (None, (S(ph, 3, -0.12 * i), 0, S(ph, amp, -0.16 * (i + 1))), None)
		return s
	anims({"idle": (40, go(9, 0.03)), "walk": (26, go(16, 0.035)), "swim": (26, go(16, 0.035))}, n=14)
	export("wild_kelpeel", ao_dist=0.08)


# ------------------------------------------------------------------ spirit pufferfish
def puffer():
	reset(480)
	part("root")
	part("body", "root", (0, 0, 0.36))
	b = "body"
	c = V(0, 0, 0.36)
	bd = Dome(c, (0.265, 0.285, 0.265))
	for mat, k0, k1 in (("puff_blue", 0.0, 0.60), ("puff_pale", 0.60, 1.0)):
		lathe(b, mat, [(0.265 * math.sin(math.pi * (k0 + (k1 - k0) * i / 8)), 0.265 * math.cos(math.pi * (k0 + (k1 - k0) * i / 8))) for i in range(9)], c, n=24, scale=(1, 1.075, 1))
	# the warm heart glowing through its side
	for sx in (-1, 1):
		g_ = bd.u(V(sx * 0.80, 0.10, -0.12), 0.985)
		sphere(b, "flame", 1.0, g_, scale=(0.050, 0.050, 0.014), rot=rot_to(bd.n(g_)), seg=12, rings=6)
		for k in range(6):
			a = k * math.pi / 3 + 0.3
			q = bd.u(V(sx * 0.80, 0.10 + math.cos(a) * 0.36, -0.12 + math.sin(a) * 0.34), 1.0)
			tube(b, "glass", [g_, g_.lerp(q, 0.55) + bd.n(q) * 0.012, q], [0.014, 0.010, 0.003], n=5)
	g = math.pi * (3 - math.sqrt(5))
	for i in range(46):
		z = 1 - (i + 0.5) / 46 * 2
		r_ = math.sqrt(1 - z * z)
		d = V(math.cos(g * i) * r_, math.sin(g * i) * r_, z)
		if d.y < -0.62 or (abs(d.x) > 0.55 and d.y < -0.2 and d.z > 0):
			continue
		q = bd.u(d, 0.985)
		n = (bd.n(q) + V(0, 0.18, 0)).normalized()
		tube(b, "puff_pale" if z > -0.1 else "puff_blue", [q, q + n * 0.045, q + n * 0.095], [0.026, 0.014, 0.002], n=6)
	for sx in (-1, 1):
		e = bd.u(V(sx * 0.62, -0.72, 0.34), 0.97)
		d = V(sx * 0.62, -0.72, 0.34)
		sphere(b, "white", 0.068, e, seg=14, rings=9)
		torus(b, "brass", 0.066, 0.013, e + d.normalized() * 0.018, rot=rot_to(d), seg=16, segr=5)
		sphere(b, "spine_tip", 0.050, e + d.normalized() * 0.026, seg=12, rings=7)
		sphere(b, "eye_dark", 0.034, e + d.normalized() * 0.048, seg=10, rings=6)
		sphere(b, "white", 0.013, e + d.normalized() * 0.076 + V(-0.014, 0, 0.018), seg=6, rings=4)
	torus(b, "puff_pale", 0.040, 0.022, bd.u(V(0, -1, -0.02), 1.0), rot=(90, 0, 0), seg=14, segr=7)
	sphere(b, "eye_dark", 1.0, bd.u(V(0, -1, -0.02), 0.985), scale=(0.030, 0.014, 0.030), seg=10, rings=6)
	def fan(p, a, d, up, L, w, n=5):
		a, d, up = V(a), V(d).normalized(), V(up)
		for k in range(n):
			u = (k / (n - 1) - 0.5) * 2
			e = a + d * L * (1 - 0.18 * abs(u)) + up * u * w
			leaf(p, "puff_blue", [a.lerp(e, t) for t in (0, 0.35, 0.7, 1.0)], w * 0.62, up, 0.0, 1.0 + 0.12 * (k % 2))
			tube(p, "puff_pale", [a, a.lerp(e, 0.9)], [0.008, 0.003], n=4)
	part("tail", "body", (0, 0.28, 0.36))
	fan("tail", (0, 0.27, 0.36), (0, 1, 0.05), (0, 0, 1), 0.19, 0.115, 6)
	fan(b, (0, 0.13, 0.60), (0, 0.8, 0.6), (0, 0.5, -0.5), 0.13, 0.045, 4)
	for sx, nm in ((-1, "fin_L"), (1, "fin_R")):
		q = bd.u(V(sx, 0.05, 0.02), 0.98)
		part(nm, "body", q)
		fan(nm, q, (sx * 0.75, 0.62, 0.05), (0, 0.15, 1), 0.13, 0.055, 4)
	build_objects()
	def go(k):
		return {"body": lambda ph: ((0, 0, S(ph, 0.03)), (0, 0, S(ph, 7 * k)), (1 + S(ph, 0.04),) * 3), "tail": lambda ph: (None, (0, 0, S(ph * 3, 22 * k)), None),
			"fin_L": lambda ph: (None, (0, S(ph * 4, 22), S(ph * 4, 14)), None), "fin_R": lambda ph: (None, (0, -S(ph * 4, 22), -S(ph * 4, 14)), None)}
	anims({"idle": (44, go(0.8)), "walk": (28, go(1.2)), "swim": (28, go(1.2))}, n=24)
	export("wild_puffer", ao_dist=0.08)


# ------------------------------------------------------------------ pebble puffin
def puffin():
	reset(490)
	part("root")
	part("body", "root", (0, 0, 0.14))
	b = "body"
	sphere(b, "feather_dark", 1.0, (0, 0.045, 0.37), scale=(0.200, 0.190, 0.265), seg=18, rings=12)
	sphere(b, "white", 1.0, (0, -0.055, 0.345), scale=(0.168, 0.145, 0.240), seg=16, rings=11)
	for k in range(5):
		u = (k - 2) / 2
		slab(b, "feather_dark", [(u * 0.06, 0.18, 0.26), (u * 0.10, 0.30, 0.20)], (0, 0.5, 1), [0.06, 0.03], 0.014, 0.01)
	part("head", "body", (0, 0, 0.58))
	h = "head"
	hc = V(0, -0.03, 0.715)
	sphere(h, "feather_dark", 1.0, hc + V(0, 0.022, 0.018), scale=(0.172, 0.168, 0.162), seg=18, rings=12)
	for sx in (-1, 1):
		sphere(h, "white", 1.0, hc + V(sx * 0.066, -0.062, -0.018), scale=(0.112, 0.112, 0.122), seg=14, rings=10)
		e = hc + V(sx * 0.104, -0.138, 0.030)
		sphere(h, "spine_tip", 0.040, e, scale=(1, 0.75, 1.05), seg=12, rings=8)
		sphere(h, "eye_dark", 0.030, e + V(sx * 0.006, -0.016, 0), seg=10, rings=7)
		sphere(h, "white", 0.010, e + V(-0.006, -0.042, 0.013), seg=6, rings=4)
		tube(h, "feather_dark", [e + V(-sx * 0.030, -0.004, 0.066), e + V(sx * 0.014, -0.006, 0.068), e + V(sx * 0.046, 0.016, 0.044)], [0.005, 0.007, 0.004], n=4)
	for k in range(5):
		lock_pts = bez(hc + V((k - 2) * 0.030, 0.02, 0.165), hc + V((k - 2) * 0.045, 0.06, 0.225), hc + V((k - 2) * 0.050, 0.155, 0.215 + 0.012 * (k % 2)), 4)
		tube(h, "feather_dark", lock_pts, [0.030, 0.026, 0.020, 0.012, 0.003], n=5)
	# the great striped beak, a little open
	bk = hc + V(0, -0.150, -0.012)
	for i, (y0, y1, m) in enumerate(((0.0, 0.040, "steel"), (0.040, 0.060, "spine_tip"), (0.060, 0.170, "orange"))):
		def r(y):
			return 0.074 * (1 - (y / 0.178) ** 1.7) + 0.004
		tube(h, m, [bk + V(0, -y0, 0.022 - y0 * 0.05), bk + V(0, -(y0 + y1) / 2, 0.022 - 0.05 * (y0 + y1) / 2), bk + V(0, -y1, 0.020 - y1 * 0.16)], [r(y0), r((y0 + y1) / 2), r(y1)], n=10, tint=1.0)
	tube(h, "orange", [bk + V(0, 0, -0.035), bk + V(0, -0.075, -0.052), bk + V(0, -0.125, -0.046)], [0.046, 0.034, 0.006], n=8, tint=0.85)
	# wave scarf with a lighthouse pin
	for k, (r_, z, th) in enumerate(((0.150, 0.565, 0.044), (0.158, 0.600, 0.040))):
		tube(b, "scarf_teal", [V(math.cos(a) * r_, math.sin(a) * r_ * 0.98 - 0.005, z + 0.012 * math.sin(a * 2 + k)) for a in [i / 18 * 2 * math.pi for i in range(19)]], th, n=7, tint=1.0 + 0.15 * k)
	for k in range(2):
		pts = [V(-0.11 - 0.24 * t, 0.10 + 0.17 * t, 0.575 + 0.05 * math.sin(t * 5 + k * 1.4) + (0.03 - 0.09 * t if k else 0.04 * t)) for t in [i / 7 for i in range(8)]]
		leaf(b, "scarf_teal", pts, 0.125, (0, 0.2, 1), 0.4 * k)
		leaf(b, "cream", [q + V(0, -0.006, 0) for q in pts[5:]], 0.040, (0, 0.2, 1), 0.0)
	cyl(b, "brass", 0.042, 0.016, (0, -0.196, 0.560), n=16, rot=(74, 0, 0), bevel=0.004)
	tube(b, "bronze", [(0, -0.214, 0.546), (0, -0.216, 0.580)], [0.011, 0.007], n=5)
	tube(b, "leather", [(0.15, 0.02, 0.56), (0.08, -0.175, 0.45), (-0.10, -0.175, 0.30), (-0.17, -0.06, 0.24)], 0.014, n=5)
	pouch(b, (-0.165, -0.115, 0.235), 0.115, 0.105, 0.055, 48)
	for sx, nm in ((-1, "leg_L"), (1, "leg_R")):
		part(nm, "root", (sx * 0.085, 0.0, 0.14))
		tube(nm, "orange", [(sx * 0.085, 0.02, 0.17), (sx * 0.085, 0.0, 0.03)], [0.026, 0.020], n=7)
		for a in (-0.5, 0, 0.5):
			slab(nm, "orange", [(sx * 0.085, 0.02, 0.012), (sx * 0.085 + math.sin(a) * 0.07, -math.cos(a) * 0.07, 0.014), (sx * 0.085 + math.sin(a) * 0.125, -math.cos(a) * 0.125, 0.0)], (0, 0, 1), [0.045, 0.062, 0.018], 0.018)
	for sx, nm in ((-1, "wing_L"), (1, "wing_R")):
		hg = V(sx * 0.178, 0.01, 0.485)
		part(nm, "body", hg)
		if sx < 0:
			for k in range(5):
				slab(nm, "feather_dark" if k % 2 else "wood_teal", [hg + V(sx * 0.01, -0.05 + 0.028 * k, 0.03), hg + V(sx * 0.055, -0.045 + 0.036 * k, -0.11), hg + V(sx * 0.050, -0.03 + 0.050 * k, -0.24 + 0.012 * k)], (sx, 0, 0.2), [0.055, 0.062, 0.022], 0.016, 0.008, 1.2)
		else:
			hd_ = hg + V(0.135, -0.105, 0.035)
			tube(nm, "feather_dark", [hg, hg + V(0.075, -0.035, -0.05), hd_], [0.050, 0.044, 0.032], n=8, tint=1.2)
			sphere(nm, "feather_dark", 0.036, hd_, seg=8, rings=6, tint=1.2)
			lantern_big(nm, hd_ + V(0.0, -0.01, -0.02), 0.78)
	build_objects()
	walk = {"body": lambda ph: ((0, 0, abs(S(ph, 0.025))), (4, S(ph, 9), S(ph, 6)), None), "leg_L": lambda ph: (None, (S(ph, 34), 0, 0), None), "leg_R": lambda ph: (None, (-S(ph, 34), 0, 0), None),
		"wing_L": lambda ph: (None, (0, 14 + S(ph * 2, 14), 0), None), "wing_R": lambda ph: (None, (S(ph, 6), 0, 0), None), "head": lambda ph: (None, (S(ph * 2, 4), -S(ph, 7), 0), None)}
	idle = {"body": lambda ph: ((0, 0, 0), (0, S(ph, 2), 0), (1, 1, 1 + S(ph, 0.012))), "head": lambda ph: (None, (S(ph * 2, 4), S(ph, 9), S(ph, 20, 0.2)), None),
		"wing_L": lambda ph: (None, (0, max(0, S(ph * 3, 16)) * (1 if ph < 0.35 else 0), 0), None), "wing_R": lambda ph: (None, (S(ph, 3), 0, 0), None)}
	anims({"walk": (16, walk), "idle": (64, idle)}, n=18)
	export("pet_pebble_puffin", ao_dist=0.12)


# ------------------------------------------------------------------ purple urchin
def wild_urchin():
	reset(495)
	part("root")
	part("body", "root", (0, 0, 0.20))
	b = "body"
	c = V(0, 0, 0.26)
	look = V(0.10, -1, 0.42).normalized()
	bd = Dome(c, (0.235, 0.235, 0.215))
	sphere(b, "shell_dark", 0.19, c, seg=14, rings=9, tint=0.6)
	cracked(b, bd, 20, [("shell_purple", 1)], thick=0.03, gap=0.006, sub=3, rough=0.012, keep=lambda d: d.dot(look) < 0.86)
	g = math.pi * (3 - math.sqrt(5))
	for i in range(58):
		z = 1 - (i + 0.5) / 58 * 1.7
		r_ = math.sqrt(max(0, 1 - z * z))
		d = V(math.cos(g * i) * r_, math.sin(g * i) * r_, z).normalized()
		if d.dot(look) > 0.84:
			continue
		q = bd.u(d, 0.97)
		L = rnd(0.13, 0.215) * (0.6 if z < -0.35 else 1)
		tube(b, "spine_purple", [q, q + d * L * 0.62], [0.020, 0.0115], n=5)
		tube(b, "spine_tip", [q + d * L * 0.60, q + d * L], [0.0115, 0.0012], n=5)
	for sx, s, dx in ((0, 0.052, 0.0), (-1, 0.026, -0.085), (1, 0.026, 0.085)):
		side = look.cross(V(0, 0, 1)).normalized()
		glow_eye(b, c + look * (0.185 if sx == 0 else 0.170) + side * -dx - V(0, 0, 0.012 * abs(sx)), look, s, "eye", "bronze" if sx == 0 else None)
	barn_patch(b, bd, (-0.55, -0.45, 0.65), 5, 0.040, 0.20)
	star(b, bd.u(V(0.45, -0.25, 0.85), 1.02), (0.45, -0.25, 0.85), 0.070, 0.2)
	weed(b, bd.u(V(-0.85, -0.2, 0.4)), 0.22, 3, (-0.06, 0, 0), 0.05)
	build_objects()
	anims({"idle": (44, {"body": lambda ph: (None, (S(ph, 3), 0, S(ph, 8)), (1 + S(ph, 0.02), 1 + S(ph, 0.02), 1 + S(ph, 0.04)))}),
		"walk": (22, {"body": lambda ph: ((0, 0, abs(S(ph, 0.02))), (S(ph * 2, 6), S(ph, 6), S(ph, 8)), None)})})
	export("wild_urchin", ao_dist=0.1)


if __name__ == "__main__":
	which = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["all"]
	for name, fn in [("gull", gull), ("hermit", hermit), ("wavecrab", wavecrab), ("spearcrab", spearcrab), ("heron", heron), ("kelpeel", kelpeel), ("puffer", puffer), ("puffin", puffin), ("wild_urchin", wild_urchin)]:
		if "all" in which or name in which:
			fn()
