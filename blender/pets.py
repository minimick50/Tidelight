import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import kit
from critter import *
from creatures import crab_walk_spec, feet
from people import lantern_big, pouch, goggles
from towers import star, wave, around
from skin import Skin, curve, lay, mix, step, fbm
from mathutils import noise

# (all of these share one row of data/palette.json with the other smooth wet skins, which is full: rough 0.42, no glow of their own)
kit.PAL.update({
	"spirit_skin": ((0.300, 0.550, 0.540), 0.42, 0.0, None, 0, 0.0),
	"spirit_ring": ((0.040, 0.130, 0.190), 0.42, 0.0, None, 0, 0.0),
	"spirit_deep": ((0.085, 0.290, 0.340), 0.42, 0.0, None, 0, 0.0),
	"spirit_fin": ((0.420, 0.680, 0.660), 0.42, 0.0, None, 0, 0.0),
	"spirit_lip": ((0.740, 0.800, 0.660), 0.42, 0.0, None, 0, 0.0),
})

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


# ------------------------------------------------------------------ what grows on them
def kelp_ribbon(p, path, width, side, seed=0.0, cols=((0.300, 0.400, 0.075), (0.860, 0.600, 0.070)), holes=0.27, ruffle=0.18):
	"""a long blade of kelp along path, ruffled at the edges, with the holes the sea has worn in it, olive at the root and gold at the end. side(t) = which way its breadth lies"""
	path = [V(q) for q in curve([tuple(q) for q in path], 26)]
	nv = 6
	grid, dy = [], []
	for k, q in enumerate(path):
		t = k / 26
		w = width * (math.sin(math.pi * min(1.0, 0.10 + 0.90 * t ** 0.85)) ** 0.55 * 0.9 + 0.10) * (1.0 - 0.55 * t)
		sd = V(side(t)).normalized()
		tn = (path[min(26, k + 1)] - path[max(0, k - 1)]).normalized()
		up = tn.cross(sd).normalized()
		row, dr = [], []
		for m in range(nv + 1):
			v = (m / nv - 0.5) * 2
			wave = math.sin(t * 21 + seed * 3 + v * 1.1) * ruffle * w * abs(v) ** 1.4
			edge = 1.0 + 0.16 * noise.noise(V(t * 9, v * 2, seed)) * (abs(v) > 0.9)
			row.append(q + sd * v * w * 0.5 * edge + up * wave)
			c = mix(cols[0], cols[1], step(0.15, 0.95, t + 0.35 * noise.noise(V(t * 5, v * 2.5, seed + 4))))
			dr.append(tuple(x * (1.25 if abs(v) < 0.2 else 1.0 - 0.25 * abs(v)) for x in c))
		grid.append(row)
		dy.append(dr)
	gone = lambda k, m: False if 0 < m < nv - 1 and 3 < k < 24 and noise.noise(V(k * 0.52, m * 0.9, seed * 5 + 1)) > holes else None
	o = (path[14] - path[12]).cross(V(side(0.5))).normalized()
	lay(p, "spirit_skin", grid, dy, out=lambda q: o, crisp=gone)
	lay(p, "spirit_skin", [[q - o * 0.004 for q in row] for row in grid], [[tuple(x * 0.7 for x in c) for c in row] for row in dy], out=lambda q: -o, crisp=gone)


def coral_branch(p, a, d, s, seed=0, mat="coral"):
	"""thick red coral: a stem that forks and forks again, every end a little knob"""
	Q = random.Random(seed)
	def grow(q, d, L, r, depth):
		e = q + d * L
		tube(p, mat, [q, q.lerp(e, 0.5) + V(Q.uniform(-1, 1), Q.uniform(-1, 1), 0) * L * 0.08, e], [r, r * 0.86, r * 0.78], n=7, tint=Q.uniform(0.9, 1.1))
		if depth == 0:
			sphere(p, mat, r * 1.05, e, seg=8, rings=6, tint=1.2)
			return
		side = d.cross(V(0.3, 1, 0.2)).normalized()
		n = 3 if depth == 2 else 2
		for k in range(n):
			t = (k / (n - 1) - 0.5) * 2
			grow(e - d * L * 0.06, (d + side * t * Q.uniform(0.55, 0.95) + d.cross(side) * Q.uniform(-0.4, 0.4)).normalized(), L * Q.uniform(0.55, 0.80), r * 0.80, depth - 1)
	grow(V(a), V(d).normalized(), s * 0.42, s * 0.115, 2)


def moss_drips(p, pts, seed=0):
	"""wet moss along an edge, hanging down in threads"""
	Q = random.Random(seed)
	for q in pts:
		q = V(q)
		sphere(p, "kelp", 1.0, q, scale=(Q.uniform(0.016, 0.026), Q.uniform(0.012, 0.020), Q.uniform(0.008, 0.014)), seg=8, rings=5, tint=Q.uniform(0.8, 1.3))
		L = Q.uniform(0.02, 0.07)
		tube(p, "kelp", [q, q - V(0, 0, L * 0.6) + V(Q.uniform(-1, 1), Q.uniform(-1, 1), 0) * 0.006, q - V(0, 0, L)], [0.008, 0.006, 0.001], n=5, tint=Q.uniform(0.8, 1.3))


def sickle(name, parent, hip, side, ang, reach, r, lift):
	"""a leg like the drawing's: a short thigh up to a cuffed knee, and one long blade down from it, bronze outside and sea-green along its inner edge"""
	hip = V(hip)
	part(name, parent, hip)
	a = math.radians(ang)
	out = V(side * math.cos(a), math.sin(a), 0)
	knee = hip + out * reach * 0.46 + V(0, 0, lift)
	tip = V(hip.x + out.x * reach, hip.y + out.y * reach, 0.0)
	mid = hip.lerp(knee, 0.45) + V(0, 0, lift * 0.10)
	tube(name, "flesh_red", [hip, mid], [r * 0.75, r * 0.70], n=8)
	cuff(name, "brass_dull", hip.lerp(mid, 0.45), knee, r * 0.82, r * 1.10)
	torus(name, "brass_old", r * 1.00, r * 0.22, hip.lerp(mid, 0.55), rot=rot_to(knee - hip), seg=12, segr=5)
	sphere(name, "shell_rust", 1.0, knee, scale=(r * 1.35, r * 1.35, r * 1.25), seg=12, rings=8, tint=1.15)
	line = bez(knee + out * r * 0.5, knee + out * reach * 0.42 + V(0, 0, lift * 0.55), tip, 9)
	tube(name, "shell_tip", line, [r * 1.05, r * 1.12, r * 1.06, r * 0.96, r * 0.84, r * 0.70, r * 0.54, r * 0.38, r * 0.20, r * 0.02], n=9)
	cuff(name, "shell_rust", line[0], line[2], r * 1.22, r * 1.12, tint=1.15)
	inner = V(0, 0, 1).cross(out).cross(line[5] - line[4]).normalized()
	slab(name, "wood_teal", [q - inner * k for q, k in ((line[3], r * 0.86), (line[5], r * 0.62), (line[7], r * 0.34), (line[8], r * 0.18))], inner, [r * 0.30, r * 0.42, r * 0.28, r * 0.04], r * 0.18, 0.0)
	return out


# ------------------------------------------------------------------ driftwood gull
def gull():
	"""after the board: painted boards for feathers, sea-green and salt-bleached with rust at the tips, a hooked beak and a crest like a second one, an amber eye, a garden of coral and barnacles on its back and a little caged light on its chest"""
	reset(430)
	part("root")
	part("body", "root", (0, 0, 0.40))
	b = "body"
	kit.R.seed(7)
	mats = ["wood_teal", "driftwood", "wood_teal", "wood_orange", "driftwood", "wood_grey"]
	grain, dark, pale = (0.330, 0.215, 0.130), (0.110, 0.070, 0.045), (0.560, 0.410, 0.270)
	def wood(q, u, a, n):
		k = noise.noise(V(q.x * 34, q.y * 6, q.z * 34))
		return mix(mix(grain, pale, 0.5 + k), dark, step(0.22, 0.40, noise.noise(V(q.x * 50, q.y * 8, q.z * 50 + 5))) * 0.8)
	hull_ = Skin([(0, -0.215, 0.500, 0.060, 0.060, 0.060), (0, -0.150, 0.460, 0.095, 0.085, 0.090), (0, -0.040, 0.430, 0.118, 0.105, 0.112), (0, 0.080, 0.415, 0.108, 0.092, 0.098), (0, 0.190, 0.405, 0.066, 0.056, 0.058), (0, 0.260, 0.400, 0.030, 0.028, 0.028)], fine=60)
	hull_.lay(b, "shell_skin", wood, 18, 16, caps=True)
	for i in range(8):
		x, y, z, w, up, dn = hull_.row(0.06 + 0.108 * i)
		n = 10
		for k in range(n):
			a = k * math.tau / n + (i % 2) * 0.31
			o = V(math.cos(a), 0, math.sin(a))
			q = V(x + o.x * w * 0.94, y, z + o.z * (up if o.z > 0 else dn) * 0.94)
			feather(b, mats[(i * 2 + k) % 6], q, q + V(o.x * 0.020, 0.105 + 0.010 * i + rnd(-0.01, 0.01), o.z * 0.020 - 0.010), 0.054 + rnd(-0.006, 0.006), o, 0.012)
	# the neck, ruffed with small boards, and the head
	nk = [V(0, -0.165, 0.470), V(0, -0.230, 0.530), V(0, -0.262, 0.595)]
	tube(b, "driftwood", nk, [0.088, 0.072, 0.070], n=11)
	for i in range(4):
		q0 = nk[0].lerp(nk[2], 0.15 + 0.25 * i)
		for k in range(9):
			a = k * math.tau / 9 + i * 0.35
			o = V(math.cos(a), math.sin(a) * 0.8, 0.25 * math.sin(a))
			feather(b, mats[(i + k) % 6], q0 + o * 0.060 + V(0, 0, 0.030), q0 + o * 0.090 + V(0, 0.030, -0.060), 0.044, o, 0.010)
	h = V(0, -0.285, 0.625)
	sk = Skin([(0, -0.375, 0.620, 0.036, 0.034, 0.034), (0, -0.340, 0.626, 0.062, 0.055, 0.052), (0, -0.285, 0.632, 0.080, 0.074, 0.066), (0, -0.225, 0.632, 0.072, 0.066, 0.062), (0, -0.175, 0.622, 0.040, 0.036, 0.040)], fine=50)
	sk.lay(b, "shell_skin", wood, 14, 16, caps=True)
	# upper beak, lower beak, and the crest: a second hook curling forward over the brow
	tube(b, "shell_tip", [h + V(0, -0.075, 0.008), h + V(0, -0.140, 0.010), h + V(0, -0.195, -0.008), h + V(0, -0.225, -0.045), h + V(0, -0.224, -0.084)], [0.050, 0.041, 0.030, 0.017, 0.003], n=11)
	tube(b, "shell_tip", [h + V(0, -0.075, -0.030), h + V(0, -0.140, -0.034), h + V(0, -0.185, -0.046)], [0.032, 0.022, 0.004], n=9, tint=0.82)
	tube(b, "eye_dark", [h + V(-0.036, -0.090, -0.012), h + V(0, -0.196, -0.030), h + V(0.036, -0.090, -0.012)], [0.004, 0.005, 0.004], n=5)
	for sx in (-1, 1):
		sphere(b, "eye_dark", 0.0055, h + V(sx * 0.030, -0.125, 0.026), seg=6, rings=4)
	tube(b, "driftwood", [h + V(0, 0.030, 0.055), h + V(0, -0.010, 0.115), h + V(0, -0.075, 0.150), h + V(0, -0.135, 0.138), h + V(0, -0.160, 0.108)], [0.044, 0.040, 0.030, 0.017, 0.003], n=10, tint=1.1)
	for k in range(7):
		u = (k - 3) / 3
		q = h + V(u * 0.046, 0.012, 0.062 - 0.012 * abs(u))
		feather(b, mats[(k + 1) % 6], q, q + V(u * 0.055, 0.150 - 0.02 * abs(u), 0.050 + 0.040 * (1 - abs(u))), 0.040, (0, -0.4, 1), 0.011)
	for sx in (-1, 1):
		slab(b, "driftwood", [h + V(sx * 0.036, -0.078, 0.052), h + V(sx * 0.070, -0.030, 0.066), h + V(sx * 0.066, 0.045, 0.056)], (sx * 0.6, 0, 1), [0.026, 0.044, 0.014], 0.016, 0.0, 1.2)
		e, d = h + V(sx * 0.068, -0.040, 0.020), V(sx, -0.45, 0.20)
		torus(b, "brass", 0.036, 0.009, e, rot=rot_to(d), seg=16, segr=6)
		glow_eye(b, e, d, 0.032, "fire_eye", None)
	coral_branch(b, h + V(0.030, 0.050, 0.075), (0.25, 0.45, 1), 0.115, 4)
	# what grows on its back
	coral_branch(b, V(0.045, -0.050, 0.530), (0.35, 0.25, 1), 0.185, 6)
	coral_branch(b, V(-0.020, 0.040, 0.505), (-0.30, 0.40, 1), 0.130, 7)
	for q, s_ in (((-0.030, -0.085, 0.545), 0.034), ((0.012, -0.050, 0.545), 0.028), ((-0.055, -0.030, 0.525), 0.026), ((0.020, 0.020, 0.520), 0.022), ((-0.010, -0.010, 0.536), 0.020), ((0.075, 0.000, 0.505), 0.019)):
		barn(b, V(*q), (q[0] * 5, 0.1, 1), s_)
	kelp_ribbon(b, [(0.00, 0.060, 0.505), (0.05, 0.200, 0.545), (0.02, 0.360, 0.500), (0.07, 0.520, 0.520), (0.05, 0.640, 0.450)], 0.075, lambda t: V(1, 0.3 * math.sin(t * 6), 0.5 * math.cos(t * 5)), 1.0, ((0.030, 0.170, 0.160), (0.060, 0.330, 0.320)), 0.5)
	kelp_ribbon(b, [(-0.04, 0.080, 0.500), (-0.09, 0.210, 0.510), (-0.07, 0.350, 0.440), (-0.12, 0.470, 0.440), (-0.11, 0.560, 0.360)], 0.070, lambda t: V(1, 0.3 * math.sin(t * 6 + 2), 0.5 * math.cos(t * 5)), 2.0)
	# a long tail, the outer boards rusty at the ends
	for k in range(9):
		u = (k - 4) / 4
		q, e = V(u * 0.040, 0.200, 0.412 - 0.012 * (k % 2)), V(u * 0.185, 0.560 - 0.07 * abs(u) + 0.03 * (k % 2), 0.330)
		feather(b, ("wood_teal", "driftwood", "wood_teal", "wood_grey")[k % 4], q, e, 0.062, (0, 0.1, 1), 0.012)
		feather(b, "wood_orange", q.lerp(e, 0.70) + V(0, 0, 0.004), e + V(0, 0.012, 0.002), 0.050, (0, 0.1, 1), 0.012)
	# the light it carries: a glass float in a brass cage, on a chain round its neck
	c = V(0, -0.292, 0.440)
	for sx in (-1, 1):
		tube(b, "brass_old", bez(V(sx * 0.062, -0.215, 0.545), V(sx * 0.050, -0.300, 0.515), c + V(0, 0, 0.052), 6), 0.0055, n=5)
	sphere(b, "glass", 0.034, c, seg=14, rings=10)
	for k in range(6):
		a = k * math.tau / 6
		tube(b, "brass_dull", [c + V(0, 0, 0.044)] + [c + V(math.cos(a + t * 0.9) * 0.037 * math.sin(math.pi * t), math.sin(a + t * 0.9) * 0.037 * math.sin(math.pi * t), 0.042 - 0.084 * t) for t in (0.2, 0.4, 0.6, 0.8)] + [c - V(0, 0, 0.044)], 0.0045, n=5)
	for z in (0.044, -0.044):
		sphere(b, "brass", 0.010, c + V(0, 0, z), seg=8, rings=6)
	for sx in (-1, 1):
		slab(b, "driftwood", [(sx * 0.055, 0.015, 0.350), (sx * 0.060, 0.030, 0.290), (sx * 0.060, 0.040, 0.225)], (sx, 0, 0), [0.076, 0.062, 0.034], 0.046, 0.01)
		tube(b, "brass_dull", [(sx * 0.060, 0.045, 0.245), (sx * 0.060, 0.030, 0.120), (sx * 0.060, 0.0, 0.025)], [0.018, 0.014, 0.014], n=8)
		torus(b, "brass_old", 0.020, 0.006, (sx * 0.060, 0.044, 0.232), seg=12, segr=5)
		for a in (-0.6, 0, 0.6, math.pi):
			tusk(b, bez((sx * 0.060, 0.0, 0.032), (sx * 0.060 + math.sin(a) * 0.055, -math.cos(a) * 0.055, 0.056), (sx * 0.060 + math.sin(a) * 0.095, -math.cos(a) * 0.095, 0.0), 5), 0.0150, "brass_dull", "iron", 0.6, 7)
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
	"""after the board: a ship's lamp for a house, lying over at an angle with the light still burning in it, coral and moss on its rim, and a small worried crab looking out from under"""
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
	axis = (bp(0, 1, 0) - bp(0, 0, 0)).normalized()
	# the foot: a broad flared ring with a rolled edge, dark inside
	put(lathe(l, "bronze", [(0.21, -0.035), (0.300, -0.045), (0.325, -0.030), (0.332, -0.005), (0.318, 0.020), (0.285, 0.040), (0.262, 0.058), (0.245, 0.062)], n=36, tint=1.25))
	put(lathe(l, "brass_old", [(0.318, -0.018), (0.340, -0.012), (0.340, 0.006), (0.318, 0.012)], n=36))
	put(lathe(l, "bell_in", [(0.0, 0.10), (0.20, 0.04), (0.235, -0.036)], n=24))
	for k in range(18):
		sphere(l, "brass_old", 0.0105, bp(0.296, 0.033, k * math.tau / 18), seg=6, rings=4)
	# the glass, with the flame showing through it in the middle and the panes scalloped like shells
	put(lathe(l, "glass", [(0.238, 0.05), (0.250, 0.12), (0.244, 0.20), (0.226, 0.28), (0.198, 0.335)], n=32))
	for k in range(9):
		a = (k + 0.5) * math.tau / 9
		o = (bp(1, 0.17, a) - bp(0, 0.17, a)).normalized()
		for r_, w in ((0.030, 0.0026), (0.052, 0.0028), (0.074, 0.0028), (0.096, 0.0026)):
			arc = []
			for m in range(9):
				w_ = math.radians(-160 + 140 * m / 8)
				h_ = 0.175 + r_ * 1.05 * math.sin(w_) + 0.05
				aa = a + r_ * 0.80 * math.cos(w_) / 0.24
				arc.append(bp(0.2515 - 0.10 * max(0.0, h_ - 0.20), max(0.055, min(0.33, h_)), aa))
			tube(l, "brass_dull", arc, w, n=4)
	# iron straps down it, bolted at both ends
	for k in range(9):
		a = k * math.tau / 9
		o = bp(1, 0.1, a) - bp(0, 0.1, a)
		slab(l, "iron", [bp(r_, z, a) for r_, z in ((0.262, 0.045), (0.262, 0.12), (0.256, 0.20), (0.238, 0.28), (0.212, 0.338))], o, [0.044, 0.030, 0.028, 0.030, 0.040], 0.018, 0.0, 1.0)
		for r_, z in ((0.272, 0.062), (0.226, 0.322)):
			sphere(l, "brass_old", 0.012, bp(r_, z, a), seg=7, rings=5)
	# the hood, the neck and the ring
	put(lathe(l, "bronze", [(0.205, 0.322), (0.243, 0.326), (0.250, 0.345), (0.238, 0.362), (0.222, 0.372), (0.200, 0.405), (0.150, 0.440), (0.095, 0.462), (0.072, 0.478), (0.066, 0.510)], n=30, tint=1.30))
	put(lathe(l, "iron", [(0.246, 0.330), (0.258, 0.338), (0.256, 0.356), (0.240, 0.362)], n=30))
	put(lathe(l, "bronze", [(0.060, 0.500), (0.082, 0.505), (0.088, 0.522), (0.068, 0.534), (0.062, 0.552), (0.098, 0.560), (0.104, 0.576), (0.070, 0.596), (0.030, 0.604), (0.0, 0.606)], n=22, tint=1.15))
	for k in range(14):
		sphere(l, "brass_old", 0.008, bp(0.232, 0.372, k * math.tau / 14), seg=6, rings=4)
	for k in range(3):
		put(torus(l, "brass_old", 0.068, 0.006, (0, 0, 0.484 + 0.011 * k), seg=18, segr=4))
	torus(l, "brass", 0.092, 0.019, bp(0, 0.686, 0), rot=(58, 0, 0), seg=26, segr=8)
	sphere(l, "brass", 0.030, bp(0, 0.606, 0), seg=10, rings=7)
	# what has grown on it
	coral_branch(l, bp(0.225, 0.345, 0.10), (0.65, 0.15, 0.85), 0.200, 1)
	coral_branch(l, bp(0.300, 0.045, -0.12), (0.85, -0.05, 0.55), 0.170, 2)
	coral_branch(l, bp(0.305, 0.030, math.pi * 1.06), (-0.85, 0.0, 0.62), 0.185, 3)
	for k in range(6):
		barn(l, bp(0.315, 0.020 + 0.014 * (k % 2), math.pi * 0.86 + k * 0.11), (-0.8, 0.2, 0.5), (0.040, 0.030, 0.034, 0.024, 0.028, 0.020)[k])
	moss_drips(l, [bp(0.325, 0.012, math.radians(a)) for a in range(188, 362, 9) if a % 27], 5)
	q = bp(0.080, 0.515, math.pi * 0.95)
	kelp_ribbon(l, [q, q + V(-0.10, 0.02, 0.03), q + V(-0.21, 0.02, -0.08), q + V(-0.25, 0.00, -0.24), q + V(-0.31, -0.02, -0.38), q + V(-0.28, -0.02, -0.50)], 0.120, lambda t: V(math.cos(t * 5.0), 0.35 * math.sin(t * 5.0) + 0.5, 0.35), 2.0)
	kelp_ribbon(l, [q + V(0.02, -0.02, 0), q + V(-0.06, -0.06, 0.0), q + V(-0.11, -0.09, -0.10), q + V(-0.12, -0.10, -0.22)], 0.070, lambda t: V(math.cos(t * 4.0 + 1), 0.6, 0.3), 5.0)
	marker("glow", tuple(bp(0, 0.2, 0)), "lamp")
	# the one who lives in it
	b = "body"
	blush, sand, spot_ = (0.430, 0.150, 0.095), (0.700, 0.460, 0.310), (0.260, 0.070, 0.050)
	def hide(q, u, a, n):
		c_ = mix(sand, blush, step(-0.3, 0.6, n.z + 0.6 * fbm(q, 14.0)))
		return mix(c_, spot_, step(0.24, 0.34, noise.noise(q * 42.0)) * 0.7)
	sk = Skin([(0, -0.330, 0.112, 0.020, 0.014, 0.014), (0, -0.305, 0.116, 0.072, 0.036, 0.034), (0, -0.255, 0.122, 0.118, 0.062, 0.056), (0, -0.180, 0.120, 0.140, 0.080, 0.070), (0, -0.090, 0.115, 0.110, 0.070, 0.060), (0, -0.04, 0.115, 0.04, 0.03, 0.03)], fine=60)
	sk.lay(b, "shell_skin", hide, 20, 20, caps=True)
	for sx in (-1, 1):
		# cheeks, a small mouth with two teeth, a crease of a brow
		slab(b, "shell_tip", [(sx * 0.050, -0.322, 0.118), (sx * 0.058, -0.330, 0.092), (sx * 0.036, -0.332, 0.068)], (sx * 0.3, -1, 0), [0.030, 0.034, 0.012], 0.014)
		tube(b, "shell_dark", [(sx * 0.010, -0.336, 0.128), (sx * 0.052, -0.318, 0.150), (sx * 0.095, -0.282, 0.150)], [0.004, 0.008, 0.004], n=5)
		cone(b, "white", 0.006, 0.014, (sx * 0.012, -0.334, 0.106), n=4, rot=(180, 0, 0))
		tube(b, "shell_rust", [(sx * 0.040, -0.268, 0.170), (sx * 0.052, -0.298, 0.212), (sx * 0.060, -0.312, 0.236)], [0.018, 0.013, 0.013], n=8)
		glow_eye(b, (sx * 0.062, -0.322, 0.262), (sx * 0.18, -1, 0.35), 0.037)
	tube(b, "eye_dark", [(-0.018, -0.334, 0.108), (0, -0.338, 0.112), (0.018, -0.334, 0.108)], 0.005, n=5)
	legs, claws = [], []
	for sd in (-1, 1):
		for i, (ang, reach) in enumerate(((-28, 0.27), (2, 0.29))):
			nm = "leg_%s%d" % ("L" if sd < 0 else "R", i)
			out = leg(nm, "body", (sd * 0.10, -0.17 + i * 0.055, 0.11), sd, ang, reach, 0.033, 0.085, ("shell_rust", "shell_tip"), plate=False)
			legs.append((nm, sd, out))
		cn = "claw_" + ("L" if sd < 0 else "R")
		pincer(cn, "body", (sd * 0.075, -0.25, 0.105), (sd * 0.120, -0.37, 0.078), sd, 0.200 if sd < 0 else 0.165, yaw=sd * -14, teeth=3, armour=9, seg=9, mats=("shell_rust", "shell_rust"))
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
	"""after the board: sea-green tiles edged in gold over a small body on tall sickle legs, big dark eyes out on stalks, a snail and a stump of driftwood for company and a lantern at its side"""
	reset(450)
	part("root")
	part("body", "root", (0, 0, 0.30))
	b = "body"
	c = V(0, 0.01, 0.31)
	dm = Dome(c, (0.262, 0.222, 0.150))
	sphere(b, "shell_dark", 1.0, c, scale=(0.225, 0.185, 0.120), seg=18, rings=10)
	kit.R.seed(3)
	for q0, q1, lift, n, a0, edge in ((0.62, 1.10, 0.030, 11, 0, 0.0165), (0.32, 0.78, 0.022, 9, 14, 0.0140), (0.0, 0.46, 0.012, 6, 30, 0.0115)):
		for k in range(n):
			w = 360 / n
			scale_plate(b, dm, a0 + k * w - w * 0.55, a0 + k * w + w * 0.55, q0, q1 + rnd(-0.02, 0.02), lift + rnd(-0.003, 0.003), ("shell_teal", "verdigris", "shell_teal")[k % 3], "brass", edge, 0.06, nu=6, nv=4, th=0.018)
	sphere(b, "shell_rust", 1.0, (0, -0.13, 0.265), scale=(0.150, 0.100, 0.065), seg=16, rings=9)
	sphere(b, "shell_dark", 1.0, (0, -0.195, 0.262), scale=(0.080, 0.040, 0.030), seg=12, rings=7)
	for sx in (-1, 1):
		# feelers and little mouth-hooks
		tusk(b, [V(sx * 0.030, -0.215, 0.255), V(sx * 0.045, -0.250, 0.225), V(sx * 0.022, -0.262, 0.195)], 0.012, "brass_dull", "shell_tip", 0.5, 6)
		tube(b, "brass_old", bez(V(sx * 0.035, -0.205, 0.285), V(sx * 0.070, -0.300, 0.340), V(sx * 0.120, -0.360, 0.300), 6), [0.006, 0.005, 0.004, 0.003, 0.002, 0.001, 0.0005], n=5)
		# eyes on stalks, cupped in brass
		st = bez(V(sx * 0.060, -0.165, 0.300), V(sx * 0.085, -0.250, 0.330), V(sx * 0.118, -0.262, 0.408), 5)
		tube(b, "brass_dull", st, [0.022, 0.019, 0.016, 0.015, 0.016, 0.019], n=8)
		for q in (st[1], st[3]):
			torus(b, "brass_old", 0.020, 0.005, q, rot=rot_to(st[3] - st[1]), seg=10, segr=4)
		e = st[-1] + V(sx * 0.004, -0.004, 0.036)
		lathe(b, "brass", [(0.014, -0.046), (0.034, -0.034), (0.046, -0.012), (0.043, -0.006), (0.0, -0.006)], e, n=14)
		sphere(b, "spirit_ring", 0.046, e, seg=16, rings=11)
		sphere(b, "eye", 1.0, e + V(sx * 0.010, -0.036, 0.008), scale=(0.026, 0.014, 0.026), seg=12, rings=7)
		sphere(b, "white", 0.010, e + V(-0.012, -0.036, 0.026), seg=7, rings=5)
	# a snail asleep on its back: whorls that get smaller towards the point
	s0, sd_ = V(-0.055, -0.030, 0.462), V(-0.80, -0.10, 0.12).normalized()
	x = 0.0
	for k in range(7):
		r = 0.060 * 0.80 ** k
		sphere(b, "coral_pink" if k % 2 else "shell_tip", 1.0, s0 + sd_ * x, scale=(r * 0.95, r * 0.95, r * 0.62), rot=rot_to(sd_ + V(0, 0.10, 0.16)), seg=14, rings=9, tint=1.0 + 0.05 * k)
		torus(b, "shell_tip", r * 0.86, r * 0.14, s0 + sd_ * (x + r * 0.34), rot=rot_to(sd_ + V(0, 0.10, 0.16)), seg=14, segr=5)
		x += r * 0.72
	sphere(b, "shell_dark", 1.0, s0 - sd_ * 0.034 + V(0, -0.014, -0.012), scale=(0.018, 0.030, 0.026), seg=9, rings=6)
	# a stump of driftwood tied on, and barnacles round it
	for a, e, r in ((V(0.070, 0.050, 0.440), V(0.040, 0.075, 0.585), 0.026), (V(0.100, 0.045, 0.440), V(0.135, 0.075, 0.535), 0.020), (V(0.045, 0.080, 0.440), V(-0.020, 0.110, 0.520), 0.018)):
		slab(b, "driftwood", [a, a.lerp(e, 0.5) + V(0.006, 0, 0), e], (0.2, -1, 0.1), [r * 2.0, r * 1.8, r * 1.1], r * 1.4, 0.04)
	torus(b, "rope", 0.036, 0.009, (0.066, 0.055, 0.474), rot=(8, -12, 0), seg=14, segr=5)
	for q, s_ in (((0.120, 0.000, 0.448), 0.026), ((0.150, 0.035, 0.430), 0.020), ((0.010, 0.120, 0.444), 0.022), ((-0.130, 0.090, 0.425), 0.024), ((-0.160, 0.055, 0.405), 0.018)):
		barn(b, V(*q), V(q[0], q[1], 0.35), s_)
	# the lantern on its hook, and kelp trailing behind
	tube(b, "brass", [(0.215, -0.040, 0.345), (0.285, -0.062, 0.385), (0.318, -0.070, 0.372), (0.318, -0.070, 0.345)], [0.012, 0.010, 0.009, 0.008], n=7)
	torus(b, "brass_old", 0.020, 0.006, (0.318, -0.070, 0.335), rot=(90, 0, 0), seg=12, segr=5)
	lantern_big(b, V(0.318, -0.070, 0.325), 0.62)
	for k, (x0, y0, dx, dy, dz, L, w) in enumerate(((-0.17, 0.10, -0.9, 0.5, 0.25, 0.36, 0.105), (-0.20, 0.03, -1.0, 0.1, 0.05, 0.32, 0.095), (-0.10, 0.17, -0.4, 0.9, 0.15, 0.34, 0.100), (0.06, 0.19, 0.3, 1.0, 0.10, 0.28, 0.085))):
		q, d = V(x0, y0, 0.37), V(dx, dy, 0).normalized()
		kelp_ribbon(b, [q, q + d * L * 0.35 + V(0, 0, dz * L * 0.8), q + d * L * 0.75 + V(0, 0, dz * L * 0.4 - 0.03), q + d * L - V(0, 0, 0.12 + 0.03 * k)], w, lambda t, d=d, k=k: V(-d.y, d.x, 0.25 * math.sin(t * 4 + k)), 3.0 + k, holes=0.34)
	legs, claws = [], []
	for sd in (-1, 1):
		for i, (ang, reach) in enumerate(((-30, 0.42), (6, 0.46), (42, 0.42))):
			nm = "leg_%s%d" % ("L" if sd < 0 else "R", i)
			out = sickle(nm, "body", (sd * 0.14, -0.06 + i * 0.065, 0.275), sd, ang, reach, 0.032, 0.130)
			legs.append((nm, sd, out))
	build_objects()
	anims(crab_walk_spec("wavecrab", legs, claws, bob=0.020, step=18, lift=20))
	export("wavecrab", ao_dist=0.12)


def spearcrab():
	"""after the board: a shield of green bronze with a scalloped rim, a beak over its eyes, a little cage on its back and a long banded spike of a tail"""
	reset(455)
	part("root")
	part("body", "root", (0, 0, 0.16))
	b = "body"
	green, pale, rust, edge_ = (0.130, 0.290, 0.250), (0.400, 0.590, 0.500), (0.360, 0.150, 0.055), (0.060, 0.050, 0.040)
	horns = (-90, -52, -128, -14, -166, 24, 156, 58, 122)           # where the rim runs out into points; the one in front is the beak
	def spike(a):
		best = 0.0
		for k, h in enumerate(horns):
			d = abs((math.degrees(a) - h + 180) % 360 - 180)
			best = max(best, max(0.0, 1 - d / (15 if k else 20)) ** 1.6 * (0.8 if k else 1.25))
		return best
	def sh(a, k, lift=0.0):
		"""the shield: a = which way round (-90 in front), k = 0 on top, 1 at the rim"""
		sp = spike(a)
		r = math.sin(k * math.pi * 0.5) ** 0.92
		rx, ry = 0.315 + lift, (0.285 if math.sin(a) < 0 else 0.255) + lift
		out = 1.0 + 0.20 * sp * step(0.72, 1.0, k)
		z = 0.105 + 0.215 * math.cos(k * math.pi * 0.5) ** 0.85 + lift - 0.050 * sp * step(0.70, 1.0, k) + 0.030 * step(0.80, 1.0, k) * (math.sin(a) < 0) * (1 - min(1.0, sp * 1.6)) * step(0.35, 0.9, -math.sin(a))
		return V(math.cos(a) * rx * r * out, math.sin(a) * ry * r * out + 0.02, z)
	NA, NK = 90, 24
	def patina(a, k):
		q = sh(a, k)
		m = fbm(q, 9.0)
		c = mix(green, pale, step(-0.15, 0.40, m + 0.25 * noise.noise(q * 4.0)))
		c = mix(c, rust, step(0.16, 0.26, noise.noise(q * 15.0 + V(9, 2, 5)) + 0.5 * m) * 0.85)
		# the seams between the plates, and rust along them
		for h in horns:
			d = abs((math.degrees(a) - h + 180) % 360 - 180)
			if k > 0.25:
				c = mix(c, edge_, max(0.0, 1 - d / 3.4) * 0.85)
		return mix(c, rust, step(0.86, 1.0, k) * 0.6)
	grid = [[sh(g * math.tau / NA, max(0.02, k / NK)) for g in range(NA)] for k in range(NK + 1)]
	lay(b, "shell_skin", grid, [[patina(g * math.tau / NA, k / NK) for g in range(NA)] for k in range(NK + 1)], wrap=True, caps=True, out=lambda q: q - V(0, 0, 0.0))
	under = [[V(q.x * f, (q.y - 0.02) * f + 0.02, z) for q in grid[-1]] for f, z in ((0.985, 0.088), (0.80, 0.105), (0.40, 0.120))]
	lay(b, "shell_skin", under, [[(0.055, 0.035, 0.028)] * NA] * 3, wrap=True, caps=True, out=lambda q: V(0, 0, -1))
	# a bronze edge with rivets in it, and bands of bronze from the top down to the points
	rim = [sh(g * math.tau / NA, 1.0) + V(0, 0, 0.004) for g in range(NA + 1)]
	slab(b, "bronze", [q + V(0, 0, 0.004) for q in rim], [V(q.x, q.y, 0.20) for q in rim], 0.034, 0.016, 0.0, 1.0)
	for g in range(0, NA, 4):
		q = sh(g * math.tau / NA, 0.955, 0.006)
		sphere(b, "brass_old", 0.0062, q, seg=6, rings=4)
	for k_, h in enumerate(horns[:7]):
		a = math.radians(h)
		pts = [sh(a, t, 0.006) for t in (0.34, 0.50, 0.66, 0.82, 0.93, 1.0)]
		slab(b, "bronze", pts, [V(q.x, q.y, 0.35) for q in pts], [0.026, 0.030, 0.032, 0.034, 0.030, 0.010], 0.014, 0.0, 1.05)
		for t in (0.42, 0.58, 0.74, 0.88):
			sphere(b, "brass_old", 0.0065, sh(a, t, 0.014), seg=6, rings=4)
		if k_ < 5:
			q = sh(a, 0.36, 0.004)
			tusk(b, [q, q + V(q.x * 0.05, (q.y - 0.02) * 0.05, 0.022), q + V(q.x * 0.22, (q.y - 0.02) * 0.22, 0.040)], 0.017, "bronze", "brass_old", 0.6, 6)
	# the cage on its back: dark inside, a ring, and bars over it
	c = V(0.0, 0.055, 0.268)
	sphere(b, "black", 1.0, c, scale=(0.106, 0.112, 0.062), seg=20, rings=9)
	torus(b, "bronze", 0.112, 0.015, c + V(0, 0, 0.020), seg=26, segr=6)
	for k in range(10):
		a = k * math.tau / 10
		sphere(b, "brass_old", 0.0075, c + around(0.112, a, 0.036), seg=6, rings=4)
	for off, turn in ((-0.045, 0), (0.0, 0), (0.045, 0), (-0.032, 90), (0.032, 90)):
		w = math.sqrt(max(0.0, 0.112 ** 2 - off ** 2))
		pts = []
		for m in range(9):
			t = (m / 8 - 0.5) * 2
			x, y = off, t * w
			if turn:
				x, y = y, x
			pts.append(c + V(x, y, 0.020 + 0.062 * math.sqrt(max(0.0, 1 - (x * x + y * y) / 0.0126))))
		tube(b, "bronze", pts, 0.0095, n=6)
	# the tail: a long spike, banded, with a turn of old rope round it
	a0, e = V(0.0, 0.245, 0.200), V(0.085, 0.800, 0.400)
	tl = [a0 + (e - a0) * t + V(0, 0, -0.030 * math.sin(math.pi * t)) for t in [i / 10 for i in range(11)]]
	sphere(b, "bronze", 1.0, a0 - V(0, 0.01, 0), scale=(0.060, 0.050, 0.055), seg=14, rings=9)
	tube(b, "bronze", tl, [0.040, 0.037, 0.033, 0.030, 0.026, 0.022, 0.018, 0.014, 0.010, 0.006, 0.001], n=12)
	for t, r in ((1, 0.044), (2, 0.040), (4, 0.032), (6, 0.023)):
		torus(b, "brass_old", r, 0.0085, tl[t], rot=rot_to(e - a0), seg=14, segr=5)
	for k in range(4):
		torus(b, "rope", 0.0345, 0.0075, tl[2].lerp(tl[4], 0.30 + 0.12 * k), rot=rot_to(e - a0 + V(0.05 * (k % 2), 0, 0)), seg=13, segr=5)
	tube(b, "rope", [tl[3] + V(0.02, 0, -0.026), tl[3] + V(0.034, 0.012, -0.070), tl[3] + V(0.026, 0.020, -0.105)], [0.007, 0.006, 0.003], n=5)
	# what has settled on it
	for h, k, s_, n_ in ((168, 0.62, 0.100, 5), (190, 0.80, 0.075, 4)):
		coral_fan(b, sh(math.radians(h), k), V(math.cos(math.radians(h)) * 0.7, 0, 1), s_, "coral", n_)
	kit.R.seed(8)
	for h, k, s_ in ((8, 0.52, 0.027), (14, 0.64, 0.031), (2, 0.70, 0.024), (22, 0.56, 0.020), (20, 0.74, 0.022), (-4, 0.60, 0.018), (206, 0.60, 0.023), (212, 0.72, 0.020), (200, 0.70, 0.017), (215, 0.62, 0.015)):
		q = sh(math.radians(h), k)
		barn(b, q, V(q.x, q.y, 0.35), s_)
	q = sh(math.radians(-24), 0.66, 0.010)
	star(b, q, (0.50, -0.30, 0.80), 0.062, 0.3)
	for h, k, L in ((14, 0.86, 0.09), (24, 0.88, 0.07), (200, 0.88, 0.08)):
		q = sh(math.radians(h), k, 0.004)
		o = V(q.x, q.y, 0).normalized()
		leaf(b, "kelp", [q, q + o * 0.035 - V(0, 0, 0.012), q + o * 0.048 - V(0, 0, L * 0.6), q + o * 0.040 - V(0, 0, L)], 0.030, V(-o.y, o.x, 0.2), 0.3)
	# its face, in the dark under the beak
	sphere(b, "shell_dark", 1.0, (0, -0.10, 0.105), scale=(0.190, 0.165, 0.060), seg=16, rings=8)
	for sx in (-1, 1):
		glow_eye(b, (sx * 0.085, -0.258, 0.108), (sx * 0.2, -1, 0.25), 0.027, "eye", "bronze")
	legs, claws = [], []
	for sd in (-1, 1):
		for i, (ang, reach) in enumerate(((-34, 0.25), (0, 0.27), (36, 0.25))):
			nm = "leg_%s%d" % ("L" if sd < 0 else "R", i)
			out = leg(nm, "body", (sd * 0.20, -0.09 + i * 0.09, 0.105), sd, ang, reach, 0.030, 0.050, ("bronze", "bronze"), plate=False)
			legs.append((nm, sd, out))
	build_objects()
	anims(crab_walk_spec("wild_spearcrab", legs, claws, bob=0.012, step=18, lift=20))
	export("wild_spearcrab", ao_dist=0.12)


# ------------------------------------------------------------------ old grey heron
def heron():
	"""after the board: a bird built of grey driftwood and brass, its wings half open on round brass joints with a porthole in each, a bright eye, a painted board on its flank and kelp hanging off it"""
	reset(460)
	part("root")
	part("body", "root", (0, 0, 0.62))
	b = "body"
	kit.R.seed(11)
	c = V(0, 0.05, 0.77)
	grain, dark, pale = (0.235, 0.180, 0.140), (0.085, 0.062, 0.052), (0.400, 0.330, 0.265)
	def wood(q, u, a, n):
		k = noise.noise(V(q.x * 30, q.y * 5, q.z * 30))
		return mix(mix(grain, pale, 0.5 + k), dark, step(0.22, 0.40, noise.noise(V(q.x * 46, q.y * 7, q.z * 46 + 5))) * 0.8)
	hull_ = Skin([(0, -0.245, 0.870, 0.050, 0.050, 0.055), (0, -0.190, 0.830, 0.098, 0.085, 0.100), (0, -0.080, 0.790, 0.140, 0.120, 0.140), (0, 0.060, 0.765, 0.146, 0.118, 0.142), (0, 0.200, 0.740, 0.106, 0.086, 0.096), (0, 0.310, 0.715, 0.052, 0.046, 0.046)], fine=70)
	hull_.lay(b, "shell_skin", wood, 22, 18, caps=True)
	mats = ["wood_grey", "driftwood", "wood_grey", "wood_grey"]
	# planks for feathers, lapping backwards, longer towards the tail
	for i in range(8):
		u = 0.10 + 0.105 * i
		x, y, z, w, up, dn = hull_.row(u)
		n = 11
		for k in range(n):
			a = k * math.tau / n + (i % 2) * 0.28
			o = V(math.cos(a), 0, math.sin(a))
			q = V(x + o.x * w * 0.94, y, z + o.z * (up if o.z > 0 else dn) * 0.94)
			L = 0.115 + 0.012 * i + rnd(-0.01, 0.01)
			feather(b, mats[(i * 3 + k) % 4], q, q + V(o.x * 0.024, L, o.z * 0.024 - 0.012), 0.066 + rnd(-0.008, 0.008), o, 0.014)
	# the tail: long split boards, some with the old paint still on
	for k in range(9):
		u = (k - 4) / 4
		q = V(u * 0.040, 0.27, 0.735 - 0.016 * (k % 2))
		feather(b, ("wood_grey", "wood_teal", "driftwood")[k % 3], q, q + V(u * 0.130, 0.36 - 0.07 * abs(u) + 0.03 * (k % 2), -0.120), 0.058, (0, 0.2, 1), 0.013)
	# the painted board on each flank, bolted on, with a wave and the tail of one on it
	for sx in (-1, 1):
		f_ = lambda x, y: V(sx * (0.150 - 0.35 * (x + 0.02) ** 2 - 0.55 * y * y), 0.035 + x, 0.775 + y - 0.10 * x)
		out = V(sx, 0, 0.12)
		slab(b, "wood_teal", [f_(x, 0) for x in (-0.150, -0.110, -0.030, 0.060, 0.130, 0.180)], out, [0.070, 0.120, 0.140, 0.124, 0.080, 0.012], 0.022, 0.0, 1.0)
		lathe(b, "brass", [(0.0, 0.016), (0.014, 0.016), (0.024, 0.008), (0.026, 0.0), (0.0, 0.0)], f_(-0.112, 0.012) + out * 0.010, n=12, rot=rot_to(out), smooth=False)
		wv = [(0.120, -0.030), (0.070, -0.030), (0.020, -0.012), (-0.010, 0.022), (-0.050, 0.034), (-0.074, 0.016), (-0.060, -0.002), (-0.044, 0.010)]
		tube(b, "shell_tip", [f_(x, y) + out * 0.016 for x, y in wv], [0.002, 0.005, 0.007, 0.007, 0.006, 0.005, 0.004, 0.002], n=5)
		tube(b, "shell_tip", [f_(x, y) + out * 0.016 for x, y in ((0.100, -0.046), (0.040, -0.044), (-0.010, -0.026), (-0.050, -0.022))], [0.001, 0.004, 0.004, 0.002], n=5)
	for q, s_ in (((0.040, -0.235, 0.830), 0.030), ((-0.020, -0.250, 0.850), 0.024), ((0.066, -0.205, 0.800), 0.022), ((-0.055, -0.225, 0.812), 0.026), ((0.010, -0.235, 0.795), 0.019)):
		barn(b, V(*q), (q[0] * 6, -1, 0.1), s_)
	# the neck, of short overlapping boards round a stem, and the head
	part("neck", "body", (0, -0.17, 0.82))
	h = "neck"
	nk = [V(0, -0.165, 0.815), V(0, -0.255, 0.895), V(0, -0.262, 1.000), V(0, -0.225, 1.095), V(0, -0.235, 1.175)]
	tube(h, "wood_grey", nk, [0.088, 0.066, 0.052, 0.048, 0.056], n=11)
	for t, r in ((1, 0.072), (3, 0.054)):
		torus(h, "brass_dull", r, 0.010, nk[t], rot=rot_to(nk[t + 1] - nk[t - 1]), seg=16, segr=5)
	for i in range(1, 9):
		t = i / 9 * 4
		q0 = nk[int(t)].lerp(nk[min(4, int(t) + 1)], t - int(t))
		for k in range(6):
			a = k * math.tau / 6 + i * 0.5
			o = V(math.cos(a), math.sin(a), 0)
			r = 0.075 - 0.006 * t * 1.2
			feather(h, mats[(i + k) % 4], q0 + o * (r - 0.018) + V(0, 0, 0.045), q0 + o * (r + 0.004) - V(0, 0, 0.060), 0.050, o, 0.011)
	hd = V(0, -0.275, 1.225)
	sk = Skin([(0, -0.365, 1.215, 0.030, 0.030, 0.030), (0, -0.335, 1.222, 0.052, 0.048, 0.046), (0, -0.280, 1.230, 0.068, 0.066, 0.060), (0, -0.215, 1.230, 0.066, 0.064, 0.060), (0, -0.160, 1.220, 0.040, 0.036, 0.040)], fine=50)
	sk.lay(h, "shell_skin", wood, 14, 16, caps=True)
	# brows and cheeks of split board, and a crest laid back
	for sx in (-1, 1):
		slab(h, "wood_grey", [(sx * 0.030, -0.350, 1.262), (sx * 0.058, -0.290, 1.296), (sx * 0.060, -0.200, 1.292), (sx * 0.045, -0.105, 1.300)], (sx * 0.5, 0, 1), [0.030, 0.060, 0.056, 0.016], 0.018, 0.0, 1.15)
		slab(h, "driftwood", [(sx * 0.046, -0.335, 1.196), (sx * 0.066, -0.270, 1.182), (sx * 0.056, -0.190, 1.180)], (sx, 0, -0.3), [0.022, 0.046, 0.018], 0.016, 0.0)
		e, d = hd + V(sx * 0.063, -0.012, 0.006), V(sx, -0.30, 0.10)
		torus(h, "spirit_ring", 0.036, 0.011, e, rot=rot_to(d), seg=16, segr=6)
		torus(h, "brass", 0.045, 0.006, e - V(sx * 0.004, 0, 0), rot=rot_to(d), seg=16, segr=5)
		glow_eye(h, e, d, 0.031, "eye", None)
	for k in range(5):
		u = (k - 2) / 2
		q = hd + V(u * 0.026, 0.045, 0.052)
		feather(h, mats[k % 4], q, q + V(u * 0.035, 0.175 + 0.05 * (2 - abs(k - 2)), 0.010 + 0.016 * (k % 2)), 0.034, (0, 0, 1), 0.011)
	# the beak: brass above and below, dark and hooked at the tip
	tube(h, "brass", [hd + V(0, -0.070, 0.004), hd + V(0, -0.170, 0.006), hd + V(0, -0.255, -0.002), hd + V(0, -0.318, -0.022), hd + V(0, -0.340, -0.052)], [0.038, 0.030, 0.024, 0.016, 0.003], n=10)
	tube(h, "brass_dull", [hd + V(0, -0.070, -0.026), hd + V(0, -0.170, -0.026), hd + V(0, -0.265, -0.032), hd + V(0, -0.300, -0.038)], [0.026, 0.020, 0.013, 0.003], n=9)
	tube(h, "iron", [hd + V(0, -0.252, 0.002), hd + V(0, -0.318, -0.020), hd + V(0, -0.343, -0.056)], [0.0265, 0.018, 0.003], n=10)
	torus(h, "brass_old", 0.038, 0.008, hd + V(0, -0.082, -0.006), rot=(90, 0, 0), seg=16, segr=5)
	for sx in (-1, 1):
		sphere(h, "eye_dark", 0.0055, hd + V(sx * 0.026, -0.120, 0.016), seg=6, rings=4)
	chain(h, [hd + V(0.030, -0.060, -0.052), hd + V(0.032, -0.062, -0.120)], 0.012, 0.0035, "brass_old")
	kelp_ribbon(h, [hd + V(0.02, 0.05, 0.02), hd + V(0.06, 0.14, 0.00), hd + V(0.08, 0.22, -0.08), hd + V(0.07, 0.27, -0.18)], 0.060, lambda t: V(0.6, 0.3 * math.sin(t * 6), 1), 1.0)
	kelp_ribbon(b, [(0.03, 0.33, 0.730), (0.06, 0.42, 0.700), (0.05, 0.49, 0.610), (0.08, 0.53, 0.510)], 0.070, lambda t: V(1, 0.4 * math.sin(t * 5), 0.3), 2.0)
	kelp_ribbon(b, [(-0.05, 0.29, 0.725), (-0.10, 0.36, 0.670), (-0.10, 0.41, 0.570), (-0.14, 0.44, 0.480)], 0.060, lambda t: V(1, 0.4 * math.sin(t * 5 + 2), 0.3), 3.0)
	# legs of brass rod with a round joint in each, coming out of blocks of wood
	for sx, nm in ((-1, "leg_L"), (1, "leg_R")):
		part(nm, "root", (sx * 0.07, 0.04, 0.64))
		slab(nm, "wood_grey", [(sx * 0.072, 0.045, 0.700), (sx * 0.080, 0.040, 0.620), (sx * 0.078, 0.032, 0.540)], (sx, 0, 0), [0.110, 0.092, 0.050], 0.070, 0.02)
		tube(nm, "brass_dull", [(sx * 0.077, 0.032, 0.560), (sx * 0.076, 0.072, 0.345)], [0.021, 0.017], n=9)
		tube(nm, "brass_dull", [(sx * 0.076, 0.072, 0.330), (sx * 0.075, 0.030, 0.060)], [0.018, 0.016], n=9)
		lathe(nm, "brass", [(0.0, -0.026), (0.030, -0.026), (0.038, -0.016), (0.038, 0.016), (0.030, 0.026), (0.0, 0.026)], (sx * 0.076, 0.074, 0.338), n=16, rot=(0, 90, 0), smooth=False)
		sphere(nm, "iron", 0.014, (sx * 0.103, 0.074, 0.338), seg=8, rings=6)
		for z in (0.500, 0.105):
			torus(nm, "brass_old", 0.024, 0.007, (sx * 0.0755, 0.041 if z > 0.3 else 0.037, z), seg=12, segr=5)
		for a in (-0.60, 0, 0.60, math.pi):
			L = 0.150 if a != math.pi else 0.090
			o = V(math.sin(a), -math.cos(a), 0)
			q = V(sx * 0.075, 0.03, 0.040)
			tusk(nm, [q, q + o * L * 0.35 + V(0, 0, 0.018), q + o * L * 0.72 - V(0, 0, 0.014), q + o * L - V(0, 0, 0.038)], 0.0165, "brass_dull", "iron", 0.66, 7)
			sphere(nm, "brass", 0.0165, q + o * L * 0.42 + V(0, 0, 0.012), seg=7, rings=5)
	# the wings, half open: an arm of timber, a brass joint with a porthole in it, and the long boards spread from there
	for sx, wn in ((-1, "wing_L"), (1, "wing_R")):
		hg = V(sx * 0.118, -0.095, 0.850)
		jt = V(sx * 0.300, 0.020, 1.035)
		part(wn, "body", hg)
		slab(wn, "wood_grey", [hg, hg.lerp(jt, 0.5) + V(0, 0.010, 0.012), jt], (0, -1, 0.3), [0.092, 0.080, 0.066], 0.050, 0.03, 1.1)
		for t in (0.10, 0.80):
			q = hg.lerp(jt, t)
			torus(wn, "brass_dull", 0.050 - 0.008 * t, 0.012, q, rot=rot_to(jt - hg), seg=14, segr=5)
		o = V(sx * 0.40, -0.90, 0.20).normalized()
		lathe(wn, "brass", [(0.0, -0.030), (0.052, -0.030), (0.060, -0.018), (0.060, 0.020), (0.052, 0.030), (0.040, 0.030), (0.038, 0.018), (0.0, 0.018)], jt, n=22, rot=rot_to(o), smooth=False)
		sphere(wn, "white", 1.0, jt + o * 0.018, scale=(0.036, 0.036, 0.013), rot=rot_to(o), seg=16, rings=7, tint=0.75)
		sphere(wn, "spirit_ring", 1.0, jt + o * 0.026, scale=(0.019, 0.019, 0.010), rot=rot_to(o), seg=12, rings=6)
		sphere(wn, "brass", 1.0, jt + o * 0.033, scale=(0.009, 0.009, 0.006), rot=rot_to(o), seg=9, rings=5)
		for k in range(10):
			# from straight out to straight back and down
			t = k / 9
			a = math.radians(12 + 98 * t)
			L = 0.52 - 0.13 * t + 0.03 * (k % 2)
			d = V(sx * math.cos(a), math.sin(a), 0.20 - 0.52 * t)
			q = jt + V(sx * (0.030 - 0.10 * t), 0.030 + 0.02 * t, -0.012 - 0.055 * t)
			feather(wn, ("wood_grey", "driftwood", "wood_grey", "wood_teal" if k > 6 else "wood_grey")[k % 4], q, q + d.normalized() * L, 0.074, (0, -0.25, 1), 0.014)
			if k < 9:
				feather(wn, mats[(k + 1) % 4], q + V(0, 0, 0.018), q + d.normalized() * L * 0.46 + V(0, 0, 0.012), 0.066, (0, -0.25, 1), 0.012)
		for k in range(6):
			# and the ones that hang from the arm
			q = hg.lerp(jt, 0.08 + 0.15 * k) + V(0, 0.030, -0.012)
			feather(wn, mats[k % 4], q, q + V(sx * 0.055, 0.265 - 0.01 * k, -0.150), 0.070, (sx * 0.4, -0.2, 1), 0.013)
		q = jt + V(sx * 0.20, 0.16, -0.01)
		kelp_ribbon(wn, [q, q + V(sx * 0.02, 0.05, -0.09), q + V(sx * 0.05, 0.04, -0.19), q + V(sx * 0.03, 0.07, -0.30)], 0.056, lambda t, sx=sx: V(1, 0.5 * math.sin(t * 6 + sx), 0.2), 4.0 + sx)
	build_objects()
	idle = {"neck": lambda ph: (None, (S(ph, 7, 0.1), 0, S(ph, 16)), None), "body": lambda ph: ((0, 0, S(ph, 0.008)), None, None),
		"wing_L": lambda ph: (None, (S(ph, 3), 14 + 7 * S(ph), -10 + S(ph, 5)), None), "wing_R": lambda ph: (None, (S(ph, 3), -14 - 7 * S(ph), 10 - S(ph, 5)), None)}
	walk = {"neck": lambda ph: ((0, S(ph * 2, 0.02), 0), (S(ph * 2, 9), 0, 0), None),
		"body": lambda ph: ((0, 0, abs(S(ph, 0.02))), (S(ph * 2, 2), 0, 0), None),
		"wing_L": lambda ph: (None, (0, 20 + S(ph * 2, 5), -14), None), "wing_R": lambda ph: (None, (0, -20 - S(ph * 2, 5), 14), None)}
	walk.update(feet(["leg_L", "leg_R"], walk["body"], 45, 50))
	anims({"idle": (80, idle), "walk": (24, walk)}, n=14)
	export("wild_heron", ao_dist=0.14)


# ------------------------------------------------------------------ kelp eel
def kelpeel():
	"""after the board: night-blue on its back with the light running in it, sea-green and shining underneath, wound about with long blades of golden kelp"""
	reset(470)
	part("root")
	N, SEG = 6, 7
	def at(t):
		return V(math.sin(t * 5.6 + 0.4) * 0.19 * (0.45 + 0.55 * t), -0.52 + t * 1.10, 0.27 + math.sin(t * 4.2 + 0.6) * 0.07)
	def rad(t):
		return 0.098 * (0.80 + 0.35 * math.sin(min(1, t * 2.2) * math.pi * 0.5)) * (1 - t) ** 0.62 + 0.005
	deep, sea, shine, vein = (0.014, 0.075, 0.120), (0.045, 0.300, 0.310), (0.300, 0.800, 0.600), (0.480, 0.930, 0.760)
	def skin(q, a, t):
		"""a: round the body, 90 = the back"""
		up = math.sin(a)
		m = fbm(q, 6.0)
		c = mix(sea, deep, step(-0.05, 0.60, up + 0.45 * m))
		c = mix(c, shine, step(0.10, 0.85, -up + 0.35 * m))
		# light running along it in threads, and flecks of it on the back
		th = abs(noise.noise(V(math.cos(a) * 1.6 + 3, math.sin(a) * 1.6, t * 13.0)))
		c = mix(c, vein, (1.0 - step(0.0, 0.055, th)) * (0.85 if up < 0.5 else 0.45))
		return mix(c, (0.80, 0.98, 0.90), step(0.46, 0.56, noise.noise(q * 46.0)) * step(0.0, 0.5, up) * 0.8)
	prev, names = "root", []
	G = 16
	for i in range(N):
		t0, t1 = i / N, (i + 1) / N
		nm = "seg%d" % i if i else "body"
		part(nm, prev, at(t0))
		grid, cols = [], []
		for k in range(SEG + 2):
			# (every piece reaches a little way into the next, so that nothing gapes when it bends)
			t = min(1.0, t0 + (t1 - t0) * k / SEG)
			q, d = at(t), (at(min(1, t + 0.01)) - at(max(0, t - 0.01))).normalized()
			sd = d.cross(V(0, 0, 1)).normalized()
			u_ = sd.cross(d).normalized()
			r = rad(t) * (0.96 if k > SEG else 1.0) * (min(1.0, 0.45 + 0.25 * k) if i == 0 else 1.0)      # (the neck comes out of the head)
			row = [q + (sd * math.cos(g * math.tau / G) * 0.92 + u_ * math.sin(g * math.tau / G) * 1.06) * r for g in range(G)]
			grid.append(row)
			cols.append([skin(w, g * math.tau / G, t) for g, w in enumerate(row)])
		mid = at((t0 + t1) / 2)
		lay(nm, "spirit_skin", grid, cols, wrap=True, caps=True, out=lambda q, mid=mid, t0=t0, t1=t1: q - at(max(t0, min(t1, (q.y + 0.52) / 1.10))))
		# a low fin of light along the back
		slab(nm, "eel_glow", [at(t0 + (t1 - t0) * k / 5) + V(0, 0, rad(t0 + (t1 - t0) * k / 5) * 1.10) for k in range(6)], (1, 0, 0), [0.020, 0.030, 0.022, 0.030, 0.022, 0.020], 0.005, 0.0)
		prev = nm
		names.append(nm)
	# the head: a long snout with a smile in it, shining, and two lamps for eyes
	h = "body"
	hd = at(0) + V(0, -0.01, 0.004)
	sk = Skin([(hd.x - 0.006, hd.y - 0.236, hd.z - 0.034, 0.016, 0.012, 0.010), (hd.x - 0.004, hd.y - 0.205, hd.z - 0.026, 0.042, 0.024, 0.022), (hd.x, hd.y - 0.140, hd.z - 0.010, 0.066, 0.046, 0.034), (hd.x, hd.y - 0.065, hd.z + 0.006, 0.086, 0.070, 0.050), (hd.x, hd.y + 0.0, hd.z + 0.004, 0.090, 0.082, 0.064), (at(0.08).x, hd.y + 0.085, at(0.08).z, 0.086, 0.088, 0.080), (at(0.14).x, hd.y + 0.15, at(0.14).z, 0.074, 0.076, 0.070)], fine=60)
	sk.lay(h, "spirit_skin", lambda q, u, a, n: mix(mix(shine, deep, step(0.30, 0.95, n.z + 0.35 * fbm(q, 8.0)) * step(-0.235, -0.10, q.y - hd.y) * 0.9), vein, step(0.0, 0.05, 0.05 - abs(noise.noise(q * 17.0))) * 0.6), 18, 18, caps=True)
	jaw = [hd + V(x, y, z) for x, y, z in ((-0.074, -0.085, -0.020), (-0.056, -0.160, -0.030), (-0.026, -0.226, -0.042), (0.014, -0.226, -0.042), (0.050, -0.160, -0.030), (0.074, -0.085, -0.020))]
	tube(h, "eye_dark", jaw, [0.002, 0.0045, 0.005, 0.005, 0.0045, 0.002], n=5)
	for sx in (-1, 1):
		e = hd + V(sx * 0.068, -0.092, 0.030)
		d = V(sx, -0.45, 0.42).normalized()
		sphere(h, "eel_glow", 1.0, e, scale=(0.034, 0.034, 0.017), rot=rot_to(d), seg=14, rings=8)
		sphere(h, "eye", 1.0, e + d * 0.006, scale=(0.024, 0.024, 0.015), rot=rot_to(d), seg=12, rings=7)
		sphere(h, "eye_dark", 0.005, hd + V(sx * 0.016, -0.216, 0.0), seg=6, rings=4)
		tube(h, "eel_glow", bez(hd + V(sx * 0.05, -0.02, 0.062), hd + V(sx * 0.10, 0.02, 0.13), hd + V(sx * 0.09, 0.12, 0.17), 5), [0.007, 0.006, 0.004, 0.003, 0.002, 0.001], n=5)
	# the kelp: each blade starts at the body, swings out and streams away behind
	for i, (nm, t, sx, L, out, rise, w, sd) in enumerate((("body", 0.06, -1, 0.62, 0.20, 0.10, 0.105, 1.0), ("body", 0.12, 1, 0.70, 0.22, 0.03, 0.110, 2.0), ("seg1", 0.24, -1, 0.66, 0.19, 0.13, 0.115, 3.0), ("seg1", 0.30, 1, 0.55, 0.17, -0.05, 0.100, 4.0),
			("seg2", 0.40, 1, 0.62, 0.20, 0.15, 0.115, 5.0), ("seg2", 0.46, -1, 0.52, 0.19, -0.04, 0.100, 6.0), ("seg3", 0.56, -1, 0.56, 0.17, 0.12, 0.100, 7.0), ("seg3", 0.62, 1, 0.46, 0.15, 0.02, 0.090, 8.0), ("seg4", 0.76, 1, 0.42, 0.13, 0.09, 0.080, 9.0), ("seg4", 0.80, -1, 0.40, 0.12, -0.02, 0.075, 10.0))):
		q, d = at(t), (at(min(1, t + 0.05)) - at(t)).normalized()
		sd_ = d.cross(V(0, 0, 1)).normalized() * -sx
		r = rad(t)
		path = [q + sd_ * r * 0.7 + V(0, 0, r * 0.55)] + [q + sd_ * (r + out * math.sin(u * 2.7)) + d * L * u + V(0, 0, r * 0.4 + rise * math.sin(u * 2.4) + 0.035 * math.sin(u * 9 + i)) for u in (0.12, 0.30, 0.48, 0.66, 0.84, 1.0)]
		kelp_ribbon(nm, path, w * 1.28, lambda u, i=i, sd_=sd_: sd_ * math.cos(u * 3.4 + i * 0.5) * 0.8 + V(0, 0, 1) * (0.55 + 0.6 * math.sin(u * 3.4 + i)), sd)
	# and two short ones at the very end of the tail
	for sx in (-1, 1):
		q = at(0.985)
		kelp_ribbon("seg5", [q, q + V(sx * 0.04, 0.08, 0.05), q + V(sx * 0.10, 0.17, 0.05), q + V(sx * 0.08, 0.27, 0.10)], 0.060, lambda u, sx=sx: V(sx * 0.3, 0.2, 1), 11.0 + sx)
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
	"""a ghost of a fish, after the board: night in its flanks with an ember alight in the middle of it, sea-green in front and cream underneath, and two pale lamps for eyes"""
	reset(480)
	part("root")
	part("body", "root", (0, 0, 0.36))
	b = "body"
	c = V(0, 0, 0.36)
	bd = Dome(c, (0.265, 0.285, 0.265))
	green, night, violet, cream, amber = (0.120, 0.420, 0.430), (0.030, 0.070, 0.185), (0.150, 0.110, 0.260), (0.760, 0.800, 0.520), (0.900, 0.430, 0.130)
	heart = V(0.86, -0.02, -0.16).normalized()
	grid, cols = [], []
	for i in range(33):
		th = math.pi * max(0.012, min(0.988, i / 32))
		row, dy = [], []
		for j in range(48):
			ph = j * math.tau / 48
			d = V(math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th))
			row.append(c + V(d.x * 0.265, d.y * 0.285, d.z * 0.265))
			m = fbm(d, 2.4)
			far = (V(abs(d.x), d.y, d.z) - heart).length
			k = mix(green, (0.300, 0.640, 0.590), step(0.0, 0.35, noise.noise(d * 3.2 + V(5, 1, 2)) - 0.4 * d.z))
			k = mix(k, mix(night, violet, 0.5 + 1.4 * m), 1.0 - step(0.55, 1.02, far + 0.55 * m))
			k = mix(k, cream, step(0.25, 0.80, -d.z + 0.30 * m))
			# the glow round the ember, in curls
			curl_ = noise.noise(V(math.atan2(d.z - heart.z, d.y - heart.y) * 1.3 + far * 5.0, far * 6.0, 3 if d.x > 0 else 8))
			k = mix(k, amber, (1.0 - step(0.10, 0.62, far)) * step(-0.18, 0.20, curl_ + 0.55 * (0.42 - far)))
			dy.append(k)
		grid.append(row)
		cols.append(dy)
	lay(b, "spirit_skin", grid, cols, wrap=True, caps=True, out=lambda q: q - c)
	for sx in (-1, 1):
		h_ = V(sx * heart.x, heart.y, heart.z)
		g_ = bd.u(h_, 0.985)
		n_ = bd.n(g_)
		sphere(b, "flame", 1.0, g_, scale=(0.034, 0.034, 0.014), rot=rot_to(n_), seg=12, rings=6)
		t1 = V(0, 1, 0) - n_ * n_.y
		t1.normalize()
		t2 = n_.cross(t1)
		for k in range(7):
			# tongues of it, each curling over at the end
			a = k * math.tau / 7 + 0.2
			L = (0.36, 0.52, 0.30, 0.60, 0.40, 0.50, 0.34)[k]
			pts = []
			for m in range(8):
				t = m / 7
				w = a + 1.5 * t * t * (1 if k % 2 else -1)
				q = bd.u(h_ + (t1 * math.cos(w) + t2 * math.sin(w)) * L * t, 1.0)
				pts.append(q + bd.n(q) * 0.002)
			tube(b, "glass", pts, [0.013, 0.013, 0.012, 0.010, 0.008, 0.006, 0.004, 0.001], n=5)
		# stars in the dark of it
		kit.R.seed(3)
		for k in range(11):
			d = V(sx * rnd(0.55, 0.95), rnd(-0.25, 0.75), rnd(-0.10, 0.75))
			q = bd.u(d, 1.0)
			sphere(b, "flame", 1.0, q, scale=(rnd(0.004, 0.008),) * 2 + (0.003,), rot=rot_to(bd.n(q)), seg=6, rings=4)
	g = math.pi * (3 - math.sqrt(5))
	for i in range(46):
		z = 1 - (i + 0.5) / 46 * 2
		r_ = math.sqrt(1 - z * z)
		d = V(math.cos(g * i) * r_, math.sin(g * i) * r_, z)
		if d.y < -0.62 or (abs(d.x) > 0.55 and d.y < -0.2 and d.z > 0) or (V(abs(d.x), d.y, d.z) - heart).length < 0.34:
			continue
		q = bd.u(d, 0.975)
		n = (bd.n(q) + V(0, 0.18, 0)).normalized()
		torus(b, "spirit_fin", 0.027, 0.006, q + n * 0.008, rot=rot_to(n), seg=9, segr=4)
		tusk(b, [q, q + n * 0.040, q + n * 0.075, q + n * 0.108], 0.027, "spirit_deep", "spirit_fin", 0.55, 7)
	for sx in (-1, 1):
		d = V(sx * 0.62, -0.72, 0.34).normalized()
		e = bd.u(d, 0.97)
		torus(b, "spirit_ring", 0.064, 0.020, e + d * 0.014, rot=rot_to(d), seg=20, segr=8)
		torus(b, "brass", 0.052, 0.006, e + d * 0.028, rot=rot_to(d), seg=20, segr=5)
		sphere(b, "flame", 1.0, e + d * 0.014, scale=(0.054, 0.054, 0.026), rot=rot_to(d), seg=16, rings=9)
	mth = bd.u(V(0, -1, -0.02), 1.0)
	torus(b, "spirit_lip", 0.036, 0.021, mth + V(0, -0.008, 0), rot=(90, 0, 0), seg=16, segr=8)
	sphere(b, "eye_dark", 1.0, mth + V(0, -0.002, 0), scale=(0.030, 0.014, 0.030), seg=10, rings=6)
	def fan(p, a, d, up, L, w, n=5):
		a, d, up = V(a), V(d).normalized(), V(up)
		for k in range(n):
			u = (k / (n - 1) - 0.5) * 2
			e = a + d * L * (1 - 0.26 * (1 - abs(u))) + up * u * w
			leaf(p, "spirit_fin", [a.lerp(e, t) for t in (0, 0.35, 0.7, 1.0)], w * 0.66, up, 0.0, 1.0 + 0.10 * (k % 2))
			tube(p, "spirit_deep", [a, a.lerp(e, 0.55), a.lerp(e, 0.92)], [0.010, 0.006, 0.002], n=5)
	part("tail", "body", (0, 0.28, 0.36))
	tube("tail", "spirit_deep", [(0, 0.26, 0.36), (0, 0.32, 0.363), (0, 0.35, 0.366)], [0.046, 0.032, 0.026], n=9)
	fan("tail", (0, 0.32, 0.362), (0, 1, 0.05), (0, 0, 1), 0.235, 0.150, 7)
	fan(b, (0, 0.15, 0.60), (0, 0.8, 0.6), (0, 0.5, -0.5), 0.165, 0.055, 5)
	for sx, nm in ((-1, "fin_L"), (1, "fin_R")):
		q = bd.u(V(sx, 0.10, 0.20), 0.98)
		part(nm, "body", q)
		fan(nm, q, (sx * 0.75, 0.62, 0.05), (0, 0.15, 1), 0.155, 0.060, 5)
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
