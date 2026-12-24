import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import kit
from critter import V, slab, bez, rot_to, leaf, Dome
from towers import wave

# The Keeper, the girl and the seal, from the character sheets. Front = -Y, feet on the ground.
# Legs and arms bend: leg_L > shin_L, arm_L > fore_L (and the same on the right).


def cloth(p, mat, prof, a0, a1, folds=8, deep=0.03, sx=1.0, sy=1.0, c=(0, 0, 0), nu=36, trim=None, trim_r=0.012, back=None, ragged=0.0, front_trim=True, phase=0.0):
	"""hanging cloth: rings (radius, height) swept from angle a0 to a1 (degrees, -90 = front), folds growing towards the hem"""
	c = V(c)
	nv = len(prof) - 1
	A, B = [], []
	for j, (r_, z) in enumerate(prof):
		t = j / nv
		ra, rb = [], []
		for i in range(nu + 1):
			u = i / nu
			a = math.radians(a0 + (a1 - a0) * u)
			f = math.sin(u * folds * 2 * math.pi + phase) * deep * t ** 1.3
			q = r_ + f
			zz = z + (rnd(-ragged, ragged) if j == nv else 0) + f * 0.35
			ra.append(c + V(math.cos(a) * q * sx, math.sin(a) * q * sy, zz))
			rb.append(c + V(math.cos(a) * (q - 0.018) * sx, math.sin(a) * (q - 0.018) * sy, zz + 0.004))
		A.append(ra)
		B.append(rb)
	for rows, m, flip in ((A, mat, False), (B, back or mat, True)):
		bm = bmesh.new()
		vs = [[bm.verts.new(q) for q in row] for row in rows]
		for j in range(nv):
			for i in range(nu):
				f = (vs[j][i], vs[j + 1][i], vs[j + 1][i + 1], vs[j][i + 1])
				bm.faces.new(tuple(reversed(f)) if flip else f)
		kit._put(p, bm, m, (0, 0, 0), (0, 0, 0), 1.0 if not flip else 0.75, True)
	if trim:
		tube(p, trim, A[nv], trim_r, n=5)
		if front_trim and abs(a1 - a0) < 355:
			for i in (0, nu):
				tube(p, trim, [A[j][i] for j in range(nv + 1)], trim_r, n=5)
	return A


def lock(p, mat, pts, r, n=5, tint=None):
	"""one thick lock of hair, fat near the root and pointed at the end"""
	m = len(pts) - 1
	tube(p, mat, pts, [r * (0.55 + 1.1 * math.sin(math.pi * min(1.0, 0.15 + 0.62 * i / m)) - 0.65 * (i / m) ** 2.5) if i < m else r * 0.10 for i in range(m + 1)], n=n, tint=rnd(0.82, 1.18) if tint is None else tint)


def curl(p, mat, a, d, L, r, turns=0.9, wide=0.05, n=5, seed=0.0):
	"""a springy lock that winds as it goes"""
	a, d = V(a), V(d).normalized()
	t = d.cross(V(0, 0, 1) if abs(d.z) < 0.9 else V(1, 0, 0)).normalized()
	b = d.cross(t)
	pts = []
	for i in range(9):
		u = i / 8
		w = wide * u ** 0.7
		m = seed + u * turns * 2 * math.pi
		pts.append(a + d * L * u * (1 - 0.18 * u) + (t * math.cos(m) + b * math.sin(m)) * w - (t * math.cos(seed) + b * math.sin(seed)) * w * 0.0 - V(0, 0, 0.35 * L * u * u))
	lock(p, mat, pts, r, n)


def boots(p, x, s=1.0, z=0.0, mat="boot"):
	"""a big laced boot with a welted sole"""
	sphere(p, mat, 1.0, (x, -0.075 * s, z + 0.075 * s), scale=(0.100 * s, 0.135 * s, 0.080 * s), seg=14, rings=9)
	sphere(p, mat, 1.0, (x, 0.040 * s, z + 0.075 * s), scale=(0.088 * s, 0.085 * s, 0.078 * s), seg=12, rings=8, tint=0.9)
	lathe(p, mat, [(0.082 * s, 0.06 * s), (0.088 * s, 0.14 * s), (0.094 * s, 0.20 * s), (0.104 * s, 0.215 * s), (0.104 * s, 0.245 * s), (0.092 * s, 0.25 * s)], (x, 0.030 * s, z), n=14)
	pts = [(math.cos(a) * 0.112 * s, -0.030 * s + math.sin(a) * 0.185 * s) for a in [i / 14 * 2 * math.pi for i in range(14)]]
	poly_prism(p, "lining", pts, 0.032 * s, (x, 0, z), tint=0.55)
	poly_prism(p, "cloth_trim", [(a * 0.96, b * 0.97) for a, b in pts], 0.010 * s, (x, 0, z + 0.032 * s), tint=0.8)
	for k in range(4):
		zz = z + (0.115 + k * 0.032) * s
		y = (-0.115 + k * 0.022) * s
		tube(p, "rope", [(x - 0.040 * s, y, zz), (x + 0.040 * s, y, zz + 0.012 * s)], 0.0085 * s, n=4)


def fist(p, c, s=1.0, mat="leather", fingers=None, side=1):
	"""a closed hand: palm, four knuckled fingers and a thumb"""
	c = V(c)
	sphere(p, mat, 1.0, c, scale=(0.058 * s, 0.062 * s, 0.070 * s), seg=10, rings=8)
	for k in range(4):
		y = (-0.040 + k * 0.026) * s
		tube(p, fingers or mat, [c + V(side * 0.030 * s, y, -0.035 * s), c + V(side * 0.022 * s, y, -0.078 * s), c + V(-side * 0.020 * s, y, -0.080 * s), c + V(-side * 0.030 * s, y, -0.050 * s)], 0.0165 * s, n=5)
	tube(p, fingers or mat, [c + V(-side * 0.020 * s, -0.050 * s, 0.0), c + V(-side * 0.036 * s, -0.070 * s, -0.030 * s), c + V(-side * 0.022 * s, -0.062 * s, -0.058 * s)], 0.018 * s, n=5)


def goggles(p, c, look, gap, s=1.0):
	"""brass goggles pushed up on a head, looking along look"""
	c, d = V(c), V(look).normalized()
	rt = rot_to(d)
	for sx in (-1, 1):
		q = c + V(sx * gap, 0, 0)
		lathe(p, "brass", [(0.060 * s, -0.030 * s), (0.078 * s, -0.020 * s), (0.078 * s, 0.020 * s), (0.066 * s, 0.030 * s), (0.055 * s, 0.018 * s)], q, n=16, rot=rt, smooth=False)
		sphere(p, "lens", 1.0, q + d * 0.008 * s, scale=(0.056 * s, 0.056 * s, 0.022 * s), rot=rt, seg=14, rings=7)
		sphere(p, "white", 0.012 * s, q + d * 0.030 * s + V(-0.018 * s, 0, 0.014 * s), seg=6, rings=4)
	tube(p, "brass_old", [c + V(-gap * 0.45, 0, 0) + d * 0.01, c + V(gap * 0.45, 0, 0) + d * 0.01], 0.016 * s, n=6)


def lantern_big(p, top, s=1.0):
	"""the hand lantern: round caged glass under a brass cap; top = where the hand holds it"""
	t = V(top)
	torus(p, "brass", 0.060 * s, 0.010 * s, t - V(0, 0, 0.055 * s), rot=(90, 0, 90), seg=16, segr=5)
	c = t - V(0, 0, 0.36 * s)
	lathe(p, "brass_old", [(0.0, 0.0), (0.085 * s, 0.0), (0.095 * s, 0.02 * s), (0.080 * s, 0.045 * s), (0.0, 0.045 * s)], c, n=14, smooth=False)
	lathe(p, "glass", [(0.060 * s, 0.045 * s), (0.095 * s, 0.085 * s), (0.100 * s, 0.13 * s), (0.085 * s, 0.185 * s), (0.055 * s, 0.205 * s)], c, n=16)
	for k in range(6):
		a = k * math.pi / 3
		tube(p, "brass", [c + V(math.cos(a) * r_ * s, math.sin(a) * r_ * s, z * s) for r_, z in ((0.075, 0.035), (0.104, 0.085), (0.109, 0.13), (0.093, 0.185), (0.06, 0.215))], 0.0085 * s, n=4)
	torus(p, "brass", 0.107 * s, 0.009 * s, c + V(0, 0, 0.12 * s), seg=18, segr=4)
	lathe(p, "brass", [(0.080 * s, 0.200 * s), (0.085 * s, 0.215 * s), (0.055 * s, 0.245 * s), (0.030 * s, 0.255 * s), (0.030 * s, 0.280 * s), (0.0, 0.285 * s)], c, n=14, smooth=False)
	return c + V(0, 0, 0.12 * s)


def pouch(p, c, w, h, d, rot=0.0, mat="leather"):
	c = V(c)
	M = Euler((0, 0, math.radians(rot))).to_matrix()
	box(p, mat, (w, d, h), c, (0, 0, rot), bevel=0.018)
	box(p, mat, (w * 1.08, d * 1.15, h * 0.42), c + V(0, 0, h * 0.32), (0, 0, rot), bevel=0.018, tint=0.8)
	box(p, "brass", (w * 0.20, 0.016, h * 0.22), c + M @ V(0, -d * 0.60, h * 0.10), (0, 0, rot), bevel=0.004)


def buckle(p, c, w, h, n=(0, -1, 0)):
	c = V(c)
	for sx in (-1, 1):
		box(p, "brass", (0.018, 0.026, h), c + V(sx * w / 2, 0, 0), bevel=0.005)
	for sz in (-1, 1):
		box(p, "brass", (w + 0.018, 0.026, 0.018), c + V(0, 0, sz * h / 2), bevel=0.005)
	box(p, "brass_old", (w * 0.55, 0.020, 0.014), c + V(w * 0.10, -0.004, 0), bevel=0.003)


def walk_spec(step=26, knee=34, swing=22, elbow=18, bob=0.035, sway=4.0, extra_walk=None, extra_idle=None):
	"""walk with knees and elbows, and an idle that breathes and looks about"""
	w = {}
	for nm, o in (("L", 0.0), ("R", 0.5)):
		w["leg_" + nm] = lambda ph, o=o: (None, (S(ph, step, o) + 3, 0, 0), None)
		w["shin_" + nm] = lambda ph, o=o: (None, (max(0.0, C(ph, knee, o)) * -1.0 - 3, 0, 0), None)
		w["arm_" + nm] = lambda ph, o=o: (None, (-S(ph, swing, o), 0, 0), None)
		w["fore_" + nm] = lambda ph, o=o: (None, (elbow + S(ph, elbow * 0.6, o + 0.5), 0, 0), None)
	w["body"] = lambda ph: ((0, 0, abs(S(ph, bob, 0.25)) - bob * 0.3), (-3, S(ph, 2.0), S(ph, sway)), None)
	w["head"] = lambda ph: (None, (3 + S(ph * 2, 2.0), 0, -S(ph, sway)), None)
	i = {"body": lambda ph: ((0, 0, S(ph, 0.006)), None, (1 + S(ph, 0.006), 1 + S(ph, 0.010), 1 + S(ph, 0.008))),
		"head": lambda ph: (None, (S(ph, 2.0, 0.1), 0, S(ph, 9, 0.2) + S(ph * 2, 4)), None),
		"arm_L": lambda ph: (None, (0, S(ph, 2.0), 0), None), "arm_R": lambda ph: (None, (0, -S(ph, 2.0), 0), None),
		"fore_L": lambda ph: (None, (8, 0, 0), None), "fore_R": lambda ph: (None, (8, 0, 0), None)}
	w.update(extra_walk or {})
	i.update(extra_idle or {})
	return w, i


def limbs(spec):
	"""poses above are written with + for a limb swinging forward or a knee folding back; Blender turns the other way round X"""
	out = {}
	for name, (fr, parts) in spec.items():
		q = {}
		for pn, fn in parts.items():
			if pn[:4] in ("arm_", "fore", "leg_", "shin"):
				def g(ph, fn=fn):
					lo, ro, sc = fn(ph)
					return (lo, (-ro[0], ro[1], ro[2]) if ro else None, sc)
				q[pn] = g
			else:
				q[pn] = fn
		out[name] = (fr, q)
	return out


# ------------------------------------------------------------------ the Keeper
OSK = {
	"coat_navy": ((0.62, 0.36, 0.12), 0.85, 0.0, None, 0, 0.2), "beard": ((0.72, 0.36, 0.14), 0.9, 0.0, None, 0, 0.15),
	"cap_cloth": ((0.30, 0.34, 0.24), 0.9, 0.0, None, 0, 0.15), "lining": ((0.30, 0.20, 0.13), 0.9, 0.0, None, 0, 0.1),
	"knit_cream": ((0.28, 0.42, 0.44), 0.95, 0.0, None, 0, 0.1), "cloth_trim": ((0.80, 0.70, 0.50), 0.85, 0.0, None, 0, 0.1),
}


def osk():
	"""Osk of Heron Point: the same trade, another man. Ginger where the Keeper is white, in an old mustard coat"""
	was = {k: kit.PAL[k] for k in OSK if k in kit.PAL}
	kit.PAL.update(OSK)
	keeper("osk")
	kit.PAL.update(was)


def keeper(name="keeper"):
	reset(400)
	part("root")
	hip = 0.54
	for sd, nm in ((-1, "L"), (1, "R")):
		x = sd * 0.155
		part("leg_" + nm, "root", (x, 0, hip))
		tube("leg_" + nm, "grey_cloth", [(x, 0, hip + 0.04), (x * 1.04, -0.012, hip - 0.10), (x, 0, 0.29)], [0.135, 0.140, 0.118], n=10)
		part("shin_" + nm, "leg_" + nm, (x, 0, 0.32))
		tube("shin_" + nm, "grey_cloth", [(x, -0.004, 0.34), (x, 0.004, 0.26), (x, 0.012, 0.21)], [0.118, 0.130, 0.105], n=10, tint=0.92)
		torus("shin_" + nm, "grey_cloth", 0.100, 0.026, (x, 0.02, 0.245), seg=14, segr=5, tint=0.8)
		boots("shin_" + nm, x, 1.22)
	part("body", "root", (0, 0, hip))
	b = "body"
	lathe(b, "coat_navy", [(0.0, 0.50), (0.33, 0.50), (0.39, 0.60), (0.415, 0.74), (0.405, 0.88), (0.415, 1.02), (0.36, 1.15), (0.22, 1.23), (0.0, 1.24)], n=26, scale=(1.0, 0.80, 1.0))
	cloth(b, "coat_navy", [(0.405, 0.76), (0.44, 0.62), (0.50, 0.48), (0.57, 0.345)], -76, 256, 9, 0.032, 1.0, 0.84, nu=60, trim="cloth_trim", trim_r=0.015, back="lining", ragged=0.012)
	# front of the coat: lapels, two rows of buttons
	for sx in (-1, 1):
		slab(b, "lining", [V(sx * 0.055, -0.350, 0.97), V(sx * 0.125, -0.338, 1.09), V(sx * 0.185, -0.250, 1.20)], (sx * 0.15, -1, 0.25), [0.06, 0.125, 0.10], 0.022, 0, 1.1)
		tube(b, "cloth_trim", [V(sx * 0.082, -0.372, 0.965), V(sx * 0.185, -0.352, 1.075), V(sx * 0.235, -0.262, 1.19)], 0.010, n=4)
		for k in range(4):
			z = 0.98 - k * 0.075 if k < 2 else 0.68 - (k - 2) * 0.12
			y = -0.345 if k < 2 else -0.385 - (k - 2) * 0.045
			sphere(b, "brass", 0.029, (sx * (0.130 if k < 2 else 0.115), y, z), scale=(1, 0.55, 1), seg=10, rings=6)
	# belt with everything he needs
	lathe(b, "leather", [(0.420, 0.715), (0.438, 0.72), (0.438, 0.795), (0.420, 0.80)], n=30, scale=(1.0, 0.81, 1.0), tint=1.05)
	buckle(b, (0.0, -0.366, 0.757), 0.125, 0.105)
	pouch(b, (-0.275, -0.295, 0.66), 0.185, 0.185, 0.10, 36)
	pouch(b, (0.365, -0.180, 0.68), 0.12, 0.14, 0.08, -62)
	torus(b, "brass", 0.045, 0.011, (-0.135, -0.400, 0.645), rot=(84, 0, 10), seg=14, segr=5)
	lathe(b, "brass", [(0.0, 0.10), (0.018, 0.10), (0.035, 0.08), (0.040, 0.03), (0.055, 0.0), (0.0, 0.0)], (0.215, -0.360, 0.60), n=12)
	tube(b, "leather", [(0.40, -0.13, 1.10), (0.26, -0.305, 1.03), (0.02, -0.375, 0.93), (-0.22, -0.330, 0.78)], [0.030] * 4, n=6)
	buckle(b, (0.115, -0.392, 0.965), 0.06, 0.07)
	# cape, collar, roll-neck
	cp = cloth(b, "coat_navy", [(0.215, 1.265), (0.33, 1.215), (0.45, 1.12), (0.525, 1.00), (0.575, 0.885)], -52, 232, 7, 0.022, 1.0, 0.80, nu=54, trim="cloth_trim", trim_r=0.016, back="lining", ragged=0.010)
	for ang, sg in ((-36, 1), (64, 1)):
		a = math.radians(ang)
		n_ = V(math.cos(a), math.sin(a) * 0.80, 0.30).normalized()
		t_ = V(-math.sin(a), math.cos(a) * 0.8, 0).normalized()
		wave(b, V(math.cos(a) * 0.545, math.sin(a) * 0.545 * 0.80, 1.045), t_, n_.cross(t_) * (1 if n_.cross(t_).z > 0 else -1), 0.10, "cream", 0.016)
	cloth(b, "lining", [(0.200, 1.215), (0.245, 1.265), (0.300, 1.335)], -58, 238, 3, 0.008, 1.0, 0.86, nu=34, trim="cloth_trim", trim_r=0.013, back="coat_navy")
	for k in range(4):
		torus(b, "knit_cream", 0.165 + 0.012 * (k % 2), 0.033, (0, -0.015, 1.195 + k * 0.038), seg=20, segr=6, tint=1.0 - 0.06 * (k % 2))
	# the coil of rope over his shoulder
	for k in range(5):
		pts = []
		for i in range(21):
			a = i / 20 * 2 * math.pi
			u, v = math.cos(a) * (0.100 + 0.020 * k), math.sin(a) * (0.275 - 0.018 * k)
			pts.append(V(-0.42 + 0.044 * k + 0.13 * math.sin(a) * 0.55, 0.015 + u * 1.25, 1.035 + v) + V(-0.04 * math.cos(a), 0, 0))
		tube(b, "rope", pts, [0.027 + 0.005 * math.sin(i * 1.9) for i in range(21)], n=6, tint=rnd(0.85, 1.1))
	torus(b, "rope", 0.075, 0.030, (-0.475, -0.02, 0.86), rot=(0, 75, 0), seg=12, segr=6)
	# head
	part("head", "body", (0, 0, 1.27))
	h = "head"
	hc = V(0, -0.035, 1.505)
	sphere(h, "skin", 0.215, hc, scale=(1.0, 0.95, 1.06), seg=20, rings=14)
	sphere(h, "skin", 0.052, hc + V(0, -0.218, -0.012), scale=(1.0, 0.95, 0.85), seg=10, rings=7, tint=0.93)
	for sx in (-1, 1):
		e = hc + V(sx * 0.080, -0.182, 0.050)
		sphere(h, "white", 0.036, e, scale=(1.1, 0.55, 0.72), seg=10, rings=7)
		sphere(h, "eye_dark", 0.020, e + V(-sx * 0.004, -0.016, 0.0), seg=8, rings=6)
		for k in range(3):
			lock(h, "beard", bez(e + V(-sx * 0.035, -0.015, 0.036), e + V(sx * 0.012 * k, -0.036, 0.062), e + V(sx * (0.045 + 0.012 * k), -0.002, 0.030 + 0.012 * k), 4), 0.020, 5, 1.0)
		sphere(h, "skin", 0.048, hc + V(sx * 0.212, 0.0, -0.005), scale=(0.5, 0.85, 1.1), seg=8, rings=6, tint=0.92)
		sphere(h, "knit_red", 0.035, hc + V(sx * 0.118, -0.165, -0.025), scale=(1, 0.45, 0.75), seg=8, rings=5, tint=0.95)
	# beard and moustache in thick locks
	for layer, (n, r_, L, y0, zz) in enumerate(((11, 0.200, 0.235, 0.0, -0.045), (9, 0.186, 0.285, -0.035, -0.075), (7, 0.150, 0.290, -0.075, -0.085))):
		for k in range(n):
			u = (k / (n - 1) - 0.5) * 2
			a = -math.pi / 2 + u * (1.45 - 0.28 * layer)
			root = hc + V(math.cos(a) * r_, math.sin(a) * r_ * 0.96 + y0 * 0.3, zz)
			tip = hc + V(math.cos(a) * r_ * (0.72 - 0.10 * layer), math.sin(a) * r_ * 1.08 - 0.035 * layer, zz - L * (1 - 0.38 * abs(u)))
			lock(h, "beard", bez(root, (root + tip) / 2 + V(math.cos(a) * 0.055, -0.060, 0.015), tip, 6), 0.050, 6, rnd(0.88, 1.06))
	for sx in (-1, 1):
		for k in range(3):
			lock(h, "beard", bez(hc + V(sx * 0.012, -0.226, -0.058), hc + V(sx * (0.070 + 0.015 * k), -0.262, -0.060 - 0.022 * k), hc + V(sx * (0.150 - 0.010 * k), -0.185, -0.105 - 0.030 * k), 5), 0.030, 5, 1.04)
	for k in range(17):
		a = math.radians(-18 + 216 * k / 16)
		d = V(math.cos(a), math.sin(a), 0)
		curl(h, "beard", hc + V(d.x * 0.195, d.y * 0.195, 0.075 - 0.02 * (k % 2)), V(d.x, d.y, -0.55), 0.150, 0.040, 0.7, 0.026, 5, k * 1.3)
	# cap and goggles
	lathe(h, "cap_cloth", [(0.205, 0.095), (0.222, 0.115), (0.225, 0.175), (0.255, 0.215), (0.262, 0.245), (0.235, 0.285), (0.14, 0.315), (0.0, 0.322)], hc, n=22, scale=(1.0, 1.02, 1.0))
	for k in range(8):
		a = k * math.pi / 4 + 0.39
		tube(h, "cloth_trim", [hc + V(math.cos(a) * r_, math.sin(a) * r_ * 1.02, z) for r_, z in ((0.264, 0.246), (0.238, 0.289), (0.145, 0.319), (0.03, 0.326))], 0.0055, n=4)
	sphere(h, "brass", 0.024, hc + V(0, 0, 0.326), seg=8, rings=5)
	lathe(h, "leather", [(0.226, 0.120), (0.234, 0.122), (0.234, 0.165), (0.226, 0.168)], hc, n=24, scale=(1.0, 1.02, 1.0))
	slab(h, "cap_cloth", [hc + V(-0.185, -0.155, 0.112), hc + V(-0.10, -0.262, 0.098), hc + V(0, -0.296, 0.094), hc + V(0.10, -0.262, 0.098), hc + V(0.185, -0.155, 0.112)], (0, -0.18, 1), [0.05, 0.10, 0.12, 0.10, 0.05], 0.022, 0, 0.75)
	goggles(h, hc + V(0, -0.222, 0.246), (0, -0.70, 0.72), 0.088, 1.0)
	# arms
	for sd, nm in ((-1, "L"), (1, "R")):
		sh = V(sd * 0.415, 0.0, 1.085)
		part("arm_" + nm, "body", sh)
		el = sh + V(sd * 0.095, 0.015, -0.255)
		hd = el + V(sd * 0.030, -0.040, -0.265)
		tube("arm_" + nm, "coat_navy", [sh + V(-sd * 0.03, 0, 0.05), sh.lerp(el, 0.45) + V(sd * 0.02, 0, 0), el], [0.125, 0.128, 0.115], n=10)
		part("fore_" + nm, "arm_" + nm, el)
		tube("fore_" + nm, "coat_navy", [el + V(0, 0, 0.02), el.lerp(hd, 0.30)], [0.115, 0.112], n=10, tint=0.95)
		for k in range(4):
			q = el.lerp(hd, 0.32 + 0.085 * k)
			torus("fore_" + nm, "knit_cream", 0.092 + 0.010 * (k % 2) - 0.004 * k, 0.034, q, rot=rot_to(hd - el), seg=16, segr=6, tint=1.0 - 0.07 * (k % 2))
		tube("fore_" + nm, "leather", [el.lerp(hd, 0.62), el.lerp(hd, 0.90)], [0.076, 0.062], n=10, tint=0.85)
		torus("fore_" + nm, "lining", 0.074, 0.013, el.lerp(hd, 0.78), rot=rot_to(hd - el), seg=14, segr=4)
		fist("fore_" + nm, hd + V(0, -0.005, -0.015), 1.22, "leather", None, sd)
		if nm == "R":
			lp = lantern_big("fore_R", hd + V(0, -0.012, -0.075), 1.02)
			marker("lamp", tuple(lp), "fore_R")
	build_objects()
	run, _ = walk_spec(38, 66, 34, 58, 0.060, 7.0, extra_walk={"body": lambda ph: ((0, 0, abs(S(ph, 0.075, 0.25)) - 0.02), (13, S(ph, 3.0), S(ph, 7)), None), "head": lambda ph: (None, (-9 + S(ph * 2, 2.0), 0, -S(ph, 7)), None),
		"arm_R": lambda ph: (None, (34 + S(ph, 16, 0.5), 0, -8), None), "fore_R": lambda ph: (None, (46 + S(ph, 10, 0.3), 0, 0), None)})
	walk, idle = walk_spec(24, 30, 18, 14, 0.030, 4.5, extra_walk={"fore_R": lambda ph: (None, (10 + S(ph, 5, 0.5), 0, 0), None)})
	kneel = {"body": lambda ph: ((0, 0.0, -0.24), (22 + S(ph, 2), 0, 0), None), "leg_L": lambda ph: ((0, 0, -0.24), (74, 0, 0), None), "shin_L": lambda ph: (None, (-78, 0, 0), None),
		"leg_R": lambda ph: ((0, 0.02, -0.24), (-4, 0, 0), None), "shin_R": lambda ph: (None, (-84, 0, 0), None),
		"arm_L": lambda ph: (None, (28 + S(ph, 14), 0, 18), None), "fore_L": lambda ph: (None, (48 + S(ph, 22), 0, 0), None),
		"arm_R": lambda ph: (None, (34, 0, -14), None), "fore_R": lambda ph: (None, (30, 0, 0), None), "head": lambda ph: (None, (12 + S(ph, 3), 0, S(ph, 4)), None)}
	cheer = {"arm_R": lambda ph: (None, (0, -128 - S(ph * 2, 8), 0), None), "fore_R": lambda ph: (None, (12, -20, 0), None), "arm_L": lambda ph: (None, (0, 24 + S(ph, 6), 0), None), "fore_L": lambda ph: (None, (60, 0, 0), None),
		"body": lambda ph: ((0, 0, abs(S(ph, 0.07))), (-5, 0, S(ph, 4)), None), "head": lambda ph: (None, (-12, 0, S(ph, 6)), None)}
	point = {"arm_L": lambda ph: (None, (86 + S(ph, 2), 0, 14), None), "fore_L": lambda ph: (None, (4, 0, 0), None), "fore_R": lambda ph: (None, (10, 0, 0), None),
		"head": lambda ph: (None, (-2, 0, 10 + S(ph, 3)), None), "body": lambda ph: ((0, 0, S(ph, 0.005)), (0, 0, 8), None)}
	anims(limbs({"walk": (18, walk), "run": (13, run), "idle": (72, idle), "fix": (16, kneel), "cheer": (18, cheer), "point": (30, point)}), n=16)
	export(name, ao_dist=0.22, ao_k=0.55)


# ------------------------------------------------------------------ the girl
def girl():
	reset(410)
	part("root")
	hip = 0.46
	for sd, nm in ((-1, "L"), (1, "R")):
		x = sd * 0.105
		part("leg_" + nm, "root", (x, 0, hip))
		tube("leg_" + nm, "grey_cloth", [(x, 0, hip + 0.03), (x * 1.05, 0, hip - 0.055), (x * 1.08, 0, hip - 0.115)], [0.098, 0.105, 0.102], n=10)
		torus("leg_" + nm, "grey_cloth", 0.092, 0.016, (x * 1.08, 0, hip - 0.112), seg=12, segr=5, tint=0.8)
		tube("leg_" + nm, "skin", [(x, 0, hip - 0.09), (x, 0, 0.27)], [0.062, 0.056], n=9)
		part("shin_" + nm, "leg_" + nm, (x, 0, 0.285))
		tube("shin_" + nm, "skin", [(x, 0, 0.29), (x, 0.004, 0.21)], [0.057, 0.058], n=9)
		for k in range(3):
			torus("shin_" + nm, "sock", 0.063 + 0.006 * (k == 2), 0.021, (x, 0.018, 0.205 + k * 0.022), seg=12, segr=5, tint=1.0 - 0.08 * (k % 2))
		boots("shin_" + nm, x, 0.86)
	part("body", "root", (0, 0, hip))
	b = "body"
	lathe(b, "yellow", [(0.0, 0.46), (0.20, 0.46), (0.235, 0.56), (0.245, 0.68), (0.240, 0.80), (0.225, 0.91), (0.15, 0.985), (0.0, 0.99)], n=22, scale=(1.0, 0.84, 1.0))
	cloth(b, "yellow", [(0.242, 0.66), (0.285, 0.56), (0.345, 0.455), (0.400, 0.365)], -68, 248, 7, 0.030, 1.0, 0.90, nu=52, trim=None, back="yellow_pale", ragged=0.010)
	cloth(b, "scarf_teal", [(0.3830, 0.400), (0.4085, 0.360)], -66, 246, 7, 0.030, 1.0, 0.90, nu=52, ragged=0.012, phase=0.0)
	# buttoned front, belt, bag, compass, spyglass
	tube(b, "yellow_pale", [(0.035, -0.196, 0.93), (0.030, -0.212, 0.80), (0.030, -0.210, 0.68)], 0.014, n=5)
	for k in range(3):
		sphere(b, "brass", 0.018, (0.062, -0.214, 0.90 - k * 0.085), scale=(1, 0.6, 1), seg=8, rings=5)
	lathe(b, "leather", [(0.246, 0.615), (0.262, 0.62), (0.262, 0.675), (0.246, 0.68)], n=26, scale=(1.0, 0.86, 1.0), tint=1.05)
	buckle(b, (0.025, -0.234, 0.648), 0.075, 0.075)
	pouch(b, (-0.205, -0.175, 0.565), 0.135, 0.145, 0.075, 42)
	cyl(b, "brass", 0.044, 0.018, (-0.085, -0.262, 0.545), n=16, rot=(84, 0, 0), bevel=0.005)
	cyl(b, "cream", 0.034, 0.020, (-0.085, -0.264, 0.545), n=14, rot=(84, 0, 0))
	tube(b, "brass", [(-0.085, -0.258, 0.62), (-0.085, -0.268, 0.585)], 0.007, n=4)
	for k, (r_, z0, z1) in enumerate(((0.034, 0.44, 0.53), (0.029, 0.53, 0.61), (0.024, 0.61, 0.68))):
		cyl(b, "brass" if k % 2 == 0 else "brass_old", r_, z1 - z0, (0.225, -0.165, z0), n=12, rot=(6, 0, 0), bevel=0.004)
		torus(b, "brass", r_ + 0.003, 0.006, (0.225, -0.165, z0 + 0.012), seg=12, segr=4)
	tube(b, "leather", [(0.20, -0.09, 0.95), (0.12, -0.195, 0.88), (-0.05, -0.222, 0.77), (-0.19, -0.185, 0.66)], [0.018] * 4, n=5)
	# hood lying on her back and round her shoulders
	cloth(b, "yellow", [(0.150, 0.985), (0.235, 1.015), (0.300, 1.00), (0.310, 0.945), (0.270, 0.905)], -48, 228, 3, 0.014, 1.0, 0.92, nu=34, back="yellow_pale")
	sphere(b, "yellow", 1.0, (0, 0.215, 0.935), scale=(0.200, 0.105, 0.125), seg=14, rings=9, tint=0.94)
	wave(b, (0, 0.262, 0.72), (1, 0, 0), (0, 0.05, 1), 0.105, "scarf_teal", 0.015)
	# scarf, wrapped twice, ends flying
	for k, (r_, z, th) in enumerate(((0.150, 0.985, 0.052), (0.165, 1.025, 0.050), (0.140, 1.060, 0.044))):
		pts = [V(math.cos(a) * r_, math.sin(a) * r_ * 0.94 - 0.012, z + 0.018 * math.sin(a * 2 + k * 2)) for a in [i / 20 * 2 * math.pi for i in range(21)]]
		tube(b, "scarf_teal", pts, [th * (1 + 0.10 * math.sin(i * 1.7 + k)) for i in range(21)], n=7, tint=[1.0, 1.15, 0.92][k])
	for q, m in (((0.105, -0.165, 1.005), ((0.135, -0.245, 0.90), (0.115, -0.262, 0.765))), ((0.045, -0.170, 1.00), ((0.030, -0.250, 0.91), (0.045, -0.262, 0.82)))):
		pts = bez(q, m[0], m[1], 5)
		slab(b, "scarf_teal", pts, (0.1, -1, 0.15), [0.075, 0.090, 0.095, 0.098, 0.098, 0.098], 0.020, 0, 1.08)
		e, d = pts[-1], (pts[-1] - pts[-2]).normalized()
		slab(b, "cream", [e - d * 0.028, e - d * 0.010], (0.1, -1, 0.15), 0.100, 0.026, 0, 1.0)
		for k in range(5):
			tube(b, "cream", [e + V((k - 2) * 0.020, -0.008, 0), e + V((k - 2) * 0.021, -0.008, -0.038)], [0.0080, 0.0060], n=4)
	# head
	part("head", "body", (0, 0, 1.05))
	h = "head"
	hc = V(0, -0.025, 1.275)
	sphere(h, "skin", 0.222, hc, scale=(1.0, 0.95, 1.0), seg=22, rings=15)
	sphere(h, "skin", 0.11, hc + V(0, -0.075, -0.130), scale=(1.15, 1.0, 0.75), seg=12, rings=8)
	sphere(h, "skin", 0.026, hc + V(0, -0.218, -0.028), seg=8, rings=6, tint=0.94)
	for sx in (-1, 1):
		e = hc + V(sx * 0.082, -0.186, 0.026)
		sphere(h, "white", 0.047, e, scale=(0.92, 0.42, 1.08), rot=(0, 0, sx * 18), seg=12, rings=8)
		sphere(h, "iris", 0.031, e + V(-sx * 0.002, -0.013, -0.002), scale=(1, 0.5, 1.1), seg=10, rings=7)
		sphere(h, "eye_dark", 0.019, e + V(-sx * 0.002, -0.021, -0.002), scale=(1, 0.6, 1.1), seg=8, rings=6)
		sphere(h, "white", 0.0095, e + V(0.012, -0.030, 0.016), seg=6, rings=4)
		tube(h, "hair", [e + V(-sx * 0.040, -0.006, 0.040), e + V(sx * 0.005, -0.016, 0.054), e + V(sx * 0.046, 0.010, 0.036)], [0.008, 0.010, 0.005], n=4, tint=0.6)
		tube(h, "hair", [e + V(-sx * 0.040, -0.008, 0.074), e + V(sx * 0.006, -0.016, 0.092), e + V(sx * 0.050, 0.014, 0.078)], [0.009, 0.012, 0.005], n=4)
		sphere(h, "knit_red", 0.034, hc + V(sx * 0.130, -0.160, -0.048), scale=(1, 0.40, 0.7), seg=8, rings=5, tint=1.35)
		sphere(h, "skin", 0.042, hc + V(sx * 0.216, 0.005, -0.018), scale=(0.5, 0.85, 1.1), seg=8, rings=6, tint=0.93)
		for k in range(3):
			sphere(h, "hair_light", 0.0048, hc + V(sx * (0.050 + 0.022 * k), -0.212 + 0.008 * k, -0.040 + 0.012 * (k % 2)), seg=4, rings=3)
	sphere(h, "mouth", 1.0, hc + V(0, -0.205, -0.092), scale=(0.046, 0.018, 0.026), seg=12, rings=7)
	box(h, "white", (0.062, 0.014, 0.012), hc + V(0, -0.217, -0.077), bevel=0.004)
	# hair: a swept-back cap of locks, a fringe, a wild ponytail
	sphere(h, "hair", 0.232, hc + V(0, 0.030, 0.032), scale=(1.0, 0.98, 0.98), seg=18, rings=12, tint=0.72)
	tie = hc + V(0.0, 0.135, 0.235)
	for k in range(20):
		a = math.radians(-168 + 336 * k / 19 + 90)
		d = V(math.cos(a), math.sin(a), 0)
		lo = hc + V(d.x * 0.222, d.y * 0.215 + 0.018, 0.075 if d.y < -0.2 else -0.055 - 0.035 * (k % 2))
		mid = hc + V(d.x * 0.205, d.y * 0.19 + 0.040, 0.205)
		lock(h, "hair" if k % 3 else "hair_light", list(reversed(bez(lo, mid + V(d.x, d.y, 0) * 0.045, tie, 7))), 0.050, 6)
	for sx, y, L in ((-1, -0.198, 0.115), (-0.45, -0.222, 0.075), (0.55, -0.220, 0.085), (1, -0.192, 0.125)):
		curl(h, "hair_light" if sx > 0 else "hair", hc + V(sx * 0.115, y + 0.015, 0.125), V(sx * 0.50, -0.30, -0.75), L, 0.026, 0.8, 0.030, 5, sx * 2)
	for sx in (-1, 1):
		for k in range(3):
			curl(h, "hair" if k % 2 else "hair_light", hc + V(sx * 0.205, -0.055 + 0.055 * k, 0.030), V(sx * 0.35, -0.10, -1), 0.175 - 0.02 * k, 0.030, 0.9, 0.034, 5, k * 2.1 + sx)
	torus(h, "brass", 0.058, 0.018, tie + V(0, 0.018, 0.020), rot=(-38, 0, 0), seg=14, segr=6)
	g = math.pi * (3 - math.sqrt(5))
	for k in range(17):
		zz = 1 - (k + 0.5) / 17 * 1.35
		rr = math.sqrt(max(0, 1 - zz * zz))
		d = V(math.cos(g * k) * rr, math.sin(g * k) * rr * 0.9 + 0.40, zz + 0.10).normalized()
		curl(h, "hair" if k % 3 else "hair_light", tie + V(0, 0.030, 0.040) + d * 0.030, d, 0.235 * rnd(0.8, 1.15), 0.044, 0.85, 0.055, 6, k * 1.7)
	# goggles on her hair
	pts = [hc + V(math.cos(a) * 0.246, math.sin(a) * 0.238 + 0.012, 0.128 + 0.050 * -math.sin(a)) for a in [i / 24 * 2 * math.pi for i in range(25)]]
	tube(h, "leather", pts, 0.019, n=5)
	goggles(h, hc + V(0, -0.232, 0.205), (0, -0.80, 0.62), 0.084, 0.98)
	# arms
	for sd, nm in ((-1, "L"), (1, "R")):
		sh = V(sd * 0.232, 0.0, 0.905)
		part("arm_" + nm, "body", sh)
		el = sh + V(sd * 0.082, 0.008, -0.170)
		hd = el + V(sd * 0.030, -0.030, -0.190)
		tube("arm_" + nm, "yellow", [sh + V(-sd * 0.02, 0, 0.030), sh.lerp(el, 0.5) + V(sd * 0.012, 0, 0), el], [0.082, 0.092, 0.090], n=10)
		wave("arm_" + nm, sh.lerp(el, 0.48) + V(sd * 0.098, -0.02, 0), (0, sd * 1.0, 0), (0, 0, 1), 0.052, "scarf_teal", 0.011)
		part("fore_" + nm, "arm_" + nm, el)
		tube("fore_" + nm, "yellow", [el + V(0, 0, 0.012), el.lerp(hd, 0.30)], [0.090, 0.092], n=10, tint=0.96)
		tube("fore_" + nm, "yellow_pale", [el.lerp(hd, 0.26), el.lerp(hd, 0.33), el.lerp(hd, 0.55), el.lerp(hd, 0.60)], [0.090, 0.105, 0.108, 0.088], n=12)
		tube("fore_" + nm, "leather", [el.lerp(hd, 0.55), el.lerp(hd, 0.95)], [0.050, 0.046], n=8, tint=0.85)
		fist("fore_" + nm, hd + V(0, -0.004, -0.010), 0.86, "leather", "skin", sd)
	# things that only appear while she uses them
	hr = V(0.232 + 0.112, -0.022, 0.905 - 0.36)
	part("scope", "fore_R", hr)
	for k, (r_, z0, z1) in enumerate(((0.050, -0.30, -0.17), (0.041, -0.17, -0.05), (0.033, -0.05, 0.07))):
		cyl("scope", "brass" if k % 2 == 0 else "brass_old", r_, z1 - z0, hr + V(0, 0, z0), n=12, bevel=0.005)
	cyl("scope", "lens", 0.042, 0.01, hr + V(0, 0, -0.306), n=12)
	part("trowel", "fore_R", hr)
	tube("trowel", "wood", [hr + V(0, 0, -0.02), hr + V(0, -0.01, -0.14)], [0.020, 0.018], n=6)
	slab("trowel", "steel", [hr + V(0, -0.012, -0.14), hr + V(0, -0.022, -0.23), hr + V(0, -0.030, -0.31)], (0, -1, 0.1), [0.07, 0.085, 0.01], 0.012)
	part("rod", "fore_R", hr)
	tube("rod", "wood_pale", [hr + V(0, 0.02, 0.10), hr + V(0, -0.05, -0.30), hr + V(0, -0.10, -0.75), hr + V(0, -0.10, -1.15)], [0.020, 0.016, 0.011, 0.006], n=6)
	cyl("rod", "brass", 0.036, 0.05, hr + V(-0.025, -0.045, -0.10), n=10, rot=(0, 90, 0))
	tube("rod", "rope", [hr + V(0, -0.10, -1.15), hr + V(0, 0.30, -1.20), hr + V(0, 0.85, -1.18)], 0.004, n=3)
	build_objects()
	gone = lambda ph: (None, None, (0.001, 0.001, 0.001))
	here = lambda ph: (None, None, (1, 1, 1))
	hide = {"scope": gone, "trowel": gone, "rod": gone}
	walk, idle = walk_spec(30, 44, 30, 26, 0.040, 6.0, extra_walk=hide, extra_idle=hide)
	run, _ = walk_spec(44, 78, 46, 62, 0.075, 8.0, extra_walk=dict(hide, **{"body": lambda ph: ((0, 0, abs(S(ph, 0.085, 0.25)) - 0.02), (15, S(ph, 3.0), S(ph, 8)), None), "head": lambda ph: (None, (-11 + S(ph * 2, 2.5), 0, -S(ph, 8)), None)}))
	point = dict(hide, **{"arm_R": lambda ph: (None, (92 + S(ph, 3), 0, -10), None), "fore_R": lambda ph: (None, (4, 0, 0), None), "head": lambda ph: (None, (-6, 0, -10), None),
		"body": lambda ph: ((0, 0, abs(S(ph * 2, 0.012))), (0, 0, -6), None), "fore_L": lambda ph: (None, (20, 0, 0), None)})
	scope = dict(hide, **{"arm_R": lambda ph: (None, (86, 0, -26), None), "fore_R": lambda ph: (None, (26, 0, -18), None), "arm_L": lambda ph: (None, (66, 0, 22), None), "fore_L": lambda ph: (None, (56, 0, 24), None),
		"head": lambda ph: (None, (-6, 0, S(ph, 5)), None), "body": lambda ph: (None, (-3, 0, S(ph, 7)), None), "scope": here})
	cheer = dict(hide, **{"arm_L": lambda ph: (None, (0, 138 + S(ph * 2, 10), 0), None), "arm_R": lambda ph: (None, (0, -138 - S(ph * 2, 10), 0), None), "fore_L": lambda ph: (None, (16, 0, 0), None), "fore_R": lambda ph: (None, (16, 0, 0), None),
		"body": lambda ph: ((0, 0, abs(S(ph, 0.11))), (-4, 0, S(ph, 5)), None), "head": lambda ph: (None, (-10, 0, S(ph, 8)), None),
		"leg_L": lambda ph: ((0, 0, abs(S(ph, 0.11))), None, None), "leg_R": lambda ph: ((0, 0, abs(S(ph, 0.11))), None, None)})
	low = 0.20
	dig = dict(hide, **{"body": lambda ph: ((0, 0, -low), (24 + S(ph, 7), 0, 0), None), "leg_L": lambda ph: ((0, 0, -low), (76, 0, 0), None), "shin_L": lambda ph: (None, (-80, 0, 0), None),
		"leg_R": lambda ph: ((0, 0.02, -low), (-2, 0, 0), None), "shin_R": lambda ph: (None, (-86, 0, 0), None), "head": lambda ph: (None, (10, 0, S(ph, 5)), None),
		"arm_R": lambda ph: (None, (26 + S(ph, 24), 0, -10), None), "fore_R": lambda ph: (None, (26 + S(ph, 26, 0.2), 0, 0), None), "arm_L": lambda ph: (None, (34, 0, 16), None), "fore_L": lambda ph: (None, (18, 0, 0), None), "trowel": here})
	up = lambda ph: math.sin(min(1.0, ph) * math.pi)
	pick = dict(hide, **{"body": lambda ph: ((0, 0.03 * up(ph), -0.10 * up(ph)), (58 * up(ph), 0, 0), None), "head": lambda ph: (None, (-14 * up(ph), 0, 0), None),
		"arm_R": lambda ph: (None, (30 * up(ph), 0, 0), None), "fore_R": lambda ph: (None, (18 * up(ph), 0, 0), None), "arm_L": lambda ph: (None, (-26 * up(ph), 0, 0), None),
		"leg_L": lambda ph: ((0, 0, -0.06 * up(ph)), (26 * up(ph), 0, 0), None), "shin_L": lambda ph: (None, (-44 * up(ph), 0, 0), None), "leg_R": lambda ph: ((0, 0, -0.06 * up(ph)), (14 * up(ph), 0, 0), None), "shin_R": lambda ph: (None, (-34 * up(ph), 0, 0), None)})
	cast = dict(hide, **{"arm_R": lambda ph: (None, (40 + S(ph, 5), 0, -8), None), "fore_R": lambda ph: (None, (62 + S(ph, 7, 0.1), 0, 0), None), "arm_L": lambda ph: (None, (36, 0, 20), None), "fore_L": lambda ph: (None, (66 + S(ph, 5), 0, 16), None),
		"body": lambda ph: (None, (-3 + S(ph, 2), 0, 0), None), "head": lambda ph: (None, (6 + S(ph, 2), 0, S(ph, 6)), None), "rod": here})
	anims(limbs({"walk": (16, walk), "run": (12, run), "idle": (64, idle), "point": (24, point), "scope": (56, scope), "cheer": (16, cheer), "dig": (16, dig), "pick": (17, pick), "cast": (50, cast)}), n=14)
	export("girl", ao_dist=0.20, ao_k=0.55)


# ------------------------------------------------------------------ the seal
def pup():
	"""a stranded seal pup: the same shape in pale baby fur, and no scarf"""
	look = {"seal": ((0.80, 0.78, 0.72), 0.7, 0.0, None, 0, 0.1), "seal_belly": ((0.93, 0.91, 0.86), 0.7, 0.0, None, 0, 0.1),
		"seal_spot": ((0.56, 0.54, 0.52), 0.6, 0.0, None, 0, 0.1)}
	was = {k: kit.PAL[k] for k in look}
	kit.PAL.update(look)
	seal("pup")
	kit.PAL.update(was)


def seal(name="seal"):
	reset(420)
	part("root")
	part("body", "root", (0, 0, 0.0))
	b = "body"
	# a plump pup sitting up: chest in front, haunches trailing back to the tail flippers
	bd = Dome((0, 0.10, 0.27), (0.36, 0.46, 0.31))
	sphere(b, "seal", 1.0, bd.c, scale=tuple(bd.r), seg=24, rings=15)
	ch = Dome((0, -0.05, 0.42), (0.315, 0.285, 0.36))
	sphere(b, "seal", 1.0, ch.c, scale=tuple(ch.r), seg=24, rings=15)
	sphere(b, "seal_belly", 1.0, (0, -0.115, 0.36), scale=(0.265, 0.245, 0.335), seg=20, rings=13)
	g = math.pi * (3 - math.sqrt(5))
	def spots(p, dome, n, lo, size, keep):
		for i in range(n):
			z = 1 - (i + 0.5) / n * (1 - lo)
			r_ = math.sqrt(max(0, 1 - z * z))
			d = V(math.cos(g * i) * r_, math.sin(g * i) * r_, z)
			if not keep(d):
				continue
			q = dome.u(d, 1.003)
			n_ = dome.n(q)
			sphere(p, "seal_spot", 1.0, q, scale=(size * rnd(0.6, 1.3), size * rnd(0.8, 1.7), 0.010), rot=rot_to(n_), seg=7, rings=4, tint=rnd(0.8, 1.3))
	spots(b, bd, 80, -0.35, 0.026, lambda d: d.y > 0.05)
	spots(b, ch, 60, -0.3, 0.022, lambda d: d.y > -0.25)
	for sx in (-1, 1):
		c = V(sx * 0.085, 0.60, 0.055)
		for k in range(4):
			a = math.radians(-24 + 22 * k) * sx + sx * 0.30
			d = V(math.sin(a), math.cos(a), 0)
			slab(b, "seal_spot", [c - V(0, 0.08, 0), c + d * 0.11, c + d * 0.215], (0, 0, 1), [0.075, 0.065, 0.020], 0.035, 0, 1.5)
	part("head", "body", (0, -0.03, 0.70))
	h = "head"
	hc = V(0, -0.095, 0.885)
	hd = Dome(hc, (0.262, 0.250, 0.232))
	sphere(h, "seal", 1.0, hc, scale=tuple(hd.r), seg=24, rings=16)
	sphere(h, "seal_belly", 1.0, hc + V(0, -0.070, -0.060), scale=(0.225, 0.198, 0.165), seg=18, rings=11)
	spots(h, hd, 44, -0.1, 0.015, lambda d: d.y > -0.45 or d.z > 0.80)
	for sx in (-1, 1):
		sphere(h, "seal_belly", 1.0, hc + V(sx * 0.052, -0.248, -0.070), scale=(0.068, 0.058, 0.052), seg=12, rings=8, tint=1.12)
		e = hc + V(sx * 0.118, -0.196, 0.040)
		sphere(h, "seal_spot", 0.066, e + V(0, 0.010, 0), scale=(1.0, 0.62, 1.08), seg=14, rings=9, tint=0.75)
		sphere(h, "eye_dark", 0.057, e + V(0, -0.010, 0), scale=(1.0, 0.72, 1.08), seg=14, rings=9)
		sphere(h, "white", 0.0165, e + V(0.018, -0.046, 0.026), seg=8, rings=5)
		sphere(h, "white", 0.0085, e + V(-0.018, -0.046, -0.018), seg=6, rings=4)
		for k in range(3):
			a = hc + V(sx * 0.070, -0.290, -0.060 - 0.014 * k)
			tube(h, "white", [a, a + V(sx * 0.085, -0.020, 0.012 - 0.020 * k), a + V(sx * 0.165, 0.010, -0.004 - 0.034 * k)], [0.0045, 0.0035, 0.0015], n=3)
			sphere(h, "seal_spot", 0.012, hc + V(sx * (0.062 + 0.020 * k), -0.160 - 0.012 * k, 0.140 + 0.010 * (k == 1)), seg=5, rings=4) if k < 2 else None
	sphere(h, "eye_dark", 1.0, hc + V(0, -0.302, -0.030), scale=(0.034, 0.022, 0.023), seg=10, rings=7)
	tube(h, "mouth", [hc + V(-0.040, -0.292, -0.116), hc + V(0, -0.300, -0.104), hc + V(0.040, -0.292, -0.116)], 0.007, n=4)
	# braided scarf and the anchor medal
	if name == "seal":
		for k, (r_, z) in enumerate(((0.275, 0.645), (0.262, 0.715))):
			for st in range(3):
				pts = []
				for i in range(49):
					a = i / 48 * 2 * math.pi
					m = a * 9 + st * 2 * math.pi / 3
					q = r_ + 0.030 * math.cos(m)
					pts.append(V(math.cos(a) * q, -0.045 + math.sin(a) * q * 0.93, z + 0.030 * math.sin(m) + 0.012 * math.sin(a + k)))
				tube(b, "knit_red", pts, 0.032, n=5, tint=[0.88, 1.08, 1.0][st])
		for q, d in (((-0.235, 0.060, 0.660), (-0.55, 0.30, -0.75)), ((-0.215, 0.110, 0.655), (-0.30, 0.55, -0.80))):
			q, d = V(q), V(d).normalized()
			for st in range(3):
				pts = [q + d * 0.24 * t + V(math.cos(t * 9 + st * 2.1) * 0.020, 0, math.sin(t * 9 + st * 2.1) * 0.020) for t in [i / 10 for i in range(11)]]
				tube(b, "knit_red", pts, 0.022, n=5, tint=[0.88, 1.08, 1.0][st])
			for k in range(5):
				tube(b, "knit_red", [q + d * 0.24, q + d * 0.33 + V((k - 2) * 0.017, 0, -0.01)], [0.012, 0.007], n=4)
		md = V(0, -0.345, 0.545)
		lathe(b, "brass", [(0.0, 0.0), (0.064, 0.0), (0.070, 0.010), (0.064, 0.020), (0.052, 0.014), (0.0, 0.014)], md, n=18, rot=(78, 0, 0), smooth=False)
		torus(b, "brass_old", 0.016, 0.006, md + V(0, 0.004, 0.080), rot=(0, 90, 0), seg=10, segr=4)
		o = md + V(0, -0.020, 0)
		tube(b, "bronze", [o + V(0, -0.004, 0.034), o + V(0, 0.002, -0.034)], 0.007, n=4)
		tube(b, "bronze", [o + V(-0.018, -0.002, 0.020), o + V(0.018, -0.002, 0.020)], 0.006, n=4)
		tube(b, "bronze", [o + V(-0.032, 0.002, -0.012), o + V(-0.016, 0.004, -0.034), o + V(0.016, 0.004, -0.034), o + V(0.032, 0.002, -0.012)], 0.006, n=4)
	else:
		sphere(b, "seal", 1.0, (0, -0.055, 0.68), scale=(0.235, 0.215, 0.14), seg=18, rings=10)
	for sd, nm in ((-1, "fl_L"), (1, "fl_R")):
		sh = V(sd * 0.265, -0.115, 0.395)
		part(nm, "body", sh)
		m = V(sh.x + sd * 0.085, sh.y - 0.050, 0.075)
		tube(nm, "seal", [sh + V(-sd * 0.02, 0.01, 0.05), sh.lerp(m, 0.5) + V(sd * 0.02, 0, 0), m], [0.095, 0.090, 0.066], n=10, tint=0.86)
		for k in range(4):
			a = math.radians(-38 + 24 * k)
			d = V(math.sin(a) + sd * 0.18, -math.cos(a), 0).normalized()
			tube(nm, "seal_spot", [V(m.x, m.y, 0.055), V(m.x, m.y, 0.035) + d * 0.075, V(m.x, m.y, 0.012) + d * 0.150], [0.036, 0.032, 0.012], n=6, tint=1.6)
	build_objects()
	walk = {"body": lambda ph: ((0, S(ph, 0.02), abs(S(ph, 0.085))), (S(ph * 2, 7, 0.1), S(ph, 4), S(ph, 7)), (1 + abs(C(ph, 0.03)), 1 + abs(C(ph, 0.05)), 1 - abs(C(ph, 0.06)))),
		"fl_L": lambda ph: (None, (S(ph, 30), 0, -S(ph, 10)), None), "fl_R": lambda ph: (None, (-S(ph, 30), 0, -S(ph, 10)), None),
		"head": lambda ph: (None, (-S(ph * 2, 7, 0.05), 0, -S(ph, 5)), None)}
	idle = {"body": lambda ph: (None, None, (1 + S(ph, 0.010), 1 + S(ph, 0.012), 1 + S(ph, 0.018))), "head": lambda ph: (None, (S(ph * 2, 3), S(ph, 7, 0.1), S(ph, 14, 0.25)), None),
		"fl_L": lambda ph: (None, (0, S(ph, 3), 0), None), "fl_R": lambda ph: (None, (0, -S(ph, 3), 0), None)}
	cheer = {"fl_L": lambda ph: (None, (0, 74 + S(ph * 2, 26), 0), None), "fl_R": lambda ph: (None, (0, -74 - S(ph * 2, 26), 0), None),
		"body": lambda ph: ((0, 0, abs(S(ph, 0.13))), (-6, 0, S(ph, 6)), None), "head": lambda ph: (None, (-14, S(ph, 6), 0), None)}
	sleep = {"body": lambda ph: ((0, 0.10, 0.02), (52, 0, 0), (1 + S(ph, 0.02), 1, 1 + S(ph, 0.03))), "head": lambda ph: ((0, 0, -0.02), (-34, 0, 14), None),
		"fl_L": lambda ph: (None, (-40, 0, 0), None), "fl_R": lambda ph: (None, (-40, 0, 0), None)}
	swim = {"body": lambda ph: ((0, 0.12, -0.16 + S(ph, 0.035)), (48 + S(ph, 5), 0, S(ph, 7)), None), "head": lambda ph: (None, (-42 - S(ph, 4), 0, 0), None),
		"fl_L": lambda ph: (None, (S(ph, 34) - 20, 0, 0), None), "fl_R": lambda ph: (None, (-S(ph, 34) - 20, 0, 0), None)}
	anims({"walk": (16, walk), "idle": (60, idle), "cheer": (16, cheer), "sleep": (72, sleep), "swim": (28, swim)}, n=14)
	export(name, ao_dist=0.22, ao_k=0.5)


if __name__ == "__main__":
	which = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["all"]
	for name, fn in [("keeper", keeper), ("osk", osk), ("girl", girl), ("seal", seal), ("pup", pup)]:
		if "all" in which or name in which:
			fn()
