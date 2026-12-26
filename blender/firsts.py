"""The creatures of the first nights, after their drawings in design/design_creatures.png: the Driftwood Crab, the Sea Urchin, the Bell Crab,
the Lantern Moth and the One-Clawed Wreck. Origin = between the feet on the ground, front (towards the camera when it walks at it) = -Y."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import kit
from critter import V, bez, rot_to, cracked, Dome, slab, leaf
from creatures import crab_walk_spec, feet, gaits
import skin
from skin import mix, step, fbm, curve, dye
from mathutils import Matrix, noise
from heroes import Blob, sleeve, laid
from pets import kelp_ribbon, coral_branch
from wreckage import *

kit.PAL["shell_red"] = ((0.46, 0.175, 0.075), 0.50, 0.0, None, 0, 0.0)


def claws_open(spec, claws, wide=24):
	"""these claws open sideways"""
	for act in spec.values():
		for cn, side in claws:
			if cn + "_f" in act[1]:
				act[1][cn + "_f"] = lambda ph, side=side: (None, (0, 0, -side * wide * max(0.0, math.sin(ph * 2 * math.tau))), None)
	return spec


# ------------------------------------------------------------------ driftwood crab
def crab():
	"""a crab that has made itself a roof out of a wreck: old planks lashed down one over another, two broken posts, barnacles, weed, and one eye under the brow"""
	reset(300)
	kit.R.seed(300)
	part("root")
	part("body", "root", (0, 0, 0.60))
	b = "body"
	dye(sphere(b, "crust_skin", 1.0, (0, 0.0, 0.58), scale=(0.50, 0.44, 0.27), seg=18, rings=10), (0.055, 0.028, 0.022))
	cracked(b, Dome((0, -0.01, 0.56), (0.545, 0.485, 0.30)), 17, [("shell_red", 3), ("shell_teal", 1)], thick=0.07, gap=0.012, sub=2, keep=lambda d: -0.85 < d.z < 0.42, rough=0.020)
	# the roof, from the back forward, each plank over the last
	roof = [((-0.50, 0.50, 0.66), (0.54, 0.47, 0.70), (0, 0.85, 0.60), 0.25, 0.0), ((-0.66, 0.30, 0.88), (0.64, 0.32, 0.86), (0, 0.45, 1), 0.27, 0.32), ((-0.60, 0.07, 1.00), (0.74, 0.12, 0.95), (0, 0.10, 1), 0.26, 0.0),
		((-0.76, -0.10, 0.93), (0.66, -0.16, 1.07), (0, -0.12, 1), 0.25, 0.34), ((-0.70, -0.28, 0.82), (0.74, -0.36, 1.06), (0, -0.50, 1), 0.23, 0.12)]
	for k, (a, c, up, w, tl) in enumerate(roof):
		plank(b, a, c, up, w, 0.105, k + 3, tl, 0.030, 0.08)
	plank(b, (-0.80, -0.40, 0.70), (0.10, -0.52, 0.93), (0, -0.75, 1), 0.20, 0.095, 21, 0.42, 0.015, 0.06)
	plank(b, (-0.16, -0.50, 0.925), (0.80, -0.38, 1.055), (0, -0.62, 1), 0.215, 0.125, 22, 0.0, 0.02, 0.07)
	plank(b, (0.40, -0.46, 0.62), (0.70, 0.06, 0.70), (0.9, -0.5, 0.30), 0.19, 0.075, 23, 0.0, 0.02, 0.05)
	plank(b, (-0.44, -0.44, 0.56), (-0.70, 0.08, 0.66), (-0.9, -0.5, 0.35), 0.18, 0.075, 24, 0.36, 0.02, 0.05)
	plank(b, (0.18, 0.40, 1.02), (0.44, -0.24, 1.15), (0.25, 0.1, 1), 0.16, 0.090, 25, 0.0, 0.0, 0.05)
	# two posts of the wreck
	for a, d, L, w, sd in (((0.20, 0.06, 1.00), (0.42, 0.12, 1), 0.66, 0.15, 31), ((0.42, 0.10, 0.98), (0.66, 0.10, 1), 0.50, 0.12, 32), ((-0.10, 0.26, 0.98), (-0.12, 0.40, 1), 0.34, 0.10, 33)):
		a, d = V(a), V(d).normalized()
		plank(b, a - d * 0.12, a + d * L, (0.2, -1, 0.1), w, w * 0.78, sd, 0.10 if sd == 31 else 0.0, 0.0, 0.10, nl=6)
	def top(x, y):
		return V(-0.30 + x, -0.02 + y, 1.045 - 0.10 * abs(x) - 0.12 * y * y), V(x * 1.4, y * 1.2, 1)
	barnacles(b, top, [(0.0, 0.0, 0.150), (-0.21, 0.07, 0.125), (0.13, 0.20, 0.120), (-0.08, 0.24, 0.090), (-0.17, -0.14, 0.082), (0.05, -0.17, 0.064), (0.21, 0.05, 0.062), (-0.32, -0.04, 0.060)], 5)
	barnacles(b, lambda x, y: (V(0.62 + x * 0.3, 0.18 + y, 0.90 + x), V(1, 0.2, 0.5)), [(0.0, 0.0, 0.085), (0.05, 0.13, 0.062)], 15)
	# rope over it all, and round under the eye
	laid(b, [(-0.52, -0.42, 0.72), (-0.44, -0.36, 0.95), (-0.24, -0.20, 1.12), (0.02, 0.06, 1.13), (0.24, 0.28, 1.06), (0.36, 0.44, 0.80)], 0.030, ROPE, 30, 0.15, 10)
	laid(b, [(-0.30, -0.52, 0.62), (-0.36, -0.52, 0.82), (-0.30, -0.42, 1.01), (-0.02, -0.26, 1.13), (0.34, -0.02, 1.12), (0.58, 0.20, 0.99), (0.62, 0.34, 0.76)], 0.030, ROPE, 34, 0.15, 10)
	laid(b, [(math.cos(a) * 0.575, 0.0 + math.sin(a) * 0.530, 0.565 + 0.025 * math.sin(a * 3)) for a in [i / 24 * math.tau for i in range(25)]], 0.031, ROPE, 60, 0.15, 9)
	orb(b, (0.06, -0.50, 0.735), 0.155, (0.03, -1, 0.42), rusted(4.0, 5.0), 1.0)
	for k, (x, y, z, sx, L) in enumerate(((-0.72, -0.24, 0.86, -1, 0.52), (-0.70, -0.06, 0.92, -1, 0.60), (-0.66, 0.12, 0.90, -1, 0.46), (0.66, 0.22, 0.90, 1, 0.42), (0.10, 0.52, 0.78, 0, 0.42))):
		o = V(sx, 0.25 if sx else 1.0, 0).normalized()
		q = V(x, y, z)
		kelp_ribbon(b, [q - o * 0.05, q + o * 0.13 + V(0, 0, 0.03), q + o * 0.24 - V(0, 0, L * 0.40), q + o * 0.21 - V(0, 0, L * 0.82), q + o * 0.30 - V(0, 0, L)], 0.135, lambda t, o=o: V(-o.y, o.x, 0.15), k * 1.7)
	legs = []
	for side in (-1, 1):
		for i, (ang, reach, r) in enumerate(((-10, 0.64, 0.098), (22, 0.68, 0.094), (52, 0.64, 0.086))):
			nm = "leg_%s%d" % ("L" if side < 0 else "R", i)
			out = scuttler(nm, "body", (side * 0.40, -0.12 + i * 0.18, 0.50), side, ang, reach, r, 0.20, rusted(6.0 + i + side, 5.5), i + side)
			legs.append((nm, side, out))
	claws = []
	for side in (-1, 1):
		cn = "claw_" + ("L" if side < 0 else "R")
		nipper(cn, "body", (side * 0.32, -0.36, 0.48), (side * 0.44, -0.66, 0.34), side, 0.46, rusted(11.0 + side, 4.5), yaw=side * -8, tilt=10, seed=side)
		claws.append((cn, side))
	build_objects()
	anims(claws_open(crab_walk_spec("crab", legs, claws, step=18, lift=20), claws), n=16)
	export("crab", ao_dist=0.35)


# ------------------------------------------------------------------ sea urchin
def urchin():
	"""a ball of cracked plates, teal over rust, bristling with banded horns; one huge eye, the rope and ring it once hung from"""
	reset(310)
	kit.R.seed(310)
	part("root")
	part("body", "root", (0, 0, 0.70))
	b = "body"
	c = V(0, 0, 0.70)
	look = V(0.0, -1, 0.38).normalized()
	dye(sphere(b, "crust_skin", 0.455, c, seg=24, rings=14), (0.040, 0.030, 0.028))
	ball = Blob(c, [(c, (0.505, 0.505, 0.480))])
	cracked(b, Dome(c, (0.505, 0.505, 0.480)), 26, [("shell_teal", 2.6), ("shell_red", 1.4)], thick=0.10, gap=0.013, sub=3, rough=0.028, keep=lambda d: d.dot(look) < 0.88)
	orb(b, c + look * 0.350, 0.205, look, greened(3.0, 4.2), 2.0, True, "shell_teal")
	# thick plates standing out over the brow and under the eye
	side = look.cross(V(0, 0, 1)).normalized()
	up = side.cross(look)
	for k, (a, tip_, w, h) in enumerate(((58, 0.70, 0.34, 0.20), (96, 0.66, 0.36, 0.24), (138, 0.70, 0.34, 0.20), (-52, 0.74, 0.30, 0.15), (-128, 0.74, 0.32, 0.16))):
		a = math.radians(a)
		o = side * math.cos(a) + up * math.sin(a)
		t1 = side * -math.sin(a) + up * math.cos(a)
		pt = greened(8.0 + k, 5.0) if k in (0, 1, 3) else rusted(8.0 + k, 5.0)
		# from the eye outwards, one edge standing up over it like a slate
		m = 9
		rows, cs = [], []
		jag = [rnd(-0.035, 0.035) for _ in range(m)]
		for i, (far, lift) in enumerate(((0.40, 0.020), (0.41, 0.085), (0.50, 0.082), (0.70, 0.062), (0.92, 0.040), (1.0, 0.018), (0.98, -0.02))):
			row, dy = [], []
			for j in range(m):
				u = j / (m - 1) * 2 - 1
				f = tip_ - 0.06 + (far - 0.40) * (h / 0.30) * 1.25
				d = (look * (1.0 - 0.52 * f) + o * (f * (1 - 0.10 * u * u) + (jag[j] if i > 3 else jag[-j - 1] * 0.5)) + t1 * u * w * (1.0 - 0.18 * (far - 0.4))).normalized()
				row.append(ball.at(d, lift * (1 - 0.45 * abs(u) ** 3)))
				dy.append(mix(pt(row[-1]), WORN, (0.1, 0.75, 0.15, 0.0, 0.10, 0.6, 0.2)[i] + (0.4 if abs(u) == 1 else 0)))
			rows.append(row)
			cs.append(dy)
		skin.lay(b, "shell_teal" if k in (0, 1, 3) else "shell_red", rows, cs, out=lambda v: v - c)
	n_ = 42
	g = math.pi * (3 - math.sqrt(5))
	for i in range(n_):
		zz = 1 - (i + 0.5) / n_ * 1.80
		rr = math.sqrt(max(0, 1 - zz * zz))
		d = V(math.cos(g * i) * rr, math.sin(g * i) * rr, zz).normalized()
		if d.dot(look) > 0.76:
			continue
		L = rnd(0.28, 0.44) * (0.72 if d.z < -0.3 else 1.0) * (0.8 if d.dot(look) > 0.55 else 1.0)
		q = ball.at(d, -0.03)
		bend = V(rnd(-1, 1), rnd(-1, 1), 0.4) * 0.03
		if i == 9:                                          # one of them is a post it picked up
			plank(b, q, q + (d + V(0.1, 0, 0.3)).normalized() * 0.44, d.cross(V(0, 0, 1)), 0.12, 0.095, 41, 0.0, 0.0, 0.08, nl=5)
			continue
		talon(b, [q, q + d * L * 0.5 + bend, q + d * (L + 0.03)], rnd(0.074, 0.100), rusted(i * 1.3, 5.0), 9, i, rnd(0.24, 0.50), m=8)
	def crown(x, y):
		d = V(-0.42 + x, -0.22 + y, 0.86).normalized()
		return ball.at(d, -0.008), d
	barnacles(b, crown, [(0.0, 0.10, 0.118), (-0.26, 0.10, 0.100), (0.10, 0.34, 0.086), (-0.18, 0.34, 0.074), (-0.40, -0.06, 0.060)], 7)
	laid(b, [ball.at(V(math.cos(a), math.sin(a) * 0.95 + 0.05, 0.62 - 0.62 * math.sin(a) + 0.05 * math.sin(a * 5)), 0.048) for a in [i / 30 * math.tau for i in range(31)]], 0.034, ROPE, 74, 0.16, 10)
	q = ball.at(V(0.46, -0.05, 0.88), 0.02)
	o = V(0.40, -0.05, 0.90).normalized()
	iron = rusted(20.0, 7.0)
	hoop(b, "shell_red", [q + o * (0.155 + 0.115 * math.cos(a)) + V(0.75, -0.45, -0.35).normalized() * 0.115 * math.sin(a) for a in [i / 24 * math.tau for i in range(24)]], 0.034, iron, 9)
	sleeve(b, "crust_skin", [q - o * 0.05, q + o * 0.02, q + o * 0.055], [0.070, 0.066, 0.040], lambda v, n, t: iron(v), 12, up=(0, 1, 0))
	# a scrap of rusted plate with a hole in it
	d = V(-0.62, -0.72, 0.22).normalized()
	q, t1 = ball.at(d, 0.050), d.cross(V(0, 0, 1)).normalized()
	t2 = t1.cross(d)
	out_ = [(-0.07, 0.17), (0.03, 0.19), (0.12, 0.13), (0.09, 0.04), (0.13, -0.06), (0.10, -0.19), (0.05, -0.13), (0.0, -0.21), (-0.05, -0.15), (-0.11, -0.19), (-0.10, -0.03), (-0.13, 0.07)]
	hole = [(0.0 + 0.040 * math.cos(math.radians(105 - 30 * i)), 0.05 + 0.040 * math.sin(math.radians(105 - 30 * i))) for i in range(12)]
	sc = tones((0.30, 0.080, 0.045), (0.58, 0.170, 0.080), (0.74, 0.300, 0.130), 31.0, 6.0)
	for h, sg in ((0.016, 1), (-0.016, -1)):
		rows = [[q + t1 * (x + (hx - x) * t) + t2 * (y + (hy - y) * t) + d * (h - 0.5 * (x * x + y * y)) for (x, y), (hx, hy) in zip(out_, hole)] for t in (0.0, 0.12, 0.6, 1.0)]
		skin.lay(b, "shell_red", rows, [[mix(sc(v), WORN, 0.6 if i == 0 else 0.0) for v in row] for i, row in enumerate(rows)], wrap=True, out=lambda v: d * sg)
	for edge in (out_, hole):
		rows = [[q + t1 * x + t2 * y + d * (h - 0.5 * (x * x + y * y)) for x, y in edge] for h in (0.016, -0.016)]
		skin.lay(b, "shell_red", rows, [[WORN] * 12 for _ in rows], wrap=True, smooth=False, out=(lambda v: v - q) if edge is out_ else (lambda v: q + t2 * 0.05 - v))
	for k, (x, y, z, L) in enumerate(((-0.46, -0.26, 0.22, 0.56), (-0.50, -0.12, 0.16, 0.46), (0.48, -0.16, 0.20, 0.44), (0.08, 0.50, 0.22, 0.46), (-0.38, 0.34, 0.24, 0.40))):
		q, o = c + V(x, y, z), V(x, y, 0).normalized()
		kelp_ribbon(b, [q - o * 0.06, q + o * 0.10 + V(0, 0, 0.02), q + o * 0.20 - V(0, 0, L * 0.45), q + o * 0.18 - V(0, 0, L * 0.85), q + o * 0.26 - V(0, 0, L)], 0.125, lambda t, o=o: V(-o.y, o.x, 0.15), k * 2.3)
	legs = []
	for k in range(6):
		a = k * math.pi / 3 + 0.3
		nm = "foot%d" % k
		hp = V(math.cos(a) * 0.27, math.sin(a) * 0.27, 0.32)
		part(nm, "body", hp)
		talon(nm, bez(hp + V(0, 0, 0.03), hp + V(math.cos(a) * 0.17, math.sin(a) * 0.17, -0.05), V(math.cos(a) * 0.40, math.sin(a) * 0.40, 0.0), 4), 0.092, rusted(k * 2.0, 5.0), 10, k, 0.36, m=10)
		legs.append(nm)
	build_objects()
	walk = {"body": lambda ph: ((0, 0, abs(S(ph * 2, 0.06))), (S(ph * 2, 7), S(ph, 5), S(ph, 6)), None)}
	idle = {"body": lambda ph: ((0, 0, S(ph, 0.02)), (S(ph, 2), 0, S(ph, 5)), None)}
	roll = {"body": lambda ph: ((0, 0, 0.02), (360 * ph, 0, 0), None)}
	for nm in legs:
		roll[nm] = lambda ph: (None, None, (0.6, 0.6, 0.6))
	idle.update(feet(legs, idle["body"]))
	anims({**{k: (16, w) for k, w in gaits("urchin", legs, walk, walk["body"], 34, 30).items()}, "idle": (40, idle), "roll": (14, roll)}, n=16)
	export("urchin", ao_dist=0.3)


# ------------------------------------------------------------------ armoured bell crab
def bellcrab():
	"""a stout crab under a ship's bell gone green: the bell tipped back so that its mouth gapes over the crab's face, the clapper swinging in it"""
	reset(320)
	kit.R.seed(320)
	part("root")
	part("body", "root", (0, 0, 0.5))
	C0 = V(0, 0.32, 0.72)
	part("bell", "body", C0)
	bl, b = "bell", "body"
	X = Matrix.Translation(C0) @ Euler((math.radians(-50), 0, 0)).to_matrix().to_4x4()
	ax = (X @ V(0, 0, 1) - X @ V(0, 0, 0)).normalized()
	SHAPE = curve([(0.815, 0.0), (0.770, 0.075), (0.690, 0.170), (0.610, 0.330), (0.555, 0.520), (0.500, 0.680), (0.400, 0.810), (0.260, 0.880), (0.180, 0.900)], 40)
	def rad(z):
		for (r0, z0), (r1, z1) in zip(SHAPE, SHAPE[1:]):
			if z0 <= z <= z1:
				return r0 + (r1 - r0) * (z - z0) / max(1e-6, z1 - z0)
		return SHAPE[-1][0] if z > 0.5 else SHAPE[0][0]
	def on(a, z, lift=0.0):
		"""the outside of the bell, a round it and z up it"""
		r = rad(z) + lift
		return X @ V(math.cos(a) * r, math.sin(a) * r, z)
	def flake(a, z):
		"""old bronze standing proud of the green where the green has not eaten it yet"""
		m = noise.noise(V(math.cos(a) * 1.7, math.sin(a) * 1.7, z * 2.8)) + 0.45 * noise.noise(V(math.cos(a) * 4.2, math.sin(a) * 4.2, z * 7.0)) + 0.16 * step(0.35, 0.85, z)
		return step(0.27, 0.30, m), m
	green, brown = greened(3.0, 3.4), tones((0.230, 0.095, 0.045), (0.420, 0.185, 0.080), (0.560, 0.300, 0.140), 9.0, 5.0)
	NA, ring_z = 88, [q[1] for q in SHAPE]
	rows = [[on(m * math.tau / NA, z, 0.016 * flake(m * math.tau / NA, z)[0] + 0.004 * noise.noise(V(m * 0.4, z * 9, 0))) for m in range(NA)] for z in ring_z]
	cs = []
	for z, row in zip(ring_z, rows):
		dy = []
		for m, q in enumerate(row):
			k, v = flake(m * math.tau / NA, z)
			dy.append(mix(mix(green(q), brown(q), k), WORN, 0.75 * math.exp(-((v - 0.285) / 0.030) ** 2)))
		cs.append(dy)
	skin.lay(bl, "shell_teal", rows, cs, wrap=True, out=lambda q: (q - C0) - ax * (q - C0).dot(ax))
	# inside it: old gold, dark towards the crown
	IN = [(0.735, 0.010), (0.650, 0.120), (0.580, 0.300), (0.520, 0.500), (0.440, 0.680), (0.260, 0.800), (0.01, 0.835)]
	rows = [[X @ V(math.cos(a) * r * (1 + 0.012 * math.sin(a * 18)), math.sin(a) * r * (1 + 0.012 * math.sin(a * 18)), z) for a in [m * math.tau / 40 for m in range(40)]] for r, z in IN]
	skin.lay(bl, "bell_in", rows, [[mix((0.950, 0.560, 0.170), (0.420, 0.200, 0.060), z / 0.80 + 0.35 * noise.noise(q * 5)) for q in row] for (r, z), row in zip(IN, rows)], wrap=True, out=lambda q: X @ V(0, 0, 0.35) - q)
	lip = [(0.735, 0.012), (0.742, -0.050), (0.790, -0.072), (0.858, -0.066), (0.890, -0.030), (0.884, 0.020), (0.838, 0.050), (0.795, 0.052)]
	rows = [[X @ V(math.cos(a) * (r - nick(a)), math.sin(a) * (r - nick(a)), z) for a in [m * math.tau / 60 for m in range(60)]] for nick in [lambda a: 0.020 * max(0.0, noise.noise(V(math.cos(a) * 4, math.sin(a) * 4, 3)) - 0.15) / 0.3] for r, z in lip]
	skin.lay(bl, "shell_tip", rows, [[mix(mix((0.420, 0.250, 0.110), (0.640, 0.430, 0.200), 0.5 + noise.noise(q * 9)), TEAL, 0.65 * step(0.05, 0.25, noise.noise(q * 6 + V(4, 0, 0)))) for q in row] for row in rows], wrap=True, out=lambda q: q - X @ (lambda v: V(v.x, v.y, 0).normalized() * 0.81)(X.inverted() @ q))
	for i in range(18):
		a = (i + 0.5) / 18 * math.tau
		sphere(bl, "brass_old", 0.0230, X @ V(math.cos(a) * 0.888, math.sin(a) * 0.888, -0.005), seg=8, rings=6)
	for z, r_ in ((0.600, 0.0170), (0.635, 0.0120), (0.845, 0.0200)):
		tube(bl, "brass_old", [on(m / 40 * math.tau, z, 0.010) for m in range(41)], r_, n=6)
	# the wave of the islands in relief, three times round it
	for k in range(3):
		a0 = -math.pi / 2 + 0.10 + k * math.tau / 3
		for off, w in ((0.0, 0.0170), (0.052, 0.0095)):
			cl = [(0.13 + (0.150 - off * 0.8 - 0.0145 * i) * math.cos(math.radians(152 - 38 * i)), 0.345 + (0.150 - off * 0.8 - 0.0145 * i) * math.sin(math.radians(152 - 38 * i))) for i in range(9)]
			path = curve([(-0.62, 0.145 + off), (-0.36, 0.150 + off), (-0.14, 0.215 + off * 0.9)] + cl, 34)
			tube(bl, "brass_old", [on(a0 + x / 0.66, max(0.09, z), 0.014) for x, z in path], [w * (0.45 + 0.75 * math.sin(math.pi * min(1, 0.10 + i / 34 * 0.82))) for i in range(35)], n=6)
	# crown, ring and what is left of its chain
	bm = lathe(bl, "brass_old", [(0.190, 0.880), (0.235, 0.890), (0.240, 0.935), (0.205, 0.950), (0.170, 0.955), (0.165, 0.995), (0.200, 1.005), (0.205, 1.040), (0.170, 1.060), (0.100, 1.075), (0.085, 1.110), (0.0, 1.120)], (0, 0, 0), n=26)
	bmesh.ops.transform(bm, matrix=X, verts=bm.verts)
	rq = X @ V(0, 0, 1.265)
	bronze = tones((0.200, 0.115, 0.050), (0.420, 0.270, 0.125), (0.640, 0.450, 0.220), 13.0, 8.0)
	hoop(bl, "brass_old", [rq + ax * math.sin(a) * 0.175 + V(1, 0, 0) * math.cos(a) * 0.175 for a in [i / 26 * math.tau for i in range(26)]], 0.052, bronze, 10)
	path = [V(*q) for q in curve([tuple(q) for q in (rq + V(-0.17, -0.02, 0.02), on(math.pi * 1.06, 0.80, 0.09), on(math.pi * 1.10, 0.52, 0.08), on(math.pi * 1.13, 0.24, 0.09), on(math.pi * 1.15, 0.02, 0.12) - V(0.05, 0, 0.06))], 7)]
	for i in range(7):
		q0, q1 = path[i], path[i + 1]
		f = (q1 - q0).normalized()
		out = ((q0 + q1) / 2 - C0)
		out = (out - ax * out.dot(ax)).normalized()
		s_ = (f.cross(out)).normalized() if i % 2 else (out - f * out.dot(f)).normalized()
		L = (q1 - q0).length * 0.76
		m = (q0 + q1) / 2
		link = [m + f * math.copysign(abs(math.sin(a)) ** 0.8, math.sin(a)) * L + s_ * math.copysign(abs(math.cos(a)) ** 0.8, math.cos(a)) * L * 0.60 for a in [j / 18 * math.tau for j in range(18)]]
		hoop(bl, "brass_old", link, L * 0.205, bronze, 8)
	at = lambda a0, z0: (lambda x, y: (on(a0 + x / rad(z0), z0 + y, 0.004), (on(a0 + x / rad(z0), z0 + y, 0.1) - on(a0 + x / rad(z0), z0 + y))))
	barnacles(bl, at(-math.pi * 0.10, 0.24), [(0.0, 0.0, 0.105), (0.18, 0.04, 0.088), (0.08, 0.16, 0.078), (-0.14, 0.10, 0.062), (0.24, 0.18, 0.055), (-0.06, -0.11, 0.050)], 3)
	barnacles(bl, at(-math.pi * 0.78, 0.17), [(0.0, 0.0, 0.082), (0.13, 0.06, 0.070), (-0.11, 0.08, 0.062), (0.04, 0.16, 0.050), (0.23, -0.02, 0.048)], 13)
	barnacles(bl, at(math.pi * 0.42, 0.42), [(0.0, 0.0, 0.095), (0.16, 0.05, 0.075), (-0.12, 0.10, 0.066)], 23)
	for a, z, d, s_, sd in ((-math.pi * 0.16, 0.70, (0.35, -0.1, 0.9), 0.40, 4), (math.pi * 0.98, 0.52, (-0.8, 0.0, 0.55), 0.42, 9), (math.pi * 0.62, 0.62, (-0.1, 0.55, 0.8), 0.32, 15)):
		coral_branch(bl, on(a, z), d, s_, sd)
	for k, (a, z, L) in enumerate(((math.pi * 1.12, 0.30, 0.62), (math.pi * 1.20, 0.10, 0.52), (math.pi * 0.86, 0.12, 0.50), (-math.pi * 0.02, 0.06, 0.46))):
		q = on(a, z, 0.02)
		o = V(q.x - C0.x, (q.y - C0.y) * 0.4, 0).normalized()
		L = min(L, q.z * 0.92)
		kelp_ribbon(bl, [q - o * 0.03 + V(0, 0, 0.03), q + o * 0.09 - V(0, 0, 0.03), q + o * 0.14 - V(0, 0, L * 0.45), q + o * 0.11 - V(0, 0, L * 0.8), q + o * 0.17 - V(0, 0, L)], 0.150, lambda t, o=o: V(-o.y, o.x, 0.15), k * 1.9)
	# the clapper, on two links from the roof of the bell
	hang = V(0, -0.02, 1.275)
	for k in range(2):
		torus(bl, "brass_old", 0.052, 0.0150, hang - V(0, 0, 0.055 + 0.078 * k), rot=(90, 0, 90 * k), seg=14, segr=7)
	bq = hang - V(0, 0, 0.345)
	lathe(bl, "brass", [(0.0, 0.150), (0.026, 0.148), (0.030, 0.128), (0.066, 0.112), (0.108, 0.070), (0.126, 0.018), (0.138, 0.012), (0.138, -0.014), (0.126, -0.020), (0.106, -0.074), (0.062, -0.116), (0.0, -0.134)], bq, n=26)
	for k in range(10):
		a = k * math.tau / 10
		tube(bl, "brass_old", [bq + V(math.cos(a + u * 0.30) * r, math.sin(a + u * 0.30) * r, z) for u, r, z in ((-0.5, 0.112, 0.068), (0.4, 0.099, 0.082), (0.6, 0.084, 0.099), (-0.1, 0.080, 0.104))], 0.0050, n=5)
	# ---- the crab
	dye(sphere(b, "crust_skin", 1.0, (0, -0.08, 0.43), scale=(0.45, 0.40, 0.20), seg=18, rings=10), (0.070, 0.034, 0.026))
	cracked(b, Dome((0, -0.10, 0.40), (0.485, 0.425, 0.25)), 15, [("shell_red", 4), ("shell_teal", 0.6)], thick=0.06, gap=0.011, sub=2, rough=0.016, keep=lambda d: d.z < 0.25)
	# its own shell: slates lapping backwards
	for i in range(4):
		z0, y0 = 0.555 + 0.030 * i, -0.47 + 0.115 * i
		pt = greened(5.0 + i, 5.0) if i % 2 else rusted(5.0 + i, 5.0)
		rows, cs = [], []
		for t, dz in ((0.0, -0.030), (0.03, 0.030), (0.10, 0.044), (0.55, 0.052), (1.0, 0.030)):
			row = [V(math.sin(u * 1.35) * (0.47 - 0.02 * i), y0 + 0.21 * t + 0.10 * u * u + 0.014 * math.sin(u * 17 + i) * (1 - t), z0 + dz - 0.20 * abs(u) ** 2.4) for u in [j / 9 - 1 for j in range(19)]]
			rows.append(row)
			cs.append([mix(pt(q), WORN, 0.8 if t == 0.03 else 0.0) for q in row])
		skin.lay(b, "shell_teal" if i % 2 else "shell_red", rows, cs, out=lambda q: V(0, -0.35, 1))
	for i in range(5):
		x = (i - 2) * 0.078
		plate(b, [(x, -0.485 + 0.10 * abs(x), 0.455), (x * 0.96, -0.520 + 0.10 * abs(x), 0.385), (x * 0.86, -0.500 + 0.10 * abs(x), 0.315)], [(0.041, 0.028), (0.040, 0.030), (0.030, 0.024)], tones(HONEY, BONE, (0.86, 0.72, 0.52), i, 9.0), 10, WORN, 0.8, (0, 1), rows=4, mat="shell_tip")
	for sx in (-1, 1):
		plate(b, [(sx * 0.150, -0.440, 0.560), (sx * 0.185, -0.520, 0.640), (sx * 0.205, -0.560, 0.715)], [0.054, 0.044, 0.050], rusted(17.0 + sx, 6.0), 12, rows=4)
		eq = V(sx * 0.212, -0.580, 0.775)
		sphere(b, "eye", 0.090, eq, seg=20, rings=14)
		lk = V(sx * 0.10, -1, 0.40).normalized()
		sphere(b, "eye_dark", 1.0, eq + lk * 0.068, scale=(0.044, 0.050, 0.028), rot=rot_to(lk), seg=14, rings=8)
		g_ = (lk + V(0.30, 0, 0.42)).normalized()
		sphere(b, "white", 1.0, eq + g_ * 0.089, scale=(0.015, 0.019, 0.004), rot=rot_to(g_), seg=9, rings=5)
		lidp = rusted(27.0 + sx, 6.0)
		rows = [[eq + (V(math.cos(a), 0, math.sin(a)) * math.cos(e) - lk * math.sin(e)).normalized() * r for a in [math.radians(6 + 168 * j / 10) for j in range(11)]] for e, r in ((-0.42, 0.100), (-0.40, 0.112), (0.0, 0.114), (0.6, 0.104), (1.2, 0.094))]
		skin.lay(b, "shell_red", rows, [[mix(lidp(q), WORN, 0.6 if i == 1 else 0) for q in row] for i, row in enumerate(rows)], out=lambda q, eq=eq: q - eq)
	legs = []
	for side in (-1, 1):
		for i, (ang, reach, r) in enumerate(((-8, 0.72, 0.102), (24, 0.72, 0.098), (54, 0.66, 0.092))):
			nm = "leg_%s%d" % ("L" if side < 0 else "R", i)
			out = scuttler(nm, "body", (side * 0.36, -0.12 + i * 0.14, 0.38), side, ang, reach, r, 0.19, rusted(30.0 + i + side, 5.5), i + side)
			legs.append((nm, side, out))
	claws = []
	for side in (-1, 1):
		cn = "claw_" + ("L" if side < 0 else "R")
		nipper(cn, "body", (side * 0.33, -0.38, 0.40), (side * 0.52, -0.70, 0.31), side, 0.56, rusted(40.0 + side, 4.0), yaw=side * -16, tilt=8, seed=side + 5, m=18)
		claws.append((cn, side))
	build_objects()
	k4 = lambda ph: min(1.0, ph * 5)
	# the bell comes down over it and sits flat on the ground
	hide = {"bell": lambda ph: ((0, -0.54 * k4(ph), -0.46 * k4(ph)), (50 * k4(ph) + S(ph * 3, 1.5), 0, 0), None)}
	for ln, side, out in legs:
		hide[ln] = lambda ph: ((0, 0, 0.12 * k4(ph)), None, (1 - 0.6 * k4(ph),) * 3)
	for cn, side in claws:
		hide[cn] = lambda ph: ((0, 0.30 * k4(ph), 0.05), None, (1 - 0.6 * k4(ph),) * 3)
	hide["body"] = lambda ph: ((0, 0.14 * k4(ph), -0.20 * k4(ph)), None, None)
	anims(claws_open(crab_walk_spec("bellcrab", legs, claws, bob=0.03, step=16, lift=18, extra={"hide": (24, hide)}), claws), n=16)
	export("bellcrab", ao_dist=0.4)


# ------------------------------------------------------------------ lantern moth
def moth():
	"""sailcloth wings on bronze-bound bones, painted with the old wave; an amber heart in a cage, the mask of a silver bird, long ghostly tails, and lanterns at every wingtip"""
	reset(330)
	kit.R.seed(330)
	part("root")
	part("body", "root", (0, 0, 1.0))
	b = "body"
	z = 1.0
	plume = tones((0.045, 0.115, 0.120), (0.090, 0.225, 0.220), (0.230, 0.420, 0.390), 2.0, 9.0)
	bark = tones((0.150, 0.080, 0.035), (0.360, 0.215, 0.090), (0.640, 0.430, 0.190), 3.0, 14.0)
	sleeve(b, "flesh_skin", [(0, -0.40, z + 0.10), (0, -0.28, z + 0.05), (0, -0.10, z - 0.02), (0, 0.12, z - 0.03), (0, 0.34, z - 0.06), (0, 0.52, z - 0.12)], [(0.075, 0.075), (0.125, 0.110), (0.150, 0.120), (0.135, 0.110), (0.090, 0.075), (0.030, 0.026)], lambda q, n, t: plume(q), 14)
	# feathers lapping down its back
	for i in range(6):
		y, n = -0.30 + 0.135 * i, 9
		w, h = (0.128, 0.150, 0.155, 0.135, 0.108, 0.072)[i], (0.105, 0.120, 0.118, 0.105, 0.085, 0.060)[i]
		for k in range(n):
			a = math.radians(-24 + 228 * (k + 0.5 * (i % 2)) / (n - 1))
			o = V(math.cos(a), 0, math.sin(a))
			q = V(o.x * w, y, z - 0.01 - 0.018 * i + o.z * h)
			t_ = V(-o.z, 0, o.x)
			L = 0.185 - 0.012 * i
			rows = [[q + t_ * u * 0.050 * ww + V(0, L * t, 0) + o * (0.012 + 0.030 * math.sin(math.pi * min(1, t * 0.8)) - 0.010 * u * u) for u in (-1, 0, 1)] for t, ww in ((0.0, 0.6), (0.35, 1.0), (0.72, 0.85), (1.0, 0.06))]
			c = plume(q * 1.7)
			skin.lay(b, "flesh_skin", rows, [[mix(c, (0.420, 0.560, 0.500), 0.55 * (i2 / 3) + (0.20 if j == 1 else 0)) for j in range(3)] for i2 in range(4)], out=lambda v, o=o: o)
	# ---- the heart in its cage
	hc_, hr = V(0, -0.20, z + 0.085), V(0.185, 0.235, 0.165)
	hd = Blob(hc_, [(hc_, tuple(hr))])
	hd.lay(b, "glass", lambda q, n, d: mix((1.0, 0.66, 0.20), (0.90, 0.36, 0.05), 0.5 + 0.8 * noise.noise(q * 11) - 0.3 * d.z), 30, 20)
	marker("glow", (0, -0.2, z + 0.1), "body")
	for k in range(5):
		a = math.pi * k / 5 + 0.31
		pts = [hd.at(V(math.cos(a) * math.sin(q), math.cos(q), math.sin(a) * math.sin(q)), 0.010) for q in [0.20 + i / 14 * (math.tau - 0.40) for i in range(15)]]
		sleeve(b, "brass_old", pts, [0.0110 + 0.0040 * (i % 4 == 2) for i in range(15)], lambda q, n, t: bark(q), 7)
	for y in (-0.105, 0.110):
		k = math.sqrt(1 - (y / hr.y) ** 2)
		tube(b, "brass_old", [hc_ + V(math.cos(a) * hr.x * k * 1.06, y, math.sin(a) * hr.z * k * 1.06) for a in [i / 24 * math.tau for i in range(25)]], 0.0150, n=7)
	for y, r_ in ((-0.235, 0.075), (0.232, 0.090)):
		lathe(b, "brass_old", [(0.0, -0.030), (r_ * 0.86, -0.030), (r_, -0.018), (r_, 0.018), (r_ * 0.86, 0.030), (0.0, 0.030)], hc_ + V(0, y, 0), n=18, rot=(90, 0, 0))
	# ---- the mask
	hq = V(0, -0.560, z + 0.150)
	sleeve(b, "flesh_skin", [(0, -0.36, z + 0.10), (0, -0.46, z + 0.13), hq + V(0, 0.06, 0)], [0.088, 0.078, 0.082], lambda q, n, t: plume(q), 12)
	pearl = tones((0.330, 0.430, 0.480), (0.560, 0.660, 0.700), (0.860, 0.910, 0.920), 4.0, 11.0)
	face = Blob(hq, [(hq, (0.112, 0.135, 0.100)), (hq + V(0, -0.050, -0.012), (0.078, 0.128, 0.066))], 7.0)
	face.lay(b, "silver", lambda q, n, d: mix(pearl(q), (0.150, 0.330, 0.360), 0.8 * step(0.25, 0.9, d.y)), 34, 24)
	beak = [hq + V(0, -0.130, -0.004), hq + V(0, -0.190, -0.012), hq + V(0, -0.245, -0.036), hq + V(0, -0.272, -0.078)]
	sleeve(b, "silver", beak, [(0.050, 0.044), (0.038, 0.034), (0.022, 0.022), (0.003, 0.003)], lambda q, n, t: mix((0.500, 0.590, 0.620), (0.150, 0.170, 0.190), t), 10)
	for sx in (-1, 1):
		d = V(sx * 0.70, -0.62, 0.34).normalized()
		e, n_ = face.at(d), face.n(d)
		up = (V(0, 0.35, 1) - n_ * V(0, 0.35, 1).dot(n_)).normalized()
		R_ = rot_to(n_)
		sphere(b, "eye_dark", 1.0, e, scale=(0.052, 0.038, 0.012), rot=R_, seg=16, rings=8)
		sphere(b, "eye", 1.0, e + n_ * 0.006, scale=(0.040, 0.027, 0.016), rot=R_, seg=16, rings=8)
		# a brow that sweeps back into a crest
		sd = up.cross(n_).normalized() * sx
		slab(b, "silver", [e + V(0, -0.062, 0.020), e + n_ * 0.012 + up * 0.038, e + V(sx * 0.016, 0.085, 0.066), e + V(sx * 0.030, 0.200, 0.120)], tuple(n_ + V(0, 0, 0.5)), [0.010, 0.032, 0.036, 0.006], 0.016, 0.0, 1.05)
		for k in range(3):
			q = hq + V(sx * (0.036 + 0.018 * k), 0.060, 0.080 - 0.018 * k)
			o = V(sx * (0.20 + 0.30 * k), 0.95, 0.95 - 0.36 * k).normalized()
			L = 0.36 - 0.05 * k
			leaf(b, "ghost", [q + o * L * t - V(0, 0, 0.16 * t * t) + V(sx * 0.03 * math.sin(t * 5 + k), 0, 0) for t in [i / 7 for i in range(8)]], 0.075, (1, 0, 0.2 * sx), sx * 0.6)
	# ---- the tails
	for k in range(9):
		x = (k - 4) * 0.040
		L = (1.55 - 0.17 * abs(k - 4)) * rnd(0.90, 1.05)
		ph = k * 1.7
		pts = [V(x * (1 + t * 2.4) + math.sin(t * 6 + ph) * 0.085 * t, 0.36 + t * L, z - 0.07 - t * 0.40 + math.sin(t * 5 + ph) * 0.06 - 0.02 * (k % 2)) for t in [i / 15 for i in range(16)]]
		leaf(b, "ghost", pts, 0.150 if k % 2 == 0 else 0.090, (1, 0, 0.15), 0.35 * (k - 4))
		if k % 2 == 0:
			q = pts[9]
			o = V(0.35 * (1 if k > 4 else -1), 1, -0.35).normalized()
			leaf(b, "ghost", [q + o * 0.42 * t + V(0.05 * math.sin(t * 6 + k), 0, 0.03 * math.sin(t * 5)) for t in [i / 6 for i in range(7)]], 0.070, (1, 0, 0.15), 0.4)
	# ---- the wings
	from mathutils.bvhtree import BVHTree
	for side in (-1, 1):
		wn = "wing_" + ("L" if side < 0 else "R")
		part(wn, "body", V(side * 0.12, -0.14, z + 0.10))
		W = lambda x, y, zz, side=side: V(side * x, y, z + zz)
		sh, wrist = W(0.12, -0.14, 0.10), W(0.78, -0.56, 0.30)
		tips = [W(1.62, -0.62, 0.20), W(1.66, -0.12, 0.14), W(1.36, 0.36, 0.06), W(0.90, 0.60, 0.02), W(0.44, 0.58, 0.0)]
		ribs = [(wrist, t) for t in tips[:3]] + [(sh.lerp(wrist, 0.45), tips[3]), (sh, tips[4]), (sh, W(0.10, 0.26, 0.04))]
		arch = lambda h_, t, u: h_.lerp(t, u) + V(0, 0, 0.055 * math.sin(math.pi * u))
		tris = []
		cloth_ = lambda q, u, v: mix(mix((0.760, 0.590, 0.420), (0.930, 0.810, 0.640), 0.5 + 0.9 * fbm(q, 4.0)), (0.330, 0.200, 0.110), 0.75 * max(step(0.12, 0.0, min(v, 1 - v)) * 0.8, step(0.82, 1.0, u) * 0.7, step(0.10, 0.0, u) * 0.6))
		for i in range(5):
			(h0, e0), (h1, e1) = ribs[i], ribs[i + 1]
			nu, nv = 13, 10
			grid, dy = [], []
			for a in range(nu + 1):
				row, dr = [], []
				for c_ in range(nv + 1):
					v = c_ / nv
					bow = math.sin(math.pi * v)
					u = a / nu * (1 - 0.24 * bow ** 0.8) + (0.045 * noise.noise(V(v * 13, i * 3.0, side)) * bow if a == nu else 0)
					q = arch(h0, e0, u).lerp(arch(h1, e1, u), v) - V(0, 0, 0.095 * bow * math.sin(math.pi * min(1, u * 1.1)))
					row.append(q)
					dr.append(cloth_(q, a / nu, v))
				grid.append(row)
				dy.append(dr)
			torn = [(0.80, 0.5, 0.0040, 0.030), (9, 9, 1, 1), (0.66, 0.36, 0.0030, 0.020), (0.84, 0.62, 0.0030, 0.024), (9, 9, 1, 1)][i]
			hole = lambda a, c_: False if ((a + 0.5) / nu - torn[0]) ** 2 / torn[2] + ((c_ + 0.5) / nv - torn[1]) ** 2 / torn[3] < 1 else None
			for sg in (1, -1):
				skin.lay(wn, "wing", [[q - V(0, 0, 0.004 if sg < 0 else 0) for q in row] for row in grid], dy, crisp=hole, out=lambda q: V(0, 0, sg))
			n0 = len(tris)
			tris += [(row[c_], row[c_ + 1], nx[c_ + 1], nx[c_]) for row, nx in zip(grid, grid[1:]) for c_ in range(nv)]
		vs = [q for t in tris for q in t]
		tree = BVHTree.FromPolygons(vs, [(4 * i, 4 * i + 1, 4 * i + 2, 4 * i + 3) for i in range(len(tris))])
		def painted(cx, cy, turn, lift):
			"""a place on the cloth, seen from above; turn = which way up the sign stands (degrees)"""
			ca, sa = math.cos(math.radians(turn)), math.sin(math.radians(turn))
			def f(x, y):
				X_, Y_ = side * (cx + x * ca - y * sa), cy + x * sa + y * ca
				hit = tree.ray_cast(V(X_, Y_, z + 2), V(0, 0, -1))
				if hit[0] is None:
					hit = tree.find_nearest(V(X_, Y_, z + 0.1))
				return hit[0] + V(0, 0, lift)
			return f
		from heroes import swirl
		blue = (0.085, 0.270, 0.280)
		for lift in (0.014, -0.018):                         # on top, and showing through underneath
			for cx, cy, tn, s_ in ((1.16, -0.24, 200, 0.270), (0.84, 0.12, 215, 0.200), (1.26, 0.10, 190, 0.130), (0.50, 0.24, 235, 0.120)):
				pl = painted(cx, cy, tn, lift)
				n0 = len(P(wn).chunks)
				swirl(wn, pl if side > 0 else (lambda x, y, pl=pl: pl(-x, y)), s_, blue, "cloth_skin", 1 if side > 0 else -1, 1.1)
				for bm, _, _ in P(wn).chunks[n0:]:
					bm.normal_update()
					if sum(f.normal.z for f in bm.faces) * lift < 0:
						bmesh.ops.reverse_faces(bm, faces=bm.faces)
		# bones: bronze canes with bound joints
		def cane(pts, r0, r1, joints):
			line = [V(q) for q in curve([tuple(q) for q in pts], 22)]
			node = lambda t: max(math.exp(-((t - j) / 0.022) ** 2) for j in joints)
			sleeve(wn, "brass_old", line, [(r0 + (r1 - r0) * i / 22) * (1 + 0.42 * node(i / 22)) for i in range(23)], lambda q, n, t: mix(bark(q), (0.190, 0.350, 0.320), 0.7 * step(0.12, 0.30, noise.noise(q * 9 + V(3, 0, 0)))), 9)
			for j in joints:
				i = min(21, int(j * 22))
				q, f = line[i].lerp(line[i + 1], j * 22 - i), (line[i + 1] - line[i]).normalized()
				for o in (-0.016, 0.0, 0.016):
					r = (r0 + (r1 - r0) * j)
					dye(torus(wn, "cloth_skin", r * 1.34, r * 0.22, q + f * o, rot=rot_to(f), seg=10, segr=5), (0.560, 0.400, 0.200))
		lift_ = V(0, 0, 0.032)
		cane([sh + lift_, sh.lerp(wrist, 0.5) + V(0, 0, 0.11), wrist + lift_], 0.050, 0.046, (0.22, 0.55, 0.86))
		sphere(wn, "brass_old", 0.066, wrist + lift_, seg=14, rings=10)
		talon(wn, [wrist + lift_, wrist + V(side * 0.07, -0.13, 0.12), wrist + V(side * 0.01, -0.26, 0.09)], 0.044, bark, 9, side, 0.35, m=9)
		for k in range(2):
			q = wrist + V(side * 0.01, -0.02 + 0.04 * k, 0.06)
			o, L = V(side * (0.15 + 0.30 * k), 1.0, 0.0).normalized(), 0.66 - 0.12 * k
			kelp_ribbon(wn, [q + o * L * t + V(side * 0.05 * math.sin(t * 7 + k), 0, 0.10 * math.sin(t * 5.5 + k * 2) + 0.10 * t - 0.14 * t * t) for t in [i / 6 for i in range(7)]], 0.115, lambda t, k=k: V(math.cos(0.5 + t * 2.5 + k), 0, math.sin(0.5 + t * 2.5 + k)), k + side, ((0.060, 0.200, 0.185), (0.170, 0.420, 0.375)), 9.0, 0.10)
		for i, (h_, t) in enumerate(ribs[:5]):
			cane([arch(h_, t, u) + lift_ * (1 - 0.6 * u) for u in (0.0, 0.33, 0.66, 1.0)], 0.032, 0.017, (0.10, 0.36, 0.62, 0.86))
			d = (t - h_).normalized()
			lathe(wn, "brass_old", [(0.0, -0.045), (0.018, -0.040), (0.026, -0.018), (0.034, 0.010), (0.026, 0.040), (0.010, 0.058), (0.0, 0.072)], t + d * 0.02, n=12, rot=rot_to(d))
			if i in (0, 1, 2, 4):
				small_lamp(wn, t + d * 0.03 - V(0, 0, 0.020), 1.05)
	build_objects()
	fly = {"wing_L": lambda ph: (None, (S(ph, 5, 0.2), S(ph, 26) - 2, 0), None), "wing_R": lambda ph: (None, (S(ph, 5, 0.2), -S(ph, 26) + 2, 0), None),
		"body": lambda ph: ((0, 0, C(ph, 0.07)), (S(ph, 5), 0, 0), None)}
	anims({"fly": (14, fly), "walk": (14, fly), "idle": (18, fly)})
	export("moth", ao_dist=0.25)


# ------------------------------------------------------------------ boss: the one-clawed wreck
def boss():
	"""a crab as big as a boat: plates of old green bronze lapped like a roof and bound in brass, half a ship lashed on top, one burning eye under the brow, and one enormous claw"""
	reset(340)
	kit.R.seed(340)
	part("root")
	part("body", "root", (0, 0, 1.5))
	b = "body"
	c = V(0, 0.1, 1.45)
	top = Blob(c, [(c, (1.42, 1.15, 0.82))])
	dye(sphere(b, "crust_skin", 1.0, c, scale=(1.28, 1.02, 0.64), seg=28, rings=16), (0.050, 0.030, 0.026))
	cracked(b, Dome(c - V(0, 0, 0.06), (1.30, 1.06, 0.66)), 24, [("shell_red", 1)], thick=0.12, gap=0.02, sub=3, keep=lambda d: -0.85 < d.z < 0.10 and not (d.y < -0.55 and d.z < -0.12), rough=0.03)
	for q0, q1, lift, n, a0 in ((55, 97, 0.175, 11, 4), (30, 66, 0.135, 8, 22), (0.5, 40, 0.095, 5, 0)):
		for k in range(n):
			w = 360 / n
			a = a0 + k * w
			sd = int(q0) * 7 + k
			green = (k * 7 + int(q0)) % 5 != 0
			rows = slate(b, top, a - w * 0.55, a + w * 0.55, q0, q1 + rnd(-3, 3), lift, greened(sd * 0.7, 3.2) if green else rusted(sd * 0.7, 3.2), sd, "shell_teal" if green else "shell_red", nu=9, jag=0.075, r=0.024)
			if q0 > 1:
				for j in (2, 7):
					sphere(b, "brass_old", 0.036, rows[3][j], seg=9, rings=6)
	# ---- the face: a dark mouth full of teeth, the eye over it, the brow over that
	look = V(0, -0.80, 0.62).normalized()
	e = V(0.0, -1.10, 1.80)
	dye(sphere(b, "crust_skin", 1.0, (0, -0.84, 1.24), scale=(0.76, 0.30, 0.30), seg=22, rings=12), (0.050, 0.014, 0.012))
	sleeve(b, "shell_red", [(-0.52, -0.92, 1.72), (-0.22, -1.03, 1.70), (0.22, -1.03, 1.70), (0.52, -0.92, 1.72)], [(0.20, 0.10), (0.26, 0.17), (0.26, 0.17), (0.20, 0.10)], lambda q, n, t: rusted(2.0, 4.0)(q), 16, up=tuple(look))
	orb(b, e, 0.235, look, rusted(4.0, 4.0), 3.0, True, "shell_red", True)
	moss = greened(6.0, 3.0)
	for sx in (-1, 1):
		br = [e + V(sx * -0.03, -0.06, 0.150), e + V(sx * 0.30, -0.02, 0.290), e + V(sx * 0.68, 0.16, 0.350), e + V(sx * 1.06, 0.50, 0.230)]
		plate(b, br, [(0.110, 0.060), (0.205, 0.085), (0.240, 0.090), (0.120, 0.060)], moss, 14, WORN, 0.7, (0, 0), (0, -0.55, 1), rows=10, dent=0.05, mat="shell_teal")
		tube(b, "brass_old", [q + V(0, -0.175 - (0.05 if 0 < i < 3 else 0), 0.005 - 0.075 * (0 < i < 3)) for i, q in enumerate(br)], [0.030, 0.046, 0.046, 0.026], n=8)
		lo = [e + V(sx * 0.02, -0.16, -0.245), e + V(sx * 0.36, -0.07, -0.200), e + V(sx * 0.76, 0.18, -0.120), e + V(sx * 1.00, 0.42, -0.060)]
		plate(b, lo, [(0.090, 0.060), (0.135, 0.085), (0.125, 0.080), (0.060, 0.040)], rusted(8.0 + sx, 4.0), 12, WORN, 0.75, (0, 0), (0, -1, 0.6), rows=8, dent=0.05)
	ivory = tones((0.420, 0.270, 0.150), (0.700, 0.540, 0.360), (0.880, 0.770, 0.580), 5.0, 9.0)
	for i in range(9):
		x = (i - 4) * 0.168
		y = -1.13 + 0.20 * abs(x) ** 1.5
		L = 0.34 + 0.07 * (i % 2) - 0.10 * abs(x)
		talon(b, [(x, y + 0.13, 1.43), (x, y - 0.035, 1.35), (x * 0.96, y - 0.010, 1.42 - L)], 0.108, ivory, 9, i, 0.10, (0.880, 0.760, 0.560), False, 0.70, (0, 1, 0), 8)
	jaw = [V(x, -1.06 + 0.42 * abs(x) ** 1.8, 0.905 + 0.24 * abs(x) ** 2.2) for x in [-0.92 + 1.84 * i / 8 for i in range(9)]]
	plate(b, jaw, [(0.10, 0.09), (0.135, 0.115), (0.150, 0.130), (0.135, 0.115), (0.10, 0.09)], rusted(12.0, 4.0), 14, WORN, 0.8, (0, 0), (0, 0, 1), rows=14, dent=0.05)
	for i in range(8):
		x = (i - 3.5) * 0.182
		q = V(x, -1.09 + 0.42 * abs(x) ** 1.8, 0.955 + 0.24 * abs(x) ** 2.2)
		talon(b, [q - V(0, 0, 0.04), q + V(0, -0.015, 0.08), q + V(0, 0.030, 0.20 - 0.03 * (i % 2))], 0.072, ivory, 8, i + 20, 0.10, (0.880, 0.760, 0.560), False, 0.75, (0, 1, 0), 6)
	# ---- the ship on its back
	for k, (x0, y0, z0, x1, y1, z1, w, tl) in enumerate(((-0.92, 0.22, 2.12, 0.80, 0.50, 2.20, 0.27, 0.0), (-0.52, 0.72, 2.02, 0.88, 0.44, 2.17, 0.24, 0.26), (-0.42, -0.05, 2.33, 0.92, -0.14, 2.17, 0.22, 0.0), (-0.70, 0.92, 1.96, -0.22, 0.02, 2.36, 0.21, 0.30), (0.05, 0.92, 2.02, 0.98, 0.66, 1.98, 0.20, 0.0))):
		plank(b, (x0, y0, z0), (x1, y1, z1), (0, 0.1, 1), w, 0.115, 50 + k, tl, 0.05, 0.13, nl=10)
	m0, md = V(0.30, 0.30, 2.25), V(0.22, 0.12, 1).normalized()
	plank(b, m0 - md * 0.25, m0 + md * 1.58, (0.2, -1, 0.1), 0.250, 0.215, 60, 0.0, 0.0, 0.20, nl=9, taper=0.82)
	for k, (a, d, L, w) in enumerate((((-0.12, 0.42, 2.20), (-0.30, 0.10, 1), 0.98, 0.20), ((0.78, 0.45, 2.05), (0.55, 0.10, 1), 0.84, 0.17), ((0.55, 0.65, 2.0), (0.15, 0.40, 1), 0.68, 0.16), ((-0.52, 0.58, 2.08), (-0.55, 0.30, 1), 0.60, 0.15))):
		a, d = V(a), V(d).normalized()
		plank(b, a - d * 0.22, a + d * L, (0.1, -1, 0.2), w, w * 0.78, 61 + k, 0.18 if k == 1 else 0.0, 0.0, 0.16, nl=7)
	yard = m0 + md * 1.18
	plank(b, yard + V(-0.44, -0.15, 0.17), yard + V(0.66, -0.15, -0.13), (0, -1, 0.1), 0.145, 0.115, 66, 0.0, -0.02, 0.10, nl=8)
	s1, s2 = md.cross(V(0, 1, 0)).normalized(), V(0, 1, 0)
	s2 = (s2 - md * s2.dot(md)).normalized()
	laid(b, [yard + md * (0.10 * t / 8 - 0.13 + 0.024 * t) * 0.9 + (s1 * math.cos(t * math.tau) * 0.165 + s2 * math.sin(t * math.tau) * 0.200 - V(0, 0.030, 0)) for t in [i / 16 * 1.0 for i in range(65)]], 0.031, ROPE, 96, 0.17, 8)
	laid(b, [yard + V(0.52, -0.16, -0.10), yard + V(0.55, -0.16, -0.34), yard + V(0.54, -0.15, -0.60)], 0.026, ROPE, 14, 0.14, 8)
	lathe(b, "brass_old", [(0.0, 0.10), (0.022, 0.095), (0.030, 0.070), (0.062, 0.050), (0.078, 0.010), (0.070, -0.040), (0.034, -0.074), (0.0, -0.082)], yard + V(0.54, -0.15, -0.70), n=16)
	q = m0 + md * 1.42
	kelp_ribbon(b, [q, q + V(0.24, 0.10, 0.10), q + V(0.50, 0.20, -0.02), q + V(0.80, 0.32, 0.12), q + V(1.08, 0.44, 0.02)], 0.34, lambda t: V(0.15 * math.sin(t * 6), 0.2, 1), 3.0, ((0.720, 0.600, 0.420), (0.520, 0.390, 0.250)), 0.34, 0.14)
	for y0, bow, sd in ((0.02, 0.10, 1), (0.60, -0.10, 2)):
		laid(b, [top.at(V(-1.30 + 2.60 * i / 12, y0 + bow * math.sin(i * 0.6) - 0.1, 0.92 - 0.24 * abs(i / 6 - 1) ** 2), 0.20 + 0.05 * math.sin(i * 1.3)) for i in range(13)], 0.050, ROPE, 62, 0.26, 10)
	laid(b, [top.at(V(-0.62 + 0.42 * i / 9, -0.90 + 1.75 * i / 9, 0.95), 0.21) for i in range(10)], 0.050, ROPE, 46, 0.26, 10)
	# ---- a float in its harness
	f = V(-0.80, 0.02, 2.38)
	tilt_ = Euler((math.radians(62), math.radians(12), 0)).to_matrix()
	rows = [[f + tilt_ @ V(math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th)) * 0.365 for ph in [j * math.tau / 36 for j in range(36)]] for th in [math.pi * max(0.004, min(0.996, i / 18)) for i in range(19)]]
	skin.lay(b, "float_red", rows, wrap=True, crisp=lambda i, j: tuple(x * rnd(0.88, 1.08) for x in ((0.660, 0.170, 0.070) if (j // 6) % 2 else (0.840, 0.760, 0.620))), out=lambda q: q - f)
	for u, v in ((V(1, 0.2, 0.3), V(0, 0.4, 1)), (V(0.3, 1, 0), V(-0.3, 0, 1)), (V(1, -0.3, 0), V(0.2, 1, 0.35))):
		u, v = u.normalized(), (v - u.normalized() * v.dot(u.normalized())).normalized()
		laid(b, [f + (u * math.cos(a) + v * math.sin(a)) * 0.380 for a in [i / 20 * math.tau for i in range(21)]], 0.027, ROPE, 48, 0.15, 8)
	# ---- what has grown on it
	at = lambda d0, lift=0.10: (lambda x, y: (top.at(V(*d0) + V(x, y, 0), lift), top.n(V(*d0) + V(x, y, 0))))
	barnacles(b, at((0.42, -0.50, 0.90)), [(0.0, 0.0, 0.165), (0.17, 0.05, 0.135), (-0.15, 0.10, 0.125), (0.07, 0.18, 0.110), (0.10, -0.14, 0.095), (-0.10, -0.10, 0.080), (0.28, 0.16, 0.078)], 1)
	barnacles(b, at((0.88, -0.05, 0.62)), [(0.0, 0.0, 0.140), (0.05, 0.17, 0.115), (-0.12, -0.12, 0.095), (0.0, -0.20, 0.080)], 11)
	barnacles(b, at((-0.50, 0.80, 0.62)), [(0.0, 0.0, 0.150), (0.20, 0.02, 0.120), (-0.16, -0.05, 0.110), (0.08, -0.16, 0.090)], 21)
	barnacles(b, at((-0.80, -0.42, 0.55)), [(0.0, 0.0, 0.120), (0.12, -0.08, 0.095), (-0.08, 0.13, 0.085)], 31)
	for q, d, s_, sd, m in (((1.02, 0.18, 1.98), (0.5, 0, 1), 0.74, 3, "coral"), ((0.84, 0.62, 1.96), (0.4, 0.5, 1), 0.52, 8, "coral"), ((-1.10, -0.22, 1.92), (-0.55, -0.2, 1), 0.64, 12, "coral_pink"), ((-0.36, 0.96, 1.92), (-0.2, 0.6, 1), 0.60, 17, "coral")):
		coral_branch(b, q, d, s_, sd, m)
	sq, sn = top.at(V(0.66, -0.78, 0.80), 0.13), top.n(V(0.66, -0.78, 0.80))
	su = (V(0.35, -0.55, -0.3) - sn * V(0.35, -0.55, -0.3).dot(sn)).normalized()
	ss = su.cross(sn)
	rows, cs = [], []
	for t, h in ((0.03, 0.05), (0.25, 0.115), (0.55, 0.125), (0.85, 0.075), (1.0, 0.030)):
		rows.append([sq + (su * math.cos(a) + ss * math.sin(a)) * 0.27 * t * (1 + 0.05 * (k % 2) * t) + sn * (h + 0.018 * (k % 2) * t) for k, a in enumerate([math.radians(-78 + 156 * j / 20) for j in range(21)])])
		cs.append([mix((0.850, 0.560, 0.420), (0.930, 0.820, 0.700), 0.5 * t + 0.45 * (k % 2)) for k in range(21)])
	skin.lay(b, "chalk_skin", rows, cs, out=lambda q: sn)
	for k, (q, L, w) in enumerate((((-1.36, -0.30, 1.70), 1.05, 0.27), ((-1.42, 0.02, 1.66), 0.92, 0.25), ((-1.32, 0.36, 1.70), 1.10, 0.28), ((1.40, -0.22, 1.66), 0.95, 0.25), ((1.36, 0.36, 1.68), 1.05, 0.27), ((0.30, 1.20, 1.72), 1.00, 0.27), ((-0.16, 1.22, 1.70), 0.84, 0.24))):
		q = V(*q)
		o = V(q.x, q.y - 0.1, 0).normalized()
		kelp_ribbon(b, [q - o * 0.12 + V(0, 0, 0.08), q + o * 0.12 + V(0, 0, 0.02), q + o * 0.24 - V(0, 0, L * 0.42), q + o * 0.20 - V(0, 0, L * 0.82), q + o * 0.32 - V(0, 0, L)], w, lambda t, o=o: V(-o.y, o.x, 0.15), k * 1.7)
	for k in range(3):
		q, o = f + V(-0.22, 0.05 + 0.10 * k, 0.24 - 0.05 * k), V(-1, 0.25 - 0.3 * k, 0).normalized()
		kelp_ribbon(b, [q, q + o * 0.24 + V(0, 0, 0.12), q + o * 0.52 + V(0, 0, 0.02), q + o * (0.84 - 0.1 * k) - V(0, 0, 0.16)], 0.19, lambda t: V(0.1, 0.6, 0.8), k * 2.1 + 4)
	# ---- legs, the great claw, and the stump of the other
	legs = []
	for side in (-1, 1):
		for i, (ang, reach, r) in enumerate(((4, 1.62, 0.232), (28, 1.60, 0.225), (54, 1.45, 0.208))):
			nm = "leg_%s%d" % ("L" if side < 0 else "R", i)
			out = scuttler(nm, "body", (side * 0.92, -0.15 + i * 0.36, 1.25), side, ang, reach, r, 0.50, rusted(60.0 + i + side, 2.6), i + side)
			legs.append((nm, side, out))
	bronzed = lambda k0: greened(k0, 1.9)
	nipper("claw_L", "body", (-0.85, -0.70, 1.30), (-1.32, -1.28, 1.05), -1, 1.46, rusted(70.0, 2.2), 26, 4, 7.0, 22, bronzed(71.0), "shell_teal", "brass_old", tones(EMBER, HONEY, BONE, 72.0, 3.0))
	hand = Blob((-1.45, -1.62, 1.10), [((-1.45, -1.62, 1.10), (0.62, 0.70, 0.46))])
	on_hand = lambda d0: (lambda x, y: (hand.at(V(*d0) + V(x, y, 0), -0.01), hand.n(V(*d0) + V(x, y, 0))))
	barnacles("claw_L", on_hand((0.30, -0.10, 1.0)), [(0.0, 0.0, 0.150), (0.24, 0.10, 0.115), (-0.20, 0.16, 0.110), (0.10, -0.24, 0.095), (-0.14, -0.16, 0.080)], 41)
	barnacles("claw_L", on_hand((-0.95, 0.10, 0.45)), [(0.0, 0.0, 0.125), (0.05, 0.22, 0.105), (-0.05, -0.20, 0.090)], 51)
	coral_branch("claw_L", hand.at(V(-0.35, 0.62, 0.85), -0.02), (-0.35, 0.35, 1), 0.50, 23, "coral_pink")
	for k in range(3):
		q = hand.at(V(-0.9, 0.55 - 0.45 * k, 0.35), 0.02)
		kelp_ribbon("claw_L", [q, q + V(-0.14, 0.03, 0.02), q + V(-0.22, 0.04, -0.36), q + V(-0.20, 0.02, -0.62), q + V(-0.28, 0.02, -0.78)], 0.22, lambda t: V(0.1, 1, 0.1), k * 2.6 + 9)
	sh, el = V(0.85, -0.70, 1.30), V(1.30, -1.04, 1.30)
	part("claw_R", "body", sh)
	dye(sphere("claw_R", "crust_skin", 0.215, sh, seg=14, rings=10), WINE)
	plate("claw_R", [sh, sh.lerp(el, 0.4) + V(0.03, 0, 0.03), sh.lerp(el, 0.72)], [0.20, 0.25, 0.26], rusted(80.0, 2.6), 16, rows=6)
	plate("claw_R", [sh.lerp(el, 0.62), sh.lerp(el, 0.85), el], [0.235, 0.255, 0.245], rusted(81.0, 2.6), 16, lips=(1, 0), rows=5)
	dn = (el - sh).normalized()
	u_ = dn.cross(V(0, 0, 1)).normalized()
	v_ = u_.cross(dn)
	for k in range(9):
		a = k * math.tau / 8
		o = (u_ * math.cos(a) + v_ * math.sin(a)) * (0.165 if k < 8 else 0.0)
		q = el - dn * 0.05 + o
		talon("claw_R", [q, q + dn * 0.12 + o * 0.25, q + dn * rnd(0.20, 0.36) + o * 0.5], 0.092, ivory, 8, k + 40, 0.18, (0.880, 0.760, 0.560), False, 0.9, (0, 0, 1), 6)
	laid("claw_R", [sh.lerp(el, 0.50 + 0.05 * t) + (u_ * math.cos(t * math.tau) + v_ * math.sin(t * math.tau)) * 0.285 for t in [i / 14 for i in range(43)]], 0.036, ROPE, 78, 0.19, 8)
	part("claw_R_f", "claw_R", el)
	claws = [("claw_L", -1), ("claw_R", 1)]
	build_objects()
	anims(claws_open(crab_walk_spec("boss", legs, claws, bob=0.09, step=12, lift=14), claws, 18), n=16)
	export("boss", ao_dist=0.8, ao_rays=16)


def bits():
	"""what flies off the One-Clawed Wreck when it comes apart: a plank, a plate of its shell and the stump of its mast"""
	reset(341)
	part("f")
	plank("f", (-0.62, 0.02, 0.0), (0.62, -0.03, 0.01), (0, 0, 1), 0.26, 0.095, 71, 0.20, 0.04, 0.14, nl=10)
	barnacles("f", lambda x, y: (V(-0.24 + x, 0.02 + y, 0.055), V(x, y, 1)), [(0.0, 0.0, 0.070), (0.11, 0.03, 0.055), (-0.08, 0.06, 0.048)], 2)
	build_objects()
	export("bit_plank", ao=False)
	reset(342)
	part("f")
	d = Blob((0, 0, -0.95), [((0, 0, -0.95), (1.42, 1.15, 0.95))])
	rows = slate("f", d, 58, 118, 5, 45, 0.05, greened(3.0, 3.2), 5, jag=0.075)
	skin.lay("f", "crust_skin", [[q - V(0, 0, 0.055) for q in row] for row in rows[:5]], [[(0.150, 0.075, 0.045)] * len(rows[0]) for _ in range(5)], out=lambda q: V(0, 0, -1))
	build_objects()
	export("bit_plate", ao=False)
	reset(343)
	part("f")
	plank("f", (0, 0, -0.60), (0.05, 0, 0.50), (0, -1, 0.1), 0.235, 0.200, 72, 0.0, 0.0, 0.20, nl=7)
	laid("f", [(0.145 * math.cos(t * math.tau) + 0.02, 0.135 * math.sin(t * math.tau), -0.12 + 0.062 * t) for t in [i / 12 for i in range(49)]], 0.032, ROPE, 80, 0.17, 8)
	laid("f", [(0.14, -0.05, 0.10), (0.26, -0.10, -0.16), (0.22, -0.16, -0.50)], 0.028, ROPE, 16, 0.15, 8)
	build_objects()
	export("bit_mast", ao=False)


ALL = {"crab": crab, "urchin": urchin, "bellcrab": bellcrab, "moth": moth, "boss": boss, "bits": bits}
if __name__ == "__main__":
	which = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["all"]
	for k, fn in ALL.items():
		if "all" in which or k in which:
			fn()
