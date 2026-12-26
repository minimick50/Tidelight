import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import kit
from critter import V, slab, bez, rot_to, leaf, Dome
from towers import wave

# The Keeper and his brother, from the character sheets (the girl and the seal are in heroes.py), and what everybody wears. Front = -Y, feet on the ground.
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
